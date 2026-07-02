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


def beams_constr_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_beams_constr_iga_euler_curated.py").read_text(encoding="utf-8")
    diagnostics = ["motor_angle", "command_angle", "tip_top_gap", "down_crank_gap", "max_tip_deflection", "max_constraint_norm", "nodes", "elements"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/beams_constr.py",
        "source_group": "fea",
        "domain": "fea_iga_euler_beam_crank_constraints",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChBuilderBeamIGA", "ChBeamSectionCosserat", "ChBuilderBeamEuler", "ChLinkMateGeneric", "ChLinkMotorRotationAngle", "ChTimestepperHHT", "ChVisualShapeFEA"],
        "constants": {"L": 1.0, "H": 0.25, "K": 0.05, "IGA_SPANS": 32, "IGA_ORDER": 3, "E": 73.0e9, "DENSITY": 2700.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "IGA beam connected to Euler beams and a driven crank",
        "mechanism_summary": "a cubic IGA horizontal beam is tied to a vertical Euler beam, which is tied to a short Euler crank beam and a rigid crank body driven by a prescribed angle motor.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after preserving FEA builder/node-vector lifetimes for Python bindings."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity_on_mesh": False, "timestepper": "ChTimestepperHHT"},
        "mesh": {
            "horizontal_beam": {"api": "ChBuilderBeamIGA", "spans": 32, "order": 3, "start": [0, 0, 0], "end": [1, 0, 0], "section": "rectangular Cosserat 0.10 x 0.01"},
            "vertical_beam": {"api": "ChBuilderBeamEuler", "elements": 3, "start": [1, 0, 0.0001], "end": [1, -0.25, 0.0001], "diameter": 0.024},
            "crank_beam": {"api": "ChBuilderBeamEuler", "elements": 3, "start": [0.95, -0.25, 0.0001], "end": [1, -0.25, 0.0001], "diameter": 0.048},
        },
        "constraints": [
            {"api": "ChLinkMateGeneric", "between": ["vertical_top", "iga_tip"], "coords": ["x", "y", "z"]},
            {"api": "ChLinkMateGeneric", "between": ["crank_beam_root", "rigid_crank"], "coords": ["x", "y", "z", "Rx", "Ry", "Rz"]},
            {"api": "ChLinkMateGeneric", "between": ["vertical_bottom", "crank_beam_tip"], "coords": ["x", "y", "z", "Rx", "Ry"]},
        ],
        "motor": {"api": "ChLinkMotorRotationAngle", "law": "theta(t)=-pi(1-cos(pi*t/0.4))/2 for t<=0.4, else pi"},
        "validation": {"equations": ["gap_tip_top=||p_tip-p_top||", "constraint_norm=sqrt(sum(g_i^2))"], "diagnostics": diagnostics},
    }
    weak = "Can you build a PyChrono FEA demo where a flexible beam is pushed through a little crank linkage? I want the beam/constraint mechanism visible and a headless check that the joints are staying tied together."
    precise = "Write a PyChrono FEA beam-constraint demo with ChSystemSMC, a 1 m cubic IGA Cosserat beam from (0,0,0) to (1,0,0) using 32 spans and a 0.10 by 0.01 m aluminum-like section, a 3-element vertical Euler beam from (1,0,0.0001) to (1,-0.25,0.0001), a 3-element short crank Euler beam from (0.95,-0.25,0.0001) to (1,-0.25,0.0001), a rigid crank body, ChLinkMotorRotationAngle with the cosine-ramp angle law, three ChLinkMateGeneric constraints with the same constrained coordinates as the source mechanism, FEA surface/glyph visualization, dt=0.001, and no-vis diagnostics for motor angle, tip-to-top gap, bottom-to-crank gap, max tip deflection, max constraint norm, node count, and element count."
    prefix = "pychrono_manual_gold_v2_000085"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this constrained FEA beam graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the mechanism as an IGA beam tip pulled through Euler-beam links",
            "Translate the angle motor law into crank motion instead of a force load",
            "Keep the three ChLinkMateGeneric coordinate masks in the request",
            "Ask for FEA surface/glyph visualization and visible crank body",
            "Validate gaps and constraint violation norms, not only node counts",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this constrained FEA beam graph into a parameter-specific engineering request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve beam lengths, offsets, element counts, and Cosserat/Euler section choices",
            "Use theta(t)=-pi(1-cos(pi*t/0.4))/2 before the hold angle",
            "Constrain xyz at the IGA/Euler tie and five or six coordinates at the crank ties",
            "Use HHT or a stiff-compatible solver setup for constrained FEA",
            "Report motor angle, beam gaps, constraint norm, nodes, and elements",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a flexible beam connected to a driven crank through FEA beam constraints.", think(
            "Use ChSystemSMC and ChMesh",
            "Create one ChBuilderBeamIGA beam and two ChBuilderBeamEuler beams",
            "Tie node pairs with ChLinkMateGeneric coordinate masks",
            "Drive the rigid crank with ChLinkMotorRotationAngle",
            "Expose node gaps and link constraint violations",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for the 1 m IGA beam, vertical Euler beam, crank Euler beam, three generic mate constraints, and cosine-ramp angle motor.", think(
            "Map the horizontal member to ChBuilderBeamIGA with cubic order",
            "Map the connector and crank arms to ChBuilderBeamEuler",
            "Map the node-to-node and node-to-body ties to ChLinkMateGeneric",
            "Map the prescribed crank rotation to ChLinkMotorRotationAngle plus a ChFunction subclass",
            "Map validation to p-norm gaps and GetConstraintViolation vectors",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC, a fixed truss, and a visible rigid crank body",
            "Create the cubic IGA Cosserat beam and keep builder/node-vector lifetimes alive",
            "Create vertical and crank Euler beams with circular sections",
            "Add ChLinkMateGeneric constraints with xyz, xyz+all rotations, and xyz+Rx+Ry masks",
            "Drive the crank with theta(t)=-pi(1-cos(pi*t/0.4))/2 then hold at pi",
            "Attach ChVisualShapeFEA surface/glyph visualization and use HHT for the constrained FEA",
            "Print motor angle, command angle, node gaps, tip deflection, constraint norm, nodes, and elements",
            "Keep exact coordinates, section sizes, coordinate masks, motor law, and timestep" if strength == "precise" else "Choose stable defaults that preserve the IGA/Euler crank-constraint mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis diagnostics check both geometry gaps and Chrono constraint residuals, which is more useful than only confirming the mesh was created.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My FEA beam-crank example sometimes crashes in Python after I build the beams, and the diagnostics only print node counts. How should I repair it?", think(
        "Keep the IGA beam, Euler connector, crank beam, and angle motor",
        "Retain Python references to builders, sections, and node arrays",
        "Check ChLinkMateGeneric coordinate masks against the intended constraints",
        "Add gap and constraint residual diagnostics",
        "Keep FEA visual shapes for surface and node coordinate systems",
    ) + "\n\nTargeted repair:\n- Store the `ChBuilderBeamIGA`, both `ChBuilderBeamEuler` objects, sections, and returned node vectors for the lifetime of the system.\n- Keep the IGA tip/vertical top tie constrained in xyz only.\n- Keep the crank root to rigid body tie constrained in all six coordinates.\n- Keep the vertical bottom to crank tip tie constrained in xyz/Rx/Ry but free in Rz.\n- Add no-vis checks for `||p_tip-p_top||`, `||p_down-p_crank||`, `GetConstraintViolation()` norms, and the commanded versus actual motor angle.", metadata))
    return rows


