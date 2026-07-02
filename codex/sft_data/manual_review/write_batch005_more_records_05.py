#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_005_accepted_partial.jsonl"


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


def uazbus_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000101"
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "tire", "terrain"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/UAZBUS.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_uazbus_rigid_terrain",
        "api_tags": ["UAZBUS", "RigidTerrain", "DriverInputs", "TireModelType_TMEASY", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "THROTTLE": 0.24, "STEERING": 0.04, "TERRAIN": [100, 100]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "UAZBUS vehicle-model wrapper",
        "mechanism_summary": "UAZBUS is initialized with TMeasy tires, mesh subsystem visualization, deterministic controls, and a 100 by 100 NSC rigid terrain patch.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after replacing an unavailable texture helper with color-only terrain."},
    }
    graph = {"vehicle": {"api": "UAZBUS", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "MESH"}, "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01}, "driver_inputs": {"throttle": 0.24, "steering": 0.04, "braking": 0}, "validation": {"equations": ["max_speed=max(|GetSpeed()|)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make the PyChrono UAZBUS model run with a quick headless check that proves the bus, tires, and rigid terrain are initialized?"
    precise_prompt = "Write a PyChrono UAZBUS model demo with NSC contact, initial pose (0,0,0.5), TMeasy tires with tire step 0.001, mesh visualization for chassis/suspension/steering/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.24 steering 0.04 braking 0, and no-vis diagnostics for model, mass, pose, speed, max speed, inputs, bodies, contacts, tire, and terrain constants."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono vehicle graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as the UAZBUS model rather than a generic wheeled vehicle", "Preserve the TMeasy tire and mesh subsystem visualization choices", "Mention the 100 by 100 rigid terrain patch and deterministic controls", "Ask for no-vis proof through mass, pose, speed, and contact diagnostics", "Keep the request short and human sounding") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono vehicle graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve UAZBUS, NSC contact, initial pose, TMeasy tires, and mesh visual settings", "Keep terrain size 100 by 100 with friction 0.9 and restitution 0.01", "Use DriverInputs throttle 0.24, steering 0.04, and braking 0", "Use dt=0.001 so tire and vehicle stepping match", "Validate max_speed=max(|GetSpeed()|), body count, contact count, and terrain constants") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a UAZBUS bus model on a rigid terrain patch.", think("Use veh.UAZBUS as the vehicle class", "Attach TMeasy tires and mesh visualization to the major subsystems", "Build an NSC RigidTerrain patch with a contact material", "Use deterministic DriverInputs for repeatable no-vis stepping", "Report model identity, mass, pose, speed, bodies, and contacts") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for UAZBUS with TMeasy tires, mesh visualization, NSC terrain, and deterministic throttle/steering inputs.", think("Map the request to UAZBUS initialization at (0,0,0.5)", "Map tire setup to TireModelType_TMEASY and tire step 0.001", "Map terrain to ChContactMaterialNSC plus RigidTerrain.AddPatch", "Map controls to DriverInputs with throttle 0.24 and steering 0.04", "Map validation to GetMass, GetPos, GetSpeed, max speed, inputs, bodies, and contacts") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Set the vehicle data path and instantiate veh.UAZBUS", "Configure NSC contact, disabled chassis collision, initial pose, TMeasy tires, and mesh visuals", "Create a 100 by 100 RigidTerrain patch with friction and restitution", "Replace the interactive driver with deterministic DriverInputs in --no-vis", "Advance terrain and vehicle modules in the same order each step", "Compute max_speed=max(|GetSpeed()|) during the headless run", "Print UAZBUS mass, pose, speed, inputs, bodies, contacts, tire, and terrain constants") + "\n\n" + code_answer("vehicle_uazbus_model_curated.py", "weak") + "\n\nThe no-vis output verifies that the actual UAZBUS wrapper was initialized instead of a placeholder chassis.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate veh.UAZBUS with NSC contact and pose (0,0,0.5)", "Set TMeasy tire type, tire step 0.001, and mesh visualization on all major subsystems", "Create Bullet collision and the 100 by 100 NSC terrain patch", "Drive with throttle 0.24, steering 0.04, and braking 0", "Synchronize terrain and vehicle before advancing each 0.001 s step", "Attach ChWheeledVehicleVisualSystemIrrlicht only for visual runs", "Print exact model, mass, pose, speed, max_speed, inputs, body/contact counts, tire, and terrain constants") + "\n\n" + code_answer("vehicle_uazbus_model_curated.py", "precise") + "\n\nThis version intentionally keeps UAZBUS-specific class, tire, visualization, and terrain settings visible in both code and diagnostics.", metadata),
        record(prefix, 7, "repair", "mixed", "My UAZBUS code was copied from an interactive demo and fails in headless validation because it relies on keyboard driving and a texture helper. What should I fix?", think("Keep veh.UAZBUS, TMeasy tires, mesh visuals, and NSC rigid terrain", "Remove optional texture helper calls that are not available in the current Python API", "Replace ChInteractiveDriverIRR with deterministic DriverInputs for no-vis", "Advance terrain and vehicle modules directly", "Print model identity, inputs, mass, pose, speed, max speed, bodies, contacts, and terrain constants") + "\n\nTargeted repair:\n- Keep `veh.UAZBUS()` with NSC contact, TMeasy tires, and mesh subsystem visualization.\n- Do not depend on optional texture helpers for validation; terrain color is enough for the runnable record.\n- Add `--no-vis`, fixed `DriverInputs`, and a short deterministic loop.\n- Print `model=UAZBUS`, mass, pose, speed, max speed, inputs, body count, contact count, tire type, and terrain constants.", metadata),
    ]


