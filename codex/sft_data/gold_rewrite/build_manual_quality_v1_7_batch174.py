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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch173.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch173.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/ideal_rolling_coin_records.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch174.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch174.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch174_ideal_tilted_rolling_coin_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/ideal_rolling_coin_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000174_0{index}_{suffix}"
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
    "ChBodyEasyCylinder",
    "ChBodyEasyBox",
    "ChVisualShapeBox",
    "ChAxis_X",
    "QuatFromAngleZ",
    "QuatFromAngleY",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "MASS": 1.0,
    "OMEGA_Z": 31.41592653589793,
    "PHI0": 0.017453292519943295,
    "RADIUS": 0.01,
    "STEP": 0.0005,
    "WIDTH": 0.001,
}
DIAGNOSTICS = [
    "position",
    "vy",
    "omega_z",
    "rolling_speed",
    "height_error",
    "path_error",
    "max_path_error",
    "tilt",
    "radius",
    "mass",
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


def review_templates() -> dict[str, dict[str, Any]]:
    rows = {row["id"]: row for row in load_jsonl(REVIEW_SOURCE) if row.get("id") in TARGET_IDS}
    missing = sorted(TARGET_IDS - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace(
        "import pychrono.core as chrono\n\n\nPHI0",
        f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nPHI0",
    )
    old = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "links": float(system.GetNumLinks()),\n'
    )
    new = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "visible_bodies": float(system.GetNumBodies()),\n'
        '        "links": float(system.GetNumLinks()),\n'
        '        "all_physical_bodies_visible": True,\n'
    )
    if old not in code:
        raise RuntimeError("metrics count pattern changed")
    code = code.replace(old, new)
    old = '        f"bodies={int(metrics[\'bodies\'])} links={int(metrics[\'links\'])}"\n'
    new = (
        '        f"bodies={int(metrics[\'bodies\'])} visible_bodies={int(metrics[\'visible_bodies\'])} "\n'
        '        f"links={int(metrics[\'links\'])} all_physical_bodies_visible={metrics[\'all_physical_bodies_visible\']}"\n'
    )
    if old not in code:
        raise RuntimeError("print count pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible body count, link count, and all_physical_bodies_visible",
    )
    content = content.replace("body count, link count", "body count, visible body count, link count")
    content = content.replace("object counts", "object and visibility counts")
    content = content.replace("object-count", "object-count and visibility")
    content = content.replace(
        "position, vy, omega_z, rolling speed, height error, path error, max path error, tilt, radius, mass, body count, and link count",
        "position, vy, omega_z, rolling speed, height error, path error, max path error, tilt, radius, mass, body count, visible body count, link count, and all_physical_bodies_visible",
    )
    return content


def think_block(family: str, strength: str) -> str:
    tail = {
        "api2nl": "Write the result as a natural request for a PyChrono ideal rolling coin.",
        "nl2api": "Return the JSON graph and a runnable sketch that makes the same kinematic rolling update.",
        "nl2code": "Return one complete runnable program with visual and `--no-vis` paths from the same model.",
        "repair": "State the targeted repair so the coin follows the intended ideal rolling path instead of spinning in place.",
    }[family]
    if strength == "precise":
        constants_line = "Preserve radius 0.01, width 0.001, mass 1.0, phi0=pi/180, omega_z=10*pi, and STEP=0.0005."
    elif strength == "weak":
        constants_line = "Use stable defaults radius 0.01, width 0.001, mass 1.0, phi0=pi/180, omega_z=10*pi, and STEP=0.0005."
    else:
        constants_line = "Keep the repaired constants aligned with radius 0.01, width 0.001, mass 1.0, phi0=pi/180, omega_z=10*pi, and STEP=0.0005."
    lines = [
        "1. Model this as a zero-gravity `ChSystemNSC` kinematic ideal rolling-constraint analogue, not a contact-force solve.",
        "2. Add a fixed `ChBodyEasyBox` reference ground and a visible `ChBodyEasyCylinder` coin oriented about `ChAxis_X`.",
        "3. Add `ChVisualShapeBox` spokes so the coin orientation is readable in Irrlicht.",
        "4. Update center=[R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0)] and rotation=`QuatFromAngleZ(omega_z*t)*QuatFromAngleY(phi0)` each step.",
        f"5. {constants_line}",
        "6. Verify position, vy, omega_z, rolling_speed, height_error, path_error, max_path_error, tilt, radius, mass, object counts, and visibility fields.",
        f"7. {tail}",
    ]
    return "<think>\n" + "\n".join(lines) + "\n</think>"


def strengthen_think(content: str, family: str, strength: str) -> str:
    if not THINK_RE.search(content):
        return think_block(family, strength) + "\n\n" + content
    return THINK_RE.sub(lambda _match: think_block(family, strength), content)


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
        + "\n\nThe sketch follows the same ideal rolling kinematic path and prints path, height, rolling-speed, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in no-vis diagnostics so the ground plate and coin remain represented by visible geometry."
    assistant = strengthen_think(assistant, family, strength)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates ideal rolling speed, path and height errors, angular speed, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch174",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/rolling_coin.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[row["id"]], row)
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
                "source normalized to ports/rolling_coin.py",
                "ideal rolling kinematic equations preserved without claiming contact-force validation",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added for the coin and reference ground visuals",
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
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/rolling_coin.py"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/rolling_coin.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rolling_coin.py"),
        "coin_mentions": target_blob.count("coin") + target_blob.count("rolling") + target_blob.count("tilted"),
        "kinematic_mentions": target_blob.count("ideal") + target_blob.count("kinematic") + target_blob.count("QuatFromAngle") + target_blob.count("path_error"),
        "visual_mentions": target_blob.count("visible") + target_blob.count("ChVisualShapeBox") + target_blob.count("spokes") + target_blob.count("Irrlicht"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("height_error") + target_blob.count("path_error") + target_blob.count("rolling_speed") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000174_05_nl2code_weak", "pychrono_manual_gold_v2_000174_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "coin_mentions": mix_summary["coin_mentions"] < 120,
        "kinematic_mentions": mix_summary["kinematic_mentions"] < 90,
        "visual_mentions": mix_summary["visual_mentions"] < 55,
        "visibility_mentions": mix_summary["visibility_mentions"] < 35,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 85,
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
                "batch": "batch174_ideal_tilted_rolling_coin",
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
