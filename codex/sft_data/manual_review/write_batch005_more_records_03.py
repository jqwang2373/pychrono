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


def vehicle_model_records(
    *,
    prefix: str,
    code_file: str,
    metadata: dict,
    graph: dict,
    weak_prompt: str,
    precise_prompt: str,
    api_weak_user: str,
    api_precise_user: str,
    prompt_steps_weak: list[str],
    prompt_steps_precise: list[str],
    api_steps_weak: list[str],
    api_steps_precise: list[str],
    code_steps_weak: list[str],
    code_steps_precise: list[str],
    code_note_weak: str,
    code_note_precise: str,
    repair_prompt: str,
    repair_steps: list[str],
    repair_answer: str,
) -> list[dict]:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono vehicle-model graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(*prompt_steps_weak) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono vehicle-model graph into a parameter-specific engineering request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(*prompt_steps_precise) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", api_weak_user, think(*api_steps_weak) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", api_precise_user, think(*api_steps_precise) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think(*code_steps_weak) + f"\n\n```python\n{variant_code(code, 'weak')}```\n\n{code_note_weak}", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think(*code_steps_precise) + f"\n\n```python\n{variant_code(code, 'precise')}```\n\n{code_note_precise}", metadata),
        record(prefix, 7, "repair", "mixed", repair_prompt, think(*repair_steps) + "\n\n" + repair_answer, metadata),
    ]


