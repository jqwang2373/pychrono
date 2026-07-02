#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from api_nl_writer_common import write_batch


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "batch_006_api_nl_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_006_api_nl_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_006"


DEMOS = [
    {
        "slug": "free_mass_constant_velocity",
        "source_file": "pychrono_demos/ports/mini_mass_point.py",
        "domain": "free_mass_point_constant_velocity",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"mass": 1.0, "initial_pos": [1.5, 1.0, 0], "initial_vel": [0.5, 0, 0], "gravity": [0, 0, 0], "dt": 0.001},
        "diagnostics": ["pos", "vel", "exact_x", "x_error", "speed", "mass", "bodies", "links"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "radius": 0.06, "initial_position": [1.5, 1.0, 0], "initial_velocity": [0.5, 0, 0], "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "reference_rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "thin gray constant-velocity reference"},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "velocity", "exact_x=x0+vx0*t", "x_error", "speed", "body_count", "link_count"],
        },
        "weak_request": "Can you make a tiny PyChrono free-mass demo that checks constant-velocity motion without constraints or gravity?",
        "precise_request": "Create a zero-gravity PyChrono baseline with one visible 1 kg sphere at [1.5, 1.0, 0] and initial velocity [0.5, 0, 0], plus a fixed visual rail for scale. Do not add links or loads. Support `--no-vis --duration --step` and print position, velocity, exact_x=x0+vx0*t, x_error, speed, mass, body count, and link count.",
    },
    {
        "slug": "prismatic_mass_1d",
        "source_file": "pychrono_demos/ports/mini_mass_1d.py",
        "domain": "prismatic_mass_1d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic"],
        "constants": {"mass": 1.0, "initial_x": 1.5, "initial_vx": 0.5, "gravity": [0, 0, 0], "dt": 0.001},
        "diagnostics": ["x", "vx", "exact_x", "x_error", "y", "z", "mass", "bodies", "links"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "slider", "api": "ChBodyEasyBox", "mass": 1.0, "initial_position": [1.5, 0, 0], "initial_velocity": [0.5, 0, 0], "visual": {"shape": "box", "color": "blue"}},
                {"name": "guide_rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "x-axis rail"},
            ],
            "links": [{"name": "x_prismatic_guide", "api": "ChLinkLockPrismatic", "between": ["ground", "slider"], "axis": "x"}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["x", "vx", "exact_x=x0+vx0*t", "x_error", "y_drift", "z_drift", "body_count", "link_count"],
        },
        "weak_request": "Can you make a PyChrono one-dimensional mass baseline with a prismatic guide and an exact constant-velocity check?",
        "precise_request": "Build a zero-gravity PyChrono 1D mass baseline: a visible 1 kg box starts at x=1.5 m with vx=0.5 m/s and is constrained along x by `ChLinkLockPrismatic`. Add a fixed guide rail visual, support `--no-vis --duration --step`, and print x, vx, exact_x=x0+vx0*t, x_error, y/z drift, mass, body count, and link count.",
    },
    {
        "slug": "shaft_rotor_constant_speed",
        "source_file": "pychrono_demos/ports/mini_rotational_mass_1d.py",
        "domain": "shaft_rotational_mass_1d",
        "api_tags": ["ChSystemNSC", "ChShaft", "ChBody", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"inertia": 1.0, "initial_angle": 1.5, "initial_omega": 0.5, "dt": 0.001},
        "diagnostics": ["angle", "omega", "exact_angle", "angle_error", "wrapped_angle", "inertia", "shafts", "visual_bodies"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "shafts": [{"name": "rotor_shaft", "api": "ChShaft", "inertia": 1.0, "initial_angle": 1.5, "initial_omega": 0.5}],
            "visual_bodies": [
                {"name": "rotor_visual", "api": "ChBody", "fixed": True, "visual": [{"api": "ChVisualShapeCylinder", "role": "rotor disk"}, {"api": "ChVisualShapeBox", "role": "angle marker"}], "driven_by": "rotor_shaft angle"}
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle", "omega", "exact_angle=theta0+omega0*t", "angle_error", "wrapped_angle", "shaft_count", "visual_body_count"],
        },
        "weak_request": "Can you make a PyChrono shaft-inertia baseline with a rotor visual and a headless exact-angle check?",
        "precise_request": "Create a PyChrono rotational 1D baseline using `ChShaft` with inertia 1.0 kg m^2, initial angle 1.5 rad, and angular speed 0.5 rad/s. Add a visible rotor body with a disk and marker that follows the shaft angle, support `--no-vis --duration --step`, and print angle, omega, exact_angle=theta0+omega0*t, angle error, wrapped angle, shaft count, and visual-body count.",
    },
    {
        "slug": "mass_proportional_gravity",
        "source_file": "pychrono_demos/ports/mini_load_mass_proportional.py",
        "domain": "mass_proportional_gravity_load",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetGravitationalAcceleration"],
        "constants": {"mass": 2.0, "initial_pos": [1, 0, 0], "acceleration_z": -9.81, "dt": 0.0001},
        "diagnostics": ["pos", "vel", "exact_z", "z_error", "exact_vz", "vz_error", "mass", "acceleration_z", "force_z"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]},
            "bodies": [
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 2.0, "initial_position": [1, 0, 0], "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "reference_marker", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "small ground marker"},
            ],
            "simulation": {"dt": 0.0001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "velocity", "exact_z=0.5*a*t^2", "z_error", "exact_vz=a*t", "vz_error", "force_z=m*a"],
        },
        "weak_request": "Can you make a PyChrono demo where a 2 kg mass gets a mass-proportional downward acceleration and the headless output checks the exact z motion?",
        "precise_request": "Build a PyChrono gravity-load baseline with one visible 2 kg sphere initially at [1, 0, 0] and system acceleration [0, 0, -9.81]. Add a simple fixed reference marker, support `--no-vis --duration --step`, and print position, velocity, exact_z=0.5*a*t^2, z_error, exact_vz=a*t, vz_error, mass, acceleration_z, and force_z=m*a.",
    },
    {
        "slug": "planar_mass_point",
        "source_file": "pychrono_demos/ports/mini_mass_point_2d.py",
        "domain": "planar_mass_point_2d",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPlanar", "ChBodyEasyBox"],
        "constants": {"mass": 1.0, "initial_pos": [1.5, 1.0, 0], "initial_vel": [0.5, 0, 0], "dt": 0.001},
        "diagnostics": ["pos", "vel", "exact_x", "x_error", "z_plane_error", "speed_xy", "mass", "bodies", "links"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "point_mass", "api": "ChBodyEasySphere", "mass": 1.0, "initial_position": [1.5, 1.0, 0], "initial_velocity": [0.5, 0, 0], "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "xy_plane_visual", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "thin xy plane cue"},
            ],
            "links": [{"api": "ChLinkLockPlanar", "between": ["ground", "point_mass"], "plane": "xy"}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "velocity", "exact_x", "x_error", "z_plane_error", "speed_xy", "body_count", "link_count"],
        },
        "weak_request": "Can you make a PyChrono 2D mass-point baseline that stays in the xy plane and prints the exact x-motion error?",
        "precise_request": "Create a zero-gravity PyChrono planar mass-point baseline: a visible 1 kg sphere starts at [1.5, 1.0, 0] with velocity [0.5, 0, 0] and is constrained to the xy plane by `ChLinkLockPlanar`. Add a thin plane visual, support `--no-vis --duration --step`, and print position, velocity, exact x, x error, z-plane error, xy speed, mass, body count, and link count.",
    },
    {
        "slug": "planar_rigid_body",
        "source_file": "pychrono_demos/ports/mini_rigid_body_2d.py",
        "domain": "planar_rigid_body_2d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "QuatFromAngleZ"],
        "constants": {"mass": 1.0, "initial_x": 1.5, "initial_y": 1.0, "initial_vx": 0.5, "initial_theta": "pi/4", "initial_omega_z": "0.75*pi", "dt": 0.001},
        "diagnostics": ["pos", "vel", "exact_x", "x_error", "theta_unwrapped", "wrapped_rz", "omega_z", "theta_wrapped_error"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "planar_box", "api": "ChBodyEasyBox", "mass": 1.0, "initial_position": [1.5, 1.0, 0], "initial_velocity": [0.5, 0, 0], "initial_rotation": "QuatFromAngleZ(pi/4)", "initial_omega_z": "0.75*pi", "visual": "box with asymmetric sphere marker"},
                {"name": "spin_marker", "api": "ChVisualShapeSphere", "attached_to": "planar_box", "purpose": "make z spin visible"},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "velocity", "exact_x", "x_error", "theta_unwrapped", "wrapped_rz", "omega_z", "theta_wrapped_error"],
        },
        "weak_request": "Can you make a PyChrono planar rigid-body baseline that translates and spins with constant velocity, with a headless exact-state check?",
        "precise_request": "Build a zero-gravity PyChrono planar rigid-body baseline with a visible 1 kg box at x=1.5, y=1.0, vx=0.5, initial yaw pi/4, and initial omega_z=0.75*pi. Add an asymmetric marker so the spin is visible, support `--no-vis --duration --step`, and print position, velocity, exact x, x error, unwrapped theta, wrapped rotation z, omega_z, and wrapped angle error.",
    },
    {
        "slug": "coordinate_motor_offset",
        "source_file": "pychrono_demos/ports/mini_coordinate_constraint.py",
        "domain": "coordinate_motor_offset",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkMotorLinearPosition", "ChFunctionInterp", "ChBodyEasyBox"],
        "constants": {"mass": 5.0, "offset": 0.1, "gravity": [0, 0, 0], "dt": 0.001},
        "diagnostics": ["coordinate", "command", "tracking_error", "offset_amplitude", "mass", "bodies", "links"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "driven_mass", "api": "ChBodyEasySphere", "mass": 5.0, "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "rail_visual", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "linear guide cue"},
            ],
            "links": [{"api": "ChLinkMotorLinearPosition", "between": ["ground", "driven_mass"], "axis": "x", "motion_function": {"api": "ChFunctionInterp", "offset_amplitude": 0.1}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["actual_coordinate", "commanded_coordinate", "tracking_error", "offset_amplitude", "mass", "body_count", "link_count"],
        },
        "weak_request": "Can you build a small PyChrono demo where a mass is prescribed along x by a smooth coordinate command and print tracking error headlessly?",
        "precise_request": "Create a zero-gravity PyChrono coordinate-motor demo with a visible 5 kg sphere driven along x by `ChLinkMotorLinearPosition`. Use a `ChFunctionInterp` command with 0.1 m offset amplitude, add a fixed rail visual, support `--no-vis --duration --step`, and print actual coordinate, commanded coordinate, tracking error, offset amplitude, mass, body count, and link count.",
    },
    {
        "slug": "cartesian_bushing",
        "source_file": "pychrono_demos/ports/mini_cartesian_spring_damper.py",
        "domain": "cartesian_bushing_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkBushing", "ChMatrix66d", "ChForce", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"mass": 5.0, "anchor": [1, 1, 0], "stiffness": 5000.0, "damping_y": 250.0, "load_y": -5.0, "dt": 0.001},
        "diagnostics": ["disp", "vel", "static_y", "bushing_force", "kxyz", "damping_y", "load_y", "visual_spring_length"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "initial_position": [1, 1, 0], "visual": {"shape": "sphere", "color": "blue"}},
            ],
            "links": [
                {"api": "ChLinkBushing", "between": ["ground", "mass"], "anchor": [1, 1, 0], "translational_stiffness": [5000, 5000, 5000], "damping_y": 250.0},
                {"api": "ChLinkTSDA", "between": ["ground", "mass"], "purpose": "coil visualization aligned with bushing span", "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "loads": [{"api": "ChForce", "target": "mass", "direction": "y", "magnitude": -5.0}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["displacement", "velocity", "static_y=F/k", "bushing_force", "stiffness_vector", "damping_y", "load_y", "visual_spring_length"],
        },
        "weak_request": "Can you make a PyChrono Cartesian spring-damper demo where a mass is held by a 3D bushing, pulled down by a small force, and shown with a coil visual?",
        "precise_request": "Build a zero-gravity PyChrono Cartesian bushing demo with a visible 5 kg sphere at anchor [1, 1, 0], a `ChLinkBushing` with translational stiffness [5000, 5000, 5000] N/m and y damping 250 Ns/m, plus a -5 N y load. Add a `ChLinkTSDA` only as a coil visualization of the bushing span, support `--no-vis --duration --step`, and print displacement, velocity, static_y=F/k, bushing force, stiffness values, damping_y, load_y, and visual spring length.",
    },
    {
        "slug": "nonlinear_coordinate_spring",
        "source_file": "pychrono_demos/ports/mini_coordinate_spring_damper.py",
        "domain": "nonlinear_coordinate_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ForceFunctor", "ChVisualShapeSpring", "ChForce"],
        "constants": {"mass": 5.0, "stiffness": 5000.0, "damping": 80.0, "load": 1.0, "dt": 0.001},
        "diagnostics": ["x", "vx", "spring_length", "spring_force", "analytic_force", "load", "k_linear", "k_cubic", "damping"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "x guide"},
            ],
            "links": [
                {"api": "ChLinkLockPrismatic", "between": ["ground", "mass"], "axis": "x"},
                {"api": "ChLinkTSDA", "between": ["ground", "mass"], "force": {"api": "ForceFunctor", "law": "linear + cubic spring + damping"}, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "loads": [{"api": "ChForce", "target": "mass", "direction": "x", "magnitude": 1.0}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["x", "vx", "spring_length", "spring_force", "analytic_force", "load", "linear_stiffness", "cubic_stiffness", "damping", "visual_spring_length"],
        },
        "weak_request": "Can you build a PyChrono one-axis mass with a nonlinear coordinate spring force and a coil visualization, then print the force check headlessly?",
        "precise_request": "Create a zero-gravity PyChrono one-axis nonlinear spring demo: a visible 5 kg sphere constrained along x by `ChLinkLockPrismatic`, connected to ground by `ChLinkTSDA` with a custom `ForceFunctor` containing linear, cubic, and damping terms, and pulled by a 1 N x load. Render the spring as a `ChVisualShapeSpring` coil, support `--no-vis --duration --step`, and print x, vx, spring length, link force, analytic force, load, linear/cubic stiffness terms, damping, visual spring length, body count, and link count.",
    },
    {
        "slug": "rigid_body_bushing_launch",
        "source_file": "pychrono_demos/ports/mini_rigid_body_spring_damper.py",
        "domain": "rigid_body_bushing_launch",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"mass": 1.0, "initial_vy": 1000.0, "stiffness": 500.0, "damping_y": 5.0, "dt": 0.0001},
        "diagnostics": ["y", "vy", "bushing_force_y", "energy_proxy", "k", "damping_y", "initial_vy", "visual_spring_length"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "box", "api": "ChBodyEasyBox", "mass": 1.0, "initial_velocity": [0, 1000.0, 0], "visual": {"shape": "box", "color": "blue"}},
            ],
            "links": [
                {"api": "ChLinkBushing", "between": ["ground", "box"], "translational_stiffness_y": 500.0, "damping_y": 5.0},
                {"api": "ChLinkTSDA", "between": ["ground", "box"], "purpose": "coil visualization of bushing stretch", "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "simulation": {"dt": 0.0001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["y", "vy", "bushing_force_y", "energy_proxy", "stiffness_y", "damping_y", "initial_vy", "visual_spring_length"],
        },
        "weak_request": "Can you make a PyChrono rigid-body bushing demo where a box is launched fast in y and the bushing force is checked headlessly?",
        "precise_request": "Build a zero-gravity PyChrono bushing stress test with a visible 1 kg box launched at vy=1000 m/s. Restrain it with `ChLinkBushing` using y stiffness 500 N/m and y damping 5 Ns/m, add a `ChLinkTSDA` coil visual for the bushing span, use a small default step around 0.0001 s, support `--no-vis --duration --step`, and print y, vy, bushing force y, energy proxy, stiffness, damping_y, initial_vy, visual spring length, body count, and link count.",
    },
]


def main() -> int:
    summary = write_batch(
        out_path=OUT_PATH,
        summary_path=SUMMARY_PATH,
        demos=DEMOS,
        start_index=104,
        batch_tier=BATCH_TIER,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
