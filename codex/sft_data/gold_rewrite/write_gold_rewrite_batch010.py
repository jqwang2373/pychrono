#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from precise_nl2code_writer_common import write_precise_batch


ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = ROOT / "codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1.jsonl"
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_010_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_010_nl2code_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_010"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000226_nl2code_precise_coordinate_motor_offset",
        "source_id": "pychrono_gold_rewrite_v1_000011_nl2code_coordinate_motor_offset",
        "prompt": "Create a zero-gravity PyChrono coordinate-motor demo with a visible 5 kg sphere driven along x by `ChLinkMotorLinearPosition`. Use a smooth `ChFunctionInterp` command with 0.1 m offset amplitude, add a fixed rail visual, support `--no-vis --duration --step`, and print actual coordinate, commanded coordinate, tracking error, offset amplitude, mass, body count, and link count.",
        "think_steps": [
            "Use ChSystemNSC with gravity disabled and a fixed ground reference.",
            "Create a visible 5 kg sphere and a rail cue so the prescribed x motion is readable.",
            "Drive the body through ChLinkMotorLinearPosition with a ChFunctionInterp command, not by setting position manually.",
            "Use offset amplitude 0.1 m and compute tracking_error as actual coordinate minus command.",
            "Print command, coordinate, tracking error, amplitude, mass, and object counts in --no-vis mode.",
        ],
        "explanation": "This precise record grounds prescribed translation in the motor link API. The headless output checks the motor command rather than just the body's final position.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000227_nl2code_precise_torsional_spring_damper",
        "source_id": "pychrono_gold_rewrite_v1_000012_nl2code_torsional_spring_damper",
        "prompt": "Build a zero-gravity PyChrono revolute arm with `ChLinkLockRevolute` about z and a `ChLinkRSDA` torsional spring-damper using k=2000 N m/rad and c=20 N m s/rad. Apply a constant 1 N m z torque, add a visible arm and rotational-spring visual, support `--no-vis --duration --step`, and print angle_z, omega_z, spring torque, applied torque, static_angle=T/k, stiffness, damping, body count, and link count.",
        "think_steps": [
            "Use ChLinkLockRevolute to define the arm's single z-axis rotational degree of freedom.",
            "Attach ChLinkRSDA for the torsional spring-damper with k=2000 and c=20.",
            "Apply a constant 1 N m torque so the static angle scale is T/k.",
            "Use a rotational spring visual instead of a rod so the compliant element is understandable.",
            "Print angle, omega, spring torque, applied torque, static angle, k, c, and object counts.",
        ],
        "explanation": "The revolute joint handles kinematics while `ChLinkRSDA` supplies rotational compliance. The no-vis diagnostic reports the torque balance scale explicitly.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000228_nl2code_precise_cartesian_bushing",
        "source_id": "pychrono_gold_rewrite_v1_000013_nl2code_cartesian_bushing",
        "prompt": "Build a zero-gravity PyChrono Cartesian bushing demo with a visible 5 kg sphere at anchor [1, 1, 0], a `ChLinkBushing` with translational stiffness [5000, 5000, 5000] N/m and y damping 250 Ns/m, plus a -5 N y load. Add a `ChLinkTSDA` only as a coil visualization of the bushing span, support `--no-vis --duration --step`, and print displacement, velocity, static_y=F/k, bushing force, stiffness values, damping_y, load_y, visual spring length, body count, and link count.",
        "think_steps": [
            "Use the bushing as the physical 3D Cartesian spring-damper, with the anchor at [1,1,0].",
            "Give the visible sphere mass 5 kg and apply a -5 N y force.",
            "Set translational stiffness to 5000 N/m in each axis and y damping to 250 Ns/m.",
            "Add a TSDA with ChVisualShapeSpring only as a coil visual cue for the bushing span.",
            "Print displacement, velocity, bushing force, static_y=F/k, load, damping, and visual length.",
        ],
        "explanation": "This example separates the physical bushing from the coil visual. The TSDA exists to make the compliant span visible, while `ChLinkBushing` provides the force reported in no-vis mode.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000229_nl2code_precise_nonlinear_coordinate_spring",
        "source_id": "pychrono_gold_rewrite_v1_000014_nl2code_nonlinear_coordinate_spring",
        "prompt": "Create a zero-gravity PyChrono one-axis nonlinear spring demo: a visible 5 kg sphere constrained along x by `ChLinkLockPrismatic`, connected to ground by `ChLinkTSDA` with a custom `ForceFunctor` containing linear, cubic, and damping terms, and pulled by a 1 N x load. Render the spring as a `ChVisualShapeSpring` coil, support `--no-vis --duration --step`, and print x, vx, spring length, link force, analytic force, load, linear/cubic stiffness terms, damping, visual spring length, body count, and link count.",
        "think_steps": [
            "Use a prismatic guide to make x the only generalized coordinate.",
            "Connect the mass to ground with a TSDA whose force is supplied by a custom ForceFunctor.",
            "Include linear, cubic, and damping terms, then apply a 1 N x load.",
            "Render the compliant element as a coil with ChVisualShapeSpring.",
            "Print the link force and an analytic force from the same nonlinear law for validation.",
        ],
        "explanation": "This precise prompt asks for the nonlinear spring law directly. The generated code keeps the visual spring tied to the same coordinate checked by the force diagnostic.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000230_nl2code_precise_rigid_body_bushing_launch",
        "source_id": "pychrono_gold_rewrite_v1_000015_nl2code_rigid_body_bushing_launch",
        "prompt": "Build a zero-gravity PyChrono bushing stress test with a visible 1 kg box launched at vy=1000 m/s. Restrain it with `ChLinkBushing` using y stiffness 500 N/m and y damping 5 Ns/m, add a `ChLinkTSDA` coil visual for the bushing span, use a small default step around 0.0001 s, support `--no-vis --duration --step`, and print y, vy, bushing force y, energy proxy, stiffness, damping_y, initial_vy, visual spring length, body count, and link count.",
        "think_steps": [
            "Use a visible 1 kg box with a deliberately large initial y velocity.",
            "Restrain the box with ChLinkBushing using y stiffness 500 N/m and damping 5 Ns/m.",
            "Use a small step because the initial velocity is intentionally aggressive.",
            "Add a ChVisualShapeSpring coil through a TSDA visual cue for the bushing span.",
            "Print y, vy, bushing force, energy proxy, parameters, visual length, and object counts.",
        ],
        "explanation": "The bushing launch is a stress-test style example, so the prompt fixes the large initial velocity and small step. The no-vis output focuses on force and energy scale.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000231_nl2code_precise_tiny_force_mass",
        "source_id": "pychrono_gold_rewrite_v1_000016_nl2code_tiny_force_mass",
        "prompt": "Build a zero-gravity PyChrono mass-point demo with a visible 10 kg sphere starting at x=-0.8 m and a constant 0.001 N x-force applied with `ChForce` and `ChFunctionConst`. Add a fixed scale rail visual, support `--no-vis --duration --step`, and print x, vx, exact x/vx from a=F/m, x/vx errors, max errors, force, mass, acceleration, body count, and link count.",
        "think_steps": [
            "Use one visible mass in zero gravity so the tiny x force is the only acceleration source.",
            "Apply a constant ChForce of 0.001 N to a 10 kg body using ChFunctionConst.",
            "Add a rail visual because the displacement over a short run is small.",
            "Use a=F/m, x=x0+0.5*a*t^2, and vx=a*t as exact references.",
            "Print instantaneous and maximum x/vx errors plus force, mass, acceleration, and counts.",
        ],
        "explanation": "This is a numerical-check-heavy example: the visual motion is tiny, so the exact constant-acceleration diagnostic carries the training signal.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000232_nl2code_precise_rolling_disc_contact",
        "source_id": "pychrono_gold_rewrite_v1_000017_nl2code_rolling_disc_contact",
        "prompt": "Create a PyChrono NSC contact demo with a thin `ChBodyEasyCylinder` wheel of radius 0.2 m and width 0.02 m rolling on a `ChBodyEasyBox` ground plane. Configure contact material rolling and spinning friction, initialize angular velocity so `-R*omega_x` can be compared with x speed, support `--no-vis --duration --step`, and print position, velocity, omega, rolling speed, slip error, contact count, radius, and width.",
        "think_steps": [
            "Use a visible thin cylinder for the wheel and a fixed box for the ground plane.",
            "Enable contact with NSC material settings including rolling and spinning friction.",
            "Initialize angular velocity so rolling speed -R*omega_x can be compared with translational speed.",
            "Use the contact system to report whether the wheel is actually touching the plane.",
            "Print position, velocity, omega, rolling speed, slip error, contact count, radius, and width.",
        ],
        "explanation": "This record specifies a contact model rather than a kinematic wheel drawing. The slip diagnostic ties the visual rolling motion to a measurable relation.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000233_nl2code_precise_planar_joint_tsda",
        "source_id": "pychrono_gold_rewrite_v1_000018_nl2code_planar_joint_tsda",
        "prompt": "Create a PyChrono planar-joint demo with a visible box starting at [-1.25, -0.75, 0.1], constrained by `ChLinkLockPlanar` to the xy plane, and attached to a fixed anchor by `ChLinkTSDA` with rest length 1.9 m, k=100 N/m, and c=5 Ns/m. Render the spring with `ChVisualShapeSpring`, support `--no-vis --duration --step`, and print body position/speed, planar violation, max abs z, spring length/velocity/force, and whether the spring visual is present.",
        "think_steps": [
            "Use ChLinkLockPlanar to enforce the sliding plane and a visible plate as a cue.",
            "Place the visible box at [-1.25,-0.75,0.1] and attach it to a fixed anchor.",
            "Use ChLinkTSDA with rest length 1.9 m, k=100 N/m, and c=5 Ns/m.",
            "Attach ChVisualShapeSpring to the TSDA so the spring is shown as a coil.",
            "Print planar violation and spring force metrics to verify both the constraint and the compliant element.",
        ],
        "explanation": "The prompt makes both parts explicit: planar constraint for allowed motion and TSDA for spring force. The coil visual is attached to the TSDA, not drawn as a rigid bar.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000234_nl2code_precise_distance_pendulum",
        "source_id": "pychrono_gold_rewrite_v1_000019_nl2code_distance_pendulum",
        "prompt": "Create a PyChrono distance-constraint pendulum under gravity with a visible 2.5 kg sphere of radius 0.055 m held exactly 0.8 m from a fixed anchor by `ChLinkDistance`. Add a visible anchor marker and length cue, support `--no-vis --duration --step`, and print position, speed, angle, distance, length error, max length error, min y, max speed, energy proxy, length, mass, body count, and link count.",
        "think_steps": [
            "Use ChLinkDistance for a rigid pendulum length rather than a spring.",
            "Create a visible 2.5 kg bob and visible fixed anchor marker under gravity.",
            "Set target length to 0.8 m and use a thin cue only for visualization.",
            "Track distance and max_length_error to verify the fixed-length constraint.",
            "Print angle, speed, min y, max speed, energy proxy, length, mass, and counts.",
        ],
        "explanation": "This precise record distinguishes a distance-constraint pendulum from a spring pendulum. The length error is the primary no-vis correctness check.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000235_nl2code_precise_stiff_spring_pendulum",
        "source_id": "pychrono_gold_rewrite_v1_000020_nl2code_stiff_spring_pendulum",
        "prompt": "Build a PyChrono spring pendulum under gravity 9.81 m/s^2 with a visible 2.5 kg bob attached to a fixed anchor by `ChLinkTSDA`. Use rest length 0.8 m, spring coefficient 4000 N/m, damping 200 Ns/m, and render the compliant element with `ChVisualShapeSpring` as a coil. Support `--no-vis --duration --step` and print spring length, stretch, spring force, bob position, and speed.",
        "think_steps": [
            "Use a TSDA spring-damper, not a distance constraint, so the pendulum length is compliant.",
            "Set mass=2.5 kg, gravity=9.81 m/s^2, rest length=0.8 m, k=4000 N/m, and c=200 Ns/m.",
            "Create visible anchor and bob bodies and render the TSDA with ChVisualShapeSpring.",
            "Use the no-vis diagnostic to report stretch and spring force directly.",
            "Print bob position and speed so the spring-pendulum motion is still observable headlessly.",
        ],
        "explanation": "The request fixes the stiff spring parameters and makes the coil visualization mandatory. The output reports stretch and force, which are the important quantities for a compliant pendulum.",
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
