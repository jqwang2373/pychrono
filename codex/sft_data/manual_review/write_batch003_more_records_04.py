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


def turtlebot_records() -> list[dict]:
    code = (MANUAL_DIR / "robot_turtlebot_motor_schedule_curated.py").read_text(encoding="utf-8")
    title = "TurtleBot differential wheel motor schedule"
    summary = "a TurtleBot is initialized on a visible rigid floor in a ChSystemNSC Bullet scene; left and right drive-wheel motor speeds are switched over time to demonstrate straight motion, a left turn, and a right turn, with wheel-speed diagnostics in no-vis mode."
    diagnostics = ["bodies", "contacts", "mode", "cmd_left", "cmd_right", "left_speed", "right_speed", "left_ang_norm", "right_ang_norm", "turn_times"]
    metadata = {
        "source_file": "pychrono_demos/robotics/turtlebot/turtlebot_rigid.py",
        "source_group": "robotics",
        "domain": "robot_turtlebot_differential_drive",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChBodyEasyBox", "TurtleBot", "SetMotorSpeed", "GetActiveWheelSpeed", "GetActiveWheelAngVel", "ChVisualSystemIrrlicht"],
        "constants": {"STEP": 0.002, "LEFT_DRIVE_WHEEL": 0, "RIGHT_DRIVE_WHEEL": 1, "MOTOR_SPEED": "-pi", "TURN_LEFT_TIME": 0.05, "TURN_RIGHT_TIME": 0.12},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; the compressed turn schedule exercises both TurtleBot wheel commands inside the validator window."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, 0, -9.81]},
        "terrain": {"api": "ChBodyEasyBox", "size": [20, 20, 1], "fixed": True, "visual": "textured concrete floor"},
        "robot": {"api": "TurtleBot", "init_pos": [0, 0.2, 0], "init_rot": "QUNIT"},
        "control": [
            {"time": "t < turn_left_time", "left_speed": "-pi", "right_speed": "-pi", "mode": "straight"},
            {"time": "turn_left_time <= t < turn_right_time", "left_speed": 0, "right_speed": "-pi", "mode": "left_turn"},
            {"time": "t >= turn_right_time", "left_speed": "-pi", "right_speed": 0, "mode": "right_turn"},
        ],
        "validation": {"equations": ["omega_left_cmd, omega_right_cmd from time schedule", "wheel_ang_norm=||GetActiveWheelAngVel(id)||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a small PyChrono TurtleBot demo that switches the two drive wheel speeds and prints a headless wheel-speed check?"
    precise = "Write a PyChrono TurtleBot rigid-floor demo in ChSystemNSC with Bullet collision, gravity (0,0,-9.81), a visible 20x20 concrete floor, TurtleBot at (0,0.2,0), motor schedule: both wheels -pi rad/s until 0.05 s, then left wheel 0 and right wheel -pi until 0.12 s, then left -pi and right 0, dt=0.002, Irrlicht camera, and no-vis diagnostics for mode, commanded wheel speeds, active wheel speeds, angular-speed norms, body count, contact count, and turn times."
    prefix = "pychrono_manual_gold_v2_000057"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono TurtleBot graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a differential-drive TurtleBot, not a generic rolling body",
            "Translate SetMotorSpeed on wheel ids 0 and 1 as left/right drive commands",
            "Mention the rigid terrain and Bullet NSC contact scene",
            "Describe the straight, left-turn, and right-turn schedule",
            "Ask for active wheel-speed diagnostics in no-vis mode",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono TurtleBot graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve ChSystemNSC, Bullet, gravity, floor size, TurtleBot pose, and wheel ids",
            "Map straight motion to equal -pi wheel speeds",
            "Map left and right turns to stopping one wheel while driving the other",
            "Use a compressed schedule so validator duration reaches all modes",
            "Validate commanded speeds, active wheel speeds, angular-speed norms, body count, and contacts",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a TurtleBot that changes left and right wheel motor speeds over time.", think(
            "Use ChSystemNSC with Bullet collision and a fixed floor",
            "Create TurtleBot on the system and call Initialize",
            "Use SetMotorSpeed for left and right drive wheel ids",
            "Drive a time schedule with straight and turning phases",
            "Expose wheel speed and angular velocity diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a TurtleBot on rigid terrain with wheel ids 0 and 1, -pi rad/s motor commands, and scheduled left/right turns inside a 0.2 s no-vis run.", think(
            "Map the terrain to ChBodyEasyBox with collision and visualization",
            "Map the robot to pychrono.robot.TurtleBot",
            "Map the controller to SetMotorSpeed(left,right) commands",
            "Use turn_left_time and turn_right_time as schedule breakpoints",
            "Report mode, command values, wheel-speed vectors, angular norms, and turn times",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision and a visible fixed floor",
            "Initialize TurtleBot at the requested pose",
            "Define the wheel ids for left and right drive wheels",
            "Use a piecewise schedule for omega_left and omega_right",
            "Call SetMotorSpeed before each dynamics step",
            "Render the robot and floor in Irrlicht when visual mode is enabled",
            "Print mode, commands, active wheel-speed vectors, angular norms, body/contact counts, and turn times",
            "Keep exact wheel ids, -pi speed, turn times, gravity, and timestep" if strength == "precise" else "Choose stable defaults that preserve the differential-drive motor switching behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis output verifies the controller through the commanded wheel speeds and the measured active wheel angular velocities.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My TurtleBot script only renders the robot; it does not prove the wheel commands changed. How should I repair it for training data?", think(
        "Keep the TurtleBot rigid-terrain setup",
        "Avoid relying only on visualization for control correctness",
        "Name left and right wheel ids explicitly",
        "Apply SetMotorSpeed every step from a time schedule",
        "Print commanded and measured wheel angular-speed diagnostics",
    ) + "\n\nTargeted repair:\n- Define `LEFT_DRIVE_WHEEL = 0` and `RIGHT_DRIVE_WHEEL = 1` near the controller.\n- Replace one-shot time equality checks with a piecewise schedule based on `system.GetChTime()`.\n- Call `robot.SetMotorSpeed(command, wheel_id)` before stepping.\n- Add `--no-vis` and print `cmd_left`, `cmd_right`, `GetActiveWheelSpeed`, and `GetActiveWheelAngVel` norms.\n- Keep the floor body visible and collidable so visual and headless runs use the same physical scene.", metadata))
    return rows


def viper_records() -> list[dict]:
    code = (MANUAL_DIR / "robot_viper_steering_curated.py").read_text(encoding="utf-8")
    title = "Viper rover piecewise steering controller"
    summary = "a Viper rover uses ViperDCMotorControl on a rigid NSC floor; the steering command ramps up to pi/6 and back down with a piecewise-linear law, and no-vis diagnostics report chassis state, wheel angular speed, and max steering."
    diagnostics = ["bodies", "contacts", "chassis", "chassis_speed", "max_chassis_speed", "steering", "max_steering", "wheel0_ang_norm", "rover_mass"]
    metadata = {
        "source_file": "pychrono_demos/robotics/viper/viper_rigid.py",
        "source_group": "robotics",
        "domain": "robot_viper_rover_steering",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChBodyEasyBox", "Viper", "ViperDCMotorControl", "SetSteering", "Update", "GetChassisPos", "GetWheelAngVel", "ChVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "MAX_STEERING": "pi/6", "START_TIME": 0.02, "PEAK_TIME": 0.10, "END_TIME": 0.18},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; steering reaches pi/6 in the compressed ramp and reports chassis/wheel diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, 0, -9.81]},
        "terrain": {"api": "ChBodyEasyBox", "fixed": True, "size": [20, 20, 1], "z": -1},
        "robot": {"api": "Viper", "driver": "ViperDCMotorControl", "init_frame": {"pos": [0, 0.2, 0], "rot": "QUNIT"}},
        "steering": {"api": "driver.SetSteering", "law": "0 before start, linear to pi/6 by peak, linear back to 0 by end"},
        "validation": {"equations": ["steering=max_steering*(t-start)/(peak-start)", "speed=||GetChassisVel()||", "wheel0_ang_norm=||GetWheelAngVel(0)||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono Viper rover demo with a steering ramp and a no-vis check of chassis and wheel motion?"
    precise = "Write a PyChrono Viper rover rigid-terrain demo: ChSystemNSC with Bullet collision and gravity (0,0,-9.81), visible 20x20 floor at z=-1, Viper rover at (0,0.2,0), ViperDCMotorControl driver, steering law that ramps from 0 at 0.02 s to pi/6 at 0.10 s and back to 0 at 0.18 s, dt=0.001, Irrlicht camera, and no-vis diagnostics for chassis position/speed, max speed, current steering, max steering, wheel-0 angular velocity norm, rover mass, bodies, and contacts."
    prefix = "pychrono_manual_gold_v2_000058"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono Viper graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a Viper rover controlled through its DC motor driver",
            "Translate SetSteering as the driver-level steering input",
            "Mention the rigid floor and Bullet collision scene",
            "Describe the ramp-up/ramp-down steering law",
            "Ask for chassis speed, wheel angular speed, and max steering diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono Viper graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the Viper rover, ViperDCMotorControl, floor, gravity, and timestep",
            "Map the source's long steering window to a validator-scale piecewise-linear schedule",
            "Use pi/6 as the maximum steering angle",
            "Call rover.Update before each dynamics step",
            "Validate chassis position/speed, wheel angular norm, steering extrema, rover mass, bodies, and contacts",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a Viper rover that turns with a smooth steering ramp on rigid terrain.", think(
            "Use ChSystemNSC, Bullet, and a fixed ChBodyEasyBox floor",
            "Create Viper and ViperDCMotorControl",
            "Attach the driver with rover.SetDriver",
            "Initialize the rover frame and call driver.SetSteering each step",
            "Expose chassis and wheel diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a Viper rover with steering ramp 0 -> pi/6 -> 0 over 0.02, 0.10, and 0.18 seconds, plus no-vis rover diagnostics.", think(
            "Map the robot object to pychrono.robot.Viper",
            "Map the driver object to ViperDCMotorControl",
            "Map the control law to a piecewise-linear SetSteering input",
            "Map diagnostics to GetChassisPos/GetChassisVel/GetWheelAngVel/GetRoverMass",
            "Include bodies, contacts, current steering, and max steering",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision and a visible ground box",
            "Create a Viper rover and ViperDCMotorControl driver",
            "Initialize the rover at (0,0.2,0)",
            "Compute the steering command from the piecewise-linear ramp",
            "Call driver.SetSteering, rover.Update, then DoStepDynamics",
            "Use Irrlicht for visual runs",
            "Print chassis state, steering extrema, wheel angular-speed norm, rover mass, bodies, and contacts",
            "Keep exact ramp times, pi/6 limit, gravity, floor, and timestep" if strength == "precise" else "Choose stable defaults that preserve the Viper rover steering-control mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe max steering diagnostic confirms the ramp reached the intended pi/6 command during the short validation run.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My Viper rover script has a steering formula, but the no-vis run cannot tell if it was applied. What should I repair?", think(
        "Keep the Viper rover and DC motor control driver",
        "Move the steering law into a reusable function",
        "Apply driver.SetSteering every step before rover.Update",
        "Track max steering and chassis speed over the run",
        "Print wheel angular-speed diagnostics in headless mode",
    ) + "\n\nTargeted repair:\n- Create `driver = ViperDCMotorControl()` and call `rover.SetDriver(driver)` before initialization.\n- Compute steering from a named piecewise-linear profile instead of burying it in the render loop.\n- Call `driver.SetSteering(steering)` and `rover.Update()` before stepping the system.\n- Add `--no-vis` output for `steering`, `max_steering`, `GetChassisPos`, `GetChassisVel`, `GetWheelAngVel(0)`, and `GetRoverMass()`.\n- Use a compressed time schedule for validator tests if the original demo's 2-12 s steering window is too long.", metadata))
    return rows


def curiosity_records() -> list[dict]:
    code = (MANUAL_DIR / "robot_curiosity_steering_curated.py").read_text(encoding="utf-8")
    title = "Curiosity rover delayed steering ramp"
    summary = "a Curiosity rover is driven by CuriosityDCMotorControl on a rigid floor; after a start time, steering grows as 0.2*(t-start), and the no-vis path reports chassis motion, contact count, wheel angular speed, and the applied steering law."
    diagnostics = ["bodies", "contacts", "chassis", "chassis_speed", "max_chassis_speed", "steering", "max_steering", "wheel0_ang_norm", "rover_mass"]
    metadata = {
        "source_file": "pychrono_demos/robotics/curiosity/curiosity_rigid.py",
        "source_group": "robotics",
        "domain": "robot_curiosity_rover_steering",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChBodyEasyBox", "Curiosity", "CuriosityDCMotorControl", "SetSteering", "Update", "GetChassisPos", "GetWheelAngVel", "ChVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "STEERING_GAIN": 0.20, "START_TIME": 0.05},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; steering ramp, contact count, chassis speed, and wheel angular velocity are finite."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision_system": "BULLET", "gravity": [0, 0, -9.81]},
        "terrain": {"api": "ChBodyEasyBox", "fixed": True, "size": [20, 20, 1], "z": -0.5},
        "robot": {"api": "Curiosity", "driver": "CuriosityDCMotorControl", "init_frame": {"pos": [0, 0.2, 0], "rot": "QUNIT"}},
        "steering": {"api": "driver.SetSteering", "law": "steering=max(0,0.2*(t-start_time))"},
        "validation": {"equations": ["steering=max(0,0.2*(t-start))", "speed=||GetChassisVel()||", "wheel0_ang_norm=||GetWheelAngVel(0)||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a Curiosity rover PyChrono demo with delayed steering and a headless chassis/wheel diagnostic?"
    precise = "Write a PyChrono Curiosity rover rigid-terrain demo: ChSystemNSC with Bullet collision and gravity (0,0,-9.81), visible 20x20 floor centered at z=-0.5, Curiosity rover at (0,0.2,0), CuriosityDCMotorControl driver, steering law max(0,0.2*(t-0.05)), dt=0.001, Irrlicht camera, and no-vis diagnostics for chassis position/speed, max speed, current/max steering, wheel-0 angular velocity norm, rover mass, bodies, and contacts."
    prefix = "pychrono_manual_gold_v2_000059"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono Curiosity graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a Curiosity rover with a DC motor steering controller",
            "Translate the delayed steering ramp into a user-visible control request",
            "Mention rigid terrain, Bullet collision, and gravity",
            "Ask for contact count because the rover has many wheel-ground contacts",
            "Include chassis speed and wheel angular-speed diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono Curiosity graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve Curiosity, CuriosityDCMotorControl, floor pose, gravity, and timestep",
            "Use the source steering pattern but compress the start time to 0.05 s for validation",
            "Apply steering=max(0,0.2*(t-start)) every step",
            "Call rover.Update before system stepping",
            "Validate contacts, chassis position/speed, wheel angular norm, steering extrema, and mass",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a Curiosity rover whose steering ramps after a short delay.", think(
            "Use ChSystemNSC, Bullet, and a fixed ground box",
            "Create Curiosity and CuriosityDCMotorControl",
            "Attach the driver and initialize the rover frame",
            "Use SetSteering with max(0,gain*(t-start))",
            "Expose chassis, contact, and wheel diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a Curiosity rover on a fixed box floor with steering=max(0,0.2*(t-0.05)) and no-vis chassis/contact diagnostics.", think(
            "Map the robot to pychrono.robot.Curiosity",
            "Map the driver to CuriosityDCMotorControl",
            "Map the steering input to a delayed linear ramp",
            "Map diagnostics to chassis pose/velocity, contact count, wheel angular velocity, and rover mass",
            "Include the ground collision/visual body and gravity",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision and a visible ground box",
            "Create Curiosity and a CuriosityDCMotorControl driver",
            "Initialize the rover at (0,0.2,0)",
            "Compute steering=max(0,0.2*(t-start_time)) each step",
            "Call SetSteering, rover.Update, and DoStepDynamics",
            "Use Irrlicht for visual inspection",
            "Print chassis state, contact count, steering values, wheel angular-speed norm, and rover mass",
            "Keep exact start time, gain, floor pose, gravity, and timestep" if strength == "precise" else "Choose stable defaults that preserve the delayed Curiosity steering mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe contact count is intentionally printed because the Curiosity rover's six-wheel terrain interaction is a key part of this demo.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My Curiosity rover training example has steering code, but it only works inside the visual loop. How do I make it validator-friendly?", think(
        "Keep the Curiosity rover and rigid-terrain scene",
        "Create a no-vis path that runs the same driver and dynamics",
        "Move the steering ramp into a pure function of time",
        "Call rover.Update after setting the steering command",
        "Print finite chassis, contact, and wheel diagnostics",
    ) + "\n\nTargeted repair:\n- Add `--no-vis`, `--duration`, and `--step` arguments.\n- Define `steering_profile(t) = max(0, 0.2*(t-start_time))` outside the render loop.\n- In both visual and no-vis modes call `driver.SetSteering(...)`, `rover.Update()`, then `system.DoStepDynamics(...)`.\n- Print `contacts`, `GetChassisPos`, `GetChassisVel`, `GetWheelAngVel(0)`, `steering`, and `max_steering`.\n- Keep the ground body visible and collidable rather than using an invisible placeholder.", metadata))
    return rows


def hmmwv_path_records() -> list[dict]:
    code = (MANUAL_DIR / "vehicle_hmmwv_path_follower_curated.py").read_text(encoding="utf-8")
    title = "HMMWV double-lane-change path follower"
    summary = "a full HMMWV vehicle with shafts engine/transmission, AWD driveline, Pitman-arm steering, TMeasy tires, and SMC rigid terrain is controlled by ChPathFollowerDriver on a DoubleLaneChangePath, with no-vis diagnostics for throttle, steering, speed, and sentinel-target gap."
    diagnostics = ["mass", "pos", "speed", "max_speed", "target_speed", "throttle", "max_throttle", "steering", "max_abs_steering", "sentinel_target_gap"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/misc/steering_controller.py",
        "source_group": "vehicle",
        "domain": "vehicle_hmmwv_path_follower",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "ChContactMaterialSMC", "DoubleLaneChangePath", "ChPathFollowerDriver", "SetLookAheadDistance", "SetGains", "DriverInputs", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.002, "TARGET_SPEED": 12.0, "LOOKAHEAD": 5.0, "STEERING_GAINS": [0.8, 0, 0], "SPEED_GAINS": [0.4, 0, 0]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed; current PyChrono uses SetVehicleDataPath and visualization constants from pychrono.core, so curated code updates the source API names."},
    }
    graph = {
        "vehicle": {"api": "HMMWV_Full", "engine": "EngineModelType_SHAFTS", "transmission": "TransmissionModelType_AUTOMATIC_SHAFTS", "drive": "DrivelineTypeWV_AWD", "steering": "SteeringTypeWV_PITMAN_ARM", "tires": "TireModelType_TMEASY", "init": [-50, 0, 0.7]},
        "terrain": {"api": "RigidTerrain", "material": "ChContactMaterialSMC", "friction": 0.9, "restitution": 0.01, "young": 20000000.0, "patch": [300, 50]},
        "driver": {"api": "ChPathFollowerDriver", "path": "DoubleLaneChangePath", "target_speed": 12, "lookahead": 5, "steering_gains": [0.8, 0, 0], "speed_gains": [0.4, 0, 0]},
        "loop": ["driver.Synchronize", "terrain.Synchronize", "hmmwv.Synchronize", "driver.Advance", "terrain.Advance", "hmmwv.Advance"],
        "validation": {"equations": ["speed=vehicle.GetSpeed()", "sentinel_target_gap=||target-sentinel||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a headless-friendly PyChrono HMMWV path-following demo for a double lane change?"
    precise = "Write a PyChrono vehicle demo with HMMWV_Full initialized at (-50,0,0.7), SMC contact, shafts engine, automatic shafts transmission, AWD driveline, Pitman-arm steering, TMeasy tires, a 300 x 50 SMC RigidTerrain patch with friction 0.9 and Young modulus 2e7, DoubleLaneChangePath parameters (13.5,4.0,11.0,50.0,left), ChPathFollowerDriver target speed 12 m/s, lookahead 5, steering gains (0.8,0,0), speed gains (0.4,0,0), dt=0.002, and no-vis diagnostics for mass, position, speed, throttle, steering, max values, and sentinel-target gap."
    prefix = "pychrono_manual_gold_v2_000060"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono HMMWV path-follower graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a vehicle path-following controller, not manual driving",
            "Translate HMMWV_Full configuration into vehicle subsystem choices",
            "Translate DoubleLaneChangePath and ChPathFollowerDriver into the user request",
            "Mention SMC rigid terrain and target speed",
            "Ask for throttle, steering, speed, and sentinel-target diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono HMMWV path-follower graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve HMMWV engine, transmission, driveline, steering, tire, and terrain settings",
            "Create DoubleLaneChangePath with the benchmark dimensions",
            "Configure ChPathFollowerDriver lookahead and PID gains",
            "Synchronize and advance driver, terrain, and vehicle in the correct order",
            "Validate mass, position, speed, throttle, steering, maxima, and sentinel-target gap",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for an HMMWV following a double-lane-change path on rigid terrain.", think(
            "Use HMMWV_Full and RigidTerrain",
            "Configure engine, transmission, driveline, steering, and tires",
            "Create a DoubleLaneChangePath",
            "Use ChPathFollowerDriver with steering and speed controllers",
            "Expose driver inputs and path tracking diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for an HMMWV_Full double-lane-change controller with target speed 12 m/s, lookahead 5 m, steering gains 0.8/0/0, and speed gains 0.4/0/0.", think(
            "Map the vehicle to HMMWV_Full with the requested subsystem choices",
            "Map the ground to RigidTerrain with ChContactMaterialSMC",
            "Map the path to DoubleLaneChangePath",
            "Map control to ChPathFollowerDriver and its steering/speed controllers",
            "Expose driver inputs, vehicle speed, max speed, and sentinel-target gap",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Configure HMMWV_Full with SMC, shafts powertrain, AWD, Pitman-arm steering, and TMeasy tires",
            "Create an SMC RigidTerrain patch with friction and stiffness",
            "Build a DoubleLaneChangePath and ChPathFollowerDriver",
            "Set lookahead, steering gains, and speed gains",
            "Synchronize driver, terrain, and vehicle before advancing each module",
            "Use vehicle Irrlicht visualization when requested",
            "Print mass, pose, speed, throttle, steering, maxima, and sentinel-target gap",
            "Keep exact subsystem choices, path parameters, gains, target speed, terrain, and timestep" if strength == "precise" else "Choose stable defaults that preserve the HMMWV path-following mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe sentinel-target gap comes from the steering controller and verifies that the path follower is active even in a short headless run.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My HMMWV path follower was copied from an old visual demo and fails in the current Python environment. What should I repair?", think(
        "Keep the HMMWV path-following mechanism",
        "Update vehicle data-path and visualization enum names for the current API",
        "Remove the dependency on an interactive visual loop for validation",
        "Synchronize driver, terrain, and vehicle in the vehicle-module order",
        "Print driver inputs and path-controller diagnostics",
    ) + "\n\nTargeted repair:\n- Use `veh.SetVehicleDataPath(chrono.GetChronoDataPath() + 'vehicle/')` in current PyChrono builds.\n- Use visualization constants from `chrono`, for example `chrono.VisualizationType_MESH`, when `veh.VisualizationType_MESH` is unavailable.\n- Add `--no-vis` and run the same `driver.Synchronize`, `terrain.Synchronize`, `hmmwv.Synchronize`, `driver.Advance`, `terrain.Advance`, `hmmwv.Advance` loop.\n- Print `driver.GetInputs().m_throttle`, `m_steering`, vehicle speed, and sentinel-target distance.\n- Keep the terrain patch and path controller configured before calling the simulation loop.", metadata))
    return rows


def main() -> int:
    groups = [
        ("robot_turtlebot_motor_schedule_records.jsonl", turtlebot_records()),
        ("robot_viper_steering_records.jsonl", viper_records()),
        ("robot_curiosity_steering_records.jsonl", curiosity_records()),
        ("vehicle_hmmwv_path_follower_records.jsonl", hmmwv_path_records()),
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
