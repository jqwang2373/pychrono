#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_011_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000221",
    "pychrono_manual_gold_v2_000222",
    "pychrono_manual_gold_v2_000223",
    "pychrono_manual_gold_v2_000224",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def curve_pin_config() -> dict:
    diagnostics = ["phi", "phi_dt", "pin", "speed", "contact", "radial_gap", "max_speed", "max_abs_phi", "endpoint_bounces", "k", "d", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_curve_polynomial.py",
        "source_group": "ports",
        "domain": "circular_curve_pin_contact",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment", "ChVisualShapeBox"],
        "constants": {"LENGTH": 2.0, "PIN_RADIUS": 0.075, "CENTER_RADIUS": 1.925, "CONTACT_STIFFNESS": 1000000.0, "CONTACT_DAMPING": 1000.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "circular guide pin on an offset contact arc",
        "mechanism_summary": "A blue pin body follows the inward offset of a semicircular guide; the guide curve, endpoints, active contact point, and normal segment are rendered while phi dynamics are integrated analytically.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, angular rate, pin/contact coordinates, radial gap, speed maxima, endpoint bounce count, contact constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic contact-curve analogue"},
        "bodies": [
            {"name": "semicircular_guide", "api": "ChBody", "fixed": True, "visual": "ChVisualShapeLine over 128 arc points"},
            {"name": "pin", "api": "ChBody", "mass": 1.0, "fixed": True, "visual": "box plus sphere plus stripe"},
            {"name": "contact_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "green active contact point"},
            {"name": "normal_marker", "api": "ChBody", "fixed": True, "visual": "mutable ChVisualShapeSegment from rail to pin"},
        ],
        "equations": ["r_center=LENGTH-PIN_RADIUS", "phi_ddot=-(g/r_center)*sin(phi)-0.04*phi_dot", "pin=(r_center*sin(phi), -r_center*cos(phi), 0)", "contact=(LENGTH*sin(phi), -LENGTH*cos(phi), 0)"],
        "simulation": {"dt": 0.0001, "duration": "user controlled", "endpoint_rule": "reflect angular velocity at +/- pi/2 with factor 0.35"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000221",
        "name": "circular guide pin",
        "metadata": metadata,
        "graph": graph,
        "code_file": "circular_curve_pin_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a pin sliding along a circular guide, with the guide curve, contact point, and contact normal visible, and a headless check of the pin angle and speed?",
        "precise_prompt": "Write a PyChrono circular guide-pin demo with a semicircular guide of radius 2.0, pin box size 0.1, pin radius 0.075, mass 1.0, offset-center radius 1.925, initial phi `pi/2 - 0.01`, angle dynamics `phi_ddot=-(9.81/1.925)*sin(phi)-0.04*phi_dot`, endpoint reflection at +/- pi/2, contact constants k=1e6 and d=1e3, 128 guide points, dt=0.0001, visible guide endpoints/contact marker/normal segment, and no-vis diagnostics for phi, phi_dot, pin position, speed, contact point, radial gap, max speed, max |phi|, endpoint bounce count, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible pin following a circular guide curve with a contact marker.",
        "nl2api_precise_user": "Give me the graph for a radius-2 semicircular guide and radius-0.075 pin constrained analytically to the offset arc, with phi dynamics and no-vis contact diagnostics.",
        "think_api2nl_weak": ["Read the graph as a curve-pin contact visualization", "Mention the semicircular guide, moving pin, active contact marker, and normal segment", "Ask for angle and speed diagnostics", "Keep the offset radius relation explicit", "Require a runnable no-vis path"],
        "think_api2nl_precise": ["Preserve guide radius, pin radius, offset radius, damping, stiffness, and step", "Map the guide to ChVisualShapeLine", "Map the pin to box, sphere, and stripe visuals", "Map the active normal to ChVisualShapeSegment", "Require radial_gap, max_speed, and endpoint_bounces"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed visual guide and endpoint bodies", "Create a fixed kinematic pin body with readable visuals", "Update phi by the arc equation", "Validate pin/contact coordinates and speed"],
        "think_nl2api_precise": ["Map r_center=LENGTH-PIN_RADIUS", "Map phi_ddot=-(g/r_center)*sin(phi)-0.04*phi_dot", "Map contact=(L*sin(phi),-L*cos(phi))", "Map endpoint reflection at +/-pi/2", "Expose radial_gap, max_abs_phi, and endpoint_bounces"],
        "think_code_weak": ["Build the guide, endpoint, pin, contact, and normal visuals", "Integrate the scalar angle coordinate", "Place the pin on the inward offset arc", "Update contact marker and normal segment", "Track max speed and angle range", "Print headless diagnostics"],
        "think_code_precise": ["Use the exact radii, damping, stiffness, and dt", "Render the guide as a polyline instead of a rod", "Render the pin as a sphere/box body with a stripe", "Compute pin and contact positions from phi", "Track radial_gap, max_speed, max_abs_phi, and endpoint_bounces", "Print all requested constants and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My curve-pin demo only shows a blue box moving near a line, so I cannot tell where contact is happening. What should I repair?",
        "think_repair": ["Keep the scalar phi arc motion", "Draw the actual guide curve with ChVisualShapeLine", "Add a green contact marker on the guide", "Add a mutable normal segment from guide to pin", "Print pin/contact coordinates and radial gap"],
        "repair_answer": "Targeted repair:\n- Render the semicircular guide with `ChVisualShapeLine` using enough arc points to show curvature.\n- Add a visible sphere at the active contact point and a mutable `ChVisualShapeSegment` for the contact normal.\n- Draw the pin as a body with a sphere, box, and stripe so its radius and orientation are inspectable.\n- In `--no-vis`, print `phi`, `phi_dt`, pin/contact coordinates, radial gap, speed, endpoint bounce count, and object counts.",
        "code_note": "The record teaches a curve-contact-style mechanism by coupling the scalar arc equation to explicit guide/contact/normal visuals.",
    }


def distance_sensor_config() -> dict:
    diagnostics = ["sphere", "cable_tip", "sphere_side", "sphere_top", "table", "cable_mid", "cable_tip_zone", "sphere_velocity", "result", "table_omega", "sphere_vx", "k", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/distance_sensor.py",
        "source_group": "ports",
        "domain": "analytic_distance_sensor_scene",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChVisualShapeSegment", "ChVisualShapeLine", "ChVisualShapeBox"],
        "constants": {"RADIUS": 0.05, "MASS": 1.0, "SPHERE_VX": 0.2, "ROTATING_TABLE_RADIUS": 0.2, "ROTATING_TABLE_OMEGA": 12.566370614359172, "CONTACT_STIFFNESS": 10000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "analytic distance sensor scene",
        "mechanism_summary": "A moving sphere, rotating table marker, sagging cable visual, and five color-coded ray sensors are updated analytically while sensor distances and hit flags are printed in no-vis mode.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sphere pose, cable endpoint, five ray distances, hit flags, velocity, combined result metric, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "analytic ray-distance measurement scene"},
        "bodies": [
            {"name": "floor", "api": "ChBody", "fixed": True, "visual": "transparent box floor"},
            {"name": "rotating_table", "api": "ChBodyEasyCylinder", "fixed": True, "motion": "angle=4*pi*t"},
            {"name": "moving_sphere", "api": "ChBodyEasySphere", "radius": 0.05, "motion": "x=0.2*t"},
            {"name": "sagging_cable", "api": "ChBody plus node spheres", "visual": "ChVisualShapeLine with five node markers"},
            {"name": "sensor_rays", "api": "ChVisualShapeSegment", "count": 5, "visual": "start and hit spheres per ray"},
        ],
        "equations": ["sphere=(0.2*t,0,R-m*g/(0.5*k))", "table_marker=(Rtab*sin(omega*t), Rtab-Rtab*cos(omega*t),0.01)", "cable_y(x)=y_end*s^2", "ray_sphere solves quadratic intersection"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000222",
        "name": "analytic distance sensor scene",
        "metadata": metadata,
        "graph": graph,
        "code_file": "analytic_distance_sensor_curated.py",
        "weak_prompt": "Can you build a PyChrono scene that shows distance-sensor rays against a moving sphere, a rotating table, and a sagging cable, with a no-vis readout of each measured distance?",
        "precise_prompt": "Write a PyChrono analytic distance-sensor demo with a radius-0.05 sphere moving at x velocity 0.2, sphere z preload `R-m*9.81/(0.5*1e4)`, a rotating table marker of radius 0.2 with omega `4*pi`, a sagging cable from (-1,0,0) to (-0.546983567323076,-0.19231209764430873,0), floor thickness 0.01, five visible rays named sphere_side, sphere_top, table, cable_mid, and cable_tip_zone, dt=0.001, and no-vis diagnostics for sphere position, cable tip, each ray distance/velocity/hit flag, sphere velocity, combined result metric, omega, vx, stiffness, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible distance sensor test with rays hitting a sphere, table, and cable.",
        "nl2api_precise_user": "Give me the graph for five analytic distance rays measuring a moving radius-0.05 sphere, a rotating table marker, and a sagging cable.",
        "think_api2nl_weak": ["Read the graph as a distance-sensor visualization", "Mention sphere, rotating table, sagging cable, ray starts, and hit markers", "Ask for all measured distances and hit flags", "Keep the no-vis result metric explicit", "Require readable color-coded rays"],
        "think_api2nl_precise": ["Preserve sphere radius/vx, table radius/omega, cable endpoints, floor thickness, and dt", "Map rays to mutable ChVisualShapeSegment bodies", "Map hit markers to ChBodyEasySphere", "Map table and sphere to fixed kinematic visuals", "Require per-ray distance, velocity, hit, and result"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create visible floor, moving sphere, rotating table, and cable", "Create five ray visuals with start and hit markers", "Compute ray-sphere, ray-floor, and ray-cable intersections", "Validate per-ray distances and hit flags"],
        "think_nl2api_precise": ["Map sphere z preload from R-m*g/(0.5*k)", "Map table_marker=(R*sin(omega*t),R-R*cos(omega*t),0.01)", "Map cable_y=y_end*s^2", "Map ray_sphere by quadratic roots", "Expose result metric and object counts"],
        "think_code_weak": ["Build the analytic sensor scene", "Add sphere, rotating table, floor, and sagging cable visuals", "Add colored ray segments and start/hit markers", "Update kinematic positions from time", "Compute distances analytically", "Print each sensor distance and hit state"],
        "think_code_precise": ["Use exact radius, velocity, table, cable, stiffness, and dt constants", "Compute sphere preload height from contact stiffness", "Compute table marker and cable intersections", "Use mutable segments for ray visuals", "Print all five ray measurements plus result", "Keep argparse --no-vis runnable"],
        "repair_user": "My distance-sensor script draws the sphere, but I cannot see the ray directions or verify which objects each sensor is measuring. What should I repair?",
        "think_repair": ["Keep the moving sphere, table, and cable", "Add visible ray segments for every sensor", "Add start and hit marker spheres", "Compute analytic hit distances for each object type", "Print distance, velocity, and hit flags"],
        "repair_answer": "Targeted repair:\n- Add a mutable `ChVisualShapeSegment` for each sensor ray and marker spheres for start and hit/end points.\n- Compute ray-sphere intersections with the quadratic equation and ray-floor/cable intersections from the ray parameter.\n- Update the sphere and rotating table kinematically before rendering.\n- In `--no-vis`, print every ray distance, velocity contribution, hit flag, sphere velocity, result metric, and object counts.",
        "code_note": "The record ties ray visualization to concrete analytic distance measurements rather than showing only the target geometry.",
    }


def dh_robot_config() -> dict:
    diagnostics = ["q", "q_sum", "qd_norm", "tcp", "max_tcp_speed", "segments", "trajectory_points", "segment_time", "total_mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/serial_robot_kinematic_tree.py",
        "source_group": "ports",
        "domain": "six_axis_dh_robot_trajectory",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeSegment"],
        "constants": {"SEGMENT_TIME": 0.25, "JOINTS": 6, "DH_LINKS": 6, "JOINT_RADIUS": 0.055, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "six-axis DH robot trajectory replay",
        "mechanism_summary": "A six-link serial robot uses standard DH transforms and a four-segment constant-acceleration joint trajectory to update link spans, joint axes, COM markers, and a gripper TCP.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with joint coordinates, velocity norm, TCP position, maximum TCP speed, trajectory and mass constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic DH robot replay"},
        "robot": {"links": 6, "kinematics": "standard DH", "trajectory": "Q0->Q3->Q1->Q2->Q0, 0.25 s per segment"},
        "bodies": [
            {"name": "base", "api": "ChBodyEasyBox", "fixed": True, "visual": "pedestal plus base axes"},
            {"name": "joint_markers", "api": "ChBodyEasySphere", "count": 6, "visual": "colored joints"},
            {"name": "joint_axes", "api": "ChBodyEasyCylinder", "count": 6, "visual": "local z axes"},
            {"name": "link_and_com_segments", "api": "ChVisualShapeSegment", "count": 12, "visual": "DH spans and COM arms"},
            {"name": "tool", "api": "ChVisualShapeSegment plus ChBodyEasySphere", "visual": "TCP marker and gripper fingers"},
        ],
        "equations": ["T_i=T_{i-1}*Rz(q_i)*DH(theta,d,a,alpha)", "s=2*(tau/T)^2 then 1-2*((T-tau)/T)^2", "tcp=T_6*[0,0,0.1,1]"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000223",
        "name": "six-axis DH robot trajectory",
        "metadata": metadata,
        "graph": graph,
        "code_file": "serial_robot_dh_tree_curated.py",
        "weak_prompt": "Can you make a PyChrono visualization of a six-axis robot moving through a few joint-space waypoints, with visible links, joint axes, COM markers, a tool marker, and a no-vis TCP summary?",
        "precise_prompt": "Write a PyChrono six-axis serial robot trajectory replay using standard DH links with `(theta,d,a,alpha)` rows `[0,0,0,pi/2]`, `[0,0,0.4318,0]`, `[0,0.15,0.0203,-pi/2]`, `[0,0.4318,0,pi/2]`, `[0,0,0,-pi/2]`, `[0,0,0,0]`; masses 20, 17.4, 4.8, 0.82, 0.34, 0.09; waypoints Q0, Q3, Q1, Q2, Q0; constant-acceleration interpolation over 0.25 s segments; visible link spans, COM arms, joint markers, local z-axis cylinders, TCP marker, and gripper fingers; dt=0.001; and no-vis diagnostics for q, q_sum, qd_norm, TCP position, max TCP speed, segment/link counts, segment time, total mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible six-joint DH robot trajectory replay.",
        "nl2api_precise_user": "Give me the API graph for a PUMA-like six-link DH robot moving through Q0, Q3, Q1, Q2, Q0 with 0.25 s constant-acceleration segments.",
        "think_api2nl_weak": ["Read the graph as a serial robot trajectory demo", "Mention DH links, joint markers, COM arms, axes, and TCP", "Ask for joint and TCP diagnostics", "Keep the waypoint interpolation visible", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve all six DH rows, masses, waypoints, segment time, and step", "Map link spans and COM arms to ChVisualShapeSegment", "Map joints and TCP to ChBodyEasySphere", "Map joint axes to ChBodyEasyCylinder", "Require q, qd_norm, tcp, and max_tcp_speed"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Implement standard DH forward kinematics", "Interpolate joint waypoints with a constant-acceleration profile", "Render joints, links, COMs, axes, and tool", "Validate q, qd_norm, and TCP"],
        "think_nl2api_precise": ["Map T_i=T_{i-1}*Rz(q_i)*DH_i", "Map trajectory Q0->Q3->Q1->Q2->Q0", "Map segment_time=0.25 and dt=0.001", "Map link masses to total_mass", "Expose q_sum, max_tcp_speed, and counts"],
        "think_code_weak": ["Build the robot visualization bodies", "Compute DH frames from joint coordinates", "Generate constant-acceleration waypoint motion", "Update link, COM, joint-axis, and tool visuals", "Track TCP speed", "Print headless robot diagnostics"],
        "think_code_precise": ["Use exact DH rows, masses, waypoints, segment time, and dt", "Compute frame transforms and quaternions from rotation matrices", "Render each joint and COM marker visibly", "Render the gripper and TCP marker", "Track qd_norm and max_tcp_speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My robot replay just draws six disconnected line segments, and the no-vis output does not tell me what the commanded joints or TCP are. How should I repair it?",
        "think_repair": ["Keep the six-axis DH trajectory", "Compute all joint frames from standard DH transforms", "Add joint spheres, axis cylinders, COM markers, and a TCP marker", "Update tool fingers from the final frame", "Print q, qd_norm, TCP, and speed diagnostics"],
        "repair_answer": "Targeted repair:\n- Replace disconnected visual lines with DH frame updates: `T_i=T_{i-1}*Rz(q_i)*DH_i`.\n- Add visible joint spheres, local z-axis cylinders, COM marker spheres, and COM arm segments.\n- Add a TCP marker and gripper fingers attached to the tool frame.\n- In `--no-vis`, print commanded `q`, `qd_norm`, TCP position, max TCP speed, total mass, and object counts.",
        "code_note": "The record teaches serial robot construction through DH frame updates and visible kinematic-tree diagnostics.",
    }


def puma_ik_config() -> dict:
    diagnostics = ["q", "q_sum", "tcp", "target", "pos_error", "rot_error", "path_max_error", "path_success", "max_iterations", "samples", "tool_offset_z", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/serial_robot_inverse_kinematics.py",
        "source_group": "ports",
        "domain": "puma_inverse_kinematics_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeSegment"],
        "constants": {"JOINTS": 6, "HT_TOOL_Z": 0.08, "SAMPLE_DT": 0.025, "STEP": 0.002, "DLS_DAMPING": 0.006, "IK_MAX_ITERS": 70},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "PUMA inverse-kinematics trajectory replay",
        "mechanism_summary": "A PUMA-style six-axis DH robot solves a damped-least-squares IK path toward SE(3) tool targets, then replays the joint path with target/actual TCP markers, frames, trace, and joint/link visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with solved joints, actual/target TCP, position and rotation error, max path error, success flag, iteration count, sample count, tool offset, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "IK path solve plus kinematic replay"},
        "solver": {"type": "damped_least_squares", "damping": 0.006, "max_iterations": 70, "finite_difference_eps": 1e-6, "error": "position plus rotation-vector error"},
        "robot": {"links": 6, "tool_offset": [0, 0, 0.08], "target_motion": "two SE(3) moves from a nominal tool frame"},
        "bodies": [
            {"name": "target_trace", "api": "ChVisualShapeSegment", "visual": "dark TCP target path"},
            {"name": "reference_frames", "api": "ChVisualShapeSegment", "count": 3, "visual": "start and target frames"},
            {"name": "joint_markers", "api": "ChBodyEasySphere", "count": 6},
            {"name": "joint_axes", "api": "ChBodyEasyCylinder", "count": 6},
            {"name": "actual_and_target_tcp", "api": "ChBodyEasySphere", "count": 2},
        ],
        "equations": ["e=[p_target-p(q), log(R_target*R(q)^T)]", "dq=-(J^T J + lambda^2 I)^-1 J^T e", "target=BASE*exp(se3_move*s)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000224",
        "name": "PUMA inverse-kinematics replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "puma_inverse_kinematics_curated.py",
        "weak_prompt": "Can you make a PyChrono PUMA-style inverse-kinematics replay, with a target TCP trace, actual and target markers, joint/link visuals, and a no-vis report of IK error?",
        "precise_prompt": "Write a PyChrono PUMA inverse-kinematics replay with six standard-DH links, tool offset `[0,0,0.08]`, initial seed `[0,0,0,0.01,0.02,0.03]`, target motion made from two SE(3) moves using an x rotation of `0.3*pi` and z translation -0.3, damped-least-squares IK with damping 0.006, finite-difference Jacobian eps 1e-6, max 70 iterations, sample dt 0.025, replay dt 0.002, visible target trace/reference frames/joint spheres/local z axes/COM markers/actual and target TCP markers/gripper, and no-vis diagnostics for q, q_sum, TCP, target, position error, rotation error, path max error, success flag, max iterations, sample count, tool z offset, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a PUMA-like robot that solves and replays an IK target path.",
        "nl2api_precise_user": "Give me the graph for a six-link PUMA IK replay using damped least squares, a `[0,0,0.08]` tool offset, and SE(3) target moves.",
        "think_api2nl_weak": ["Read the graph as an IK path replay, not a pure animation", "Mention damped least-squares solving and target/actual TCP markers", "Ask for target trace, reference frames, and joint visuals", "Require position and rotation error diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve tool offset, seed, SE(3) move, damping, eps, max iterations, sample dt, and step", "Map visual robot elements to spheres, cylinders, and segments", "Map IK error to position plus rotation-vector residuals", "Map target trace to segment samples", "Require path_success, path_max_error, and max_iterations"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Implement PUMA DH forward kinematics", "Solve sampled target frames by damped least squares", "Replay solved q while drawing target and actual TCP", "Validate IK errors and solver success"],
        "think_nl2api_precise": ["Map e=[dp,log(Rt*R^T)]", "Map dq=-(J^T J+lambda^2 I)^-1 J^T e", "Map two target moves from BASE_TARGET", "Map sample_dt=0.025 and replay step=0.002", "Expose pos_error, rot_error, path_max_error, and samples"],
        "think_code_weak": ["Build the PUMA DH and IK solver", "Precompute a target path for the requested duration", "Render reference frames, target trace, joints, axes, COMs, and tool", "Replay the solved joint path", "Compute current target and actual TCP error", "Print no-vis solver diagnostics"],
        "think_code_precise": ["Use exact DH model, tool offset, seed, target move, damping, eps, and iteration limit", "Compute SE(3) log/exp for target interpolation", "Build a finite-difference Jacobian for pose error", "Use duration-limited path precompute for fast no-vis validation", "Render actual/target TCP markers and trace", "Print all requested errors and solver counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My IK robot animation follows a path, but I do not know whether the solver is actually matching the target pose. What should I repair?",
        "think_repair": ["Keep the PUMA DH model and target path", "Add actual and target TCP markers", "Compute position and rotation-vector residuals", "Track max path error and solver success", "Print iterations and sample count in no-vis"],
        "repair_answer": "Targeted repair:\n- Compute the residual as `[p_target-p(q), log(R_target*R(q)^T)]`, not just a point distance.\n- Add separate visible markers for the actual TCP and moving target TCP, plus a target trace.\n- Track `path_max_error`, `path_success`, max solver iterations, and sample count from the IK precompute.\n- In `--no-vis`, print solved `q`, actual/target TCP, position error, rotation error, and object counts.",
        "code_note": "The record focuses on IK-specific verification: the generated robot must report pose residuals, not just draw a moving arm.",
    }


def main() -> int:
    configs = [curve_pin_config(), distance_sensor_config(), dh_robot_config(), puma_ik_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
