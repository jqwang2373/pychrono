#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_006_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def code_answer(code_file: str, variant: str) -> str:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return f"```python\n{variant_code(code, variant)}```"


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def linear_tsda_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000113"
    diagnostics = ["x", "vx", "spring_length", "extension", "spring_force", "analytic_force", "rest_length", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_spring_damper.py",
        "source_group": "ports",
        "domain": "linear_tsda_spring_mass",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"REST_LENGTH": 1.0, "INITIAL_LENGTH": 1.05, "STIFFNESS": 100.0, "DAMPING": 1.0, "MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "linear TSDA spring-mass oscillator",
        "mechanism_summary": "A 1 kg visible sphere starts at length 1.05 m on a 1.0 m ChLinkTSDA spring-damper with k=100 N/m and c=1 Ns/m.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with spring length, extension, and force diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "visual": "black sphere"}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "initial_position": [1.05, 0, 0], "visual": "blue sphere"}], "links": [{"api": "ChLinkTSDA", "rest_length": 1.0, "k": 100.0, "c": 1.0, "visual": "ChVisualShapeSpring coil"}], "validation": {"equations": ["extension=length-L0", "F_s=-(k*extension+c*v)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a clean PyChrono spring-mass demo with a real coil spring, starting slightly stretched, and print the spring force check headlessly?"
    precise_prompt = "Write a PyChrono linear TSDA spring-mass demo with zero gravity, a fixed anchor at the origin, a 1 kg visible sphere initially at (1.05,0,0), ChLinkTSDA rest length 1.0 m, k=100 N/m, c=1 Ns/m, ChVisualShapeSpring coil visualization, dt=0.001, and no-vis diagnostics for x, vx, spring length, extension, spring force, analytic force, rest length, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this spring-mass graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a scalar TSDA spring-mass oscillator", "Translate ChLinkTSDA with rest length 1.0, k=100, c=1", "Keep ChVisualShapeSpring so the spring renders as a coil", "Use extension=length-L0 and F_s=-(k*extension+c*v) as checks", "Ask for no-vis length and force diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this spring-mass graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1 kg, initial length 1.05 m, rest length 1.0 m, k=100, and c=1", "Preserve zero gravity and fixed ground anchor", "Use ChLinkTSDA for the actual force law", "Use coil visualization rather than a rod", "Validate spring length, extension, force, analytic force, constants, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a simple stretched spring-mass oscillator.", think("Use ChSystemNSC with zero gravity", "Use a visible sphere for the 1 kg mass and a fixed anchor marker", "Use ChLinkTSDA for the spring-damper", "Attach ChVisualShapeSpring to the TSDA", "Report extension and spring force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChLinkTSDA spring with L0=1.0, initial length 1.05, k=100, c=1, and a 1 kg mass.", think("Map the mass to ChBodyEasySphere at x=1.05", "Map the connector to ChLinkTSDA between mass and ground", "Map rest length, stiffness, and damping to TSDA setters", "Map visualization to ChVisualShapeSpring", "Map verification to extension and F_s=-(k*extension+c*v)") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create a zero-gravity ChSystemNSC", "Create a fixed ground anchor and visible 1 kg sphere at x=1.05", "Initialize ChLinkTSDA from the mass to ground", "Set rest length 1.0, k=100, and c=1", "Attach ChVisualShapeSpring to render the spring as a coil", "Run no-vis at dt=0.001", "Print x, vx, length, extension, link force, analytic force, constants, bodies, and links") + "\n\n" + code_answer("linear_tsda_spring_mass_curated.py", "weak") + "\n\nThe spring is a physical `ChLinkTSDA`; the no-vis output checks the same linear force law used by the link.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mass, initial position, rest length, stiffness, damping, and timestep", "Build the spring as a ChLinkTSDA, not visual-only geometry", "Attach a ChVisualShapeSpring coil to the physical link", "Step in a deterministic headless loop", "Compute extension=length-1.0", "Compute analytic_force=-(100*extension+1*vx)", "Print all requested state, force, constant, body, and link diagnostics") + "\n\n" + code_answer("linear_tsda_spring_mass_curated.py", "precise") + "\n\nThis record is useful for teaching a minimal PyChrono TSDA spring with both visualization and force validation.", metadata),
        record(prefix, 7, "repair", "mixed", "My spring-mass code draws a line between the anchor and mass, but it does not create a real spring force or coil visual. What should I repair?", think("Use ChLinkTSDA for the actual spring-damper force", "Set rest length, stiffness, and damping on the link", "Attach ChVisualShapeSpring so the spring is a coil", "Keep anchor and mass as visible bodies", "Add no-vis diagnostics for extension and spring force") + "\n\nTargeted repair:\n- Replace the line-only visual with `ChLinkTSDA` between the mass and ground.\n- Set `SetRestLength(1.0)`, `SetSpringCoefficient(100)`, and `SetDampingCoefficient(1)`.\n- Attach `ChVisualShapeSpring` to the TSDA.\n- Print spring length, extension, `spring.GetForce()`, and an independently computed linear force in `--no-vis`.", metadata),
    ]


def rigid_bushing_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000114"
    diagnostics = ["y", "vy", "bushing_force_y", "energy_proxy", "k", "damping_y", "initial_vy", "visual_spring_length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_rigid_body_spring_damper.py",
        "source_group": "ports",
        "domain": "rigid_body_bushing_launch",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"STIFFNESS": 500.0, "DAMPING_Y": 5.0, "INITIAL_VY": 1000.0, "MASS": 1.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "rigid body bushing high-speed launch",
        "mechanism_summary": "A 1 kg visible box starts with vy=1000 m/s and is connected to ground by a translational ChLinkBushing with 500 N/m stiffness and 5 Ns/m y damping.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with bushing force and energy-proxy diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "body", "api": "ChBodyEasyBox", "mass": 1.0, "initial_velocity": [0, 1000, 0], "visual": "blue box"}, {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "visual": "black sphere"}], "links": [{"api": "ChLinkBushing", "translational_stiffness": [500, 500, 500], "translational_damping": [0, 5, 0]}, {"api": "ChLinkTSDA", "role": "zero-force coil visualization", "visual": "large coil"}], "validation": {"equations": ["E_proxy=0.5*m*vy^2+0.5*k*y^2", "F_y=K_y*y+C_y*vy"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono rigid-body bushing demo where a box is launched fast in y and the bushing force is checked headlessly?"
    precise_prompt = "Write a PyChrono rigid-body bushing launch demo with zero gravity, a 1 kg visible box at the origin, initial velocity (0,1000,0), ChLinkBushing translational stiffness (500,500,500) N/m, y damping 5 Ns/m, no rotational stiffness, a zero-force TSDA coil for visualization, dt=0.0001, and no-vis diagnostics for y, vy, bushing_force_y, energy proxy, stiffness, damping_y, initial_vy, visual spring length, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rigid-body bushing graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a full rigid body attached to a Cartesian bushing", "Preserve the high initial y velocity", "Use ChLinkBushing for physical stiffness and damping", "Keep the TSDA as zero-force coil visualization", "Ask for bushing force and energy proxy diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rigid-body bushing graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1 kg, vy=1000, stiffness 500, damping_y=5, and dt=0.0001", "Preserve zero gravity and no rotational stiffness", "Use ChLinkBushing with diagonal K/R matrices", "Use zero-force coil only for visualization", "Validate y, vy, bushing force, E_proxy, constants, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a fast rigid body attached to a translational bushing.", think("Use ChBodyEasyBox for the moving rigid body", "Use ChLinkBushing with translational stiffness", "Set initial velocity along y to 1000", "Add a zero-force TSDA coil visual", "Report y motion, bushing force, and energy proxy") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChLinkBushing box launch with k=500, y damping=5, and initial vy=1000.", think("Map the body to ChBodyEasyBox with mass 1", "Map initial velocity to SetPosDt(0,1000,0)", "Map stiffness/damping to ChMatrix66d diagonals", "Map the physical connector to ChLinkBushing", "Map validation to force_y and energy proxy") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create a zero-gravity ChSystemNSC", "Create a 1 kg blue box with initial y velocity 1000", "Build diagonal ChMatrix66d stiffness and damping matrices", "Initialize ChLinkBushing at the origin", "Add a zero-force coil visual through ChLinkTSDA", "Use small default step 0.0001 for the high-speed launch", "Print y, vy, bushing force, energy proxy, constants, visual length, bodies, and links") + "\n\n" + code_answer("rigid_body_bushing_launch_curated.py", "weak") + "\n\nThe bushing carries the physical force; the coil is a readable visual cue for the stiff translational connection.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact box mass and initial velocity", "Set translational stiffness 500 on x/y/z and damping 5 only on y", "Initialize ChLinkBushing between ground and body", "Leave rotational stiffness and damping at zero", "Use a zero-force TSDA with a large coil for visualization", "Run with dt=0.0001 and accept --duration overrides", "Print y, vy, force_y, energy proxy, constants, body count, and link count") + "\n\n" + code_answer("rigid_body_bushing_launch_curated.py", "precise") + "\n\nThis code is intentionally sensitive to timestep because the initial velocity is large; the no-vis path exposes that through force and energy diagnostics.", metadata),
        record(prefix, 7, "repair", "mixed", "My high-speed bushing demo uses a visual spring only, so the box just flies away. What should I repair?", think("Use ChLinkBushing as the physical connector", "Set diagonal translational stiffness and y damping", "Keep the TSDA coil visual but make it zero force", "Preserve the high initial y velocity", "Validate bushing_force_y and an energy proxy") + "\n\nTargeted repair:\n- Add a physical `ChLinkBushing` with translational stiffness `(500,500,500)` and y damping `5`.\n- Keep any `ChLinkTSDA` spring as zero-force visualization only.\n- Use a small step such as `1e-4` for the high-speed launch.\n- Print `y`, `vy`, `bushing_force_y`, and `energy_proxy=0.5*m*vy^2+0.5*k*y^2` in `--no-vis`.", metadata),
    ]


