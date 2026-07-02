#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_003_accepted_partial.jsonl"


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


def tire_choice_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_hmmwv_tire_choice_curated.py").read_text(encoding="utf-8")
    diagnostics = ["tire_model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "braking", "terrain_friction"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/misc/tire.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_tire_model_choice",
        "api_tags": ["HMMWV_Full", "SetTireType", "TireModelType_TMEASY", "TireModelType_RIGID", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "TERRAIN_SIZE": [100, 100], "FRICTION": 0.9, "RESTITUTION": 0.01, "DEFAULT_TIRE": "TMEASY"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_finalizing",
        "mechanism_title": "HMMWV tire model selection on rigid terrain",
        "mechanism_summary": "a full HMMWV is initialized on an NSC rigid terrain patch and run with either TMeasy or rigid tires, using deterministic driver inputs and diagnostics for speed, pose, tire model, and terrain contact settings.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed for default TMEASY; source input() was replaced by --tire-model."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "contact": "ChContactMethod_NSC", "init": [0, 0, 0.5], "tire_choice": ["TireModelType_TMEASY", "TireModelType_RIGID"]},
        "terrain": {"api": "RigidTerrain", "patch": [100, 100], "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01},
        "driver_inputs": {"api": "DriverInputs", "throttle": 0.35, "steering": 0.08, "braking": 0.0},
        "loop": ["terrain.Synchronize", "hmmwv.Synchronize", "terrain.Advance", "hmmwv.Advance"],
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono HMMWV demo where I can switch between TMeasy and rigid tires, then run a quick no-vis check?"
    precise = "Write a PyChrono HMMWV tire-choice demo with HMMWV_Full, NSC contact, initial pose (0,0,0.5), selectable --tire-model tmeasy|rigid mapped to TireModelType_TMEASY or TireModelType_RIGID, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic DriverInputs throttle 0.35 steering 0.08 braking 0, dt=0.001, and no-vis diagnostics for tire model, mass, pose, speed, max speed, driver inputs, and terrain material."
    prefix = "pychrono_manual_gold_v2_000061"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this HMMWV tire graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a tire-model selection demo, not a path follower",
            "Translate SetTireType choices into TMeasy versus rigid tire options",
            "Mention the NSC rigid terrain material and fixed-size patch",
            "Use deterministic DriverInputs instead of an interactive driver",
            "Ask for tire label, pose, speed, and terrain diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this HMMWV tire graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve HMMWV_Full, initial pose, NSC contact, and tire-step size",
            "Expose --tire-model and map names to TireModelType_TMEASY or TireModelType_RIGID",
            "Create a 100 by 100 RigidTerrain patch with friction 0.9",
            "Advance terrain and vehicle with fixed driver inputs",
            "Validate tire_model, mass, pose, speed, max_speed, and driver inputs",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a HMMWV tire-model comparison on rigid terrain.", think(
            "Use HMMWV_Full and RigidTerrain",
            "Set contact to NSC and disable chassis collision",
            "Map a tire choice to SetTireType",
            "Use DriverInputs for repeatable throttle and steering",
            "Report model label and speed diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a HMMWV_Full tire selection demo with TMEASY/RIGID choices, NSC rigid terrain, throttle 0.35, steering 0.08, and speed diagnostics.", think(
            "Map the vehicle to HMMWV_Full with SetTireType",
            "Map terrain to RigidTerrain plus ChContactMaterialNSC",
            "Map deterministic commands to DriverInputs",
            "Map stepping to terrain and vehicle synchronize/advance",
            "Expose tire label, speed, max_speed, pose, and terrain friction",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Set the current vehicle data path and create HMMWV_Full",
            "Map the requested tire string to TireModelType_TMEASY or TireModelType_RIGID",
            "Create an NSC RigidTerrain patch with friction and restitution",
            "Use deterministic DriverInputs for throttle, steering, and braking",
            "Synchronize and advance terrain and vehicle in a no-vis loop",
            "Add vehicle Irrlicht visualization for visual mode",
            "Print tire model, mass, pose, speed, max speed, inputs, and terrain contact constants",
            "Keep exact tire choices, terrain size, driver inputs, contact method, and timestep" if strength == "precise" else "Choose stable defaults that preserve the tire-choice mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe tire label and speed diagnostics verify that the selected tire model is part of the actual vehicle setup.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My HMMWV tire demo still asks for keyboard input and cannot run in the validator. What should I repair?", think(
        "Keep the HMMWV tire-selection mechanism",
        "Replace input() with an argparse tire-model option",
        "Use current SetVehicleDataPath and chrono visualization enums",
        "Drive the vehicle with deterministic DriverInputs",
        "Print tire label and speed diagnostics under --no-vis",
    ) + "\n\nTargeted repair:\n- Replace `input()` with `--tire-model {tmeasy,rigid}`.\n- Map choices explicitly to `veh.TireModelType_TMEASY` and `veh.TireModelType_RIGID`.\n- Use `veh.SetVehicleDataPath(...)` in current PyChrono builds.\n- Add `--no-vis`, `--duration`, and `--step` and run the same vehicle/terrain synchronize-advance loop.\n- Print `tire_model`, `vehicle.GetSpeed()`, `max_speed`, driver inputs, and terrain friction.", metadata))
    return rows


def powertrain_choice_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_hmmwv_powertrain_choice_curated.py").read_text(encoding="utf-8")
    diagnostics = ["powertrain", "mass", "pos", "speed", "max_speed", "throttle", "steering", "braking", "tire_model"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/misc/powertrain.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_powertrain_choice",
        "api_tags": ["HMMWV_Full", "SetEngineType", "SetTransmissionType", "EngineModelType_SHAFTS", "EngineModelType_SIMPLE", "TransmissionModelType_AUTOMATIC_SHAFTS", "TransmissionModelType_AUTOMATIC_SIMPLE_MAP", "RigidTerrain", "DriverInputs"],
        "constants": {"STEP": 0.001, "DEFAULT_POWERTRAIN": "SHAFTS/AUTOMATIC_SHAFTS", "TIRE": "TMEASY", "FRICTION": 0.9},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_finalizing",
        "mechanism_title": "HMMWV shafts versus simple powertrain selection",
        "mechanism_summary": "a full HMMWV uses a selectable engine/transmission pair, either shafts-based or simple-map, with TMeasy tires on an NSC rigid terrain patch and deterministic driver inputs for headless verification.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed for default shafts powertrain; source input() was replaced by --powertrain."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "engine_choices": ["EngineModelType_SHAFTS", "EngineModelType_SIMPLE"], "transmission_choices": ["TransmissionModelType_AUTOMATIC_SHAFTS", "TransmissionModelType_AUTOMATIC_SIMPLE_MAP"], "tire": "TireModelType_TMEASY"},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialNSC", "friction": 0.9},
        "driver_inputs": {"throttle": 0.4, "steering": 0.05, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a HMMWV PyChrono demo where I can choose shafts or simple powertrain and still run it headless?"
    precise = "Write a PyChrono HMMWV powertrain-choice demo with --powertrain shafts|simple, mapping shafts to EngineModelType_SHAFTS plus TransmissionModelType_AUTOMATIC_SHAFTS and simple to EngineModelType_SIMPLE plus TransmissionModelType_AUTOMATIC_SIMPLE_MAP. Use HMMWV_Full, NSC contact, TMeasy tires, tire step 0.001, a 100 by 100 rigid terrain patch with friction 0.9, throttle 0.4, steering 0.05, dt=0.001, and no-vis diagnostics for powertrain label, mass, pose, speed, max speed, driver inputs, and tire model."
    prefix = "pychrono_manual_gold_v2_000062"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this HMMWV powertrain graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an engine/transmission selection demo",
            "Translate shafts and simple choices into engine and transmission API pairs",
            "Keep the TMeasy tires and NSC rigid terrain",
            "Use deterministic driver inputs for validation",
            "Ask for powertrain label and speed diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this HMMWV powertrain graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the two engine/transmission pairs exactly",
            "Configure HMMWV_Full before Initialize",
            "Use TMeasy tires and the same terrain material",
            "Advance vehicle and terrain with fixed DriverInputs",
            "Validate label, speed, pose, mass, and input values",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for selecting HMMWV powertrain model in a repeatable short run.", think(
            "Use HMMWV_Full",
            "Map the user choice to SetEngineType and SetTransmissionType",
            "Use RigidTerrain and DriverInputs",
            "Keep TMeasy tires for the powertrain comparison",
            "Report speed and powertrain diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a HMMWV powertrain selector with shafts/simple options, TMeasy tires, NSC terrain, throttle 0.4, and speed diagnostics.", think(
            "Map powertrain choices to engine/transmission constants",
            "Map vehicle to HMMWV_Full with SetEngineType and SetTransmissionType",
            "Map terrain to RigidTerrain with ChContactMaterialNSC",
            "Map deterministic commands to DriverInputs",
            "Expose powertrain label, speed, max_speed, pose, and tire model",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Create HMMWV_Full and select engine/transmission before Initialize",
            "Use TMeasy tires and tire step 0.001",
            "Create an NSC RigidTerrain patch",
            "Drive the vehicle with deterministic DriverInputs",
            "Synchronize and advance terrain and vehicle each step",
            "Add vehicle visual mode with a chase camera",
            "Print powertrain label, pose, speed, max speed, inputs, tire model, and terrain friction",
            "Keep exact powertrain mapping, driver inputs, tire model, contact method, and timestep" if strength == "precise" else "Choose stable defaults that preserve the powertrain-choice behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe powertrain label is printed so the headless run proves which engine/transmission pair was actually configured.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My HMMWV powertrain script uses input() and old vehicle constants, so the SFT validator hangs or crashes. How should I fix it?", think(
        "Keep the powertrain-choice training signal",
        "Replace input() with an argparse option",
        "Map choices to engine and transmission API pairs",
        "Use current vehicle data-path and visualization constants",
        "Add headless speed and label diagnostics",
    ) + "\n\nTargeted repair:\n- Replace interactive selection with `--powertrain {shafts,simple}`.\n- For shafts, call `SetEngineType(EngineModelType_SHAFTS)` and `SetTransmissionType(TransmissionModelType_AUTOMATIC_SHAFTS)`.\n- For simple, call `SetEngineType(EngineModelType_SIMPLE)` and `SetTransmissionType(TransmissionModelType_AUTOMATIC_SIMPLE_MAP)`.\n- Add a deterministic `DriverInputs` loop and `--no-vis` diagnostics.\n- Reject the record if the printed `powertrain=` label does not match the requested option.", metadata))
    return rows


def two_car_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_two_hmmwv_data_drivers_curated.py").read_text(encoding="utf-8")
    diagnostics = ["cars", "bodies", "contacts", "car1", "car2", "separation", "min_separation", "speed1", "speed2", "driver1", "driver2"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/misc/two_cars.py",
        "source_group": "vehicle",
        "domain": "vehicle_two_hmmwv_data_drivers",
        "api_tags": ["ChSystemNSC", "RigidTerrain", "HMMWV_Reduced", "ChDataDriver", "DataDriverEntry", "vector_Entry", "DrivelineTypeWV_RWD", "TireModelType_RIGID"],
        "constants": {"STEP": 0.005, "CAR_COUNT": 2, "DRIVE_TYPE": "RWD", "TIRE": "RIGID", "TERRAIN": [200, 100]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_finalizing",
        "mechanism_title": "two HMMWV_Reduced vehicles with mirrored data drivers",
        "mechanism_summary": "two HMMWV_Reduced vehicles share one Chrono NSC system and terrain; each uses ChDataDriver entries with mirrored steering signs, and the no-vis run tracks separation, speeds, and interpolated driver inputs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; original long driver timeline compressed so the validator observes nonzero throttle and mirrored steering."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "solver": "BARZILAIBORWEIN", "collision": "BULLET"},
        "terrain": {"api": "RigidTerrain", "patch": [200, 100], "friction": 0.9},
        "vehicles": [
            {"api": "HMMWV_Reduced", "init": [0, -1.5, 1.0], "drive": "RWD", "tire": "RIGID", "driver": "positive steering ChDataDriver"},
            {"api": "HMMWV_Reduced", "init": [7, 1.5, 1.0], "drive": "RWD", "tire": "RIGID", "driver": "negative steering ChDataDriver"},
        ],
        "validation": {"equations": ["separation=||pos2-pos1||", "min_separation=min(separation)"], "diagnostics": diagnostics},
    }
    weak = "Can you build a PyChrono two-car demo with two HMMWV reduced vehicles driven by scripted inputs and a no-vis separation check?"
    precise = "Write a PyChrono two-HMMWV demo with one ChSystemNSC, Bullet collision, BARZILAIBORWEIN solver, a 200 by 100 RigidTerrain patch, two HMMWV_Reduced vehicles at (0,-1.5,1.0) and (7,1.5,1.0), simple engine, automatic simple-map transmission, RWD, rigid tires, mirrored ChDataDriver schedules with steering +0.3/-0.3 and throttle 0.7 reached inside 0.2 s, dt=0.005, and no-vis diagnostics for both poses, speeds, driver inputs, separation, min separation, bodies, and contacts."
    prefix = "pychrono_manual_gold_v2_000063"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this two-vehicle graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as two vehicles in one shared system",
            "Translate ChDataDriver entries as scripted driver input tables",
            "Mention mirrored steering signs",
            "Keep one shared rigid terrain and solver",
            "Ask for separation and driver input diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this two-vehicle graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve both HMMWV_Reduced initial positions and RWD rigid-tire setup",
            "Create one ChDataDriver per vehicle with mirrored steering",
            "Synchronize both drivers and both vehicles against the same terrain",
            "Advance the shared Chrono system once per loop",
            "Validate separation, min separation, both speeds, driver inputs, and contact count",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for two HMMWV reduced vehicles driven by scripted data drivers.", think(
            "Use one ChSystemNSC and one RigidTerrain",
            "Create two HMMWV_Reduced objects",
            "Create mirrored ChDataDriver tables",
            "Synchronize and advance all modules in a shared loop",
            "Report positions, speeds, and separation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for two HMMWV_Reduced cars on one terrain with mirrored ChDataDriver steering and a min-separation diagnostic.", think(
            "Map both vehicles to HMMWV_Reduced",
            "Map input tables to vector_Entry of DataDriverEntry rows",
            "Map the common terrain to RigidTerrain",
            "Map diagnostics to GetPos, GetSpeed, and separation norm",
            "Expose body/contact counts and both driver inputs",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Create one ChSystemNSC, Bullet collision, solver settings, and RigidTerrain",
            "Initialize two HMMWV_Reduced vehicles in the same system",
            "Configure simple powertrain, RWD, and rigid tires for both cars",
            "Create separate ChDataDriver schedules with mirrored steering",
            "Synchronize both drivers, both vehicles, and terrain before advancing",
            "Advance both vehicle modules and then the shared Chrono system",
            "Print poses, speeds, separation, min separation, driver inputs, bodies, and contacts",
            "Keep exact vehicle poses, mirrored steering schedules, terrain size, and timestep" if strength == "precise" else "Choose stable defaults that preserve the two-car scripted-driver mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe separation metric verifies the two vehicles are advancing in one shared world instead of being simulated as disconnected examples.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My two-car vehicle script advances each HMMWV but the diagnostics are weak and the schedule does not change during validation. What should I repair?", think(
        "Keep the shared-system two-vehicle mechanism",
        "Compress ChDataDriver time rows so short no-vis runs see nonzero commands",
        "Synchronize both vehicles before advancing the shared system",
        "Track separation between chassis positions",
        "Print both driver input states",
    ) + "\n\nTargeted repair:\n- Use one `ChSystemNSC` and pass it to both `HMMWV_Reduced` constructors.\n- Give each car its own `ChDataDriver` with mirrored steering signs.\n- In each step, synchronize both drivers, both vehicles, and the terrain before calling `Advance`.\n- Call `system.DoStepDynamics(step)` once after module advances.\n- Print `separation`, `min_separation`, both speeds, and both `DriverInputs` in `--no-vis`.", metadata))
    return rows


