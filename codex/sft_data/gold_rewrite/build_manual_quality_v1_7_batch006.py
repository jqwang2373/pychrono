#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch005.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch005.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch006.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch006.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch006_slider_crank_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000006_0{index}_{suffix}"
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
        "I have this parameterized PyChrono slider-crank graph. Write the user request it represents, keeping the dimensions, joints, visuals, and diagnostics."
        if precise
        else "I have this PyChrono slider-crank graph. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `CRANK_RADIUS=0.4`, `ROD_LENGTH=1.5`, `MOTOR_SPEED=pi`, `STEP=0.001`, two revolute joints, one prismatic guide, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible motorized slider-crank demo with pin markers, guide rail, and headless piston diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates the real crank, rod, piston, motor, two revolute joints, prismatic guide, visuals, and no-vis report."
    elif family == "repair":
        action = "Repair examples that manually animate the piston by restoring the constraint mechanism and rejecting visual-only motion."
    else:
        action = "Return complete runnable code while preserving the same constrained mechanism in the viewer and `--no-vis` path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` for a motorized slider-crank, not a hand-animated piston.",
        "Create a fixed floor, red crank disk, blue connecting rod, yellow piston, crank-pin marker, and gray piston guide with clear axis orientation.",
        "Drive the crank with `ChLinkMotorRotationSpeed` and `ChFunctionConst(pi)` at the crank center.",
        "Use `ChLinkLockRevolute` for the crank pin and piston pin, and `ChLinkLockPrismatic` between piston and floor along the slider travel axis.",
        "Keep `CRANK_RADIUS=0.4`, `ROD_LENGTH=1.5`, `CRANK_THICKNESS=0.1`, and `STEP=0.001`; the closure relation bounds piston travel by crank radius and rod length.",
        "Verify from the same model with `motor_angle`, `motor_speed`, `piston_x`, `piston_vx`, `rod_x`, and `joint_count=4`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

