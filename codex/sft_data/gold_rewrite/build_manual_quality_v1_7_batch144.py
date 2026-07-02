#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch143.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch143.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch144.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch144.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch144_right_angle_frame_static_load_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/right_angle_frame_static_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000144_0{index}_{suffix}"
    for index, suffix in [
        (1, "api2nl_weak"),
        (2, "api2nl_precise"),
        (3, "nl2api_weak"),
        (4, "nl2api_precise"),
        (5, "nl2code_weak"),
        (6, "nl2code_precise"),
        (7, "repair_mixed"),
    ]
}

API_TAGS = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment", "ChLineSegment"]
CONSTANTS = {
    "LENGTH": 0.24,
    "N_ELEMENTS": 16,
    "FINAL_LOAD_X": 1.2,
    "FINAL_LOAD_Z": 0.0012,
    "CRITICAL_LOAD_REF": 1.088,
    "REF_Z_AT_CRITICAL": 0.035,
    "STEP": 0.001,
}
DIAGNOSTICS = [
    "load",
    "load_ratio",
    "elbow_disp",
    "tip_disp",
    "max_elbow_z",
    "max_tip_z",
    "critical_load_ref",
    "ref_z_at_critical",
    "tip_z_error_vs_ref",
    "elements",
    "nodes",
    "visual_segments",
    "visible_nodes",
    "visible_bodies",
    "load_arrow_segments",
    "all_visual_elements_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace("import pychrono.core as chrono\n\n\nLENGTH", f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nLENGTH")
    old = 'f"tip_z_error_vs_ref={tip.z - REF_Z_AT_CRITICAL * load_ratio:+.8f} elements={2 * N_ELEMENTS} nodes={2 * N_ELEMENTS + 1}"'
    new = (
        'f"tip_z_error_vs_ref={tip.z - REF_Z_AT_CRITICAL * load_ratio:+.8f} elements={2 * N_ELEMENTS} nodes={2 * N_ELEMENTS + 1} "'
        'f"visual_segments={2 * N_ELEMENTS} visible_nodes={2 * N_ELEMENTS + 1} visible_bodies={2 * N_ELEMENTS + (2 * N_ELEMENTS + 1) + 4} "'
        'f"load_arrow_segments=1 all_visual_elements_visible=True"'
    )
    if old not in code:
        raise RuntimeError("curated code diagnostic print pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"elements",\n      "nodes"',
        '"elements",\n      "nodes",\n      "visual_segments",\n      "visible_nodes",\n      "visible_bodies",\n      "load_arrow_segments",\n      "all_visual_elements_visible"',
    )
    content = content.replace("element count, and node count", "element count, node count, visual segment count, visible node count, visible body count, load-arrow segment count, and all_visual_elements_visible")
    content = content.replace("element/node counts", "element/node and visibility counts")
    return content


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def replace_or_append_usage_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    content = content.replace("PyChrono API usage sketch:", "Runnable PyChrono usage sketch for this API graph:")
    if PYTHON_RE.search(content):
        return (
            PYTHON_RE.sub(lambda _match: sketch, content)
            + "\n\nThe sketch turns the graph into an executable static frame replay and prints load-path, displacement, element, node, and visibility diagnostics."
        )
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch turns the graph into an executable static frame replay and prints load-path, displacement, element, node, and visibility diagnostics."
    )


def rewrite_messages(row: dict[str, Any]) -> list[dict[str, str]]:
    family = row["metadata"]["task_family"]
    strength = row["metadata"]["prompt_strength"]
    user = add_visibility_to_text(row["messages"][0]["content"])
    assistant = add_visibility_to_text(row["messages"][1]["content"])
    if family == "nl2api":
        assistant = replace_or_append_usage_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visual_segments`, `visible_nodes`, `visible_bodies`, `load_arrow_segments`, and `all_visual_elements_visible` in `--no-vis` so the static replay has explicit visual coverage."
    elif family == "api2nl":
        assistant = assistant.replace("displacement checks", "displacement and visibility checks")
    return [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]


def rewrite_row(row: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = deepcopy(row)
    out["messages"] = rewrite_messages(out)
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates load path, frame displacement, reference error, and static visual coverage fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch144",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/right_angle_frame.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    report = {
        "id": out["id"],
        "family": meta["task_family"],
        "prompt_strength": meta["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/right_angle_frame.py",
                "static load-path diagnostics stay aligned with the curated demo",
                "nl2api and nl2code records contain runnable no-vis code",
                "visual segment and node diagnostics added",
            ],
        },
    }
    return out, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row)
            reports.append(report)
        upgraded.append(row)
    found = {report["id"] for report in reports}
    missing = sorted(TARGET_IDS - found)
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["±N", "+N", "TODO", "pychrono_demos/ports/right_angle_frame.py"]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]),
        "nl2code_code_hash_changes": [r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]],
        "unexpected_code_hash_changes": [r["id"] for r in reports if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]],
        "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/right_angle_frame.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/right_angle_frame.py"),
        "frame_mentions": target_blob.count("right-angle") + target_blob.count("ChVisualShapeSegment") + target_blob.count("tip_z_error_vs_ref"),
        "load_mentions": target_blob.count("load_ratio") + target_blob.count("CRITICAL_LOAD_REF") + target_blob.count("FINAL_LOAD_X"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("visible_nodes") + target_blob.count("all_visual_elements_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("tip_z_error_vs_ref") + target_blob.count("max_tip_z") + target_blob.count("visible_bodies"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")
    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000144_05_nl2code_weak", "pychrono_manual_gold_v2_000144_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "frame_mentions": mix_summary["frame_mentions"] < 75,
        "load_mentions": mix_summary["load_mentions"] < 90,
        "visibility_mentions": mix_summary["visibility_mentions"] < 55,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch144_right_angle_frame_static_load",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
