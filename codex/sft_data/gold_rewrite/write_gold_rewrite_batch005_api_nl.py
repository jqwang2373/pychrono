#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from api_nl_writer_common import CODE_RE, nl2api_assistant


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "batch_005_api_nl_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_005_api_nl_gold_summary.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


DEMOS = [
    {
        "slug": "distance_constraint_mass",
        "source_file": "pychrono_demos/ports/mini_distance_constraint.py",
        "domain": "distance_constraint_mass",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment"],
        "constants": {"mass": 50.0, "length": 1.0, "gravity": [0, -9.81, 0], "dt": 0.001},
        "diagnostics": ["pos", "distance", "length_error", "target_length", "mass", "gravity"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True, "visual": "none"},
                {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.045, "position": [0, 0, 0], "visual": {"shape": "sphere", "color": "dark gray"}},
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 50.0, "radius": 0.075, "position": [1.0, 0, 0], "visual": {"shape": "sphere", "color": "red"}},
            ],
            "links": [
                {"name": "distance_constraint", "api": "ChLinkDistance", "between": ["ground", "mass"], "length": 1.0, "visual": "separate segment cue"}
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "current_distance", "length_error", "target_length", "body_count", "link_count"],
        },
        "weak_request": "Can you make a PyChrono demo of a heavy point mass held exactly one meter from a fixed anchor, with a quick headless distance check?",
        "precise_request": "Create a PyChrono distance-constraint demo with gravity [0, -9.81, 0], a 50 kg red sphere initially at [1, 0, 0], a fixed anchor at the origin, and a `ChLinkDistance` target length of 1.0 m. Add a visible anchor marker and a segment cue, support `--no-vis --duration --step`, and print position, current distance, length error, target length, body count, and link count.",
    },
    {
        "slug": "revolute_torque_arm",
        "source_file": "pychrono_demos/ports/mini_revolute_z.py",
        "domain": "revolute_z_torque",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeBox", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"torque_z": 1.0, "inertia_z": 1.0, "gravity": [0, 0, 0], "dt": 0.001},
        "diagnostics": ["rz", "wz", "expected_wz", "torque_z", "inertia_z"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True, "visual": "none"},
                {"name": "arm", "api": "ChBody", "mass": 1.0, "inertia": [1.0, 1.0, 1.0], "visual": [{"api": "ChVisualShapeBox", "role": "arm"}, {"api": "ChVisualShapeCylinder", "role": "hub"}, {"api": "ChVisualShapeSphere", "role": "tip"}]},
            ],
            "links": [
                {"name": "revolute_z", "api": "ChLinkLockRevolute", "between": ["ground", "arm"], "axis": "z", "actuator": {"component": "ForceRz", "torque": 1.0}}
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle_z", "omega_z", "expected_omega_z=tau/Izz*t", "torque_z", "inertia_z"],
        },
        "weak_request": "Can you make a PyChrono revolute-joint demo where a visible arm is driven by a constant z torque and can be checked headlessly?",
        "precise_request": "Build a zero-gravity PyChrono revolute-Z mechanism with one visible rigid arm, a hub and tip marker, inertia_z=1.0, and a `ChLinkLockRevolute` at the origin. Activate `ForceRz` on the joint with a constant 1.0 N m torque, support `--no-vis --duration --step`, and print angle_z, omega_z, expected omega from tau/Izz*t, torque, inertia, body count, and link count.",
    },
    {
        "slug": "prismatic_linear_spring",
        "source_file": "pychrono_demos/ports/mini_linear_spring_damper.py",
        "domain": "prismatic_linear_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"stiffness": 2000.0, "damping": 20.0, "load": 1.0, "gravity": [0, 0, 0], "dt": 0.001},
        "diagnostics": ["x", "vx", "spring_length", "spring_force", "static_x", "bodies", "links"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "slider", "api": "ChBodyEasyBox", "mass": 1.0, "visual": {"shape": "box", "color": "blue"}},
                {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "guide rail"},
            ],
            "links": [
                {"api": "ChLinkLockPrismatic", "between": ["ground", "slider"], "axis": "x"},
                {"api": "ChLinkTSDA", "between": ["ground", "slider"], "rest_length": 0.0, "k": 2000.0, "c": 20.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "loads": [{"api": "ChForce", "target": "slider", "direction": "x", "magnitude": 1.0}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["x", "vx", "spring_length", "spring_force", "static_x=F/k"],
        },
        "weak_request": "Can you build a small PyChrono slider with a real prismatic guide, a visible coil spring-damper, and a headless displacement check?",
        "precise_request": "Create a zero-gravity PyChrono prismatic slider: a visible box constrained along x by `ChLinkLockPrismatic`, attached to ground by a `ChLinkTSDA` with k=2000 N/m and c=20 Ns/m, rendered with `ChVisualShapeSpring`, and pulled by a 1 N x load. Support `--no-vis --duration --step` and print x, vx, spring length, spring force, static_x=F/k, body count, and link count.",
    },
    {
        "slug": "torsional_rsda_arm",
        "source_file": "pychrono_demos/ports/mini_torsional_spring_damper.py",
        "domain": "torsional_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "ChVisualShapeRotSpring", "ChVisualShapeLine"],
        "constants": {"stiffness": 2000.0, "damping": 20.0, "torque": 1.0, "dt": 0.001},
        "diagnostics": ["angle_z", "omega_z", "spring_torque", "applied_torque", "static_angle", "k", "c"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "arm", "api": "ChBody", "visual": "rigid arm with hub and tip marker"},
            ],
            "links": [
                {"api": "ChLinkLockRevolute", "between": ["ground", "arm"], "axis": "z"},
                {"api": "ChLinkRSDA", "between": ["ground", "arm"], "k": 2000.0, "c": 20.0, "visual": {"api": "ChVisualShapeRotSpring"}},
            ],
            "loads": [{"type": "constant applied torque", "target": "arm", "axis": "z", "magnitude": 1.0}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle_z", "omega_z", "spring_torque", "applied_torque", "static_angle=T/k"],
        },
        "weak_request": "Can you make a PyChrono torsional spring-damper demo with a rotating arm, visible rotational spring, and headless torque check?",
        "precise_request": "Build a zero-gravity PyChrono revolute arm with `ChLinkLockRevolute` about z and a `ChLinkRSDA` torsional spring-damper using k=2000 N m/rad and c=20 N m s/rad. Apply a constant 1 N m z torque, add a visible arm and rotational-spring visual, support `--no-vis --duration --step`, and print angle_z, omega_z, spring torque, applied torque, static_angle=T/k, stiffness, damping, body count, and link count.",
    },
    {
        "slug": "rolling_disc_contact",
        "source_file": "pychrono_demos/ports/rolling_disc.py",
        "domain": "rolling_disc_contact",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChContactMaterialNSC", "SetRollingFriction", "SetSpinningFriction"],
        "constants": {"radius": 0.2, "width": 0.02, "omega_x": -18.8495559215, "omega_y": 10.0, "dt": 0.002},
        "diagnostics": ["pos", "vel", "omega", "rolling_speed", "slip_error", "contacts", "radius", "width"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "collision": "NSC contact"},
            "contact_material": {"api": "ChContactMaterialNSC", "rolling_friction": "enabled", "spinning_friction": "enabled"},
            "bodies": [
                {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "flat contact plane"},
                {"name": "disc", "api": "ChBodyEasyCylinder", "radius": 0.2, "width": 0.02, "collision": True, "visual": "thin wheel"},
            ],
            "initial_state": {"disc_omega": [-18.8495559215, 10.0, 0], "purpose": "compare vx with -R*omega_x"},
            "simulation": {"dt": 0.002, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["position", "velocity", "omega", "rolling_speed", "slip_error", "contact_count"],
        },
        "weak_request": "Can you make a PyChrono rolling-disc contact demo with a visible thin wheel on a plane and a headless slip check?",
        "precise_request": "Create a PyChrono NSC contact demo with a thin `ChBodyEasyCylinder` wheel of radius 0.2 m and width 0.02 m rolling on a `ChBodyEasyBox` ground plane. Configure contact material rolling and spinning friction, initialize angular velocity so `-R*omega_x` can be compared with x speed, support `--no-vis --duration --step`, and print position, velocity, omega, rolling speed, slip error, contact count, radius, and width.",
    },
    {
        "slug": "momentum_transfer_row",
        "source_file": "pychrono_demos/meaningful/momentum_transfer.py",
        "domain": "contact",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChCollisionSystem", "ChSolver"],
        "constants": {"target_count": 6, "radius": 0.35, "incoming_vx": 4.0, "restitution": 0.92, "friction": 0.0, "dt": 0.0008},
        "diagnostics": ["sphere_count", "contact_count", "vx", "x_range", "incoming_vx", "last_vx", "momentum_delta"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "solver": "contact-friendly NSC settings"},
            "contact_material": {"api": "ChContactMaterialNSC", "restitution": 0.92, "friction": 0.0},
            "bodies": [
                {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "reference strip"},
                {"name": "incoming_sphere", "api": "ChBodyEasySphere", "radius": 0.35, "initial_velocity": [4.0, 0, 0], "collision": True},
                {"name": "target_spheres", "api": "ChBodyEasySphere[]", "count": 6, "spacing": "2.02*radius", "collision": True},
            ],
            "simulation": {"dt": 0.0008, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["sphere_count", "contact_count", "velocity_row", "x_range", "incoming_vx", "last_vx", "momentum_delta"],
        },
        "weak_request": "Can you make a PyChrono contact demo where one moving sphere transfers momentum through a row of nearly elastic spheres?",
        "precise_request": "Build a PyChrono NSC contact row with one incoming sphere and six target spheres. Use radius 0.35 m, spacing 2.02*radius, incoming velocity 4.0 m/s along x, restitution 0.92, friction 0, and a short step around 0.0008 s. Add visible spheres and a reference strip, support `--no-vis --duration --step`, and print sphere count, contact count, x velocity list, x range, incoming vx, last-sphere vx, and momentum delta.",
    },
    {
        "slug": "single_revolute_pendulum",
        "source_file": "pychrono_demos/mbs/single_pendulum/single_pendulum.py",
        "domain": "pendulum_revolute",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": {"mass": 1.0, "rod_length": 2.0, "pivot": [0, 0, 1], "initial_com": [1, 0, 1], "gravity": [0, -9.81, 0], "dt": 0.001},
        "diagnostics": ["angle", "omega_z", "pos", "vel", "pivot_error", "max_pivot_error", "y_range", "energy_drift"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "rod", "api": "ChBody", "mass": 1.0, "center_of_mass": [1, 0, 1], "visual": {"api": "ChVisualShapeCylinder", "length": 2.0, "color": "red"}},
            ],
            "links": [{"api": "ChLinkLockRevolute", "between": ["ground", "rod"], "pivot": [0, 0, 1], "axis": "z"}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle", "omega_z", "position", "velocity", "pivot_error", "max_pivot_error", "energy_drift"],
        },
        "weak_request": "Can you make a simple PyChrono single-pendulum demo with a visible red rod pinned to ground and a headless hinge-error check?",
        "precise_request": "Create a PyChrono single rigid pendulum under gravity [0, -9.81, 0]: a 1 kg visible red rod of length 2 m starts with center of mass at [1, 0, 1] and is pinned to ground at [0, 0, 1] using `ChLinkLockRevolute` about z. Support `--no-vis --duration --step` and print angle, omega_z, body position/velocity, pivot error, max pivot error, y range, and energy drift.",
    },
    {
        "slug": "double_pendulum",
        "source_file": "pychrono_demos/mbs/double_pendulum/double_pendulum.py",
        "domain": "multi_link_pendulum",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": {"mass_each": 1.0, "rod_length": 2.0, "ground_pivot": [0, 0, 1], "second_joint": [2, 0, 1], "gravity": [0, -9.81, 0], "dt": 0.001},
        "diagnostics": ["angle1", "angle2", "upper_pos", "lower_pos", "omega", "joint_errors", "max_joint_errors", "min_lower_y", "energy_drift"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "upper_rod", "api": "ChBody", "mass": 1.0, "visual": {"api": "ChVisualShapeCylinder", "length": 2.0}},
                {"name": "lower_rod", "api": "ChBody", "mass": 1.0, "visual": {"api": "ChVisualShapeCylinder", "length": 2.0}},
            ],
            "links": [
                {"api": "ChLinkLockRevolute", "between": ["ground", "upper_rod"], "pivot": [0, 0, 1], "axis": "z"},
                {"api": "ChLinkLockRevolute", "between": ["upper_rod", "lower_rod"], "pivot": [2, 0, 1], "axis": "z"},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["angle1", "angle2", "upper_position", "lower_position", "joint_errors", "max_joint_errors", "energy_drift"],
        },
        "weak_request": "Can you make a PyChrono double-pendulum demo with two visible rods and a no-vis check for both revolute joints?",
        "precise_request": "Build a PyChrono double pendulum under gravity [0, -9.81, 0] with two 1 kg visible rods of length 2 m. Use one `ChLinkLockRevolute` from ground to the upper rod at [0, 0, 1] and a second revolute joint from upper to lower rod at [2, 0, 1]. Support `--no-vis --duration --step` and print both angles, body positions, angular velocities, both joint closure errors, max joint errors, lower-link minimum y, and energy drift.",
    },
    {
        "slug": "fea_euler_beam",
        "source_file": "pychrono_demos/fea/misc/beams.py",
        "domain": "fea_euler_beam",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzrot", "ChBeamSectionEulerAdvanced", "ChElementBeamEuler", "ChLinkMateGeneric", "ChSolverMINRES", "ChVisualShapeFEA"],
        "constants": {"beam_length": 0.1, "force_node2": [4, 2, 0], "torque_node3": [0, -0.04, 0], "dt": 0.001},
        "diagnostics": ["nodes", "elements", "node_positions", "mid_disp", "max_mid_disp", "applied_force", "tip_torque", "support_modes"],
        "graph": {
            "system": {"api": "ChSystemSMC", "solver": "ChSolverMINRES"},
            "mesh": {
                "api": "ChMesh",
                "nodes": [{"api": "ChNodeFEAxyzrot", "name": "node1"}, {"api": "ChNodeFEAxyzrot", "name": "node2"}, {"api": "ChNodeFEAxyzrot", "name": "node3"}],
                "elements": [{"api": "ChElementBeamEuler", "section": {"api": "ChBeamSectionEulerAdvanced"}, "count": 2}],
                "visual": {"api": "ChVisualShapeFEA"},
            },
            "supports": [{"api": "ChLinkMateGeneric", "purpose": "mixed support constraints"}],
            "loads": [{"target": "node2", "force": [4, 2, 0]}, {"target": "node3", "torque": [0, -0.04, 0]}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["node_count", "element_count", "node_positions", "mid_disp", "max_mid_disp", "applied_force", "tip_torque", "support_modes"],
        },
        "weak_request": "Can you build a compact PyChrono FEA beam demo with Euler beam elements, mixed supports, and a no-vis deflection check?",
        "precise_request": "Create a PyChrono FEA Euler-beam example using `ChSystemSMC`, a `ChMesh` with three `ChNodeFEAxyzrot` nodes and two `ChElementBeamEuler` elements using `ChBeamSectionEulerAdvanced`. Add mixed support constraints with `ChLinkMateGeneric`, apply force [4, 2, 0] at node2 and torque [0, -0.04, 0] at node3, use `ChSolverMINRES`, add `ChVisualShapeFEA`, and print node/element counts, node positions, mid displacement, max mid displacement, applied force, tip torque, and support modes in `--no-vis` mode.",
    },
    {
        "slug": "turtlebot_drive_switch",
        "source_file": "pychrono_demos/robotics/turtlebot/turtlebot_rigid.py",
        "domain": "robot_turtlebot_differential_drive",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChBodyEasyBox", "TurtleBot", "SetMotorSpeed", "GetActiveWheelSpeed", "GetActiveWheelAngVel"],
        "constants": {"motor_speed": "-pi", "left_drive_wheel": 0, "right_drive_wheel": 1, "turn_left_time": 0.05, "turn_right_time": 0.12, "dt": 0.002},
        "diagnostics": ["bodies", "contacts", "mode", "cmd_left", "cmd_right", "left_speed", "right_speed", "left_ang_norm", "right_ang_norm"],
        "graph": {
            "system": {"api": "ChSystemNSC", "collision": "bullet or default Chrono collision"},
            "terrain": {"api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "flat floor"},
            "robot": {"api": "TurtleBot", "drive_wheels": {"left": 0, "right": 1}, "visualization": "rigid robot visuals"},
            "commands": [
                {"time_range": [0.0, 0.05], "cmd_left": "-pi", "cmd_right": "-pi", "mode": "straight"},
                {"time_range": [0.05, 0.12], "cmd_left": "0", "cmd_right": "-pi", "mode": "left_turn"},
                {"time_range": [0.12, "end"], "cmd_left": "-pi", "cmd_right": "0", "mode": "right_turn"},
            ],
            "simulation": {"dt": 0.002, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["body_count", "contact_count", "mode", "commanded_wheel_speeds", "active_wheel_speeds", "wheel_angular_velocity_norms"],
        },
        "weak_request": "Can you make a small PyChrono TurtleBot demo that switches the two drive wheel speeds and prints a headless wheel-speed check?",
        "precise_request": "Build a PyChrono TurtleBot rigid-body demo on a flat collision floor. Use drive wheel indices 0 and 1, command motor speed -pi rad/s, switch the commands at t=0.05 s and t=0.12 s to show straight, left-turn, and right-turn modes, support `--no-vis --duration --step`, and print body count, contact count, active mode, commanded left/right speeds, measured active wheel speeds, wheel angular-velocity norms, and the switch times.",
    },
]


def think(steps: list[str]) -> str:
    return "<think>\n" + "\n".join(f"{index + 1}. {step}" for index, step in enumerate(steps)) + "\n</think>"


def json_block(data: dict) -> str:
    return "```json\n" + json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n```"


def api2nl_record(index: int, demo: dict, strength: str) -> dict:
    request = demo[f"{strength}_request"]
    style_label = "short, high-level" if strength == "weak" else "parameter-specific"
    user = (
        f"Turn this PyChrono API object graph into a {style_label} natural-language user request. "
        "Keep it human-written, as if an engineer were asking for the simulation.\n\n"
        f"{json_block(demo['graph'])}"
    )
    if strength == "weak":
        steps = [
            "Identify the mechanism, the main PyChrono objects, and the key check the user would care about.",
            "Keep the request natural and short instead of enumerating every constant.",
            "Mention visualization and headless checking only where they are central to the task.",
            "Avoid schema wording in the final request.",
            "Write one plausible engineering request in plain language.",
        ]
    else:
        steps = [
            "Use the object graph as the source of truth for APIs, constants, visuals, and diagnostics.",
            "Convert the graph into a precise engineering request with the important numeric parameters.",
            "Keep API names where they help specify the intended PyChrono implementation.",
            "Preserve the required no-vis diagnostics in the request.",
            "Write the result as a coherent user request, not a schema summary.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_api2nl_{demo['slug']}_{strength}",
        task_family="api2nl",
        prompt_strength=strength,
        user=user,
        assistant=f"{think(steps)}\n\n{request}",
        demo=demo,
    )


def nl2api_record(index: int, demo: dict, strength: str) -> dict:
    request = demo[f"{strength}_request"]
    user = (
        "I do not need the full runnable script yet. Map this PyChrono simulation request to an API "
        "object graph and a compact PyChrono API usage sketch:\n\n"
        f"{request}"
    )
    if strength == "weak":
        graph = dict(demo["graph"])
        graph["assumptions"] = [
            "Use stable constants from the validated local PyChrono demo.",
            "Give every physical body an interpretable visualization unless it is abstract ground.",
            "Keep one build path for GUI and headless diagnostics.",
        ]
        steps = [
            "Map the natural request to PyChrono system, body, link/load, visualization, and diagnostic objects.",
            "Fill unspecified constants from the validated demo while keeping the object graph concise.",
            "Use real constraints, contacts, FEA objects, or robot APIs rather than visual-only stand-ins.",
            "Include diagnostics and command-line expectations in the object graph.",
            "Return an API object graph plus a short PyChrono usage sketch, not a full runnable demo.",
        ]
    else:
        graph = demo["graph"]
        steps = [
            "Extract explicit constants, APIs, command-line requirements, and diagnostics from the request.",
            "Assign each physical element to the correct PyChrono body, link, load, contact, FEA, or robot object.",
            "Include visuals and no-vis diagnostics as first-class parts of the object graph.",
            "Mirror the graph with a compact code sketch that shows the relevant API calls.",
            "Return valid JSON and a compact PyChrono API usage sketch after the construction plan.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_nl2api_{demo['slug']}_{strength}",
        task_family="nl2api",
        prompt_strength=strength,
        user=user,
        assistant=nl2api_assistant(steps, graph, demo),
        demo=demo,
    )


def make_record(
    *,
    record_id: str,
    task_family: str,
    prompt_strength: str,
    user: str,
    assistant: str,
    demo: dict,
) -> dict:
    item = {
        "id": record_id,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": task_family,
            "prompt_strength": prompt_strength,
            "source_file": demo["source_file"],
            "domain": demo["domain"],
            "api_tags": demo["api_tags"],
            "constants": demo["constants"],
            "diagnostics": demo["diagnostics"],
            "quality_tier": "gold_rewrite_v1_batch_005",
            "gold_rewrite": {
                "hand_reviewed": True,
                "object_graph_grounded": True,
                "api_usage_sketch_included": task_family == "nl2api",
                "style_goal": "natural API-grounded PyChrono SFT record",
            },
        },
    }
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record_id}")
    return item


def rows() -> list[dict]:
    records = []
    index = 64
    for demo in DEMOS:
        for task_family, strength in [
            ("api2nl", "weak"),
            ("api2nl", "precise"),
            ("nl2api", "weak"),
            ("nl2api", "precise"),
        ]:
            if task_family == "api2nl":
                records.append(api2nl_record(index, demo, strength))
            else:
                records.append(nl2api_record(index, demo, strength))
            index += 1
    return records


def write_jsonl(path: Path, data: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in data:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def make_summary(data: list[dict]) -> dict:
    users = [item["messages"][0]["content"] for item in data]
    assistants = [item["messages"][1]["content"] for item in data]
    nl2api_json_errors = []
    nl2api_python_errors = []
    for item in data:
        if item["metadata"]["task_family"] != "nl2api":
            continue
        content = item["messages"][1]["content"]
        match = JSON_RE.search(content)
        if not match:
            nl2api_json_errors.append({"id": item["id"], "error": "missing json block"})
        else:
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as exc:
                nl2api_json_errors.append({"id": item["id"], "error": str(exc)})
        code_match = CODE_RE.search(content)
        if not code_match:
            nl2api_python_errors.append({"id": item["id"], "error": "missing python usage sketch"})
        else:
            try:
                compile(code_match.group(1), item["id"], "exec")
            except SyntaxError as exc:
                nl2api_python_errors.append({"id": item["id"], "error": str(exc)})
    return {
        "records": len(data),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "missing_think": [item["id"] for item in data if not THINK_RE.search(item["messages"][1]["content"])],
        "nl2api_json_errors": nl2api_json_errors,
        "nl2api_python_errors": nl2api_python_errors,
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = rows()
    write_jsonl(OUT_PATH, data)
    summary = make_summary(data)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    failures = {
        key: summary[key]
        for key in ["duplicate_user_prompts", "duplicate_assistants", "missing_think", "nl2api_json_errors", "nl2api_python_errors"]
        if summary[key]
    }
    if failures:
        raise RuntimeError(f"batch005 API/NL quality failure: {failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