def iga_rotor_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_iga_jeffcott_rotor_curated.py").read_text(encoding="utf-8")
    diagnostics = ["motor_speed", "command_speed", "max_mid_displacement", "max_flywheel_gap", "max_bearing_violation", "shaft_length", "nodes", "elements"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/beamsIGA.py",
        "source_group": "fea",
        "domain": "fea_iga_jeffcott_rotor",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChBuilderBeamIGA", "ChBeamSectionCosserat", "ChBodyEasyCylinder", "ChLinkMateFix", "ChLinkMateGeneric", "ChLinkMotorRotationSpeed", "ChVisualShapeFEA"],
        "constants": {"L": 6.0, "RO": 0.050, "RI": 0.045, "DENSITY": 7800.0, "YOUNG": 210.0e9, "SPANS": 20, "ORDER": 1, "SPEED_BASE": 60.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "IGA Jeffcott rotor with midpoint flywheel",
        "mechanism_summary": "a hollow IGA Cosserat shaft carries an eccentric flywheel at midspan, is bearing-constrained at one end, and is spun by a speed motor with a two-stage ramp.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with rotor speed, flywheel attachment gap, and bearing violation diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, -9.81, 0], "mesh_automatic_gravity": True},
        "shaft": {"api": "ChBuilderBeamIGA", "spans": 20, "order": 1, "start": [0, 0, 0], "end": [6, 0, 0], "section": {"type": "hollow circular Cosserat", "ro": 0.05, "ri": 0.045, "E": 210.0e9, "density": 7800}},
        "flywheel": {"api": "ChBodyEasyCylinder", "axis": "Y", "radius": 0.24, "height": 0.10, "density": 7800, "offset_from_mid_node": [0, 0.05, 0], "joint": "ChLinkMateFix"},
        "boundary": {"bearing": "ChLinkMateGeneric(False, True, True, False, True, True)", "motor": "ChLinkMotorRotationSpeed at first shaft node"},
        "motor_law": {"equation": "0.8*w smooth ramp to 0.5s, hold to 1.0s, smooth ramp to 1.2*w by 1.25s, w=60"},
        "validation": {"equations": ["flywheel_gap=||p_mid-(p_flywheel-[0,0.05,0])||", "bearing_norm=sqrt(sum(g_i^2))"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono Jeffcott-rotor style FEA example with an IGA shaft, a small flywheel on the middle, and a no-vis check for the spin-up?"
    precise = "Write a PyChrono IGA Jeffcott rotor demo with a 6 m hollow Cosserat beam shaft, outer radius 0.050 m, inner radius 0.045 m, density 7800 kg/m^3, Young modulus 210 GPa, 20 IGA spans of order 1, gravity enabled on the mesh, a ChBodyEasyCylinder flywheel of radius 0.24 m and height 0.10 m fixed to the mid-node with a +0.05 m y-offset, a generic bearing at the far node constraining y/z/Ry/Rz, a ChLinkMotorRotationSpeed at the first node with the 0.8w to 1.2w smooth speed ramp where w=60, FEA surface/node-glyph visualization, dt=0.002, and no-vis diagnostics for command speed, motor speed, midpoint displacement, flywheel attachment gap, bearing violation, nodes, and elements."
    prefix = "pychrono_manual_gold_v2_000086"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this Jeffcott rotor API graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the shaft as a hollow IGA Cosserat beam",
            "Translate the midpoint cylinder plus ChLinkMateFix as a flywheel",
            "Translate the generic bearing mask as the far-end support",
            "Describe the motor as a smooth spin-up speed function",
            "Ask for speed, flywheel-gap, and bearing-residual diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this Jeffcott rotor API graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve hollow shaft radii, length, material, spans, and order",
            "Attach the flywheel to the mid node with ChLinkMateFix",
            "Constrain the far end with y/z/Ry/Rz bearing coordinates",
            "Use the 0.8w-to-1.2w speed ramp with w=60",
            "Validate motor speed, command speed, midpoint motion, flywheel gap, and bearing norm",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for an IGA rotor shaft with a center flywheel and a speed motor.", think(
            "Use ChSystemSMC and a gravity-enabled ChMesh",
            "Use ChBuilderBeamIGA with ChBeamSectionCosserat",
            "Use ChBodyEasyCylinder for the flywheel",
            "Attach the flywheel with ChLinkMateFix and support the end with ChLinkMateGeneric",
            "Drive the first node with ChLinkMotorRotationSpeed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 6 m hollow IGA Jeffcott rotor with midpoint flywheel, end bearing, and a 60 rad/s two-stage speed ramp.", think(
            "Map the hollow shaft properties into Cosserat inertia and elasticity",
            "Map the midspan mass to a cylinder body fixed to the mid FEA node",
            "Map the bearing to ChLinkMateGeneric with y/z/Ry/Rz locked",
            "Map the speed law to a ChFunction subclass on ChLinkMotorRotationSpeed",
            "Map validation to speed tracking, flywheel gap, and bearing violation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Create a gravity-enabled ChSystemSMC/ChMesh",
            "Build the hollow circular Cosserat section from area, Iyy/Izz, and J",
            "Use ChBuilderBeamIGA for the 6 m shaft and pick the midpoint node",
            "Place a visible ChBodyEasyCylinder flywheel offset from the mid node and fix it with ChLinkMateFix",
            "Create the far bearing with ChLinkMateGeneric and the spin motor with ChLinkMotorRotationSpeed",
            "Implement the smooth speed ramp and keep the function object alive",
            "Print command speed, motor speed, mid displacement, flywheel gap, bearing norm, shaft length, nodes, and elements",
            "Keep exact radii, material, speed law, bearing mask, flywheel offset, and timestep" if strength == "precise" else "Choose stable defaults that preserve the IGA Jeffcott rotor mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe flywheel-gap diagnostic verifies that the rigid disk is fixed to the FEA midpoint rather than merely drawn near the shaft.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My rotor script spins a beam, but the record does not prove the flywheel is attached or that the bearing is behaving. What should I add?", think(
        "Keep the IGA shaft and midpoint flywheel",
        "Verify the ChLinkMateFix between mid node and flywheel",
        "Verify the ChLinkMateGeneric bearing residual",
        "Compare motor speed with the speed-ramp function",
        "Expose shaft node and element counts",
    ) + "\n\nTargeted repair:\n- Print `command_speed = speed_fun.GetVal(system.GetChTime())` and `motor.GetMotorAngleDt()`.\n- Compute `flywheel_gap = ||mid_node_pos - (flywheel_pos - (0,0.05,0))||`.\n- Compute a norm of `bearing.GetConstraintViolation()`.\n- Keep the ChFunction speed-ramp object alive in Python.\n- Use FEA surface and node-CSYS visualization so the shaft and rotor state are visible in Irrlicht.", metadata))
    return rows


def dynamic_load_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_dynamic_custom_load_curated.py").read_text(encoding="utf-8")
    diagnostics = ["custom_force", "force_norm", "max_force_norm", "load_node", "load_vel", "max_load_speed", "beam_tip", "nodes", "elements"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/loads_dynamic.py",
        "source_group": "fea",
        "domain": "fea_dynamic_custom_stiff_load",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzrot", "ChElementBeamEuler", "ChLinkMateGeneric", "ChLoadContainer", "ChLoadCustom", "ChTimestepperEulerImplicitLinearized", "ChSolverMINRES", "ChVisualShapeFEA"],
        "constants": {"BEAM_LENGTH": 2.0, "SECTION": [0.1, 0.2], "YOUNG": 0.01e9, "DENSITY": 1500.0, "KX": 100.0, "KY": 400.0, "DX": 0.6, "DY": 0.9, "X_OFFSET": 2.0, "Y_OFFSET": 5.0, "X_FORCE": 50.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "Euler beam plus stiff custom load on an FEA node",
        "mechanism_summary": "a clamped Euler beam is created alongside a separate ChNodeFEAxyz receiving a ChLoadCustom spring-damper/force law in the xy plane.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; the custom load object is retained to keep the Python callback alive."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "solver": "ChSolverMINRES", "timestepper": "ChTimestepperEulerImplicitLinearized"},
        "beam": {"nodes": [{"api": "ChNodeFEAxyzrot", "pos": [0, 0, 0], "mass": 0}, {"api": "ChNodeFEAxyzrot", "pos": [2, 0, 0], "mass": 0}], "element": "ChElementBeamEuler", "section": "0.1 x 0.2, E=0.01e9, G=0.003e9, density=1500, Rayleigh=0.2", "clamp": "ChLinkMateGeneric all coordinates at node A"},
        "load": {"container": "ChLoadContainer", "node": {"api": "ChNodeFEAxyz", "pos": [2, 10, 3]}, "api": "ChLoadCustom", "law": "Qx=50-100(x-2)-0.6vx, Qy=-400(y-5)-0.9vy, Qz=0", "is_stiff": True},
        "validation": {"equations": ["F=(50-kx(x-2)-dx*vx, -ky(y-5)-dy*vy, 0)", "force_norm=||F||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono FEA example with a clamped Euler beam and a custom stiff load on a node, with a headless force-law check?"
    precise = "Write a PyChrono dynamic FEA load demo with ChSystemSMC, two ChNodeFEAxyzrot beam nodes at (0,0,0) and (2,0,0), zero nodal mass, one ChElementBeamEuler with a 0.1 by 0.2 m section, E=0.01e9, shear modulus 0.003e9, density 1500, Rayleigh damping 0.2, a fully fixed generic mate at node A, a ChLoadContainer, a separate ChNodeFEAxyz at (2,10,3), a ChLoadCustom stiff law Qx=50-100(x-2)-0.6vx, Qy=-400(y-5)-0.9vy, Qz=0, MINRES, Euler implicit linearized stepping at dt=0.001, FEA moment/node visualization, and no-vis diagnostics for node position/velocity, custom force, force norm, max force norm, max node speed, beam tip, nodes, and elements."
    prefix = "pychrono_manual_gold_v2_000087"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this dynamic custom-load graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a clamped Euler beam plus a separate loaded FEA node",
            "Translate ChLoadCustom as a user-defined stiff spring-damper law",
            "Keep the force equation in the request because it defines the mechanism",
            "Mention MINRES and implicit stepping for the stiff load",
            "Ask for force and load-node diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this dynamic custom-load graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve beam node locations, section dimensions, material constants, and clamp",
            "Preserve the separate ChNodeFEAxyz load node at (2,10,3)",
            "Use Qx=50-100(x-2)-0.6vx and Qy=-400(y-5)-0.9vy",
            "Mark the load stiff so Chrono can form tangent contributions",
            "Validate force norm, load-node speed, beam tip, nodes, and elements",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a dynamic FEA custom load test.", think(
            "Use ChSystemSMC and ChMesh",
            "Create a two-node Euler beam and clamp node A",
            "Add a ChLoadContainer",
            "Subclass ChLoadCustom for the planar spring-damper load",
            "Use MINRES and Euler implicit linearized stepping",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a two-node Euler beam and a ChLoadCustom node load with Qx=50-100(x-2)-0.6vx and Qy=-400(y-5)-0.9vy.", think(
            "Map the beam to ChNodeFEAxyzrot plus ChElementBeamEuler",
            "Map the clamp to ChLinkMateGeneric with all coordinates constrained",
            "Map the loaded point to ChNodeFEAxyz",
            "Map the force law to a ChLoadCustom.ComputeQ override",
            "Map validation to force, node velocity, and beam-tip diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build the clamped two-node Euler beam with the source section and damping constants",
            "Add a separate ChNodeFEAxyz load node at (2,10,3)",
            "Subclass ChLoadCustom and implement Qx=50-kx(x-x0)-dx*vx and Qy=-ky(y-y0)-dy*vy",
            "Return IsStiff=True and retain the Python load object",
            "Use MINRES and ChTimestepperEulerImplicitLinearized",
            "Attach FEA moment and node-CSYS visualization",
            "Print load-node position/velocity, custom force, force norm, max force, max speed, beam tip, nodes, and elements",
            "Keep exact stiffness, damping, offsets, force bias, section constants, solver, and timestep" if strength == "precise" else "Choose stable defaults that preserve the stiff ChLoadCustom node-load mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe force equation is repeated in the diagnostic output so a no-vis run can verify the callback is computing the intended generalized load.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My custom-load FEA code runs, but after extraction the callback either disappears or the output does not show what force was applied. What should I fix?", think(
        "Keep the ChLoadCustom callback mechanism",
        "Retain the custom load object in Python for the system lifetime",
        "Compute the same Q law both inside the callback and in diagnostics",
        "Use a stiff-compatible solver and timestepper",
        "Print force norm and load-node velocity",
    ) + "\n\nTargeted repair:\n- Store `custom_load` in the returned item dictionary or another long-lived owner after `load_container.Add(custom_load)`.\n- Implement `IsStiff()` as `True` for the spring-damper law.\n- In `ComputeQ`, fill `self.load_Q` in x/y/z order.\n- Use `ChSolverMINRES` and `ChTimestepperEulerImplicitLinearized` for this FEA load case.\n- Add no-vis output for the evaluated force vector, `||F||`, load-node velocity, max speed, and beam-tip position.", metadata))
    return rows


def contact_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_contact_surfaces_curated.py").read_text(encoding="utf-8")
    diagnostics = ["contacts", "max_contacts", "cube", "sphere", "min_cube_y", "min_sphere_y", "tet_nodes", "tet_elements", "cable_nodes", "cable_elements"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/contacts.py",
        "source_group": "fea",
        "domain": "fea_contact_surface_mesh_node_cloud",
        "api_tags": ["ChSystemSMC", "ChCollisionSystem", "ChContactMaterialSMC", "ChBodyEasyBox", "ChBodyEasySphere", "ChMeshFileLoader", "ChContactSurfaceMesh", "ChBuilderCableANCF", "ChContactSurfaceNodeCloud", "ChSolverMINRES", "ChVisualShapeFEA"],
        "constants": {"CONTACT_YOUNG": 1.0e5, "FRICTION": 0.3, "RESTITUTION": 0.2, "MARGIN": 0.006, "SPHERE_SWEPT_THICKNESS": 0.002, "NODE_CLOUD_RADIUS": 0.025, "CABLE_ELEMENTS": 10, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "FEA contact surfaces for tetra meshes and ANCF cable nodes",
        "mechanism_summary": "SMC Bullet contact is configured for a rigid floor and falling bodies, tetrahedral FEA boundary faces are exposed through ChContactSurfaceMesh, and an ANCF cable uses ChContactSurfaceNodeCloud.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with gravity, contact count, TetGen mesh, and node-cloud cable diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, -9.81, 0], "margin": 0.006, "effective_curvature_radius": 1.0},
        "material": {"api": "ChContactMaterialSMC", "young": 1.0e5, "friction": 0.3, "restitution": 0.2, "adhesion": 0},
        "rigid_contacts": [{"api": "ChBodyEasyBox", "size": [2.0, 0.1, 2.0], "fixed": True}, {"api": "ChBodyEasyBox", "size": [0.1, 0.1, 0.1], "pos": [0.6, 0.5, 0.6]}, {"api": "ChBodyEasySphere", "radius": 0.1, "pos": [0.8, 0.5, 0.6]}],
        "fea_contacts": {"tet_mesh": "ChMeshFileLoader.FromTetGenFile + ChContactSurfaceMesh.AddFacesFromBoundary", "cable": "ChBuilderCableANCF + ChContactSurfaceNodeCloud.AddAllNodes(radius=0.025)", "sweep": 0.002},
        "validation": {"equations": ["max_contacts=max(system.GetNumContacts())", "node_cloud_radius=diameter/2"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono FEA contact demo with a deformable mesh contact surface and an ANCF cable node cloud, plus a headless contact-count check?"
    precise = "Write a PyChrono FEA contact-surface demo using ChSystemSMC with Bullet collision, gravity (0,-9.81,0), default curvature radius 1, collision margin 0.006, an SMC contact material with Young modulus 1e5, friction 0.3, restitution 0.2, a fixed 2 by 0.1 by 2 m floor, a falling 0.1 m cube at (0.6,0.5,0.6), a falling 0.1 m sphere at (0.8,0.5,0.6), TetGen beam.node/beam.ele solids exposed with ChContactSurfaceMesh.AddFacesFromBoundary using sweep 0.002, a 10-element ANCF cable from (0,0.1,-0.1) to (0.5,0.13,-0.1) with ChContactSurfaceNodeCloud radius 0.025, FEA speed/contact visualization, MINRES, dt=0.0005, and no-vis diagnostics for contact counts, falling-body positions, min heights, TetGen nodes/elements, cable nodes/elements, sweep, and node-cloud radius."
    prefix = "pychrono_manual_gold_v2_000088"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this FEA contact graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as SMC Bullet contact with rigid and FEA surfaces",
            "Translate tetra boundary faces to ChContactSurfaceMesh",
            "Translate the ANCF cable contact to a node cloud radius",
            "Mention falling rigid bodies and floor material",
            "Ask for contact count, mesh size, and node-cloud diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this FEA contact graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve Bullet collision, SMC material, margin, and gravity settings",
            "Create floor, cube, and sphere as colliding visual bodies",
            "Load TetGen solids and expose boundary faces with sweep thickness",
            "Create the ANCF cable and add all nodes to ChContactSurfaceNodeCloud",
            "Validate contact counts, body heights, TetGen mesh size, and cable mesh size",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for FEA mesh and cable contact surfaces.", think(
            "Use ChSystemSMC with Bullet collision",
            "Use ChContactMaterialSMC for all contact shapes",
            "Use ChContactSurfaceMesh for tetra boundary faces",
            "Use ChContactSurfaceNodeCloud for ANCF cable nodes",
            "Report contacts and mesh sizes in no-vis mode",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for SMC rigid contacts, TetGen boundary-face contact, and ANCF cable node-cloud contact with a 0.025 m radius.", think(
            "Map the collision system to ChCollisionSystem.Type_BULLET",
            "Map the rigid objects to ChBodyEasyBox and ChBodyEasySphere",
            "Map TetGen solids to ChMeshFileLoader plus ChContactSurfaceMesh",
            "Map cable geometry to ChBuilderCableANCF plus ChContactSurfaceNodeCloud",
            "Map validation to GetNumContacts and node/element counts",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Create ChSystemSMC with Bullet collision, explicit gravity, margin, and contact curvature radius",
            "Create an SMC contact material and assign it to the floor, cube, and sphere",
            "Load TetGen beam.node/beam.ele solids and add a ChContactSurfaceMesh boundary surface",
            "Build a 10-element ANCF cable and add ChContactSurfaceNodeCloud with radius 0.025",
            "Attach FEA speed, contact-surface, and node-dot visual shapes",
            "Use MINRES with warm start for contact-heavy FEA",
            "Print current/max contacts, falling-body positions and min heights, tet/cable mesh sizes, sweep, and node-cloud radius",
            "Keep exact material, margin, sweep, cable geometry, body positions, solver, and timestep" if strength == "precise" else "Choose stable defaults that preserve rigid/FEA/cable contact-surface behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis run reports both contact counts and FEA mesh sizes so it verifies the contact surfaces were actually created.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My FEA contact example renders meshes, but the bodies pass through or the validator cannot tell whether contact surfaces exist. What should I repair?", think(
        "Keep the rigid floor, falling bodies, tetra mesh contact surface, and cable node cloud",
        "Use a shared ChContactMaterialSMC for collision-enabled geometry",
        "Set Bullet collision, suggested margin, and gravity explicitly",
        "Add boundary faces and cable nodes to contact surfaces",
        "Print contact counts and mesh sizes in no-vis mode",
    ) + "\n\nTargeted repair:\n- Call `system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)` and set gravity explicitly.\n- Assign `ChContactMaterialSMC` to the floor, falling cube, falling sphere, `ChContactSurfaceMesh`, and `ChContactSurfaceNodeCloud`.\n- After loading TetGen elements, call `contact_surface.AddFacesFromBoundary(mesh, sweep_thickness)`.\n- For the ANCF cable, call `node_cloud.AddAllNodes(cable_mesh, 0.025)`.\n- Add no-vis output for `system.GetNumContacts()`, `max_contacts`, TetGen node/element counts, cable node/element counts, and falling-body minimum heights.", metadata))
    return rows


def main() -> int:
    groups = [
        ("fea_beams_constr_iga_euler_records.jsonl", beams_constr_records()),
        ("fea_iga_jeffcott_rotor_records.jsonl", iga_rotor_records()),
        ("fea_dynamic_custom_load_records.jsonl", dynamic_load_records()),
        ("fea_contact_surfaces_records.jsonl", contact_records()),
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
