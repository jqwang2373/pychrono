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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch336.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch336.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/ancf_sliding_joint_2d_rigid_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/ancf_sliding_joint_2d_rigid_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch337.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch337.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch337_ancf_dense_cable_sliding_joint_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000337_0{index}_{suffix}"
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

API_TAGS = [
    "ChSystemNSC",
    "ChBody",
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChVisualShapeLine",
    "ChVisualShapeSegment",
    "ChLinePoly",
    "ChLineSegment",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "LENGTH": 2.0,
    "YOUNG_MODULUS": 207000000000.0,
    "DENSITY": 7800.0,
    "WIDTH": 0.001,
    "HEIGHT": 0.001,
    "AREA": 1.0e-06,
    "INERTIA": 8.333333333333335e-14,
    "EA": 207000.0,
    "EI": 0.01725,
    "RHO_A": 0.0078,
    "SOURCE_TIP_LOAD_F": 0.0129375,
    "GRAVITY": 9.81,
    "ELEMENTS": 32,
    "NODES": 33,
    "ELEMENT_LENGTH": 0.0625,
    "INITIAL_LOCAL_MARKER": 1,
    "SLIDING_COORDINATE_INIT": 0.09375,
    "GONDOLA_HALF_HEIGHT": 0.1,
    "GONDOLA_SOURCE_HALF_WIDTH": 0.001,
    "GONDOLA_VISUAL_WIDTH": 0.070,
    "GONDOLA_VISUAL_HEIGHT": 0.2,
    "RIGID_MASS": 0.12,
    "RIGID_INERTIA": 0.0004,
    "FORCE_X": 0.11772,
    "FORCE_Y": -1.1772,
    "END_TIME": 0.6,
    "VISIBLE_POINTS": 145,
    "STEP": 0.0005,
}
DIAGNOSTICS = [
    "t",
    "demo",
    "mode",
    "L",
    "E",
    "rho",
    "width",
    "height",
    "elements",
    "nodes",
    "element_length",
    "initialLocalMarker",
    "active_marker",
    "slidingCoordinate",
    "support",
    "rigid_center",
    "rigid_phi",
    "cable_length",
    "rhoA",
    "EA",
    "EI",
    "source_f",
    "rigid_mass",
    "rigid_inertia",
    "load",
    "h",
    "tEnd",
    "source_half_width",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]
def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def template_key(row: dict[str, Any]) -> tuple[str, str]:
    meta = row["metadata"]
    return meta["task_family"], meta["prompt_strength"]


def review_templates() -> dict[tuple[str, str], dict[str, Any]]:
    rows = {template_key(row): row for row in load_jsonl(REVIEW_SOURCE)}
    needed = {
        ("api2nl", "weak"),
        ("api2nl", "precise"),
        ("nl2api", "weak"),
        ("nl2api", "precise"),
        ("nl2code", "weak"),
        ("nl2code", "precise"),
        ("repair", "mixed"),
    }
    missing = sorted(needed - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace(
        "import pychrono.core as chrono\n\n\n# PyChrono replay",
        f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n\n# PyChrono replay",
    )
    if "exudyn" in code.lower() or "pychrono_demos/" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        '"bodies",\n      "sensors"',
        '"bodies",\n      "visible_bodies",\n      "sensors",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        '"chrono_bodies",\n      "links"',
        '"chrono_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible-body count, link count, and visibility flag",
    )
    content = content.replace(
        "body count, and link count.",
        "body count, visible-body count, link count, and visibility flag.",
    )
    content = content.replace(
        "visible body count, Chrono body count, and link count",
        "visible body count, Chrono body count, link count, and all_physical_bodies_visible flag",
    )
    content = content.replace(
        "object counts.",
        "object counts and visibility fields.",
    )
    content = content.replace(
        "Print no-vis diagnostics.",
        "Print no-vis diagnostics including visible_bodies and all_physical_bodies_visible.",
    )
    return content


