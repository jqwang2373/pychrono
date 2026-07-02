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
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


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


def cartesian_bushing_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000109"
    diagnostics = ["disp", "vel", "static_y", "bushing_force", "kxyz", "damping_y", "load_y", "visual_spring_length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_cartesian_spring_damper.py",
        "source_group": "ports",
        "domain": "cartesian_bushing_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkBushing", "ChMatrix66d", "ChForce", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"ANCHOR": [1, 1, 0], "MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING_Y": 250.0, "LOAD_Y": -5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "Cartesian bushing spring-damper",
        "mechanism_summary": "A 5 kg sphere at anchor (1,1,0) is connected to ground by a translational ChLinkBushing with 5000 N/m stiffness in x/y/z and y damping, then loaded by -5 N in y.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with bushing force, displacement, and static F/k diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "anchor": [1, 1, 0], "visual": "blue sphere"}, {"name": "anchor marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "black sphere"}], "links": [{"api": "ChLinkBushing", "frame": [1, 1, 0], "translational_stiffness": [5000, 5000, 5000], "translational_damping": [0, 250, 0]}, {"api": "ChLinkTSDA", "role": "zero-force coil visualization", "visual": "ChVisualShapeSpring"}], "loads": [{"api": "ChForce", "body": "mass", "Fy": -5.0}], "validation": {"equations": ["u_y=y-anchor_y", "u_static=F_y/k_y", "bushing_force=K*u+R*v"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono Cartesian spring-damper demo where a mass is held by a 3D bushing and pulled down by a small force, with a coil visual and headless force check?"
    precise_prompt = "Write a PyChrono Cartesian bushing spring-damper demo with zero gravity, anchor frame at (1,1,0), a 5 kg visible sphere initially at the anchor, ChLinkBushing translational stiffness (5000,5000,5000) N/m, damping only in y with 250 Ns/m, a constant force Fy=-5 N, an additional zero-force ChLinkTSDA coil only for visualization, dt=0.001, and no-vis diagnostics for displacement vector, velocity, static_y=F/k, bushing force vector, stiffness, damping_y, load_y, visual spring length, bodies, and links."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this Cartesian bushing graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a translational 3D bushing, not a scalar spring", "Translate ChLinkBushing K/R matrices into x/y/z stiffness and y damping", "Keep the TSDA as zero-force coil visualization only", "Use u_static=F_y/k_y as the no-vis displacement check", "Ask for bushing force, displacement, velocity, and visual-spring length diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this Cartesian bushing graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve anchor (1,1,0), mass 5 kg, zero gravity, and load Fy=-5 N", "Preserve translational stiffness (5000,5000,5000) and damping (0,250,0)", "Use ChLinkBushing for the physical connector", "Use ChVisualShapeSpring on a zero-force TSDA only for visual readability", "Validate displacement, static_y=F/k, bushing force vector, constants, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a mass supported by a Cartesian bushing spring-damper.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasySphere for the visible 5 kg mass", "Use ChLinkBushing with translational stiffness and damping matrices", "Add ChForce Fy=-5 to load the bushing", "Use a visual-only TSDA coil and report bushing force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChLinkBushing at (1,1,0) with 5000 N/m translational stiffness and y damping 250 Ns/m.", think("Map the anchor frame to ChFramed(1,1,0)", "Map stiffness and damping to ChMatrix66d diagonal entries", "Map the external load to ChForce.SetF_y", "Map visualization to a zero-force ChLinkTSDA with ChVisualShapeSpring", "Map validation to displacement, F/k static reference, and GetForce") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC with fixed ground", "Create a 5 kg visible sphere at anchor (1,1,0)", "Build ChMatrix66d stiffness and damping matrices for ChLinkBushing", "Apply constant Fy=-5 N to the mass", "Add a zero-force TSDA with ChVisualShapeSpring so the spring is a coil", "Step with dt=0.001 in --no-vis", "Print displacement, velocity, static_y=F/k, bushing force, constants, visual spring length, bodies, and links") + "\n\n" + code_answer("cartesian_bushing_spring_damper_curated.py", "weak") + "\n\nThe physical connector is the bushing; the TSDA is included only to make the spring-damper visible as a coil.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact anchor, mass, stiffness, damping, and load constants", "Initialize ChLinkBushing between ground and mass at the anchor frame", "Set only the y damping diagonal to 250", "Attach a force with ChFunctionConst(-5) in y", "Use a separate zero-force coil visual so validation does not depend on fake geometry", "Run a deterministic no-vis loop at dt=0.001", "Print displacement vector, bushing force vector, static_y, visual length, body count, and link count") + "\n\n" + code_answer("cartesian_bushing_spring_damper_curated.py", "precise") + "\n\nThis record distinguishes the physical Cartesian bushing from the spring coil used for visualization.", metadata),
        record(prefix, 7, "repair", "mixed", "My Cartesian spring-damper record used a single TSDA as the physical connector, so it only acts along one line. How should I repair it?", think("Keep the mechanism as a 3D Cartesian bushing", "Use ChLinkBushing with translational K/R matrices", "Keep TSDA only as zero-force coil visualization", "Apply the -y load with ChForce", "Validate bushing force and u_static=F_y/k_y") + "\n\nTargeted repair:\n- Replace the physical scalar TSDA with `ChLinkBushing` initialized at the anchor frame.\n- Put `5000` on the x/y/z translational stiffness diagonal and `250` only on the y damping diagonal.\n- Keep a zero-force `ChLinkTSDA` with `ChVisualShapeSpring` only for coil visualization.\n- Add `--no-vis` diagnostics for displacement, bushing force, `static_y=F_y/k_y`, and constants.", metadata),
    ]


