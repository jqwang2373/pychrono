#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_014_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000269",
    "pychrono_manual_gold_v2_000270",
    "pychrono_manual_gold_v2_000271",
    "pychrono_manual_gold_v2_000272",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def constant_four_bar_config() -> dict:
    diagnostics = ["omega_z", "torque_z", "coupler_mid", "angles", "joint_gaps", "loop_error", "max_joint_gap", "speeds", "max_speed", "gravity", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_kinematic_tree_robot.py",
        "source_group": "ports",
        "domain": "constant_torque_robot_style_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ForceRz", "ChVisualShapeSphere", "ChVisualShapeCylinder", "ChVisualShapeCone"],
        "constants": {"L1": 0.5, "L2": 1.0, "L3": 1.0, "TORQUE_Z": 1.0, "GRAVITY": -9.81, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "constant-torque robot-style four-bar",
        "mechanism_summary": "Three visible rigid links form a closed four-bar loop with four revolute-Z joints; the base joint applies a constant 1 N m `ForceRz` torque.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angular speed, constant torque, coupler midpoint, link angles, four joint gaps, loop error, speed maxima, gravity, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "base beam, pin hubs, and base cube"},
            {"name": "crank", "api": "ChBodyEasyBox", "length": 0.5, "visual": "red bar with endpoint markers"},
            {"name": "coupler", "api": "ChBodyEasyBox", "length": 1.0, "visual": "blue bar with endpoint markers"},
            {"name": "rocker", "api": "ChBodyEasyBox", "length": 1.0, "visual": "blue bar with endpoint markers"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["crank", "ground"], "pivot": [0, 0, 0], "actuated": "ForceRz=1"},
            {"api": "ChLinkLockRevolute", "between": ["coupler", "crank"], "pivot": [0, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "coupler"], "pivot": [1, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "ground"], "pivot": [1, -0.5, 0]},
        ],
        "validation": {"equations": ["joint_gap_i=||p_a-p_b||", "loop_error=closing rocker endpoint gap"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000269",
        "name": "constant-torque four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "constant_torque_robot_four_bar_curated.py",
        "weak_prompt": "Can you make a PyChrono four-bar with a constant base torque, visible pin joints, and a no-vis check that the closed loop is not opening up?",
        "precise_prompt": "Write a PyChrono constant-torque four-bar with gravity `(0,-9.81,0)`, visible box links of lengths 0.5, 1.0, and 1.0, revolute-Z joints at `(0,0,0)`, `(0,0.5,0)`, `(1,0.5,0)`, and `(1,-0.5,0)`, active `ForceRz` torque `1.0` on the base joint, endpoint markers, visible joint axes, a torque indicator, dt=0.002, and no-vis diagnostics for base angular speed, torque, coupler midpoint, three link angles, four joint gaps, loop error, max joint gap, link speeds, max speed, gravity, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a closed four-bar driven by one constant base torque.",
        "nl2api_precise_user": "Give me the API graph for a 0.5/1.0/1.0 four-bar with four revolute-Z joints and base `ForceRz=1.0`.",
        "think_api2nl_weak": ["Read the graph as a real closed four-bar", "Mention constant base torque, not speed control", "Ask for visible bars and pin axes", "Use loop error and joint gaps for validation", "Require angular speed and torque diagnostics"],
        "think_api2nl_precise": ["Preserve lengths, pivots, torque, gravity, and dt", "Map all four pins to ChLinkLockRevolute", "Map the base torque to ForceRz", "Compute link angles from transformed endpoints", "Require max joint gap and speed"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create ground plus three visible links", "Close the loop with four revolute joints", "Activate ForceRz on the base joint", "Validate closure and base angular speed"],
        "think_nl2api_precise": ["Set p0=(0,0,0), p1=(0,0.5,0), p2=(1,0.5,0), p3=(1,-0.5,0)", "Set base torque to 1.0 N m", "Compute joint gaps from local endpoints", "Compute loop_error from the closing endpoint", "Expose coupler_mid, angles, speeds, and counts"],
        "think_code_weak": ["Build the visible four-bar", "Attach four revolute-Z constraints", "Apply constant ForceRz torque at the base", "Measure endpoint gaps each step", "Track maximum gap and speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, torque, gravity, and dt", "Use endpoint marker visuals on every link", "Activate base_joint.ForceRz", "Compute angles and joint gaps from transformed endpoints", "Track max_joint_gap and max_speed", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My constant-torque four-bar only animates bars and does not use real revolute constraints. How should I fix it?",
        "think_repair": ["Keep the three-link four-bar layout", "Create four ChLinkLockRevolute constraints", "Activate ForceRz on the base revolute", "Use visible endpoint and axis markers", "Print joint gaps and loop error"],
        "repair_answer": "Targeted repair:\n- Replace visual-only pivots with four `ChLinkLockRevolute` constraints.\n- Activate the base joint `ForceRz()` and set its torque to `1.0`.\n- Add endpoint markers and visible pin axes so the mechanism is inspectable.\n- In `--no-vis`, print base angular speed, torque, link angles, all joint gaps, loop error, max gap, speeds, and object counts.",
        "code_note": "The record emphasizes a physically constrained four-bar driven by a constant base torque.",
    }


def two_tree_config() -> dict:
    diagnostics = ["tree0_q_norm", "tree1_q_norm", "tree1_offsets_norm", "tree0_q", "tree1_q", "tree1_offsets", "tip0", "tip1", "tree0_links", "tree1_links", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/create_kinematic_tree_test.py",
        "source_group": "ports",
        "domain": "two_tree_kinematic_replay",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyCylinder", "ChVisualShapeBox", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 0.8, "TREE0_LINKS": 2, "TREE1_LINKS": 7, "STEP": 0.004},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "two-tree kinematic replay",
        "mechanism_summary": "A two-link Rz/Ry chain and a seven-link branched tree are replayed from smooth joint coordinates, including a prismatic Px root coordinate and staged branch rotations.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with q norms, offset norm, both tip positions, tree link counts, body count, and link count."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81], "role": "kinematic replay"},
        "tree0": {"links": [{"joint": "Rz", "parent": -1}, {"joint": "Ry", "parent": 0}], "q": "decays from [pi,-pi/2] to zero"},
        "tree1": {"links": [{"joint": "Px"}, {"joint": "Rz"}, {"joint": "Rz"}, {"joint": "Rx"}, {"joint": "Rx"}, {"joint": "Rx"}, {"joint": "Rx"}], "q": "SmoothStep staged offsets"},
        "visuals": [{"api": "ChBody", "role": "fixed link bodies with local marker shapes"}, {"api": "ChBodyEasyCylinder", "role": "visible joint axes"}],
        "validation": {"equations": ["tip=origin+R*[L,0,0]", "q_norm=sqrt(sum(q_i^2))"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000270",
        "name": "two-tree kinematic replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "two_tree_kinematic_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono kinematic-tree replay with one small two-link chain and one branched seven-link tree, and print the joint-coordinate norms and tips?",
        "precise_prompt": "Write a PyChrono two-tree kinematic replay with a 2-link tree using Rz then Ry joints, a 7-link branched tree using Px/Rz/Rz/Rx/Rx/Rx/Rx joints, link visual length 0.8, SmoothStep joint schedules, visible link boxes and joint-axis cylinders, zero dynamic actuation, gravity `(0,0,-9.81)` only as scene context, dt=0.004, and no-vis diagnostics for tree0 q norm, tree1 q norm, tree1 offset norm, both q vectors, offset vector, both tip positions, tree link counts, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono object graph for replaying two kinematic trees with visible links and joint axes.",
        "nl2api_precise_user": "Give me the graph for a two-link Rz/Ry tree and a seven-link Px/Rz/Rz/Rx/Rx/Rx/Rx branched tree with SmoothStep coordinates.",
        "think_api2nl_weak": ["Read the graph as kinematic replay, not dynamics", "Mention both the two-link and branched trees", "Ask for visible link bodies and joint axes", "Use tip positions and q norms for validation", "Require SmoothStep schedules"],
        "think_api2nl_precise": ["Preserve joint types, link counts, length, and dt", "Map links to fixed ChBody visuals", "Map joint axes to visible cylinders", "Compute poses by forward kinematics", "Require q vectors, offset norm, and tips"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visual host", "Define tree topology and parent indices", "Compute joint poses from q values", "Update visible bodies and axes from forward kinematics", "Validate with q norms and tip positions"],
        "think_nl2api_precise": ["Use tree0 q=[pi,-pi/2] decaying to zero", "Use tree1 SmoothStep offsets by time windows", "Apply Px/Rx/Ry/Rz transforms in parent frames", "Compute tip=origin+R*[L,0,0]", "Expose link counts and body counts"],
        "think_code_weak": ["Build the two sets of visible links", "Implement SmoothStep joint schedules", "Compute forward kinematics for both trees", "Update body and axis poses", "Compute q norms and tip positions", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact joint types, link length, schedules, and dt", "Implement matrix rotations for Rx/Ry/Rz and translation for Px", "Convert rotation matrices to Chrono quaternions", "Update all body and axis poses every step", "Print q vectors, norms, tips, and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My kinematic-tree example creates boxes, but the boxes never follow the joint coordinates and there is no tip check. What should I repair?",
        "think_repair": ["Keep the tree topology", "Implement forward kinematics from q values", "Move link and axis visuals from computed poses", "Compute tip positions", "Print q norms and tip diagnostics"],
        "repair_answer": "Targeted repair:\n- Store the parent index and joint type for every tree link.\n- Compute each link frame from parent frame, joint translation, and current q.\n- Update the visible link body and joint-axis cylinder from that frame.\n- In `--no-vis`, print both q norms, the commanded offset norm, tip positions, link counts, and object counts.",
        "code_note": "The record teaches kinematic-tree pose propagation and validation without pretending the replay is a dynamic constraint solve.",
    }


def matrix_ode_config() -> dict:
    diagnostics = ["cart_u", "cart_v", "gen_u", "gen_v", "swept_load_z", "result", "reference", "reference_error", "cart_pos", "generic_pos", "mass", "stiffness", "damping", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/generic_ode2_test.py",
        "source_group": "ports",
        "domain": "generic_ode2_matrix_swept_load",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 8.0, "FORCE": 80.0, "FDYN_Z": 10.0, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "Generic ODE2 matrix oscillator with swept z-load",
        "mechanism_summary": "A scalar Cartesian oscillator is compared to a three-coordinate generic oscillator integrated with trapezoidal Newmark updates and a swept-frequency z load.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with Cartesian/generic displacements and velocities, swept z load, regression result, reference error, visual positions, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "state": {"method": "Newmark beta=0.25 gamma=0.5", "equations": ["M*qdd + c*qd + k*q = f(t)", "sweep=sin(2*pi*(f0+0.5*slope*t)*t)"]},
        "visuals": [{"api": "ChBodyEasySphere", "role": "Cartesian and generic visual nodes"}, {"api": "ChLinkTSDA", "role": "zero-force coil visuals"}, {"api": "ChVisualShapeSegment", "role": "load arrows"}],
        "validation": {"equations": ["result=abs(cart_u)+sqrt(gen_x^2+gen_y^2+gen_z^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000271",
        "name": "generic ODE2 matrix oscillator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "generic_ode2_matrix_curated.py",
        "weak_prompt": "Can you build a PyChrono visualization of a Cartesian oscillator next to a generic 3-coordinate oscillator with a swept z load and no-vis regression output?",
        "precise_prompt": "Write a PyChrono generic ODE2 matrix oscillator replay with mass 1.6, stiffness 4000, damping 8, initial `u=-0.08`, `v=1`, constant x force 80, swept z force `10*sin(2*pi*(1+0.5*((100-1)/10)*t)*t)`, Newmark beta 0.25 gamma 0.5 step 0.0005, a Cartesian row and a scaled generic row with visible mass spheres, zero-force coil spring visuals, load arrows, and no-vis diagnostics for Cartesian displacement/velocity, generic displacement/velocity vector, swept z load, regression result, reference, reference error, visual positions, mass, stiffness, damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for comparing a regular oscillator with a generic ODE2-style three-coordinate oscillator.",
        "nl2api_precise_user": "Give me the graph for a mass=1.6, k=4000, c=8 Newmark oscillator with constant x load 80 and swept z load 10*sin(...).",
        "think_api2nl_weak": ["Read the graph as a matrix ODE2 replay", "Mention both the Cartesian and generic rows", "Ask for the swept-frequency z load", "Use the scalar result as a regression metric", "Require displacement and velocity diagnostics"],
        "think_api2nl_precise": ["Preserve mass, stiffness, damping, loads, Newmark constants, and dt", "Map visual nodes to ChBodyEasySphere", "Map springs to coil-only ChLinkTSDA visuals", "Map load arrows to mutable segments", "Require result and reference error"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visual host", "Integrate scalar equations with Newmark", "Create Cartesian and generic visual rows", "Show coil spring and load arrows", "Validate with displacements, velocities, and result"],
        "think_nl2api_precise": ["Use M*qdd+c*qd+k*q=f(t)", "Set beta=0.25 and gamma=0.5", "Compute sweep load in z", "Compute result=|u_cart|+||u_generic||", "Expose visual positions and constants"],
        "think_code_weak": ["Implement the Newmark scalar update", "Build visible Cartesian and generic rows", "Attach zero-force coil visuals", "Update load arrows from current loads", "Compute regression result and error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact M, k, c, force, swept load, and dt", "Advance cart, gen_x, gen_y, and gen_z states", "Scale generic visual displacement for readability", "Compute result and reference_error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My generic oscillator only plots one coordinate, but I need the three-coordinate state and swept z-load regression. What should I repair?",
        "think_repair": ["Keep the oscillator comparison", "Add gen_x, gen_y, and gen_z states", "Apply swept z load to gen_z", "Compute result from Cartesian and generic displacements", "Print velocities and reference error"],
        "repair_answer": "Targeted repair:\n- Track the Cartesian oscillator and all three generic coordinates separately.\n- Use the Newmark update for each scalar coordinate.\n- Apply the swept-frequency load to the generic z coordinate.\n- Render the generic node with scaled x/y/z displacement and a coil visual.\n- In `--no-vis`, print Cartesian and generic displacement/velocity, swept load, result, reference error, and object counts.",
        "code_note": "The record teaches generic matrix-coordinate validation through explicit state vectors and a regression scalar.",
    }


def two_node_config() -> dict:
    diagnostics = ["u0", "u1", "v0", "v1", "source_position_x", "static_u0", "static_u1", "static_error", "spring_forces", "mass", "stiffness", "damping", "load", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/object_generic_ode2.py",
        "source_group": "ports",
        "domain": "two_node_generic_ode2_spring_system",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"MASS": 0.5, "STIFFNESS": 5000.0, "DAMPING": 50.0, "LOAD": 10.0, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "two-node generic ODE2 spring system",
        "mechanism_summary": "A two-coordinate spring system uses coupled equations from two equal spring-damper spans, with static target `u0=F/k` and `u1=2F/k`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with two displacements/velocities, loaded-node x position, static target, static error, spring-force estimates, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "state": {"variables": ["u0", "u1", "v0", "v1"], "equations": ["m*u0dd=-k*u0-c*v0+k*(u1-u0)+c*(v1-v0)", "m*u1dd=F-k*(u1-u0)-c*(v1-v0)"], "integrator": "RK4"},
        "visuals": [{"api": "ChBodyEasySphere", "role": "anchor and two visible nodes"}, {"api": "ChLinkTSDA", "role": "coil visuals for two spans"}, {"api": "ChVisualShapeSegment", "role": "load arrow"}],
        "validation": {"equations": ["static_u0=F/k", "static_u1=2F/k", "static_error=sqrt((u0-static_u0)^2+(u1-static_u1)^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000272",
        "name": "two-node generic ODE2 spring system",
        "metadata": metadata,
        "graph": graph,
        "code_file": "two_node_generic_ode2_spring_curated.py",
        "weak_prompt": "Can you make a PyChrono two-node generic spring system with two coil spans and a no-vis check against the static displacement target?",
        "precise_prompt": "Write a PyChrono two-node generic ODE2 spring replay with `m=0.5`, `k=5000`, `c=50`, load `F=10` on the second node, rest positions at x=-1,0,1, RK4 step 0.0005 for the coupled equations, visible anchor and two mass nodes, two coil spring visuals, a load arrow, and no-vis diagnostics for `u0`, `u1`, `v0`, `v1`, loaded-node source position x, static targets `F/k` and `2F/k`, static error, two spring-force estimates, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a two-node generic ODE2 spring-damper analogue.",
        "nl2api_precise_user": "Give me the object graph for two 0.5 kg nodes coupled by two k=5000, c=50 spring spans with a 10 N load on node 1.",
        "think_api2nl_weak": ["Read the graph as a coupled two-coordinate spring system", "Mention the wall-node and node-node spans", "Ask for coil spring visuals", "Use static displacement target as validation", "Require spring-force and static-error diagnostics"],
        "think_api2nl_precise": ["Preserve mass, stiffness, damping, load, and dt", "Map two visible nodes plus wall anchor", "Map the two spans to coil visuals", "Use coupled equations for u0 and u1", "Require static_u0, static_u1, and static_error"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visual host", "Integrate two coupled coordinates with RK4", "Create anchor and two visible nodes", "Add coil visuals for the two spring spans", "Validate against F/k and 2F/k"],
        "think_nl2api_precise": ["Set u0,u1,v0,v1 initially zero", "Use spring0=k*u0+c*v0", "Use spring1=k*(u1-u0)+c*(v1-v0)", "Compute source_position_x=1+u1", "Expose spring forces and static error"],
        "think_code_weak": ["Build the two-node visual system", "Implement coupled RK4 state integration", "Update node positions from u0 and u1", "Render both spans as coil springs", "Compute static error and spring forces", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact m, k, c, load, positions, and dt", "Integrate the two-coordinate equations", "Move visible node bodies from the solved state", "Compute static targets F/k and 2F/k", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My two-node generic example has two dots but no coupled equations or static check. What should I repair?",
        "think_repair": ["Keep the two-node spring layout", "Add coupled equations for u0 and u1", "Integrate with a stable RK4 step", "Render both spans as coils", "Print static target and spring-force checks"],
        "repair_answer": "Targeted repair:\n- Add the two coupled displacement coordinates `u0` and `u1` with velocities.\n- Use `spring0=k*u0+c*v0` and `spring1=k*(u1-u0)+c*(v1-v0)` in the equations.\n- Render wall-node0 and node0-node1 spans as coil springs.\n- Compute `static_u0=F/k`, `static_u1=2F/k`, and the Euclidean static error.\n- In `--no-vis`, print displacements, velocities, source x position, spring forces, static targets, and object counts.",
        "code_note": "The record teaches how the two-node matrix system maps to coupled scalar equations and static verification.",
    }


def main() -> int:
    configs = [constant_four_bar_config(), two_tree_config(), matrix_ode_config(), two_node_config()]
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