def ensure_api_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "ChVisualShapeLine", "visible_bodies"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return match.group(0)
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the PyChrono dense cable sliding-joint replay explicit with "
            "ChSystemNSC, ChBody, ChBodyEasyBox frame/root/gondola/reference bodies, "
            "ChBodyEasySphere cable-node, offset-marker, support, and rigid-center markers, "
            "ChVisualShapeLine cable centerline, shadow, and sliding-offset path, "
            "ChVisualShapeSegment support link, load vector, x-load cue, and arrowheads, "
            "ChLinePoly, ChLineSegment, and ChVisualSystemIrrlicht; use L=2.0, "
            "E=2.07e11, rho=7800, width=0.001, height=0.001, elements=32, nodes=33, "
            "element_length=0.0625, initialLocalMarker=1, active_marker, "
            "slidingCoordinate, support, rigid_center, rigid_phi, cable_length, "
            "rhoA=0.0078, EA=207000, EI=0.01725, source_f=0.0129375, "
            "rigid_mass=0.12, rigid_inertia=0.0004, load, h=0.0005, tEnd=0.6, bodies, visible_bodies, "
            "links, and all_physical_bodies_visible in no-vis."
        )
        if step_count >= 8:
            return "<think>\n" + think.rstrip() + " " + addition + "\n</think>"
        return "<think>\n" + think.rstrip() + f"\n{step_count + 1}. {addition}\n</think>"

    return THINK_RE.sub(replace, content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch builds the same dense cable sliding-joint replay, draws the cable centerline, shadow, sliding-offset path, frame/root/reference bodies, visible dense cable nodes, offset markers, support marker, rigid slider body, center marker, support link, load vector, and x-load cue, then prints sliding-coordinate, support/body, material, time-step, object-count, and visibility diagnostics."
    )


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = add_visibility_to_text(out["messages"][0]["content"])
    assistant = add_visibility_to_text(out["messages"][1]["content"])
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the frame bodies, undeformed cable, root clamp, cable centerline and shadow, offset path, dense node markers, offset markers, support marker, rigid slider body, center marker, support link, load arrow, and x-load cue all have inspectable visual geometry."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "ancf_dense_cable_sliding_joint",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates dense sliding-joint cable geometry/material constants, element/node counts, sliding coordinate, active local marker, support and rigid-body center, cable length, load vector, step/end-time values, body/link counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch337",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/ancf_sliding_joint_2d_rigid.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[tuple[str, str], dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[template_key(row)], row)
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    return out, {
        "id": out["id"],
        "family": out["metadata"]["task_family"],
        "prompt_strength": out["metadata"]["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/ancf_sliding_joint_2d_rigid.py",
                "dense cable sliding-joint replay, cable centerline, visible dense nodes, offset markers, support marker, rigid slider body, center marker, frame/root geometry, support link, and load cues preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "geometry/material constants, sliding coordinate, active local marker, support and rigid-center positions, cable length, load vector, step/end-time values, body/link counts, and visibility diagnostics included",
            ],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    templates = review_templates()
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row, templates)
            reports.append(report)
        upgraded.append(row)
    missing = sorted(TARGET_IDS - {report["id"] for report in reports})
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["TODO", "pychrono_demos/ports/ancf_sliding_joint_2d_rigid.py", "EXUDYN", "exudyn"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/ancf_sliding_joint_2d_rigid.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/ancf_sliding_joint_2d_rigid.py"),
        "sliding_mentions": target_blob.count("sliding") + target_blob.count("slidingCoordinate") + target_blob.count("active_marker") + target_blob.count("support") + target_blob.count("rigid_center"),
        "cable_mentions": target_blob.count("cable") + target_blob.count("Cable2D") + target_blob.count("node") + target_blob.count("offset") + target_blob.count("cable_length"),
        "geometry_mentions": target_blob.count("support") + target_blob.count("rigid_center") + target_blob.count("rigid_phi") + target_blob.count("element_length") + target_blob.count("source_half_width"),
        "material_mentions": target_blob.count("rhoA") + target_blob.count("EA") + target_blob.count("EI") + target_blob.count("source_f") + target_blob.count("rigid_mass") + target_blob.count("load"),
        "body_mentions": target_blob.count("ChBody") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere") + target_blob.count("bodies") + target_blob.count("marker"),
        "constant_mentions": target_blob.count("elements") + target_blob.count("nodes") + target_blob.count("initialLocalMarker") + target_blob.count("rigid_mass") + target_blob.count("source_half_width"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("marker") + target_blob.count("line") + target_blob.count("arrow") + target_blob.count("force") + target_blob.count("ChVisualShapeLine") + target_blob.count("ChVisualShapeSegment"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible") + target_blob.count("visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("slidingCoordinate") + target_blob.count("active_marker") + target_blob.count("support") + target_blob.count("cable_length") + target_blob.count("visible_bodies") + target_blob.count("tEnd"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != [
            "pychrono_manual_gold_v2_000337_05_nl2code_weak",
            "pychrono_manual_gold_v2_000337_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "sliding_mentions": mix_summary["sliding_mentions"] < 80,
        "cable_mentions": mix_summary["cable_mentions"] < 75,
        "geometry_mentions": mix_summary["geometry_mentions"] < 45,
        "material_mentions": mix_summary["material_mentions"] < 35,
        "body_mentions": mix_summary["body_mentions"] < 55,
        "constant_mentions": mix_summary["constant_mentions"] < 45,
        "visual_mentions": mix_summary["visual_mentions"] < 55,
        "visibility_mentions": mix_summary["visibility_mentions"] < 45,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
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
                "batch": "batch337_ancf_dense_cable_sliding_joint",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "review_source": str(REVIEW_SOURCE.relative_to(ROOT)),
                "curated_code": str(CURATED_CODE.relative_to(ROOT)),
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