def prismatic_mass_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000115"
    diagnostics = ["x", "vx", "exact_x", "x_error", "y", "z", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_mass_1d.py",
        "source_group": "ports",
        "domain": "prismatic_mass_1d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChBodyEasyBox"],
        "constants": {"MASS": 1.0, "INITIAL_X": 1.5, "INITIAL_VX": 0.5, "GRAVITY": [0, 0, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "prismatic 1D mass baseline",
        "mechanism_summary": "A 1 kg visible box is constrained to the global x axis with ChLinkLockPrismatic and moves at constant vx=0.5 from x=1.5 in zero gravity.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact x and transverse-drift diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasyBox", "mass": 1.0, "initial_position": [1.5, 0, 0], "initial_velocity": [0.5, 0, 0], "visual": "blue box"}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray guide rail"}], "links": [{"api": "ChLinkLockPrismatic", "axis": "x"}], "validation": {"equations": ["x_exact=1.5+0.5*t", "x_error=x-x_exact"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono one-dimensional mass baseline with a prismatic guide and an exact constant-velocity check?"
    precise_prompt = "Write a PyChrono 1D translational mass demo with zero gravity, a 1 kg visible box at x=1.5, initial vx=0.5, a ChLinkLockPrismatic aligned with x, fixed gray guide rail, dt=0.001, and no-vis diagnostics for x, vx, exact_x=1.5+0.5*t, x_error, y drift, z drift, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this prismatic mass graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a constrained 1D translational mass", "Translate ChLinkLockPrismatic as the x-axis guide", "Use x_exact=1.5+0.5*t as the validation equation", "Mention y/z drift checks to prove the guide is active", "Ask for no-vis state and link diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this prismatic mass graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1 kg, x0=1.5, vx0=0.5, zero gravity, and dt=0.001", "Preserve ChLinkLockPrismatic aligned with x", "Keep a visible box and rail", "Validate x_error against the exact constant-velocity solution", "Report y and z drift as constraint diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a 1D mass sliding freely along x.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasyBox for the visible mass", "Use ChLinkLockPrismatic for the x guide", "Set initial x position and velocity", "Report exact x and transverse drift") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a prismatic 1D mass with x0=1.5, vx0=0.5, and exact x=1.5+0.5*t.", think("Map the box mass to ChBodyEasyBox", "Map the guide to ChLinkLockPrismatic with Q_ROTATE_Z_TO_X", "Map initial velocity to SetPosDt", "Map visual rail to a fixed ChBodyEasyBox", "Map verification to x_error plus y/z drift") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a fixed ground and visible blue box at x=1.5", "Set velocity vx=0.5", "Constrain the box with ChLinkLockPrismatic along x", "Add a fixed guide rail for visualization", "Step at dt=0.001", "Print x, vx, exact_x, x_error, y/z drift, mass, bodies, and links") + "\n\n" + code_answer("prismatic_mass_1d_curated.py", "weak") + "\n\nThis baseline differs from a free 3D mass because the prismatic link should suppress y and z drift.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact x0, vx0, mass, gravity, and timestep constants", "Initialize ChLinkLockPrismatic with x-axis orientation", "Avoid forces, motors, and springs", "Keep the rail visual-only", "Compute exact_x=1.5+0.5*t", "Measure y and z drift after stepping", "Print all requested state, error, drift, body, and link diagnostics") + "\n\n" + code_answer("prismatic_mass_1d_curated.py", "precise") + "\n\nThe no-vis check proves both constant x motion and the one-dimensional constraint.", metadata),
        record(prefix, 7, "repair", "mixed", "My 1D mass baseline is actually free in 3D, so tiny y/z motion appears. What should I repair?", think("Keep the intended mechanism as a 1D coordinate mass", "Add ChLinkLockPrismatic aligned with x", "Keep zero gravity and no loads", "Use x_exact=1.5+0.5*t as the solution", "Print y/z drift so the constraint is tested") + "\n\nTargeted repair:\n- Add `ChLinkLockPrismatic` between the mass and ground, aligned with x.\n- Keep the mass initial state `x=1.5`, `vx=0.5`, and zero gravity.\n- Do not add spring, motor, or force terms.\n- Add no-vis diagnostics for exact x, x error, and y/z drift.", metadata),
    ]


