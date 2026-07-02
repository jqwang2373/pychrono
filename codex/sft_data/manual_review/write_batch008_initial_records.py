#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_008_accepted_partial.jsonl"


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


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def bushing_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000145"
    diagnostics = ["p1_norm", "p2_norm", "max_p1_norm", "max_p2_norm", "pair_gap", "max_pair_gap", "omega3", "omega3_norm", "result", "k_diag", "bushings", "visual_springs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_spring_damper_intrinsic.py",
        "source_group": "ports",
        "domain": "six_dof_bushing_intrinsic_cases",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "HEIGHT": 0.2, "DENSITY": 1000.0, "STIFFNESS": [4000.0, 5000.0, 7000.0, 250.0, 500.0, 325.0], "INITIAL_VELOCITY": [0, 1, 2], "INITIAL_OMEGA": [8.5, 10.5, 16.0], "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "three six-DOF bushing connector cases",
        "mechanism_summary": "Three rigid-body connector cases compare body-ground, reversed-order, and free-pair six-DOF ChLinkBushing compliance, with zero-force TSDA coil visuals marking each connector.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement norms, free-pair gap, angular velocity, bushing count, and coil visual count."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"api": "ChBodyEasyBox", "role": "two fixed ground blocks"}, {"api": "ChBodyEasyBox", "role": "two moving body-ground cases", "initial_velocity": [0, 1, 2], "initial_omega": [8.5, 10.5, 16]}, {"api": "ChBodyEasyBox", "role": "free pair with opposite angular velocities"}], "links": [{"api": "ChLinkBushing", "count": 3, "stiffness_diag": [4000, 5000, 7000, 250, 500, 325]}, {"api": "ChLinkTSDA", "count": 3, "spring_force": 0, "visual": "coil"}], "validation": {"equations": ["u_i=body_i.pos-body_i.initial_pos", "pair_gap=||marker_B-marker_A||", "result=||u1||+||u2||+0.01*||omega3||"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono demo with a few rigid-body bushing connector cases and visible coil markers so I can compare their motion headlessly?"
    precise_prompt = "Write a PyChrono six-DOF bushing connector demo with three cases: a fixed body to moving body, a reversed body order case, and a free pair. Use 1.0 by 0.1 by 0.2 m visible boxes at density 1000, initial velocity (0,1,2) and angular velocity (8.5,10.5,16) where applicable, ChLinkBushing stiffness diagonal [4000,5000,7000,250,500,325], zero damping, zero-force ChLinkTSDA coil visuals at each connector, zero gravity, dt=0.002, and no-vis diagnostics for p1/p2 displacement norms, max norms, pair gap, max pair gap, omega3, omega3 norm, result metric, stiffness diagonal, bushing count, visual spring count, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this bushing connector graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as three six-DOF connector cases", "Use ChLinkBushing with a full 6x6 diagonal stiffness matrix", "Use visible ChBodyEasyBox bodies for every physical object", "Use zero-force ChLinkTSDA only to render coil connector markers", "Ask for displacement norms, pair gap, angular velocity, and connector counts") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this bushing connector graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve body geometry, density, initial velocities, initial angular velocities, and stiffness diagonal", "Create body-ground, reversed-order, and free-pair bushing cases", "Map compliance to ChLinkBushing and ChMatrix66d", "Map connector visualization to coil-rendered ChLinkTSDA", "Require p1_norm, p2_norm, pair_gap, omega3_norm, and count diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for comparing six-DOF rigid-body bushing connectors.", think("Use a zero-gravity ChSystemNSC", "Use visible boxes for fixed and moving rigid bodies", "Use ChLinkBushing for six-DOF translational/rotational compliance", "Use ChLinkTSDA with ChVisualShapeSpring for readable connector coils", "Validate with displacement norms, free-pair gap, and object counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for three ChLinkBushing cases with stiffness [4000,5000,7000,250,500,325] and coil connector visuals.", think("Map the stiffness list into a ChMatrix66d diagonal", "Map the two fixed cases to ground/body bushing links", "Map the third case to a bushing between two free bodies", "Map coil visuals to zero-force ChLinkTSDA links", "Map diagnostics to p1_norm, p2_norm, pair_gap, omega3_norm, and connector counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create a zero-gravity ChSystemNSC", "Build two fixed blocks, two moving body-ground cases, and one free body pair", "Initialize the moving bodies with the requested linear and angular velocities", "Create three ChLinkBushing connectors with the six stiffness values", "Add ChLinkTSDA coil visuals at the same connector endpoints", "Track displacement norms, free-pair gap, and angular velocity", "Print connector counts and model counts in --no-vis") + "\n\n" + code_answer("bushing_intrinsic_cases_curated.py", "weak") + "\n\nThe coil links are visual markers; the physical six-DOF compliance is carried by the `ChLinkBushing` connectors.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact geometry, density, initial states, stiffness diagonal, damping, and timestep", "Construct a ChMatrix66d for bushing stiffness and damping", "Create body-ground, reversed-order, and free-pair cases", "Attach visible endpoint markers and coil TSDA links", "Integrate the same system in visual and no-vis modes", "Compute result=||u1||+||u2||+0.01*||omega3||", "Print all requested diagnostics") + "\n\n" + code_answer("bushing_intrinsic_cases_curated.py", "precise") + "\n\nThis is targeted at six-DOF connector construction, including the common mistake of confusing the visual coil with the physical bushing.", metadata),
        record(prefix, 7, "repair", "mixed", "My rigid-body connector demo has coils between boxes, but the coils have zero stiffness and there is no actual six-DOF spring-damper behavior. What should I repair?", think("Keep the visual coils but do not treat them as the physical connector", "Add ChLinkBushing at each connector frame", "Fill ChMatrix66d diagonal entries for translational and rotational stiffness", "Use ChLinkTSDA only as a coil visual marker", "Validate displacement norms, pair gap, omega3_norm, and connector counts") + "\n\nTargeted repair:\n- Add `ChLinkBushing` links at the connector frames and set their 6x6 stiffness and damping matrices.\n- Keep `ChLinkTSDA` with `ChVisualShapeSpring` only for visualization if the connector should look like a coil.\n- Give every moving and fixed body a visible shape and connector endpoint markers.\n- Add `--no-vis` diagnostics for displacement norms, free-pair gap, angular velocity norm, and the number of bushings versus visual springs.", metadata),
    ]


