#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATASET = ROOT / "codex/sft_data/simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl"
SCRIPTS_DIR = ROOT / "codex/sft_data/simbench_reasoning_v1_3/scripts"
SUMMARY = ROOT / "codex/sft_data/simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3_validation.json"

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
    r"F\s*=|tau\s*=|\|p2-p1\||theta|L0|diagnostic|error|force|torque|angle|speed|"
    r"displacement|deflection|contact count|spring length|headless|no-vis|score",
    re.I,
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            item = json.loads(line)
            item["_line"] = lineno
            rows.append(item)
    return rows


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
        return (result.stderr or result.stdout).strip()[:2000]
    return None


def validate_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], Counter[str]]:
    issues: list[dict[str, Any]] = []
    counts: Counter[str] = Counter()
    ids = []
    user_texts = []
    for item in rows:
        ids.append(item.get("id"))
        meta = item.get("metadata", {})
        counts[f"family:{meta.get('task_family')}"] += 1
        messages = item.get("messages")
        if not isinstance(messages, list) or len(messages) < 3:
            issues.append({"id": item.get("id"), "code": "bad_messages", "message": "expected system plus user/assistant messages"})
            continue
        if messages[0].get("role") != "system":
            issues.append({"id": item.get("id"), "code": "missing_system", "message": "first message should be system"})
        for idx, msg in enumerate(messages):
            if msg.get("role") == "user":
                user_texts.append(msg.get("content", ""))
            if msg.get("role") != "assistant":
                continue
            content = msg.get("content", "")
            counts["assistant_turns"] += 1
            thinks = THINK_RE.findall(content)
            if len(thinks) != 1:
                issues.append({"id": item.get("id"), "message_index": idx, "code": "think_count", "found": len(thinks)})
            else:
                think_text = thinks[0]
                steps = STEP_RE.findall(think_text)
                if not 5 <= len(steps) <= 8:
                    issues.append({"id": item.get("id"), "message_index": idx, "code": "think_steps", "found": len(steps)})
                if not THINK_API_RE.search(think_text):
                    issues.append({"id": item.get("id"), "message_index": idx, "code": "think_missing_api"})
                if not THINK_PHYSICS_RE.search(think_text):
                    issues.append({"id": item.get("id"), "message_index": idx, "code": "think_missing_physics"})
                if not THINK_CHECK_RE.search(think_text):
                    issues.append({"id": item.get("id"), "message_index": idx, "code": "think_missing_equation_or_check"})
                if THINK_API_RE.search(think_text) and THINK_PHYSICS_RE.search(think_text) and THINK_CHECK_RE.search(think_text):
                    counts["assistant_reasoning_ok"] += 1
            matches = PYTHON_RE.findall(content)
            if len(matches) != 1:
                issues.append({"id": item.get("id"), "message_index": idx, "code": "python_block_count", "found": len(matches)})
                continue
            error = compile_code(matches[0], f"{item.get('id')}:{idx}")
            if error:
                issues.append({"id": item.get("id"), "message_index": idx, "code": "python_syntax", "error": error})
            else:
                counts["assistant_python_compile_ok"] += 1
    duplicates = [record_id for record_id, count in Counter(ids).items() if count > 1]
    if duplicates:
        issues.append({"code": "duplicate_ids", "ids": duplicates})
    counts["duplicate_user_prompts"] = sum(1 for _text, count in Counter(user_texts).items() if count > 1)
    return issues, counts


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--scripts-dir", type=Path, default=SCRIPTS_DIR)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()

    rows = load_jsonl(args.dataset)
    issues, counts = validate_dataset(rows)
    scripts = sorted(args.scripts_dir.glob("*.py"))
    run_ok = 0
    run_attempted = 0
    if args.run:
        for script in scripts:
            run_attempted += 1
            try:
                error = run_script(args.python, script, args.duration, args.timeout)
            except subprocess.TimeoutExpired:
                error = f"timeout after {args.timeout}s"
            if error:
                issues.append({"script": str(script), "code": "run_failed", "error": error})
            else:
                run_ok += 1

    summary = {
        "dataset": str(args.dataset.relative_to(ROOT)) if args.dataset.is_relative_to(ROOT) else str(args.dataset),
        "records": len(rows),
        "assistant_turns": counts["assistant_turns"],
        "assistant_python_compile_ok": counts["assistant_python_compile_ok"],
        "assistant_reasoning_ok": counts["assistant_reasoning_ok"],
        "families": {key.split(":", 1)[1]: value for key, value in counts.items() if key.startswith("family:")},
        "duplicate_user_prompt_buckets": counts["duplicate_user_prompts"],
        "unique_scripts": len(scripts),
        "run_attempted": run_attempted,
        "run_ok": run_ok,
        "failed": len(issues),
        "issues": issues,
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
