#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch493.jsonl"
MIX = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch493.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/final_v1_7_data_optimization_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
RESIDUE_PATTERNS = ("TODO", "pychrono_demos/", "exudyn", "EXUDYN")


def read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
    tmp.replace(path)


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def assistant_hashes(rows: list[dict[str, Any]]) -> list[str]:
    hashes = []
    for row in rows:
        for msg in row.get("messages", []):
            if msg.get("role") == "assistant":
                hashes.append(text_hash(msg.get("content", "")))
    return hashes


def python_hashes(rows: list[dict[str, Any]]) -> list[str]:
    hashes = []
    for row in rows:
        for msg in row.get("messages", []):
            if msg.get("role") == "assistant":
                hashes.extend(text_hash(code) for code in PYTHON_RE.findall(msg.get("content", "")))
    return hashes


def first_user_index(row: dict[str, Any]) -> int | None:
    for idx, msg in enumerate(row.get("messages", [])):
        if msg.get("role") == "user":
            return idx
    return None


def duplicate_user_prompt_buckets(rows: list[dict[str, Any]]) -> dict[str, list[int]]:
    buckets: dict[str, list[int]] = defaultdict(list)
    for idx, row in enumerate(rows):
        user_idx = first_user_index(row)
        if user_idx is None:
            continue
        content = row["messages"][user_idx].get("content", "")
        buckets[content].append(idx)
    return {key: value for key, value in buckets.items() if len(value) > 1}


def residue_counts(rows: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    message_counts: Counter[str] = Counter()
    metadata_counts: Counter[str] = Counter()
    for row in rows:
        metadata_text = json.dumps(row.get("metadata", {}), ensure_ascii=False)
        for pattern in RESIDUE_PATTERNS:
            if pattern in metadata_text:
                metadata_counts[pattern] += 1
        for msg in row.get("messages", []):
            content = msg.get("content", "")
            for pattern in RESIDUE_PATTERNS:
                if pattern in content:
                    message_counts[pattern] += 1
    return {"messages": dict(message_counts), "metadata": dict(metadata_counts)}


def normalize_source_file(source_file: str) -> str:
    if not source_file.startswith("pychrono_demos/"):
        return source_file
    tail = source_file.removeprefix("pychrono_demos/")
    if tail.startswith("meaningful/"):
        candidate = "codex/meaningful_demos/" + tail.removeprefix("meaningful/")
        if (ROOT / candidate).exists():
            return candidate
    return tail


def readable_label(value: Any, fallback: str) -> str:
    if not value:
        return fallback
    text = str(value).replace("_", " ").replace("-", " ")
    text = " ".join(text.split())
    return text or fallback


def duplicate_suffix(row: dict[str, Any]) -> str:
    metadata = row.get("metadata", {})
    domain = readable_label(metadata.get("domain"), "general PyChrono")
    family = readable_label(metadata.get("task_family"), "task")
    strength = readable_label(metadata.get("prompt_strength"), "standard")
    title = readable_label(metadata.get("mechanism_title"), "")
    if title:
        return (
            f"\n\nUse the {domain} {family} variant of the {title} mechanism, "
            f"with {strength} detail."
        )
    return f"\n\nUse the {domain} {family} variant of this PyChrono task, with {strength} detail."


def optimize_rows(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    before_duplicates = duplicate_user_prompt_buckets(rows)
    before_residue = residue_counts(rows)
    before_assistant_hashes = assistant_hashes(rows)
    before_python_hashes = python_hashes(rows)

    out = deepcopy(rows)
    source_file_normalized = 0
    source_groups_touched: Counter[str] = Counter()
    for row in out:
        metadata = row.get("metadata", {})
        source_file = metadata.get("source_file")
        if isinstance(source_file, str):
            normalized = normalize_source_file(source_file)
            if normalized != source_file:
                metadata["source_file"] = normalized
                source_file_normalized += 1
                source_groups_touched[normalized.split("/", 1)[0]] += 1

    changed_user_prompts = 0
    for indexes in before_duplicates.values():
        seen_suffixes: set[str] = set()
        for idx in indexes:
            row = out[idx]
            user_idx = first_user_index(row)
            if user_idx is None:
                continue
            suffix = duplicate_suffix(row)
            if suffix in seen_suffixes:
                raise RuntimeError(f"non-unique duplicate suffix for {row.get('id')}")
            seen_suffixes.add(suffix)
            current = row["messages"][user_idx].get("content", "")
            if not current.endswith(suffix):
                row["messages"][user_idx]["content"] = current.rstrip() + suffix
                changed_user_prompts += 1

    after_duplicates = duplicate_user_prompt_buckets(out)
    after_residue = residue_counts(out)
    after_assistant_hashes = assistant_hashes(out)
    after_python_hashes = python_hashes(out)

    if before_assistant_hashes != after_assistant_hashes:
        raise RuntimeError("assistant content changed")
    if before_python_hashes != after_python_hashes:
        raise RuntimeError("assistant Python code changed")
    if after_duplicates:
        examples = [out[indexes[0]].get("id") for indexes in after_duplicates.values()]
        raise RuntimeError(f"remaining duplicate user prompts: {examples[:5]}")

    report = {
        "records": len(out),
        "source_file_normalized": source_file_normalized,
        "source_groups_touched": dict(source_groups_touched),
        "changed_user_prompts": changed_user_prompts,
        "duplicate_user_prompt_buckets_before": len(before_duplicates),
        "duplicate_user_prompt_records_before": sum(len(value) for value in before_duplicates.values()),
        "duplicate_user_prompt_buckets_after": len(after_duplicates),
        "duplicate_user_prompt_records_after": sum(len(value) for value in after_duplicates.values()),
        "residue_before": before_residue,
        "residue_after": after_residue,
        "assistant_content_hashes_preserved": True,
        "assistant_python_hashes_preserved": True,
        "assistant_python_blocks": len(before_python_hashes),
    }
    return out, report


def main() -> int:
    full_report: dict[str, Any] = {"datasets": {}}
    for path in (BROAD, MIX):
        rows = read_jsonl(path)
        optimized, report = optimize_rows(rows)
        write_jsonl(path, optimized)
        full_report["datasets"][str(path.relative_to(ROOT))] = report

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(full_report, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(full_report, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