def rotating_table_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000146"
    diagnostics = ["wheel", "wheel_vel", "wheel_omega", "table_omega", "contacts", "max_contacts", "min_wheel_y", "tether_error", "max_tether_error", "max_wheel_speed", "torque_z", "radius", "frame_length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rotating_table_rolling_disc.py",
        "source_group": "ports",
        "domain": "rotating_table_rolling_disc",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkLockRevolute", "ChLinkDistance", "ChLoadContainer", "ChLoadBodyTorque"],
        "constants": {"MASS": 30.0, "RADIUS": 0.5, "FRAME_LENGTH": 3.0, "WIDTH": 0.1, "TORQUE_Z": 20.0, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "torque-driven rolling disc on rotating table",
        "mechanism_summary": "A torque-driven collision-enabled wheel rolls on a high-friction table that can rotate about a vertical bearing, while a distance tether keeps the wheel on a circular frame.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with contact count, tether error, wheel/table angular velocity, torque, and speed diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "collision": "BULLET"}, "material": {"api": "ChContactMaterialNSC", "friction": 0.9, "rolling_friction": 0.001, "spinning_friction": 0.001, "restitution": 0.02}, "bodies": [{"name": "table", "api": "ChBodyEasyBox", "mass": 100, "size": [6.0, 0.08, 6.0], "collision": True, "link": "vertical revolute bearing"}, {"name": "wheel", "api": "ChBodyEasyCylinder", "axis": "z", "radius": 0.5, "width": 0.1, "mass": 30, "collision": True, "load": "20 Nm local z torque"}, {"name": "support", "api": "ChBody", "fixed": True, "visual": "pivot sphere"}], "links": [{"api": "ChLinkLockRevolute", "role": "table bearing"}, {"api": "ChLinkDistance", "role": "wheel circular tether", "distance": 0.5}], "validation": {"equations": ["tether_error=||wheel_anchor-support_anchor||-R", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a PyChrono demo of a torque-driven wheel rolling on a rotating table, with contact and tether diagnostics in no-vis mode?"
    precise_prompt = "Write a PyChrono rotating-table rolling-disc demo with Bullet collision, gravity (0,-9.81,0), NSC contact friction 0.9, rolling/spinning friction 0.001, a 100 kg collision table of size 6 by 0.08 by 6 m on a vertical ChLinkLockRevolute bearing, a 30 kg ChBodyEasyCylinder wheel with radius 0.5 and width 0.1 on the table, a ChLinkDistance tether of length 0.5 to a fixed support, a local +20 Nm z torque using ChLoadBodyTorque, dt=0.005, and no-vis diagnostics for wheel position/velocity/omega, table omega, contacts, max contacts, min wheel y, tether error, max tether error, max wheel speed, torque, radius, frame length, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rotating-table graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a contact wheel on a rotating table", "Use ChContactMaterialNSC and Bullet collision", "Use ChLinkLockRevolute for the table bearing", "Use ChLinkDistance for the wheel circular tether", "Use ChLoadBodyTorque for the wheel drive and ask for contact/tether diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rotating-table graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve mass, radius, table size, friction coefficients, torque, tether length, and step", "Map the table to a collision-enabled ChBodyEasyBox", "Map the wheel to a collision-enabled ChBodyEasyCylinder", "Map drive torque through ChLoadContainer and ChLoadBodyTorque", "Require contact counts, tether error, wheel omega, and table omega") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a rolling wheel driven by torque on a table that can rotate.", think("Use ChSystemNSC with Bullet collision", "Use ChContactMaterialNSC for wheel-table friction", "Use ChLinkLockRevolute for the table bearing", "Use ChLinkDistance to keep the wheel on the circular frame", "Validate contact count, tether error, wheel speed, and table angular velocity") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 30 kg, R=0.5 torque-driven rolling disc on a 100 kg rotating table with a distance tether.", think("Map the table to a massive collision box and revolute bearing", "Map the wheel to a z-axis cylinder with contact material", "Map the tether to ChLinkDistance with length R", "Map torque to ChLoadBodyTorque in a ChLoadContainer", "Map no-vis checks to max contacts, tether_error, wheel omega, and table omega") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity and Bullet collision", "Create a high-friction NSC contact material", "Build the collision table and constrain it with a vertical revolute joint", "Build the torque-driven cylinder wheel and visual spokes/shaft", "Add a fixed support and ChLinkDistance tether", "Apply torque through ChLoadContainer and ChLoadBodyTorque", "Print wheel state, table omega, contacts, tether error, torque, and counts") + "\n\n" + code_answer("rotating_table_rolling_disc_curated.py", "weak") + "\n\nThe tether diagnostic verifies that the circular guide constraint stays satisfied while contact and torque drive the wheel.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact material coefficients, masses, geometry, tether length, torque, and timestep", "Enable collision on both table and wheel", "Create the table bearing as a ChLinkLockRevolute", "Create the wheel tether with ChLinkDistance", "Apply a local z torque using ChLoadBodyTorque", "Track max_contacts, min_wheel_y, max_tether_error, and max speed", "Print all requested diagnostics in no-vis mode") + "\n\n" + code_answer("rotating_table_rolling_disc_curated.py", "precise") + "\n\nThis code exercises contact, a rotating support body, a distance constraint, and a body torque in one compact scene.", metadata),
        record(prefix, 7, "repair", "mixed", "My rotating-table wheel demo spins a cylinder but the table is fixed, there is no contact material, and I never check the tether. What should I repair?", think("Keep the mechanism as a torque-driven rolling disc on a rotating table", "Enable Bullet collision and give wheel/table a ChContactMaterialNSC", "Make the table a dynamic body constrained by ChLinkLockRevolute", "Add ChLinkDistance for the wheel-frame tether", "Validate contacts, table omega, tether error, and wheel state") + "\n\nTargeted repair:\n- Give both wheel and table collision shapes and the same frictional `ChContactMaterialNSC`.\n- Constrain the table with a real `ChLinkLockRevolute` instead of fixing it.\n- Add the `ChLinkDistance` tether and compute `tether_error=distance-R`.\n- Apply wheel torque with `ChLoadBodyTorque` and print contact count, table angular velocity, and tether error in `--no-vis`.", metadata),
    ]


