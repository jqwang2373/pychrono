#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch034.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch034.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch035.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch035.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch035_gear_constraint_train_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000035_0{index}_{suffix}"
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
            "title": "constraint-based epicyclic and bevel gear train",
            "summary": (
                "a motorized gear A drives planet gear B through an ideal gear constraint, "
                "gear B meshes with a fixed internal ring C represented by the truss, "
                "and gear A also drives side bevel gear D without tooth collision."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0.0, 0.0, 0.0],
            "timestepper": "ChTimestepper.Type_EULER_IMPLICIT_PROJECTED",
        },
        "constants": {
            "RAD_A": 2.0,
            "RAD_B": 4.0,
            "RAD_C": "2*RAD_B+RAD_A = 10.0",
            "RAD_D": 5.0,
            "MOTOR_SPEED": 6.0,
            "STEP": 0.001,
            "GEAR_AB_RATIO": "RAD_A/RAD_B = 0.5",
            "GEAR_BC_RATIO": "RAD_B/RAD_C = 0.4",
            "GEAR_AD_RATIO": 1.0,
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "fixed_gear_train_truss",
                "fixed": True,
                "size": [20.0, 10.0, 2.0],
                "position": [0.0, 0.0, 3.0],
                "visual": "gray support frame",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "epicyclic_carrier_bar",
                "fixed": False,
                "size": [8.0, 1.5, 1.0],
                "position": [3.0, 0.0, 0.0],
                "visual": "blue rotating carrier",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "motorized_gear_A",
                "axis": "ChAxis_Y body cylinder rotated by QuatFromAngleX(pi/2)",
                "radius": 2.0,
                "thickness": 0.5,
                "position": [0.0, 0.0, -1.0],
                "visual": "red input gear plus shaft visual",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "planet_gear_B",
                "axis": "parallel to gear A",
                "radius": 4.0,
                "thickness": 0.4,
                "position": [6.0, 0.0, -1.0],
                "visual": "blue planet gear on carrier",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "bevel_gear_D",
                "axis": "horizontal shaft via QuatFromAngleZ(pi/2)",
                "radius": 5.0,
                "thickness": 0.8,
                "position": [-10.0, 0.0, -9.0],
                "visual": "yellow side bevel gear",
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "carrier_revolute_on_truss",
                "between": ["fixed_gear_train_truss", "epicyclic_carrier_bar"],
                "frame": "ChFramed((0,0,0), QUNIT)",
            },
            {
                "api": "ChLinkMotorRotationSpeed",
                "name": "gear_A_speed_motor",
                "between": ["motorized_gear_A", "fixed_gear_train_truss"],
                "speed_function": "ChFunctionConst(6.0)",
            },
            {
                "api": "ChLinkLockRevolute",
                "name": "gear_B_revolute_on_carrier",
                "between": ["planet_gear_B", "epicyclic_carrier_bar"],
                "frame": "ChFramed((RAD_A+RAD_B,0,0), QUNIT)",
            },
            {
                "api": "ChLinkLockGear",
                "name": "external_gear_A_to_B",
                "between": ["motorized_gear_A", "planet_gear_B"],
                "ratio": "RAD_A/RAD_B",
                "shaft_frames": "both shafts use QuatFromAngleX(-pi/2)",
                "enforce_phase": True,
            },
            {
                "api": "ChLinkLockGear",
                "name": "internal_gear_B_to_fixed_ring_C",
                "between": ["planet_gear_B", "fixed_gear_train_truss"],
                "ratio": "RAD_B/RAD_C",
                "shaft_frames": "gear B uses QuatFromAngleX(-pi/2); ring frame is offset at (0,0,-4)",
                "epicyclic": True,
            },
            {
                "api": "ChLinkLockRevolute",
                "name": "gear_D_revolute_on_truss",
                "between": ["bevel_gear_D", "fixed_gear_train_truss"],
                "frame": "ChFramed((-10,0,-9), QuatFromAngleY(pi/2))",
            },
            {
                "api": "ChLinkLockGear",
                "name": "bevel_gear_A_to_D",
                "between": ["motorized_gear_A", "bevel_gear_D"],
                "ratio": 1.0,
                "shaft_frames": "both frames use offset (0,-7,0) and QuatFromAngleX(-pi/2)",
            },
        ],
        "visualization": {
            "required": "show gray truss, blue carrier, red gear A, blue gear B, yellow gear D, and shaft cues",
            "label": "gear constraints, no tooth collision",
            "camera": "oblique view from (12,15,-20) toward the gear train",
        },
        "validation": {
            "diagnostics": [
                "motor_angle",
                "omega_a",
                "omega_carrier",
                "omega_b",
                "omega_d",
                "bevel_error",
                "constraint_norms",
                "ratios",
            ],
            "equations": [
                "gear_ab ratio = RAD_A/RAD_B = 0.5",
                "gear_bc ratio = RAD_B/RAD_C = 0.4 and SetEpicyclic(True)",
                "gear_ad ratio = 1.0",
                "bevel_error = omega_d - omega_a",
                "constraint_norms = ||GetConstraintViolation()|| for AB, BC, AD",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.001,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000035_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for an ideal gear-constraint train. Write the user request it represents, preserving the motor, revolute shaft supports, gear ratios, epicyclic internal ring, bevel gear, and no-vis constraint diagnostics."
        if precise
        else "I have this PyChrono graph for a visible gear train that uses constraints instead of tooth collision. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `RAD_A=2`, `RAD_B=4`, `RAD_C=10`, `RAD_D=5`, motor speed `6`, ratios `0.5/0.4/1.0`, `SetEpicyclic(True)`, shaft frames, `dt=0.001`, and constraint diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible ideal gear train with a motor, epicyclic stage, bevel side gear, and headless ratio checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the truss, carrier, gear bodies, motor, revolute supports, gear constraints, shaft frames, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair weak examples by replacing decorative or tooth-contact coupling with `ChLinkLockGear`, adding revolute supports, setting shaft frames, and validating ratio residuals."
    else:
        action = "Return complete runnable code while preserving the ideal gear-constraint train in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with zero gravity and projected implicit stepping for a rigid ideal-gear constraint demo.",
        "Create visible rigid bodies: fixed gray truss, blue carrier bar, red motorized gear A, blue planet gear B, and yellow bevel gear D.",
        "Drive gear A against the truss with `ChLinkMotorRotationSpeed` and `ChFunctionConst(6.0)`.",
        "Support the carrier, gear B, and gear D with `ChLinkLockRevolute` frames before adding gear constraints.",
        "Use `ChLinkLockGear` for A-B with `SetTransmissionRatio(RAD_A/RAD_B)` and `SetEnforcePhase(True)`; align both shaft frames with `QuatFromAngleX(-pi/2)`.",
        "Use another `ChLinkLockGear` for B against the fixed ring C represented by the truss, set `SetTransmissionRatio(RAD_B/RAD_C)`, and call `SetEpicyclic(True)`.",
        "Add the A-D bevel gear constraint with ratio `1.0`, keep the viewer clear, and do not rely on tooth collision for the coupling.",
        "In `--no-vis`, print `motor_angle`, `omega_a`, `omega_carrier`, `omega_b`, `omega_d`, `bevel_error`, `constraint_norms`, and `ratios`. " + action,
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
            "Write a PyChrono gear-constraint demo with zero gravity and projected implicit stepping. Use a fixed gray `ChBodyEasyBox` truss, a blue rotating carrier, gear A as a red `ChBodyEasyCylinder` of radius 2 driven by `ChLinkMotorRotationSpeed` at 6 rad/s, gear B as a blue radius-4 planet gear on the carrier, the fixed truss as internal ring C with radius 10, and a yellow side bevel gear D of radius 5. Add revolute supports for the carrier, gear B, and gear D. Couple A-B with `ChLinkLockGear` ratio 0.5, `SetFrameShaft1`/`SetFrameShaft2`, and phase enforcement; couple B-C with ratio 0.4, shaft frames, and `SetEpicyclic(True)`; couple A-D with ratio 1.0 and bevel shaft frames. Support `--no-vis --duration --step` with `dt=0.001` and print `motor_angle`, `omega_a`, `omega_carrier`, `omega_b`, `omega_d`, `bevel_error`, `constraint_norms`, and `ratios`."
            if strength == "precise"
            else "Can you make a PyChrono demo where a motorized gear drives an epicyclic gear train and a side bevel gear using ideal gear constraints instead of tooth collision? I want visible gear cylinders, shaft supports, `SetFrameShaft1`/`SetFrameShaft2` on the gear links, and a no-vis report for angular speeds, ratios, bevel error, and gear-constraint residuals."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe key modeling point is that the cylinders are readable visuals; the kinematic coupling comes from `ChLinkLockGear`, shaft frames, transmission ratios, and `SetEpicyclic(True)` for the internal ring."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script models ideal gears with constraints rather than tooth collision. The no-vis path checks the motor speed, carrier/gear angular speeds, bevel mismatch, constraint norms, and the three configured ratios."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A gear demo draws cylinders for the gears, but the shafts are not supported consistently and the coupling is only visual or tooth-contact based. How should I repair it so it is a real PyChrono gear-constraint model?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the gear cylinders as visuals, but do not use tooth collision or animation-only rotation as the coupling.\n"
            + "- Add `ChLinkMotorRotationSpeed` with `ChFunctionConst(6.0)` for gear A against the fixed truss.\n"
            + "- Add `ChLinkLockRevolute` supports for the carrier, gear B on the carrier, and gear D on the truss before adding the gear constraints.\n"
            + "- For A-B, create `ChLinkLockGear`, set both shaft frames with `SetFrameShaft1` and `SetFrameShaft2` using `QuatFromAngleX(-pi/2)`, call `SetTransmissionRatio(RAD_A/RAD_B)`, and enable phase enforcement.\n"
            + "- For the internal ring C, initialize the gear link between gear B and the fixed truss, set `SetTransmissionRatio(RAD_B/RAD_C)`, and call `SetEpicyclic(True)`.\n"
            + "- For the side bevel gear, add the A-D `ChLinkLockGear` with ratio `1.0` and the correct offset shaft frames.\n"
            + "- Verify with `--no-vis` diagnostics for `motor_angle`, `omega_a`, `omega_carrier`, `omega_b`, `omega_d`, `bevel_error`, `constraint_norms`, and `ratios`; reject the repair if only visuals move or constraint residuals are not reported."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "gear_constraints"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/gears.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch035"
    meta["manual_quality_v1_7"] = {
        "batch": "batch035_gear_constraint_train",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained FEA/deformable/template wording for a rigid gear-constraint demo",
            "think blocks had placeholder plus-count diagnostics",
            "NL2API records used generic placeholder graph code instead of runnable gear-constraint setup",
            "repair guidance needed to reject tooth-contact and visual-only coupling and require shaft frames plus `SetEpicyclic(True)`",
            "source path and reasoning bucket needed to match the local gear constraint demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChLinkLockGear`, `ChLinkMotorRotationSpeed`, revolute shaft supports, shaft frames, transmission ratios, and no-vis constraint diagnostics",
            "cleaned NL2API graphs to identify truss, carrier, gears A/B/D, internal ring C, all constraints, ratios, visuals, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject visual-only or tooth-contact coupling and missing internal-ring epicyclic setup",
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
                "deformable PyChrono model",
                "Visualize deformation",
                "mesh shape",
                "nodes/elements",
                "companion rigid bodies",
                "driver position, speed, and follow error",
                "body_from_graph",
                "fixed_reference",
                "visible_box_from_graph",
                "gear_from_graph",
            ]
        ),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/gears.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"'),
        "local_source_mentions": blob.count("mbs/misc/gears.py"),
        "gear_constraint_mentions": blob.count("ChLinkLockGear") + blob.count("gear constraint"),
        "motor_mentions": blob.count("ChLinkMotorRotationSpeed") + blob.count("ChFunctionConst"),
        "revolute_mentions": blob.count("ChLinkLockRevolute") + blob.count("revolute"),
        "shaft_frame_mentions": blob.count("SetFrameShaft1") + blob.count("SetFrameShaft2") + blob.count("shaft frames"),
        "ratio_mentions": blob.count("SetTransmissionRatio") + blob.count("ratios") + blob.count("ratio"),
        "epicyclic_mentions": blob.count("SetEpicyclic(True)") + blob.count("epicyclic"),
        "bevel_mentions": blob.count("bevel"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["motor_angle", "omega_a", "omega_carrier", "omega_b", "omega_d", "bevel_error", "constraint_norms", "ratios"]),
        "tooth_collision_rejection_mentions": blob.count("tooth collision") + blob.count("tooth-contact"),
        "visual_only_rejection_mentions": blob.count("visual-only") + blob.count("only visuals move") + blob.count("animation-only"),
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
        "gear_constraint_mentions": mix_summary["gear_constraint_mentions"] < 58,
        "motor_mentions": mix_summary["motor_mentions"] < 22,
        "revolute_mentions": mix_summary["revolute_mentions"] < 40,
        "shaft_frame_mentions": mix_summary["shaft_frame_mentions"] < 34,
        "ratio_mentions": mix_summary["ratio_mentions"] < 58,
        "epicyclic_mentions": mix_summary["epicyclic_mentions"] < 24,
        "bevel_mentions": mix_summary["bevel_mentions"] < 30,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 85,
        "tooth_collision_rejection_mentions": mix_summary["tooth_collision_rejection_mentions"] < 10,
        "visual_only_rejection_mentions": mix_summary["visual_only_rejection_mentions"] < 4,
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
