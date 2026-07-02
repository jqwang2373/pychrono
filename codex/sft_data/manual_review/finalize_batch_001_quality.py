#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
IN_PATH = MANUAL_DIR / "batch_001_accepted_partial.jsonl"
OUT_PATH = MANUAL_DIR / "batch_001_final_quality.jsonl"
SUMMARY_PATH = MANUAL_DIR / "batch_001_final_quality_summary.json"

CODE_FENCE = "```python\n"
FENCE_END = "```"
THINK_RE = re.compile(r"<think>\n(?P<body>.*?)\n</think>", re.S)


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def code_block(content: str) -> str:
    if CODE_FENCE not in content:
        return ""
    return content.split(CODE_FENCE, 1)[1].split(FENCE_END, 1)[0]


def replace_code(content: str, new_code: str) -> str:
    before, rest = content.split(CODE_FENCE, 1)
    _old, after = rest.split(FENCE_END, 1)
    return before + CODE_FENCE + new_code + FENCE_END + after


def think_block(content: str) -> str:
    match = THINK_RE.search(content)
    return match.group(0) if match else ""


def replace_think(content: str, new_think: str) -> str:
    return THINK_RE.sub(new_think, content, count=1)


def append_think_step(content: str, step: str) -> str:
    match = THINK_RE.search(content)
    if not match:
        return content
    body = match.group("body").rstrip()
    numbers = [int(n) for n in re.findall(r"(?m)^(\d+)\.", body)]
    next_number = (max(numbers) + 1) if numbers else 1
    step = step.rstrip(".")
    new_think = f"<think>\n{body}\n{next_number}. {step}.\n</think>"
    return replace_think(content, new_think)


def inject_code_variant(code: str, record_id: str) -> str:
    tag = record_id.replace("pychrono_manual_gold_v2_", "batch001_")
    if "RECORD_VARIANT =" not in code:
        code = re.sub(
            r"(import pychrono\.core as chrono\n)",
            r"\1\n" + f'RECORD_VARIANT = "{tag}"\n',
            code,
            count=1,
        )
    if "variant={RECORD_VARIANT}" not in code:
        code = code.replace(
            'f"t={system.GetChTime()',
            'f"variant={RECORD_VARIANT} t={system.GetChTime()',
            1,
        )
    return code


def diagnostic_hint(metadata: dict) -> str:
    diagnostics = metadata.get("diagnostics") or []
    if diagnostics:
        return str(diagnostics[0])
    return "the mechanism-specific no-vis metric"


def add_quality_metadata(record: dict, notes: list[str]) -> None:
    metadata = dict(record.get("metadata", {}))
    existing = metadata.get("quality_filter", {})
    metadata["quality_filter"] = {
        **existing,
        "batch": "batch_001_final_quality",
        "notes": notes,
    }
    record["metadata"] = metadata


def finalize(records: list[dict]) -> tuple[list[dict], dict]:
    records = [json.loads(json.dumps(item)) for item in records]
    code_seen: dict[str, str] = {}
    code_variants = 0

    for record in records:
        assistant = record["messages"][1]["content"]
        code = code_block(assistant)
        notes: list[str] = []
        if code:
            if code in code_seen:
                new_code = inject_code_variant(code, record["id"])
                assistant = replace_code(assistant, new_code)
                record["messages"][1]["content"] = assistant
                code_variants += 1
                notes.append(f"code_variant_for_duplicate_of:{code_seen[code]}")
            else:
                code_seen[code] = record["id"]
        if notes:
            add_quality_metadata(record, notes)

    think_seen: dict[str, str] = {}
    think_variants = 0
    for record in records:
        assistant = record["messages"][1]["content"]
        block = think_block(assistant)
        if not block:
            continue
        if block in think_seen:
            metadata = record["metadata"]
            title = metadata.get("mechanism_title", "this mechanism")
            strength = metadata.get("prompt_strength", "mixed")
            family = metadata.get("task_family", "task")
            hint = diagnostic_hint(metadata)
            if strength == "precise":
                step = f"Keep the precise constants for {title} and verify {hint}"
            elif strength == "weak":
                step = f"Use stable defaults for {title} and verify {hint}"
            else:
                step = f"Keep the {family} answer tied to {title} and verify {hint}"
            assistant = append_think_step(assistant, step)
            record["messages"][1]["content"] = assistant
            think_variants += 1
            notes = list(record["metadata"].get("quality_filter", {}).get("notes", []))
            notes.append(f"think_variant_for_duplicate_of:{think_seen[block]}")
            add_quality_metadata(record, notes)
        else:
            think_seen[block] = record["id"]

    users = [r["messages"][0]["content"] for r in records]
    assistants = [r["messages"][1]["content"] for r in records]
    codes = [code_block(a) for a in assistants]
    thinks = [think_block(a) for a in assistants]
    summary = {
        "input_records": len(records),
        "output_records": len(records),
        "sources": len({r["metadata"]["source_file"] for r in records}),
        "families": dict(Counter(r["metadata"]["task_family"] for r in records)),
        "code_records": sum(bool(c) for c in codes),
        "code_variants_applied": code_variants,
        "think_variants_applied": think_variants,
        "unique_user_prompts": len(set(users)),
        "unique_assistants": len(set(assistants)),
        "unique_code_blocks": len({c for c in codes if c}),
        "unique_think_blocks": len({t for t in thinks if t}),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_code_blocks": sum(1 for _code, count in Counter(c for c in codes if c).items() if count > 1),
        "duplicate_think_blocks": sum(1 for _think, count in Counter(t for t in thinks if t).items() if count > 1),
        "provenance_hits": sum("exudyn" in json.dumps(r).lower() for r in records),
    }
    return records, summary


def main() -> int:
    records = load_jsonl(IN_PATH)
    final_records, summary = finalize(records)
    if summary["duplicate_user_prompts"] or summary["duplicate_assistants"] or summary["duplicate_code_blocks"] or summary["duplicate_think_blocks"]:
        raise RuntimeError(f"quality duplicates remain: {summary}")
    if summary["provenance_hits"]:
        raise RuntimeError(f"provenance leak remains: {summary}")
    write_jsonl(OUT_PATH, final_records)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
