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


def seven_records(prefix: str, code_file: str, metadata: dict, graph: dict, weak_prompt: str, precise_prompt: str, prompt_lines: dict, api_lines: dict, code_lines: dict, repair_prompt: str, repair_lines: list[str], repair_answer: str) -> list[dict]:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono mechanism graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(*prompt_lines["weak"]) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono mechanism graph into a parameter-specific engineering request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(*prompt_lines["precise"]) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", api_lines["weak_user"], think(*api_lines["weak"]) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", api_lines["precise_user"], think(*api_lines["precise"]) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think(*code_lines["weak"]) + f"\n\n```python\n{variant_code(code, 'weak')}```\n\n{code_lines['note_weak']}", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think(*code_lines["precise"]) + f"\n\n```python\n{variant_code(code, 'precise')}```\n\n{code_lines['note_precise']}", metadata),
        record(prefix, 7, "repair", "mixed", repair_prompt, think(*repair_lines) + "\n\n" + repair_answer, metadata),
    ]
    return rows


def cable_records() -> list[dict]:
    diagnostics = ["chains", "nodes", "elements", "left_elements", "right_elements", "end_body_last", "max_end_body_y", "min_root_gap", "max_node_body_gap"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/demo_FEA_cables.py",
        "source_group": "fea",
        "domain": "fea_ancf_cable_model3_multichain",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChBuilderCableANCF", "ChBeamSectionCable", "ChBodyEasyBox", "ChLinkNodeFrame", "ChLinkNodeSlopeFrame", "ChSolverSparseQR", "ChTimestepperEulerImplicitLinearized", "ChVisualShapeFEA"],
        "constants": {"CHAINS": 6, "DIAMETER": 0.015, "YOUNG": 0.01e9, "STEP": 0.01, "LEFT_ELEMENTS_SUM": 21, "RIGHT_ELEMENTS_SUM": 27},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "ANCF cable Model3 multi-chain with node-frame body links",
        "mechanism_summary": "six ANCF cable chains of different element counts are hinged to a fixed support, connected through intermediate boxes, and terminated with end boxes through node-frame and node-slope constraints.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with SparseQR and node/body gap diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "solver": "ChSolverSparseQR", "timestepper": "ChTimestepperEulerImplicitLinearized"},
        "section": {"api": "ChBeamSectionCable", "diameter": 0.015, "young": 0.01e9, "rayleigh": 0.0},
        "model": {"name": "Model3", "chains": 6, "left_cable_elements": "1+j", "right_cable_elements": "1+(6-j)", "loads": "left cable terminal node force (0,-0.2,0)"},
        "links": ["root ChLinkNodeFrame hinge to fixed truss", "terminal ChLinkNodeFrame to box", "terminal ChLinkNodeSlopeFrame with direction (1,0,0)", "second cable start tied to intermediate box", "second cable end tied to final box"],
        "visualization": ["ChVisualShapeFEA DataType_ELEM_BEAM_MZ", "node dots", "visible intermediate/end boxes"],
        "validation": {"equations": ["gap=||node-body_anchor||", "total_elements=sum(1+j)+sum(1+chains-j)"], "diagnostics": diagnostics},
    }
    weak = "Can you make the PyChrono FEA cable demo with several ANCF cable chains and boxes attached at the ends, plus a no-vis check that the node-to-body constraints are not drifting?"
    precise = "Write a PyChrono FEA cable Model3 demo with 6 chains, ChBeamSectionCable diameter 0.015, Young modulus 0.01e9, a fixed support, left ANCF cable element counts 1+j, right counts 1+(6-j), a (0,-0.2,0) nodal force on each left cable terminal node, intermediate and final ChBodyEasyBox bodies of size 0.2 by 0.04 by 0.04, ChLinkNodeFrame and ChLinkNodeSlopeFrame constraints with absolute slope direction (1,0,0), SparseQR, Euler implicit linearized stepping, FEA moment/node-dot visualization, dt=0.01, and no-vis diagnostics for chain count, node/element counts, element totals, end-body position, root gap, and max node-body gap."
    return seven_records(
        "pychrono_manual_gold_v2_000089",
        "fea_cable_multichain_model3_curated.py",
        metadata,
        graph,
        weak,
        precise,
        {
            "weak": ["Read the graph as the Model3 multi-chain cable example", "Translate each cable-chain pair as ANCF cables joined through rigid boxes", "Mention node-frame and node-slope constraints as the real attachments", "Keep FEA cable visualization separate from box visuals", "Ask for root and node-body gap diagnostics"],
            "precise": ["Preserve the six-chain element-count pattern", "Keep diameter, Young modulus, nodal force, and box sizes", "Use ChLinkNodeFrame for positions and ChLinkNodeSlopeFrame for cable slope", "Use SparseQR and Euler implicit linearized integration", "Validate total elements, end-body pose, and attachment gaps"],
        },
        {
            "weak_user": "I need the PyChrono API graph for a multi-chain ANCF cable model with boxes attached through FEA node constraints.",
            "precise_user": "Give me the API graph for Model3 with 6 ANCF cable chains, ChLinkNodeFrame/ChLinkNodeSlopeFrame body attachments, and SparseQR stepping.",
            "weak": ["Use ChSystemSMC and ChMesh", "Create ChBeamSectionCable and ChBuilderCableANCF chains", "Add fixed truss root hinges using ChLinkNodeFrame", "Attach boxes through node-frame and node-slope links", "Expose element totals and node-body gap diagnostics"],
            "precise": ["Map left and right cable element counts to 1+j and 1+(6-j)", "Map box attachments to position and slope constraints", "Map terminal nodal load to SetForce", "Map solver to ChSolverSparseQR", "Map validation to root gap and max node-body gap"],
        },
        {
            "weak": ["Build ChSystemSMC, ChMesh, fixed truss, cable section, and visible bodies", "For each chain, create left and right ANCF cables with different element counts", "Tie roots to the truss and cable terminals to boxes with node-frame/slope-frame links", "Apply the source nodal force to each left cable terminal", "Add FEA moment and node-dot visualization", "Use SparseQR and Euler implicit linearized stepping", "Print chain count, element totals, end-body pose, and attachment gaps", "Choose stable defaults that preserve Model3 cable-chain behavior"],
            "precise": ["Build six cable-chain pairs with the exact Model3 element-count formulas", "Use diameter 0.015 and Young modulus 0.01e9 in ChBeamSectionCable", "Attach intermediate and end boxes through ChLinkNodeFrame plus ChLinkNodeSlopeFrame", "Apply (0,-0.2,0) to each loaded terminal node", "Set SparseQR and ChTimestepperEulerImplicitLinearized", "Render FEA beam moment and node dots plus visible boxes", "Print nodes, elements, left/right element totals, end-body y motion, root gap, and node-body gap", "Keep exact chain count, section values, force, solver, constraints, and timestep"],
            "note_weak": "The max node-body gap is the main no-vis check for the FEA-to-rigid body attachments.",
            "note_precise": "The element totals verify the asymmetric Model3 chain pattern rather than a single repeated cable.",
        },
        "My FEA cable example shows the cables, but the boxes at the cable ends are not verified and Python sometimes drops helper references. What should I repair?",
        ["Keep the Model3 cable-chain topology", "Retain builders, sections, and node arrays while the system lives", "Check ChLinkNodeFrame and ChLinkNodeSlopeFrame attachments", "Measure node-to-body anchor gaps", "Print chain and element totals"],
        "Targeted repair:\n- Keep Python references to `ChBuilderCableANCF`, section objects, and node arrays if later diagnostics touch those nodes.\n- Use `ChLinkNodeFrame` for node-to-body position constraints and `ChLinkNodeSlopeFrame` with `(1,0,0)` for slope alignment.\n- Attach visible boxes to both intermediate and end body positions; do not represent cable bodies as visual-only geometry.\n- Add `--no-vis` diagnostics for total nodes/elements, left/right element totals, root hinge gap, and maximum node-body anchor gap.\n- Use SparseQR for this small constrained cable benchmark.",
    )


