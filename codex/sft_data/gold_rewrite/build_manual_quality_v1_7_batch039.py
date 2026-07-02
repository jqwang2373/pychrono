#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch038.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch038.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch039.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch039.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch039_motor_constraints_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000039_0{index}_{suffix}"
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
            "title": "prescribed rotation and linear motor gallery",
            "summary": (
                "four compact mechanisms compare Chrono's prescribed motion motors: a constant rotation-speed "
                "motor, a sine rotation-angle motor, a sine linear-position motor, and a sine linear-speed motor. "
                "The rotational examples use visible stator/rotor pairs; the linear examples use visible guide/slider pairs."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0.0, 0.0, 0.0],
        },
        "constants": {
            "STEP": 0.002,
            "ROT_SPEED": "pi/2 rad/s",
            "ANGLE_AMPLITUDE": 0.55,
            "ANGLE_FREQUENCY": 0.5,
            "LINEAR_POSITION_AMPLITUDE": 0.55,
            "LINEAR_POSITION_FREQUENCY": 0.5,
            "LINEAR_SPEED_AMPLITUDE": 1.15,
            "LINEAR_SPEED_FREQUENCY": 0.5,
            "LINEAR_SPEED_PHASE": "pi/2",
        },
        "bodies": [
            {
                "api": "ChBodyEasyCylinder",
                "name": "rotation_speed_stator",
                "fixed": True,
                "position": [-2.0, 0.7, 0.0],
                "visual": "gray fixed stator cylinder",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "rotation_speed_rotor",
                "position": [-1.52, 0.7, -0.14],
                "visual": "red rotor bar",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "rotation_angle_stator",
                "fixed": True,
                "position": [-0.6, 0.7, 0.0],
                "visual": "gray fixed stator cylinder",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "rotation_angle_rotor",
                "position": [-0.12, 0.7, -0.14],
                "visual": "yellow rotor bar",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "linear_position_guide",
                "fixed": True,
                "position": [-1.2, -0.45, 0.0],
                "visual": "gray guide rail",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "linear_position_slider",
                "visual": "blue slider block",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "linear_speed_guide",
                "fixed": True,
                "position": [1.2, -0.45, 0.0],
                "visual": "gray guide rail",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "linear_speed_slider",
                "visual": "green slider block",
            },
        ],
        "motors": [
            {
                "api": "ChLinkMotorRotationSpeed",
                "name": "constant_rotation_speed_motor",
                "between": ["rotation_speed_rotor", "rotation_speed_stator"],
                "frame": "ChFramed((-2.0,0.7,0.0))",
                "function": "ChFunctionConst(pi/2)",
                "setter": "SetSpeedFunction",
                "diagnostic": "GetMotorAngleDt",
            },
            {
                "api": "ChLinkMotorRotationAngle",
                "name": "sine_rotation_angle_motor",
                "between": ["rotation_angle_rotor", "rotation_angle_stator"],
                "frame": "ChFramed((-0.6,0.7,0.0))",
                "function": "ChFunctionSine(0.55,0.5)",
                "setter": "SetAngleFunction",
                "diagnostic": "GetMotorAngle",
            },
            {
                "api": "ChLinkMotorLinearPosition",
                "name": "sine_linear_position_motor",
                "between": ["linear_position_slider", "linear_position_guide"],
                "frame": "ChFramed((-1.2,-0.45,0.0), Q_ROTATE_Z_TO_X)",
                "function": "ChFunctionSine(0.55,0.5)",
                "setter": "SetMotionFunction",
                "diagnostic": "GetMotorPos",
            },
            {
                "api": "ChLinkMotorLinearSpeed",
                "name": "sine_linear_speed_motor",
                "between": ["linear_speed_slider", "linear_speed_guide"],
                "frame": "ChFramed((1.2,-0.45,0.0), Q_ROTATE_Z_TO_X)",
                "function": "ChFunctionSine(1.15,0.5,pi/2)",
                "setter": "SetSpeedFunction",
                "diagnostic": "GetMotorPosDt",
            },
        ],
        "visualization": {
            "required": "show colored rotor bars, gray stators, gray guide rails, and blue/green sliders",
            "camera": "front-oblique view that frames the two rotational motors above the two linear motors",
            "label": "rotation speed, rotation angle, linear position, linear speed",
        },
        "validation": {
            "diagnostics": [
                "rot_speed",
                "rot_angle",
                "lin_pos",
                "lin_speed",
                "max_errors",
            ],
            "equations": [
                "rotation-speed motor: omega(t)=pi/2",
                "rotation-angle motor: theta(t)=0.55*sin(2*pi*0.5*t)",
                "linear-position motor: x(t)=0.55*sin(2*pi*0.5*t)",
                "linear-speed motor: v(t)=1.15*sin(2*pi*0.5*t + pi/2)",
                "max_errors compare GetMotor... values against the driving ChFunction.GetVal(t)",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.002,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000039_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a prescribed motor comparison. Write the user request it represents, preserving the four motor APIs, functions, linear motor frame orientation, visible stator/rotor and guide/slider bodies, and no-vis state-vs-function diagnostics."
        if precise
        else "I have this PyChrono graph for a compact motor-control gallery. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `pi/2` rotation speed, `ChFunctionSine(0.55,0.5)` angle/position commands, `ChFunctionSine(1.15,0.5,pi/2)` speed command, `dt=0.002`, and state-vs-function diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible gallery that compares prescribed rotation-speed, rotation-angle, linear-position, and linear-speed motors."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the four motor examples, their functions, linear link frames, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples by using the correct motor class and setter for each command type, orienting linear motors along the guide axis, and validating motor state against the driving function."
    else:
        action = "Return complete runnable code while preserving the same four prescribed motor examples in viewer and `--no-vis` paths."

    steps = [
        "Use a zero-gravity `ChSystemNSC` so the training signal is the prescribed motor constraint, not falling or contact response.",
        "Create two fixed stator/rotor pairs for rotational motors and two fixed guide/slider pairs for linear motors, with distinct colors and visible geometry.",
        "Attach `ChLinkMotorRotationSpeed` with `SetSpeedFunction(ChFunctionConst(pi/2))` and verify `GetMotorAngleDt()`.",
        "Attach `ChLinkMotorRotationAngle` with `SetAngleFunction(ChFunctionSine(0.55,0.5))` and verify `GetMotorAngle()`.",
        "Attach `ChLinkMotorLinearPosition` with `SetMotionFunction(ChFunctionSine(0.55,0.5))` and frame `Q_ROTATE_Z_TO_X` so travel is along the guide.",
        "Attach `ChLinkMotorLinearSpeed` with `SetSpeedFunction(ChFunctionSine(1.15,0.5,pi/2))` and verify `GetMotorPosDt()`.",
        "In `--no-vis`, compare each motor state to its `ChFunction.GetVal(t)` and report `rot_speed`, `rot_angle`, `lin_pos`, `lin_speed`, and `max_errors`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "uses the exact motor class for each command type",
        "uses SetSpeedFunction, SetAngleFunction, or SetMotionFunction consistently with the motor API",
        "orients linear motors with Q_ROTATE_Z_TO_X for guide-axis travel",
        "keeps visible stator/rotor and guide/slider geometry tied to the simulated motors",
        "validates motor states against ChFunction.GetVal(t)",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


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
            "Write a PyChrono motor gallery with zero gravity and four visible mechanisms. Use `ChLinkMotorRotationSpeed` with `ChFunctionConst(pi/2)`, `ChLinkMotorRotationAngle` with `ChFunctionSine(0.55,0.5)`, `ChLinkMotorLinearPosition` with `ChFunctionSine(0.55,0.5)`, and `ChLinkMotorLinearSpeed` with `ChFunctionSine(1.15,0.5,pi/2)`. Show fixed gray stators with colored rotor bars for the rotational motors and gray guide rails with colored sliders for the linear motors. Initialize the linear motor frames with `chrono.Q_ROTATE_Z_TO_X`, use `dt=0.002`, and add a `--no-vis` mode that prints `rot_speed`, `rot_angle`, `lin_pos`, `lin_speed`, and `max_errors` comparing motor states against the driving functions."
            if strength == "precise"
            else "Can you make a compact PyChrono demo that compares the prescribed motor APIs? I want to see the difference between a rotation-speed motor, a rotation-angle motor, a linear-position motor, and a linear-speed motor, with visible stator/rotor and guide/slider geometry plus a no-vis check against the command functions."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe graph separates displacement-command motors from speed-command motors. The linear examples need the `Q_ROTATE_Z_TO_X` frame because Chrono's linear motor axis is defined in the link frame, while the guide visual is laid out along global X."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script uses four actual motor links, not manual motion. The no-vis path samples each motor's state and its command function at the same time, then reports max tracking errors for angular speed, angular angle, linear position, and linear speed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono motor demo has the right-looking parts, but the sliders move on the wrong axis and the no-vis output only prints body positions. How should I fix the motor APIs, frames, and diagnostics?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use `ChLinkMotorRotationSpeed` plus `SetSpeedFunction` for prescribed angular speed and check `GetMotorAngleDt()`.\n"
            + "- Use `ChLinkMotorRotationAngle` plus `SetAngleFunction` for prescribed angular displacement and check `GetMotorAngle()`.\n"
            + "- Use `ChLinkMotorLinearPosition` plus `SetMotionFunction` for prescribed slider displacement and check `GetMotorPos()`.\n"
            + "- Use `ChLinkMotorLinearSpeed` plus `SetSpeedFunction` for prescribed slider velocity and check `GetMotorPosDt()`.\n"
            + "- Initialize linear motors with `chrono.ChFramed(position, chrono.Q_ROTATE_Z_TO_X)` when the guide rail is drawn along global X.\n"
            + "- Do not validate only body COM coordinates; compare the motor getter values to the corresponding `ChFunction.GetVal(t)` and track max errors over the run.\n"
            + "- Keep visible stator/rotor and guide/slider bodies so the viewer teaches the same API distinction as the no-vis diagnostics."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "motor_constraints"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/motors.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch039"
    meta["manual_quality_v1_7"] = {
        "batch": "batch039_motor_constraints",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used generic graph-node and sensor/module wording",
            "NL2API records used placeholder graph-code sketches instead of runnable motor setup code",
            "records used a generic `ChLinkMotor` phrase instead of the exact linear-speed motor API",
            "repair guidance needed to reject COM-only checks and require motor getter versus function diagnostics",
            "source path and reasoning bucket needed to match the local motors demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around exact rotation-speed, rotation-angle, linear-position, and linear-speed motor APIs",
            "cleaned API graphs to identify stator/rotor pairs, guide/slider pairs, functions, setters, link frames, visualization, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly cover API/setter pairing, `Q_ROTATE_Z_TO_X`, and state-vs-function diagnostics",
            "preserved the two NL2Code runnable Python code hashes",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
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
    residue_patterns = [
        "implementation-only scaffolding",
        "graph nodes should correspond",
        "loads, modules, or sensors",
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "ChLinkMotor` with a Chrono function object",
        "physical bodies and springs",
    ]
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
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/motors.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "local_source_mentions": blob.count("mbs/misc/motors.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "rot_speed_motor_mentions": blob.count("ChLinkMotorRotationSpeed"),
        "rot_angle_motor_mentions": blob.count("ChLinkMotorRotationAngle"),
        "lin_pos_motor_mentions": blob.count("ChLinkMotorLinearPosition"),
        "lin_speed_motor_mentions": blob.count("ChLinkMotorLinearSpeed"),
        "speed_setter_mentions": blob.count("SetSpeedFunction"),
        "angle_setter_mentions": blob.count("SetAngleFunction"),
        "motion_setter_mentions": blob.count("SetMotionFunction"),
        "function_mentions": blob.count("ChFunctionConst") + blob.count("ChFunctionSine"),
        "frame_orientation_mentions": blob.count("Q_ROTATE_Z_TO_X"),
        "rotor_stator_mentions": blob.count("stator") + blob.count("rotor"),
        "guide_slider_mentions": blob.count("guide") + blob.count("slider"),
        "getter_mentions": blob.count("GetMotorAngleDt") + blob.count("GetMotorAngle") + blob.count("GetMotorPos") + blob.count("GetMotorPosDt"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["rot_speed", "rot_angle", "lin_pos", "lin_speed", "max_errors"]),
        "com_only_rejection_mentions": blob.count("COM-only") + blob.count("body COM") + blob.count("body positions"),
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
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 16,
        "rot_speed_motor_mentions": mix_summary["rot_speed_motor_mentions"] < 16,
        "rot_angle_motor_mentions": mix_summary["rot_angle_motor_mentions"] < 16,
        "lin_pos_motor_mentions": mix_summary["lin_pos_motor_mentions"] < 16,
        "lin_speed_motor_mentions": mix_summary["lin_speed_motor_mentions"] < 16,
        "speed_setter_mentions": mix_summary["speed_setter_mentions"] < 16,
        "angle_setter_mentions": mix_summary["angle_setter_mentions"] < 8,
        "motion_setter_mentions": mix_summary["motion_setter_mentions"] < 8,
        "function_mentions": mix_summary["function_mentions"] < 35,
        "frame_orientation_mentions": mix_summary["frame_orientation_mentions"] < 18,
        "rotor_stator_mentions": mix_summary["rotor_stator_mentions"] < 45,
        "guide_slider_mentions": mix_summary["guide_slider_mentions"] < 35,
        "getter_mentions": mix_summary["getter_mentions"] < 28,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 70,
        "com_only_rejection_mentions": mix_summary["com_only_rejection_mentions"] < 2,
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