def prismatic_spring_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000102"
    diagnostics = ["x", "vx", "spring_length", "spring_force", "static_x", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_linear_spring_damper.py",
        "source_group": "ports",
        "domain": "prismatic_linear_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"STIFFNESS": 2000.0, "DAMPING": 20.0, "LOAD": 1.0, "STEP": 0.001, "GRAVITY": [0, 0, 0]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "prismatic linear spring-damper slider",
        "mechanism_summary": "A 1 kg block slides only along x through a prismatic joint while a TSDA spring-damper and a constant +x force define the displacement response.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, spring length, and force diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "slider", "api": "ChBodyEasyBox", "mass": 1.0, "size": [0.12, 0.08, 0.08], "visual": "blue box"}], "links": [{"api": "ChLinkLockPrismatic", "between": ["slider", "ground"], "axis": "x"}, {"api": "ChLinkTSDA", "between": ["slider", "ground"], "k": 2000.0, "c": 20.0, "rest_length": 0.0, "visual": "coil spring"}], "loads": [{"api": "ChForce", "body": "slider", "Fx": 1.0}], "validation": {"equations": ["F_s=-k*x-c*vx", "x_static=F/k"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a tiny PyChrono slider with a real prismatic joint, a coil spring-damper, and a 1 N load so I can check the displacement headlessly?"
    precise_prompt = "Write a PyChrono prismatic slider demo with zero gravity, a 1 kg box constrained to x by ChLinkLockPrismatic, a ChLinkTSDA between box and ground with k=2000 N/m, c=20 Ns/m, rest length 0, a constant +x force of 1 N, coil-spring visualization using ChVisualShapeSpring, dt=0.001, and no-vis diagnostics for x, vx, spring length, spring force, static_x=F/k, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono slider-spring graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a constrained x-axis slider, not a free mass", "Translate ChLinkLockPrismatic as the guide constraint", "Translate ChLinkTSDA with k=2000 and c=20 as the physical spring-damper", "Use F_s=-k*x-c*vx and x_static=F/k as validation signals", "Ask for coil-spring visualization instead of a rod") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono slider-spring graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve zero gravity, 1 kg slider mass, prismatic x constraint, and constant +x load", "Preserve k=2000 N/m, c=20 Ns/m, and rest length 0 on ChLinkTSDA", "Require ChVisualShapeSpring so the spring appears as a coil", "Request dt=0.001 and a no-vis validation path", "Validate x, vx, spring length, spring force, static_x=F/k, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a guided mass attached to a linear spring-damper and pulled by a constant force.", think("Choose ChSystemNSC with zero gravity", "Use ChBodyEasyBox for the visible slider", "Use ChLinkLockPrismatic to restrict motion to x", "Use ChLinkTSDA plus ChVisualShapeSpring for the spring-damper", "Use ChForce for the +x load and report spring force and displacement") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me an API graph for a 1 kg x-slider with k=2000 N/m, c=20 Ns/m, rest length 0, and a 1 N x-force.", think("Map the 1 kg slider to ChBodyEasyBox", "Map the guide to ChLinkLockPrismatic aligned with x", "Map k, c, and rest length to ChLinkTSDA setters", "Map the load to ChForce.SetF_x with ChFunctionConst", "Map checks to F_s=-k*x-c*vx and static_x=F/k") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create a zero-gravity ChSystemNSC and a fixed ground body", "Create a visible blue box slider with mass 1 kg", "Attach ChLinkLockPrismatic so only x translation remains", "Attach ChLinkTSDA with k=2000, c=20, rest length 0, and ChVisualShapeSpring", "Apply a constant +x ChForce of 1 N", "Run no-vis with dt=0.001 and compute static_x=F/k", "Print x, vx, spring_length, spring_force, body count, and link count") + "\n\n" + code_answer("prismatic_linear_spring_damper_curated.py", "weak") + "\n\nThe spring is a physical TSDA link with a coil visual, while the prismatic joint enforces the one-axis slider motion.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Build the exact 1 kg slider and fixed ground in zero gravity", "Initialize ChLinkLockPrismatic on the x axis", "Initialize ChLinkTSDA between slider and ground with k=2000, c=20, L0=0", "Add ChVisualShapeSpring to the TSDA and a second zero-force guide coil for visibility", "Apply ChForce Fx=1 N and step at 0.001 s", "Check x_static=F/k=0.0005 m against the simulated displacement", "Print displacement, velocity, spring length, spring force, constants, bodies, and links") + "\n\n" + code_answer("prismatic_linear_spring_damper_curated.py", "precise") + "\n\nThe diagnostics expose the spring equation and make the small static displacement measurable in a short headless run.", metadata),
        record(prefix, 7, "repair", "mixed", "This slider-spring code visualizes the spring as a straight bar and lets the body drift in other directions. How should I repair it?", think("Keep the physical model as one translational DOF", "Use ChLinkLockPrismatic to remove non-x drift", "Use ChLinkTSDA for the force law F_s=-k*x-c*vx", "Attach ChVisualShapeSpring to render a coil, not a rod", "Add no-vis diagnostics for x, vx, length, force, and static_x=F/k") + "\n\nTargeted repair:\n- Add `ChLinkLockPrismatic` between the slider and ground, aligned with the x axis.\n- Replace visual-only geometry with a real `ChLinkTSDA` using `SetSpringCoefficient(2000)`, `SetDampingCoefficient(20)`, and `SetRestLength(0)`.\n- Attach `ChVisualShapeSpring` to the TSDA so the spring appears as a coil.\n- Add a `--no-vis` path that prints displacement, velocity, spring length, spring force, and `static_x=F/k`.", metadata),
    ]


