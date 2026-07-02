#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
OUT_PATH = ROOT / "codex/sft_data/pychrono_sft_final_quality.jsonl"
SUMMARY_PATH = ROOT / "codex/sft_data/pychrono_sft_final_quality_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            item = json.loads(line)
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"{path}:{lineno}: invalid JSON: {exc}") from exc
        item["_source_batch_file"] = path.name
        item["_source_batch_line"] = lineno
        rows.append(item)
    return rows


def strip_internal(row: dict) -> dict:
    clean = dict(row)
    clean.pop("_source_batch_file", None)
    clean.pop("_source_batch_line", None)
    return clean


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1) if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def duplicate_key(row: dict) -> tuple[str, str]:
    user = row["messages"][0]["content"]
    assistant = row["messages"][1]["content"]
    think = extract_think(assistant)
    code = extract_code(assistant)
    for label, value in (
        ("user", user),
        ("assistant", assistant),
        ("think", think),
        ("code", code),
    ):
        if value:
            yield label, value


def build_final(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    seen: set[tuple[str, str]] = set()
    final_rows: list[dict] = []
    removed: list[dict] = []
    for row in rows:
        keys = list(duplicate_key(row))
        duplicate_reasons = [label for label, value in keys if (label, value) in seen]
        if duplicate_reasons:
            removed.append(
                {
                    "id": row["id"],
                    "source_file": row["metadata"]["source_file"],
                    "task_family": row["metadata"]["task_family"],
                    "prompt_strength": row["metadata"]["prompt_strength"],
                    "source_batch_file": row["_source_batch_file"],
                    "source_batch_line": row["_source_batch_line"],
                    "duplicate_reasons": duplicate_reasons,
                }
            )
            continue
        seen.update(keys)
        clean = strip_internal(row)
        metadata = dict(clean.get("metadata", {}))
        metadata["quality_tier"] = "manual_gold_v2_global_final_quality"
        metadata["global_quality_filter"] = {
            "dedup_scope": "batches_001_024_final_quality",
            "notes": ["passed_global_dedup_provenance_no_vis_screen"],
        }
        clean["metadata"] = metadata
        final_rows.append(clean)
    return final_rows, removed


def summarize(rows: list[dict], final_rows: list[dict], removed: list[dict]) -> dict:
    users = [row["messages"][0]["content"] for row in final_rows]
    assistants = [row["messages"][1]["content"] for row in final_rows]
    thinks = [extract_think(text) for text in assistants]
    codes = [extract_code(text) for text in assistants]
    sources = [row["metadata"]["source_file"] for row in final_rows]
    summary = {
        "input_records": len(rows),
        "output_records": len(final_rows),
        "removed_records": removed,
        "removed_count": len(removed),
        "finalized_batch_files": [p.name for p in sorted(MANUAL_DIR.glob("batch_*_final_quality.jsonl"))],
        "source_labels": len(set(sources)),
        "families": dict(sorted(Counter(row["metadata"]["task_family"] for row in final_rows).items())),
        "strengths": dict(sorted(Counter(row["metadata"]["prompt_strength"] for row in final_rows).items())),
        "code_records": sum(bool(code) for code in codes),
        "unique_user_prompts": len(set(users)),
        "unique_assistants": len(set(assistants)),
        "unique_think_blocks": len({think for think in thinks if think}),
        "unique_code_blocks": len({code for code in codes if code}),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_think_blocks": sum(1 for _think, count in Counter(t for t in thinks if t).items() if count > 1),
        "duplicate_code_blocks": sum(1 for _code, count in Counter(c for c in codes if c).items() if count > 1),
        "missing_think": sum(1 for think in thinks if not think),
        "provenance_hits": sum(PROVENANCE_TOKEN in json.dumps(row).lower() for row in final_rows),
        "missing_no_vis_in_code_records": [
            row["id"]
            for row, code in zip(final_rows, codes)
            if code and "--no-vis" not in code and "--no_vis" not in code
        ],
    }
    return summary


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            text = json.dumps(row, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {row['id']}")
            handle.write(text + "\n")


def main() -> int:
    batch_paths = sorted(MANUAL_DIR.glob("batch_*_final_quality.jsonl"))
    rows: list[dict] = []
    for path in batch_paths:
        rows.extend(load_jsonl(path))
    final_rows, removed = build_final(rows)
    summary = summarize(rows, final_rows, removed)
    if (
        summary["duplicate_user_prompts"]
        or summary["duplicate_assistants"]
        or summary["duplicate_think_blocks"]
        or summary["duplicate_code_blocks"]
        or summary["missing_think"]
        or summary["provenance_hits"]
        or summary["missing_no_vis_in_code_records"]
    ):
        raise RuntimeError(f"global final quality failure: {summary}")
    write_jsonl(OUT_PATH, final_rows)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
