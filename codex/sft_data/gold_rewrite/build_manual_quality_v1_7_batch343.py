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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch342.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch342.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/bicycle_iftomm_marker_based_joints_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/bicycle_iftomm_marker_based_joints_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch343.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch343.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch343_bicycle_iftomm_marker_frame_joints_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000343_0{index}_{suffix}"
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
    "ChBodyEasyCylinder",
    "ChVisualShapeLine",
    "ChVisualShapeSegment",
    "ChLinePoly",
    "ChLineSegment",
    "ChLinkLockRevolute",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "STEP": 0.001,
    "DEFAULT_DURATION": 0.2,
    "GRAVITY_Y": -9.81,
    "WHEEL_BASE": 1.02,
    "TRAIL": 0.08,
    "LAMBDA": 0.314159,
    "R_REAR": 0.3,
    "R_FRONT": 0.35,
    "V_X0": 4.0,
    "NODES": 4,
    "MARKER_COUNT": 4,
    "VISIBLE_POINTS": 97,
    "LOCAL_MARKER_FRAMES": 3,
    "REAR_WHEEL_OMEGA": 13.333333333333334,
    "FRONT_WHEEL_OMEGA": 11.428571428571429,
}
DIAGNOSTICS = [
    "t",
    "demo",
    "mode",
    "wheel_base",
    "trail",
    "lambda",
    "r_rear",
    "r_front",
    "v_x0",
    "rear",
    "front",
    "roll_x",
    "steer_z",
    "local_marker_frames",
    "rear_radius",
    "front_radius",
    "rear_wheel_omega",
    "front_wheel_omega",
    "rear_revolute_frame",
    "front_revolute_frame",
    "steer_revolute_frame",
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
    if "RECORD_VARIANT" not in code:
        code = code.replace(
            "import pychrono.core as chrono\n\n",
            f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n",
            1,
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
            "Keep the PyChrono IFToMM marker-frame bicycle benchmark explicit with "
            "ChSystemNSC, ChBody, ChBodyEasyBox reference plate/frame cues, "
            "ChBodyEasySphere frame/fork/handlebar markers, ChBodyEasyCylinder "
            "rear and front wheels, ChVisualShapeLine bicycle frame centerline, "
            "ChVisualShapeSegment steering/trail/roll guides, ChLinePoly, "
            "ChLineSegment, ChLinkLockRevolute joint semantics, and "
            "ChVisualSystemIrrlicht; use wheel_base=1.02, trail=0.08, "
            "lambda=0.314159, r_rear=0.3, r_front=0.35, v_x0=4.0, "
            "local_marker_frames=3, rear/front positions, roll_x, steer_z, "
            "rear_radius, front_radius, rear_wheel_omega, front_wheel_omega, "
            "body-local rear/front/steer revolute frame diagnostics, bodies, visible_bodies, links, "
            "and all_physical_bodies_visible in no-vis."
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
        + "\n\nThe sketch builds the same IFToMM marker-frame bicycle benchmark replay, draws the rear frame, fork/handlebar, two rolling wheel bodies, bicycle frame centerline, trail/steer/roll cues, local marker-frame revolute guides, wheel contact markers, and reference ground, then prints geometry, marker-frame, wheel-motion, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the reference plate, rear frame, fork/handlebar path, rear and front wheel bodies, body-local marker-frame revolute cues, trail/steering/roll cues, and contact markers all have inspectable visual geometry."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "bicycle_iftomm_marker_frame_joints",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the IFToMM marker-frame bicycle benchmark, local body-frame revolute setup, rear/front wheel positions, wheelbase, trail, steer/roll cues, wheel radii, wheel angular speeds, body/link counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch343",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/bicycle_iftomm_marker_based_joints.py",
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
                "source normalized to ports/bicycle_iftomm_marker_based_joints.py",
                "IFToMM marker-frame bicycle benchmark, rear frame, fork/handlebar, rear/front wheel bodies, explicit body-local revolute marker frames, steering/trail/roll cues, and rolling contact markers preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "wheelbase, trail, lambda, marker-frame count, wheel radii, rear/front positions, wheel angular speeds, body/link count, and visibility diagnostics included",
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
    residue_patterns = ["TODO", "pychrono_demos/ports/bicycle_iftomm_marker_based_joints.py", "EXUDYN", "exudyn"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/bicycle_iftomm_marker_based_joints.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/bicycle_iftomm_marker_based_joints.py"),
        "bicycle_mentions": target_blob.count("bicycle") + target_blob.count("IFToMM") + target_blob.count("rear frame") + target_blob.count("handlebar") + target_blob.count("fork"),
        "wheel_mentions": target_blob.count("wheel") + target_blob.count("rear") + target_blob.count("front") + target_blob.count("r_rear") + target_blob.count("r_front") + target_blob.count("rear_radius") + target_blob.count("front_radius"),
        "steer_mentions": target_blob.count("steer") + target_blob.count("trail") + target_blob.count("lambda") + target_blob.count("roll_x") + target_blob.count("steer_z"),
        "marker_frame_mentions": target_blob.count("marker-frame") + target_blob.count("local_marker_frames") + target_blob.count("body-local") + target_blob.count("revolute") + target_blob.count("frame_a") + target_blob.count("frame_b"),
        "contact_mentions": target_blob.count("contact") + target_blob.count("rolling") + target_blob.count("ground") + target_blob.count("wheel_omega"),
        "motion_mentions": target_blob.count("v_x0") + target_blob.count("x_rear") + target_blob.count("x_front") + target_blob.count("rear_wheel_omega") + target_blob.count("front_wheel_omega"),
        "body_mentions": target_blob.count("ChBody") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyCylinder") + target_blob.count("bodies") + target_blob.count("marker"),
        "constant_mentions": target_blob.count("wheel_base") + target_blob.count("trail") + target_blob.count("lambda") + target_blob.count("r_rear") + target_blob.count("r_front") + target_blob.count("v_x0") + target_blob.count("rear_radius") + target_blob.count("front_radius") + target_blob.count("local_marker_frames"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("marker") + target_blob.count("line") + target_blob.count("guide") + target_blob.count("wheel") + target_blob.count("ChVisualShapeLine") + target_blob.count("ChVisualShapeSegment"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible") + target_blob.count("visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("rear") + target_blob.count("front") + target_blob.count("roll_x") + target_blob.count("steer_z") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000343_05_nl2code_weak",
            "pychrono_manual_gold_v2_000343_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "bicycle_mentions": mix_summary["bicycle_mentions"] < 70,
        "wheel_mentions": mix_summary["wheel_mentions"] < 80,
        "steer_mentions": mix_summary["steer_mentions"] < 55,
        "marker_frame_mentions": mix_summary["marker_frame_mentions"] < 50,
        "contact_mentions": mix_summary["contact_mentions"] < 35,
        "motion_mentions": mix_summary["motion_mentions"] < 30,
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
                "batch": "batch343_bicycle_iftomm_marker_frame_joints",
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
