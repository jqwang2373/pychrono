#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_002_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def rot_spring_records() -> list[dict]:
    code = (MANUAL_DIR / "rot_spring_curated.py").read_text(encoding="utf-8")
    title = "tilted-axis rotational spring damper"
    summary = "a body rotates about a tilted revolute joint while a ChLinkRSDA applies a custom linear torque law through a Python TorqueFunctor and a visible rotational spring."
    constants = {
        "SPRING_K": 40.0,
        "DAMPING_C": 2.0,
        "REST_ANGLE": "pi/6",
        "JOINT_ANGLE_X": "pi/6",
        "INITIAL_OMEGA": 5.0,
        "OFFSET": [1.5, 0, 0],
        "JOINT_POS": [1, 0, 0],
        "STEP": 0.001,
    }
    diagnostics = ["angle", "rest_angle", "axis_speed", "torque", "expected_torque", "torque_error", "peak_angle", "peak_torque", "body_pos"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/rot_spring.py",
        "source_group": "mbs_misc",
        "domain": "rotational_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "TorqueFunctor", "ChVisualShapeRotSpring", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s and 0.5 s no-vis passed; RSDA torque matches -k*(angle-rest)-c*angle_rate with zero printed residual."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "tilted bearing marker"},
            {"name": "pendulum_body", "api": "ChBody", "mass": 1.0, "initial_offset_from_joint": [1.5, 0, 0], "initial_axis_speed": 5.0, "visual": "sphere hub plus cyan arm"},
        ],
        "links": [
            {"name": "tilted_revolute", "api": "ChLinkLockRevolute", "joint_position": [1, 0, 0], "joint_rotation": "QuatFromAngleX(pi/6)"},
            {"name": "rotational_spring_damper", "api": "ChLinkRSDA", "torque_functor": "tau=-k*(angle-rest_angle)-c*angle_rate", "k": 40.0, "c": 2.0, "rest_angle": "pi/6", "visual": "ChVisualShapeRotSpring"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["tau=-k*(angle-rest)-c*omega_rel"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono rotational spring-damper demo where a body swings about a tilted revolute joint and the spring torque comes from a custom torque functor?"
    precise_prompt = "Write a PyChrono ChLinkRSDA demo with zero gravity, a revolute joint at (1,0,0) tilted by pi/6 about X, a 1 kg body offset 1.5 m from the joint, initial angular speed 5 rad/s about the joint axis, torque tau=-40*(angle-pi/6)-2*angle_rate, a ChVisualShapeRotSpring, dt=0.001, and no-vis torque residual diagnostics."
    prefix = "pychrono_manual_gold_v2_000029"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono rotational-spring graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a rotational spring-damper around a tilted revolute axis",
            "Translate ChLinkRSDA and TorqueFunctor as the physical torque source",
            "Mention the rest angle, damping term, and initial spin about the joint axis",
            "Require a rotational spring visual instead of a linear coil or rod",
            "Ask for angle, angular speed, torque, expected torque, and residual diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono rotational-spring graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve k=40, c=2, rest_angle=pi/6, joint tilt pi/6, and initial speed 5",
            "Require ChLinkLockRevolute and ChLinkRSDA at the same tilted frame",
            "Use a Python TorqueFunctor with tau=-k*(angle-rest)-c*angle_rate",
            "Keep the TorqueFunctor object alive so Chrono can call it during stepping",
            "Request torque_error, peak_angle, peak_torque, and body position checks",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a body on a tilted revolute joint with a real rotational spring-damper torque law. What should it include?", think(
            "Use ChSystemNSC with gravity disabled",
            "Create fixed ground and one visible pendulum body with consistent initial angular and linear velocity",
            "Use ChLinkLockRevolute for the tilted joint frame",
            "Use ChLinkRSDA with a TorqueFunctor for the linear torque law",
            "Validate by comparing link torque against -k*(angle-rest)-c*velocity",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a tilted-axis RSDA: joint at (1,0,0), frame QuatFromAngleX(pi/6), body offset 1.5 m, initial joint-axis speed 5 rad/s, k=40, c=2, rest angle pi/6, and no-vis torque residual metrics.", think(
            "Map the body and support to visible ChBody objects",
            "Map the revolute constraint to ChLinkLockRevolute",
            "Map the rotational spring-damper to ChLinkRSDA with TorqueFunctor",
            "Attach ChVisualShapeRotSpring for correct visualization",
            "Expose angle, relative angular speed, torque, expected torque, torque_error, and peaks",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with a fixed support and one visible pendulum body",
            "Set the revolute frame at (1,0,0) with QuatFromAngleX(pi/6)",
            "Initialize the body with angular velocity along the joint axis and matching COM velocity",
            "Add ChLinkLockRevolute for the kinematic axis",
            "Add ChLinkRSDA with a retained TorqueFunctor implementing tau=-k*(angle-rest)-c*velocity",
            "Attach ChVisualShapeRotSpring to show a rotational spring, not a linear rod",
            "In --no-vis, compare GetTorque() to the torque equation and print peak angle/torque",
            "Keep exact requested constants explicit" if strength == "precise" else "Choose readable defaults that preserve the RSDA mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe critical check is `torque_error`: it should stay near zero because it compares Chrono's RSDA torque to the same linear torque law.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A rotational spring example uses a revolute joint and draws a decorative coil, but there is no ChLinkRSDA torque law and the torque functor sometimes crashes during stepping. How should I repair it?", think(
        "Keep the intended tilted revolute pendulum",
        "Add ChLinkRSDA at the same joint frame as the revolute constraint",
        "Implement TorqueFunctor.evaluate with tau=-k*(angle-rest)-c*velocity",
        "Retain the Python functor object for the lifetime of the simulation",
        "Validate with angle, GetVelocity, GetTorque, expected torque, and torque_error",
    ) + "\n\nTargeted repair:\n- Create a `ChLinkRSDA` initialized at the same frame as the revolute joint.\n- Register a `TorqueFunctor` that returns `-k*(angle-rest_angle)-c*vel`.\n- Store the functor in a live variable or returned build dictionary so it is not garbage-collected during simulation.\n- Add `ChVisualShapeRotSpring` to the RSDA link.\n- Add `--no-vis` output for angle, RSDA velocity, torque, expected torque, and `torque_error`.", metadata))
    return records


def revolute_limit_records() -> list[dict]:
    code = (MANUAL_DIR / "revolute_limits_curated.py").read_text(encoding="utf-8")
    title = "revolute pendulum with Rz angle limits"
    summary = "a gravity-driven pendulum is connected to ground by ChLinkLockRevolute, with the link's Rz limit activated between 0 and 0.75*pi so the pendulum cannot rotate past the stop lines."
    constants = {"MIN_ANGLE": 0.0, "MAX_ANGLE": "0.75*pi", "PENDULUM_LENGTH": 1.5, "GRAVITY": [0, -9.81, 0], "STEP": 0.001}
    diagnostics = ["angle", "omega_z", "limits", "margins", "range_seen", "pos", "limit_violation"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/rev_limits.py",
        "source_group": "mbs_misc",
        "domain": "joint_limits",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkLimit", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s and 1.5 s no-vis passed; angle remains within 0 to 0.75*pi and limit_violation is near zero."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "bearing marker plus limit rays"},
            {"name": "pendulum", "api": "ChBody", "mass": 1.0, "initial_position": [1.5, 0, 0], "visual": "red cylinder pendulum"},
        ],
        "links": [
            {"name": "limited_revolute", "api": "ChLinkLockRevolute", "limit": "LimitRz active", "min_angle": 0.0, "max_angle": "0.75*pi"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["angle=atan2(-y,x)", "limit_violation=max(0,min-angle,angle-max)"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono pendulum demo that uses a revolute joint with hard rotation limits, and print a headless check that the angle stays inside the stop range?"
    precise_prompt = "Write a PyChrono revolute-limit pendulum with gravity (0,-9.81,0), a 1 kg red pendulum centered at x=1.5, a ChLinkLockRevolute at the origin, active Rz limits from 0 to 0.75*pi, visible stop rays, dt=0.001, and no-vis angle/margin/limit-violation diagnostics."
    prefix = "pychrono_manual_gold_v2_000030"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono revolute-limit graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a pendulum constrained by revolute angle stops",
            "Translate LimitRz as hard stop bounds on the joint angle",
            "Mention gravity because it drives the pendulum into the limits",
            "Keep the visible red pendulum and stop rays in the request",
            "Ask for angle, margins, range_seen, and limit_violation diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono revolute-limit graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve gravity, pendulum mass, initial x=1.5, and Rz limits 0 to 0.75*pi",
            "Require ChLinkLockRevolute because these limits are on that link formulation",
            "Activate LimitRz before or during joint setup and set min/max bounds",
            "Use atan2(-y,x) as a readable no-vis angle diagnostic",
            "Request margins to both stops and maximum violation over the run",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a pendulum that swings under gravity but is stopped by revolute joint angle limits. What should I use?", think(
            "Use ChSystemNSC with gravity in negative Y",
            "Create a fixed ground support and one visible pendulum body",
            "Use ChLinkLockRevolute rather than a free body animation",
            "Activate LimitRz and set min/max angle bounds",
            "Validate by tracking computed angle, margins, range, and violation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a 1 kg pendulum at x=1.5 with a ChLinkLockRevolute at the origin, gravity down, active Rz limits [0, 0.75*pi], visible stop rays, and no-vis limit violation checks.", think(
            "Map ground and pendulum to visible ChBody objects",
            "Map the hinge to ChLinkLockRevolute initialized at the origin",
            "Map the lower and upper stops to LimitRz.SetMin and SetMax",
            "Draw stop rays for visual inspection",
            "Expose angle, omega_z, margins, range_seen, position, and limit_violation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity (0,-9.81,0)",
            "Create fixed ground with a bearing visual and a visible red pendulum body",
            "Initialize ChLinkLockRevolute between ground and pendulum at the origin",
            "Activate LimitRz and set min=0, max=0.75*pi",
            "Draw two stop rays in visualization to show the allowed sector",
            "Compute angle from pendulum COM as atan2(-y,x) for no-vis diagnostics",
            "Print angle, omega_z, margins, range_seen, and limit_violation",
            "Keep the exact requested gravity, limit, and step constants" if strength == "precise" else "Choose readable defaults that preserve the limited-hinge behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis check reports the largest violation over the run, so a missing or inactive `LimitRz` is immediately visible.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A revolute-limit pendulum demo draws two stop lines, but the pendulum is connected with an unlimited hinge and swings through the stops. How should I repair it?", think(
        "Keep the intended gravity-driven pendulum",
        "Use ChLinkLockRevolute so Rz limits are available",
        "Activate LimitRz and set min/max values before running",
        "Keep visual stop rays as inspection aids, not as constraints",
        "Validate with computed angle, margins, range_seen, and limit_violation",
    ) + "\n\nTargeted repair:\n- Use `ChLinkLockRevolute` for the hinge.\n- Call `rev.LimitRz().SetActive(True)`, `SetMin(0)`, and `SetMax(0.75*pi)`.\n- Keep the stop rays in visualization, but do not treat them as physical constraints.\n- Add `--no-vis` output for angle, angular speed, margins to each limit, observed angle range, and `limit_violation`.", metadata))
    return records


def main() -> int:
    groups = [
        ("rot_spring_records.jsonl", rot_spring_records()),
        ("revolute_limits_records.jsonl", revolute_limit_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)

    existing: list[dict] = []
    new_sources = {r["metadata"]["source_file"] for r in new_records}
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} batch 002 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
