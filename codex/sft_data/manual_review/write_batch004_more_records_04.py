#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
HELPER_PATH = MANUAL_DIR / "write_batch004_more_records_02.py"

spec = importlib.util.spec_from_file_location("batch004_helpers", HELPER_PATH)
helpers = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(helpers)


def art_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "throttle", "steering", "max_abs_steering", "data_driver_entries", "motor_params", "contacts"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/art/art.py",
        "source_group": "vehicle",
        "domain": "vehicle_artcar_data_driver_motor",
        "api_tags": ["ARTcar", "ChDataDriver", "DataDriverEntry", "SetMaxMotorVoltageRatio", "SetStallTorque", "SetTireRollingResistance", "RigidTerrain", "ChContactMaterialNSC"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "MAX_MOTOR_VOLTAGE_RATIO": 0.16, "STALL_TORQUE": 0.3, "ROLLING_RESISTANCE": 0.06, "DRIVER_TIMES": [0.0, 0.1, 0.5]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "ARTcar motor settings with ChDataDriver schedule",
        "mechanism_summary": "an ARTcar uses NSC contact, TMeasy tires, explicit motor voltage ratio, stall torque, tire rolling resistance, and a three-entry ChDataDriver throttle/steering schedule.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed and reports data-driver inputs plus ARTcar motor constants."},
    }
    graph = {
        "vehicle": {"api": "ARTcar", "init": [0, 0, 0.5], "contact": "NSC", "tire": "TMEASY", "max_motor_voltage_ratio": 0.16, "stall_torque": 0.3, "rolling_resistance": 0.06},
        "driver": {"api": "ChDataDriver", "entries": [[0.0, 0.0, 0.0, 0.0], [0.1, 1.0, 0.0, 0.0], [0.5, 1.0, 0.7, 0.0]]},
        "terrain": {"api": "RigidTerrain", "patch": [100, 100], "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01},
        "validation": {"equations": ["driver inputs are interpolated from DataDriverEntry times", "max_abs_steering=max(|steering|)", "max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000077",
        code_file="vehicle_artcar_motor_driver_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a small PyChrono ARTcar demo that uses a data-driver schedule and prints the motor settings in headless mode?",
        precise_request="Write a PyChrono ARTcar demo with NSC contact, init pose (0,0,0.5), TMeasy tires, tire step 0.001, max motor voltage ratio 0.16, stall torque 0.3, tire rolling resistance 0.06, a 100x100 NSC rigid terrain patch with friction 0.9 and restitution 0.01, ChDataDriver entries at t=0,0.1,0.5 with throttle/steering/braking values (0,0,0), (1,0,0), and (1,0.7,0), and no-vis diagnostics for mass, pose, speed, max speed, min z, interpolated inputs, max steering, contacts, and motor constants.",
        api2nl_weak_steps=("Read the graph as an ARTcar motor/data-driver demo", "Preserve the motor voltage, stall torque, and rolling resistance settings", "Mention the ChDataDriver entries instead of a keyboard driver", "Ask for interpolated input and motion diagnostics", "Keep terrain and tire choices visible"),
        api2nl_precise_steps=("Preserve ARTcar initial pose and NSC terrain constants", "Map motor constants to their ARTcar setters", "Map the three DataDriverEntry rows exactly", "Validate max_speed, min_z, contacts, and interpolated inputs", "Report motor constants in the no-vis output"),
        nl2api_weak_prompt="I need the PyChrono API graph for an ARTcar with motor tuning and a ChDataDriver schedule.",
        nl2api_precise_prompt="Give me the API graph for ARTcar with max motor voltage ratio 0.16, stall torque 0.3, rolling resistance 0.06, and three ChDataDriver entries.",
        nl2api_weak_steps=("Use veh.ARTcar as the vehicle model", "Configure ARTcar motor and rolling-resistance setters", "Represent the schedule as ChDataDriver entries", "Create an NSC terrain patch", "Expose motor constants, inputs, speed, pose, and contacts"),
        nl2api_precise_steps=("Map SetMaxMotorVoltageRatio, SetStallTorque, and SetTireRollingResistance", "Map DataDriverEntry rows to a vector_Entry", "Map terrain and TMeasy tires", "Track max_abs_steering and max_speed", "Expose data_driver_entries and motor constants"),
        nl2code_common_steps=("Initialize ARTcar with NSC contact and TMeasy tires", "Apply motor voltage, stall torque, and rolling-resistance settings before Initialize", "Build a ChDataDriver from three DataDriverEntry rows", "Create the 100x100 NSC rigid terrain", "Advance driver, terrain, and car together", "Print interpolated inputs, speed, min_z, contacts, and motor constants"),
        nl2code_weak_tail="Choose the source data-driver schedule so the short no-vis run proves interpolation is active",
        nl2code_precise_tail="Keep exact ARTcar motor constants, schedule rows, terrain, tire, and timestep settings",
        code_explanation="This generated example preserves the ARTcar-specific motor and data-driver setup instead of turning it into a generic fixed-input vehicle.",
        repair_prompt="My ARTcar example runs, but it lost the motor tuning and data-driver schedule. What should I fix?",
        repair_steps=("Keep veh.ARTcar and its motor setters", "Use ChDataDriver with DataDriverEntry rows", "Report interpolated inputs in no-vis", "Print motor constants as diagnostics", "Keep deterministic validation without keyboard input"),
        repair_text="Targeted repair:\n- Call `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, and `SetTireRollingResistance(0.06)` before initialization.\n- Build `veh.vector_Entry([...DataDriverEntry...])` and pass it to `veh.ChDataDriver`.\n- Print the interpolated throttle/steering/braking values plus `data_driver_entries=3`.\n- Keep no-vis pose, speed, and contact diagnostics.",
    )


def feda_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "engine", "transmission", "tire", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/feda/demo_VEH_FEDA.py",
        "source_group": "vehicle",
        "domain": "vehicle_feda_simple_map_powertrain",
        "api_tags": ["FEDA", "SetEngineType", "SetTransmissionType", "TireModelType_PAC02", "RigidTerrain", "ChContactMaterialSMC", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "CONTACT": "SMC", "ENGINE": "SIMPLE_MAP", "TRANSMISSION": "AUTOMATIC_SIMPLE_MAP", "TIRE": "PAC02"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "FEDA vehicle with SimpleMap powertrain and PAC02 tires",
        "mechanism_summary": "a FED-alpha vehicle uses the FEDA wrapper, SimpleMap engine/transmission, PAC02 tires, SMC terrain, and deterministic inputs for no-vis validation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; FEDA initialization prints expected suspension/damper and older PAC02 file messages."},
    }
    graph = {
        "vehicle": {"api": "FEDA", "init": [0, 0, 0.5], "contact": "SMC", "chassis_collision": "NONE", "engine": "SIMPLE_MAP", "transmission": "AUTOMATIC_SIMPLE_MAP", "tire": "PAC02"},
        "terrain": {"api": "RigidTerrain", "patch": [100, 100], "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0},
        "driver": {"api": "DriverInputs", "throttle": 0.24, "steering": 0.035, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "min_z=min(vehicle.GetPos().z)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000078",
        code_file="vehicle_feda_simplemap_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono FED-alpha demo with SimpleMap powertrain and a no-vis sanity check?",
        precise_request="Write a PyChrono FEDA demo with SMC contact, no chassis collision, init pose (0,0,0.5), SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, tire step 0.001, a 100x100 SMC rigid terrain patch with friction 0.9, restitution 0.01, Young modulus 2e7, fixed throttle 0.24 steering 0.035 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, contacts, max contacts, engine, transmission, tire, and inputs.",
        api2nl_weak_steps=("Read the graph as a FEDA SimpleMap powertrain demo", "Preserve FEDA rather than replacing it with HMMWV", "Mention PAC02 tires and SMC terrain", "Use deterministic no-vis inputs", "Ask for pose, speed, contact, and subsystem labels"),
        api2nl_precise_steps=("Preserve engine and transmission model choices", "Map PAC02 tires and SMC terrain constants", "Map fixed driver inputs", "Validate max_speed, min_z, and contacts", "Report engine/transmission/tire labels"),
        nl2api_weak_prompt="I need the API graph for a FEDA vehicle with SimpleMap powertrain and headless diagnostics.",
        nl2api_precise_prompt="Give me the API graph for FEDA with SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, and SMC terrain.",
        nl2api_weak_steps=("Use veh.FEDA as the model wrapper", "Set SimpleMap engine and transmission types", "Set PAC02 tires", "Create an SMC terrain patch", "Expose speed, height, contact, and subsystem diagnostics"),
        nl2api_precise_steps=("Map SetEngineType and SetTransmissionType to SimpleMap choices", "Map PAC02 tire model and tire step", "Map terrain material constants", "Map fixed DriverInputs", "Expose labels and motion diagnostics"),
        nl2code_common_steps=("Initialize FEDA with SMC contact and SimpleMap powertrain", "Configure PAC02 tires and visual modes", "Create the SMC rigid terrain patch", "Drive with fixed DriverInputs", "Synchronize terrain and FEDA before advancing", "Print mass, pose, speed, min_z, contacts, and powertrain/tire labels"),
        nl2code_weak_tail="Choose stable fixed inputs so the FED-alpha setup can be validated without Irrlicht",
        nl2code_precise_tail="Keep exact FEDA powertrain, PAC02 tire, terrain, input, and timestep values",
        code_explanation="The generated code keeps the FEDA-specific SimpleMap powertrain and PAC02 tire setup from the source while adding a no-vis validator path.",
        repair_prompt="My FEDA training example turned into a generic vehicle and does not mention the SimpleMap powertrain. What should I repair?",
        repair_steps=("Keep veh.FEDA as the wrapper", "Set SimpleMap engine and automatic SimpleMap transmission", "Use PAC02 tires", "Add no-vis fixed inputs", "Print subsystem labels and motion diagnostics"),
        repair_text="Targeted repair:\n- Use `veh.FEDA()`.\n- Call `SetEngineType(veh.EngineModelType_SIMPLE_MAP)` and `SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)`.\n- Keep `SetTireType(veh.TireModelType_PAC02)`.\n- In no-vis output, print engine, transmission, tire, mass, pose, speed, and contact diagnostics.",
    )


def yup_records() -> list[dict]:
    diagnostics = ["model", "world_frame", "vertical_axis", "pos", "speed", "max_speed", "min_y", "contacts", "terrain_frame", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/hmmwv/hmmwv9_yup.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_reduced_yup_world_frame",
        "api_tags": ["ChWorldFrame.SetYUP", "HMMWV_Reduced", "QuatFromAngleY", "RigidTerrain", "QuatFromAngleX", "CameraVerticalDir_Y", "DriverInputs"],
        "constants": {"STEP": 0.003, "INIT": [0, 1, 10], "WORLD_FRAME": "YUP", "TERRAIN_ROTATION": "-pi/2 about X", "TIRE": "TMEASY"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV_Reduced in a Y-up world frame",
        "mechanism_summary": "a reduced HMMWV runs in a non-ISO Y-up world frame with terrain rotated by -pi/2 about X and visual camera vertical set to Y.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with Y-up vertical-axis diagnostics."},
    }
    graph = {
        "world": {"api": "veh.ChWorldFrame.SetYUP", "vertical_axis": "Y"},
        "vehicle": {"api": "HMMWV_Reduced", "init": [0, 1, 10], "orientation": "QuatFromAngleY(0)", "contact": "NSC", "engine": "SIMPLE", "transmission": "AUTOMATIC_SIMPLE_MAP", "drive": "AWD", "tire": "TMEASY"},
        "terrain": {"api": "RigidTerrain", "frame": "ChCoordsysd(VNULL, QuatFromAngleX(-pi/2))", "patch": [200, 100], "friction": 0.9},
        "driver": {"api": "DriverInputs", "throttle": 0.20, "steering": 0.03, "braking": 0.0},
        "validation": {"equations": ["min_y tracks vertical drop in Y-up frame", "max_speed=max(|vehicle.GetSpeed()|)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000079",
        code_file="vehicle_hmmwv_yup_frame_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono HMMWV demo that runs in a Y-up world frame and proves the vertical axis in no-vis output?",
        precise_request="Write a PyChrono HMMWV_Reduced demo using veh.ChWorldFrame.SetYUP(), init position (0,1,10), orientation QuatFromAngleY(0), NSC contact, simple engine, automatic SimpleMap transmission, AWD, TMeasy tires, tire step 0.001, a RigidTerrain patch sized 200x100 whose frame is rotated by QuatFromAngleX(-pi/2), fixed throttle 0.20 steering 0.03 braking 0, dt=0.003, Y-up camera vertical in visual mode, and no-vis diagnostics for world frame, vertical axis, pose, speed, max speed, min_y, contacts, terrain frame, subsystem labels, and inputs.",
        api2nl_weak_steps=("Read the graph as a non-ISO world-frame vehicle demo", "Preserve ChWorldFrame.SetYUP and Y vertical-axis behavior", "Mention terrain rotation by -pi/2 about X", "Use deterministic no-vis inputs", "Ask for min_y instead of min_z because Y is vertical"),
        api2nl_precise_steps=("Preserve HMMWV_Reduced, initial pose, and QuatFromAngleY orientation", "Map world frame to SetYUP", "Map terrain frame to QuatFromAngleX(-pi/2)", "Validate vertical motion with min_y", "Keep visual camera vertical set to Y"),
        nl2api_weak_prompt="I need the API graph for a HMMWV running in a Y-up Chrono::Vehicle world frame.",
        nl2api_precise_prompt="Give me the API graph for HMMWV_Reduced with ChWorldFrame.SetYUP, a terrain patch rotated -pi/2 about X, and Y-axis vertical diagnostics.",
        nl2api_weak_steps=("Set the Chrono vehicle world frame to Y-up", "Use HMMWV_Reduced for the vehicle", "Rotate the terrain patch into the Y-up frame", "Use fixed DriverInputs", "Expose min_y, pose, speed, and frame labels"),
        nl2api_precise_steps=("Map SetYUP and CameraVerticalDir_Y", "Map InitPosition to QuatFromAngleY", "Map terrain to ChCoordsysd(VNULL, QuatFromAngleX(-pi/2))", "Map fixed inputs", "Validate min_y, contacts, and subsystem labels"),
        nl2code_common_steps=("Call veh.ChWorldFrame.SetYUP before creating the vehicle", "Initialize HMMWV_Reduced with simple powertrain and AWD", "Create the rotated NSC terrain patch", "Use DriverInputs for no-vis", "Use CameraVerticalDir_Y in visual mode", "Print world_frame, vertical_axis, pose, speed, min_y, terrain_frame, contacts, and inputs"),
        nl2code_weak_tail="Choose diagnostics that make the Y-up convention explicit",
        nl2code_precise_tail="Keep exact world-frame, terrain-frame, vehicle, input, tire, and timestep settings",
        code_explanation="The no-vis diagnostic uses `min_y`, not `min_z`, because this demo's main training signal is the Y-up world frame.",
        repair_prompt="My Y-up HMMWV example still validates height with z and the terrain looks wrong. What should I fix?",
        repair_steps=("Call ChWorldFrame.SetYUP before building the vehicle", "Rotate the terrain patch by -pi/2 about X", "Use QuatFromAngleY for vehicle yaw", "Set camera vertical to Y in visual mode", "Validate vertical motion with min_y"),
        repair_text="Targeted repair:\n- Call `veh.ChWorldFrame.SetYUP()` before vehicle construction.\n- Initialize yaw with `chrono.QuatFromAngleY(...)` in the Y-up frame.\n- Create terrain with `chrono.ChCoordsysd(chrono.VNULL, chrono.QuatFromAngleX(-pi/2))`.\n- Use `vis.SetCameraVertical(chrono.CameraVerticalDir_Y)` in visual mode.\n- In no-vis diagnostics, report `vertical_axis=Y` and `min_y`, not `min_z`.",
    )


def scm_hill_records() -> list[dict]:
    diagnostics = ["model", "terrain", "heightmap", "texture", "pos", "speed", "max_speed", "min_z", "sinkage_proxy", "contacts", "moving_patch_enabled", "soil", "grid", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/terrains/scm_hill.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_scm_heightmap_hill",
        "api_tags": ["HMMWV_Full", "SCMTerrain", "SetSoilParameters", "SetPlotType", "Initialize", "SetTexture", "TireModelType_RIGID", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [-15, 0, 1.2], "HEIGHTMAP": "bump64.bmp", "TEXTURE": "dirt.jpg", "GRID": [40, 40, -1, 1, 0.02]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV on SCM height-map hill terrain",
        "mechanism_summary": "a HMMWV_Full with rigid tires runs over SCMTerrain initialized from bump64.bmp, using Bekker soil parameters, sinkage plotting, dirt texture, and guarded moving-patch support.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with height-map terrain diagnostics and guarded AddMovingPatch."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "init": [-15, 0, 1.2], "contact": "SMC", "chassis_collision": "NONE", "tire": "RIGID"},
        "terrain": {"api": "SCMTerrain", "heightmap": "terrain/height_maps/bump64.bmp", "texture": "terrain/textures/dirt.jpg", "soil": {"Kphi": 2.0e6, "Kc": 0, "n": 1.1, "cohesion": 0, "friction_angle": 30, "shear": 0.01, "K": 2.0e8, "R": 3.0e4}, "grid": [40, 40, -1, 1, 0.02], "plot": "PLOT_SINKAGE", "moving_patch_requested": True},
        "driver": {"api": "DriverInputs", "throttle": 0.18, "steering": 0.02, "braking": 0.0},
        "validation": {"equations": ["sinkage_proxy=max(0,1.2-z)", "max_speed=max(|vehicle.GetSpeed()|)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000080",
        code_file="vehicle_hmmwv_scm_hill_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono HMMWV demo on a deformable SCM hill loaded from a height map, with a no-vis sinkage check?",
        precise_request="Write a PyChrono HMMWV_Full demo initialized at (-15,0,1.2) with SMC contact, no chassis collision, rigid tires, tire step 0.001, SCMTerrain soil parameters Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction angle 30 deg, shear=0.01, K=2e8, R=3e4, sinkage plot mode, height map terrain/height_maps/bump64.bmp initialized as 40x40 with height range -1 to 1 and spacing 0.02, dirt texture, guarded moving patch, fixed throttle 0.18 steering 0.02 braking 0, and no-vis diagnostics for heightmap, texture, pose, speed, max speed, min z, sinkage proxy, contacts, moving_patch_enabled, soil constants, grid, and inputs.",
        api2nl_weak_steps=("Read the graph as a height-map SCM terrain demo", "Preserve rigid tires and Bekker soil parameters", "Mention bump64 height map and dirt texture", "Request sinkage-style no-vis diagnostics", "Guard moving patch support in current bindings"),
        api2nl_precise_steps=("Preserve HMMWV initial pose and rigid tire setting", "Map SCMTerrain.Initialize to the bump64 height-map overload", "Map SetSoilParameters and SetPlotType exactly", "Use sinkage_proxy=max(0,initial_z-current_z)", "Expose moving_patch_enabled and grid parameters"),
        nl2api_weak_prompt="I need the PyChrono API graph for a HMMWV on SCM deformable hill terrain from a height map.",
        nl2api_precise_prompt="Give me the API graph for HMMWV_Full on SCMTerrain initialized from bump64.bmp with Bekker soil parameters, sinkage plotting, and dirt texture.",
        nl2api_weak_steps=("Use HMMWV_Full with rigid tires", "Use SCMTerrain height-map initialization", "Represent soil constants and plot mode", "Use fixed DriverInputs", "Expose heightmap, grid, sinkage, and moving-patch diagnostics"),
        nl2api_precise_steps=("Map Initialize(heightmap,40,40,-1,1,0.02)", "Map SetTexture to dirt.jpg", "Map SetSoilParameters constants", "Guard AddMovingPatch", "Validate sinkage_proxy, min_z, speed, and contact counts"),
        nl2code_common_steps=("Initialize HMMWV_Full with rigid tires and SMC contact", "Create SCMTerrain with Bekker/Mohr/Janosi constants", "Guard AddMovingPatch for Python binding compatibility", "Initialize terrain from bump64.bmp and set dirt texture", "Drive with fixed DriverInputs", "Print heightmap, texture, sinkage proxy, grid, soil constants, moving_patch_enabled, pose, speed, and contacts"),
        nl2code_weak_tail="Choose short-run diagnostics that prove the height-map SCM terrain loaded",
        nl2code_precise_tail="Keep exact heightmap, soil constants, grid, texture, tire, input, and timestep settings",
        code_explanation="The generated code keeps the source demo's SCM height-map terrain, and it makes the moving-patch binding fallback explicit in no-vis output.",
        repair_prompt="My SCM hill demo fails when AddMovingPatch is missing or it does not prove the height map loaded. What should I repair?",
        repair_steps=("Keep SCMTerrain and the height-map Initialize overload", "Guard AddMovingPatch with hasattr", "Keep SetSoilParameters and SetTexture", "Print heightmap and grid values", "Validate sinkage proxy and moving_patch_enabled"),
        repair_text="Targeted repair:\n- Do not replace the SCM hill with `RigidTerrain`; keep `veh.SCMTerrain`.\n- Use `terrain.Initialize(veh.GetVehicleDataFile('terrain/height_maps/bump64.bmp'), 40, 40, -1, 1, 0.02)`.\n- Guard `terrain.AddMovingPatch(...)` with `hasattr` and print `moving_patch_enabled`.\n- Print `heightmap=bump64.bmp`, `texture=dirt.jpg`, soil constants, grid values, `sinkage_proxy`, and `min_z`.",
    )


def main() -> int:
    groups = [
        ("vehicle_artcar_motor_driver_records.jsonl", art_records()),
        ("vehicle_feda_simplemap_records.jsonl", feda_records()),
        ("vehicle_hmmwv_yup_frame_records.jsonl", yup_records()),
        ("vehicle_hmmwv_scm_hill_records.jsonl", scm_hill_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        helpers.write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    helpers.append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