def robosimian_records() -> list[dict]:
    diagnostics = ["mode", "bodies", "contacts", "chassis", "chassis_speed", "max_chassis_speed", "fr_wheel", "min_wheel_z", "max_wheel_z", "terrain_z"]
    metadata = {
        "source_file": "pychrono_demos/robotics/robosimian/robosimian_rigid.py",
        "source_group": "robotics",
        "domain": "robot_robosimian_rigid_terrain_driver",
        "api_tags": ["ChSystemSMC", "RoboSimian", "RS_Driver", "RS_DriverCallback", "ChContactMaterial", "ChCollisionShapeBox", "GetWheelPos", "DoStepDynamics"],
        "constants": {"STEP": 0.001, "FRICTION": 0.8, "YOUNG": 1.0e7, "DRIVER_OFFSETS": [0.05, 0.05], "MODE": "WALK"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "RoboSimian rigid terrain with RS_Driver phase timing",
        "mechanism_summary": "RoboSimian is initialized upside-down into its walking pose, assigned an RS_Driver cycle file and phase callback, dropped onto a rigid SMC terrain box, and advanced through robot.DoStepDynamics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with compressed phase offsets and wheel/chassis diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.8], "solver": "BARZILAIBORWEIN", "max_iterations": 200},
        "robot": {"api": "RoboSimian(system, True, True)", "init": "ChCoordsysd((0,0,0), QuatFromAngleX(pi))", "driver": "RS_Driver walking_cycle.txt", "callback": "RS_DriverCallback", "offsets": [0.05, 0.05]},
        "terrain": {"api": "ChBody + ChCollisionShapeBox", "size": [8, 2, 0.2], "height": "front-right wheel z - 0.15", "friction": 0.8, "young": 1.0e7},
        "validation": {"equations": ["speed=||chassis_pos_dt||", "terrain_z=wheel_FR.z-0.15"], "diagnostics": diagnostics},
    }
    weak = "Can you make a short headless PyChrono RoboSimian rigid-terrain demo that proves the robot driver is active and the terrain was created under the wheels?"
    precise = "Write a PyChrono RoboSimian rigid-terrain demo with ChSystemSMC, Bullet collision, gravity (0,0,-9.8), BARZILAIBORWEIN solver with 200 iterations, RoboSimian initialized with QuatFromAngleX(pi), WALK mode using robot/robosimian/actuation/walking_cycle.txt, RS_DriverCallback, driver time offsets (0.05,0.05), an SMC rigid box terrain of length 8 and width 2 placed from the front-right wheel height minus 0.15, friction 0.8, Young modulus 1e7, dt=0.001, and no-vis diagnostics for chassis pose/speed, max speed, front-right wheel pose, min/max wheel z, terrain z, body count, and contacts."
    return seven_records(
        "pychrono_manual_gold_v2_000090",
        "robot_robosimian_rigid_curated.py",
        metadata,
        graph,
        weak,
        precise,
        {
            "weak": ["Read the graph as a RoboSimian robot-driver setup", "Translate RS_Driver and phase callback into active actuation", "Describe terrain creation from wheel height", "Keep SMC contact material settings in the request", "Ask for wheel and chassis diagnostics"],
            "precise": ["Preserve system type, gravity, solver, robot pose, and driver cycle file", "Compress the pose/settle offsets so a short validator run enters the cycle", "Create rigid terrain using the front-right wheel height", "Set sled and wheel material friction and Young modulus", "Validate chassis speed, wheel z range, terrain z, bodies, and contacts"],
        },
        {
            "weak_user": "I need the PyChrono object graph for RoboSimian walking on a rigid terrain box with a driver cycle file.",
            "precise_user": "Give me the API graph for RoboSimian WALK mode with RS_DriverCallback, compressed phase offsets, SMC terrain, and wheel/chassis diagnostics.",
            "weak": ["Use ChSystemSMC and Bullet collision", "Create RoboSimian and initialize its body frame", "Create RS_Driver with the walking cycle file", "Create a rigid box terrain from wheel height", "Report chassis and wheel motion diagnostics"],
            "precise": ["Map robot construction to RoboSimian(system, True, True)", "Map locomotion to RS_Driver plus RS_DriverCallback", "Map terrain material to ChContactMaterial.DefaultMaterial and SMC Young modulus", "Map stepping to robot.DoStepDynamics", "Map validation to chassis speed and wheel-height ranges"],
        },
        {
            "weak": ["Build the SMC system, collision system, gravity, and solver", "Initialize RoboSimian with the source orientation", "Attach an RS_Driver and phase-change callback", "Create the rigid terrain under the front-right wheel", "Set sled and wheel contact properties", "Advance through robot.DoStepDynamics", "Print chassis pose/speed, wheel height range, terrain height, bodies, and contacts", "Choose short phase offsets so the driver is active in no-vis mode"],
            "precise": ["Use SMC, Bullet, BARZILAIBORWEIN, gravity, and 200 solver iterations", "Initialize RoboSimian with QuatFromAngleX(pi)", "Use walking_cycle.txt and RS_DriverCallback with offsets 0.05 and 0.05", "Create an 8 by 2 rigid terrain box from FR wheel height minus 0.15", "Set friction 0.8, restitution 0, and Young modulus 1e7", "Advance with 0.001 s steps through robot.DoStepDynamics", "Print chassis pose/speed, max speed, FR wheel, min/max wheel z, terrain z, bodies, and contacts", "Keep exact terrain sizing, contact properties, driver file, and time step"],
            "note_weak": "The wheel-height range confirms the robot and terrain are being stepped, not just instantiated.",
            "note_precise": "The driver phase offsets are intentionally compressed so a 0.2 s validation run observes HOLD and CYCLE phases.",
        },
        "My RoboSimian script opens Irrlicht but I cannot tell in headless mode if the driver, terrain, or wheel contacts are configured. What should I repair?",
        ["Keep RoboSimian, RS_Driver, and rigid terrain", "Create no-vis diagnostics around robot.DoStepDynamics", "Compress phase offsets for short validation", "Report wheel positions and chassis speed", "Set contact properties on sled and wheel materials"],
        "Targeted repair:\n- Add `--no-vis` and advance with `robot.DoStepDynamics(step)`.\n- Register `RS_DriverCallback` and call `driver.SetTimeOffsets(...)` before `robot.SetDriver(driver)`.\n- Create the rigid terrain from the wheel height and set wheel/sled friction and SMC Young modulus.\n- Print chassis pose, chassis speed, front-right wheel pose, min/max wheel z, terrain height, body count, and contacts.\n- Use short phase offsets for validator records; the long visual demo can keep the original one-second pose interval.",
    )


def scm_records() -> list[dict]:
    diagnostics = ["mass", "pos", "speed", "max_speed", "min_z", "throttle", "steering", "scm_grid", "soil", "moving_patch"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/terrains/scm.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_scm_deformable_patch",
        "api_tags": ["HMMWV_Full", "SCMTerrain", "SetSoilParameters", "AddMovingPatch", "SetPlotType", "DriverInputs", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [-8, 0, 0.6], "GRID": [20, 20, 0.02], "SOIL": [2.0e6, 0, 1.1, 0, 30, 0.01, 2.0e8, 3.0e4]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "HMMWV on SCM deformable terrain patch",
        "mechanism_summary": "a full HMMWV with rigid tires is initialized on SCMTerrain with Bekker/Mohr/Janosi soil parameters, sinkage plotting, and optional moving-patch support when available in the Python binding.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; current binding raises AttributeError for AddMovingPatch, so the record reports capability instead of failing."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "contact": "SMC", "init": [-8, 0, 0.6], "tire": "RIGID", "driver_inputs": {"throttle": 0.25, "steering": 0.04, "braking": 0}},
        "terrain": {"api": "SCMTerrain", "soil": {"Kphi": 2.0e6, "Kc": 0, "n": 1.1, "cohesion": 0, "friction_deg": 30, "Janosi": 0.01, "elastic_K": 2.0e8, "damping_R": 3.0e4}, "grid": [20, 20, 0.02], "plot": "PLOT_SINKAGE", "moving_patch": "try AddMovingPatch(chassis, offset=(0,0,0), size=(5,3,1))"},
        "validation": {"equations": ["max_speed=max(|GetSpeed()|)", "min_z=min(chassis_z)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono HMMWV demo on SCM deformable soil, with a headless check that prints the soil settings and whether moving patches are supported?"
    precise = "Write a PyChrono HMMWV SCM terrain demo with HMMWV_Full at (-8,0,0.6), SMC contact, no chassis collision, rigid tires, tire step 0.001, SCMTerrain soil parameters Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction=30 degrees, Janosi=0.01, elastic stiffness 2e8, damping 3e4, optional AddMovingPatch around the chassis with size (5,3,1), PLOT_SINKAGE range 0 to 0.1, grid 20 by 20 with 0.02 resolution, deterministic inputs throttle 0.25 steering 0.04 braking 0, and no-vis diagnostics for mass, pose, speed, min z, soil constants, grid, plot type, and moving-patch availability."
    return seven_records(
        "pychrono_manual_gold_v2_000091",
        "vehicle_hmmwv_scm_patch_curated.py",
        metadata,
        graph,
        weak,
        precise,
        {
            "weak": ["Read the graph as a deformable SCM terrain vehicle test", "Translate Bekker/Mohr/Janosi constants into the user request", "Mention rigid tires and deterministic inputs", "Treat moving patch as optional because bindings vary", "Ask for soil, grid, speed, and sinkage-related diagnostics"],
            "precise": ["Preserve HMMWV pose, SMC contact, rigid tires, and step size", "Preserve all eight SCMTerrain soil parameters", "Initialize a 20 by 20 terrain grid at 0.02 resolution", "Try AddMovingPatch and report whether it exists", "Validate pose, speed, min z, inputs, soil constants, and plot mode"],
        },
        {
            "weak_user": "I need the PyChrono API graph for a HMMWV driving on SCM deformable soil.",
            "precise_user": "Give me the API graph for HMMWV_Full on SCMTerrain with Bekker soil constants, sinkage plotting, and optional moving-patch diagnostics.",
            "weak": ["Use HMMWV_Full with SMC contact", "Create SCMTerrain and set soil parameters", "Use rigid tires and deterministic DriverInputs", "Enable sinkage plotting", "Report grid, moving patch support, speed, and chassis z"],
            "precise": ["Map vehicle setup to HMMWV_Full at (-8,0,0.6)", "Map soil to SCMTerrain.SetSoilParameters", "Map moving patch to guarded AddMovingPatch", "Map plot mode to SCMTerrain.PLOT_SINKAGE", "Map validation to max_speed and min_z"],
        },
        {
            "weak": ["Configure HMMWV_Full with SMC contact and rigid tires", "Create SCMTerrain and set Bekker/Mohr/Janosi soil constants", "Guard AddMovingPatch because not every Python binding exposes it", "Set sinkage false-color plotting and initialize the grid", "Use deterministic DriverInputs for no-vis stepping", "Synchronize terrain and vehicle before advancing", "Print vehicle pose/speed, min z, inputs, soil constants, grid, and moving-patch status", "Choose stable defaults that preserve the SCM terrain mechanism"],
            "precise": ["Use initial pose (-8,0,0.6), SMC, rigid tires, and 0.001 tire step", "Set Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction=30, Janosi=0.01, K=2e8, R=3e4", "Try AddMovingPatch with offset (0,0,0) and size (5,3,1)", "Set PLOT_SINKAGE in the 0 to 0.1 range", "Initialize SCMTerrain as 20 by 20 with 0.02 resolution", "Drive with throttle 0.25, steering 0.04, and braking 0", "Print mass, pose, speed, max_speed, min_z, soil constants, grid, and patch capability", "Keep exact soil constants, grid resolution, inputs, and timestep"],
            "note_weak": "The moving-patch field is a capability diagnostic, so the script remains valid across PyChrono builds.",
            "note_precise": "The no-vis output preserves the SCM soil constants, which are the key training signal for this terrain demo.",
        },
        "My SCM HMMWV example fails on `AddMovingPatch` in one PyChrono build, and the validator only prints vehicle speed. How should I repair it?",
        ["Keep the HMMWV and SCMTerrain setup", "Guard binding-dependent moving patch calls", "Do not drop the soil parameters", "Print chassis z and speed diagnostics", "Expose plot and grid settings"],
        "Targeted repair:\n- Wrap `terrain.AddMovingPatch(...)` in a small try/except and print `moving_patch=True/False` with the exception type if unavailable.\n- Always call `SetSoilParameters` with the full Bekker/Mohr/Janosi tuple before `Initialize`.\n- Add `--no-vis` with deterministic `DriverInputs`; do not depend on `ChInteractiveDriverIRR`.\n- Print `SCMTerrain` grid size, resolution, plot mode, soil constants, vehicle pose, `max_speed`, and `min_z`.\n- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht` for inspecting sinkage coloring.",
    )


def kraz_records() -> list[dict]:
    diagnostics = ["vehicle", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "terrain"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/Kraz.py",
        "source_group": "vehicle",
        "domain": "vehicle_kraz_rigid_terrain_demo",
        "api_tags": ["Kraz", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs", "ChWheeledVehicleVisualSystemIrrlicht", "SetChassisVisualizationType", "SetSuspensionVisualizationType"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "TERRAIN": [100, 100], "FRICTION": 0.9, "RESTITUTION": 0.01},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "Kraz vehicle model on NSC rigid terrain",
        "mechanism_summary": "the Kraz vehicle model is initialized on a 100 by 100 rigid terrain patch with NSC contact, mesh visualization on chassis/axles/wheels/tires, and deterministic driver inputs for no-vis validation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed using current visualization enum names and the tractor vehicle accessor."},
    }
    graph = {
        "vehicle": {"api": "veh.Kraz", "contact": "NSC", "init": [0, 0, 0.5], "collision": "NONE", "visualization": "MESH for chassis, steering, suspension, wheels, tires", "driver_inputs": {"throttle": 0.25, "steering": 0.03, "braking": 0}},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01, "size": [100, 100]},
        "validation": {"equations": ["max_speed=max(|tractor.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a headless-friendly PyChrono Kraz vehicle demo on a rigid terrain patch, with enough diagnostics to prove the vehicle is initialized and moving?"
    precise = "Write a PyChrono Kraz demo with veh.Kraz, NSC contact, chassis collision disabled, initial pose (0,0,0.5), mesh visualization for chassis/steering/suspension/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch using ChContactMaterialNSC with friction 0.9 and restitution 0.01, deterministic DriverInputs throttle 0.25 steering 0.03 braking 0, dt=0.001, and no-vis diagnostics for Kraz mass, tractor pose, speed, max speed, driver inputs, body count, contact count, and terrain constants."
    return seven_records(
        "pychrono_manual_gold_v2_000092",
        "vehicle_kraz_demo_curated.py",
        metadata,
        graph,
        weak,
        precise,
        {
            "weak": ["Read the graph as a Kraz vehicle model demo", "Translate the terrain patch and NSC contact settings into the request", "Replace interactive driving with deterministic DriverInputs", "Mention mesh visualization of the vehicle subsystems", "Ask for mass, pose, speed, body, and contact diagnostics"],
            "precise": ["Preserve Kraz initialization, NSC contact, and terrain dimensions", "Use current visualization enum names from chrono", "Use a deterministic no-vis driver input set", "Advance terrain and vehicle modules in order", "Validate mass, pose, speed, max speed, contacts, and terrain constants"],
        },
        {
            "weak_user": "I need the PyChrono API graph for a Kraz vehicle on a rigid terrain patch.",
            "precise_user": "Give me the object graph for veh.Kraz with NSC contact, 100 by 100 RigidTerrain, mesh visualization, and deterministic driver inputs.",
            "weak": ["Use veh.Kraz and RigidTerrain", "Configure NSC contact and Bullet collision", "Set a 100 by 100 terrain patch", "Use DriverInputs for repeatable stepping", "Report vehicle mass, speed, position, bodies, and contacts"],
            "precise": ["Map Kraz setup to contact method, init pose, and collision type", "Map terrain to ChContactMaterialNSC and AddPatch", "Map visual setup to subsystem visualization setters", "Map no-vis controls to DriverInputs", "Map validation to tractor pose and max speed"],
        },
        {
            "weak": ["Set vehicle data path and create veh.Kraz", "Configure NSC contact, disabled chassis collision, and initial pose", "Apply mesh visualization to Kraz subsystems", "Create a RigidTerrain patch with friction and restitution", "Use deterministic DriverInputs in no-vis mode", "Synchronize and advance terrain and Kraz", "Print mass, pose, speed, max speed, inputs, bodies, contacts, and terrain constants", "Choose stable defaults that preserve the Kraz vehicle-terrain mechanism"],
            "precise": ["Create veh.Kraz at (0,0,0.5) with NSC contact and no chassis collision", "Set mesh visualization for chassis, steering, suspension, wheels, and tires", "Create Bullet collision system and a 100 by 100 RigidTerrain patch", "Set ChContactMaterialNSC friction 0.9 and restitution 0.01", "Drive with throttle 0.25, steering 0.03, and braking 0", "Advance terrain and Kraz at dt=0.001", "Print tractor mass, pose, speed, max_speed, body count, contact count, and input values", "Keep exact terrain constants, input values, visual settings, contact mode, and timestep"],
            "note_weak": "The body count and mass diagnostics make it clear the Kraz model, not a placeholder body, was initialized.",
            "note_precise": "The tractor accessor is used for pose and speed so the no-vis check matches the Kraz model structure.",
        },
        "My Kraz demo was copied from an older visual script and fails around visualization constants or does not run headless. What should I fix?",
        ["Keep the Kraz model and rigid terrain", "Update visualization constants for the current Python API", "Use deterministic DriverInputs instead of an interactive driver", "Use the Kraz tractor body for pose and speed diagnostics", "Print body/contact counts and terrain material settings"],
        "Targeted repair:\n- Use `veh.SetVehicleDataPath(...)` and current `chrono.VisualizationType_MESH` constants when `veh.VisualizationType_MESH` is unavailable.\n- Add `--no-vis` with deterministic `DriverInputs` rather than `ChInteractiveDriverIRR`.\n- Use the Kraz tractor vehicle/body accessor for mass, pose, and speed diagnostics.\n- Synchronize terrain and vehicle before advancing both modules.\n- Print mass, pose, speed, max speed, driver inputs, terrain friction/restitution, body count, and contact count.",
    )


def main() -> int:
    groups = [
        ("fea_cable_multichain_model3_records.jsonl", cable_records()),
        ("robot_robosimian_rigid_records.jsonl", robosimian_records()),
        ("vehicle_hmmwv_scm_patch_records.jsonl", scm_records()),
        ("vehicle_kraz_demo_records.jsonl", kraz_records()),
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
