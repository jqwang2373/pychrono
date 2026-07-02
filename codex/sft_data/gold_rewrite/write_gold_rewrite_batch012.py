#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from precise_nl2code_writer_common import write_precise_batch


ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = ROOT / "codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1.jsonl"
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_012_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_012_nl2code_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_012"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000246_nl2code_precise_revolute_limits_pendulum",
        "source_id": "pychrono_gold_rewrite_v1_000031_nl2code_revolute_limits_pendulum",
        "prompt": "Create a PyChrono pendulum under gravity with a visible red rod body whose COM starts 1.5 m from the origin, pinned to ground by `ChLinkLockRevolute`, and limited to Rz in [0, 0.75*pi]. Draw the stop directions in the Irrlicht view, support `--no-vis --duration --step`, and print angle, omega_z, limit margins, range_seen, body position, and limit_violation.",
        "think_steps": [
            "Use ChSystemNSC with gravity in negative y and a fixed ground bearing at the origin.",
            "Make a visible red pendulum body with COM at x=1.5 m and a revolute joint at the origin.",
            "Activate the revolute Rz limit with min=0 and max=0.75*pi.",
            "Draw the two stop directions as visual cues in the interactive view.",
            "Print angle, margins to both limits, range_seen, position, and limit_violation for headless checking.",
        ],
        "explanation": "This precise version focuses on hard joint stops. The no-vis diagnostic checks the observed angle range against the configured `ChLinkLimit` bounds.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000247_nl2code_precise_single_revolute_pendulum",
        "source_id": "pychrono_gold_rewrite_v1_000032_nl2code_single_revolute_pendulum",
        "prompt": "Build a PyChrono single-pendulum demo with gravity [0,-9.81,0], a 1 kg visible red rod of length 2.0 m, COM initially at [1,0,1], and a `ChLinkLockRevolute` pivot at [0,0,1]. Support `--no-vis --duration --step` and print angle, omega_z, position, velocity, pivot_error, max_pivot_error, y_range, energy_proxy, and energy_drift.",
        "think_steps": [
            "Use a fixed support marker and one visible red rod body with mass 1 kg.",
            "Initialize the rod COM at [1,0,1] so the left end coincides with the pivot at [0,0,1].",
            "Constrain the left end with ChLinkLockRevolute rather than prescribing the motion.",
            "Compute pivot_error from the transformed rod root to verify the joint.",
            "Print angle, angular speed, pose, pivot error, y range, and an energy proxy.",
        ],
        "explanation": "The pivot constraint is the main correctness target here. The headless run reports both the current and maximum root-to-pivot error.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000248_nl2code_precise_double_pendulum",
        "source_id": "pychrono_gold_rewrite_v1_000033_nl2code_double_pendulum",
        "prompt": "Create a PyChrono double pendulum with two visible 1 kg rods of length 2.0 m: a red upper rod starting at [1,0,1], a blue lower rod starting at [3,0,1], a ground pivot at [0,0,1], and an inter-rod revolute joint initially at [2,0,1]. Use gravity [0,-9.81,0], support `--no-vis --duration --step`, and print angle1, angle2, both rod positions, omega values, joint_errors, max_joint_errors, min_lower_y, energy_proxy, and energy_drift.",
        "think_steps": [
            "Create two visible rod bodies with the same mass and length but different colors.",
            "Pin the upper rod to ground at [0,0,1] with a revolute joint.",
            "Pin the lower rod to the upper rod at the upper tip with a second revolute joint.",
            "Let gravity drive the coupled motion instead of imposing angles.",
            "Print both joint errors, angles, angular speeds, min lower y, and energy drift.",
        ],
        "explanation": "This record turns the double pendulum into a constraint-verification example: both revolute joints must stay closed during the no-vis run.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000249_nl2code_precise_bushing_distance_load",
        "source_id": "pychrono_gold_rewrite_v1_000034_nl2code_bushing_loaded_by_distance_link",
        "prompt": "Build a PyChrono bushing demo where a visible cylinder is flexibly mounted to a fixed cube through a `ChLinkBushing` frame at [0,0.5,0]. Use diagonal translational stiffness 50000 N/m, translational damping 1000 Ns/m, rotational stiffness 3000 N m/rad, rotational damping 20 N m s/rad, and a visible 50 kg green hanging block connected by `ChLinkDistance` to the cylinder tip. Support `--no-vis --duration --step` and print cylinder position, weight_y, link distance/error, max_link_error, bushing force, max_deflection, and expected_static_y.",
        "think_steps": [
            "Use visible cube, cylinder, and hanging block bodies so every physical body can be inspected.",
            "Mount the cylinder with ChLinkBushing using diagonal 6x6 stiffness and damping matrices.",
            "Connect the hanging 50 kg block to the cylinder tip with ChLinkDistance.",
            "Update a line visual so the loading link remains readable in the viewer.",
            "Print link error, bushing force, deflection, and the static y scale m*g/k.",
        ],
        "explanation": "The bushing supplies the elastic six-degree-of-freedom restraint, while the distance link applies the hanging load path. The no-vis output checks both the distance-link closure and bushing-force scale.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000250_nl2code_precise_gear_constraint_train",
        "source_id": "pychrono_gold_rewrite_v1_000035_nl2code_gear_constraint_train",
        "prompt": "Create a PyChrono gear-constraint demo with no tooth collision: motorized gear A radius 2.0 driven at 6 rad/s, planet gear B radius 4.0 on a carrier, fixed internal ring C radius 10.0, and side bevel gear D radius 5.0. Use `ChLinkMotorRotationSpeed`, revolute supports, and `ChLinkLockGear` ratios AB=0.5, BC=0.4 epicyclic, and AD=1.0. Support `--no-vis --duration --step` and print motor_angle, omega_a, omega_carrier, omega_b, omega_d, bevel_error, constraint_norms, and ratios.",
        "think_steps": [
            "Use visible cylinders and carrier geometry as gear bodies, not colliding teeth.",
            "Drive gear A with ChLinkMotorRotationSpeed at 6 rad/s.",
            "Connect A-B, B-C, and A-D with ChLinkLockGear constraints and the specified ratios.",
            "Support the carrier and side gear with revolute joints to define their axes.",
            "Print angular speeds, bevel error, constraint norms, and configured ratios.",
        ],
        "explanation": "This is a constraint-based gear train. The diagnostic reports gear-link constraint norms and speed quantities instead of relying on mesh tooth contact.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000251_nl2code_precise_fea_ancf_cable_tip_body",
        "source_id": "pychrono_gold_rewrite_v1_000036_nl2code_fea_ancf_cable_tip_load",
        "prompt": "Build a compact PyChrono FEA cable example with `ChSystemSMC`, two `ChNodeFEAxyzD` nodes from [0,0,-0.2] to [0.10,0,-0.2], one `ChElementCableANCF`, cable diameter 0.015 m, Young modulus 0.01e9 Pa, and a [0,3,0] force on the free node. Attach a visible rigid tip body with `ChLinkNodeFrame` and `ChLinkNodeSlopeFrame`, add FEA beam and node-dot visualization, support `--no-vis --duration --step`, and print nodes, elements, tip/root/body positions, tip_body_gap, max_gap, max_tip_y, end_force, and cable_length.",
        "think_steps": [
            "Use ChMesh with two ANCF cable nodes and one ChElementCableANCF.",
            "Fix the root node and apply the [0,3,0] load to the free node.",
            "Attach a visible rigid body to the tip with node-frame and slope-frame links.",
            "Add ChVisualShapeFEA beam and node glyph visuals for the flexible cable.",
            "Print node counts, tip/body gap, tip motion, force, and cable length.",
        ],
        "explanation": "The code keeps the flexible cable, tip load, and rigid tip body tied together through FEA links. The headless gap metric checks that the body remains attached to the cable tip.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000252_nl2code_precise_fea_euler_beam",
        "source_id": "pychrono_gold_rewrite_v1_000037_nl2code_fea_euler_beam",
        "prompt": "Create a PyChrono Euler-beam FEA demo with three `ChNodeFEAxyzrot` nodes at x=0, 0.10, and 0.20 m, two `ChElementBeamEuler` elements, a rectangular 0.012 m by 0.025 m section, Young modulus 0.01e9 Pa, shear modulus 0.003e9 Pa, force [4,2,0] on the middle node, and torque [0,-0.04,0] on the tip node. Fully constrain node3, constrain node1 in y and z only, add FEA beam/node visualization, support `--no-vis --duration --step`, and print node positions, mid_disp, max_mid_disp, applied_force, tip_torque, and support_modes.",
        "think_steps": [
            "Build a small ChMesh with three Euler beam nodes and two beam elements.",
            "Use the specified rectangular section and elastic moduli.",
            "Apply force to node2 and torque to node3.",
            "Use ChLinkMateGeneric constraints for the fully fixed tip and y-z root support.",
            "Print node positions, middle-node displacement, loads, and support modes.",
        ],
        "explanation": "This record emphasizes FEA boundary conditions. The no-vis output names the support modes and reports the middle-node displacement directly.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000253_nl2code_precise_fea_ancf_beam_ramp",
        "source_id": "pychrono_gold_rewrite_v1_000038_nl2code_fea_ancf_beam_ramped_load",
        "prompt": "Build a PyChrono ANCF cantilever beam with length 5.0 m, width 0.10 m, thickness 0.10 m, density 8000 kg/m^3, Young modulus 4.0e8 Pa, and a z tip load ramp `0.5*Fmax*(1-cos(pi*t/tc))` with Fmax=-500 N and tc=2.0 s. Use `ChElementBeamANCF_3243` by default with an `--element-type 3333` option, HHT time stepping, FEA surface/dot visuals, `--no-vis --duration --step`, and print element type, nodes, elements, tip, tip_disp, max_tip_disp, tip_force_z, ramp formula, and length.",
        "think_steps": [
            "Create an ANCF beam mesh with either 3243 or 3333 elements selected by an argument.",
            "Fix the root and disable automatic mesh gravity so the ramped tip load is isolated.",
            "Use the specified beam dimensions, density, and Young modulus.",
            "Apply the cosine ramp load at the tip before each dynamics step.",
            "Print element type, mesh counts, tip displacement, applied force, and ramp formula.",
        ],
        "explanation": "The generated program exposes the ANCF element choice while keeping the same beam and load definition. The no-vis diagnostic reports the force ramp and tip displacement together.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000254_nl2code_precise_turtlebot_motor_schedule",
        "source_id": "pychrono_gold_rewrite_v1_000039_nl2code_turtlebot_differential_drive",
        "prompt": "Create a PyChrono TurtleBot rigid-body demo on a visible 20 m by 20 m ground plane with z-up gravity. Initialize the robot at [0,0.2,0], command both drive wheels at -pi rad/s until 0.05 s, then stop the left wheel until 0.12 s, then stop the right wheel instead. Use `TurtleBot.SetMotorSpeed`, support `--no-vis --duration --step --turn-left-time --turn-right-time`, and print body count, contacts, mode, commanded left/right speeds, active wheel speeds, wheel angular-speed norms, max norms, turn_times, and gravity.",
        "think_steps": [
            "Build an NSC system with Bullet collision, z-up gravity, and a textured ground body.",
            "Initialize the TurtleBot rigid robot at [0,0.2,0].",
            "Use a timed differential-drive schedule through SetMotorSpeed.",
            "Run the same motor schedule in visual and no-vis paths.",
            "Print commands, measured wheel speeds, angular-speed norms, mode, contacts, and turn times.",
        ],
        "explanation": "The task is a small robot control schedule, not a generic box animation. The headless output compares commanded wheel modes with active wheel motion.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000255_nl2code_precise_viper_rover_steering",
        "source_id": "pychrono_gold_rewrite_v1_000040_nl2code_viper_rover_steering",
        "prompt": "Build a PyChrono Viper rover steering demo on a visible 20 m by 20 m ground plane with z-up gravity. Use `Viper`, `ViperDCMotorControl`, and a piecewise-linear steering profile that starts at 0.02 s, peaks at pi/6 at 0.10 s, and returns to zero by 0.18 s. Support `--no-vis --duration --step --start-time --peak-time --end-time`, and print body count, contacts, chassis position, chassis_speed, max_chassis_speed, steering, max_steering, wheel0_ang_norm, rover_mass, and the steering profile label.",
        "think_steps": [
            "Create an NSC Bullet-contact system with a visible ground plane.",
            "Initialize the Viper rover and attach a ViperDCMotorControl driver.",
            "Compute steering from the specified piecewise-linear start, peak, and end times.",
            "Apply steering before each rover update in visual and no-vis runs.",
            "Print chassis motion, steering extrema, wheel angular speed, contacts, and rover mass.",
        ],
        "explanation": "This precise prompt fixes the steering ramp, so the no-vis report can verify both the commanded peak and resulting chassis motion.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000256_nl2code_precise_hmmwv_path_follower",
        "source_id": "pychrono_gold_rewrite_v1_000041_nl2code_hmmwv_path_follower",
        "prompt": "Create a headless-friendly PyChrono HMMWV path-following demo using `HMMWV_Full` with SMC contact, initial position [-50,0,0.7], TMeasy tires, a 300 m by 50 m rigid terrain patch, and `DoubleLaneChangePath`. Use `ChPathFollowerDriver` with target speed 12 m/s, lookahead 5.0 m, steering gains (0.8,0,0), and speed gains (0.4,0,0). Support `--no-vis --duration --step --target-speed`, and print mass, position, speed, max_speed, target_speed, throttle, max_throttle, steering, max_abs_steering, sentinel_target_gap, and controller settings.",
        "think_steps": [
            "Configure HMMWV_Full with SMC contact, AWD shafts, TMeasy tires, and mesh/primitives visualization.",
            "Add a rigid terrain patch and initialize a DoubleLaneChangePath.",
            "Use ChPathFollowerDriver with the specified target speed, lookahead, and gains.",
            "Synchronize and advance driver, terrain, and vehicle modules each step.",
            "Print vehicle state, driver inputs, speed extrema, sentinel-target gap, and controller settings.",
        ],
        "explanation": "The vehicle code is still runnable headlessly. The diagnostics expose the path follower's target and driver output rather than requiring a visual chase-camera check.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000257_nl2code_precise_hmmwv_tire_choice",
        "source_id": "pychrono_gold_rewrite_v1_000042_nl2code_hmmwv_tire_choice",
        "prompt": "Build a PyChrono HMMWV tire-model selection demo using `HMMWV_Full` with NSC contact, initial position [0,0,0.5], visible mesh vehicle parts, a 100 m by 100 m rigid terrain patch with friction 0.9 and restitution 0.01, and a `--tire-model` choice between `tmeasy` and `rigid` defaulting to `tmeasy`. Use driver inputs throttle=0.35, steering=0.08, braking=0.0 by default, support `--no-vis --duration --step --throttle --steering --braking`, and print tire_model, mass, position, speed, max_speed, throttle, steering, braking, terrain friction/restitution, contact method, and tire step.",
        "think_steps": [
            "Map the tire-model string to either TireModelType_TMEASY or TireModelType_RIGID.",
            "Initialize HMMWV_Full with NSC contact and visible mesh parts.",
            "Add a rigid terrain patch with friction 0.9 and restitution 0.01.",
            "Advance the vehicle with fixed driver inputs from argparse.",
            "Print selected tire model, vehicle state, inputs, terrain parameters, and tire step.",
        ],
        "explanation": "This record teaches a small but useful vehicle API choice: tire model selection changes the HMMWV configuration while keeping the same terrain and driver inputs.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000258_nl2code_precise_camera_sensor_filter_chain",
        "source_id": "pychrono_gold_rewrite_v1_000043_nl2code_camera_sensor_filter_chain",
        "prompt": "Create a PyChrono sensor demo with a fixed visible HMMWV chassis target, an orbiting `ChCameraSensor` at radius 10.0 m and orbit rate 0.5 rad/s, update rate 30 Hz, resolution 1280x720, FOV 1.408 rad, zero lag, and zero exposure time. Add point/area lighting and the filter chain constant-normal noise, RGBA8 access, grayscale, resize to 640x360, and R8 access. Support `--no-vis --duration --step`, and print camera_pose, orbit_angle, update_rate, expected_frames, resolution, resized resolution, fov, noise model, filter count, light count, target visual type, body count, and sensor count.",
        "think_steps": [
            "Create a fixed target body with an HMMWV mesh when available and a box fallback otherwise.",
            "Define the camera offset pose from orbit radius 10.0 m and orbit rate 0.5 rad/s.",
            "Build a ChSensorManager camera at 30 Hz, 1280x720, and FOV 1.408 for the visual path.",
            "Push the noise, RGBA, grayscale, resize, and R8 filters in that order.",
            "Print pose, frame estimate, resolution, filter/light summary, target visual, and counts in no-vis mode.",
        ],
        "explanation": "The no-vis path checks the sensor geometry and declared filter chain, while the visual path builds the real `ChCameraSensor` and filter pipeline.",
    },
]


def main() -> int:
    summary = write_precise_batch(
        source_path=SOURCE_PATH,
        out_path=OUT_PATH,
        summary_path=SUMMARY_PATH,
        script_dir=SCRIPT_DIR,
        specs=SPECS,
        batch_tier=BATCH_TIER,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
