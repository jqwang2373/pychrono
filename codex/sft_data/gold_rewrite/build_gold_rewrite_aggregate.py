#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "pychrono_sft_gold_rewrite_v1.jsonl"
SUMMARY_PATH = OUT_DIR / "pychrono_sft_gold_rewrite_v1_summary.json"
PROVENANCE_TOKEN = "ex" + "udyn"


def batch_paths() -> list[Path]:
    return sorted(OUT_DIR.glob("batch_*_nl2code_gold.jsonl"))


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
    if len(ids) != len(set(ids)):
        duplicates = sorted(record_id for record_id, count in Counter(ids).items() if count > 1)
        raise RuntimeError(f"duplicate record ids: {duplicates}")

    with OUT_PATH.open("w", encoding="utf-8") as handle:
        for item in records:
            handle.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")

    code_re = re.compile(r"```python\n(.*?)```", re.S)
    think_re = re.compile(r"<think>\n(.*?)\n</think>", re.S)
    summary = {
        "records": len(records),
        "batches": [path.name for path in batch_paths()],
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in records)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in records)),
        "quality_tiers": dict(Counter(item["metadata"]["quality_tier"] for item in records)),
        "missing_code": [
            item["id"] for item in records if not code_re.search(item["messages"][1]["content"])
        ],
        "missing_think": [
            item["id"] for item in records if not think_re.search(item["messages"][1]["content"])
        ],
        "missing_no_vis": [
            item["id"] for item in records if "--no-vis" not in item["messages"][1]["content"]
        ],
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if summary["missing_code"] or summary["missing_think"] or summary["missing_no_vis"]:
        raise RuntimeError(f"aggregate quality failure: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
