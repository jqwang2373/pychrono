#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD = ROOT / "codex/sft_data/reasoning_upgrade_v1_5/pychrono_sft_final_quality_reasoning_v1_5.jsonl"
SIMBENCH = ROOT / "codex/sft_data/simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl"
OUT_DIR = ROOT / "codex/sft_data/reasoning_training_mix_v1_5"
OUT_JSONL = OUT_DIR / "pychrono_reasoning_training_mix_v1_5.jsonl"
SUMMARY = OUT_DIR / "pychrono_reasoning_training_mix_v1_5_summary.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def code_hash(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def assistant_turns(record: dict[str, Any]) -> list[str]:
    return [msg.get("content", "") for msg in record.get("messages", []) if msg.get("role") == "assistant"]


def user_turns(record: dict[str, Any]) -> list[str]:
    return [msg.get("content", "") for msg in record.get("messages", []) if msg.get("role") == "user"]


def python_hashes(record: dict[str, Any]) -> list[str]:
    hashes: list[str] = []
    for content in assistant_turns(record):
        hashes.extend(code_hash(code) for code in PYTHON_RE.findall(content))
    return hashes


def think_hashes(record: dict[str, Any]) -> list[str]:
    hashes: list[str] = []
    for content in assistant_turns(record):
        hashes.extend(code_hash(think) for think in THINK_RE.findall(content))
    return hashes


def add_dataset(rows: list[dict[str, Any]], dataset_name: str) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        item = json.loads(json.dumps(row, ensure_ascii=False))
        item.setdefault("metadata", {})["training_mix_source"] = dataset_name
        out.append(item)
    return out


def summarize(rows_by_name: dict[str, list[dict[str, Any]]], combined: list[dict[str, Any]]) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in combined)
    source_counts = Counter(row.get("metadata", {}).get("training_mix_source") for row in combined)
    buckets = Counter(
        row.get("metadata", {}).get("reasoning_sft", {}).get("targeted_domain_bucket_v1_5", "simbench")
        for row in combined
    )
    all_users = [user for row in combined for user in user_turns(row)]
    all_assistants = [assistant for row in combined for assistant in assistant_turns(row)]
    all_codes = [digest for row in combined for digest in python_hashes(row)]
    all_thinks = [digest for row in combined for digest in think_hashes(row)]
    code_owners: dict[str, set[str]] = defaultdict(set)
    user_owners: dict[str, set[str]] = defaultdict(set)
    think_owners: dict[str, set[str]] = defaultdict(set)
    for name, rows in rows_by_name.items():
        for row in rows:
            for digest in python_hashes(row):
                code_owners[digest].add(name)
            for user in user_turns(row):
                user_owners[user].add(name)
            for digest in think_hashes(row):
                think_owners[digest].add(name)
    return {
        "output": str(OUT_JSONL.relative_to(ROOT)),
        "records": len(combined),
        "datasets": {name: len(rows) for name, rows in rows_by_name.items()},
        "families": dict(families),
        "training_mix_sources": dict(source_counts),
        "domain_buckets": dict(buckets),
        "assistant_turns": len(all_assistants),
        "think_blocks": len(all_thinks),
        "unique_think_blocks": len(set(all_thinks)),
        "python_code_blocks": len(all_codes),
        "unique_python_code_blocks": len(set(all_codes)),
        "user_turns": len(all_users),
        "unique_user_turns": len(set(all_users)),
        "duplicate_user_prompt_buckets": sum(1 for count in Counter(all_users).values() if count > 1),
        "duplicate_assistant_message_buckets": sum(1 for count in Counter(all_assistants).values() if count > 1),
        "shared_user_prompt_buckets_between_groups": sum(1 for owners in user_owners.values() if len(owners) > 1),
        "shared_code_blocks_between_groups": sum(1 for owners in code_owners.values() if len(owners) > 1),
        "shared_think_blocks_between_groups": sum(1 for owners in think_owners.values() if len(owners) > 1),
    }


def main() -> int:
    broad = add_dataset(load_jsonl(BROAD), "broad_reasoning_v1_5")
    simbench = add_dataset(load_jsonl(SIMBENCH), "simbench_reasoning_v1_3")
    combined = broad + simbench
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with OUT_JSONL.open("w", encoding="utf-8") as handle:
        for row in combined:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
    summary = summarize({"broad_reasoning_v1_5": broad, "simbench_reasoning_v1_3": simbench}, combined)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
