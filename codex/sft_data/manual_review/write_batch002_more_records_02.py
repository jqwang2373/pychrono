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
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def prismatic_force_records() -> list[dict]:
    code = (MANUAL_DIR / "prismatic_force_curated.py").read_text(encoding="utf-8")
    title = "prismatic slider force-actuation comparison"
    summary = "two constrained sliders move on parallel rails under the same sinusoidal force, one applied through a prismatic link ForceZ actuator and one applied as a body ChForce."
    constants = {
        "MASS": 1.0,
        "START_X": -4.0,
        "FORCE_AMPLITUDE": 4.0,
        "FREQ": 1.0,
        "STEP": 0.001,
        "RAIL_Z": [-1.0, 1.0],
    }
    diagnostics = ["force", "link_x", "body_x", "x_delta", "link_vx", "body_vx", "vx_delta", "analytic_x", "analytic_vx", "analytic_error"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/prismatic_force.py",
        "source_group": "mbs_misc",
        "domain": "actuated_prismatic_joint",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockPrismatic", "ChLinkForce", "ChForce", "ChFunctionSine", "ChVisualShapeCylinder", "ChVisualShapeBox", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s and 0.5 s no-vis passed; link-force and body-force sliders match with near-zero deltas and analytic integral error near zero.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two gray rails at z=-1 and z=+1"},
            {"name": "link_force_slider", "api": "ChBody", "mass": 1.0, "initial_position": [-4.0, 0, -1.0], "visual": "red cylinder"},
            {"name": "body_force_slider", "api": "ChBody", "mass": 1.0, "initial_position": [-4.0, 0, 1.0], "visual": "blue cylinder"},
        ],
        "joints": [
            {"name": "red_prismatic", "api": "ChLinkLockPrismatic", "axis": "global X via QuatFromAngleY(pi/2)", "force": "ForceZ actuator"},
            {"name": "blue_prismatic", "api": "ChLinkLockPrismatic", "axis": "global X via QuatFromAngleY(pi/2)", "force": "body ChForce along X"},
        ],
        "forcing": {"function": "F(t)=4*sin(2*pi*1*t)", "api": "ChFunctionSine", "link_path": "joint.ForceZ()", "body_path": "ChForce.SetF_x"},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {
            "equations": [
                "a(t)=F(t)/m",
                "v(t)=A/(m*omega)*(1-cos(omega*t))",
                "x(t)=x0+A/(m*omega)*(t-sin(omega*t)/omega)",
            ],
            "diagnostics": diagnostics,
        },
    }
    weak_prompt = "Can you make a PyChrono demo that compares pushing a prismatic slider with a joint force versus pushing a second slider with an equivalent body force?"
    precise_prompt = "Write a PyChrono prismatic-force comparison with two 1 kg sliders starting at x=-4 on parallel rails, zero gravity, prismatic axes along global X, F(t)=4*sin(2*pi*t), one `ForceZ` actuator on the joint, one `ChForce` on the body, cylinder/rail visuals, dt=0.001, and no-vis x/v/analytic-error diagnostics."
    prefix = "pychrono_manual_gold_v2_000025"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono prismatic-force graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a comparison of two ways to apply the same translational force",
            "Translate ForceZ as a link-level actuator and ChForce as a body-level force",
            "Mention that both sliders are constrained to the same global X rail direction",
            "Keep the red and blue cylinder visuals plus gray rails in the request",
            "Ask for position, velocity, delta, and analytic no-vis checks",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono prismatic-force graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve mass 1, start x=-4, zero gravity, force amplitude 4, and frequency 1 Hz",
            "Specify two ChLinkLockPrismatic joints whose local Z axes map to global X",
            "Require one slider to use joint.ForceZ and the other to use ChForce.SetF_x",
            "Use F(t)=A*sin(omega*t) and compare the integrated x/v response",
            "Request x_delta, vx_delta, analytic_x, analytic_vx, and analytic_error diagnostics",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want an API graph for two prismatic sliders driven by the same sine force, one through the joint and one through the body. What PyChrono pieces should it use?", think(
            "Use ChSystemNSC with gravity disabled",
            "Create a fixed ground with two rail visuals and two dynamic slider bodies",
            "Constrain both sliders using ChLinkLockPrismatic along global X",
            "Attach the sine force through ForceZ on one joint and ChForce.SetF_x on the other body",
            "Validate by comparing x, vx, and analytic integrated motion",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for two 1 kg prismatic sliders at z=-1 and z=+1, both starting x=-4, with F(t)=4*sin(2*pi*t), the red slider actuated by joint ForceZ, the blue slider by body ChForce, and no-vis x/v delta checks.", think(
            "Map the red and blue sliders to visible ChBody objects with cylinder shapes",
            "Map both rails to a fixed ground body with two ChVisualShapeBox guides",
            "Use ChLinkLockPrismatic frames rotated by QuatFromAngleY(pi/2) so ForceZ acts along world X",
            "Use the same ChFunctionSine modulation for the link actuator and body force",
            "Expose force, link/body x, link/body vx, deltas, and analytic errors",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with one fixed ground and two rail visuals",
            "Create two 1 kg slider bodies with cylinder visuals at z=-1 and z=+1",
            "Constrain both sliders with ChLinkLockPrismatic oriented so local Z is global X",
            "Apply F(t)=4*sin(2*pi*t) through joint.ForceZ on the red slider",
            "Apply the same ChFunctionSine through ChForce.SetF_x on the blue slider",
            "Use the integrated equations for x(t) and v(t) as no-vis reference values",
            "Print force, x/v values, deltas, and analytic errors in --no-vis",
            "Keep the exact requested constants explicit" if strength == "precise" else "Choose readable defaults that preserve the force-path comparison",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe useful check is that the link-actuated and body-force sliders stay numerically coincident while also matching the analytic integral of the sine force.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A prismatic-force example claims to compare a joint actuator with a body force, but the joint force is inactive and the script does not prove the two sliders move the same way. How should I repair it?", think(
        "Keep the intended two-rail comparison",
        "Activate the prismatic link force with ForceZ().SetActive(True)",
        "Use the same ChFunctionSine for the joint force and the body ChForce path",
        "Keep both sliders constrained along the same global X axis",
        "Validate with x_delta, vx_delta, and analytic sine-force integration",
    ) + "\n\nTargeted repair:\n- Initialize both sliders with `ChLinkLockPrismatic` using the same rail orientation.\n- Call `ForceZ().SetActive(True)`, set the actuator force scale, and attach the sine modulation to the red joint.\n- Add a `ChForce` with the same `ChFunctionSine` to the blue slider along X.\n- Keep visible rails and cylinder visuals for both physical sliders.\n- Add `--no-vis` output for `link_x`, `body_x`, `x_delta`, `link_vx`, `body_vx`, `vx_delta`, and analytic x/v error.", metadata))
    return records