def rolling_disc_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000103"
    diagnostics = ["pos", "vel", "omega", "rolling_speed", "slip_error", "contacts", "radius", "width"]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_disc.py",
        "source_group": "ports",
        "domain": "rolling_disc_contact",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChContactMaterialNSC", "SetRollingFriction", "SetSpinningFriction"],
        "constants": {"RADIUS": 0.2, "WIDTH": 0.02, "OMEGA_X": -18.8495559215, "OMEGA_Y": 10.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "contact rolling-disc demo",
        "mechanism_summary": "A thin cylinder rolls on a high-friction rigid plane with initial spin and lateral speed chosen so v_y approximately equals -R*omega_x.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with slip-error and contact diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "collision": "BULLET", "gravity": [0, 0, -9.81]}, "bodies": [{"name": "ground", "api": "ChBodyEasyBox", "size": [8, 8, 0.06], "fixed": True, "contact": {"friction": 0.9, "rolling_friction": 0.002, "spinning_friction": 0.002}}, {"name": "wheel", "api": "ChBodyEasyCylinder", "axis": "X", "radius": 0.2, "width": 0.02, "pos": [1, 0, 0.2], "initial_velocity": [0, 3.7699, 0], "initial_omega": [-18.8496, 10, 0]}], "validation": {"equations": ["rolling_speed=-R*omega_x", "slip_error=v_y-rolling_speed"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono rolling-disc contact demo with a thin wheel on a plane and print a headless slip check?"
    precise_prompt = "Write a PyChrono rolling-disc demo with NSC Bullet contact, a fixed 8 by 8 by 0.06 ground box, a ChBodyEasyCylinder wheel along ChAxis_X with radius 0.2 m and width 0.02 m at (1,0,0.2), contact friction 0.9, rolling and spinning friction 0.002, initial angular velocity omega=(-6*pi,10,0), initial linear velocity v=(0,-R*omega_x,0), dt=0.002, spoke visuals, and no-vis diagnostics for position, velocity, omega, rolling_speed=-R*omega_x, slip_error, contact count, radius, and width."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rolling-contact graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the cylinder as a wheel rolling on a contact plane", "Translate the initial condition v_y=-R*omega_x as the rolling target", "Mention friction, rolling friction, and spinning friction", "Ask for spoke visuals so wheel rotation is visible", "Require no-vis diagnostics for slip_error and contact count") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rolling-contact graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve radius 0.2, width 0.02, position (1,0,R), and ChAxis_X orientation", "Preserve omega_x=-6*pi and omega_y=10", "Preserve v_y=-R*omega_x as the rolling-consistency equation", "Preserve NSC Bullet contact with friction 0.9 and rolling/spinning friction 0.002", "Validate position, velocity, omega, rolling_speed, slip_error, contacts, radius, and width") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the API graph for a rolling wheel contact demo with a simple slip diagnostic.", think("Use ChSystemNSC with Bullet collision", "Use ChBodyEasyBox for the fixed plane", "Use ChBodyEasyCylinder on ChAxis_X for the wheel", "Set initial spin and velocity so v_y roughly equals -R*omega_x", "Report slip_error and contact count") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a radius-0.2 rolling disc with omega_x=-6*pi, omega_y=10, and high-friction NSC contact.", think("Map the wheel to ChBodyEasyCylinder with ChAxis_X", "Map ground and wheel materials to ChContactMaterialNSC", "Map rolling and spinning friction to material setters", "Map v_y=-R*omega_x into the initial linear velocity", "Map verification to rolling_speed and slip_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create an NSC system with Bullet collision and z gravity", "Create a fixed contact ground box with high friction", "Create a thin cylinder wheel along ChAxis_X with radius 0.2 and width 0.02", "Set omega=(-6*pi,10,0) and v=(0,-R*omega_x,0)", "Add visible spoke shapes to make spin readable", "Step at dt=0.002 in no-vis mode", "Print position, velocity, omega, rolling_speed, slip_error, contacts, radius, and width") + "\n\n" + code_answer("rolling_disc_contact_curated.py", "weak") + "\n\nThe diagnostic `slip_error=v_y-(-R*omega_x)` directly checks whether the initial rolling condition is being preserved.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact ground and wheel dimensions", "Set NSC material friction 0.9 plus rolling/spinning friction 0.002", "Set wheel pose at z=R and angular velocity omega_x=-6*pi, omega_y=10", "Set linear velocity y component to -R*omega_x", "Advance at dt=0.002 with Bullet contact enabled", "Use spoke visual boxes to expose rotation in Irrlicht", "Print rolling_speed=-R*omega_x, slip_error, contacts, geometry, pose, velocity, and omega") + "\n\n" + code_answer("rolling_disc_contact_curated.py", "precise") + "\n\nThe code uses contact rather than an idealized rolling constraint, so contact count and slip error are the important validation signals.", metadata),
        record(prefix, 7, "repair", "mixed", "My rolling-disc example only drops a cylinder on the floor and does not prove it is rolling. What should I repair?", think("Keep the mechanism as a cylinder-plane contact problem", "Orient the cylinder on ChAxis_X and set z=R", "Set v_y=-R*omega_x so the initial state matches rolling kinematics", "Use high friction plus rolling/spinning friction in ChContactMaterialNSC", "Print slip_error=v_y+R*omega_x and contact count") + "\n\nTargeted repair:\n- Use `ChBodyEasyCylinder(ChAxis_X, radius, width, ...)` for the wheel and place it at `z=radius`.\n- Set `omega_x=-6*pi` and `v_y=-radius*omega_x` so the no-slip rolling target is explicit.\n- Add contact material friction plus rolling and spinning friction to both ground and wheel.\n- Print `rolling_speed=-R*omega_x`, `slip_error=v_y-rolling_speed`, and `contacts` in `--no-vis`.", metadata),
    ]


