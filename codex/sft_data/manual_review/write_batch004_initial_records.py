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


def circle_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_hmmwv_circle_steering_curated.py").read_text(encoding="utf-8")
    diagnostics = ["path", "points", "pos", "speed", "max_speed", "steering", "max_abs_steering", "sentinel_target_gap", "lookahead", "gains"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/hmmwv/hmmwv_circle.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_circle_steering_controller",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "CirclePath", "ChPathSteeringController", "SetLookAheadDistance", "SetGains", "DriverInputs"],
        "constants": {"STEP": 0.002, "THROTTLE": 0.30, "RADIUS": 20.0, "PATH_LENGTH": 40.0, "LOOKAHEAD": 5.0, "GAINS": [0.8, 0, 0]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV constant-radius steering controller",
        "mechanism_summary": "a full HMMWV follows a CirclePath using ChPathSteeringController with fixed throttle, reporting controller steering output, sentinel-target spacing, and vehicle speed.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with active CirclePath steering-controller diagnostics."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "contact": "SMC", "engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "drive": "RWD", "steering": "PITMAN_ARM", "tire": "TMEASY", "init": [-75, 0, 0.5]},
        "terrain": {"api": "RigidTerrain", "material": "SMC from ChContactMaterialData", "friction": 0.8, "young": 20000000.0, "patch": [200, 200]},
        "controller": {"path": "CirclePath(center=(-75,0,0.6), radius=20, length=40, left=True)", "api": "ChPathSteeringController", "lookahead": 5, "gains": [0.8, 0, 0], "throttle": 0.30},
        "validation": {"equations": ["steering=clip(controller_output,-1,1)", "sentinel_target_gap=||target-sentinel||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono HMMWV circle-path steering demo that runs headless and reports whether the steering controller is active?"
    precise = "Write a PyChrono HMMWV constant-radius steering demo with HMMWV_Full at (-75,0,0.5), SMC contact, shafts engine/transmission, RWD, Pitman-arm steering, TMeasy tires, a 200x200 SMC rigid terrain patch, CirclePath centered at (-75,0,0.6) with radius 20 and length 40, ChPathSteeringController lookahead 5 and gains (0.8,0,0), throttle 0.30, dt=0.002, and no-vis diagnostics for vehicle pose/speed, steering output, max steering, path point count, and sentinel-target gap."
    prefix = "pychrono_manual_gold_v2_000065"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this HMMWV circle-controller graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as closed-loop steering on a circular path",
            "Translate CirclePath and ChPathSteeringController into the requested control behavior",
            "Keep fixed throttle separate from steering PID output",
            "Mention sentinel and target points as controller diagnostics",
            "Ask for no-vis steering, speed, and path-gap checks",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this HMMWV circle-controller graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve HMMWV subsystem choices, initial pose, terrain, and throttle",
            "Create CirclePath with the radius and center from the source",
            "Configure ChPathSteeringController lookahead and gains",
            "Use DriverInputs with steering from the controller output",
            "Validate path point count, steering extrema, speed, and sentinel-target gap",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a HMMWV following a circular path with a steering controller.", think(
            "Use HMMWV_Full and RigidTerrain",
            "Create CirclePath for the desired turn",
            "Create ChPathSteeringController with lookahead and gains",
            "Feed the controller output into DriverInputs steering",
            "Report speed and controller tracking diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a HMMWV_Full RWD circle-path controller with CirclePath radius 20, lookahead 5, gains 0.8/0/0, and fixed throttle 0.30.", think(
            "Map the vehicle to HMMWV_Full with shafts powertrain",
            "Map the path to veh.CirclePath",
            "Map lateral control to ChPathSteeringController.Advance",
            "Map driver commands to veh.DriverInputs",
            "Expose pose, speed, steering, path points, and sentinel-target distance",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Configure HMMWV_Full, SMC terrain, and TMeasy tires",
            "Build CirclePath and ChPathSteeringController",
            "Create DriverInputs with fixed throttle and clipped steering output",
            "Synchronize terrain and vehicle before controller/vehicle advance",
            "Advance the controller with the current HMMWV reference frame",
            "Use Irrlicht for visual runs with a chase camera",
            "Print path points, pose, speed, steering extrema, sentinel-target gap, lookahead, and gains",
            "Keep exact radius, controller gains, throttle, subsystem choices, terrain constants, and timestep" if strength == "precise" else "Choose stable defaults that preserve the circular path steering-controller mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe sentinel-target gap is a controller-level diagnostic, so the no-vis run verifies path following rather than only vehicle motion.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My HMMWV circle-path demo renders, but the generated code does not prove the path steering controller is doing anything. What should I fix?", think(
        "Keep the CirclePath and ChPathSteeringController mechanism",
        "Expose controller output in the DriverInputs steering command",
        "Track sentinel and target locations",
        "Print steering extrema and path point count",
        "Use current vehicle data-path and visualization constants",
    ) + "\n\nTargeted repair:\n- Create `veh.CirclePath(...)` and pass it to `veh.ChPathSteeringController`.\n- Call `controller.Advance(hmmwv.GetRefFrame(), time, step)` each step.\n- Use `DriverInputs.m_steering = clamp(controller_output, -1, 1)` and a fixed throttle.\n- Print `sentinel_target_gap`, `steering`, `max_abs_steering`, and `path.GetNumPoints()` in `--no-vis`.\n- Do not rely only on Irrlicht sentinel/target spheres as evidence.", metadata))
    return rows


def sedan_trailer_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_sedan_trailer_curated.py").read_text(encoding="utf-8")
    diagnostics = ["vehicle", "trailer", "axles", "sedan", "trailer_pos", "hitch_distance", "max_hitch_distance", "speed", "max_speed", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/trailer/trailer.py",
        "source_group": "vehicle",
        "domain": "vehicle_sedan_trailer_json_hitch",
        "api_tags": ["WheeledVehicle", "WheeledTrailer", "TMeasyTire", "ReadEngineJSON", "ReadTransmissionJSON", "ChPowertrainAssembly", "RigidTerrain", "DriverInputs"],
        "constants": {"STEP": 0.002, "VEHICLE_JSON": "sedan/vehicle/Sedan_Vehicle.json", "TRAILER_JSON": "ultra_tow/UT_Trailer.json", "THROTTLE": 0.25},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "Sedan plus UltraTow trailer from JSON",
        "mechanism_summary": "a JSON-defined Sedan is initialized with engine, transmission, TMeasy tires, and a WheeledTrailer hitched to the chassis; diagnostics track sedan/trailer positions and hitch distance.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after updating WheeledVehicle getters to current API names."},
    }
    graph = {
        "vehicle": {"api": "WheeledVehicle", "json": "sedan/vehicle/Sedan_Vehicle.json", "tires": "Sedan_TMeasyTire on all wheels", "powertrain": ["ReadEngineJSON", "ReadTransmissionJSON", "ChPowertrainAssembly"]},
        "trailer": {"api": "WheeledTrailer", "json": "ultra_tow/UT_Trailer.json", "initialized_on": "vehicle.GetChassis()", "tires": "UT_TMeasyTire"},
        "terrain": {"api": "RigidTerrain", "json": "terrain/RigidPlane.json"},
        "validation": {"equations": ["hitch_distance=||sedan_pos-trailer_pos||", "max_hitch_distance=max(hitch_distance)"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono Sedan-with-trailer demo from JSON specs and add a no-vis hitch-distance check?"
    precise = "Write a PyChrono vehicle demo using WheeledVehicle from sedan/vehicle/Sedan_Vehicle.json, Sedan TMeasy tires, Sedan simple-map engine and automatic transmission JSON files, a WheeledTrailer from ultra_tow/UT_Trailer.json initialized on the sedan chassis, UltraTow TMeasy tires, RigidPlane terrain JSON, deterministic throttle 0.25 steering 0.03 braking 0, dt=0.002, and no-vis diagnostics for sedan pose, trailer pose, axle counts, hitch distance, max hitch distance, speed, max speed, and driver inputs."
    prefix = "pychrono_manual_gold_v2_000066"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this Sedan/trailer graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a JSON vehicle plus hitched trailer",
            "Translate WheeledTrailer.Initialize(vehicle.GetChassis()) as the coupling mechanism",
            "Mention JSON engine, transmission, tires, and terrain files",
            "Use deterministic DriverInputs instead of interactive driving",
            "Ask for sedan/trailer pose and hitch-distance diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this Sedan/trailer graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve all vehicle, trailer, tire, powertrain, and terrain JSON files",
            "Initialize Sedan tires on every wheel and trailer tires on trailer wheels",
            "Initialize the trailer on the sedan chassis",
            "Advance vehicle, trailer, and terrain modules together",
            "Validate hitch distance, max hitch distance, speed, and axle counts",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a JSON Sedan towing a JSON trailer.", think(
            "Use WheeledVehicle for the Sedan JSON",
            "Use TMeasyTire objects for vehicle and trailer wheels",
            "Use ReadEngineJSON and ReadTransmissionJSON for powertrain",
            "Initialize WheeledTrailer on the vehicle chassis",
            "Report positions and hitch distance",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a Sedan JSON vehicle towing an UltraTow trailer with TMeasy tires and hitch-distance diagnostics.", think(
            "Map the sedan to veh.WheeledVehicle",
            "Map trailer coupling to veh.WheeledTrailer.Initialize(vehicle.GetChassis())",
            "Map powertrain to ChPowertrainAssembly from JSON engine/transmission",
            "Map terrain to RigidTerrain JSON",
            "Expose sedan/trailer positions, axle counts, speed, and hitch distance",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Set vehicle data path and load Sedan vehicle JSON",
            "Initialize vehicle tires and powertrain from JSON files",
            "Create WheeledTrailer and initialize it on the Sedan chassis",
            "Initialize trailer tires and JSON rigid terrain",
            "Use deterministic DriverInputs for validator-friendly motion",
            "Synchronize and advance vehicle, trailer, and terrain together",
            "Print sedan/trailer poses, axle counts, hitch distance, max hitch distance, speed, and inputs",
            "Keep exact JSON files, tire initialization, trailer coupling, input values, and timestep" if strength == "precise" else "Choose stable defaults that preserve the JSON Sedan-trailer hitch mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe hitch-distance diagnostic verifies that the trailer is actually initialized on the sedan chassis rather than rendered nearby.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My Sedan trailer example loads visually, but the generated data does not verify the trailer coupling. What should I repair?", think(
        "Keep the JSON Sedan and WheeledTrailer mechanism",
        "Initialize the trailer on vehicle.GetChassis",
        "Use current WheeledVehicle getters for pose and speed",
        "Track sedan-to-trailer distance during no-vis",
        "Print vehicle and trailer axle counts",
    ) + "\n\nTargeted repair:\n- Call `trailer.Initialize(vehicle.GetChassis())`; do not create the trailer as an unrelated body.\n- Use current getters such as `vehicle.GetPos()` and `vehicle.GetSpeed()` in Python.\n- Initialize all vehicle and trailer tires explicitly.\n- Add `--no-vis` output for `hitch_distance`, `max_hitch_distance`, sedan pose, trailer pose, speed, and axle counts.\n- Keep deterministic driver inputs so the validator does not need keyboard control.", metadata))
    return rows


def scm_wheel_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_scm_single_wheel_curated.py").read_text(encoding="utf-8")
    diagnostics = ["variable_soil", "wheel", "disp", "sinkage_proxy", "motor_angle", "motor_angle_dt", "motor_torque", "terrain", "wheel_mesh"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/terrains/scm_singlewheel.py",
        "source_group": "vehicle",
        "domain": "vehicle_scm_single_wheel_soil",
        "api_tags": ["ChSystemSMC", "ChTriangleMeshConnected", "ChCollisionShapeTriangleMesh", "ChLinkMotorRotationAngle", "ChFunctionRamp", "SCMTerrain", "SoilParametersCallback", "SetPlotType"],
        "constants": {"STEP": 0.002, "TIRE_RADIUS": 0.8, "RAMP_RATE": "pi/4", "SCM_SIZE": [2.0, 6.0], "SCM_SPACING": 0.04},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "SCM terrain single mesh wheel with split soil callback",
        "mechanism_summary": "a tractor-wheel triangle mesh is collision-enabled, driven by a ChLinkMotorRotationAngle ramp, and placed over SCMTerrain with optional location-dependent soil parameters.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; current PyChrono SCMTerrain lacks the source SetPlane method, so curated code uses default Z-up terrain and validates motor ramp plus soil callback setup."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET"},
        "wheel": {"api": "ChBody", "mesh": "models/tractor_wheel/tractor_wheel.obj", "collision": "ChCollisionShapeTriangleMesh", "mass": 500, "inertia": [20, 20, 20]},
        "motor": {"api": "ChLinkMotorRotationAngle", "function": "ChFunctionRamp(0, pi/4)", "diagnostics": ["GetMotorAngle", "GetMotorAngleDt", "GetMotorTorque"]},
        "terrain": {"api": "SCMTerrain", "size": [2.0, 6.0], "spacing": 0.04, "soil_callback": "SplitSoilParams y>0/y<=0", "plot": "PLOT_PRESSURE"},
        "validation": {"equations": ["theta_cmd=(pi/4)*t", "sinkage_proxy=z_center-z_wheel"], "diagnostics": diagnostics},
    }
    weak = "Can you make a small PyChrono SCM terrain demo with a motor-driven tractor wheel mesh and a no-vis motor/soil diagnostic?"
    precise = "Write a PyChrono SCM single-wheel demo with ChSystemSMC Bullet collision, a 500 kg tractor wheel body using models/tractor_wheel/tractor_wheel.obj for visual and triangle-mesh collision, a ChLinkMotorRotationAngle with ChFunctionRamp(0, pi/4), SCMTerrain size 2.0 by 6.0 with 0.04 spacing, a split SoilParametersCallback for y>0 versus y<=0 soil constants, pressure plotting, dt=0.002, and no-vis diagnostics for wheel pose, displacement, sinkage proxy, motor angle, command angle, motor angular rate, motor torque, and terrain settings."
    prefix = "pychrono_manual_gold_v2_000067"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this SCM wheel graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a deformable-terrain single-wheel test",
            "Translate the tractor wheel mesh as both visual and collision geometry",
            "Translate ChLinkMotorRotationAngle plus ChFunctionRamp as the wheel drive",
            "Mention SCMTerrain and the split soil callback",
            "Ask for motor angle and terrain setup diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this SCM wheel graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the wheel mass, mesh, collision thickness, and motor ramp",
            "Create SCMTerrain with size and grid spacing",
            "Register a SoilParametersCallback for location-dependent soil constants",
            "Use pressure plot visualization for the terrain",
            "Validate motor_angle, motor_angle_dt, command_angle, sinkage proxy, and terrain constants",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a motorized mesh wheel over SCM deformable soil.", think(
            "Use ChSystemSMC with Bullet collision",
            "Create a ChBody with triangle mesh visual and collision shapes",
            "Drive the body with ChLinkMotorRotationAngle",
            "Create SCMTerrain and soil parameters",
            "Report motor and wheel pose diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a tractor-wheel mesh body driven by ChFunctionRamp(pi/4) on SCMTerrain with split soil parameters.", think(
            "Map wheel geometry to ChTriangleMeshConnected and ChCollisionShapeTriangleMesh",
            "Map motor drive to ChLinkMotorRotationAngle and ChFunctionRamp",
            "Map deformable terrain to SCMTerrain.Initialize",
            "Map variable soil to SoilParametersCallback.Set",
            "Expose wheel pose, motor angle/rate/torque, command angle, and terrain settings",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC and enable Bullet collision",
            "Create a wheel body with tractor-wheel visual and collision triangle mesh",
            "Attach ChLinkMotorRotationAngle with ChFunctionRamp(0, pi/4)",
            "Create SCMTerrain and register split soil parameters",
            "Set pressure plot visualization for the terrain",
            "Run headless with the same motor and terrain objects",
            "Print wheel pose, displacement, sinkage proxy, motor angle/rate/torque, command angle, and terrain settings",
            "Keep exact mesh file, mass, SCM dimensions, callback constants, ramp rate, and timestep" if strength == "precise" else "Choose stable defaults that preserve the SCM single-wheel motor/soil mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe motor-angle diagnostics are the main no-vis proof that the wheel drive is active in this short SCM setup.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My SCM single-wheel script was copied from an older demo and fails because SetPlane is missing. How should I repair it without losing the training signal?", think(
            "Keep the SCM terrain and motorized wheel mechanism",
            "Check the current Python SCMTerrain API before copying older calls",
            "Use default Z-up terrain when SetPlane is unavailable",
            "Validate motor angle and soil callback setup in no-vis",
            "Print terrain size, spacing, and plot mode",
    ) + "\n\nTargeted repair:\n- Do not call `terrain.SetPlane(...)` if the installed Python binding does not expose it.\n- Use default Z-up `SCMTerrain.Initialize(length, width, spacing)` and place the wheel above z=0.\n- Keep `SoilParametersCallback` and `RegisterSoilParametersCallback` for location-dependent soil parameters.\n- Print `motor.GetMotorAngle()`, `GetMotorAngleDt()`, `command_angle`, and terrain dimensions under `--no-vis`.\n- Keep the wheel mesh attached as both visual shape and triangle-mesh collision shape.", metadata))
    return rows


def wheeled_json_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_wheeled_json_curated.py").read_text(encoding="utf-8")
    diagnostics = ["vehicle_json", "tires", "component_json_len", "component_count", "pos", "speed", "max_speed", "driver_inputs", "engine_json", "transmission_json", "tire_json"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/misc/wheeled_json.py",
        "source_group": "vehicle",
        "domain": "vehicle_wheeled_json_assembly",
        "api_tags": ["WheeledVehicle", "ReadEngineJSON", "ReadTransmissionJSON", "ReadTireJSON", "ChPowertrainAssembly", "ExportComponentList", "RigidTerrain", "DriverInputs"],
        "constants": {"STEP": 0.002, "VEHICLE_JSON": "hmmwv/vehicle/HMMWV_Vehicle.json", "TIRE_JSON": "hmmwv/tire/HMMWV_Pac02Tire.json", "THROTTLE": 0.25},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV assembled from JSON vehicle, powertrain, and tire specs",
        "mechanism_summary": "a WheeledVehicle is constructed from HMMWV JSON, initialized with JSON engine/transmission and Pac02 tires, exports its component list, and runs over JSON rigid terrain.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after updating getters and current GetVehicleDataFile API calls."},
    }
    graph = {
        "vehicle": {"api": "WheeledVehicle", "json": "hmmwv/vehicle/HMMWV_Vehicle.json", "init": [0, 0, 0.5]},
        "powertrain": {"engine": "ReadEngineJSON(HMMWV_EngineShafts.json)", "transmission": "ReadTransmissionJSON(HMMWV_AutomaticTransmissionShafts.json)", "assembly": "ChPowertrainAssembly"},
        "tires": {"api": "ReadTireJSON", "json": "hmmwv/tire/HMMWV_Pac02Tire.json", "count": 4},
        "terrain": {"api": "RigidTerrain", "json": "terrain/RigidPlane.json"},
        "validation": {"equations": ["max_speed=max(|GetSpeed()|)", "component_json_len=len(ExportComponentList())"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono demo that builds an HMMWV from JSON specs and prints a no-vis component/export check?"
    precise = "Write a PyChrono JSON-assembly vehicle demo using WheeledVehicle from hmmwv/vehicle/HMMWV_Vehicle.json, ReadEngineJSON for HMMWV_EngineShafts.json, ReadTransmissionJSON for HMMWV_AutomaticTransmissionShafts.json, ChPowertrainAssembly, ReadTireJSON for HMMWV_Pac02Tire.json on all four wheels, RigidTerrain from terrain/RigidPlane.json, deterministic throttle 0.25 steering 0.04 braking 0, dt=0.002, and no-vis diagnostics for tire count, component-list JSON length/count, pose, speed, max speed, and the JSON file names."
    prefix = "pychrono_manual_gold_v2_000068"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this JSON vehicle graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as JSON-based vehicle assembly",
            "Translate ReadEngineJSON, ReadTransmissionJSON, and ReadTireJSON into the setup request",
            "Mention ExportComponentList as a validation artifact",
            "Use deterministic DriverInputs for no-vis",
            "Ask for tire count, component JSON length, pose, and speed diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this JSON vehicle graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve all HMMWV vehicle, engine, transmission, tire, and terrain JSON paths",
            "Create ChPowertrainAssembly from JSON engine and transmission",
            "Initialize one JSON tire per wheel",
            "Export the component list before stepping",
            "Validate tire count, component JSON length/count, pose, speed, and input values",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for assembling a wheeled vehicle from JSON files.", think(
            "Use veh.WheeledVehicle for the vehicle JSON",
            "Use ReadEngineJSON and ReadTransmissionJSON for powertrain",
            "Use ReadTireJSON for each wheel",
            "Use RigidTerrain from JSON",
            "Export component list and report speed diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a JSON-built HMMWV with JSON powertrain, Pac02 tires on four wheels, RigidPlane terrain, and component-list diagnostics.", think(
            "Map vehicle JSON to WheeledVehicle",
            "Map engine/transmission JSON to ChPowertrainAssembly",
            "Map tire JSON to ReadTireJSON for all wheels",
            "Map terrain JSON to RigidTerrain",
            "Expose component JSON length/count, tire count, speed, and pose",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Set the vehicle data path and load HMMWV vehicle JSON",
            "Read engine and transmission JSON and create ChPowertrainAssembly",
            "Read tire JSON and initialize one tire per wheel",
            "Create JSON RigidTerrain and export component list",
            "Drive with deterministic DriverInputs in no-vis mode",
            "Synchronize and advance vehicle and terrain together",
            "Print tire count, component JSON metrics, pose, speed, max speed, inputs, and JSON file names",
            "Keep exact JSON paths, tire count, component export, driver inputs, and timestep" if strength == "precise" else "Choose stable defaults that preserve JSON vehicle assembly and validation",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe component-list metrics verify that the JSON vehicle assembly happened before dynamics are stepped.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My JSON vehicle example runs visually, but the training record does not prove the JSON specs were loaded. What should I add?", think(
        "Keep the JSON-based vehicle assembly mechanism",
        "Use current GetVehicleDataFile paths",
        "Initialize powertrain and tires from JSON explicitly",
        "Export the component list before stepping",
        "Print tire count and component-list diagnostics",
    ) + "\n\nTargeted repair:\n- Use `veh.GetVehicleDataFile(...)` for vehicle, engine, transmission, tire, and terrain JSON paths.\n- Call `ReadEngineJSON`, `ReadTransmissionJSON`, `ChPowertrainAssembly`, and `InitializePowertrain` explicitly.\n- Iterate over axles/wheels and call `ReadTireJSON` for every wheel.\n- Call `vehicle.ExportComponentList()` and print its length or parsed count.\n- Add no-vis pose, speed, max-speed, tire-count, and JSON filename diagnostics.", metadata))
    return rows


def main() -> int:
    groups = [
        ("vehicle_hmmwv_circle_steering_records.jsonl", circle_records()),
        ("vehicle_sedan_trailer_records.jsonl", sedan_trailer_records()),
        ("vehicle_scm_single_wheel_records.jsonl", scm_wheel_records()),
        ("vehicle_wheeled_json_records.jsonl", wheeled_json_records()),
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
