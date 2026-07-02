#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "pychrono_sft_gold_rewrite_v1_all.jsonl"
SUMMARY_PATH = OUT_DIR / "pychrono_sft_gold_rewrite_v1_all_summary.json"
PROVENANCE_TOKEN = "ex" + "udyn"


def batch_paths() -> list[Path]:
    return sorted(path for path in OUT_DIR.glob("batch_*_gold.jsonl"))


def main() -> int:
    records = []
    for path in batch_paths():
        with path.open(encoding="utf-8") as handle:
            for line in handle:
                item = json.loads(line)
                text = json.dumps(item, ensure_ascii=False, sort_keys=True)
                if PROVENANCE_TOKEN in text.lower():
                    raise RuntimeError(f"provenance leak in {path.name}:{item.get('id')}")
                records.append(item)

    ids = [item["id"] for item in records]
    duplicate_ids = sorted(record_id for record_id, count in Counter(ids).items() if count > 1)
    if duplicate_ids:
        raise RuntimeError(f"duplicate record ids: {duplicate_ids}")

    with OUT_PATH.open("w", encoding="utf-8") as handle:
        for item in records:
            handle.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")

    think_re = re.compile(r"<think>\n(.*?)\n</think>", re.S)
    json_re = re.compile(r"```json\n(.*?)```", re.S)
    code_re = re.compile(r"```python\n(.*?)```", re.S)
    nl2api_json_errors = []
    nl2api_python_errors = []
    for item in records:
        if item["metadata"].get("task_family") != "nl2api":
            continue
        content = item["messages"][1]["content"]
        match = json_re.search(content)
        if not match:
            nl2api_json_errors.append({"id": item["id"], "error": "missing json block"})
        else:
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as exc:
                nl2api_json_errors.append({"id": item["id"], "error": str(exc)})
        code_match = code_re.search(content)
        if not code_match:
            nl2api_python_errors.append({"id": item["id"], "error": "missing python usage sketch"})
        else:
            try:
                compile(code_match.group(1), item["id"], "exec")
            except SyntaxError as exc:
                nl2api_python_errors.append({"id": item["id"], "error": str(exc)})

    summary = {
        "records": len(records),
        "batches": [path.name for path in batch_paths()],
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in records)),
        "prompt_strengths": dict(Counter(item["metadata"].get("prompt_strength") for item in records)),
        "quality_tiers": dict(Counter(item["metadata"].get("quality_tier") for item in records)),
        "domains": dict(Counter(item["metadata"].get("domain") for item in records)),
        "missing_think": [
            item["id"] for item in records if not think_re.search(item["messages"][1]["content"])
        ],
        "nl2api_json_errors": nl2api_json_errors,
        "nl2api_python_errors": nl2api_python_errors,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["missing_think"] or summary["nl2api_json_errors"] or summary["nl2api_python_errors"]:
        raise RuntimeError(f"all aggregate quality failure: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
