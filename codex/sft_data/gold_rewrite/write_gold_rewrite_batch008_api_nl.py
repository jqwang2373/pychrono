#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from api_nl_writer_common import write_batch


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "batch_008_api_nl_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_008_api_nl_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_008"


DEMOS = [
    {
        "slug": "universal_joint_bent_shafts",
        "source_file": "pychrono_demos/mbs/universal_joint/universal_joint_simulation.py",
        "domain": "shaft_coupling",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkMotorRotationAngle", "ChFunctionRamp", "ChLinkLockCylindrical", "ChLinkUniversal", "ChVisualShapeBox", "ChVisualShapeCylinder"],
        "constants": {"half_length": 2.0, "bend_angle": "pi/6", "input_speed": 1.0, "dt": 0.001},
        "diagnostics": ["input_angle", "bend_angle", "omega1_z", "omega2_z", "ratio", "expected_ratio", "ratio_error"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "input_shaft", "api": "ChBody", "half_length": 2.0, "visual": [{"api": "ChVisualShapeCylinder"}, {"api": "ChVisualShapeBox", "role": "axis marker"}]},
                {"name": "output_shaft", "api": "ChBody", "half_length": 2.0, "bend_angle": "pi/6", "visual": [{"api": "ChVisualShapeCylinder"}, {"api": "ChVisualShapeBox", "role": "axis marker"}]},
            ],
            "links": [
                {"api": "ChLinkMotorRotationAngle", "between": ["ground", "input_shaft"], "function": {"api": "ChFunctionRamp", "slope": 1.0}},
                {"api": "ChLinkLockCylindrical", "role": "input/output shaft supports"},
                {"api": "ChLinkUniversal", "between": ["input_shaft", "output_shaft"], "bend_angle": "pi/6"},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["input_angle", "bend_angle", "omega1_z", "omega2_z", "speed_ratio", "expected_ratio", "ratio_error"],
        },
        "weak_request": "Can you make a PyChrono universal-joint demo where a driven input shaft turns a bent output shaft and prints a no-vis speed-ratio check?",
        "precise_request": "Build a zero-gravity PyChrono universal-joint coupling with two visible shafts of half length 2.0 m, an output-shaft bend angle pi/6, a `ChLinkMotorRotationAngle` driven by `ChFunctionRamp` at 1 rad/s, cylindrical supports, and a `ChLinkUniversal` between the shafts. Support `--no-vis --duration --step` and print input angle, bend angle, both shaft angular speeds, speed ratio, expected ratio, and ratio error.",
    },
    {
        "slug": "rotational_spring_functor",
        "source_file": "pychrono_demos/mbs/misc/rot_spring.py",
        "domain": "rotational_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "TorqueFunctor", "ChVisualShapeRotSpring", "ChVisualShapeCylinder"],
        "constants": {"joint_pos": [1, 0, 0], "joint_angle_x": "pi/6", "offset": [1.5, 0, 0], "rest_angle": "pi/6", "spring_k": 40.0, "damping_c": 2.0, "initial_omega": 5.0, "dt": 0.001},
        "diagnostics": ["angle", "rest_angle", "axis_speed", "torque", "expected_torque", "torque_error", "peak_angle", "peak_torque", "body_pos"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "swing_body", "api": "ChBody", "initial_omega": 5.0, "visual": {"api": "ChVisualShapeCylinder", "role": "tilted swinging body"}}],
            "links": [
                {"api": "ChLinkLockRevolute", "between": ["ground", "swing_body"], "joint_pos": [1, 0, 0], "joint_angle_x": "pi/6"},
                {"api": "ChLinkRSDA", "between": ["ground", "swing_body"], "torque": {"api": "TorqueFunctor", "law": "T=-k*(angle-rest)-c*omega", "k": 40.0, "c": 2.0, "rest_angle": "pi/6"}, "visual": {"api": "ChVisualShapeRotSpring"}},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle", "rest_angle", "axis_speed", "torque", "expected_torque", "torque_error", "peak_angle", "peak_torque", "body_position"],
        },
        "weak_request": "Can you make a PyChrono rotational spring-damper demo where a body swings about a tilted revolute joint and the spring torque comes from a custom torque functor?",
        "precise_request": "Create a zero-gravity PyChrono rotational spring demo with a visible body swinging about a tilted `ChLinkLockRevolute` located at [1,0,0] with joint x-angle pi/6. Add `ChLinkRSDA` with a `TorqueFunctor` using rest angle pi/6, spring k=40 N m/rad, damping c=2 N m s/rad, and initial angular speed 5 rad/s. Use a rotational spring visual, support `--no-vis --duration --step`, and print angle, rest angle, axis speed, torque, expected torque, torque error, peak angle, peak torque, and body position.",
    },
    {
        "slug": "revolute_limits_pendulum",
        "source_file": "pychrono_demos/mbs/misc/rev_limits.py",
        "domain": "joint_limits",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkLimit", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": {"gravity": [0, -9.81, 0], "pendulum_length": 1.5, "min_angle": 0.0, "max_angle": "0.75*pi", "dt": 0.001},
        "diagnostics": ["angle", "omega_z", "limits", "margins", "range_seen", "pos", "limit_violation"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "pendulum", "api": "ChBody", "visual": {"api": "ChVisualShapeCylinder", "length": 1.5}}],
            "links": [{"api": "ChLinkLockRevolute", "between": ["ground", "pendulum"], "axis": "z", "limits": {"api": "ChLinkLimit", "min": 0.0, "max": "0.75*pi"}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle", "omega_z", "limits", "margins_to_limits", "range_seen", "position", "limit_violation"],
        },
        "weak_request": "Can you make a PyChrono pendulum demo that uses a revolute joint with hard rotation limits and checks the stop range headlessly?",
        "precise_request": "Build a PyChrono pendulum under gravity [0,-9.81,0] with a visible 1.5 m rod pinned by `ChLinkLockRevolute` about z. Enable hard angular limits through `ChLinkLimit` from 0 to 0.75*pi rad. Support `--no-vis --duration --step` and print angle, omega_z, configured limits, margins to the stops, range seen, body position, and limit violation.",
    },
    {
        "slug": "bushing_loaded_by_distance_link",
        "source_file": "pychrono_demos/mbs/misc/link_bushing.py",
        "domain": "bushing_flexible_joint",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkDistance", "ChLinkBushing", "ChMatrix66d", "ChVisualShapeLine"],
        "constants": {"weight_mass": 50.0, "bushing_frame": [0, 0.5, 0], "translational_stiffness": 50000.0, "translational_damping": 1000.0, "rotational_stiffness": 3000.0, "rotational_damping": 20.0, "dt": 0.005},
        "diagnostics": ["cylinder_pos", "weight_y", "link_distance", "link_error", "max_link_error", "bushing_force", "max_deflection", "expected_static_y"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "fixed_cube", "api": "ChBodyEasyBox", "fixed": True, "visual": "support cube"},
                {"name": "mounted_cylinder", "api": "ChBodyEasyCylinder", "visual": "flexibly mounted cylinder"},
                {"name": "hanging_weight", "api": "ChBodyEasyBox", "mass": 50.0, "visual": "hanging block"},
            ],
            "links": [
                {"api": "ChLinkBushing", "between": ["fixed_cube", "mounted_cylinder"], "frame": [0, 0.5, 0], "translational_stiffness": 50000.0, "translational_damping": 1000.0, "rotational_stiffness": 3000.0, "rotational_damping": 20.0},
                {"api": "ChLinkDistance", "between": ["mounted_cylinder", "hanging_weight"], "visual": {"api": "ChVisualShapeLine"}},
            ],
            "simulation": {"dt": 0.005, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["cylinder_position", "weight_y", "link_distance", "link_error", "max_link_error", "bushing_force", "max_deflection", "expected_static_y"],
        },
        "weak_request": "Can you make a PyChrono bushing demo where a cylinder is flexibly mounted to a fixed cube and a small hanging block loads it through a distance link?",
        "precise_request": "Create a PyChrono flexible bushing mount: a visible cylinder connected to a fixed cube with `ChLinkBushing` at frame [0,0.5,0], translational stiffness 50000 N/m, translational damping 1000 Ns/m, rotational stiffness 3000 N m/rad, and rotational damping 20 N m s/rad. Add a 50 kg hanging block connected through `ChLinkDistance` with a visible line cue. Support `--no-vis --duration --step` and print cylinder position, weight y, link distance/error, max link error, bushing force, max deflection, and expected static y.",
    },
    {
        "slug": "gear_constraint_train",
        "source_file": "pychrono_demos/mbs/misc/gears.py",
        "domain": "gear_constraints",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkMotorRotationSpeed", "ChLinkLockRevolute", "ChLinkLockGear", "ChVisualShapeCylinder"],
        "constants": {"motor_speed": 6.0, "rad_a": 2.0, "rad_b": 4.0, "rad_c": 10.0, "rad_d": 5.0, "dt": 0.001},
        "diagnostics": ["motor_angle", "omega_a", "omega_carrier", "omega_b", "omega_d", "bevel_error", "constraint_norms", "ratios"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [{"name": "gear_a", "api": "ChBodyEasyCylinder", "radius": 2.0}, {"name": "gear_b", "api": "ChBodyEasyCylinder", "radius": 4.0}, {"name": "carrier_c", "api": "ChBodyEasyCylinder", "radius": 10.0}, {"name": "bevel_d", "api": "ChBodyEasyCylinder", "radius": 5.0}],
            "links": [{"api": "ChLinkMotorRotationSpeed", "target": "gear_a", "speed": 6.0}, {"api": "ChLinkLockRevolute", "role": "gear shaft supports"}, {"api": "ChLinkLockGear", "role": "ideal gear constraints, no tooth collision"}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["motor_angle", "omega_a", "omega_carrier", "omega_b", "omega_d", "bevel_error", "constraint_norms", "ratios"],
        },
        "weak_request": "Can you make a PyChrono demo where a motorized gear drives an epicyclic gear train and a side bevel gear without using tooth collision?",
        "precise_request": "Build a zero-gravity PyChrono ideal-gear demo using visible cylindrical gear bodies with radii A=2, B=4, carrier C=10, and side bevel D=5. Drive gear A with `ChLinkMotorRotationSpeed` at 6 rad/s, constrain shafts with revolute links, and use `ChLinkLockGear` constraints for ideal gear relationships instead of tooth collision. Support `--no-vis --duration --step` and print motor angle, gear angular speeds, bevel error, constraint norms, and gear ratios.",
    },
    {
        "slug": "fea_ancf_beam_ramped_load",
        "source_file": "pychrono_demos/fea/misc/beamsANCF.py",
        "domain": "fea_ancf_beam",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChMaterialBeamANCF", "ChNodeFEAxyzDDD", "ChNodeFEAxyzDD", "ChElementBeamANCF_3243", "ChElementBeamANCF_3333", "ChSolverMINRES", "ChTimestepperHHT", "ChVisualShapeFEA"],
        "constants": {"length": 5.0, "width": 0.1, "thickness": 0.1, "rho": 8000.0, "young": 400000000.0, "fmax_z": -500.0, "ramp_time": 2.0, "dt": 0.002},
        "diagnostics": ["element", "nodes", "elements", "tip", "tip_disp", "max_tip_disp", "tip_force_z", "ramp_formula", "length"],
        "graph": {
            "system": {"api": "ChSystemSMC", "solver": "ChSolverMINRES", "timestepper": "ChTimestepperHHT"},
            "mesh": {"api": "ChMesh", "material": {"api": "ChMaterialBeamANCF", "rho": 8000.0, "young": 400000000.0}, "nodes": ["ChNodeFEAxyzDDD", "ChNodeFEAxyzDD"], "elements": ["ChElementBeamANCF_3243 or ChElementBeamANCF_3333"], "visual": {"api": "ChVisualShapeFEA"}},
            "geometry": {"length": 5.0, "width": 0.1, "thickness": 0.1},
            "loads": [{"target": "free tip", "formula": "Fz=Fmax*min(t/ramp_time,1)", "fmax_z": -500.0, "ramp_time": 2.0}],
            "simulation": {"dt": 0.002, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["element_type", "node_count", "element_count", "tip_position", "tip_displacement", "max_tip_displacement", "tip_force_z", "ramp_formula", "length"],
        },
        "weak_request": "Can you make a PyChrono ANCF cantilever beam demo with a ramped load at the free end and a headless tip-deflection check?",
        "precise_request": "Create a PyChrono ANCF cantilever beam in `ChSystemSMC` with length 5 m, width/thickness 0.1 m, density 8000 kg/m^3, Young modulus 4e8 Pa, ANCF beam nodes/elements, `ChSolverMINRES`, `ChTimestepperHHT`, and `ChVisualShapeFEA`. Clamp the root and apply a ramped free-tip load `Fz=-500*min(t/2,1)`. Support `--no-vis --duration --step` and print element type, node/element counts, tip position, tip displacement, max tip displacement, tip force z, ramp formula, and length.",
    },
    {
        "slug": "viper_rover_steering",
        "source_file": "pychrono_demos/robotics/viper/viper_rigid.py",
        "domain": "robot_viper_rover_steering",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChBodyEasyBox", "Viper", "ViperDCMotorControl", "SetSteering", "Update", "GetChassisPos", "GetWheelAngVel"],
        "constants": {"start_time": 0.02, "peak_time": 0.1, "end_time": 0.18, "max_steering": "pi/6", "dt": 0.001},
        "diagnostics": ["bodies", "contacts", "chassis", "chassis_speed", "max_chassis_speed", "steering", "max_steering", "wheel0_ang_norm", "rover_mass"],
        "graph": {
            "system": {"api": "ChSystemNSC", "collision": "Chrono collision system"},
            "terrain": {"api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "flat rover floor"},
            "robot": {"api": "Viper", "motor_control": {"api": "ViperDCMotorControl"}, "visualization": "rigid rover visuals"},
            "steering": {"api": "SetSteering", "profile": "ramp 0 -> pi/6 -> 0", "start_time": 0.02, "peak_time": 0.1, "end_time": 0.18},
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["body_count", "contact_count", "chassis_position", "chassis_speed", "max_chassis_speed", "steering", "max_steering", "wheel0_angular_velocity_norm", "rover_mass"],
        },
        "weak_request": "Can you make a PyChrono Viper rover demo with a steering ramp and a no-vis check of chassis and wheel motion?",
        "precise_request": "Build a PyChrono Viper rover demo in a `ChSystemNSC` scene with a flat collision floor and `ViperDCMotorControl`. Apply a steering profile that starts at t=0.02 s, peaks at pi/6 around t=0.1 s, and returns by t=0.18 s, calling the rover update path each step. Support `--no-vis --duration --step` and print body count, contacts, chassis pose/speed, max chassis speed, steering, max steering, wheel0 angular-velocity norm, and rover mass.",
    },
    {
        "slug": "hmmwv_path_follower",
        "source_file": "pychrono_demos/vehicle/misc/steering_controller.py",
        "domain": "vehicle_hmmwv_path_follower",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "ChContactMaterialSMC", "DoubleLaneChangePath", "ChPathFollowerDriver", "SetLookAheadDistance", "SetGains", "DriverInputs"],
        "constants": {"lookahead": 5.0, "target_speed": 12.0, "steering_gains": [0.8, 0, 0], "speed_gains": [0.4, 0, 0], "dt": 0.002},
        "diagnostics": ["mass", "pos", "speed", "max_speed", "target_speed", "throttle", "max_throttle", "steering", "max_abs_steering", "sentinel_target_gap"],
        "graph": {
            "vehicle": {"api": "HMMWV_Full", "visualization": "vehicle subsystem visuals"},
            "terrain": {"api": "RigidTerrain", "material": {"api": "ChContactMaterialSMC"}},
            "path": {"api": "DoubleLaneChangePath"},
            "driver": {"api": "ChPathFollowerDriver", "lookahead": 5.0, "target_speed": 12.0, "steering_gains": [0.8, 0, 0], "speed_gains": [0.4, 0, 0], "outputs": "DriverInputs"},
            "simulation": {"dt": 0.002, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["mass", "position", "speed", "max_speed", "target_speed", "throttle", "max_throttle", "steering", "max_abs_steering", "sentinel_target_gap"],
        },
        "weak_request": "Can you make a headless-friendly PyChrono HMMWV path-following demo for a double lane change?",
        "precise_request": "Create a headless-friendly Chrono::Vehicle HMMWV demo using `HMMWV_Full` on `RigidTerrain` with SMC contact material, a `DoubleLaneChangePath`, and `ChPathFollowerDriver`. Set lookahead distance 5 m, target speed 12 m/s, steering gains [0.8,0,0], and speed gains [0.4,0,0]. Support `--no-vis --duration --step` and print vehicle mass, position, speed, max speed, target speed, throttle, max throttle, steering, max absolute steering, and sentinel target gap.",
    },
    {
        "slug": "camera_sensor_filter_chain",
        "source_file": "pychrono_demos/sensor/models/camera.py",
        "domain": "orbiting_camera_sensor_filter_chain",
        "api_tags": ["ChSystemNSC", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChSensorManager", "ChCameraSensor", "ChFilterCameraNoiseConstNormal", "ChFilterRGBA8Access", "ChFilterGrayscale", "ChFilterImageResize", "ChFilterR8Access"],
        "constants": {"orbit_radius": 10.0, "orbit_rate": 0.5, "update_rate": 30.0, "image_width": 1280, "image_height": 720, "fov": 1.408, "dt": 0.001},
        "diagnostics": ["camera_pose", "orbit_angle", "update_rate", "expected_frames", "resolution", "resized", "fov", "noise", "filters", "lights", "target_visual", "bodies", "sensors"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "target": {"api": "ChTriangleMeshConnected", "visual": {"api": "ChVisualShapeTriangleMesh"}, "role": "visible vehicle mesh target"},
            "sensor_manager": {"api": "ChSensorManager", "lights": "scene lights configured"},
            "camera": {"api": "ChCameraSensor", "orbit_radius": 10.0, "orbit_rate": 0.5, "update_rate": 30.0, "resolution": [1280, 720], "fov": 1.408, "filters": ["ChFilterCameraNoiseConstNormal", "ChFilterRGBA8Access", "ChFilterGrayscale", "ChFilterImageResize", "ChFilterR8Access"]},
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["camera_pose", "orbit_angle", "update_rate", "expected_frames", "resolution", "resized_resolution", "fov", "noise", "filters", "lights", "target_visual", "body_count", "sensor_count"],
        },
        "weak_request": "Can you make a PyChrono camera-sensor demo that orbits a vehicle mesh and still has a headless check for the camera pose and filter chain?",
        "precise_request": "Build a PyChrono sensor demo with a visible vehicle mesh target using `ChTriangleMeshConnected` and `ChVisualShapeTriangleMesh`, a `ChSensorManager`, and an orbiting `ChCameraSensor`. Use orbit radius 10 m, orbit rate 0.5 rad/s, update rate 30 Hz, resolution 1280x720, FOV 1.408, and filters for constant-normal noise, RGBA8 access, grayscale, resize, and R8 access. Support `--no-vis --duration --step` and print camera pose, orbit angle, update rate, expected frames, resolution, resized output, FOV, noise/filter list, lights, target visual, body count, and sensor count.",
    },
]


def main() -> int:
    summary = write_batch(
        out_path=OUT_PATH,
        summary_path=SUMMARY_PATH,
        demos=DEMOS,
        start_index=180,
        batch_tier=BATCH_TIER,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
