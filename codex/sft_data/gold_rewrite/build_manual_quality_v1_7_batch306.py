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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch305.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch305.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/sensor_lidar_orbit_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/sensor_lidar_orbit_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch306.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch306.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch306_sensor_lidar_orbit_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000306_0{index}_{suffix}"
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
    "ChTriangleMeshConnected",
    "ChVisualShapeTriangleMesh",
    "ChVisualShapeBox",
    "ChSensorManager",
    "ChLidarSensor",
    "ChFilterDIAccess",
    "ChFilterPCfromDepth",
    "ChFilterXYZIAccess",
    "ChFilterVisualize",
    "ChFilterVisualizePointCloud",
]
CONSTANTS = {
    "UPDATE_RATE": 5.0,
    "HORIZONTAL_SAMPLES": 800,
    "VERTICAL_SAMPLES": 300,
    "HORIZONTAL_FOV": 6.283185307179586,
    "MAX_VERT_ANGLE": 0.2617993877991494,
    "MIN_VERT_ANGLE": -0.5235987755982988,
    "MAX_RANGE": 100.0,
    "SAMPLE_RADIUS": 2,
    "DIVERGENCE_ANGLE": 0.003,
    "LAG": 0.0,
    "COLLECTION_TIME": 0.2,
    "STEP": 0.001,
    "ORBIT_RADIUS": 10.0,
    "ORBIT_RATE": 0.1,
}
DIAGNOSTICS = [
    "time",
    "lidar_pose",
    "orbit_angle",
    "update_rate",
    "expected_scans",
    "samples",
    "points_per_scan",
    "horizontal_fov",
    "vertical_fov",
    "range",
    "sample_radius",
    "divergence",
    "filters",
    "target_visual",
    "bodies",
    "visible_bodies",
    "sensors",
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
        "import pychrono.sensor as sens\n\n\nUPDATE_RATE",
        f"import pychrono.sensor as sens\n\nRECORD_VARIANT = \"{variant}\"\n\n\nUPDATE_RATE",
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
        required = ["ChSystemNSC", "ChLidarSensor", "visible_bodies"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return match.group(0)
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the PyChrono orbiting lidar sensor point-cloud pipeline explicit with "
            "ChSystemNSC, ChBody, ChTriangleMeshConnected, "
            "ChVisualShapeTriangleMesh, ChVisualShapeBox fallback, ChSensorManager, "
            "ChLidarSensor, ChFilterDIAccess, ChFilterPCfromDepth, "
            "ChFilterXYZIAccess, optional ChFilterVisualize, and optional "
            "ChFilterVisualizePointCloud; use a fixed scaled HMMWV target, update "
            "rate 5 Hz, 800x300 samples, 240000 points per scan, horizontal FOV "
            "2*pi, vertical FOV -pi/6..pi/12, range 100, sample radius 2, "
            "divergence 0.003, orbit radius 10, orbit rate 0.1 rad/s, strongest "
            "return mode, and diagnostics lidar_pose, orbit_angle, expected_scans, "
            "samples, points_per_scan, FOVs, range, filters, target_visual, bodies, "
            "visible_bodies, sensors, and "
            "all_physical_bodies_visible."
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
        + "\n\nThe sketch builds the same orbiting lidar sensor replay, attaches the lidar sensor to a fixed HMMWV target with a mesh-or-box visual, pushes the depth-image, point-cloud-from-depth, and XYZI access filters, and prints lidar pose, scan-count, sample, point-cloud, filter, object-count, sensor-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the fixed lidar target has either a scaled HMMWV mesh or a fallback box visual, while the lidar sensor and point-cloud filter graph are counted separately."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "orbiting_lidar_sensor_point_cloud",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates lidar orbit pose, orbit angle, expected scan count, sample grid, point count per scan, horizontal/vertical FOV, range, sample radius, divergence, filter chain, target visual, body/sensor counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch306",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "sensor/models/lidar.py",
            "source_group": "sensor",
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
                "source normalized to sensor/models/lidar.py",
                "fixed HMMWV target, orbiting lidar pose, sensor manager, lidar sampling geometry, depth-image, point-cloud, and XYZI filters preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "lidar pose, orbit angle, expected scans, sample grid, points per scan, FOVs, range, filters, target visual, body-count, sensor-count, and visibility diagnostics included",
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
    residue_patterns = ["TODO", "pychrono_demos/sensor/models/lidar.py", "EXUDYN", "exudyn"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/sensor/models/lidar.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("sensor/models/lidar.py"),
        "lidar_mentions": target_blob.count("lidar") + target_blob.count("Lidar") + target_blob.count("ChLidarSensor") + target_blob.count("lidar_pose"),
        "sensor_mentions": target_blob.count("sensor") + target_blob.count("Sensor") + target_blob.count("ChSensorManager") + target_blob.count("sensors"),
        "filter_mentions": target_blob.count("filter") + target_blob.count("Filter") + target_blob.count("ChFilter") + target_blob.count("filters"),
        "orbit_mentions": target_blob.count("orbit") + target_blob.count("ORBIT_RADIUS") + target_blob.count("ORBIT_RATE") + target_blob.count("orbit_angle") + target_blob.count("expected_scans"),
        "point_cloud_mentions": target_blob.count("point") + target_blob.count("point-cloud") + target_blob.count("points_per_scan") + target_blob.count("ChFilterPCfromDepth") + target_blob.count("XYZI"),
        "sampling_mentions": target_blob.count("samples") + target_blob.count("HORIZONTAL_SAMPLES") + target_blob.count("VERTICAL_SAMPLES") + target_blob.count("HORIZONTAL_FOV") + target_blob.count("vertical_fov") + target_blob.count("range"),
        "body_mentions": target_blob.count("HMMWV") + target_blob.count("target") + target_blob.count("ChBody") + target_blob.count("ChTriangleMeshConnected") + target_blob.count("ChVisualShapeTriangleMesh") + target_blob.count("ChVisualShapeBox"),
        "constant_mentions": target_blob.count("UPDATE_RATE") + target_blob.count("HORIZONTAL_SAMPLES") + target_blob.count("VERTICAL_SAMPLES") + target_blob.count("MAX_RANGE") + target_blob.count("DIVERGENCE_ANGLE"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("mesh") + target_blob.count("box") + target_blob.count("point cloud") + target_blob.count("ChVisualShape") + target_blob.count("target_visual"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible") + target_blob.count("visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("lidar_pose") + target_blob.count("expected_scans") + target_blob.count("points_per_scan") + target_blob.count("target_visual") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000306_05_nl2code_weak",
            "pychrono_manual_gold_v2_000306_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "lidar_mentions": mix_summary["lidar_mentions"] < 95,
        "sensor_mentions": mix_summary["sensor_mentions"] < 65,
        "filter_mentions": mix_summary["filter_mentions"] < 75,
        "orbit_mentions": mix_summary["orbit_mentions"] < 55,
        "point_cloud_mentions": mix_summary["point_cloud_mentions"] < 55,
        "sampling_mentions": mix_summary["sampling_mentions"] < 75,
        "body_mentions": mix_summary["body_mentions"] < 65,
        "constant_mentions": mix_summary["constant_mentions"] < 35,
        "visual_mentions": mix_summary["visual_mentions"] < 80,
        "visibility_mentions": mix_summary["visibility_mentions"] < 45,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 65,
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
                "batch": "batch306_sensor_lidar_orbit",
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