def four_bar_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000104"
    diagnostics = ["top", "links", "joints", "max_pin_gap", "left_top_gap", "top_right_gap", "bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_mechanism_3d.py",
        "source_group": "ports",
        "domain": "four_bar_linkage_3d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChBodyEasySphere"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "GRAVITY": [0.1, -9.81, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "3D four-bar revolute linkage",
        "mechanism_summary": "Three moving box links and one fixed ground link form a closed four-bar loop through four revolute joints, with pin spheres and closure-gap diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with pin closure gaps near numerical zero."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0.1, -9.81, 0]}, "bodies": [{"name": "left/top/right links", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.1, "density": 5000.0, "visual": "colored boxes"}, {"name": "pin markers", "api": "ChBodyEasySphere", "fixed": True, "visual": "black spheres"}], "links": [{"api": "ChLinkLockRevolute", "pin": [0, 0, 0], "between": ["left", "ground"]}, {"api": "ChLinkLockRevolute", "pin": [0, 1, 0], "between": ["top", "left"]}, {"api": "ChLinkLockRevolute", "pin": [1, 1, 0], "between": ["right", "top"]}, {"api": "ChLinkLockRevolute", "pin": [1, 0, 0], "between": ["right", "ground"]}], "validation": {"equations": ["pin_gap=|p_link_a-p_link_b|"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a compact PyChrono 3D four-bar linkage with visible pins and a headless check for revolute-joint closure?"
    precise_prompt = "Write a PyChrono 3D four-bar linkage with three moving ChBodyEasyBox links of length 1.0, width 0.1, density 5000, a fixed ground link, four ChLinkLockRevolute pins at (0,0,0), (0,1,0), (1,1,0), and (1,0,0), gravity (0.1,-9.81,0), colored link visuals, fixed sphere pin markers, dt=0.001, and no-vis diagnostics for top-link position, link count, joint count, max pin closure gap, left-top gap, top-right gap, and body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this four-bar object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a closed four-bar, not three independent boxes", "Translate the four ChLinkLockRevolute entries as physical pin joints", "Mention colored link bodies and fixed pin spheres for visualization", "Use pin_gap=|p_link_a-p_link_b| as the no-vis constraint check", "Ask for top-link pose, link count, joint count, and closure diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this four-bar object graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve link length 1.0, width 0.1, density 5000, and three moving links", "Preserve the four revolute pin locations around the unit square", "Preserve gravity (0.1,-9.81,0) because it biases the closed loop", "Require pin spheres and colored boxes so the linkage is readable", "Validate max_pin_gap and the two moving joint gaps after no-vis stepping") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a simple 3D four-bar linkage with revolute pins and closure diagnostics.", think("Use ChBodyEasyBox for the moving links", "Use a fixed ground body and a visible ground bar", "Use four ChLinkLockRevolute joints at the unit-square pin locations", "Use ChBodyEasySphere markers to visualize the pins", "Report top-link position and pin closure gaps") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a unit-square four-bar with four revolute joints, three moving links, and pin-gap validation.", think("Map the three moving bars to ChBodyEasyBox instances", "Map the four pins to ChLinkLockRevolute frames at the absolute joint coordinates", "Map the ground side to a fixed body and fixed visible ground bar", "Map visual pin markers to fixed ChBodyEasySphere bodies", "Map validation to max pin gap computed from transformed local endpoints") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity (0.1,-9.81,0)", "Build left, top, and right links as colored ChBodyEasyBox bodies", "Place the links around a unit square with rotations that align endpoints to pins", "Add four ChLinkLockRevolute joints at the physical pin coordinates", "Add fixed sphere markers at all four pins for visualization", "Compute pin gaps from transformed local link endpoints", "Print top-link position, link/joint counts, max_pin_gap, selected gaps, and body count") + "\n\n" + code_answer("four_bar_linkage_3d_curated.py", "weak") + "\n\nThe closure-gap diagnostics prove that the visible bars are connected by real revolute joints, not just drawn near one another.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link dimensions length 1.0, width 0.1, density 5000", "Place revolute pins at the four unit-square corners", "Initialize left and right links with +/-90 degree z rotations and the top link horizontal", "Use ChLinkLockRevolute for every physical pin", "Add black sphere pin markers and a fixed ground bar for visual reference", "Step at dt=0.001 under gravity (0.1,-9.81,0)", "Print top pose, link count, joint count, max_pin_gap, moving joint gaps, and body count") + "\n\n" + code_answer("four_bar_linkage_3d_curated.py", "precise") + "\n\nThis code keeps the closed-loop structure explicit and validates it through endpoint closure errors.", metadata),
        record(prefix, 7, "repair", "mixed", "My four-bar linkage has four boxes in the right places, but the links are not actually constrained and the loop opens during simulation. What should I repair?", think("Keep the visual bars but add physical constraints", "Use ChLinkLockRevolute at each of the four pin coordinates", "Make only the ground side fixed while the other three links move", "Add pin sphere visuals to show where the joints are", "Verify closure with max_pin_gap=|p_link_a-p_link_b|") + "\n\nTargeted repair:\n- Add four `ChLinkLockRevolute` joints at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, and `(1,0,0)`.\n- Keep the left, top, and right bars as moving bodies; only the ground body and visual ground bar should be fixed.\n- Compute closure gaps from each link endpoint after transforming local endpoints to world coordinates.\n- Print `max_pin_gap`, `left_top_gap`, and `top_right_gap` in `--no-vis` so the closed loop is numerically checked.", metadata),
    ]


def main() -> int:
    groups = [
        ("vehicle_uazbus_model_records.jsonl", uazbus_records()),
        ("prismatic_linear_spring_damper_records.jsonl", prismatic_spring_records()),
        ("rolling_disc_contact_records.jsonl", rolling_disc_records()),
        ("four_bar_linkage_3d_records.jsonl", four_bar_records()),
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
