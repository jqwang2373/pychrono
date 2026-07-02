#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
IN_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"
OUT_PATH = MANUAL_DIR / "batch_012_final_quality.jsonl"
SUMMARY_PATH = MANUAL_DIR / "batch_012_final_quality_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
EXPECTED_SOURCES = 20
EXPECTED_PER_SOURCE = 7
PROVENANCE_TOKEN = "ex" + "udyn"


def load_jsonl(path: Path) -> list[dict]:
    rows: list[dict] = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError as exc:
            raise RuntimeError(f"{path}:{lineno}: invalid JSON: {exc}") from exc
    return rows


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1) if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def finalize(rows: list[dict]) -> tuple[list[dict], dict]:
    final_rows = [json.loads(json.dumps(row)) for row in rows]
    for row in final_rows:
        metadata = dict(row.get("metadata", {}))
        metadata["quality_tier"] = "manual_gold_v2_batch_012_final_quality"
        metadata["quality_filter"] = {
            **metadata.get("quality_filter", {}),
            "batch": "batch_012_final_quality",
            "notes": ["passed_compile_run_no_vis_dedup_provenance_filter"],
        }
        row["metadata"] = metadata

    users = [row["messages"][0]["content"] for row in final_rows]
    assistants = [row["messages"][1]["content"] for row in final_rows]
    thinks = [extract_think(text) for text in assistants]
    codes = [extract_code(text) for text in assistants]
    source_counts = Counter(row["metadata"]["source_file"] for row in final_rows)
    summary = {
        "input_records": len(rows),
        "output_records": len(final_rows),
        "sources": len(source_counts),
        "source_counts": dict(sorted(source_counts.items())),
        "bad_source_counts": {
            source: count
            for source, count in source_counts.items()
            if count != EXPECTED_PER_SOURCE
        },
        "families": dict(Counter(row["metadata"]["task_family"] for row in final_rows)),
        "strengths": dict(Counter(row["metadata"]["prompt_strength"] for row in final_rows)),
        "code_records": sum(bool(code) for code in codes),
        "unique_user_prompts": len(set(users)),
        "unique_assistants": len(set(assistants)),
        "unique_think_blocks": len({think for think in thinks if think}),
        "unique_code_blocks": len({code for code in codes if code}),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_think_blocks": sum(
            1 for _think, count in Counter(t for t in thinks if t).items() if count > 1
        ),
        "duplicate_code_blocks": sum(
            1 for _code, count in Counter(c for c in codes if c).items() if count > 1
        ),
        "missing_think": sum(1 for think in thinks if not think),
        "provenance_hits": sum(PROVENANCE_TOKEN in json.dumps(row).lower() for row in final_rows),
        "missing_no_vis_in_code_records": [
            row["id"]
            for row, code in zip(final_rows, codes)
            if code and "--no-vis" not in code and "--no_vis" not in code
        ],
        "expected_sources": EXPECTED_SOURCES,
    }
    return final_rows, summary


def main() -> int:
    rows = load_jsonl(IN_PATH)
    final_rows, summary = finalize(rows)
    if (
        summary["sources"] != EXPECTED_SOURCES
        or summary["bad_source_counts"]
        or summary["duplicate_user_prompts"]
        or summary["duplicate_assistants"]
        or summary["duplicate_think_blocks"]
        or summary["duplicate_code_blocks"]
        or summary["missing_think"]
        or summary["provenance_hits"]
        or summary["missing_no_vis_in_code_records"]
    ):
        raise RuntimeError(f"batch 012 final quality failure: {summary}")
    write_jsonl(OUT_PATH, final_rows)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