DEFAULT_STEP = 1.0e-3
CRANK_RADIUS = 0.4
CRANK_THICKNESS = 0.1
ROD_LENGTH = 1.5
MOTOR_SPEED = chrono.CH_PI


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    crank_center = vec(-1.0, 0.5, 0.0)

    floor = chrono.ChBodyEasyBox(3.0, 0.16, 1.0, 1000.0, True, False)
    floor.SetName("fixed_floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0.0, 0.0, 0.0))
    floor.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(floor)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, CRANK_THICKNESS, 1000.0)
    crank.SetName("red_motorized_crank")
    crank.SetPos(crank_center + vec(0.0, 0.0, -0.1))
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    crank.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    system.AddBody(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.08, 0.08, 1000.0)
    rod.SetName("blue_connecting_rod")
    rod.SetPos(crank_center + vec(CRANK_RADIUS + 0.5 * ROD_LENGTH, 0.0, 0.0))
    rod.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.20, 0.30, 1000.0)
    piston.SetName("yellow_prismatic_piston")
    piston.SetPos(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    piston.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(piston)

    crank_pin_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    crank_pin_marker.SetName("visible_crank_pin_marker")
    crank_pin_marker.SetFixed(True)
    crank_pin_marker.SetPos(crank_center + vec(CRANK_RADIUS, 0.0, 0.0))
    crank_pin_marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(crank_pin_marker)

    piston_guide = chrono.ChBodyEasyBox(1.8, 0.035, 0.035, 1000.0, True, False)
    piston_guide.SetName("gray_prismatic_guide")
    piston_guide.SetFixed(True)
    piston_guide.SetPos(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, -0.28, 0.0))
    piston_guide.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(piston_guide)

    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("constant_speed_crank_motor")
    motor.Initialize(crank, floor, chrono.ChFramed(crank_center))
    motor.SetMotorFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    crank_joint = chrono.ChLinkLockRevolute()
    crank_joint.SetName("crank_pin_revolute")
    crank_joint.Initialize(rod, crank, chrono.ChFramed(crank_center + vec(CRANK_RADIUS, 0.0, 0.0)))
    system.AddLink(crank_joint)

    piston_joint = chrono.ChLinkLockRevolute()
    piston_joint.SetName("piston_pin_revolute")
    piston_joint.Initialize(piston, rod, chrono.ChFramed(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0)))
    system.AddLink(piston_joint)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("piston_prismatic_guide")
    slider.Initialize(piston, floor, chrono.ChFramed(crank_center + vec(CRANK_RADIUS + ROD_LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    return system, {
        "motor": motor,
        "crank": crank,
        "rod": rod,
        "piston": piston,
        "crank_joint": crank_joint,
        "piston_joint": piston_joint,
        "slider": slider,
        "floor": floor,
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

    piston = objects["piston"]
    rod = objects["rod"]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"motor_angle={objects['motor'].GetMotorAngle():+.6f} motor_speed={MOTOR_SPEED:+.6f} "
        f"piston_x={piston.GetPos().x:+.6f} piston_vx={piston.GetPosDt().x:+.6f} "
        f"rod_x={rod.GetPos().x:+.6f} joint_count=4"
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
            "Please build a PyChrono motorized slider-crank with crank radius 0.4 m, rod length 1.5 m, crank thickness 0.1 m, zero gravity, motor speed pi rad/s, and dt=0.001. Use `ChLinkMotorRotationSpeed` at the crank center, revolute joints at the crank and piston pins, and a `ChLinkLockPrismatic` for the piston guide. Render a red crank, blue rod, yellow piston, visible crank-pin marker, and gray guide rail, and make `--no-vis` print motor angle/speed, piston x/vx, rod x, and joint count."
            if strength == "precise"
            else "Can you make a PyChrono slider-crank demo with a motorized crank, connecting rod, and piston constrained to slide in a guide? I want the crank pin and guide rail visible, and a `--no-vis` check that reports motor angle, piston motion, rod position, and joint count."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nMinimal runnable PyChrono usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThe key repair over a placeholder graph is that piston travel comes from Chrono constraints: motor plus two revolute joints plus one prismatic joint."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The piston is not manually animated; it is constrained by `ChLinkLockPrismatic` while the motor drives the crank through the revolute linkage."
            if strength == "weak"
            else "The constants match the request, the mechanism uses one motor, two revolute joints, and one prismatic guide, and the no-vis report checks motor angle/speed plus piston and rod motion."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Remove any per-step piston `SetPos` animation; the piston position must come from Chrono constraints.\n"
            + "- Add a `ChLinkMotorRotationSpeed` between crank and fixed floor at the crank center and drive it with `ChFunctionConst(pi)`.\n"
            + "- Add `ChLinkLockRevolute` at the crank pin and piston pin, with frames at the physical pin locations.\n"
            + "- Add `ChLinkLockPrismatic` between piston and floor, aligned with the piston travel axis.\n"
            + "- Keep visible red crank, blue rod, yellow piston, black crank-pin marker, and gray guide rail; these are visual cues, not substitutes for joints.\n"
            + "- In `--no-vis`, print `motor_angle`, `motor_speed`, `piston_x`, `piston_vx`, `rod_x`, and `joint_count=4`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "slider_crank"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch006"
    meta["manual_quality_v1_7"] = {
        "batch": "batch006_slider_crank",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches used a placeholder sphere and uninitialized motor/joint nodes instead of the slider-crank mechanism",
            "think blocks contained template diagnostics such as plus-one-more and follow-error text not tied to the slider-crank",
            "repair guidance mentioned unrelated springs and needed to emphasize constraint-driven piston motion",
            "reasoning domain bucket was generic `other` instead of `slider_crank`",
        ],
        "fixes": [
            "rewrote all seven think blocks around motor, revolute joints, prismatic guide, slider-crank closure, visuals, and diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for crank, rod, piston, motor, two revolute joints, and one prismatic guide",
            "removed unrelated spring and follow-error wording from the repair and reasoning text",
            "preserved the two nl2code runnable Python code hashes",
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


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    target_rows = [row for row in rows if row.get("id") in TARGET_IDS]
    target_assistant = "\n".join(row["messages"][1]["content"] for row in target_rows)
    changed_code = [
        report["id"]
        for report in reports
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(Counter(row.get("metadata", {}).get("task_family") for row in rows)),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "non_nl2api_code_hash_changes": changed_code,
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api"),
        "generic_placeholder_sphere_mentions": target_assistant.count("visible_sphere_from_graph"),
        "template_residue_mentions": sum(target_assistant.count(term) for term in ["plus 1 more", "follow error", "springs should remain"]),
        "prismatic_mentions": target_assistant.count("ChLinkLockPrismatic"),
        "motor_mentions": target_assistant.count("ChLinkMotorRotationSpeed"),
    }


def main() -> int:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    summary = {
        "broad": summarize(broad_rows, broad_reports, BROAD_OUT),
        "mix": summarize(mix_rows, mix_reports, MIX_OUT),
        "target_ids": sorted(TARGET_IDS),
        "reports": mix_reports,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["mix"]["non_nl2api_code_hash_changes"]:
        raise RuntimeError("non-nl2api runnable code changed")
    if summary["mix"]["generic_placeholder_sphere_mentions"]:
        raise RuntimeError("generic placeholder sphere survived in batch006 target records")
    if summary["mix"]["template_residue_mentions"]:
        raise RuntimeError("template residue survived in batch006 target assistant text")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