def sedan_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "tire"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/Sedan.py",
        "source_group": "vehicle",
        "domain": "vehicle_bmw_e90_sedan_model",
        "api_tags": ["BMW_E90", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs", "TireModelType_TMEASY", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "TERRAIN": [100, 100], "TIRE": "TMEASY", "FRICTION": 0.9, "RESTITUTION": 0.01},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "BMW E90 Sedan model on NSC rigid terrain",
        "mechanism_summary": "a BMW_E90 sedan vehicle model uses TMeasy tires on a 100 by 100 NSC rigid terrain patch, with deterministic driver inputs replacing the interactive driver for validation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sedan mass, pose, speed, body count, and tire diagnostics."},
    }
    graph = {
        "vehicle": {"api": "BMW_E90", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "MESH", "collision": "NONE"},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialNSC", "size": [100, 100], "friction": 0.9, "restitution": 0.01},
        "driver_inputs": {"throttle": 0.32, "steering": 0.04, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return vehicle_model_records(
        prefix="pychrono_manual_gold_v2_000093",
        code_file="vehicle_sedan_bmw_e90_curated.py",
        metadata=metadata,
        graph=graph,
        weak_prompt="Can you make a small PyChrono sedan demo with the BMW E90 model, TMeasy tires, and a headless check for mass, speed, and pose?",
        precise_prompt="Write a PyChrono BMW_E90 sedan demo with NSC contact, chassis collision disabled, initial pose (0,0,0.5), TMeasy tires with tire step 0.001, mesh visualization for chassis/suspension/steering/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.32 steering 0.04 braking 0, and no-vis diagnostics for model label, mass, pose, speed, max speed, inputs, body count, contacts, tire type, and terrain constants.",
        api_weak_user="I need the PyChrono object graph for a BMW E90 sedan model on a rigid terrain patch.",
        api_precise_user="Give me the API graph for BMW_E90 with TMeasy tires, NSC rigid terrain, mesh visuals, and deterministic driver inputs.",
        prompt_steps_weak=["Read the graph as a sedan model wrapper rather than a generic HMMWV", "Translate BMW_E90 and TMeasy tire choices into the request", "Mention rigid terrain and deterministic controls", "Keep mesh visualization as an inspection feature", "Ask for mass, pose, speed, body, and contact diagnostics"],
        prompt_steps_precise=["Preserve the BMW_E90 class, pose, contact method, and tire type", "Preserve terrain material and 100 by 100 patch dimensions", "Replace the interactive driver with deterministic inputs", "Use current visualization enum names", "Validate mass, pose, speed, max speed, contacts, and tire label"],
        api_steps_weak=["Use BMW_E90 and RigidTerrain", "Configure NSC contact and no chassis collision", "Set TireModelType_TMEASY", "Use DriverInputs for repeatable stepping", "Expose mass, pose, speed, and body/contact counts"],
        api_steps_precise=["Map vehicle construction to veh.BMW_E90", "Map tire setup to SetTireType(TMEASY) and tire step 0.001", "Map terrain to ChContactMaterialNSC plus AddPatch", "Map controls to deterministic DriverInputs", "Map validation to GetMass, GetPos, GetSpeed, and GetNumBodies"],
        code_steps_weak=["Set vehicle data path and create BMW_E90", "Configure NSC contact, no chassis collision, pose, and TMeasy tires", "Create a 100 by 100 rigid terrain patch", "Use deterministic DriverInputs in no-vis mode", "Synchronize terrain and vehicle before advancing", "Attach vehicle Irrlicht visualization for visual runs", "Print sedan mass, pose, speed, max speed, inputs, body count, contacts, and tire/terrain labels", "Choose stable defaults that preserve the sedan model mechanism"],
        code_steps_precise=["Create BMW_E90 at (0,0,0.5) with NSC contact and disabled chassis collision", "Set TMeasy tires, 0.001 tire step, and mesh visualization on all sedan subsystems", "Use Bullet collision and a 100 by 100 NSC RigidTerrain patch", "Set terrain friction 0.9 and restitution 0.01", "Drive with throttle 0.32, steering 0.04, and braking 0", "Advance terrain and sedan modules at dt=0.001", "Print model, mass, pose, speed, max_speed, driver inputs, bodies, contacts, tire, and terrain constants", "Keep exact class, tire type, terrain constants, inputs, and timestep"],
        code_note_weak="The mass and body-count diagnostics verify that the BMW_E90 vehicle model, not a placeholder chassis, was initialized.",
        code_note_precise="The TMeasy tire label is carried through the no-vis output because tire choice is the main model-specific setting in this source.",
        repair_prompt="My Sedan model demo copied from the visual example blocks on an interactive driver and the generated code does not prove BMW_E90 was loaded. What should I repair?",
        repair_steps=["Keep the BMW_E90 vehicle model", "Replace interactive input with deterministic DriverInputs", "Use current vehicle data path and visualization constants", "Print vehicle-level diagnostics", "Keep terrain material and tire settings visible"],
        repair_answer="Targeted repair:\n- Use `veh.SetVehicleDataPath(...)` and instantiate `veh.BMW_E90()` directly.\n- Add `--no-vis` and deterministic `DriverInputs` instead of `ChInteractiveDriverIRR` for validation.\n- Use current `chrono.VisualizationType_MESH` constants when needed.\n- Print `GetMass()`, `GetPos()`, `GetSpeed()`, `max_speed`, body count, contact count, tire label, and terrain constants.\n- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht` for inspection.",
    )


def hmmwv_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "visualization"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/HMMWV.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_hmmwv_full_primitives",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs", "TireModelType_TMEASY", "VisualizationType_PRIMITIVES"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "TERRAIN": [100, 100], "TIRE": "TMEASY", "VISUALIZATION": "PRIMITIVES"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "HMMWV_Full model wrapper with primitive visualization",
        "mechanism_summary": "the standalone vehicle/models HMMWV example creates HMMWV_Full with NSC terrain, TMeasy tires, and primitive subsystem visualization; validation uses deterministic driver inputs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; primitive visualization and tire settings are preserved as source-specific details."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "PRIMITIVES", "collision": "NONE"},
        "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01},
        "driver_inputs": {"throttle": 0.35, "steering": 0.05, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return vehicle_model_records(
        prefix="pychrono_manual_gold_v2_000094",
        code_file="vehicle_model_hmmwv_full_curated.py",
        metadata=metadata,
        graph=graph,
        weak_prompt="Can you make the standalone PyChrono HMMWV model demo run headless with primitive subsystem visuals and a quick speed/mass diagnostic?",
        precise_prompt="Write a PyChrono vehicle/models HMMWV demo with HMMWV_Full, NSC contact, chassis collision disabled, initial pose (0,0,0.5), TMeasy tires with tire step 0.001, primitive visualization for chassis/suspension/steering/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.35 steering 0.05 braking 0, and no-vis diagnostics for model, mass, pose, speed, max speed, inputs, bodies, contacts, tire, visualization mode, and terrain constants.",
        api_weak_user="I need the PyChrono object graph for the HMMWV_Full model wrapper on rigid terrain.",
        api_precise_user="Give me the API graph for HMMWV_Full with TMeasy tires, primitive visualization, NSC terrain, and deterministic inputs.",
        prompt_steps_weak=["Read the graph as the standalone HMMWV model file", "Preserve primitive visualization as a source-specific choice", "Translate TMeasy tires and NSC terrain into the request", "Replace interactive controls with deterministic inputs", "Ask for mass, speed, and visualization diagnostics"],
        prompt_steps_precise=["Preserve HMMWV_Full, pose, tire type, contact mode, and terrain patch", "Use primitive subsystem visualization rather than mesh visualization", "Keep deterministic no-vis controls", "Synchronize terrain and vehicle modules in order", "Validate model, mass, pose, speed, max speed, bodies, and contacts"],
        api_steps_weak=["Use HMMWV_Full and RigidTerrain", "Set NSC contact and disabled chassis collision", "Set TMeasy tires and primitive visualization", "Use DriverInputs for validation", "Expose speed and vehicle identity diagnostics"],
        api_steps_precise=["Map vehicle construction to veh.HMMWV_Full", "Map visual mode to VisualizationType_PRIMITIVES for all subsystems", "Map terrain to ChContactMaterialNSC and AddPatch", "Map inputs to throttle 0.35 and steering 0.05", "Map validation to mass, pose, speed, and body/contact counts"],
        code_steps_weak=["Create HMMWV_Full with NSC contact and TMeasy tires", "Set primitive visualization on all HMMWV subsystems", "Create NSC rigid terrain with friction and restitution", "Use deterministic DriverInputs in no-vis mode", "Advance terrain and vehicle modules", "Attach vehicle visual system for visual runs", "Print HMMWV mass, pose, speed, max speed, inputs, bodies, contacts, tire, and visualization mode", "Choose defaults that preserve the standalone HMMWV model demo"],
        code_steps_precise=["Create HMMWV_Full at (0,0,0.5) with chassis collision disabled", "Set TireModelType_TMEASY and 0.001 tire step", "Apply VisualizationType_PRIMITIVES to chassis, suspension, steering, wheels, and tires", "Create Bullet collision and a 100 by 100 NSC terrain patch", "Drive with throttle 0.35, steering 0.05, and braking 0", "Advance with dt=0.001", "Print model, mass, pose, speed, max_speed, inputs, bodies, contacts, tire, and visualization mode", "Keep exact HMMWV class, primitive visual mode, terrain constants, inputs, and timestep"],
        code_note_weak="The primitive visualization field distinguishes this source from the mesh-heavy HMMWV demos already in the corpus.",
        code_note_precise="The no-vis output keeps the HMMWV model settings visible even though Irrlicht is not opened.",
        repair_prompt="My HMMWV model-wrapper record looks identical to other HMMWV examples and has no headless checks. What should I repair?",
        repair_steps=["Keep this source's HMMWV_Full model-wrapper identity", "Preserve primitive visualization settings", "Use deterministic no-vis controls", "Print vehicle identity and terrain diagnostics", "Avoid relying on the interactive Irrlicht driver"],
        repair_answer="Targeted repair:\n- Preserve `veh.HMMWV_Full()` and `VisualizationType_PRIMITIVES` for this source file.\n- Replace `ChInteractiveDriverIRR` with deterministic `DriverInputs` in `--no-vis`.\n- Keep NSC terrain material with friction 0.9 and restitution 0.01.\n- Print model label, mass, pose, speed, max speed, tire label, visualization mode, body count, and contacts.\n- Keep Irrlicht setup only for visual runs.",
    )


def m113_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "shoe", "driveline"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/M113.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_m113_tracked_bds",
        "api_tags": ["M113", "TrackShoeType_SINGLE_PIN", "DrivelineTypeTV_BDS", "EngineModelType_SHAFTS", "BrakeType_SIMPLE", "ChTrackedVehicleVisualSystemIrrlicht", "RigidTerrain"],
        "constants": {"STEP": 0.0005, "INIT": [0, 0, 1.1], "CONTACT": "SMC", "TRACK_SHOE": "SINGLE_PIN", "DRIVELINE": "BDS"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "M113 tracked model with single-pin shoes and BDS driveline",
        "mechanism_summary": "the M113 tracked vehicle model uses SMC contact, single-pin track shoes, BDS driveline, shafts engine/transmission, simple brakes, and a tracked-vehicle visual system.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with active tracked contact count and vehicle subsystem diagnostics."},
    }
    graph = {
        "vehicle": {"api": "M113", "contact": "SMC", "init": [0, 0, 1.1], "track_shoe": "SINGLE_PIN", "driveline": "BDS", "engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "brake": "SIMPLE", "visualization": "MESH tracked subsystems"},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialSMC", "size": [100, 100], "friction": 0.9, "restitution": 0.01},
        "driver_inputs": {"throttle": 0.28, "steering": 0.04, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "contacts=system.GetNumContacts()"], "diagnostics": diagnostics},
    }
    return vehicle_model_records(
        prefix="pychrono_manual_gold_v2_000095",
        code_file="vehicle_m113_model_curated.py",
        metadata=metadata,
        graph=graph,
        weak_prompt="Can you make a PyChrono M113 tracked-vehicle demo that runs headless and reports track/contact diagnostics?",
        precise_prompt="Write a PyChrono M113 tracked-vehicle model demo with SMC contact, initial pose (0,0,1.1), TrackShoeType_SINGLE_PIN, DrivelineTypeTV_BDS, shafts engine, automatic shafts transmission, simple brakes, mesh visualization for chassis/sprocket/idler/idler wheel/suspension/road wheels/track shoes, Bullet collision, BARZILAIBORWEIN solver, a 100 by 100 SMC RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.28 steering 0.04 braking 0, dt=0.0005, and no-vis diagnostics for mass, pose, speed, max speed, body/contact counts, track shoe type, driveline, engine, transmission, brake, and inputs.",
        api_weak_user="I need the PyChrono object graph for an M113 tracked vehicle on rigid terrain.",
        api_precise_user="Give me the API graph for M113 with single-pin shoes, BDS driveline, shafts powertrain, simple brakes, and SMC terrain.",
        prompt_steps_weak=["Read the graph as a tracked M113 model, not a wheeled car", "Translate single-pin shoes and BDS driveline into the request", "Mention SMC terrain and tracked subsystem visuals", "Use deterministic controls for no-vis", "Ask for contact count and tracked-vehicle diagnostics"],
        prompt_steps_precise=["Preserve M113 subsystem choices and initial height", "Preserve SMC contact and tracked visual system", "Use deterministic driver inputs instead of interactive controls", "Use the tracked-vehicle Synchronize signature", "Validate contacts, mass, speed, and subsystem labels"],
        api_steps_weak=["Use veh.M113 and RigidTerrain", "Set single-pin track shoes and BDS driveline", "Set shafts engine/transmission and simple brakes", "Use DriverInputs for validation", "Expose speed, pose, contacts, and subsystem tags"],
        api_steps_precise=["Map track shoes to TrackShoeType_SINGLE_PIN", "Map driveline to DrivelineTypeTV_BDS", "Map powertrain to EngineModelType_SHAFTS and AUTOMATIC_SHAFTS", "Map terrain to ChContactMaterialSMC", "Map validation to contact count and tracked subsystem labels"],
        code_steps_weak=["Create M113 with SMC contact and tracked subsystem choices", "Initialize at the source pose and apply mesh visualization to tracked parts", "Create SMC rigid terrain and BARZILAIBORWEIN solver", "Use deterministic DriverInputs in no-vis mode", "Synchronize terrain and tracked vehicle with the correct signature", "Advance terrain and M113 modules", "Print mass, pose, speed, max speed, contacts, shoe, driveline, powertrain, brake, and inputs", "Choose stable defaults that preserve the M113 tracked model"],
        code_steps_precise=["Create M113 at (0,0,1.1) with SMC contact", "Set SINGLE_PIN shoes, BDS driveline, shafts engine/transmission, and simple brakes", "Set mesh visualization on chassis, sprockets, idlers, road wheels, suspension, and track shoes", "Create Bullet collision, BARZILAIBORWEIN solver, and SMC RigidTerrain", "Use throttle 0.28, steering 0.04, braking 0", "Advance with dt=0.0005 and tracked vehicle synchronization", "Print model, mass, pose, speed, max_speed, bodies, contacts, shoe, driveline, engine, transmission, brake, and inputs", "Keep exact tracked subsystem settings, terrain constants, inputs, and timestep"],
        code_note_weak="The contact count is important here because this source is a tracked vehicle with many shoe-terrain contacts.",
        code_note_precise="The output includes shoe and driveline labels so the record teaches the tracked-vehicle setup, not just generic vehicle stepping.",
        repair_prompt="My M113 training example was treated like a wheeled HMMWV and lost the track-shoe and driveline details. What should I fix?",
        repair_steps=["Keep the tracked M113 API choices", "Use tracked visualization and synchronization", "Report contact count and subsystem labels", "Use deterministic no-vis inputs", "Preserve SMC terrain and solver settings"],
        repair_answer="Targeted repair:\n- Use `veh.M113()` and keep `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine/transmission, and simple brakes.\n- Use `ChTrackedVehicleVisualSystemIrrlicht` for visual mode and deterministic `DriverInputs` for `--no-vis`.\n- For stepping, call `vehicle.Synchronize(time, inputs)` as in the tracked source and advance terrain separately.\n- Print body count, contact count, shoe type, driveline type, mass, pose, speed, and max speed.\n- Keep the SMC terrain patch and BARZILAIBORWEIN solver setup.",
    )


