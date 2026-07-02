#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch016.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch016.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch017.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch017.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch017_angle_motor_double_pendulum_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000017_0{index}_{suffix}"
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


def graph_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return match.group(1).strip()


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono controlled double-pendulum graph. Write the user request it represents, preserving the two angle motors, sinusoidal target functions, constants, visuals, and no-vis angle diagnostics."
        if precise
        else "I have this PyChrono graph for a two-link pendulum driven by angle motors. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=1.0`, `WIDTH=0.055`, `MASS=1.0`, gravity `[0,-9.81,0]`, `OMEGA=0.5`, `STEP=0.001`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a two-link pendulum whose base and middle joints track sinusoidal angle targets, with visible links and headless angle-error checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates both links, both `ChLinkMotorRotationAngle` joints, sine target functions, markers, and diagnostics."
    elif family == "repair":
        action = "Repair records that use passive revolute joints or speed motors by restoring two angle motors with the requested position functions."
    else:
        action = "Return complete runnable code while preserving the same controlled double pendulum in both viewer and `--no-vis` paths."

    steps = [
        "Build a `ChSystemNSC` with gravity `[0,-9.81,0]`, a fixed ground body, and a visible support marker at the base pivot.",
        "Create two visible `ChBodyEasyBox` links with `LENGTH=1.0`, `WIDTH=0.055`, `MASS=1.0`, and endpoint markers.",
        "Use `ChLinkMotorRotationAngle` at the base pivot to prescribe `phi0_ref=+0.5*pi*sin(0.5*pi*t)`.",
        "Use a second `ChLinkMotorRotationAngle` between the links to prescribe `rel_ref=-0.5*pi*sin(0.5*pi*t)`.",
        "Represent each target with `ChFunctionSine`, not a passive revolute joint, manual pose update, or speed-only motor.",
        "Verify `motor_count`, `phi0`, `relative_angle`, `desired_angles`, `angle_errors`, and `tip_position` in `--no-vis`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math

import pychrono.core as chrono

LENGTH = 1.0
WIDTH = 0.055
MASS = 1.0
GRAVITY = 9.81
OMEGA = 0.5
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["motor_count", "phi0", "relative_angle", "desired_angles", "angle_errors", "tip_position"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def desired_angle(sign, time):
    return sign * 0.5 * math.pi * math.sin(OMEGA * math.pi * time)


def desired_angle_function(sign):
    return chrono.ChFunctionSine(sign * 0.5 * math.pi, 0.5 * OMEGA)


def yaw_z(body):
    q = body.GetRot()
    return math.atan2(
        2.0 * (q.e0 * q.e3 + q.e1 * q.e2),
        1.0 - 2.0 * (q.e2 * q.e2 + q.e3 * q.e3),
    )


def add_marker(body, local, tint):
    marker = chrono.ChVisualShapeSphere(0.045)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_link(name, center, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(center)
    body.GetVisualShape(0).SetColor(tint)
    add_marker(body, vec(-0.5 * LENGTH, 0, 0), color(0.05, 0.05, 0.05))
    add_marker(body, vec(0.5 * LENGTH, 0, 0), color(0.96, 0.82, 0.08))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("controlled_double_pendulum_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    support = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    support.SetName("fixed_support_marker")
    support.SetFixed(True)
    support.SetPos(vec(-0.5, 0.0, 0.0))
    support.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(support)

    upper = make_link("controlled_upper_link", vec(0.0, 0.0, 0.0), color(0.10, 0.35, 0.90))
    lower = make_link("controlled_lower_link", vec(1.0, 0.0, 0.0), color(0.88, 0.16, 0.10))
    system.AddBody(upper)
    system.AddBody(lower)

    motor0 = chrono.ChLinkMotorRotationAngle()
    motor0.SetName("absolute_angle_motor")
    motor0.Initialize(upper, ground, chrono.ChFramed(vec(-0.5, 0.0, 0.0), chrono.QUNIT))
    motor0.SetAngleFunction(desired_angle_function(+1.0))
    system.AddLink(motor0)

    motor1 = chrono.ChLinkMotorRotationAngle()
    motor1.SetName("relative_angle_motor")
    motor1.Initialize(lower, upper, chrono.ChFramed(vec(0.5, 0.0, 0.0), chrono.QUNIT))
    motor1.SetAngleFunction(desired_angle_function(-1.0))
    system.AddLink(motor1)
    return system, {"upper": upper, "lower": lower, "motors": [motor0, motor1]}


def diagnostics(system, objects):
    upper = objects["upper"]
    lower = objects["lower"]
    phi0 = yaw_z(upper)
    phi1 = yaw_z(lower)
    relative = phi1 - phi0
    time = system.GetChTime()
    tip = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    desired0 = desired_angle(+1.0, time)
    desired_relative = desired_angle(-1.0, time)
    return {
        "phi0": phi0,
        "relative": relative,
        "desired0": desired0,
        "desired_relative": desired_relative,
        "error0": phi0 - desired0,
        "error_relative": relative - desired_relative,
        "tip": tip,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    data = diagnostics(system, objects)
    tip = data["tip"]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"motor_count={len(objects['motors'])} phi0={data['phi0']:+.6f} "
        f"relative_angle={data['relative']:+.6f} "
        f"desired_angles=({data['desired0']:+.6f},{data['desired_relative']:+.6f}) "
        f"angle_errors=({data['error0']:+.3e},{data['error_relative']:+.3e}) "
        f"tip_position=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f})"
    )


if __name__ == "__main__":
    main()'''


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    user = after["messages"][0]["content"]
    assistant = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(user, precise=strength == "precise")
        final = (
            "Write a PyChrono two-link controlled pendulum with `LENGTH=1.0`, `WIDTH=0.055`, `MASS=1.0`, gravity `[0,-9.81,0]`, and `dt=0.001`. Use `ChLinkMotorRotationAngle` at the base and between the links, with targets `+0.5*pi*sin(0.5*pi*t)` and `-0.5*pi*sin(0.5*pi*t)`. Show a support marker, visible blue/red links with end markers, and make `--no-vis` print motor count, measured base and relative angles, desired angles, angle errors, and tip position."
            if strength == "precise"
            else "Can you build a PyChrono controlled double pendulum with two visible links and angle motors at the base and middle joint? I want sinusoidal target angles, visible endpoint markers, and a no-vis report comparing measured angles with the targets."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThe two motors are position drivers. A passive revolute joint, manual pose update, or speed-only motor would not satisfy the requested angle-tracking behavior."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the control contract explicit: the base and relative joints are `ChLinkMotorRotationAngle` constraints driven by sine functions, and the no-vis path reports measured angles, desired angles, tracking errors, and the lower-link tip position."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace passive revolute joints with two `ChLinkMotorRotationAngle` constraints.\n"
            + "- Drive the base motor with `phi0_ref=+0.5*pi*sin(0.5*pi*t)` and the relative motor with `rel_ref=-0.5*pi*sin(0.5*pi*t)`.\n"
            + "- Keep `LENGTH=1.0`, `WIDTH=0.055`, `MASS=1.0`, gravity `[0,-9.81,0]`, and `STEP=0.001`.\n"
            + "- Preserve visible blue/red links, endpoint markers, and a support marker so the control geometry is inspectable.\n"
            + "- In `--no-vis`, require `motor_count=2`, measured `phi0`, measured `relative_angle`, `desired_angles`, `angle_errors`, and `tip_position`.\n"
            + "- Reject the repair if it only animates the links manually, uses speed-only motors, or omits angle-error diagnostics."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "motion_functions"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch017"
    meta["manual_quality_v1_7"] = {
        "batch": "batch017_angle_motor_double_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches created a placeholder sphere and a speed motor instead of the two angle-position motors",
            "think blocks used generic motor wording instead of the actual angle-position motor API and sine position functions",
            "repair guidance needed to reject passive revolute joints, manual pose updates, and speed-only motor substitutions",
            "reasoning domain bucket was generic instead of motion-function specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around the two visible links, base and relative angle motors, sine targets, endpoint markers, and angle-error diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for both links, both angle motors, `ChFunctionSine` targets, markers, and no-vis tracking diagnostics",
            "made the repair record reject passive joints, manual animation, speed-only motors, and missing angle-error diagnostics",
            "preserved the two nl2code runnable Python code hashes",
            "corrected the reasoning domain bucket",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant),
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
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row)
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
        "placeholder_sphere_mentions": blob.count("visible_sphere_from_graph"),
        "speed_motor_mentions": blob.count("ChLinkMotorRotationSpeed"),
        "generic_motor_mentions": blob.count("`ChLinkMotor`"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "visible_sphere_from_graph",
                "ChLinkMotorRotationSpeed",
                "`ChLinkMotor`",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "manual motion",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "angle_motor_mentions": blob.count("ChLinkMotorRotationAngle"),
        "function_sine_mentions": blob.count("ChFunctionSine"),
        "desired_angles_mentions": blob.count("desired_angles"),
        "angle_errors_mentions": blob.count("angle_errors"),
        "relative_angle_mentions": blob.count("relative_angle"),
        "tip_position_mentions": blob.count("tip_position"),
        "motor_count_mentions": blob.count("motor_count"),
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
        "placeholder_sphere_mentions": mix_summary["placeholder_sphere_mentions"] != 0,
        "speed_motor_mentions": mix_summary["speed_motor_mentions"] != 0,
        "generic_motor_mentions": mix_summary["generic_motor_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "angle_motor_mentions": mix_summary["angle_motor_mentions"] < 20,
        "function_sine_mentions": mix_summary["function_sine_mentions"] < 10,
        "desired_angles_mentions": mix_summary["desired_angles_mentions"] < 10,
        "angle_errors_mentions": mix_summary["angle_errors_mentions"] < 10,
        "relative_angle_mentions": mix_summary["relative_angle_mentions"] < 10,
        "tip_position_mentions": mix_summary["tip_position_mentions"] < 10,
        "motor_count_mentions": mix_summary["motor_count_mentions"] < 10,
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
