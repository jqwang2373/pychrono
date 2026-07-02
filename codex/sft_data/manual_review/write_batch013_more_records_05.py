#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_013_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000261",
    "pychrono_manual_gold_v2_000262",
    "pychrono_manual_gold_v2_000263",
    "pychrono_manual_gold_v2_000264",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def tcp_four_bar_config() -> dict:
    diagnostics = [
        "omega_z", "target", "velocity_error", "torque_z", "max_abs_torque", "cube_pos", "tcp",
        "loop_error", "max_loop_error", "joint_gaps", "max_speed", "gain", "bodies", "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_kinematic_tree_uf.py",
        "source_group": "ports",
        "domain": "tcp_locked_four_bar_user_torque",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkLockLock", "ForceRz", "ChVisualShapeSphere", "ChVisualShapeCylinder", "ChVisualShapeCone"],
        "constants": {"L1": 0.5, "L2": 1.0, "L3": 1.0, "TARGET_OMEGA_Z": -20.0, "CONTROL_GAIN": 100.0, "GRAVITY": -9.81, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "TCP-locked four-bar with user torque",
        "mechanism_summary": "A left-closing four-bar has three slender links plus a cube link whose local TCP `(-1,-0.5,0)` is locked back to ground, while the base revolute applies `tau_z=100*(-20-omega_z)`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with base angular speed, feedback torque, TCP closure, joint gaps, speed maximum, gain, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "base beam and visible joint/TCP hubs"},
            {"name": "link1", "api": "ChBodyEasyBox", "length": 0.5, "visual": "blue bar with pin markers"},
            {"name": "link2", "api": "ChBodyEasyBox", "length": 1.0, "visual": "blue bar with pin markers"},
            {"name": "link3", "api": "ChBodyEasyBox", "length": 1.0, "visual": "blue bar with pin markers"},
            {"name": "cube_link", "api": "ChBodyEasyBox", "size": [1, 1, 1], "visual": "transparent cube, orange TCP arm, endpoint markers"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["link1", "ground"], "pivot": [0, 0, 0], "actuated": "ForceRz"},
            {"api": "ChLinkLockRevolute", "between": ["link2", "link1"], "pivot": [0, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["link3", "link2"], "pivot": [-1, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["cube_link", "link3"], "pivot": [-1, -0.5, 0]},
            {"api": "ChLinkLockLock", "between": ["cube_link", "ground"], "world_point": [0, 0, 0], "local_tcp": [-1, -0.5, 0]},
        ],
        "control": {"equation": "tau_z = 100*(-20 - omega_z)", "api": "base_joint.ForceRz().SetActuatorForceTorque"},
        "validation": {"equations": ["tcp_error=||p_tcp-p_ground||", "velocity_error=target-omega_z"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000261",
        "name": "TCP-locked user-torque four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "tcp_locked_four_bar_user_torque_curated.py",
        "weak_prompt": "Can you make a PyChrono closed four-bar where an off-center TCP point is locked back to ground and a feedback torque drives the base joint toward a negative angular speed?",
        "precise_prompt": "Write a PyChrono TCP-locked four-bar with gravity `(0,-9.81,0)`, three visible box links of lengths 0.5, 1.0, and 1.0, a transparent 1 m cube fourth link at the closing corner, revolute-Z joints at `(0,0,0)`, `(0,0.5,0)`, `(-1,0.5,0)`, and `(-1,-0.5,0)`, a `ChLinkLockLock` that keeps the cube local TCP `(-1,-0.5,0)` at the ground origin, a base `ForceRz` feedback torque `tau_z=100*(-20-omega_z)`, dt=0.001, visible joint axes and torque indicator, and no-vis diagnostics for omega, target, velocity error, torque, max torque, cube pose, TCP position, loop error, joint gaps, max speed, gain, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a four-bar with a locked off-center TCP point and a user torque on the base revolute.",
        "nl2api_precise_user": "Give me the API graph for a left-closing four-bar whose cube link TCP `(-1,-0.5,0)` is locked to ground and whose base torque is `100*(-20-omega_z)`.",
        "think_api2nl_weak": ["Read the graph as a physical closed loop with an off-center TCP", "Mention the cube link and TCP lock instead of a visual-only closure", "Ask for a base feedback torque toward negative speed", "Use tcp_error and joint gaps as validation", "Require visible pins and torque indicator"],
        "think_api2nl_precise": ["Preserve link lengths, pivot coordinates, TCP local point, target speed, gain, gravity, and dt", "Map the first joint to ChLinkLockRevolute with active ForceRz", "Map the TCP closure to ChLinkLockLock", "Map torque to tau_z=gain*(target-omega_z)", "Require max torque, loop error, and joint gaps"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create three visible bar links plus a transparent cube link", "Close the chain with four revolute-Z joints", "Lock the cube TCP back to ground", "Drive the base ForceRz and validate TCP closure"],
        "think_nl2api_precise": ["Set p0=(0,0,0), p1=(0,0.5,0), p2=(-1,0.5,0), p3=(-1,-0.5,0)", "Set local TCP=(-1,-0.5,0) and world target=(0,0,0)", "Set target=-20 and gain=100", "Use ChLinkLockLock for the TCP closure", "Expose velocity_error, torque_z, loop_error, and joint_gaps"],
        "think_code_weak": ["Build the visible left-closing four-bar", "Add the cube link with an off-center TCP marker", "Attach revolute joints and a TCP lock", "Update ForceRz from tau_z=gain*(target-omega_z)", "Track closure and torque maxima", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, target speed, gain, gravity, and dt", "Initialize all visible bodies with marker shapes", "Use ChLinkLockLock for the off-center TCP", "Activate ForceRz on the base revolute", "Compute TCP error and four joint gaps", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My four-bar only draws a TCP marker near the ground, but it is not actually constrained and the base torque is hard-coded. What should I repair?",
        "think_repair": ["Keep the four-bar and cube TCP geometry", "Add ChLinkLockLock from cube TCP to ground", "Activate ForceRz on the base revolute", "Compute tau_z=gain*(target-omega_z)", "Print TCP closure and torque diagnostics"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLinkLockLock` between the cube link and ground at the TCP closure point.\n- Keep the four revolute-Z joints for the articulated chain.\n- Activate `base_joint.ForceRz()` and update `SetActuatorForceTorque(100*(-20-omega_z))` before stepping.\n- In `--no-vis`, print TCP position, loop error, joint gaps, base angular speed, torque, max torque, and object counts.",
        "code_note": "The record teaches that the TCP closure is a real lock constraint while the base torque is updated from measured angular speed.",
    }


def reeving_springs_config() -> dict:
    diagnostics = [
        "center", "velocity", "rope_length", "reference_length", "length_error", "spring_lengths",
        "spring_forces", "max_abs_force", "max_drop", "k", "c", "rope_k_per_length",
        "rope_d_per_length", "sheaves", "bodies", "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/reeving_system_springs_test.py",
        "source_group": "ports",
        "domain": "three_sheave_reeving_spring_system",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine"],
        "constants": {"SHEAVE_POSITIONS": [[0, 0, 0], [7, -20, 1], [12, 0, 2]], "SHEAVE_RADII": [0.5, 2.0, 0.5], "SUPPORT_STIFFNESS": 50000.0, "SUPPORT_DAMPING": 2000.0, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "three-sheave reeving spring system",
        "mechanism_summary": "Three visible sheaves define a reeving path; the center sheave is free and supported by two physical `ChLinkTSDA` spring-dampers with native coil visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with center sheave state, rope length, spring lengths/forces, force maxima, drop, stiffness/damping constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "left_sheave", "api": "ChBodyEasyCylinder", "fixed": True, "position": [0, 0, 0], "radius": 0.5, "visual": "detailed blue sheave"},
            {"name": "center_sheave", "api": "ChBodyEasyCylinder", "fixed": False, "position": [7, -20, 1], "radius": 2.0, "visual": "large moving sheave"},
            {"name": "right_sheave", "api": "ChBodyEasyCylinder", "fixed": True, "position": [12, 0, 2], "radius": 0.5, "visual": "detailed blue sheave"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "between": ["left_sheave", "center_sheave"], "k": 50000.0, "c": 2000.0, "visual": "ChVisualShapeSpring coil"},
            {"api": "ChLinkTSDA", "between": ["right_sheave", "center_sheave"], "k": 50000.0, "c": 2000.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "visuals": [{"api": "ChVisualShapeLine", "role": "mutable rope path with straight segments and a half-wrap around the center sheave"}],
        "validation": {"equations": ["rope_length=|p0-p1|+|p1-p2|+pi*r_center", "length_error=rope_length-reference_length"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000262",
        "name": "three-sheave reeving springs",
        "metadata": metadata,
        "graph": graph,
        "code_file": "three_sheave_reeving_springs_curated.py",
        "weak_prompt": "Can you build a PyChrono three-sheave reeving demo where the middle sheave hangs on two real spring-dampers and the rope path is visibly wrapped around it?",
        "precise_prompt": "Write a PyChrono three-sheave reeving spring system with gravity `(0,-9.81,0)`, fixed sheaves at `(0,0,0)` radius 0.5 and `(12,0,2)` radius 0.5, a free center sheave at `(7,-20,1)` radius 2.0, sheave width 0.10, two physical `ChLinkTSDA` support spring-dampers from the fixed sheaves to the center sheave with `k=50000` and `c=2000`, native `ChVisualShapeSpring` coil visuals, a mutable rope line that includes a half-wrap around the center sheave, dt=0.005, and no-vis diagnostics for center position/velocity, rope length, reference length, length error, spring lengths/forces, max force, max drop, constants, sheave count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a three-sheave reeving path with a free center pulley supported by springs.",
        "nl2api_precise_user": "Give me the object graph for three sheaves at `(0,0,0)`, `(7,-20,1)`, `(12,0,2)` with two `ChLinkTSDA` supports, k=50000, c=2000, and coil spring visuals.",
        "think_api2nl_weak": ["Read the graph as a reeving path with one free center sheave", "Mention physical TSDA support springs, not visual rods", "Ask for a mutable rope path with a half-wrap", "Use rope length and spring forces as validation", "Require no-vis force and drop diagnostics"],
        "think_api2nl_precise": ["Preserve sheave positions, radii, k, c, gravity, and dt", "Map fixed/free sheaves to ChBodyEasyCylinder", "Map support connectors to ChLinkTSDA", "Map spring visuals to ChVisualShapeSpring coils", "Require rope_length-reference_length and spring force outputs"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create three visible sheave bodies", "Make only the center sheave dynamic", "Connect it to the fixed sheaves with TSDA springs", "Draw the reeving path as a mutable line and validate length"],
        "think_nl2api_precise": ["Map positions and radii exactly", "Set TSDA rest lengths from initial geometry", "Set k=50000 and c=2000", "Compute rope_length=two spans plus pi*r_center", "Expose center motion, force maxima, and object counts"],
        "think_code_weak": ["Build fixed and free sheaves with readable visuals", "Attach two physical TSDA spring-dampers", "Use ChVisualShapeSpring for both springs", "Update the rope polyline around the center sheave", "Track rope length, forces, and drop", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact coordinates, radii, stiffness, damping, and dt", "Initialize rest length from each TSDA", "Compute the half-wrap rope length", "Track max_abs_force and max_drop", "Keep the spring visuals as coils", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My reeving example draws two red rods to the moving pulley, but I need physical springs and a useful no-vis force check. What should I repair?",
        "think_repair": ["Keep the three-sheave layout", "Replace rods with ChLinkTSDA spring-dampers", "Attach ChVisualShapeSpring coil visuals", "Update a mutable rope path around the center sheave", "Print spring lengths, forces, and rope length"],
        "repair_answer": "Targeted repair:\n- Use `ChLinkTSDA` for the two support spring-dampers instead of drawing rods.\n- Attach `ChVisualShapeSpring` to each TSDA so the spring is rendered as a coil.\n- Keep the center sheave dynamic and the outer sheaves fixed.\n- Update a mutable `ChVisualShapeLine` rope path that includes the center half-wrap.\n- In `--no-vis`, print center position/velocity, rope length, spring lengths, spring forces, max force, and max drop.",
        "code_note": "The important training signal is separating the physical TSDA support springs from the mutable rope-path visualization.",
    }


def crane_config() -> dict:
    diagnostics = [
        "drive_time", "carriage_offset", "hook_offset", "carriage", "hook", "rope_lengths",
        "reference_lengths", "trace_points", "sheaves", "ea_rope", "damping_rope", "bodies", "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/crane_reeving_system.py",
        "source_group": "ports",
        "domain": "tower_crane_reeving_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"H": 40.0, "L": 30.0, "R_HOOK": 0.2, "R_CARR": 0.3, "R_ROPE": 0.025, "EA_ROPE": 1.9634954084936207e6, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "tower crane reeving replay",
        "mechanism_summary": "A tower crane visual replay moves the carriage and hook through SmoothStep drive offsets while 12 sheaves and three mutable rope paths update from the current kinematic state.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with replay/drive time, carriage and hook offsets, positions, rope lengths, reference lengths, trace count, sheave count, rope stiffness/damping, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "tower", "api": "ChBodyEasyBox", "size": [1.5, 40, 1.5], "fixed": True, "visual": "gray tower"},
            {"name": "boom", "api": "ChBodyEasyBox", "size": [36, 1, 1], "fixed": True, "visual": "blue horizontal boom"},
            {"name": "carriage", "api": "ChBodyEasyBox", "motion": "SmoothStep x offset"},
            {"name": "hook", "api": "ChBodyEasyBox", "motion": "follows carriage and hoist offset"},
            {"name": "sheaves", "api": "ChBodyEasyCylinder", "count": 12, "owners": ["arm", "carriage", "hook"]},
        ],
        "visuals": [{"api": "ChVisualShapeLine", "count": 4, "role": "two carriage ropes, hook rope silhouette, hook rope"}, {"api": "ChVisualShapeLine", "role": "hook trace"}],
        "drive": {"equations": ["smoothstep s^2(3-2s)", "drive_time=80*replay_time", "hook_y=carriage_y-H/2-hook_offset/8"]},
        "validation": {"equations": ["rope_lengths=sum segment lengths", "EA=1e9*pi*r_rope^2"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000263",
        "name": "tower crane reeving replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "tower_crane_reeving_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono tower-crane reeving visual where the carriage and hook move through a staged drive sequence and the rope paths update in no-vis too?",
        "precise_prompt": "Write a PyChrono tower crane reeving replay with tower height 40, boom length 30, tower body size `(1.5,40,1.5)`, boom body size `(36,1,1)`, moving carriage and hook blocks, 12 red sheaves attached to the arm/carriage/hook, rope radius 0.025 with `EA=1e9*pi*r^2`, drive time `80*replay_time`, SmoothStep carriage and hoist offsets, mutable line visuals for two carriage ropes and the hook reeving path, a hook trace, dt=0.005, and no-vis diagnostics for replay time, drive time, carriage/hook offsets, carriage and hook positions, rope lengths, reference lengths, trace count, sheave count, rope stiffness/damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a tower crane reeving replay with moving carriage, moving hook, sheaves, and rope path diagnostics.",
        "nl2api_precise_user": "Give me the object graph for a 40 m tower, 30 m boom crane with 12 sheaves, SmoothStep carriage/hook drives, and mutable rope lines.",
        "think_api2nl_weak": ["Read the graph as a kinematic crane reeving replay", "Mention carriage and hook motion instead of static ropes", "Ask for sheave and rope-path visuals", "Use rope lengths and offsets as validation", "Require no-vis diagnostics for the drive sequence"],
        "think_api2nl_precise": ["Preserve H, L, sheave counts, rope radius, EA, drive scale, and dt", "Map tower, boom, carriage, and hook to visible bodies", "Map ropes and trace to mutable ChVisualShapeLine objects", "Map motion to SmoothStep offsets", "Require rope lengths, reference lengths, and trace count"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create fixed tower and boom bodies", "Create kinematically updated carriage and hook blocks", "Place sheaves on arm, carriage, and hook", "Update mutable rope polylines and validate their lengths"],
        "think_nl2api_precise": ["Map drive_time=80*replay_time", "Use SmoothStep s^2(3-2s) for staged offsets", "Map hook_y=carriage_y-H/2-hook_offset/8", "Compute EA=1e9*pi*r_rope^2", "Expose carriage/hook positions and rope length diagnostics"],
        "think_code_weak": ["Build the static crane scene", "Create moving carriage, hook, and sheave bodies", "Implement the SmoothStep drive schedule", "Update rope polylines from current sheave positions", "Track the hook trace", "Print no-vis replay diagnostics"],
        "think_code_precise": ["Use exact tower, boom, rope, and drive constants", "Update arm, carriage, and hook sheave positions each step", "Compute three rope polyline lengths", "Track trace point count", "Report EA and damping constants", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My crane scene has a tower and hook, but the ropes are static and the no-vis output does not prove the reeving motion. What should I repair?",
        "think_repair": ["Keep the tower crane geometry", "Drive carriage and hook offsets with SmoothStep", "Attach sheaves to arm, carriage, and hook frames", "Update mutable rope lines each step", "Print offsets, rope lengths, and hook trace count"],
        "repair_answer": "Targeted repair:\n- Add the staged SmoothStep drive for carriage and hook offsets.\n- Move the carriage, hook, and their sheaves from the current drive time each step.\n- Replace static rope geometry with mutable `ChVisualShapeLine` polylines.\n- Add a hook trace line for visual inspection.\n- In `--no-vis`, print drive time, offsets, carriage and hook positions, rope lengths, reference lengths, sheave count, and rope constants.",
        "code_note": "The record teaches how to validate a kinematic reeving replay through offsets and rope-polyline lengths.",
    }


def ancf_cable_config() -> dict:
    diagnostics = [
        "nodes", "elements", "end_pos", "displacement", "reference_ux", "reference_error",
        "EA", "EI", "rhoA", "length", "section_area", "draw_radius", "bodies", "links", "meshes",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_object_ancf_cable_2d.py",
        "source_group": "ports",
        "domain": "static_ancf_cable_sag",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChBuilderCableANCF", "ChBeamSectionCable", "ChLinkNodeFrame", "ChLinkNodeSlopeFrame", "ChVisualShapeFEA", "ChSolverSparseQR"],
        "constants": {"RHO_A": 78.0, "EA": 1.0e6, "EI": 833.3333333333333, "LENGTH": 2.0, "ELEMENTS": 32, "GRAVITY": 9.81, "SECTION_AREA": 0.01, "REFERENCE_UX": -0.5013058140308901},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "static ANCF cable sag",
        "mechanism_summary": "A 32-element `ChBuilderCableANCF` mesh solves a gravity-loaded cantilever cable statically, constraining both the first node position and slope and checking the free-end displacement.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.1 s no-vis run passed with node/element counts, free-end position/displacement, reference error, section constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, -9.81, 0]},
        "mesh": {"api": "ChMesh", "automatic_gravity": True},
        "section": {"api": "ChBeamSectionCable", "area": 0.01, "young_modulus": "EA/area", "inertia": "EI/(EA/area)", "density": "rhoA/area", "draw_radius": 0.025},
        "elements": {"api": "ChBuilderCableANCF", "count": 32, "from": [0, 0, 0], "to": [2, 0, 0]},
        "constraints": [
            {"api": "ChLinkNodeFrame", "node": "first", "frame": "anchor body"},
            {"api": "ChLinkNodeSlopeFrame", "node": "first", "direction": [1, 0, 0]},
        ],
        "solver": {"api": "ChSolverSparseQR", "solve": "DoStaticNonlinear(20)"},
        "visuals": [{"api": "ChVisualShapeFEA", "role": "beam bending moment colormap and node glyphs"}, {"api": "ChBodyEasySphere", "role": "anchor and free-end markers"}],
        "validation": {"equations": ["ux=end_x-L", "reference_error=ux-reference_ux"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000264",
        "name": "static ANCF cable sag",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_cable_static_sag_curated.py",
        "weak_prompt": "Can you make a PyChrono ANCF cable sag example that solves the static deflection under gravity and prints the free-end displacement?",
        "precise_prompt": "Write a PyChrono static ANCF cable sag demo using `ChSystemSMC`, a `ChMesh`, `ChBuilderCableANCF` with 32 elements from `(0,0,0)` to `(2,0,0)`, `ChBeamSectionCable` with `rhoA=78`, `EA=1e6`, `EI=833.3333333333333`, area 0.01, draw radius 0.025, automatic gravity `(0,-9.81,0)`, a fixed anchor body, `ChLinkNodeFrame` and `ChLinkNodeSlopeFrame` constraints on the first node, `ChSolverSparseQR`, `DoStaticNonlinear(20)`, FEA bending/node visuals, and no-vis diagnostics for node and element counts, free-end position, displacement, reference `ux=-0.5013058140308901`, reference error, section constants, body count, link count, and mesh count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a 2D ANCF cable sag solve with a slope-clamped root and gravity-loaded free end.",
        "nl2api_precise_user": "Give me the object graph for a 2 m, 32-element `ChBuilderCableANCF` static sag solve with first-node position and slope constraints.",
        "think_api2nl_weak": ["Read the graph as a static ANCF cable solve", "Mention ChMesh and ChBuilderCableANCF", "Ask for first-node position and slope constraints", "Use ux=end_x-L as validation", "Require FEA visuals and no-vis displacement diagnostics"],
        "think_api2nl_precise": ["Preserve length, element count, rhoA, EA, EI, area, gravity, and reference ux", "Map material data to ChBeamSectionCable", "Map constraints to ChLinkNodeFrame and ChLinkNodeSlopeFrame", "Map static solve to DoStaticNonlinear", "Require end position and reference error"],
        "think_nl2api_weak": ["Use ChSystemSMC with automatic mesh gravity", "Build a ChMesh with ANCF cable elements", "Clamp the first node position and slope to an anchor", "Run a nonlinear static solve", "Validate free-end displacement and element counts"],
        "think_nl2api_precise": ["Set 32 ANCF cable elements over length 2", "Set section area=0.01 and E=EA/area", "Set inertia=EI/E and density=rhoA/area", "Use SparseQR and DoStaticNonlinear(20)", "Expose ux, uy, and reference_error"],
        "think_code_weak": ["Create the FEA mesh and cable section", "Build the 32-element ANCF cable", "Constrain first-node position and slope", "Run the static nonlinear solve", "Add FEA and endpoint visuals", "Print no-vis displacement diagnostics"],
        "think_code_precise": ["Use exact section constants, element count, length, and gravity", "Set automatic gravity on the mesh", "Use ChLinkNodeFrame and ChLinkNodeSlopeFrame at the left node", "Solve with ChSolverSparseQR and DoStaticNonlinear(20)", "Compute ux=end_x-L and reference_error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My cable sag example is just a drawn line, so it has no ANCF mesh, no slope clamp, and no static displacement check. What should I repair?",
        "think_repair": ["Keep the cantilever cable idea", "Build a ChMesh with ChBuilderCableANCF", "Define ChBeamSectionCable from EA, EI, area, and rhoA", "Clamp first-node position and slope", "Run DoStaticNonlinear and print free-end displacement"],
        "repair_answer": "Targeted repair:\n- Replace the visual line with a real `ChMesh` built by `ChBuilderCableANCF`.\n- Define `ChBeamSectionCable` from area, Young's modulus `EA/area`, inertia `EI/(EA/area)`, density `rhoA/area`, and draw radius.\n- Add both `ChLinkNodeFrame` and `ChLinkNodeSlopeFrame` on the first node.\n- Use `ChSolverSparseQR` and run `DoStaticNonlinear(20)`.\n- In `--no-vis`, print node count, element count, free-end position, `ux=end_x-L`, and reference error.",
        "code_note": "The record teaches a real PyChrono FEA cable setup rather than a visual-only sag curve.",
    }


def main() -> int:
    configs = [tcp_four_bar_config(), reeving_springs_config(), crane_config(), ancf_cable_config()]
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
