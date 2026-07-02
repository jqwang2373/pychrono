#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_014_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000265",
    "pychrono_manual_gold_v2_000266",
    "pychrono_manual_gold_v2_000267",
    "pychrono_manual_gold_v2_000268",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def load_feedback_four_bar_config() -> dict:
    diagnostics = ["omega_z", "target", "velocity_error", "torque_z", "max_abs_torque", "coupler_mid", "angles", "joint_gaps", "loop_error", "max_joint_gap", "speeds", "max_speed", "gain", "gravity", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_kinematic_tree_load_dep.py",
        "source_group": "ports",
        "domain": "load_feedback_closed_loop_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ForceRz", "ChVisualShapeSphere", "ChVisualShapeCylinder", "ChVisualShapeCone"],
        "constants": {"L1": 0.5, "L2": 1.0, "L3": 1.0, "TARGET_OMEGA_Z": 20.0, "CONTROL_GAIN": 100.0, "GRAVITY": -9.81, "STEP": 0.0025},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "load-feedback closed-loop four-bar",
        "mechanism_summary": "A closed three-link four-bar applies a base revolute actuator torque `tau_z=100*(20-omega_z)` while four real revolute joints maintain the loop.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angular speed, feedback torque, coupler position, link angles, joint gaps, loop error, speed maxima, gain, gravity, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "base beam and two pin hubs"},
            {"name": "crank", "api": "ChBodyEasyBox", "length": 0.5, "visual": "blue bar with endpoint markers"},
            {"name": "coupler", "api": "ChBodyEasyBox", "length": 1.0, "visual": "green bar with endpoint markers"},
            {"name": "rocker", "api": "ChBodyEasyBox", "length": 1.0, "visual": "red bar with endpoint markers"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["crank", "ground"], "pivot": [0, 0, 0], "actuated": "ForceRz"},
            {"api": "ChLinkLockRevolute", "between": ["coupler", "crank"], "pivot": [0, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "coupler"], "pivot": [1, 0.5, 0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "ground"], "pivot": [1, -0.5, 0]},
        ],
        "control": {"equation": "tau_z=100*(20-omega_z)", "api": "base_joint.ForceRz().SetActuatorForceTorque"},
        "validation": {"equations": ["velocity_error=20-omega_z", "joint_gap_i=||p_a-p_b||"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000265",
        "name": "load-feedback closed-loop four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "load_feedback_four_bar_curated.py",
        "weak_prompt": "Can you build a PyChrono four-bar where the base joint torque is updated from the crank speed, and print whether the loop is staying closed?",
        "precise_prompt": "Write a PyChrono closed-loop four-bar with gravity `(0,-9.81,0)`, visible box links of lengths 0.5, 1.0, and 1.0, revolute-Z joints at `(0,0,0)`, `(0,0.5,0)`, `(1,0.5,0)`, and `(1,-0.5,0)`, an active `ForceRz` on the base revolute using `tau_z=100*(20-omega_z)`, visible joint markers and a torque indicator, dt=0.0025, and no-vis diagnostics for angular speed, target, velocity error, torque, max torque, coupler midpoint, link angles, all joint gaps, loop error, max joint gap, link speeds, max speed, gain, gravity, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a closed four-bar with a load feedback torque on the base revolute.",
        "nl2api_precise_user": "Give me the API graph for a 0.5-1.0-1.0 four-bar with four revolute joints and base torque `100*(20-omega_z)`.",
        "think_api2nl_weak": ["Read the graph as a real four-revolute closed loop", "Mention speed-feedback torque on the base joint", "Ask for visible bars and pin axes", "Use joint gaps as loop validation", "Require torque and speed diagnostics"],
        "think_api2nl_precise": ["Preserve link lengths, pivots, gravity, target, gain, and dt", "Map all four pins to ChLinkLockRevolute", "Map the base actuator to ForceRz", "Use tau_z=gain*(target-omega_z)", "Require max torque and max joint gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create ground plus three visible bar bodies", "Close the linkage with four revolute-Z joints", "Activate ForceRz on the base joint", "Validate angular speed, torque, and closure"],
        "think_nl2api_precise": ["Set p0=(0,0,0), p1=(0,0.5,0), p2=(1,0.5,0), p3=(1,-0.5,0)", "Set target=20 rad/s and gain=100", "Compute velocity_error=target-omega_z", "Compute joint_gap_i from transformed endpoints", "Expose loop_error and max_joint_gap"],
        "think_code_weak": ["Build the visible four-bar mechanism", "Add four revolute constraints", "Activate the base ForceRz actuator", "Update torque from measured omega_z each step", "Track joint closure and speed maxima", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, gravity, target speed, gain, and dt", "Add endpoint and axis visuals for each body", "Compute tau_z=100*(20-omega_z)", "Measure all joint gaps from body endpoints", "Track max torque, max speed, and max gap", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My four-bar example sets one constant torque at startup and never checks the loop closure. What should I repair?",
        "think_repair": ["Keep the closed four-bar geometry", "Activate ForceRz on the base revolute", "Update torque every step from omega_z", "Compute four endpoint joint gaps", "Print speed, torque, and loop-error diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep all four `ChLinkLockRevolute` constraints so the linkage is closed physically.\n- Activate `base_joint.ForceRz()` and update `SetActuatorForceTorque(100*(20-omega_z))` before each step.\n- Compute joint gaps from transformed local endpoints instead of trusting the animation.\n- In `--no-vis`, print angular speed, target error, torque, max torque, joint gaps, loop error, and object counts.",
        "code_note": "The record teaches load-dependent actuation: the torque is recomputed from the measured crank angular speed, not fixed once.",
    }


def flexible_pendulum_config() -> dict:
    diagnostics = ["nodes", "elements", "tip", "tip_speed", "max_tip_speed", "theta", "omega", "chord_length", "max_bend", "energy_proxy", "EA", "EI", "rhoA", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/flexible_pendulum_ancf.py",
        "source_group": "ports",
        "domain": "flexible_pendulum_centerline_replay",
        "api_tags": ["ChSystemNSC", "ChVisualShapeLine", "ChVisualShapeSegment", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"LENGTH": 1.0, "ELEMENTS": 25, "RHO_A": 10.0, "EA": 52500000.0, "EI": 10937.5, "DAMPING": 0.045, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "flexible pendulum centerline replay",
        "mechanism_summary": "A damped pendulum state drives a 25-element ANCF-style mutable centerline with visible node markers, hinge/tip markers, a chord guide, and material diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with node/element counts, tip state, pendulum angle/rate, chord, bend maximum, energy proxy, stiffness constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visual replay of reduced pendulum state"},
        "state": {"equations": ["theta_dot=omega", "omega_dot=-(g/L)*cos(theta)-0.045*omega"], "integrator": "RK4"},
        "visuals": [
            {"api": "ChVisualShapeLine", "role": "mutable 26-node flexible centerline"},
            {"api": "ChBodyEasySphere", "count": 26, "role": "visible node markers"},
            {"api": "ChVisualShapeSegment", "role": "hinge-to-tip chord and gravity arrow"},
        ],
        "material": {"rhoA": 10.0, "EA": 52500000.0, "EI": 10937.5},
        "validation": {"equations": ["tip_speed=||d p_tip/dt||", "max_bend=max distance from chord"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000266",
        "name": "flexible pendulum centerline replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "flexible_pendulum_centerline_curated.py",
        "weak_prompt": "Can you make a PyChrono flexible-pendulum visualization with visible nodes along the beam and a no-vis report of the tip motion and bend?",
        "precise_prompt": "Write a PyChrono flexible pendulum centerline replay with a 1 m beam, 25 elements and 26 visible node markers, `rhoA=10`, `EA=5.25e7`, `EI=1.09375e4`, a damped reduced pendulum law `theta_dot=omega`, `omega_dot=-(9.81/L)*cos(theta)-0.045*omega`, a mutable `ChVisualShapeLine` centerline with bend and ripple terms, hinge and tip markers, a hinge-to-tip chord, dt=0.002, and no-vis diagnostics for node and element counts, tip position, tip speed, max tip speed, theta, omega, chord length, max bend, energy proxy, material constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a flexible pendulum centerline driven by a reduced pendulum state.",
        "nl2api_precise_user": "Give me the graph for a 25-element flexible pendulum centerline with `EA=5.25e7`, `EI=10937.5`, and RK4 damped pendulum state.",
        "think_api2nl_weak": ["Read the graph as a flexible centerline replay", "Mention visible node markers and hinge/tip markers", "Ask for the reduced pendulum ODE", "Use tip speed and bend as validation", "Require material constants in diagnostics"],
        "think_api2nl_precise": ["Preserve length, element count, rhoA, EA, EI, damping, and dt", "Map the centerline to mutable ChVisualShapeLine", "Map nodes to visible ChBodyEasySphere markers", "Use theta_dot and omega_dot equations", "Require max_tip_speed and max_bend"],
        "think_nl2api_weak": ["Use ChSystemNSC for a visualization replay", "Integrate the damped pendulum state with RK4", "Generate centerline points from tangent and normal directions", "Move visible node, hinge, and tip markers", "Validate tip motion, chord length, and bend"],
        "think_nl2api_precise": ["Set ELEMENTS=25 and nodes=26", "Set theta0=0 and omega0=0", "Compute bend=-flex*u^2*(3-2u)", "Compute tip velocity by finite difference", "Expose EA, EI, rhoA, and energy_proxy"],
        "think_code_weak": ["Build the mutable centerline and node markers", "Implement the damped pendulum RK4 state", "Compute beam-like bent centerline points", "Update hinge, tip, chord, and node visuals", "Track tip speed and bend maxima", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, material constants, damping, and dt", "Use ChVisualShapeLine for the centerline", "Use ChBodyEasySphere for every visible node", "Compute tip_speed and max_bend", "Compute a compact energy proxy", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My flexible pendulum display only draws a single segment, so I cannot see the nodes or verify the tip motion. What should I repair?",
        "think_repair": ["Keep the reduced pendulum state", "Generate many centerline points instead of one segment", "Add visible node markers and tip marker", "Track chord length and max bend", "Print tip speed and material diagnostics"],
        "repair_answer": "Targeted repair:\n- Replace the single segment with a mutable `ChVisualShapeLine` containing all centerline points.\n- Add one visible marker per node plus hinge and tip markers.\n- Drive the centerline from a small RK4-integrated pendulum state.\n- Compute `tip_speed`, chord length, and maximum bend from the generated points.\n- In `--no-vis`, print node/element counts, tip state, theta/omega, bend, and material constants.",
        "code_note": "The record focuses on validating a flexible centerline visualization through tip kinematics and bend metrics.",
    }


def create_api_sampler_config() -> dict:
    diagnostics = ["mass_pos", "mass_speed", "max_mass_speed", "spring_length", "spring_force", "distance_length", "cylinder_pos", "block_pos", "torsion_torque", "bushing_force", "visual_spring_length", "sphere_pos", "disc0_pos", "disc1_pos", "disc_speed", "max_disc_speed", "contacts", "norm", "loads", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/create_functions_test.py",
        "source_group": "ports",
        "domain": "create_api_sampler_scene",
        "api_tags": ["ChSystemSMC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkTSDA", "ChLinkDistance", "ChLinkLockPrismatic", "ChLinkLockRevolute", "ChLinkRSDA", "ChLinkBushing", "ChLinkLockSpherical", "ChLoadContainer", "ChLoadBodyForce", "ChLoadBodyTorque", "ChContactMaterialSMC"],
        "constants": {"STEP": 0.002, "CONTACT_KN": 10000.0, "CONTACT_GN": 200.0, "MASS_POINT_MASS": 5.0, "TORSION_K": 1000.0, "TORSION_C": 20.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "Create-style API sampler scene",
        "mechanism_summary": "A single SMC scene samples core PyChrono creation patterns: mass point with TSDA and distance guide, rigid cylinder/block with prismatic/revolute/RSDA/bushing links, a spherical joint, rolling contact discs, and load container forces.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mass/spring state, cylinder/block/torsion/bushing state, spherical body, rolling discs, contacts, load count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, 0], "material": {"friction": 0.7, "restitution": 0.02, "kn": 10000.0, "gn": 200.0}},
        "stations": [
            {"name": "mass_point", "apis": ["ChBodyEasySphere", "ChLinkTSDA", "ChLinkDistance", "ChLoadBodyForce"], "diagnostics": ["spring_length", "spring_force"]},
            {"name": "rigid_joint_stack", "apis": ["ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkLockRevolute", "ChLinkRSDA", "ChLinkBushing"], "diagnostics": ["torsion_torque", "bushing_force"]},
            {"name": "spherical_joint", "apis": ["ChBodyEasySphere", "ChLinkLockSpherical"]},
            {"name": "rolling_discs", "apis": ["ChBodyEasyCylinder", "ChLinkDistance", "contact"], "diagnostics": ["disc_speed", "contacts"]},
        ],
        "loads": {"api": "ChLoadContainer", "count": 9},
        "validation": {"equations": ["norm=sqrt(||mass||^2+||cylinder||^2+||disc0||^2)", "distance_length=||mass_pos||"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000267",
        "name": "Create-style API sampler",
        "metadata": metadata,
        "graph": graph,
        "code_file": "create_api_sampler_curated.py",
        "weak_prompt": "Can you make a compact PyChrono API sampler scene that exercises springs, constraints, loads, bushings, joints, and rolling contact, with a no-vis summary?",
        "precise_prompt": "Write a PyChrono SMC API sampler with Bullet collision, zero gravity, SMC material friction 0.7, restitution 0.02, `kn=10000`, `gn=200`, an orange 5 kg sphere connected to ground by a `ChLinkTSDA` and `ChLinkDistance` plus a body force, a silver cylinder on an x-prismatic joint, a blue block connected by a revolute and `ChLinkRSDA(k=1000,c=20)`, a Cartesian `ChLinkBushing` plus zero-force coil visual, a red sphere on `ChLinkLockSpherical`, two rolling contact discs on a floor, a `ChLoadContainer` with body forces/torque, dt=0.002, and no-vis diagnostics for all station positions, spring length/force, distance length, torsion torque, bushing force, visual spring length, disc speeds, contacts, norm, load count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a small API sampler that combines several body, joint, spring, load, and contact APIs.",
        "nl2api_precise_user": "Give me the object graph for a PyChrono SMC Create-style sampler with TSDA, distance, prismatic, revolute, RSDA, bushing, spherical joint, loads, and two rolling discs.",
        "think_api2nl_weak": ["Read the graph as a multi-station API sampler", "Mention the mass spring, rigid joint stack, spherical joint, and rolling discs", "Ask for real links and loads, not just geometry", "Use station-specific diagnostics", "Require no-vis counts for loads, bodies, and links"],
        "think_api2nl_precise": ["Preserve contact material, masses, joint types, stiffnesses, and dt", "Map each station to its PyChrono APIs", "Map forces and torque to ChLoadContainer", "Keep the Cartesian spring visual as a coil", "Require spring, torsion, bushing, contact, and count diagnostics"],
        "think_nl2api_weak": ["Use ChSystemSMC and Bullet contact", "Create separate API stations in one scene", "Add TSDA, distance, prismatic, revolute, RSDA, bushing, and spherical links", "Add load container forces and torque", "Validate with per-station state and counts"],
        "think_nl2api_precise": ["Set SMC friction/restitution/kn/gn", "Create mass point station with TSDA and distance", "Create cylinder/block station with prismatic/revolute/RSDA/bushing", "Create rolling discs with contact", "Expose load count, contacts, bodies, and links"],
        "think_code_weak": ["Build the SMC system and contact floor", "Add each API sampler station with visible bodies", "Attach spring, distance, joint, bushing, and load APIs", "Update time-varying force and torque loads", "Track station-specific diagnostics", "Print no-vis summary"],
        "think_code_precise": ["Use exact contact, stiffness, mass, and dt constants", "Use coil visuals for TSDA and bushing spring display", "Compute distance_length from mass position", "Read torsion torque and bushing force from links", "Track max mass/disc speeds", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My API sampler has the bodies, but it does not actually use loads, bushings, or spring visuals, and the no-vis output is just one position. What should I repair?",
        "think_repair": ["Keep the multi-station sampler layout", "Attach real PyChrono links and load container entries", "Use coil visuals on spring-like connectors", "Add station-specific diagnostics", "Print counts for loads, contacts, bodies, and links"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLoadContainer` and populate it with `ChLoadBodyForce` and `ChLoadBodyTorque` objects.\n- Use `ChLinkTSDA`, `ChLinkDistance`, `ChLinkLockPrismatic`, `ChLinkLockRevolute`, `ChLinkRSDA`, `ChLinkBushing`, and `ChLinkLockSpherical` for the stations.\n- Render spring-like connectors as coils, not rods.\n- In `--no-vis`, print per-station positions plus spring force, torsion torque, bushing force, disc speed, contacts, load count, body count, and link count.",
        "code_note": "The record teaches how a broad PyChrono API sampler should still use real physical links and targeted diagnostics.",
    }


def coordinate_vector_config() -> dict:
    diagnostics = ["p0", "p1", "v0", "v1", "constraints", "max_abs_constraint", "result", "reference", "reference_error", "theta0", "omega0", "theta1", "omega1", "speed", "max_speed", "energy_proxy", "length", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/coordinate_vector_constraint_generic_ode2.py",
        "source_group": "ports",
        "domain": "coordinate_vector_double_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChVisualShapeLine"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "GRAVITY": 9.81, "REFERENCE_SUM_P0": -1.0825265797698322, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "coordinate-vector double pendulum replay",
        "mechanism_summary": "A two-angle RK4 double pendulum represents two point masses constrained by `|p0|=L` and `|p1-p0|=L`, rendered with visible mass nodes, mutable rod guides, and trajectory lines.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with point states, velocities, two constraint residuals, reference scalar, angles/rates, speed maximum, energy proxy, length/mass constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic replay of coordinate-vector constraint state"},
        "state": {"variables": ["theta0", "omega0", "theta1", "omega1"], "integrator": "RK4", "equations": ["|p0|=L", "|p1-p0|=L"]},
        "bodies": [
            {"name": "mass0", "api": "ChBodyEasySphere", "mass": 2.5, "fixed": True, "visual": "blue point node"},
            {"name": "mass1", "api": "ChBodyEasySphere", "mass": 2.5, "fixed": True, "visual": "red point node"},
        ],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "mutable constraint rods"}, {"api": "ChVisualShapeLine", "role": "trajectory and radius guides"}],
        "validation": {"equations": ["c0=||p0||-L", "c1=||p1-p0||-L", "result=p0.x+p0.y"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000268",
        "name": "coordinate-vector double pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "coordinate_vector_double_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono constrained double-pendulum replay where two point masses stay at fixed link lengths and the no-vis output prints the constraint residuals?",
        "precise_prompt": "Write a PyChrono coordinate-vector double pendulum replay with `L=0.8`, `mass=2.5`, gravity constant 9.81 in the analytic equations, state `(theta0,omega0,theta1,omega1)` initialized to `(pi/2,0,pi/2,0)`, RK4 step 0.001, positions `p0=(L*sin(theta0),-L*cos(theta0),0)` and `p1=p0+(L*sin(theta1),-L*cos(theta1),0)`, visible blue/red mass spheres, mutable segment guides for the two constraints, trajectory/radius line visuals, and no-vis diagnostics for p0/p1, v0/v1, residuals `||p0||-L` and `||p1-p0||-L`, max residual, `p0.x+p0.y`, reference scalar, reference error, angles/rates, speed, max speed, energy proxy, length, mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a coordinate-vector constrained double pendulum replay.",
        "nl2api_precise_user": "Give me the graph for a two-mass double pendulum with `|p0|=0.8`, `|p1-p0|=0.8`, RK4 state integration, and constraint residual diagnostics.",
        "think_api2nl_weak": ["Read the graph as a two-row coordinate-vector constraint", "Mention fixed-length residuals for both rods", "Ask for visible mass nodes and rod guides", "Use p0.x+p0.y as a scalar check", "Require no-vis residual and speed diagnostics"],
        "think_api2nl_precise": ["Preserve L, mass, gravity, reference scalar, and step", "Map the state to theta0/omega0/theta1/omega1", "Map positions from sine/cosine equations", "Map visuals to spheres and mutable segments", "Require max_abs_constraint and reference_error"],
        "think_nl2api_weak": ["Use ChSystemNSC for the visualization replay", "Integrate the double-pendulum state with RK4", "Create visible fixed bodies for the two mass nodes", "Update mutable rods from p0 and p1", "Validate both distance constraints"],
        "think_nl2api_precise": ["Set p0=(L sin theta0,-L cos theta0,0)", "Set p1=p0+(L sin theta1,-L cos theta1,0)", "Compute c0=||p0||-L and c1=||p1-p0||-L", "Compute result=p0.x+p0.y", "Expose angles, rates, speeds, and energy proxy"],
        "think_code_weak": ["Build the visible two-mass pendulum scene", "Integrate the coordinate state with RK4", "Update mass markers and rod guides", "Compute residuals for both length constraints", "Track max residual and speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact L, mass, gravity, reference, and dt", "Use the double-pendulum acceleration equations", "Compute positions and velocities from angles", "Build radius and trajectory line visuals", "Print residuals, reference error, angles, speeds, and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My coordinate-vector double pendulum just draws two rods and never reports whether the length constraints are satisfied. What should I repair?",
        "think_repair": ["Keep the two-mass pendulum replay", "Compute p0 and p1 from the integrated angles", "Evaluate both length residuals", "Update visible rods from the current points", "Print residuals, reference scalar, and speed metrics"],
        "repair_answer": "Targeted repair:\n- Integrate `(theta0, omega0, theta1, omega1)` and derive `p0` and `p1` from the length equations.\n- Compute `c0=||p0||-L` and `c1=||p1-p0||-L` every no-vis run.\n- Use mutable segment visuals for the two rods and visible sphere markers for the two mass nodes.\n- Print `p0`, `p1`, velocities, residuals, max residual, reference scalar error, angles/rates, and object counts.",
        "code_note": "The record teaches how to turn a coordinate-vector constraint idea into explicit residual diagnostics.",
    }


def main() -> int:
    configs = [load_feedback_four_bar_config(), flexible_pendulum_config(), create_api_sampler_config(), coordinate_vector_config()]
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
