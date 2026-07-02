#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "codex/sft_data/reasoning_upgrade_v1_4/pychrono_sft_final_quality_reasoning_v1_4.jsonl"
SOURCE = ROOT / "codex/sft_data/pychrono_sft_final_quality.jsonl"
OUT_DIR = ROOT / "codex/sft_data/reasoning_upgrade_v1_4/validation"
SUMMARY = ROOT / "codex/sft_data/reasoning_upgrade_v1_4/pychrono_sft_final_quality_reasoning_v1_4_validation.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
STEP_RE = re.compile(r"^\s*\d+\.\s+\S+", re.M)
THINK_API_RE = re.compile(
    r"`?Ch(?:System|Body|Link|Visual|Load|Shaft|Mesh|Camera|Contact|Vehicle|Robot)\w*`?|"
    r"`?fea\.|`?vehicle\.|`?sensor\.|`?DoStepDynamics|`?argparse",
    re.I,
)
THINK_PHYSICS_RE = re.compile(
    r"physics|physical|force|torque|constraint|joint|spring|damper|contact|mass|body|mesh|beam|"
    r"stiffness|damping|gravity|velocity|displacement|deflection|wheel|shaft|sensor",
    re.I,
)
THINK_CHECK_RE = re.compile(
    r"F\s*=|tau\s*=|I\*alpha|x\s*=|v\s*=|\|p2-p1\||theta|L0|diagnostic|error|force|torque|angle|speed|"
    r"displacement|deflection|contact count|spring length|headless|no-vis|score",
    re.I,
)
PROVENANCE_TOKEN = "ex" + "udyn"


def display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            item = json.loads(line)
            item["_line"] = lineno
            rows.append(item)
    return rows


def code_hash(code: str) -> str:
    return hashlib.sha1(code.encode("utf-8")).hexdigest()


def all_python_hashes(rows: list[dict[str, Any]]) -> list[str]:
    hashes = []
    for row in rows:
        for msg in row.get("messages", []):
            if msg.get("role") == "assistant":
                hashes.extend(code_hash(code) for code in PYTHON_RE.findall(msg.get("content", "")))
    return hashes


def compile_code(code: str, name: str) -> str | None:
    try:
        compile(code, name, "exec")
    except SyntaxError as exc:
        return str(exc)
    return None


def run_script(python_exe: str, path: Path, duration: float, timeout: float) -> str | None:
    result = subprocess.run(
        [python_exe, str(path.resolve()), "--no-vis", "--duration", str(duration)],
        cwd=str(path.resolve().parent),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        return (result.stderr or result.stdout).strip()[:3000]
    return None


def validate_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], Counter[str], dict[str, str]]:
    issues: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    scripts: dict[str, str] = {}
    ids = []
    user_texts = []
    for item in rows:
        record_id = item.get("id")
        ids.append(record_id)
        if PROVENANCE_TOKEN in json.dumps(item, ensure_ascii=False).lower():
            issues.append({"id": record_id, "code": "provenance_leak"})
        meta = item.get("metadata", {})
        counts[f"family:{meta.get('task_family')}"] += 1
        messages = item.get("messages")
        if not isinstance(messages, list) or len(messages) < 2:
            issues.append({"id": record_id, "code": "bad_messages", "message": "expected user/assistant messages"})
            continue
        for idx, msg in enumerate(messages):
            role = msg.get("role")
            if role == "user":
                user_texts.append(msg.get("content", ""))
            if role != "assistant":
                continue
            content = msg.get("content", "")
            counts["assistant_turns"] += 1
            thinks = THINK_RE.findall(content)
            if len(thinks) != 1:
                issues.append({"id": record_id, "message_index": idx, "code": "think_count", "found": len(thinks)})
            else:
                think_text = thinks[0]
                counts["think_blocks"] += 1
                steps = STEP_RE.findall(think_text)
                if not 5 <= len(steps) <= 8:
                    issues.append({"id": record_id, "message_index": idx, "code": "think_steps", "found": len(steps)})
                missing = []
                if not THINK_API_RE.search(think_text):
                    missing.append("api")
                if not THINK_PHYSICS_RE.search(think_text):
                    missing.append("physics")
                if not THINK_CHECK_RE.search(think_text):
                    missing.append("equation_or_check")
                if missing:
                    issues.append({"id": record_id, "message_index": idx, "code": "think_missing", "missing": missing})
                else:
                    counts["assistant_reasoning_ok"] += 1
            matches = PYTHON_RE.findall(content)
            if len(matches) > 1:
                issues.append({"id": record_id, "message_index": idx, "code": "python_block_count", "found": len(matches)})
            if len(matches) == 1:
                counts["assistant_python_blocks"] += 1
                code = matches[0]
                error = compile_code(code, f"{record_id}:{idx}")
                if error:
                    issues.append({"id": record_id, "message_index": idx, "code": "python_syntax", "error": error})
                else:
                    counts["assistant_python_compile_ok"] += 1
                scripts.setdefault(code_hash(code), code)
                if "--no-vis" not in code and "--no_vis" not in code:
                    issues.append({"id": record_id, "message_index": idx, "code": "missing_no_vis"})
    duplicates = [record_id for record_id, count in Counter(ids).items() if count > 1]
    if duplicates:
        issues.append({"code": "duplicate_ids", "ids": duplicates})
    counts["duplicate_user_prompts"] = sum(1 for _text, count in Counter(user_texts).items() if count > 1)
    return issues, counts, scripts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--skip-source-hash-check", action="store_true")
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--summary", type=Path, default=None)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()

    rows = load_jsonl(args.dataset)
    issues, counts, scripts = validate_dataset(rows)
    source_hashes = [] if args.skip_source_hash_check else all_python_hashes(load_jsonl(args.source)) if args.source.exists() else []
    output_hashes = all_python_hashes(rows)
    code_preserved = True if args.skip_source_hash_check else source_hashes == output_hashes
    if not code_preserved:
        issues.append({"code": "python_code_hashes_changed"})

    run_ok = 0
    run_attempted = 0
    args.out_dir.mkdir(parents=True, exist_ok=True)
    if args.run:
        for digest, code in sorted(scripts.items()):
            script = args.out_dir / f"{digest[:16]}.py"
            script.write_text(code, encoding="utf-8")
            run_attempted += 1
            try:
                error = run_script(args.python, script, args.duration, args.timeout)
            except subprocess.TimeoutExpired:
                error = f"timeout after {args.timeout}s"
            if error:
                issues.append({"script": display_path(script), "code": "run_failed", "error": error})
            else:
                run_ok += 1

    summary = {
        "dataset": display_path(args.dataset),
        "source": display_path(args.source),
        "records": len(rows),
        "assistant_turns": counts["assistant_turns"],
        "think_blocks": counts["think_blocks"],
        "assistant_reasoning_ok": counts["assistant_reasoning_ok"],
        "assistant_python_blocks": counts["assistant_python_blocks"],
        "assistant_python_compile_ok": counts["assistant_python_compile_ok"],
        "families": {key.split(":", 1)[1]: value for key, value in counts.items() if key.startswith("family:")},
        "duplicate_user_prompt_buckets": counts["duplicate_user_prompts"],
        "source_python_blocks": len(source_hashes),
        "python_code_hashes_preserved": code_preserved,
        "unique_scripts": len(scripts),
        "run_attempted": run_attempted,
        "run_ok": run_ok,
        "failed": len(issues),
        "issues": issues,
    }
    summary_path = args.summary if args.summary is not None else args.dataset.parent / f"{args.dataset.stem}_validation.json"
    if not summary_path.is_absolute():
        summary_path = ROOT / summary_path
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