def slider_crank_records() -> list[dict]:
    code = (MANUAL_DIR / "slider_crank_curated.py").read_text(encoding="utf-8")
    title = "constant-speed slider-crank mechanism"
    summary = "a motorized crank turns at pi rad/s, a revolute crank pin drives a connecting rod, and a piston is constrained by a prismatic guide to slide along the x axis."
    constants = {
        "CRANK_CENTER": [-1.0, 0.5, 0.0],
        "CRANK_RADIUS": 0.4,
        "ROD_LENGTH": 1.5,
        "ANGULAR_SPEED": "pi rad/s",
        "STEP": 0.001,
    }
    diagnostics = ["crank_angle", "piston_x", "piston_vx", "travel", "expected_x", "kinematic_error", "motor_speed"]
    metadata = {
        "source_file": "pychrono_demos/mbs/slider_crank/slider_crank.py",
        "source_group": "mbs_slider_crank",
        "domain": "kinematic_linkage",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkMotorRotationSpeed", "ChLinkLockRevolute", "ChLinkLockPrismatic", "ChFunctionConst", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis passed with kinematic_error about 2.5e-6; 1.0 s check spans piston travel from 0.1 to 0.9.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC"},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor_truss", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray engine base"},
            {"name": "crank", "api": "ChBodyEasyCylinder", "radius": 0.4, "thickness": 0.1, "visual": "red flywheel"},
            {"name": "rod", "api": "ChBodyEasyBox", "length": 1.5, "visual": "blue connecting rod"},
            {"name": "piston", "api": "ChBodyEasyCylinder", "radius": 0.2, "length": 0.3, "visual": "yellow piston"},
        ],
        "links": [
            {"name": "crank_motor", "api": "ChLinkMotorRotationSpeed", "between": ["crank", "floor_truss"], "speed": "pi rad/s"},
            {"name": "crank_pin", "api": "ChLinkLockRevolute", "between": ["rod", "crank"], "point": "crank_center + [r,0,0]"},
            {"name": "wrist_pin", "api": "ChLinkLockRevolute", "between": ["piston", "rod"], "point": "crank_center + [r+L,0,0]"},
            {"name": "piston_guide", "api": "ChLinkLockPrismatic", "between": ["piston", "floor_truss"], "axis": "global X"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {
            "equations": ["theta=omega*t", "x=xc+r*cos(theta)+sqrt(L^2-r^2*sin(theta)^2)"],
            "diagnostics": diagnostics,
        },
    }
    weak_prompt = "Can you build a small PyChrono slider-crank engine demo with a visible crank, rod, and piston, plus a headless check of piston travel?"
    precise_prompt = "Write a PyChrono slider-crank mechanism with crank center (-1,0.5,0), crank radius 0.4, rod length 1.5, a constant-speed crank motor at pi rad/s, revolute joints at the crank pin and wrist pin, a prismatic piston guide along X, visible bodies, dt=0.001, and no-vis piston kinematic-error diagnostics."
    prefix = "pychrono_manual_gold_v2_000026"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono slider-crank graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a classic crank-rod-piston linkage",
            "Translate the motorized crank and two revolute joints into user-facing mechanism language",
            "Mention that the piston needs a prismatic guide, not free body motion",
            "Keep visible crank, rod, piston, and base bodies in the request",
            "Ask for piston travel and kinematic error in no-vis mode",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono slider-crank graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve crank center, radius 0.4, rod length 1.5, and angular speed pi rad/s",
            "Require ChLinkMotorRotationSpeed for crank-to-ground motion",
            "Require two ChLinkLockRevolute joints and one ChLinkLockPrismatic piston guide",
            "Use x=xc+r*cos(theta)+sqrt(L^2-r^2*sin(theta)^2) as the no-vis reference",
            "Request crank_angle, piston_x, piston_vx, travel, motor_speed, and kinematic_error",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a slider-crank: a spinning crank drives a rod and a piston constrained to slide. What should the graph contain?", think(
            "Use ChSystemNSC with visible rigid bodies for base, crank, rod, and piston",
            "Use ChLinkMotorRotationSpeed to impose the crank speed",
            "Use revolute joints for the crank pin and wrist pin",
            "Use a prismatic joint between piston and ground so the piston only moves along X",
            "Validate with piston travel and analytic slider-crank position",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a slider-crank with crank radius 0.4, rod length 1.5, center (-1,0.5,0), motor speed pi rad/s, crank-pin and wrist-pin revolutes, an X-axis piston prismatic guide, and piston travel diagnostics.", think(
            "Map the truss, crank, rod, and piston to visible ChBodyEasy bodies",
            "Attach the crank to the truss with ChLinkMotorRotationSpeed",
            "Attach the rod with two ChLinkLockRevolute joints",
            "Constrain piston motion with ChLinkLockPrismatic aligned along global X",
            "Expose theta, piston position, piston velocity, travel range, and analytic residual",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with a fixed truss, red crank, blue rod, and yellow piston visuals",
            "Place the crank center at (-1,0.5,0), crank radius 0.4, and rod length 1.5",
            "Drive the crank with ChLinkMotorRotationSpeed and ChFunctionConst(pi)",
            "Connect crank-to-rod and rod-to-piston with ChLinkLockRevolute joints",
            "Constrain piston-to-truss with ChLinkLockPrismatic along the global X axis",
            "Use x=xc+r*cos(theta)+sqrt(L^2-r^2*sin(theta)^2) for no-vis kinematic checking",
            "Print crank angle, piston x/vx, travel, expected_x, kinematic_error, and motor speed",
            "Keep the requested geometry and speed constants explicit" if strength == "precise" else "Choose readable defaults that preserve the slider-crank mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis path checks the linkage against the closed-form slider-crank position so constraint mistakes are visible numerically.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A slider-crank demo spins the crank and connects the rod, but the piston is not constrained by a prismatic guide, so it does not behave like a real slider. How should I repair it?", think(
        "Keep the intended crank-rod-piston linkage",
        "Drive the crank with a speed motor rather than manually moving visuals",
        "Use revolute joints at the crank pin and wrist pin",
        "Add a ChLinkLockPrismatic between piston and ground aligned with the piston travel axis",
        "Validate against the closed-form slider-crank x(theta) equation",
    ) + "\n\nTargeted repair:\n- Keep the crank-to-ground `ChLinkMotorRotationSpeed` and the two revolute pin joints.\n- Add `ChLinkLockPrismatic` between the piston and fixed truss, with the frame aligned to the global X travel direction.\n- Make the crank, rod, piston, and truss all visible bodies so the mechanism can be inspected.\n- Add `--no-vis` diagnostics for `crank_angle`, `piston_x`, travel range, and `kinematic_error` from the analytic slider-crank equation.", metadata))
    return records


def main() -> int:
    groups = [
        ("prismatic_force_records.jsonl", prismatic_force_records()),
        ("slider_crank_records.jsonl", slider_crank_records()),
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