def shaft_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000116"
    diagnostics = ["angle", "omega", "exact_angle", "angle_error", "wrapped_angle", "inertia", "shafts", "visual_bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_rotational_mass_1d.py",
        "source_group": "ports",
        "domain": "shaft_rotational_mass_1d",
        "api_tags": ["ChSystemNSC", "ChShaft", "ChBody", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"INERTIA": 1.0, "INITIAL_ANGLE": 1.5, "INITIAL_OMEGA": 0.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "1D shaft rotational inertia baseline",
        "mechanism_summary": "A ChShaft with inertia 1 starts at angle 1.5 rad and angular speed 0.5 rad/s, while a fixed rotor visual follows the shaft coordinate.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact angle and wrapped-angle diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "shafts": [{"name": "rotational inertia", "api": "ChShaft", "inertia": 1.0, "initial_angle": 1.5, "initial_omega": 0.5}], "visuals": [{"name": "rotor disk", "api": "ChBody", "fixed": True, "shapes": ["ChVisualShapeCylinder", "ChVisualShapeBox"], "pose_update": "QuatFromAngleZ(shaft.GetPos())"}], "validation": {"equations": ["psi_exact=1.5+0.5*t", "angle_error=psi-psi_exact", "wrapped=atan2(sin(psi),cos(psi))"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono shaft-inertia baseline with a rotor visual and a headless exact-angle check?"
    precise_prompt = "Write a PyChrono 1D rotational mass demo using ChShaft with inertia 1.0, initial shaft angle 1.5 rad, initial angular speed 0.5 rad/s, no torque, a fixed rotor disk visual whose rotation follows the shaft coordinate, dt=0.001, and no-vis diagnostics for shaft angle, omega, exact_angle=1.5+0.5*t, angle error, wrapped angle, inertia, shaft count, and visual body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this shaft-inertia graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a 1D rotational inertia, not a 3D rigid body hinge", "Translate ChShaft as the dynamic coordinate", "Use a fixed rotor body only as visualization following shaft.GetPos", "Use psi_exact=1.5+0.5*t as the validation equation", "Ask for angle error and wrapped angle diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this shaft-inertia graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve inertia 1, initial angle 1.5, initial omega 0.5, and no torque", "Preserve ChShaft as the simulated coordinate", "Update the visual rotor with QuatFromAngleZ(shaft angle)", "Validate exact_angle and angle_error", "Report wrapped angle, shaft count, and visual body count") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a 1D rotational mass with a visible rotor.", think("Use ChShaft for the rotational inertia", "Set shaft position and speed directly", "Use a fixed ChBody with disk and marker visuals", "Rotate the visual from shaft.GetPos each step", "Report exact angle and wrapped angle") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChShaft inertia with psi0=1.5, omega0=0.5, and exact psi=1.5+0.5*t.", think("Map inertia to ChShaft.SetInertia(1)", "Map initial coordinate to SetPos(1.5)", "Map angular speed to SetPosDt(0.5)", "Map visualization to a fixed rotor body updated with QuatFromAngleZ", "Map verification to angle_error and wrapped angle") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Add a ChShaft with inertia 1", "Set initial angle 1.5 and angular speed 0.5", "Create a fixed disk-and-marker rotor visual", "Update the visual rotation from shaft.GetPos", "Step at dt=0.001", "Print angle, omega, exact_angle, angle_error, wrapped angle, inertia, shafts, and visual bodies") + "\n\n" + code_answer("shaft_rotational_mass_1d_curated.py", "weak") + "\n\nThe simulated state is the `ChShaft`; the rotor body is only a visual readout of that scalar coordinate.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact shaft inertia, angle, speed, and timestep constants", "Do not add torque, springs, or constraints", "Drive only the visual body pose from the shaft coordinate", "Compute exact_angle=1.5+0.5*t", "Compute wrapped=atan2(sin(angle),cos(angle)) for readable display", "Step deterministically in no-vis mode", "Print all requested shaft and visual-body diagnostics") + "\n\n" + code_answer("shaft_rotational_mass_1d_curated.py", "precise") + "\n\nThis code teaches the 1D `ChShaft` API separately from rigid-body revolute-joint dynamics.", metadata),
        record(prefix, 7, "repair", "mixed", "My rotational-mass baseline was implemented as a full rigid body, but I want a scalar shaft inertia. What should I repair?", think("Use ChShaft for the scalar rotational inertia", "Set shaft angle and angular speed with SetPos and SetPosDt", "Keep the rotor body fixed and visual-only", "Update the visual rotation from the shaft coordinate", "Validate psi_exact=1.5+0.5*t and angle_error") + "\n\nTargeted repair:\n- Replace the free rigid body with `ChShaft` and call `SetInertia(1.0)`.\n- Set the initial scalar state with `shaft.SetPos(1.5)` and `shaft.SetPosDt(0.5)`.\n- Keep a fixed rotor disk only for visualization and update it with `QuatFromAngleZ(shaft.GetPos())`.\n- Add no-vis diagnostics for angle, omega, exact angle, angle error, and wrapped angle.", metadata),
    ]


def main() -> int:
    groups = [
        ("linear_tsda_spring_mass_records.jsonl", linear_tsda_records()),
        ("rigid_body_bushing_launch_records.jsonl", rigid_bushing_records()),
        ("prismatic_mass_1d_records.jsonl", prismatic_mass_records()),
        ("shaft_rotational_mass_1d_records.jsonl", shaft_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
