#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_004_accepted_partial.jsonl"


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
        for row in rows:
            text = json.dumps(row, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {row['id']}")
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


def make_records(
    *,
    prefix: str,
    code_file: str,
    metadata: dict,
    graph: dict,
    weak_request: str,
    precise_request: str,
    api2nl_weak_steps: tuple[str, ...],
    api2nl_precise_steps: tuple[str, ...],
    nl2api_weak_prompt: str,
    nl2api_precise_prompt: str,
    nl2api_weak_steps: tuple[str, ...],
    nl2api_precise_steps: tuple[str, ...],
    nl2code_common_steps: tuple[str, ...],
    nl2code_weak_tail: str,
    nl2code_precise_tail: str,
    code_explanation: str,
    repair_prompt: str,
    repair_steps: tuple[str, ...],
    repair_text: str,
) -> list[dict]:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    graph_text = json.dumps(graph, indent=2, sort_keys=True)
    rows = [
        record(
            prefix,
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono mechanism graph into a natural user request.\n\n" + f"```json\n{graph_text}\n```",
            think(*api2nl_weak_steps) + "\n\n" + weak_request,
            metadata,
        ),
        record(
            prefix,
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono mechanism graph into a parameter-specific user request.\n\n" + f"```json\n{graph_text}\n```",
            think(*api2nl_precise_steps) + "\n\n" + precise_request,
            metadata,
        ),
        record(
            prefix,
            3,
            "nl2api",
            "weak",
            nl2api_weak_prompt,
            think(*nl2api_weak_steps) + f"\n\n```json\n{graph_text}\n```",
            metadata,
        ),
        record(
            prefix,
            4,
            "nl2api",
            "precise",
            nl2api_precise_prompt,
            think(*nl2api_precise_steps) + f"\n\n```json\n{graph_text}\n```",
            metadata,
        ),
    ]
    for idx, strength, prompt, tail in [
        (5, "weak", weak_request, nl2code_weak_tail),
        (6, "precise", precise_request, nl2code_precise_tail),
    ]:
        rows.append(
            record(
                prefix,
                idx,
                "nl2code",
                strength,
                prompt,
                think(*(nl2code_common_steps + (tail,))) + f"\n\n```python\n{variant_code(code, strength)}```\n\n{code_explanation}",
                metadata,
            )
        )
    rows.append(
        record(
            prefix,
            7,
            "repair",
            "mixed",
            repair_prompt,
            think(*repair_steps) + "\n\n" + repair_text,
            metadata,
        )
    )
    return rows


def hmmwv_full_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "max_contacts", "driver_inputs", "subsystem_choices"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/hmmwv/hmmwv.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_full_subsystems",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "ChContactMaterialSMC", "DriverInputs", "SetEngineType", "SetTransmissionType", "SetDriveType", "SetSteeringType"],
        "constants": {"STEP": 0.003, "TIRE_STEP": 0.001, "INIT": [0, 0, 1.6], "CONTACT": "SMC", "DRIVE": "AWD", "TIRE": "TMEASY"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV_Full subsystem configuration on SMC terrain",
        "mechanism_summary": "a full HMMWV is configured with shafts engine/transmission, AWD driveline, Pitman-arm steering, TMeasy tires, SMC contact, and deterministic driver inputs over a 100x100 rigid terrain patch.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after replacing unstable early tire-force output with pose/speed/contact diagnostics."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "init": [0, 0, 1.6], "contact": "SMC", "chassis_collision": "NONE", "engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "drive": "AWD", "steering": "PITMAN_ARM", "tire": "TMEASY", "tire_step": 0.001},
        "terrain": {"api": "RigidTerrain", "patch": [100, 100], "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0},
        "driver": {"api": "DriverInputs", "throttle": 0.25, "steering": 0.05, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "min_z=min(vehicle.GetPos().z)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return make_records(
        prefix="pychrono_manual_gold_v2_000069",
        code_file="vehicle_hmmwv_full_demo_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a readable PyChrono HMMWV full-model demo with a headless check for the configured vehicle subsystems?",
        precise_request="Write a PyChrono HMMWV_Full demo initialized at (0,0,1.6) with SMC contact, no chassis collision, shafts engine, automatic shafts transmission, AWD driveline, Pitman-arm steering, TMeasy tires with tire step 0.001, a 100x100 SMC rigid terrain patch with friction 0.9, restitution 0.01, Young modulus 2e7, dt=0.003, deterministic throttle 0.25 steering 0.05 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, contacts, max contacts, and subsystem choices.",
        api2nl_weak_steps=("Read the graph as a full HMMWV subsystem configuration demo", "Keep engine, transmission, driveline, steering, and tire choices visible in the request", "Use deterministic DriverInputs instead of an interactive keyboard driver", "Ask for no-vis pose, speed, height, and contact diagnostics", "Avoid unstable early tire-force diagnostics while the vehicle settles"),
        api2nl_precise_steps=("Preserve the HMMWV initial pose and all subsystem model choices", "Map the terrain material to an SMC rigid patch", "Keep tire step and simulation step distinct", "Use the fixed throttle, steering, and braking inputs", "Validate mass, pose, speed, min z, contact count, and max contact count"),
        nl2api_weak_prompt="I need the PyChrono API graph for a full HMMWV demo with deterministic inputs and a no-vis subsystem check.",
        nl2api_precise_prompt="Give me the API graph for HMMWV_Full with SMC contact, shafts powertrain, AWD, Pitman-arm steering, TMeasy tires, and a 100x100 SMC rigid terrain patch.",
        nl2api_weak_steps=("Use HMMWV_Full as the vehicle wrapper", "Select a rigid terrain patch with matching contact method", "Represent the driver as fixed DriverInputs", "Expose vehicle pose, speed, and contact diagnostics", "Record subsystem choices in metadata"),
        nl2api_precise_steps=("Map contact to ChContactMethod_SMC and ChContactMaterialSMC", "Map powertrain and driveline to the requested HMMWV setters", "Map terrain friction, restitution, and Young modulus to the patch material", "Map fixed inputs to veh.DriverInputs", "Expose max_speed, min_z, contacts, and max_contacts"),
        nl2code_common_steps=("Set the Chrono vehicle data path and configure HMMWV_Full", "Initialize SMC terrain with friction, restitution, and Young modulus", "Use DriverInputs with fixed throttle, steering, and braking", "Synchronize terrain and vehicle before advancing each step", "Use Irrlicht for visual runs with mesh/primitives visualization", "Print mass, pose, speed, max_speed, min_z, contacts, max_contacts, and subsystem labels"),
        nl2code_weak_tail="Choose stable defaults that demonstrate the full HMMWV subsystem setup without relying on keyboard input",
        nl2code_precise_tail="Keep the exact contact method, drivetrain choices, tire step, terrain constants, driver inputs, and timestep",
        code_explanation="This keeps the source demo's full HMMWV subsystem emphasis while making the run validator-friendly through deterministic no-vis diagnostics.",
        repair_prompt="My HMMWV demo only opens an interactive window and the generated record does not prove which vehicle subsystems were configured. How should I repair it?",
        repair_steps=("Keep the HMMWV_Full wrapper and subsystem setters", "Replace interactive-only input with deterministic DriverInputs for validation", "Print subsystem choices explicitly", "Use pose/speed/height/contact diagnostics for the short headless run", "Avoid tire-force values during the early settling phase if they are not finite or stable"),
        repair_text="Targeted repair:\n- Keep `SetEngineType`, `SetTransmissionType`, `SetDriveType`, `SetSteeringType`, and `SetTireType` in the generated code.\n- Add `--no-vis` with fixed throttle/steering/braking so the code can run without Irrlicht.\n- Print the configured contact method, drive, engine, transmission, steering, and tire labels.\n- Use `GetPos()`, `GetSpeed()`, `min_z`, `contacts`, and `max_contacts` as short-run diagnostics.\n- Do not use early tire-force readings as the only validation metric while the vehicle is still settling.",
    )


def gator_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "max_contacts", "brake", "tire", "driveline", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/gator/demo_VEH_Gator.py",
        "source_group": "vehicle",
        "domain": "vehicle_gator_utility_vehicle",
        "api_tags": ["Gator", "RigidTerrain", "ChContactMaterialNSC", "BrakeType_SHAFTS", "TireModelType_TMEASY", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.4], "CONTACT": "NSC", "BRAKE": "SHAFTS", "TIRE": "TMEASY"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "Gator utility vehicle with shafts brakes and TMeasy tires",
        "mechanism_summary": "a Gator vehicle uses NSC contact, shafts brakes, TMeasy tires, Bullet collision, and a 200x200 rigid terrain patch; no-vis output reports mass, template names, pose, speed, and contacts.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after using current ChWheeledVehicle speed getters instead of unavailable GetPosDt."},
    }
    graph = {
        "vehicle": {"api": "Gator", "init": [0, 0, 0.4], "contact": "NSC", "brake": "SHAFTS", "tire": "TMEASY", "initial_forward_velocity": 0.0},
        "terrain": {"api": "RigidTerrain", "patch": [200, 200], "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01},
        "driver": {"api": "DriverInputs", "throttle": 0.30, "steering": 0.04, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return make_records(
        prefix="pychrono_manual_gold_v2_000070",
        code_file="vehicle_gator_demo_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you build a small PyChrono Gator utility-vehicle demo with fixed inputs and a headless sanity check?",
        precise_request="Write a PyChrono Gator demo using NSC contact, init pose (0,0,0.4), shafts brakes, TMeasy tires, tire step 0.001, zero initial forward velocity, a 200x200 NSC rigid terrain patch with friction 0.9 and restitution 0.01, deterministic throttle 0.30 steering 0.04 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, contacts, max contacts, brake/tire/driveline template names, and inputs.",
        api2nl_weak_steps=("Read the graph as a Gator vehicle setup", "Preserve the small utility-vehicle model rather than replacing it with HMMWV", "Mention shafts brakes and TMeasy tires", "Use deterministic inputs for no-vis validation", "Ask for mass, template names, speed, pose, and contact diagnostics"),
        api2nl_precise_steps=("Preserve the initial pose, NSC contact, brake type, tire model, and terrain dimensions", "Map throttle, steering, and braking to DriverInputs", "Expose Gator mass and subsystem template names", "Use max_speed and max_contacts as short-run checks", "Keep the timestep at 0.001"),
        nl2api_weak_prompt="I need the PyChrono object graph for a Gator vehicle demo that can be validated without the keyboard driver.",
        nl2api_precise_prompt="Give me the API graph for a Gator with NSC contact, shafts brakes, TMeasy tires, a 200x200 rigid terrain patch, and fixed throttle/steering inputs.",
        nl2api_weak_steps=("Use veh.Gator for the vehicle model", "Configure brakes and tires through the Gator wrapper setters", "Create an NSC rigid terrain patch", "Use DriverInputs instead of ChInteractiveDriverIRR", "Expose model mass, template names, speed, and contacts"),
        nl2api_precise_steps=("Map contact to ChContactMethod_NSC and ChContactMaterialNSC", "Map brake and tire choices to `SetBrakeType` and `SetTireType`", "Map terrain to a 200x200 patch", "Map fixed inputs to DriverInputs", "Validate with pose, speed, min_z, contacts, and template labels"),
        nl2code_common_steps=("Set vehicle data path and initialize veh.Gator", "Configure NSC contact, shafts brakes, and TMeasy tires", "Create the rigid terrain patch and deterministic DriverInputs", "Synchronize terrain and vehicle before each advance", "Use Irrlicht only in visual mode", "Print mass, pose, speed, max_speed, min_z, contact counts, template names, and inputs"),
        nl2code_weak_tail="Choose simple fixed inputs that move the Gator enough for a short no-vis check",
        nl2code_precise_tail="Keep the exact Gator, brake, tire, terrain, input, and timestep settings",
        code_explanation="The no-vis output verifies the Gator-specific model and subsystem templates, so it is not just a generic rigid chassis example.",
        repair_prompt="My Gator vehicle record accidentally turned into a generic car and uses an unavailable chassis velocity getter. What should be fixed?",
        repair_steps=("Keep veh.Gator as the vehicle model", "Use the Gator brake and tire wrapper setters", "Replace unavailable velocity APIs with current speed diagnostics", "Print template names for brake, tire, and driveline", "Keep deterministic no-vis inputs"),
        repair_text="Targeted repair:\n- Use `veh.Gator()` and keep `SetBrakeType(veh.BrakeType_SHAFTS)` plus `SetTireType(veh.TireModelType_TMEASY)`.\n- In current bindings, use `vehicle.GetSpeed()` for no-vis speed diagnostics instead of `GetPosDt()` on `ChWheeledVehicle`.\n- Print the brake, tire, and driveline template names so the generated data preserves the Gator mechanism.\n- Keep a fixed `DriverInputs` path for validator runs.",
    )


def citybus_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "max_contacts", "terrain", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/citybus/citybus.py",
        "source_group": "vehicle",
        "domain": "vehicle_citybus_full_model",
        "api_tags": ["CityBus", "RigidTerrain", "ChContactMaterialSMC", "TireModelType_TMEASY", "DriverInputs", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.003, "INIT": [0, 0, 0.5], "CONTACT": "SMC", "TERRAIN": [200, 200], "TIRE": "TMEASY"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "CityBus full vehicle on SMC rigid terrain",
        "mechanism_summary": "a CityBus vehicle uses SMC contact, TMeasy tires, mesh/primitives visualization, and a 200x200 rigid terrain patch; diagnostics emphasize large-vehicle mass, pose, speed, and contacts.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with deterministic inputs and CityBus-specific mass/terrain diagnostics."},
    }
    graph = {
        "vehicle": {"api": "CityBus", "init": [0, 0, 0.5], "contact": "SMC", "chassis_collision": "NONE", "tire": "TMEASY", "tire_step": 0.003},
        "terrain": {"api": "RigidTerrain", "patch": [200, 200], "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0},
        "driver": {"api": "DriverInputs", "throttle": 0.20, "steering": 0.03, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "min_z=min(vehicle.GetPos().z)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return make_records(
        prefix="pychrono_manual_gold_v2_000071",
        code_file="vehicle_citybus_demo_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono CityBus demo that I can run headless to check the bus mass and motion?",
        precise_request="Write a PyChrono CityBus demo with init pose (0,0,0.5), SMC contact, no chassis collision, TMeasy tires, tire step 0.003, a 200x200 SMC rigid terrain patch with friction 0.9, restitution 0.01, Young modulus 2e7, deterministic throttle 0.20 steering 0.03 braking 0, dt=0.003, and no-vis diagnostics for bus mass, pose, speed, max speed, min z, contacts, max contacts, terrain size, and inputs.",
        api2nl_weak_steps=("Read the graph as a CityBus full-vehicle demo", "Keep the CityBus wrapper and large-vehicle mass emphasis", "Mention SMC terrain and TMeasy tires", "Use deterministic inputs for headless validation", "Ask for pose, speed, min_z, and contact checks"),
        api2nl_precise_steps=("Preserve the CityBus model, initial pose, contact method, and tire model", "Map terrain material constants to an SMC patch", "Map fixed throttle, steering, and braking to DriverInputs", "Validate mass, speed, height, and contacts", "Keep dt and tire step aligned with the source"),
        nl2api_weak_prompt="I need a PyChrono API graph for a CityBus driving on a rigid terrain patch with no keyboard dependency.",
        nl2api_precise_prompt="Give me the API graph for CityBus with SMC contact, TMeasy tires, a 200x200 SMC terrain patch, and fixed driver inputs.",
        nl2api_weak_steps=("Use veh.CityBus instead of a generic WheeledVehicle", "Configure SMC terrain and TMeasy tires", "Represent the driver as fixed DriverInputs", "Use mass and pose/speed diagnostics", "Expose contact counts for terrain interaction"),
        nl2api_precise_steps=("Map CityBus initialization and chassis collision settings", "Map SMC material friction, restitution, and Young modulus", "Map fixed inputs and timestep", "Expose speed, max_speed, min_z, contacts, and max_contacts", "Record terrain dimensions in the graph"),
        nl2code_common_steps=("Set vehicle data path and initialize veh.CityBus", "Configure SMC contact, TMeasy tires, and visual types", "Create the 200x200 rigid terrain patch with SMC material", "Use deterministic DriverInputs for no-vis", "Advance terrain and bus together", "Print mass, pose, speed, max_speed, min_z, contact counts, terrain label, and inputs"),
        nl2code_weak_tail="Choose a short deterministic run that checks the bus setup without needing interactive driving",
        nl2code_precise_tail="Keep the exact CityBus, terrain, material, tire, input, and timestep parameters",
        code_explanation="The generated program preserves the CityBus-specific wrapper and large-vehicle diagnostics while remaining extractable and validator-friendly.",
        repair_prompt="My CityBus example became a generic car on a plane and it only works with the interactive driver. What should I change?",
        repair_steps=("Use veh.CityBus for the model", "Keep SMC terrain and TMeasy tire setup", "Replace interactive-only input with DriverInputs for no-vis", "Print CityBus mass and terrain/contact diagnostics", "Keep visual setup separate from headless validation"),
        repair_text="Targeted repair:\n- Use `veh.CityBus()` and keep `SetTireType(veh.TireModelType_TMEASY)`.\n- Build an SMC rigid terrain patch with the same friction, restitution, and Young modulus used in the source.\n- Add a deterministic `--no-vis` path with fixed `DriverInputs`.\n- Print `mass`, `pos`, `speed`, `max_speed`, `min_z`, `contacts`, and `max_contacts` so the record proves the CityBus model ran.",
    )


def highway_records() -> list[dict]:
    diagnostics = ["terrain", "contact_mesh", "visual_mesh", "mass", "pos", "speed", "max_speed", "min_z", "travel_xy", "contacts", "max_contacts", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/terrains/rigid_highway.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_rigid_highway_mesh_terrain",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "AddPatch", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChContactMaterialNSC", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [6, -70, 0.5], "YAW": 1.57, "CONTACT_MESH": "Highway_col.obj", "VISUAL_MESH": "Highway_vis.obj"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV on rigid highway triangle-mesh terrain",
        "mechanism_summary": "a HMMWV is initialized on a rigid highway mesh terrain using a collision OBJ patch and a separate visual triangle mesh attached to the ground body; diagnostics report mesh names, travel, pose, speed, and contacts.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after using repo-local highway mesh files because the installed Chrono data path did not contain them."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "init": [6, -70, 0.5], "yaw": 1.57, "contact": "NSC", "chassis_collision": "NONE", "tire": "TMEASY", "tire_step": 0.001},
        "terrain": {"api": "RigidTerrain.AddPatch", "collision_mesh": "vehicle/terrains/meshes/Highway_col.obj", "visual_mesh": "vehicle/terrains/meshes/Highway_vis.obj", "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01},
        "driver": {"api": "DriverInputs", "throttle": 0.25, "steering": 0.02, "braking": 0.0},
        "validation": {"equations": ["travel_xy=sum(sqrt(dx^2+dy^2))", "max_contacts=max(system.GetNumContacts())", "min_z=min(vehicle.GetPos().z)"], "diagnostics": diagnostics},
    }
    return make_records(
        prefix="pychrono_manual_gold_v2_000072",
        code_file="vehicle_hmmwv_rigid_highway_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono HMMWV demo on the highway OBJ terrain and include a headless check that confirms the mesh terrain loaded?",
        precise_request="Write a PyChrono HMMWV_Full demo initialized at (6,-70,0.5) with yaw 1.57, NSC contact, no chassis collision, TMeasy tires, tire step 0.001, a RigidTerrain mesh patch using vehicle/terrains/meshes/Highway_col.obj for collision and Highway_vis.obj as a visual triangle mesh, friction 0.9, restitution 0.01, deterministic throttle 0.25 steering 0.02 braking 0, dt=0.001, and no-vis diagnostics for mesh names, mass, pose, speed, max speed, min z, XY travel, contacts, max contacts, and inputs.",
        api2nl_weak_steps=("Read the graph as a mesh-terrain HMMWV demo", "Mention separate collision and visual highway OBJ files", "Keep the HMMWV initial position and yaw", "Use deterministic inputs for validator runs", "Ask for mesh names, travel, pose, speed, and contacts"),
        api2nl_precise_steps=("Preserve the local collision and visual mesh paths", "Map terrain to RigidTerrain.AddPatch with an OBJ collision mesh", "Attach the visual triangle mesh to the ground body", "Map fixed driver inputs and tire step", "Validate travel_xy, min_z, contacts, and max_contacts"),
        nl2api_weak_prompt="I need the PyChrono API graph for a HMMWV driving on a rigid OBJ highway terrain.",
        nl2api_precise_prompt="Give me the API graph for HMMWV_Full on Highway_col.obj / Highway_vis.obj rigid terrain with NSC contact and fixed inputs.",
        nl2api_weak_steps=("Use HMMWV_Full for the vehicle", "Use RigidTerrain.AddPatch with a triangle-mesh collision OBJ", "Add a separate ChVisualShapeTriangleMesh for the highway visual mesh", "Use DriverInputs instead of an interactive driver", "Expose mesh names, pose, speed, travel, and contacts"),
        nl2api_precise_steps=("Map HMMWV init pose and yaw", "Map the highway collision and visual meshes to repo-local paths", "Map terrain material to ChContactMaterialNSC", "Map fixed driver inputs", "Validate with travel_xy, min_z, contacts, and mesh file labels"),
        nl2code_common_steps=("Set vehicle data path and initialize HMMWV_Full at the highway start pose", "Create an NSC RigidTerrain patch from the highway collision OBJ", "Attach the visual OBJ as ChVisualShapeTriangleMesh to the ground body", "Drive with deterministic DriverInputs", "Track XY travel, min_z, speed, and contact counts", "Print the collision and visual mesh filenames in no-vis output"),
        nl2code_weak_tail="Choose stable fixed inputs and repo-local mesh paths so the demo runs in the local examples checkout",
        nl2code_precise_tail="Keep the exact mesh names, initial pose, yaw, tire/contact settings, inputs, and timestep",
        code_explanation="The curated code uses the repository's highway OBJ files directly because this environment's installed Chrono data directory does not include those meshes.",
        repair_prompt="My highway terrain demo crashes because it looks for Highway_col.obj in the Chrono install data path. What should I repair?",
        repair_steps=("Keep the HMMWV on rigid highway mesh terrain mechanism", "Point the collision mesh to an existing OBJ file", "Attach a separate visual triangle mesh for rendering", "Print mesh names in no-vis output", "Use travel and contact diagnostics to prove the terrain path ran"),
        repair_text="Targeted repair:\n- Resolve `Highway_col.obj` and `Highway_vis.obj` from the local examples repository if the installed Chrono data path does not include them.\n- Pass the collision OBJ path to `RigidTerrain.AddPatch(...)` and add the visual OBJ with `ChVisualShapeTriangleMesh` on the ground body.\n- Keep `--no-vis` from depending on Irrlicht.\n- Print the mesh names, `travel_xy`, `min_z`, `contacts`, and `max_contacts` so a missing mesh is caught by validation rather than hidden behind a window.",
    )


def main() -> int:
    groups = [
        ("vehicle_hmmwv_full_demo_records.jsonl", hmmwv_full_records()),
        ("vehicle_gator_demo_records.jsonl", gator_records()),
        ("vehicle_citybus_demo_records.jsonl", citybus_records()),
        ("vehicle_hmmwv_rigid_highway_records.jsonl", highway_records()),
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