def man_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "bodies", "contacts", "tire"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/MAN10t.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_man10t_heavy_wheeled",
        "api_tags": ["MAN_10t", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs", "TireModelType_TMEASY", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "TERRAIN": [100, 100], "TIRE": "TMEASY", "CONTACT": "NSC"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "MAN 10t heavy wheeled model on rigid terrain",
        "mechanism_summary": "the MAN_10t vehicle model is initialized with TMeasy tires on an NSC rigid terrain patch, mesh visualization, and deterministic driver inputs for short no-vis validation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mass, pose, speed, body count, and terrain diagnostics."},
    }
    graph = {
        "vehicle": {"api": "MAN_10t", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "MESH", "collision": "NONE"},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialNSC", "size": [100, 100], "friction": 0.9, "restitution": 0.01},
        "driver_inputs": {"throttle": 0.24, "steering": 0.035, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return vehicle_model_records(
        prefix="pychrono_manual_gold_v2_000096",
        code_file="vehicle_man10t_model_curated.py",
        metadata=metadata,
        graph=graph,
        weak_prompt="Can you make a PyChrono MAN 10t heavy truck model demo that runs headless and prints enough vehicle diagnostics to trust it?",
        precise_prompt="Write a PyChrono MAN_10t vehicle-model demo with NSC contact, chassis collision disabled, initial pose (0,0,0.5), TMeasy tires with tire step 0.001, mesh visualization for chassis/suspension/steering/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.24 steering 0.035 braking 0, and no-vis diagnostics for model label, mass, pose, speed, max speed, inputs, body count, contacts, tire type, and terrain constants.",
        api_weak_user="I need the PyChrono object graph for a MAN 10t heavy wheeled vehicle on rigid terrain.",
        api_precise_user="Give me the API graph for MAN_10t with TMeasy tires, mesh visualization, NSC terrain, and deterministic driver inputs.",
        prompt_steps_weak=["Read the graph as the MAN_10t heavy wheeled model", "Translate TMeasy tires and mesh subsystem visuals into the request", "Mention rigid terrain and deterministic inputs", "Ask for mass and speed diagnostics", "Keep this distinct from HMMWV and sedan records"],
        prompt_steps_precise=["Preserve MAN_10t class, pose, contact mode, tire type, and terrain", "Use mesh visualization for the heavy vehicle subsystems", "Replace interactive driver with deterministic no-vis controls", "Synchronize terrain and vehicle modules", "Validate model, mass, pose, speed, max_speed, bodies, and contacts"],
        api_steps_weak=["Use MAN_10t and RigidTerrain", "Configure NSC contact and no chassis collision", "Set TMeasy tires and mesh visualization", "Use DriverInputs for repeatable stepping", "Expose mass, pose, speed, and body/contact counts"],
        api_steps_precise=["Map vehicle construction to veh.MAN_10t", "Map tire setup to TireModelType_TMEASY", "Map terrain to ChContactMaterialNSC with friction/restitution", "Map controls to throttle 0.24 and steering 0.035", "Map validation to vehicle mass, pose, speed, max speed, and system counts"],
        code_steps_weak=["Set vehicle data path and create MAN_10t", "Configure NSC contact, no chassis collision, pose, and TMeasy tires", "Create 100 by 100 RigidTerrain with NSC material", "Use deterministic DriverInputs in no-vis mode", "Synchronize and advance terrain and vehicle", "Attach vehicle Irrlicht visualization for visual runs", "Print model label, mass, pose, speed, max speed, inputs, bodies, contacts, tire, and terrain constants", "Choose stable defaults that preserve the MAN 10t model mechanism"],
        code_steps_precise=["Create MAN_10t at (0,0,0.5) with NSC contact and disabled chassis collision", "Set TMeasy tires, tire step 0.001, and mesh visualization on all wheeled subsystems", "Create Bullet collision and a 100 by 100 NSC terrain patch", "Set terrain friction 0.9 and restitution 0.01", "Drive with throttle 0.24, steering 0.035, and braking 0", "Advance terrain and MAN modules at dt=0.001", "Print model, mass, pose, speed, max_speed, inputs, body count, contacts, tire, and terrain constants", "Keep exact model class, tire type, terrain constants, inputs, visualization, and timestep"],
        code_note_weak="The mass diagnostic is useful because MAN_10t is much heavier than the sedan or HMMWV model-wrapper records.",
        code_note_precise="The source-specific signal is the MAN_10t class and heavy-vehicle mesh subsystem setup, so those appear in both code and diagnostics.",
        repair_prompt="My MAN 10t record looks like a generic wheeled vehicle template and does not show that the heavy model was used. What should I repair?",
        repair_steps=["Keep the MAN_10t vehicle class", "Preserve TMeasy tires and mesh subsystem visualization", "Use deterministic no-vis controls", "Print mass and model label", "Keep terrain material settings explicit"],
        repair_answer="Targeted repair:\n- Instantiate `veh.MAN_10t()` directly and print `model=MAN_10t` plus `GetMass()`.\n- Keep TMeasy tire setup and mesh visualization for chassis, suspension, steering, wheels, and tires.\n- Replace the interactive driver with deterministic `DriverInputs` for `--no-vis` validation.\n- Print pose, speed, max speed, body count, contact count, tire label, terrain friction, and restitution.\n- Keep the visual driver only in the Irrlicht path.",
    )


def main() -> int:
    groups = [
        ("vehicle_sedan_bmw_e90_records.jsonl", sedan_records()),
        ("vehicle_model_hmmwv_full_records.jsonl", hmmwv_records()),
        ("vehicle_m113_model_records.jsonl", m113_records()),
        ("vehicle_man10t_model_records.jsonl", man_records()),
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