def nonlinear_coordinate_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000110"
    diagnostics = ["x", "vx", "spring_length", "spring_force", "analytic_force", "load", "k_linear", "k_cubic", "damping", "visual_spring_length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_coordinate_spring_damper.py",
        "source_group": "ports",
        "domain": "nonlinear_coordinate_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ForceFunctor", "ChVisualShapeSpring", "ChForce"],
        "constants": {"MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING": 80.0, "LOAD": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "nonlinear coordinate spring-damper",
        "mechanism_summary": "A 5 kg sphere slides only along x through a prismatic joint and is resisted by a ChLinkTSDA custom force functor F=-(0.1*k*x+k*x^3+c*vx), while a +1 N load pulls it.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with custom-force and analytic-force diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "visual": "blue sphere"}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray x guide"}], "links": [{"api": "ChLinkLockPrismatic", "axis": "x"}, {"api": "ChLinkTSDA", "rest_length": 0.0, "force_functor": "F=-(0.1*k*u+k*u^3+c*v)", "visual": "coil spring"}, {"api": "ChLinkTSDA", "role": "offset zero-force coil visual"}], "loads": [{"api": "ChForce", "body": "mass", "Fx": 1.0}], "validation": {"equations": ["F_s=-(0.1*k*x+k*x^3+c*vx)", "analytic_force-F_s"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a PyChrono one-axis mass with a nonlinear coordinate spring force and a coil visualization, then print the force check headlessly?"
    precise_prompt = "Write a PyChrono nonlinear coordinate spring-damper demo with zero gravity, a 5 kg visible sphere constrained to x by ChLinkLockPrismatic, a ChLinkTSDA using a ForceFunctor F=-(0.1*k*u+k*u^3+c*v) with k=5000 and c=80, rest length 0, a constant +x load of 1 N, coil-spring visualization, dt=0.001, and no-vis diagnostics for x, vx, spring length, spring force, analytic force, load, linear stiffness 0.1*k, cubic stiffness k, damping, visual spring length, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this nonlinear coordinate spring graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a one-axis coordinate spring, not a free 3D oscillator", "Translate ChLinkLockPrismatic as the x-only guide", "Translate the ForceFunctor equation F_s=-(0.1*k*x+k*x^3+c*vx)", "Require ChVisualShapeSpring coil visualization", "Ask for spring.GetForce and analytic_force diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this nonlinear coordinate spring graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 5 kg, k=5000, c=80, load +1 N, and rest length 0", "Preserve the nonlinear cubic force law in a ForceFunctor", "Preserve ChLinkLockPrismatic so the coordinate is x", "Keep coil visuals for both physical and offset visual springs", "Validate x, vx, spring force, analytic force, constants, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a guided mass with a nonlinear coordinate spring-damper.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasySphere for the 5 kg mass", "Use ChLinkLockPrismatic to reduce motion to x", "Use ChLinkTSDA with a ForceFunctor for the nonlinear law", "Report force from the link and force recomputed from the equation") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a prismatic x-slider with TSDA force F=-(0.1*k*x+k*x^3+c*vx), k=5000, c=80, and load Fx=1.", think("Map the slider to ChBodyEasySphere plus ChLinkLockPrismatic", "Map the nonlinear law to a chrono.ForceFunctor subclass", "Map the spring to ChLinkTSDA.RegisterForceFunctor", "Map the load to ChForce.SetF_x", "Map verification to spring.GetForce and the same analytic equation") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a 5 kg visible mass and x-axis prismatic guide", "Create a ChLinkTSDA with rest length 0", "Register a ForceFunctor implementing F_s=-(0.1*k*x+k*x^3+c*vx)", "Apply constant +x force of 1 N", "Attach coil visuals using ChVisualShapeSpring", "Print x, vx, link force, analytic force, constants, visual length, bodies, and links") + "\n\n" + code_answer("nonlinear_coordinate_spring_curated.py", "weak") + "\n\nThe force check recomputes the same nonlinear law outside the link so the training example is not just visually plausible.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact mass, guide, nonlinear TSDA, and +x load", "Keep rest length 0 so TSDA length equals the x coordinate", "Use ForceFunctor.evaluate with u=length-rest_length", "Attach a visible coil spring to the physical link", "Add a second zero-force offset coil for readability", "Run no-vis at dt=0.001", "Print spring force and analytic force with k_linear=500, k_cubic=5000, damping=80") + "\n\n" + code_answer("nonlinear_coordinate_spring_curated.py", "precise") + "\n\nThis code teaches how to encode a nonlinear coordinate spring in PyChrono rather than approximating it with a linear TSDA.", metadata),
        record(prefix, 7, "repair", "mixed", "My coordinate spring example used SetSpringCoefficient, but I need the nonlinear cubic force law. What should I repair?", think("Keep the x prismatic guide and TSDA geometry", "Replace linear coefficients with a ForceFunctor", "Implement F_s=-(0.1*k*u+k*u^3+c*v)", "Keep ChVisualShapeSpring so the spring is a coil", "Add no-vis force diagnostics comparing link force and analytic force") + "\n\nTargeted repair:\n- Define a `chrono.ForceFunctor` subclass and register it with `ChLinkTSDA.RegisterForceFunctor`.\n- Use `u=length-rest_length` and return `-(0.1*k*u + k*u**3 + c*vel)`.\n- Keep `ChLinkLockPrismatic` so the link length is the x coordinate.\n- Print both `spring.GetForce()` and an independently computed analytic force in `--no-vis`.", metadata),
    ]


