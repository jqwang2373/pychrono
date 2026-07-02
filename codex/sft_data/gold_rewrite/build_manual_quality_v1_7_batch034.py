#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch033.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch033.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch034.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch034.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch034_rolling_spinning_friction_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000034_0{index}_{suffix}"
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


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def clean_graph() -> str:
    graph = {
        "mechanism": {
            "title": "rolling and spinning friction comparison rows",
            "summary": (
                "ten blue contact spheres roll across a fixed floor with increasing rolling friction, "
                "while ten yellow spheres spin in place with increasing spinning friction."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "solver": "ChSolver.Type_APGD",
            "gravity": [0.0, -9.81, 0.0],
        },
        "constants": {
            "COUNT": 10,
            "RADIUS": 0.5,
            "DENSITY": 1000.0,
            "BASE_FRICTION": 0.4,
            "FLOOR_ROLLING_FRICTION": 1.0,
            "FLOOR_SPINNING_FRICTION": 1.0,
            "ROLLING_FRICTION": "i/10*0.05 -> 0.0..0.045",
            "SPINNING_FRICTION": "i/10*0.02 -> 0.0..0.018",
            "INITIAL_ROLLING_WZ": -10.0,
            "INITIAL_ROLLING_VX": 5.0,
            "INITIAL_SPINNING_WY": 20.0,
            "STEP": 0.005,
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "fixed_friction_comparison_floor",
                "fixed": True,
                "collision": True,
                "size": [22.0, 0.2, 15.0],
                "position": [0.0, -0.6, 0.0],
                "material": {
                    "api": "ChContactMaterialNSC",
                    "friction": 0.4,
                    "rolling_friction": 1.0,
                    "spinning_friction": 1.0,
                },
                "visual": "wide gray collision floor",
            },
            {
                "api": "ChBodyEasySphere",
                "name": "rolling_sphere[i]",
                "count": 10,
                "radius": 0.5,
                "density": 1000.0,
                "collision": True,
                "position": "(-7,0,-5+i*RADIUS*2.5)",
                "material": {
                    "api": "ChContactMaterialNSC",
                    "friction": 0.4,
                    "rolling_friction": "i/10*0.05",
                    "spinning_friction": 0.0,
                },
                "initial_velocity": [5.0, 0.0, 0.0],
                "initial_angular_velocity": [0.0, 0.0, -10.0],
                "visual": "blue row",
            },
            {
                "api": "ChBodyEasySphere",
                "name": "spinning_sphere[i]",
                "count": 10,
                "radius": 0.5,
                "density": 1000.0,
                "collision": True,
                "position": "(-8,1,-5+i*RADIUS*2.5)",
                "material": {
                    "api": "ChContactMaterialNSC",
                    "friction": 0.4,
                    "rolling_friction": 0.0,
                    "spinning_friction": "i/10*0.02",
                },
                "initial_angular_velocity": [0.0, 20.0, 0.0],
                "visual": "yellow row",
            },
        ],
        "visualization": {
            "required": "show the floor plus both sphere rows with different colors",
            "labels": [
                "rolling friction increases along blue row",
                "spinning friction increases along yellow row",
            ],
            "camera": "view both long z rows from above and behind",
        },
        "validation": {
            "diagnostics": [
                "rolling_count",
                "spinning_count",
                "rolling_vx_first_last",
                "rolling_wz_first_last",
                "spinning_wy_first_last",
                "rolling_x_range",
                "avg_speed_drops",
                "friction_ranges",
            ],
            "equations": [
                "INITIAL_LINSPEED=INITIAL_ANGSPEED*RADIUS=5.0",
                "rolling_friction_i=(i/10)*0.05",
                "spinning_friction_i=(i/10)*0.02",
                "speed_drop=mean(initial speeds)-mean(final speeds)",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.005,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000034_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a rolling/spinning friction comparison. Write the user request it represents, preserving the per-sphere material coefficients, Bullet/APGD contact setup, row colors, and no-vis speed diagnostics."
        if precise
        else "I have this PyChrono graph for two rows of contact spheres with different rolling and spinning friction. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `COUNT=10`, `RADIUS=0.5`, base friction `0.4`, rolling coefficients `(i/10)*0.05`, spinning coefficients `(i/10)*0.02`, initial `vx=5`, `wz=-10`, `wy=20`, APGD, `dt=0.005`, colors, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible rolling-versus-spinning friction demo with headless speed-drop checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the floor, both sphere rows, independent contact materials, visualization labels, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair weak examples by replacing shared materials with per-sphere `ChContactMaterialNSC` objects and verifying both coefficient ranges in `--no-vis`."
    else:
        action = "Return complete runnable code while preserving the same rolling/spinning friction row model in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC`, Bullet collision, APGD solver, and gravity `(0,-9.81,0)` for an NSC contact-friction comparison.",
        "Create a fixed colliding floor with `ChContactMaterialNSC` base friction `0.4`, rolling friction `1.0`, and spinning friction `1.0`.",
        "For each of 10 blue rolling spheres, allocate its own `ChContactMaterialNSC` and set `SetRollingFriction((i/10)*0.05)` before `ChBodyEasySphere` construction.",
        "Initialize the rolling row with `vx=10*0.5=5` and `omega_z=-10` so translational and angular speed decay can be compared.",
        "For each of 10 yellow spinning spheres, allocate its own material and set `SetSpinningFriction((i/10)*0.02)` with initial `omega_y=20`.",
        "Keep collision and visualization enabled for every sphere, color the rows distinctly, and label which coefficient increases along each row.",
        "In `--no-vis`, print row counts, first/last rolling `vx/wz`, first/last spinning `wy`, rolling x range, average speed drops, and coefficient ranges.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(after["messages"][0]["content"], precise=strength == "precise")
        final = (
            "Write a PyChrono rolling/spinning friction demo using `ChSystemNSC`, Bullet collision, APGD solver, and `dt=0.005`. Add a fixed colliding floor with base friction 0.4, rolling friction 1.0, and spinning friction 1.0. Create 10 visible blue `ChBodyEasySphere` rolling spheres of radius 0.5 and density 1000, each with its own `ChContactMaterialNSC` where `SetRollingFriction((i/10)*0.05)`, initial `vx=5`, and initial `omega_z=-10`. Create 10 visible yellow spinning spheres with per-sphere `SetSpinningFriction((i/10)*0.02)` and initial `omega_y=20`. Support `--no-vis --duration --step`, label which coefficient increases along each row, and print `rolling_count`, `spinning_count`, `rolling_vx_first_last`, `rolling_wz_first_last`, `spinning_wy_first_last`, `rolling_x_range`, `avg_speed_drops`, and `friction_ranges`."
            if strength == "precise"
            else "Can you build a PyChrono contact demo with two rows of spheres: one blue row that rolls with increasing rolling friction and one yellow row that spins in place with increasing spinning friction? I want to see both rows clearly and have a no-vis check that reports `rolling_count`, `spinning_count`, first/last row speeds, `avg_speed_drops`, and the friction ranges."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe important API detail is material ownership: each sphere gets its own `ChContactMaterialNSC`. A shared material would erase the coefficient sweep and make the row comparison physically meaningless."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The model checks the actual contact-friction sweep, not just the colors: the blue row varies rolling friction, the yellow row varies spinning friction, and the no-vis output compares first/last row speeds plus average speed drops. A shared material would be a regression because every sphere would inherit the same final coefficient."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A rolling/spinning friction demo has the right sphere rows, but every sphere reuses the same contact material, so the coefficient sweep is fake. What should I repair and how should I verify it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Do not reuse one `ChContactMaterialNSC` for all spheres when the training signal is a coefficient sweep.\n"
            + "- In the blue rolling row, allocate a fresh material per sphere and call `SetRollingFriction((i/10)*0.05)` before constructing that sphere.\n"
            + "- In the yellow spinning row, allocate a fresh material per sphere and call `SetSpinningFriction((i/10)*0.02)` before constructing that sphere.\n"
            + "- Keep collision enabled on the floor and all spheres; row color alone is not a physical friction change.\n"
            + "- Preserve `ChSystemNSC`, Bullet collision, APGD solver, `--no-vis`, `--duration`, and `--step`.\n"
            + "- Verify with `rolling_count`, `spinning_count`, first/last `vx/wz` and `wy`, `avg_speed_drops`, and printed coefficient ranges; reject the repair if all spheres still share a material or only the visuals differ."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "rolling_spinning_friction"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/friction.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch034"
    meta["manual_quality_v1_7"] = {
        "batch": "batch034_rolling_spinning_friction",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count residue",
            "NL2API records used generic placeholder graph code instead of runnable rolling/spinning friction setup",
            "records did not emphasize that every sphere needs an independent contact material for coefficient variation",
            "repair guidance needed to reject visual-only row differences and shared-material sweeps",
            "source path and reasoning bucket needed to match the local friction demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around Bullet/APGD NSC contact, per-sphere `ChContactMaterialNSC`, rolling/spinning coefficient ranges, row visualization, and no-vis speed diagnostics",
            "cleaned NL2API graphs to identify the fixed floor, rolling row, spinning row, materials, constants, visualization labels, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject shared contact material and visual-only coefficient changes",
            "preserved the two NL2Code runnable Python code hashes",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def target_blob(rows: list[dict[str, Any]]) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows if row.get("id") in TARGET_IDS)


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 2 more",
                "plus 3 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "body_from_graph",
                "fixed_reference",
                "visible_sphere_from_graph",
                "choose ChContactMaterialNSC",
                "contact_material_note",
                "contact count, rebound speed",
            ]
        ),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/friction.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/friction.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "apgd_mentions": blob.count("Type_APGD") + blob.count("APGD"),
        "material_mentions": blob.count("ChContactMaterialNSC"),
        "independent_material_mentions": blob.count("own `ChContactMaterialNSC`") + blob.count("fresh material") + blob.count("own material") + blob.count("independent contact material"),
        "rolling_friction_mentions": blob.count("SetRollingFriction") + blob.count("rolling friction"),
        "spinning_friction_mentions": blob.count("SetSpinningFriction") + blob.count("spinning friction"),
        "row_visual_mentions": blob.count("blue row") + blob.count("yellow row") + blob.count("row colors") + blob.count("label"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["rolling_count", "spinning_count", "rolling_vx_first_last", "rolling_wz_first_last", "spinning_wy_first_last", "avg_speed_drops", "friction_ranges"]),
        "shared_material_rejection_mentions": blob.count("shared material") + blob.count("reuse one `ChContactMaterialNSC`") + blob.count("all spheres still share a material"),
        "visual_only_rejection_mentions": blob.count("visual-only") + blob.count("row color alone") + blob.count("only the visuals differ"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    for report in mix_reports:
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]:
            raise RuntimeError(f"unexpected non-NL2API code hash change: {report['id']}")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": bool(mix_summary["non_nl2api_code_hash_changes"]),
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 16,
        "bullet_mentions": mix_summary["bullet_mentions"] < 10,
        "apgd_mentions": mix_summary["apgd_mentions"] < 10,
        "material_mentions": mix_summary["material_mentions"] < 32,
        "independent_material_mentions": mix_summary["independent_material_mentions"] < 10,
        "rolling_friction_mentions": mix_summary["rolling_friction_mentions"] < 45,
        "spinning_friction_mentions": mix_summary["spinning_friction_mentions"] < 45,
        "row_visual_mentions": mix_summary["row_visual_mentions"] < 20,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 70,
        "shared_material_rejection_mentions": mix_summary["shared_material_rejection_mentions"] < 5,
        "visual_only_rejection_mentions": mix_summary["visual_only_rejection_mentions"] < 3,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