def multipatch_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_hmmwv_rigid_multipatch_curated.py").read_text(encoding="utf-8")
    diagnostics = ["patch_count", "mass", "pos", "speed", "max_speed", "min_z", "throttle", "steering", "patch_types"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/terrains/rigid_multipatches.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_rigid_multipatch_terrain",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "AddPatch", "ChContactMaterialNSC", "GetVehicleDataFile", "TireModelType_TMEASY", "DriverInputs"],
        "constants": {"STEP": 0.002, "PATCH_COUNT": 4, "PATCH_TYPES": ["flat", "raised", "mesh", "heightmap"], "TIRE": "TMEASY", "FRICTION": 0.9},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_finalizing",
        "mechanism_title": "HMMWV on rigid terrain with four patch types",
        "mechanism_summary": "a full HMMWV runs on a RigidTerrain made from two box patches, one mesh patch, and one height-map patch, preserving the source terrain mechanism while printing patch count, vehicle state, and min chassis height.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; mesh and height-map assets loaded through current GetVehicleDataFile API."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "init": [-10, -2, 0.6], "engine": "SIMPLE", "transmission": "AUTOMATIC_SIMPLE_MAP", "drive": "AWD", "tire": "TMEASY"},
        "terrain": {"api": "RigidTerrain", "patches": [
            {"type": "flat box", "center": [-16, 0, 0], "size": [32, 20]},
            {"type": "raised box", "center": [16, 0, 0.15], "size": [32, 30]},
            {"type": "mesh", "asset": "terrain/meshes/bump.obj", "center": [0, -42, 0]},
            {"type": "heightmap", "asset": "terrain/height_maps/bump64.bmp", "center": [0, 42, 0], "size": [64, 64], "height": [0, 3]},
        ]},
        "driver_inputs": {"throttle": 0.30, "steering": 0.04, "braking": 0.0},
        "validation": {"equations": ["min_z=min(vehicle.GetPos().z)", "max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono HMMWV terrain demo that uses several rigid terrain patch types and still has a no-vis smoke test?"
    precise = "Write a PyChrono HMMWV multipatch terrain demo with HMMWV_Full at (-10,-2,0.6), NSC contact, simple engine, automatic simple-map transmission, AWD, TMeasy tires, four RigidTerrain patches: flat box at (-16,0,0) size 32x20, raised box at (16,0,0.15) size 32x30, mesh patch terrain/meshes/bump.obj at (0,-42,0), and height-map patch terrain/height_maps/bump64.bmp at (0,42,0) size 64x64 height 0..3. Use throttle 0.30, steering 0.04, dt=0.002, and no-vis diagnostics for patch count, patch types, vehicle pose/speed/max speed, min z, and driver inputs."
    prefix = "pychrono_manual_gold_v2_000064"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this HMMWV multipatch terrain graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a terrain-construction demo, not just a vehicle drive",
            "Translate AddPatch calls into flat, raised, mesh, and height-map terrain sections",
            "Keep the HMMWV_Full AWD/TMeasy setup",
            "Use deterministic DriverInputs for the short run",
            "Ask for patch count, patch types, speed, and min-z diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this HMMWV multipatch terrain graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve all four terrain patch types and their poses/sizes",
            "Load mesh and height-map assets through GetVehicleDataFile",
            "Configure the HMMWV with simple powertrain, AWD, and TMeasy tires",
            "Drive with deterministic throttle and steering",
            "Validate patch_count, patch_types, pose, speed, max_speed, and min_z",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a HMMWV driving on a rigid terrain made from multiple patch types.", think(
            "Use HMMWV_Full and RigidTerrain",
            "Create several ChContactMaterialNSC patches",
            "Use AddPatch overloads for boxes, mesh, and height map",
            "Use deterministic DriverInputs",
            "Report patch and vehicle diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a HMMWV_Full on four rigid terrain patches: flat, raised, mesh bump, and height-map bump, with no-vis patch-count and min-z diagnostics.", think(
            "Map the HMMWV to full vehicle with AWD and TMeasy tires",
            "Map flat/raised terrain to rectangular AddPatch calls",
            "Map mesh terrain to AddPatch with bump.obj",
            "Map height map terrain to AddPatch with bump64.bmp and height range",
            "Expose patch_count, patch_types, pose, speed, max_speed, and min_z",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Create HMMWV_Full with simple powertrain, AWD, and TMeasy tires",
            "Create a RigidTerrain and four ChContactMaterialNSC patches",
            "Add flat and raised rectangular patches",
            "Add the mesh and height-map patches from vehicle data files",
            "Run deterministic throttle and steering through DriverInputs",
            "Synchronize and advance terrain and vehicle every step",
            "Print patch count, patch types, vehicle pose, speed, max speed, min z, and driver inputs",
            "Keep exact patch poses/sizes/assets, driver inputs, tire model, and timestep" if strength == "precise" else "Choose stable defaults that preserve the multipatch terrain mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe patch-count and patch-type diagnostics make sure the record teaches terrain assembly, not only HMMWV setup.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My multipatch terrain demo runs visually, but the generated training example does not prove the mesh and height-map patches were added. What should I repair?", think(
        "Keep the HMMWV multipatch terrain mechanism",
        "Name each terrain patch type explicitly",
        "Use current GetVehicleDataFile for vehicle assets",
        "Track patch_count and patch_types in diagnostics",
        "Add min_z and speed checks for the vehicle state",
    ) + "\n\nTargeted repair:\n- Add each patch with a clear variable name: flat box, raised box, mesh bump, and height-map bump.\n- Load `terrain/meshes/bump.obj` and `terrain/height_maps/bump64.bmp` with `veh.GetVehicleDataFile(...)`.\n- Print `patch_count=4` and `patch_types=(flat,raised,mesh,heightmap)` in `--no-vis`.\n- Track `max_speed` and `min_z` during the run.\n- Keep deterministic driver inputs so the validator does not depend on keyboard input.", metadata))
    return rows


def main() -> int:
    groups = [
        ("vehicle_hmmwv_tire_choice_records.jsonl", tire_choice_records()),
        ("vehicle_hmmwv_powertrain_choice_records.jsonl", powertrain_choice_records()),
        ("vehicle_two_hmmwv_data_drivers_records.jsonl", two_car_records()),
        ("vehicle_hmmwv_rigid_multipatch_records.jsonl", multipatch_records()),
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