def mass_point_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000111"
    diagnostics = ["pos", "vel", "exact_x", "x_error", "speed", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_mass_point.py",
        "source_group": "ports",
        "domain": "free_mass_point_constant_velocity",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"MASS": 1.0, "INITIAL_POS": [1.5, 1.0, 0], "INITIAL_VEL": [0.5, 0, 0], "GRAVITY": [0, 0, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "free mass point constant-velocity check",
        "mechanism_summary": "A visible 1 kg sphere moves freely in zero gravity from x=1.5 with vx=0.5, so the exact solution is x(t)=1.5+0.5*t.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact constant-velocity position error near zero."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "initial_position": [1.5, 1, 0], "initial_velocity": [0.5, 0, 0], "visual": "blue sphere"}, {"name": "reference rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray rail"}], "links": [], "validation": {"equations": ["x_exact(t)=1.5+0.5*t", "x_error=x-x_exact"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a tiny PyChrono free-mass demo that checks constant-velocity motion without any constraints or gravity?"
    precise_prompt = "Write a PyChrono free mass point demo with zero gravity, a visible 1 kg sphere at (1.5,1,0), initial velocity (0.5,0,0), no links or forces, a fixed gray visual reference rail, dt=0.001, and no-vis diagnostics for position, velocity, exact_x=1.5+0.5*t, x_error, speed, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this free-mass graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as an unconstrained constant-velocity mass", "Translate zero gravity and no links as the physical mechanism", "Use x_exact=1.5+0.5*t as the validation equation", "Keep the visible sphere and reference rail", "Ask for x_error, speed, bodies, and link count diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this free-mass graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve initial position (1.5,1,0), velocity (0.5,0,0), mass 1 kg, and zero gravity", "Preserve the absence of constraints and loads", "Use a reference rail only as visual context", "Require dt=0.001 and a --no-vis check", "Validate position, velocity, exact_x, x_error, speed, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a free mass point with a constant-velocity exact solution.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasySphere with mass 1", "Set initial position and velocity directly", "Do not add links or forces", "Report x_error against x0+vx*t") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 1 kg sphere starting at x=1.5 with vx=0.5 and no gravity.", think("Map the mass to ChBodyEasySphere", "Map initial velocity to SetPosDt", "Map zero external acceleration to ChSystemNSC gravity (0,0,0)", "Map the rail to a fixed ChBodyEasyBox visual only", "Map verification to x_exact=1.5+0.5*t and x_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with zero gravity", "Create a visible 1 kg sphere at (1.5,1,0)", "Set velocity to (0.5,0,0) with SetPosDt", "Add a fixed rail visual but no constraints", "Step the system with dt=0.001", "Compute x_exact=1.5+0.5*t", "Print position, velocity, x_error, speed, mass, bodies, and links") + "\n\n" + code_answer("free_mass_point_motion_curated.py", "weak") + "\n\nThis record is intentionally simple: it tests free-body integration and exact constant-velocity diagnostics.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact initial position, velocity, mass, and zero-gravity constants", "Do not add joints, motors, or loads", "Keep a fixed reference rail as visual context only", "Advance with the requested time step", "Compute exact_x from x0+vx*t", "Compare simulated x against exact_x", "Print all requested state, error, speed, body, and link diagnostics") + "\n\n" + code_answer("free_mass_point_motion_curated.py", "precise") + "\n\nThe no-vis check makes this a useful baseline for validating that no unintended force or constraint was introduced.", metadata),
        record(prefix, 7, "repair", "mixed", "My free-mass baseline accidentally has gravity and a joint, so x(t) no longer matches 1.5+0.5*t. What should I repair?", think("Keep this record as an unconstrained free mass", "Set gravity to zero and remove all links", "Set initial velocity with SetPosDt", "Keep reference geometry fixed and visual-only", "Validate x_error=x-(1.5+0.5*t)") + "\n\nTargeted repair:\n- Set gravitational acceleration to `(0,0,0)`.\n- Remove joints, springs, motors, and forces from the mass.\n- Set `mass.SetPos((1.5,1,0))` and `mass.SetPosDt((0.5,0,0))`.\n- Keep the reference rail fixed and visual-only.\n- Add `--no-vis` diagnostics for exact x, x error, speed, bodies, and links.", metadata),
    ]


