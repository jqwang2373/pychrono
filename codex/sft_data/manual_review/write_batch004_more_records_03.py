#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
HELPER_PATH = MANUAL_DIR / "write_batch004_more_records_02.py"

spec = importlib.util.spec_from_file_location("batch004_helpers", HELPER_PATH)
helpers = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(helpers)


def uazbus_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "kingpin_deg", "max_kingpin_deg", "spring_rest", "shock_rest", "contacts", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/uazbus/uazbus.py",
        "source_group": "vehicle",
        "domain": "vehicle_uazbus_leafspring_kingpin",
        "api_tags": ["UAZBUS", "CastToChToeBarLeafspringAxle", "CastToChLeafspringAxle", "RigidTerrain", "ChContactMaterialNSC", "TireModelType_PAC02", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.4], "CONTACT": "NSC", "TIRE": "PAC02", "KINGPIN_LIMIT_DEG": 27},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "UAZBUS leafspring suspension and kingpin angle diagnostics",
        "mechanism_summary": "a UAZBUS uses PAC02 tires and NSC terrain, casts front and rear suspensions to leafspring axle types, and reports kingpin angles plus front/rear spring and shock rest lengths.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with PAC02 tire warnings from older data files and leafspring/kingpin diagnostics."},
    }
    graph = {
        "vehicle": {"api": "UAZBUS", "init": [0, 0, 0.4], "contact": "NSC", "tire": "PAC02", "initial_forward_velocity": 0.0},
        "suspension": {"front_cast": "CastToChToeBarLeafspringAxle", "rear_cast": "CastToChLeafspringAxle", "diagnostics": ["kingpin left/right", "spring rest length", "shock rest length"], "kingpin_limit_deg": 27},
        "terrain": {"api": "RigidTerrain", "patch": [200, 200], "material": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01},
        "driver": {"api": "DriverInputs", "throttle": 0.25, "steering": 0.05, "braking": 0.0},
        "validation": {"equations": ["kingpin_deg=angle_rad*180/pi", "max_kingpin_deg=max(|left|,|right|)", "max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000073",
        code_file="vehicle_uazbus_leafspring_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono UAZ bus demo that reports the leafspring suspension and kingpin angles in headless mode?",
        precise_request="Write a PyChrono UAZBUS demo with NSC contact, init pose (0,0,0.4), PAC02 tires, tire step 0.001, zero initial forward velocity, a 200x200 NSC rigid terrain patch with friction 0.9 and restitution 0.01, fixed throttle 0.25 steering 0.05 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, front left/right kingpin angles in degrees, max kingpin angle, front/rear leafspring rest lengths, front/rear shock rest lengths, contacts, max contacts, and inputs.",
        api2nl_weak_steps=("Read the graph as a UAZBUS suspension-diagnostic demo", "Keep PAC02 tires and NSC terrain", "Mention front ToeBar leafspring and rear leafspring axle casts", "Ask for kingpin angle and spring/shock rest-length checks", "Use fixed DriverInputs for no-vis validation"),
        api2nl_precise_steps=("Preserve UAZBUS initialization, PAC02 tire choice, and terrain constants", "Map front and rear suspension casts to leafspring diagnostics", "Convert kingpin angles from radians to degrees", "Validate against max kingpin angle and pose/speed/contact checks", "Keep deterministic throttle, steering, and braking"),
        nl2api_weak_prompt="I need the PyChrono object graph for a UAZBUS demo that checks leafspring suspension and kingpin angles.",
        nl2api_precise_prompt="Give me the API graph for UAZBUS with PAC02 tires, front ToeBar leafspring kingpin diagnostics, rear leafspring rest lengths, and fixed driver inputs.",
        nl2api_weak_steps=("Use veh.UAZBUS rather than a generic bus", "Cast front and rear suspensions to the leafspring axle APIs", "Create an NSC rigid terrain patch", "Use fixed DriverInputs", "Expose kingpin, rest-length, pose, speed, and contact diagnostics"),
        nl2api_precise_steps=("Map tire model to TireModelType_PAC02", "Map front suspension to CastToChToeBarLeafspringAxle", "Map rear suspension to CastToChLeafspringAxle", "Map max kingpin angle to max(abs(left),abs(right))", "Expose rest lengths, contacts, and deterministic inputs"),
        nl2code_common_steps=("Set vehicle data path and initialize UAZBUS", "Configure NSC contact, PAC02 tires, and fixed inputs", "Cast the front and rear suspension subsystems to leafspring axle types", "Create the 200x200 rigid terrain patch", "Advance terrain and vehicle together", "Print kingpin angles, max kingpin, spring/shock rest lengths, pose, speed, and contacts"),
        nl2code_weak_tail="Choose stable fixed inputs that exercise steering enough to update kingpin diagnostics",
        nl2code_precise_tail="Keep the exact UAZBUS tire, suspension casts, terrain, input, and timestep settings",
        code_explanation="The no-vis output preserves the UAZBUS-specific suspension inspection from the source, including kingpin and leafspring diagnostics.",
        repair_prompt="My UAZBUS record only shows the bus moving and loses the suspension checks from the original demo. What should I fix?",
        repair_steps=("Keep the UAZBUS wrapper and PAC02 tire setup", "Cast the front suspension to ChToeBarLeafspringAxle", "Cast the rear suspension to ChLeafspringAxle", "Report kingpin angles and rest lengths", "Use fixed no-vis inputs so validation does not need the keyboard"),
        repair_text="Targeted repair:\n- Use `veh.UAZBUS()` and keep `SetTireType(veh.TireModelType_PAC02)`.\n- Call `CastToChToeBarLeafspringAxle(...)` for the front axle and `CastToChLeafspringAxle(...)` for the rear axle.\n- Print left/right kingpin angles in degrees plus `max_kingpin_deg`.\n- Print front/rear spring and shock rest lengths.\n- Keep a deterministic `--no-vis` path with pose, speed, and contact diagnostics.",
    )


def man10t_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "max_contacts", "driveline_8wd", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/man10t/demo_VEH_MAN_10t.py",
        "source_group": "vehicle",
        "domain": "vehicle_man10t_8wd_truck",
        "api_tags": ["MAN_10t", "SetDriveline8WD", "RigidTerrain", "ChContactMaterialSMC", "TireModelType_TMEASY", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.7], "CONTACT": "SMC", "TIRE": "TMEASY", "DRIVELINE_8WD": True},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "MAN 10t 8WD truck on SMC terrain",
        "mechanism_summary": "a MAN_10t heavy truck is configured with 8-wheel drive, TMeasy tires, SMC contact, and a 200x200 terrain patch, with no-vis diagnostics for mass, speed, height, contacts, and input commands.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with 8WD truck labels and deterministic driver inputs."},
    }
    graph = {
        "vehicle": {"api": "MAN_10t", "init": [0, 0, 0.7], "contact": "SMC", "chassis_collision": "NONE", "tire": "TMEASY", "driveline_8wd": True},
        "terrain": {"api": "RigidTerrain", "patch": [200, 200], "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0},
        "driver": {"api": "DriverInputs", "throttle": 0.22, "steering": 0.04, "braking": 0.0},
        "validation": {"equations": ["max_speed=max(|vehicle.GetSpeed()|)", "min_z=min(vehicle.GetPos().z)", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000074",
        code_file="vehicle_man10t_8wd_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you build a PyChrono MAN 10t truck demo with 8WD enabled and a quick no-vis motion check?",
        precise_request="Write a PyChrono MAN_10t demo initialized at (0,0,0.7) with SMC contact, no chassis collision, TMeasy tires, tire step 0.001, SetDriveline8WD(True), a 200x200 SMC rigid terrain patch with friction 0.9, restitution 0.01, Young modulus 2e7, fixed throttle 0.22 steering 0.04 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, contacts, max contacts, 8WD status, terrain, and inputs.",
        api2nl_weak_steps=("Read the graph as a heavy MAN 10t truck demo", "Preserve the SetDriveline8WD(True) mechanism", "Mention SMC terrain and TMeasy tires", "Use deterministic inputs for headless validation", "Ask for mass, pose, speed, height, and contact diagnostics"),
        api2nl_precise_steps=("Preserve MAN_10t, initial pose, SMC material, and tire settings", "Keep the 8WD driveline flag explicit", "Map terrain constants to ChContactMaterialSMC", "Map fixed driver inputs", "Validate max_speed, min_z, and contact counts"),
        nl2api_weak_prompt="I need the PyChrono API graph for a MAN 10t truck with 8-wheel drive and headless checks.",
        nl2api_precise_prompt="Give me the API graph for MAN_10t with SetDriveline8WD(True), SMC terrain, TMeasy tires, and fixed driver inputs.",
        nl2api_weak_steps=("Use veh.MAN_10t as the vehicle wrapper", "Enable 8WD explicitly", "Create an SMC rigid terrain patch", "Use fixed DriverInputs", "Expose mass, pose, speed, height, and contacts"),
        nl2api_precise_steps=("Map `SetDriveline8WD(True)` to the vehicle node", "Map contact to ChContactMethod_SMC and ChContactMaterialSMC", "Map terrain size and material constants", "Map fixed throttle, steering, and braking", "Expose max_speed, min_z, contacts, and max_contacts"),
        nl2code_common_steps=("Set the vehicle data path and initialize MAN_10t", "Enable 8WD before initialization", "Configure SMC terrain and TMeasy tires", "Drive with fixed DriverInputs", "Synchronize terrain and truck before advancing", "Print mass, pose, speed, min_z, contacts, and the 8WD label"),
        nl2code_weak_tail="Choose short-run fixed inputs that keep the heavy truck stable in no-vis",
        nl2code_precise_tail="Keep the exact MAN_10t 8WD, SMC material, terrain, input, and timestep parameters",
        code_explanation="The generated code keeps the heavy-truck 8WD setup from the source and avoids an interactive-only validation path.",
        repair_prompt="My MAN 10t example looks like a normal wheeled vehicle and does not prove the 8WD option was set. How should I repair it?",
        repair_steps=("Keep the MAN_10t wrapper", "Call SetDriveline8WD(True) before Initialize", "Use deterministic no-vis inputs", "Print the 8WD label and vehicle mass", "Validate pose, speed, min_z, and contact counts"),
        repair_text="Targeted repair:\n- Use `veh.MAN_10t()` and call `truck.SetDriveline8WD(True)` before `truck.Initialize()`.\n- Keep SMC contact and TMeasy tires.\n- Add a fixed-input `--no-vis` run and print `driveline_8wd=True`.\n- Include mass, pose, speed, min_z, `contacts`, and `max_contacts` in the diagnostics.",
    )


def m113_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "min_z", "contacts", "max_contacts", "track_shoe", "driveline", "engine", "transmission", "brake", "solver", "driver_inputs"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/m113/m113.py",
        "source_group": "vehicle",
        "domain": "vehicle_m113_tracked_single_pin",
        "api_tags": ["M113", "TrackShoeType_SINGLE_PIN", "DrivelineTypeTV_BDS", "ChTrackedVehicleVisualSystemIrrlicht", "RigidTerrain", "ChContactMaterialSMC", "ChSolver.Type_BARZILAIBORWEIN", "DriverInputs"],
        "constants": {"STEP": 0.0005, "INIT": [0, 0, 1.1], "CONTACT": "SMC", "TRACK_SHOE": "SINGLE_PIN", "DRIVELINE": "BDS"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "M113 tracked vehicle with single-pin shoes",
        "mechanism_summary": "an M113 tracked vehicle uses single-pin shoes, BDS driveline, shafts engine/transmission, simple brakes, SMC terrain, and the Barzilai-Borwein solver; no-vis diagnostics emphasize track contact count and drivetrain labels.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with active tracked-vehicle contact counts."},
    }
    graph = {
        "vehicle": {"api": "M113", "init": [0, 0, 1.1], "contact": "SMC", "track_shoe": "SINGLE_PIN", "driveline": "BDS", "engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "brake": "SIMPLE"},
        "terrain": {"api": "RigidTerrain", "patch": [100, 100], "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0},
        "solver": {"api": "ChSolver.Type_BARZILAIBORWEIN"},
        "driver": {"api": "DriverInputs", "throttle": 0.18, "steering": 0.06, "braking": 0.0},
        "validation": {"equations": ["max_contacts=max(system.GetNumContacts())", "max_speed=max(|vehicle.GetSpeed()|)", "min_z=min(vehicle.GetPos().z)"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000075",
        code_file="vehicle_m113_tracked_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono M113 tracked-vehicle demo that runs headless and reports track contact activity?",
        precise_request="Write a PyChrono M113 tracked vehicle demo with SMC contact, init pose (0,0,1.1), single-pin track shoes, BDS tracked driveline, shafts engine, automatic shafts transmission, simple brakes, Barzilai-Borwein solver, a 100x100 SMC rigid terrain patch with friction 0.9, restitution 0.01, Young modulus 2e7, dt=0.0005, fixed throttle 0.18 steering 0.06 braking 0, and no-vis diagnostics for mass, pose, speed, max speed, min z, contacts, max contacts, solver, track shoe, driveline, powertrain, brake, and inputs.",
        api2nl_weak_steps=("Read the graph as a tracked M113 simulation", "Preserve track shoe, tracked driveline, powertrain, and brake choices", "Mention SMC terrain and the Barzilai-Borwein solver", "Use deterministic inputs instead of the interactive driver", "Ask for contact counts because track shoes should generate many contacts"),
        api2nl_precise_steps=("Preserve M113 initial pose and all tracked subsystem choices", "Map the terrain to an SMC rigid patch", "Map solver to ChSolver.Type_BARZILAIBORWEIN", "Use fixed throttle, steering, and braking", "Validate max_contacts, max_speed, min_z, and subsystem labels"),
        nl2api_weak_prompt="I need a PyChrono API graph for an M113 tracked vehicle with headless contact diagnostics.",
        nl2api_precise_prompt="Give me the API graph for M113 with SINGLE_PIN shoes, BDS driveline, shafts powertrain, simple brakes, SMC terrain, and a Barzilai-Borwein solver.",
        nl2api_weak_steps=("Use veh.M113 as the tracked vehicle wrapper", "Set the track shoe and tracked driveline APIs", "Create an SMC rigid terrain patch", "Set the solver to Barzilai-Borwein", "Expose track-contact and pose/speed diagnostics"),
        nl2api_precise_steps=("Map TrackShoeType_SINGLE_PIN and DrivelineTypeTV_BDS", "Map engine/transmission/brake choices to wrapper setters", "Map terrain material and solver settings", "Map fixed DriverInputs", "Expose contacts, max_contacts, speed, min_z, and subsystem labels"),
        nl2code_common_steps=("Initialize M113 with single-pin shoes and BDS driveline", "Configure shafts engine, shafts automatic transmission, and simple brakes", "Create SMC rigid terrain and set the Barzilai-Borwein solver", "Use fixed DriverInputs for no-vis", "Advance terrain and tracked vehicle together", "Print contact counts plus track, driveline, powertrain, brake, solver, pose, and speed diagnostics"),
        nl2code_weak_tail="Choose a short stable run where track-shoe contact counts are visible",
        nl2code_precise_tail="Keep the exact tracked subsystem, terrain, solver, input, and timestep settings",
        code_explanation="The no-vis output includes high track contact counts, which is the useful signal for a tracked vehicle rather than a generic wheeled chassis.",
        repair_prompt="My generated M113 demo uses a wheeled vehicle visual system and no tracked contact diagnostics. What should I repair?",
        repair_steps=("Use the M113 tracked vehicle wrapper", "Set track shoe and tracked driveline types", "Use ChTrackedVehicleVisualSystemIrrlicht for visual mode", "Set the solver used by the source", "Validate with contact counts and tracked subsystem labels"),
        repair_text="Targeted repair:\n- Use `veh.M113()` and set `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine/transmission, and simple brakes.\n- Use `ChTrackedVehicleVisualSystemIrrlicht` for visual mode, not the wheeled visual system.\n- Set `system.SetSolverType(chrono.ChSolver.Type_BARZILAIBORWEIN)`.\n- In no-vis, print `contacts` and `max_contacts`; a tracked vehicle should not be validated only by chassis pose.",
    )


def soil_records() -> list[dict]:
    diagnostics = ["model", "terrain", "pos", "speed", "max_speed", "min_z", "sinkage_proxy", "throttle", "steering", "max_abs_steering", "soil", "grid", "moving_patch_enabled"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/hmmwv/hmmwv_defsoil.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_scm_deformable_soil",
        "api_tags": ["HMMWV_Full", "SCMTerrain", "SetSoilParameters", "SetPlotType", "ChDriver", "TireModelType_RIGID", "DriverInputs"],
        "constants": {"STEP": 0.002, "INIT": [-5, -2, 0.6], "GRID": [16.0, 8.0, 0.05], "SOIL": {"Kphi": 2000000.0, "Kc": 0, "n": 1.1, "cohesion": 0, "friction_angle": 30, "shear": 0.01, "K": 200000000.0, "R": 30000.0}},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "HMMWV over SCM deformable soil with delayed driver",
        "mechanism_summary": "a HMMWV_Full uses rigid tires over SCMTerrain with Bekker/Mohr/Janosi soil parameters, sinkage plotting, and a custom delayed throttle/steering driver; current bindings lack AddMovingPatch, so the curated code records that fallback.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after guarding unavailable SCMTerrain.AddMovingPatch in current Python bindings."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "init": [-5, -2, 0.6], "contact": "SMC", "engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "drive": "AWD", "tire": "RIGID"},
        "driver": {"api": "custom ChDriver", "delay": 0.5, "throttle": "0 before delay, ramp 3.5*(t-delay) until 0.2 s, then 0.7", "steering": "0 until effective time 2 s, then sinusoid"},
        "terrain": {"api": "SCMTerrain", "soil": {"Kphi": 2.0e6, "Kc": 0, "n": 1.1, "cohesion": 0, "friction_angle": 30, "shear": 0.01, "K": 2.0e8, "R": 3.0e4}, "grid": [16.0, 8.0, 0.05], "plot": "PLOT_SINKAGE", "moving_patch_requested": True},
        "validation": {"equations": ["sinkage_proxy=max(0,0.6-z)", "max_speed=max(|vehicle.GetSpeed()|)", "max_abs_steering=max(|steering|)"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000076",
        code_file="vehicle_hmmwv_deformable_soil_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono HMMWV deformable-soil demo with SCM terrain and a headless sinkage-style check?",
        precise_request="Write a PyChrono HMMWV_Full deformable-soil demo initialized at (-5,-2,0.6) with SMC contact, shafts engine, automatic shafts transmission, AWD, rigid tires, SCMTerrain soil parameters Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction angle 30 deg, shear=0.01, elastic stiffness K=2e8, damping R=3e4, grid 16x8 with spacing 0.05, PLOT_SINKAGE, a delayed custom driver with delay 0.5 s and throttle ramp, dt=0.002, and no-vis diagnostics for pose, speed, max speed, min z, sinkage proxy, throttle, steering, max steering, soil values, grid, and whether moving patch is available.",
        api2nl_weak_steps=("Read the graph as HMMWV over deformable SCM terrain", "Preserve rigid tires and Bekker/Mohr/Janosi soil parameters", "Mention the delayed custom driver", "Request sinkage-style and driver diagnostics", "Note that moving patch should be guarded in current Python bindings"),
        api2nl_precise_steps=("Preserve HMMWV, soil parameters, grid size, and plot mode", "Map the driver delay to throttle and steering commands", "Use sinkage_proxy=max(0,0.6-z) for no-vis validation", "Expose whether AddMovingPatch is available", "Validate speed, min_z, throttle, steering, and soil constants"),
        nl2api_weak_prompt="I need the PyChrono API graph for a HMMWV on SCM deformable soil with a delayed driver.",
        nl2api_precise_prompt="Give me the API graph for HMMWV_Full with rigid tires on SCMTerrain using Bekker soil parameters, sinkage plotting, and a delayed throttle/steering driver.",
        nl2api_weak_steps=("Use HMMWV_Full with rigid tires", "Use SCMTerrain rather than RigidTerrain", "Represent soil constants explicitly", "Represent the custom driver schedule", "Expose sinkage proxy, speed, min_z, and binding feature diagnostics"),
        nl2api_precise_steps=("Map SetSoilParameters arguments exactly", "Map terrain grid to Initialize(length,width,delta)", "Map SetPlotType to PLOT_SINKAGE", "Map delay-based driver commands", "Expose moving_patch_enabled, sinkage_proxy, max_speed, and max_abs_steering"),
        nl2code_common_steps=("Initialize HMMWV_Full with rigid tires and SMC contact", "Implement a small ChDriver subclass for delayed throttle and steering", "Create SCMTerrain with the source soil constants and sinkage plot mode", "Guard AddMovingPatch because some Python bindings omit it", "Advance driver, terrain, and vehicle together", "Print soil constants, grid, sinkage proxy, speed, min_z, throttle, steering, and moving_patch_enabled"),
        nl2code_weak_tail="Choose a short run that validates soil setup even before the delayed driver begins accelerating",
        nl2code_precise_tail="Keep exact soil parameters, grid spacing, driver delay, tire choice, and timestep",
        code_explanation="The code preserves the SCM deformable-soil mechanism and records the current binding limitation for moving patches instead of pretending the API always exists.",
        repair_prompt="My HMMWV deformable soil example fails because SCMTerrain.AddMovingPatch is missing in this Python build. How should I fix the training example?",
        repair_steps=("Keep SCMTerrain and the Bekker/Mohr/Janosi soil parameters", "Guard AddMovingPatch with hasattr", "Keep the delayed ChDriver schedule", "Validate soil grid and sinkage proxy in no-vis", "Print whether moving_patch_enabled is true or false"),
        repair_text="Targeted repair:\n- Keep `veh.SCMTerrain` and `SetSoilParameters(...)`; do not replace deformable soil with a rigid plane.\n- Guard `terrain.AddMovingPatch(...)` with `hasattr(terrain, 'AddMovingPatch')` because this Python binding may not expose it.\n- Print `moving_patch_enabled` in no-vis output so the fallback is explicit.\n- Keep `SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)` and report a simple `sinkage_proxy=max(0, initial_z-current_z)` diagnostic.",
    )


def main() -> int:
    groups = [
        ("vehicle_uazbus_leafspring_records.jsonl", uazbus_records()),
        ("vehicle_man10t_8wd_records.jsonl", man10t_records()),
        ("vehicle_m113_tracked_records.jsonl", m113_records()),
        ("vehicle_hmmwv_deformable_soil_records.jsonl", soil_records()),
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