def relative_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000147"
    diagnostics = ["q", "residuals", "max_abs_residual", "last", "path_norm", "link_count", "marker_count", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/relative_rotation_translation_mechanism.py",
        "source_group": "ports",
        "domain": "relative_coordinate_kinematic_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeCylinder", "QuatFromAngleAxis", "QuatFromAngleY"],
        "constants": {"LENGTH": 0.4, "WIDTH": 0.1, "Q0": "0.3*(1-cos(2*pi*t))", "Q1": "2*pi*q0", "Q2": "-(q1+q0)", "Q3": "q2/(3*2*pi)", "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "relative coordinate kinematic chain",
        "mechanism_summary": "Four fixed visual links and joint-axis markers replay coupled relative translation/rotation coordinates q0, q1, q2, and q3 with explicit residual checks for the coordinate relations.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with q values, coordinate residuals, last-link pose, path norm, and object counts."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"api": "ChBodyEasyBox", "count": 4, "fixed": True, "visual": "blue links with local body axes"}, {"api": "ChBody", "count": 4, "role": "joint-axis markers"}], "kinematics": {"q0": "0.3*(1-cos(2*pi*t))", "q1": "2*pi*q0", "q2": "-(q1+q0)", "q3": "q2/(3*(2*pi))", "axes": [[0, 0, 1], [1, 1, 1], [0, 1, 0], [0, 0, 1]]}, "validation": {"equations": ["r0=q1-2*pi*q0", "r1=q2+q1+q0", "r2=q3-q2/(3*2*pi)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono visualization of a four-link relative-coordinate mechanism and print residuals showing the coordinate relations are satisfied?"
    precise_prompt = "Write a PyChrono kinematic relative-coordinate chain with four visible fixed 0.4 by 0.1 by 0.1 m box links, local body-axis glyphs, four joint-axis markers, zero gravity, q0=0.3*(1-cos(2*pi*t)), q1=2*pi*q0, q2=-(q1+q0), q3=q2/(3*(2*pi)), axes z, (1,1,1), y, z, dt=0.001, and no-vis diagnostics for q, residuals r0=q1-2*pi*q0, r1=q2+q1+q0, r2=q3-q2/(3*2*pi), max residual, last-link position, path norm, link count, marker count, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this relative-coordinate graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a kinematic replay of coupled relative coordinates", "Use fixed ChBodyEasyBox links with body-axis visuals", "Use joint-axis markers to show each coordinate axis", "Drive q0 and derive q1, q2, and q3 from equations", "Ask for coordinate residuals and last-link pose diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this relative-coordinate graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve link dimensions, q equations, axes, duration step, and residual definitions", "Map links to visible fixed boxes", "Map orientations through QuatFromAngleAxis and QuatFromAngleY", "Map marker orientation to axis-quaternion helpers", "Require max_abs_residual and path_norm diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a four-link kinematic chain with coupled translation and rotation coordinates.", think("Use ChSystemNSC as a kinematic visualization host", "Use ChBodyEasyBox for four links", "Use cylinder and sphere visual shapes for joint axes", "Compute q0 through q3 from explicit equations", "Validate with residuals r0, r1, and r2") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a four-body relative coordinate chain with q1=2*pi*q0, q2=-(q1+q0), and q3=q2/(3*2*pi).", think("Map q0 to the driven translation profile", "Map q1 and q2 to rotations about the specified axes", "Map q3 to the final prismatic z translation", "Map visuals to fixed boxes and axis markers", "Map validation to equation residuals, last position, and path norm") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose four fixed visual links and four axis markers", "Drive q0=0.3*(1-cos(2*pi*t))", "Compute q1=2*pi*q0, q2=-(q1+q0), and q3=q2/(3*2*pi)", "Update link poses from axis rotations and translations", "Render body axes and joint-axis markers", "Compute residuals for all coordinate constraints", "Print q values, residuals, last-link position, path norm, and counts") + "\n\n" + code_answer("relative_coordinate_chain_curated.py", "weak") + "\n\nThis is a kinematic training example: the value is the explicit coordinate algebra plus visible axes and residual checks.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link dimensions, q equations, axes, and timestep", "Create visible ChBodyEasyBox links with local axis glyphs", "Create joint-axis marker bodies with cylinder and hub visuals", "Update positions and rotations every step from q values", "Compute r0, r1, and r2 from the coordinate equations", "Track maximum absolute residual", "Print all requested no-vis diagnostics") + "\n\n" + code_answer("relative_coordinate_chain_curated.py", "precise") + "\n\nThe residuals stay near machine precision because the pose update is driven directly from the coordinate equations.", metadata),
        record(prefix, 7, "repair", "mixed", "My relative-coordinate demo animates four boxes, but the q equations are hidden and I never check whether q1, q2, and q3 actually satisfy the constraints. What should I repair?", think("Keep the mechanism as a kinematic relative-coordinate chain", "Make q0, q1, q2, and q3 explicit functions", "Update link poses from those coordinates", "Add visible axis markers for every coordinate axis", "Validate residuals r0, r1, r2 and print max_abs_residual") + "\n\nTargeted repair:\n- Write the coordinate relations explicitly: `q1=2*pi*q0`, `q2=-(q1+q0)`, and `q3=q2/(3*2*pi)`.\n- Update link transforms from those q values rather than using unlabeled animation state.\n- Add axis markers so the translation/rotation directions are visible.\n- Add `--no-vis` diagnostics for q, residuals, maximum residual, last-link position, and path norm.", metadata),
    ]