def revolute_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000112"
    diagnostics = ["angle_z", "omega_z", "torque_z", "expected_angle", "expected_omega", "angle_error", "omega_error", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_revolute_z.py",
        "source_group": "ports",
        "domain": "revolute_z_torque",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeBox", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"TORQUE_Z": 1.0, "INERTIA_Z": 1.0, "GRAVITY": [0, 0, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "revolute-z torque-driven arm",
        "mechanism_summary": "A rigid visual arm is constrained by a z-axis ChLinkLockRevolute and driven by a constant 1 N m torque, so omega_z roughly follows T/I*t.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle/omega compared against constant-acceleration expectations."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "arm", "api": "ChBody", "mass": 1.0, "inertia": [1, 1, 1], "visual": "blue arm, black hub, red tip"}], "links": [{"api": "ChLinkLockRevolute", "axis": "z", "between": ["arm", "ground"], "ForceRz": {"active": True, "torque": 1.0}}], "validation": {"equations": ["omega_expected=(T/I_z)*t", "theta_expected=0.5*(T/I_z)*t^2"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono revolute-Z demo where a visible arm is driven by a constant torque, and print angle/omega checks headlessly?"
    precise_prompt = "Write a PyChrono revolute-Z torque demo with zero gravity, a 1 kg rigid arm with inertia (1,1,1), blue arm visual, black hub, red tip marker, ChLinkLockRevolute at the origin about z, ForceRz active with torque 1 N m, dt=0.001, and no-vis diagnostics for angle_z, omega_z, torque_z, expected_angle=0.5*T/I*t^2, expected_omega=T/I*t, angle error, omega error, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this revolute-Z torque graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a torque-driven hinge", "Translate ChLinkLockRevolute as the single z rotational DOF", "Translate ForceRz as the applied 1 N m torque", "Use theta=0.5*(T/I)*t^2 and omega=(T/I)*t as no-vis checks", "Ask for visible arm, hub, and tip marker") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this revolute-Z torque graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve zero gravity, inertia_z=1, torque_z=1, and dt=0.001", "Preserve ChLinkLockRevolute at the origin about z", "Use ForceRz().SetActive and SetActuatorForceTorque", "Keep arm, hub, and tip visuals", "Validate angle_z, omega_z, expected values, errors, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a z-hinged arm driven by a constant torque.", think("Use ChSystemNSC with zero gravity", "Use ChBody for the arm with explicit visual shapes", "Use ChLinkLockRevolute at the origin", "Activate ForceRz with a constant torque", "Report angle and angular velocity against T/I checks") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChLinkLockRevolute z-axis arm with ForceRz torque 1 N m and inertia_z=1.", think("Map the hinge to ChLinkLockRevolute", "Map torque to joint.ForceRz().SetActuatorForceTorque(1)", "Map visuals to arm box, hub cylinder, and tip sphere", "Map zero gravity to isolate rotational dynamics", "Map verification to theta and omega constant-acceleration formulas") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC with a fixed ground", "Create a rigid arm body with inertia_z=1", "Add arm, hub, and tip visual shapes", "Constrain the arm with ChLinkLockRevolute at the origin", "Activate ForceRz and apply torque 1 N m", "Run no-vis with dt=0.001", "Print angle, omega, expected theta/omega, errors, bodies, and links") + "\n\n" + code_answer("revolute_z_torque_curated.py", "weak") + "\n\nThe no-vis output checks the hinge dynamics against the constant-angular-acceleration formulas.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact arm mass and inertia", "Use a z-axis ChLinkLockRevolute at the origin", "Activate the Rz actuator force on the joint", "Set torque_z=1 and zero gravity", "Compute expected_omega=(T/I_z)*t", "Compute expected_angle=0.5*(T/I_z)*t^2", "Print simulated angle/omega and both errors") + "\n\n" + code_answer("revolute_z_torque_curated.py", "precise") + "\n\nThis code is deliberately a hinge test, not a motor-position demo; the torque-to-acceleration check is the key signal.", metadata),
        record(prefix, 7, "repair", "mixed", "My revolute-Z demo rotates visually, but it is not constrained by a real hinge and there is no torque diagnostic. What should I repair?", think("Use ChLinkLockRevolute for the actual hinge", "Apply torque through ForceRz instead of visual animation", "Set inertia_z so T/I is known", "Keep visible arm/hub/tip shapes", "Validate theta and omega against constant-acceleration formulas") + "\n\nTargeted repair:\n- Add `ChLinkLockRevolute` between the arm and ground at the origin.\n- Use `joint.ForceRz().SetActive(True)` and `SetActuatorForceTorque(1.0)` for the applied torque.\n- Set the arm inertia so `I_z=1` and the expected acceleration is clear.\n- Add `--no-vis` diagnostics for angle, angular velocity, expected values, and errors.", metadata),
    ]


def main() -> int:
    groups = [
        ("cartesian_bushing_spring_damper_records.jsonl", cartesian_bushing_records()),
        ("nonlinear_coordinate_spring_records.jsonl", nonlinear_coordinate_records()),
        ("free_mass_point_motion_records.jsonl", mass_point_records()),
        ("revolute_z_torque_records.jsonl", revolute_records()),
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