def rigid_chain_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000148"
    diagnostics = ["count", "tip", "last_pos", "min_tip_y", "max_tip_speed", "max_visual_spring_extension", "mass", "k", "c", "bushings", "visual_springs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_3d_spring_chain.py",
        "source_group": "ports",
        "domain": "rigid_3d_bushing_spring_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring", "ChSolverPSOR"],
        "constants": {"COUNT": 20, "SX": 0.3, "BODY_LENGTH": 0.54, "BODY_HEIGHT": 0.2, "MASS": 2.0, "STIFFNESS": 200000.0, "DAMPING": 2000.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "3D rigid-body bushing spring chain",
        "mechanism_summary": "A 20-body chain of visible rigid boxes is connected by Cartesian ChLinkBushing spring-dampers, with a coil-rendered ChLinkTSDA visual at every connector under gravity.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip position, min tip height, max speed, visual spring extension, bushing count, and body/link counts."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "solver": "ChSolverPSOR"}, "bodies": [{"name": "support", "api": "ChBodyEasyBox", "fixed": True}, {"api": "ChBodyEasyBox", "count": 20, "mass": 2.0, "size": [0.54, 0.2, 0.2], "visual": "blue rigid links with connector markers"}], "links": [{"api": "ChLinkBushing", "count": 20, "translational_k": 200000.0, "translational_c": 2000.0}, {"api": "ChLinkTSDA", "count": 20, "spring_force": 0, "visual": "coil at every bushing"}], "validation": {"equations": ["tip=last_body.TransformPointLocalToParent((SX,0,CONNECTOR_Z))", "spring_extension=|L-L0|"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono 3D rigid-body spring chain with visible coil connectors and a headless tip-deflection report?"
    precise_prompt = "Write a PyChrono 3D rigid-body bushing spring chain with 20 visible box bodies, SX=0.3, body length 0.54, body height 0.2, mass 2 kg, gravity (0,-9.81,0), translational ChLinkBushing stiffness 2e5 N/m and damping 2e3 Ns/m in x/y/z, zero rotational bushing stiffness, a ChVisualShapeSpring coil at every connector using zero-force ChLinkTSDA, a fixed support at the left, PSOR solver with 80 iterations, dt=0.0001, and no-vis diagnostics for body count, tip position, last body position, min tip y, max tip speed, max visual spring extension, mass, k, c, bushing count, visual spring count, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this 3D spring-chain graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a chain of rigid bodies coupled by Cartesian spring-dampers", "Use ChLinkBushing for the physical translational compliance", "Use ChLinkTSDA with ChVisualShapeSpring for coil visuals at each connector", "Keep a fixed support at the left and gravity in -y", "Ask for tip deflection, spring extension, speed, and counts") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this 3D spring-chain graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve count, body dimensions, mass, stiffness, damping, gravity, solver, and step", "Map each physical connector to ChLinkBushing with translational k/c", "Map every connector visual to a coil-rendered ChLinkTSDA", "Compute the tip from the last body local endpoint", "Require min_tip_y, max_tip_speed, spring extension, and object counts") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a 3D chain of rigid bodies connected by Cartesian spring-dampers.", think("Use ChSystemNSC with gravity", "Use ChBodyEasyBox for each rigid link and fixed support", "Use ChLinkBushing for translational spring-damper behavior", "Use ChVisualShapeSpring on TSDA links for coil visualization", "Validate with tip position, max connector extension, and counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 20-body rigid 3D spring chain with k=2e5, c=2e3, 2 kg bodies, and coil visuals.", think("Map the 20 links to visible ChBodyEasyBox bodies", "Map the left support to a fixed body", "Map each connector to ChLinkBushing with x/y/z stiffness and damping", "Map each visual spring to a zero-force ChLinkTSDA", "Map diagnostics to tip, min tip y, max speed, spring extension, and counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity and a PSOR solver", "Create a fixed support and 20 visible rigid box bodies", "Set each body mass and inertia to match the 3D chain", "Connect each body to the previous body using ChLinkBushing", "Add a zero-force ChLinkTSDA coil at every connector", "Track tip position from the last body's local endpoint", "Print min tip y, max tip speed, visual spring extension, stiffness, damping, and counts") + "\n\n" + code_answer("rigid_3d_bushing_spring_chain_curated.py", "weak") + "\n\nThe physical spring-damper behavior is in the bushings; the TSDA links are included so the chain has visible coil springs at each connector.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact count, dimensions, mass, stiffness, damping, solver iterations, gravity, and timestep", "Create all rigid bodies with visible box shapes and connector markers", "Build diagonal ChMatrix66d stiffness and damping matrices", "Connect the chain with ChLinkBushing objects", "Attach coil ChVisualShapeSpring visuals through zero-force TSDA links", "Measure tip, min_tip_y, max_tip_speed, and max_visual_spring_extension", "Print all requested diagnostics in no-vis mode") + "\n\n" + code_answer("rigid_3d_bushing_spring_chain_curated.py", "precise") + "\n\nThis record is meant to teach that bushing compliance and spring visualization are separate pieces of the PyChrono model.", metadata),
        record(prefix, 7, "repair", "mixed", "My 3D spring chain has a lot of boxes and decorative coils, but the bodies are not physically connected by spring-dampers. What should I repair?", think("Keep the intended mechanism as a 3D rigid-body spring chain", "Use ChLinkBushing for the Cartesian spring-damper connectors", "Use diagonal ChMatrix66d matrices for x/y/z k and c", "Keep ChLinkTSDA coils only for visualization", "Validate tip deflection, connector extension, bushing count, and visual spring count") + "\n\nTargeted repair:\n- Add a `ChLinkBushing` between each pair of neighboring bodies and the fixed support with translational stiffness/damping set in a `ChMatrix66d`.\n- Keep the `ChVisualShapeSpring` coils on zero-force `ChLinkTSDA` links so the connectors are visible.\n- Do not rely on decorative coils alone to carry the dynamics.\n- Add `--no-vis` diagnostics for the chain tip, `max_visual_spring_extension`, `bushings`, `visual_springs`, and model counts.", metadata),
    ]


def main() -> int:
    groups = [
        ("bushing_intrinsic_cases_records.jsonl", bushing_records()),
        ("rotating_table_rolling_disc_records.jsonl", rotating_table_records()),
        ("relative_coordinate_chain_records.jsonl", relative_records()),
        ("rigid_3d_bushing_spring_chain_records.jsonl", rigid_chain_records()),
    ]
    rows: list[dict] = []
    for filename, group in groups:
        write_jsonl(MANUAL_DIR / filename, group)
        rows.extend(group)
    append_to_batch(rows)
    print(f"wrote {len(rows)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
