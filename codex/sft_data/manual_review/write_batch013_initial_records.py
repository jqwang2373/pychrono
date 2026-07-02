#!/usr/bin/env python3
from __future__ import annotations

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_013_accepted_partial.jsonl"


def four_bar_gravity_config() -> dict:
    diagnostics = [
        "coupler_mid",
        "angles",
        "joint_gaps",
        "loop_error",
        "max_joint_gap",
        "speeds",
        "max_speed",
        "gravity",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_kinematic_tree_gravity.py",
        "source_group": "ports",
        "domain": "gravity_closed_loop_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "ChVisualShapeCylinder", "ChLinkLockRevolute"],
        "constants": {"L1": 0.5, "L2": 1.0, "L3": 1.0, "WIDTH": 0.05, "DENSITY": 1000.0, "GRAVITY": [0.5, -9.81, 0.0], "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "gravity-driven closed-loop four-bar",
        "mechanism_summary": "Three visible rigid links form a closed four-bar loop with four revolute pin joints; gravity has both x and y components, and no-vis validation checks the loop closure gaps.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with coupler position, link angles, four joint gaps, loop error, speed maxima, gravity vector, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0.5, -9.81, 0.0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "base beam plus two fixed pin hubs"},
            {"name": "short_crank", "api": "ChBodyEasyBox", "length": 0.5, "width": 0.05, "density": 1000.0, "visual": "blue bar with endpoint markers"},
            {"name": "coupler", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.05, "density": 1000.0, "visual": "green bar with endpoint markers"},
            {"name": "closing_rocker", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.05, "density": 1000.0, "visual": "red bar with endpoint markers"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["short_crank", "ground"], "pivot": [0.0, 0.0, 0.0]},
            {"api": "ChLinkLockRevolute", "between": ["coupler", "short_crank"], "pivot": [0.0, 0.5, 0.0]},
            {"api": "ChLinkLockRevolute", "between": ["closing_rocker", "coupler"], "pivot": [1.0, 0.5, 0.0]},
            {"api": "ChLinkLockRevolute", "between": ["closing_rocker", "ground"], "pivot": [1.0, -0.5, 0.0]},
        ],
        "equations": ["theta_i=atan2(p_right.y-p_left.y,p_right.x-p_left.x)", "joint_gap_i=||p_a-p_b||", "loop_error=joint_gap_closing"],
        "simulation": {"dt": 0.005, "duration": "user controlled"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000245",
        "name": "gravity closed-loop four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "four_bar_gravity_tree_curated.py",
        "weak_prompt": "Can you make a PyChrono four-bar linkage that falls under gravity, with visible pin joints and a no-vis check that the loop stays closed?",
        "precise_prompt": "Write a PyChrono closed-loop four-bar using `ChSystemNSC` with gravity `(0.5,-9.81,0)`, three visible box links of lengths 0.5, 1.0, and 1.0, width 0.05, density 1000, fixed ground pins at `(0,0,0)` and `(1,-0.5,0)`, revolute joints at `(0,0,0)`, `(0,0.5,0)`, `(1,0.5,0)`, and `(1,-0.5,0)`, dt=0.005, endpoint marker visuals, and no-vis diagnostics for coupler midpoint, link angles, all joint gaps, closing-loop error, max joint gap, link speeds, max speed, gravity, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a gravity four-bar linkage with a closed loop and visible joint pins.",
        "nl2api_precise_user": "Give me the API graph for a three-link four-bar with link lengths 0.5, 1.0, 1.0, gravity `(0.5,-9.81,0)`, and four revolute loop joints.",
        "think_api2nl_weak": ["Read the graph as a physical closed-loop linkage", "Mention three moving bars and two fixed ground pins", "Ask for real revolute joints at all four loop points", "Use endpoint gaps as the validation signal", "Require no-vis diagnostics for coupler motion and closure"],
        "think_api2nl_precise": ["Preserve the link lengths, width, density, gravity vector, pivot coordinates, and dt", "Map each pin to ChLinkLockRevolute", "Map visible hubs and endpoint markers to visual shapes", "Define theta_i from transformed endpoints", "Require all joint gaps and the closing-loop error"],
        "think_nl2api_weak": ["Use ChSystemNSC with the given gravity direction", "Create fixed ground with visible pin hubs", "Create three ChBodyEasyBox links with endpoint markers", "Close the loop with four ChLinkLockRevolute joints", "Validate angles, speeds, and joint gaps"],
        "think_nl2api_precise": ["Map p0=(0,0,0), p1=(0,0.5,0), p2=(1,0.5,0), p3=(1,-0.5,0)", "Set initial link rotations from atan2 between each point pair", "Use one revolute for ground-crank, two body-body joints, and one closing ground joint", "Compute loop_error from the closing rocker endpoint", "Expose max_joint_gap and max_speed"],
        "think_code_weak": ["Build a closed four-bar, not a visual-only chain", "Add fixed ground hubs and colored link bars", "Initialize four ChLinkLockRevolute pin joints", "Advance the mechanism under x-y gravity", "Compute transformed endpoint gaps", "Print coupler, angle, gap, and speed diagnostics"],
        "think_code_precise": ["Use exact lengths, density, gravity, pivots, and dt", "Create each link at the midpoint of its source endpoints", "Use ChLinkLockRevolute for every loop joint", "Compute theta_i and joint_gap_i from endpoint transforms", "Track max_joint_gap and max_speed during stepping", "Print the requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My four-bar demo has three bars drawn in the right shape, but the loop drifts open in a headless run. What should I fix?",
        "think_repair": ["Keep the three visible link bodies", "Add the missing physical closing revolute", "Compute endpoint gaps instead of trusting the drawing", "Use all four source pivot coordinates", "Print loop_error and max_joint_gap"],
        "repair_answer": "Targeted repair:\n- Add a fourth `ChLinkLockRevolute` from the closing rocker back to the fixed ground pin at `(1,-0.5,0)`.\n- Initialize each link at the midpoint of its two source endpoints and rotate it with `atan2`.\n- Keep endpoint spheres and axis cylinders as visualization only; the revolute links enforce the loop.\n- In `--no-vis`, compute transformed endpoints and print all four joint gaps plus `max_joint_gap`.",
        "code_note": "This code trains the model to build a constraint-closed four-bar and verify closure numerically, not just draw four bars.",
    }


def four_bar_control_config() -> dict:
    diagnostics = [
        "omega_z",
        "target_omega",
        "omega_error",
        "control_torque",
        "max_abs_torque",
        "coupler_mid",
        "joint_gaps",
        "loop_error",
        "max_joint_gap",
        "speeds",
        "max_speed",
        "d_gain",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_kinematic_tree_joint_control.py",
        "source_group": "ports",
        "domain": "d_controlled_closed_loop_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkForce", "ChVisualShapeBox", "ChVisualShapeCylinder"],
        "constants": {"L1": 0.5, "L2": 1.0, "L3": 1.0, "TARGET_OMEGA_Z": 5.0, "D_CONTROL": 20.0, "GRAVITY": [0.0, -9.81, 0.0], "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "D-controlled closed-loop four-bar",
        "mechanism_summary": "A closed four-bar loop is driven at the base revolute by a proportional velocity-error torque `tau=D*(omega_target-omega_z)` while all four loop constraints remain active.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with omega error, control torque, max torque, coupler position, joint gaps, loop error, speed maxima, D gain, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0.0, -9.81, 0.0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "base beam, pin hubs, and torque indicator"},
            {"name": "crank", "api": "ChBodyEasyBox", "length": 0.5, "width": 0.1, "density": 1000.0, "visual": "red driven crank"},
            {"name": "coupler", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.1, "density": 1000.0, "visual": "blue coupler"},
            {"name": "rocker", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.1, "density": 1000.0, "visual": "green closing rocker"},
        ],
        "links": [
            {"name": "base_joint", "api": "ChLinkLockRevolute", "force": "ForceRz active, tau=20*(5-omega_z)"},
            {"api": "ChLinkLockRevolute", "between": ["coupler", "crank"], "pivot": [0.0, 0.5, 0.0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "coupler"], "pivot": [1.0, 0.5, 0.0]},
            {"api": "ChLinkLockRevolute", "between": ["rocker", "ground"], "pivot": [1.0, -0.5, 0.0]},
        ],
        "equations": ["tau_z=D*(omega_target-omega_z)", "omega_error=omega_target-omega_z", "joint_gap_i=||p_a-p_b||"],
        "simulation": {"dt": 0.005, "duration": "user controlled"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000246",
        "name": "D-controlled closed-loop four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "four_bar_joint_control_curated.py",
        "weak_prompt": "Can you make a PyChrono four-bar where the base revolute joint tries to reach a target angular speed, and print the control torque and loop errors?",
        "precise_prompt": "Write a PyChrono D-controlled closed-loop four-bar with gravity `(0,-9.81,0)`, link lengths 0.5, 1.0, and 1.0, width 0.1, density 1000, four `ChLinkLockRevolute` pin joints at `(0,0,0)`, `(0,0.5,0)`, `(1,0.5,0)`, and `(1,-0.5,0)`, active `ForceRz()` on the base joint, control law `tau_z=20*(5-omega_z)`, dt=0.005, visible torque indicator, and no-vis diagnostics for omega_z, target omega, omega error, control torque, max torque, coupler midpoint, joint gaps, loop error, max joint gap, link speeds, max speed, D gain, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a four-bar linkage with a base revolute velocity controller.",
        "nl2api_precise_user": "Give me the PyChrono graph for a closed-loop four-bar whose base joint applies `tau=20*(5-omega_z)` through `ForceRz()`.",
        "think_api2nl_weak": ["Read the graph as a controlled four-bar, not just a gravity linkage", "Mention the active Rz torque on the base revolute", "Ask for velocity error and torque diagnostics", "Keep loop-closure gaps as a constraint check", "Require visible joints and a torque indicator"],
        "think_api2nl_precise": ["Preserve link geometry, gravity, target speed, D gain, pivots, and dt", "Map the base actuation to base_joint.ForceRz().SetActive(True)", "Map tau_z=D*(omega_target-omega_z)", "Map all other pins to revolute loop constraints", "Require max torque and max joint gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create ground and three colored link bodies", "Add four ChLinkLockRevolute joints to close the loop", "Activate ForceRz on the base revolute", "Validate omega error, torque, gaps, and speeds"],
        "think_nl2api_precise": ["Map target_omega=5 and D=20", "Read omega_z from the crank angular velocity", "Set actuator torque before each dynamics step", "Compute transformed endpoint gaps after stepping", "Expose omega_error, max_abs_torque, and loop_error"],
        "think_code_weak": ["Build the same closed four-bar geometry", "Add a visible red control indicator at the base pin", "Activate base-joint Rz torque", "Update tau=D*(omega_target-omega_z) every step", "Track torque, speed, and closure gaps", "Print no-vis control diagnostics"],
        "think_code_precise": ["Use exact link sizes, density, gravity, control gain, target speed, and dt", "Use ChLinkLockRevolute.ForceRz for the actuator", "Update control before each DoStepDynamics call", "Compute omega_error and endpoint gap diagnostics", "Track max_abs_torque, max_speed, and max_joint_gap", "Print the requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My controlled four-bar spins because I set a body angular velocity once, but it does not behave like a joint velocity controller. What should I change?",
        "think_repair": ["Keep the closed four-bar loop", "Move actuation onto the base revolute joint", "Activate ForceRz on that joint", "Apply tau=D*(target-omega) every step", "Print omega error and torque along with loop gaps"],
        "repair_answer": "Targeted repair:\n- Do not just set the crank angular velocity once; activate `base_joint.ForceRz()`.\n- Before each step, read `omega_z` from the driven crank and set `tau_z = 20*(5 - omega_z)` with `SetActuatorForceTorque`.\n- Keep all four revolute loop joints active so the coupler and rocker follow physically.\n- Print `omega_error`, `control_torque`, `max_abs_torque`, `loop_error`, and `max_joint_gap` in `--no-vis`.",
        "code_note": "The record teaches joint-level torque feedback and separates it from simply imposing an initial angular velocity.",
    }


def hydraulic_config() -> dict:
    diagnostics = [
        "angle_z",
        "length",
        "target",
        "length_error",
        "force",
        "static_force",
        "max_abs_force",
        "pressures",
        "valves",
        "solution_norm",
        "max_abs_length_error",
        "max_arm_speed",
        "area",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/hydraulic_actuator_static_initialization.py",
        "source_group": "ports",
        "domain": "static_initialized_hydraulic_actuator",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkTSDA", "ForceFunctor", "ChVisualShapeSegment", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 1.0, "MASS_ARM": 120.0, "PISTON_AREA": 0.01, "INITIAL_PRESSURE": 2000000.0, "SERVO_STIFFNESS": 3200000.0, "SERVO_DAMPING": 200000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "static-initialized hydraulic actuator analogue",
        "mechanism_summary": "A hinged 120 kg arm is held by a TSDA hydraulic analogue whose force functor starts from the static force needed to balance gravity, then adds servo stiffness and damping toward a target length.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with actuator length, target, force, preload force, pressures, valve commands, length error, solution norm, arm speed, area, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0.0, -9.81, 0.0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "transparent floor, hinge hub, and actuator base mount"},
            {"name": "arm", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.1, "thickness": 0.01, "mass": 120.0, "visual": "blue arm with hinge, COM, and rod-mount markers"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["arm", "ground"], "pivot": [0.0, 0.0, 0.0]},
            {"api": "ChLinkTSDA", "between": ["arm mount", "ground mount"], "rest_length": "sqrt(2*(0.25*L)^2)", "force_functor": "F=F_static+K*(L_target-L)-C*Ldot"},
        ],
        "equations": [
            "F_static=(m*g*0.5*L)/(0.25*L/sqrt(2))",
            "target=(clip(1-cos(pi*t),0.5,1.5)-0.5)*0.1+L0",
            "p_head=p0+max(F,0)/area",
            "p_rod=p0+max(-F,0)/area",
        ],
        "visualization": {"hydraulic": "mutable barrel segment, rod segment, target stroke guide, and static reference line"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000247",
        "name": "static initialized hydraulic actuator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "hydraulic_static_actuator_curated.py",
        "weak_prompt": "Can you make a PyChrono hydraulic-arm example where the actuator starts from the static force needed to hold the arm, with a visible barrel/rod and a headless pressure summary?",
        "precise_prompt": "Write a PyChrono static-initialized hydraulic actuator analogue with a 1 m arm of width 0.1, thickness 0.01, mass 120 kg, gravity `(0,-9.81,0)`, a revolute hinge at the origin, ground actuator mount `(0,-0.25,0)`, arm local mount `(-0.25,0,0)`, rest length `sqrt(2*(0.25)^2)`, piston area 0.01, initial pressure 2e6 Pa, servo stiffness 3.2e6, damping 2e5, force law `F=F_static+K*(target-length)-C*length_rate`, mutable barrel/rod/stroke visuals, dt=0.001, and no-vis diagnostics for arm angle, actuator length, target, length error, force, static force, max force, chamber pressures, valve commands, solution norm, max length error, max arm speed, piston area, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a hinged arm supported by a static-preloaded hydraulic actuator.",
        "nl2api_precise_user": "Give me the object graph for a 120 kg arm with a `ChLinkTSDA` hydraulic force functor, static preload, chamber pressure estimates, and barrel/rod visuals.",
        "think_api2nl_weak": ["Read the graph as a hydraulic actuator analogue, not a plain spring", "Mention static force balancing the arm under gravity", "Ask for TSDA force functor with pressure diagnostics", "Require barrel, rod, mount, and stroke-guide visuals", "Use length error and solution norm as validation"],
        "think_api2nl_precise": ["Preserve arm mass, geometry, mount points, area, pressures, stiffness, damping, and dt", "Map the arm hinge to ChLinkLockRevolute", "Map the actuator to ChLinkTSDA plus ForceFunctor", "Map F_static from the gravity torque and actuator moment arm", "Require chamber pressures, valve commands, and max length error"],
        "think_nl2api_weak": ["Use ChSystemNSC with downward gravity", "Create fixed ground and visible hinged arm", "Add a revolute hinge at the origin", "Connect arm and ground mounts with ChLinkTSDA", "Attach a custom force functor and hydraulic visuals", "Validate length, force, pressure, and arm speed"],
        "think_nl2api_precise": ["Compute F_static=(m*g*0.5L)/(0.25L/sqrt(2))", "Set rest length to sqrt(2*(0.25L)^2)", "Use target length from the clipped cosine command", "Estimate p_head and p_rod from force/area", "Expose force, static_force, pressure, valve, and solution_norm diagnostics"],
        "think_code_weak": ["Build the hinged arm and ground mounts", "Add a TSDA with a static-initialized force functor", "Render the actuator as separate barrel and rod segments", "Update target stroke and visuals each step", "Track force, length error, and arm speed", "Print pressure and validation diagnostics"],
        "think_code_precise": ["Use exact geometry, mass, mount points, preload, area, K, C, and dt", "Use ChLinkTSDA because the force depends on current length and rate", "Compute F_static from gravity torque before the run", "Update mutable actuator visuals from actual endpoints", "Track max force and max length error", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My hydraulic demo uses a generic spring and a single rod visual, so it misses the static preload and pressure information. How should I repair it?",
        "think_repair": ["Keep the hinged arm and actuator mount geometry", "Replace constant spring force with a TSDA force functor", "Initialize force from static torque balance", "Draw separate barrel, rod, and target stroke guide", "Print length, force, pressure, valve, and error diagnostics"],
        "repair_answer": "Targeted repair:\n- Compute the static preload from gravity torque: `F_static=(m*g*0.5*L)/(0.25*L/sqrt(2))`.\n- Register a `ForceFunctor` on `ChLinkTSDA` that returns `F_static + K*(target-length) - C*length_rate`.\n- Estimate chamber pressures from `initial_pressure + max(+/-F,0)/area`.\n- Draw the actuator as mutable barrel and rod segments plus a target stroke guide.\n- In `--no-vis`, print length, target, force, pressures, valves, length error, and object counts.",
        "code_note": "The mechanism-specific signal is static initialization of the actuator force, not a generic spring-damper shortcut.",
    }


def belt_drive_config() -> dict:
    diagnostics = [
        "drive_angle",
        "drive_omega",
        "belt_speed",
        "max_belt_speed",
        "sample_patch",
        "path_length",
        "patches",
        "radius",
        "spacing",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/belt_drive_reeving_system.py",
        "source_group": "ports",
        "domain": "two_pulley_visual_belt_drive",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeSegment", "ChVisualShapeBox"],
        "constants": {"RADIUS_PULLEY": 0.09995, "PULLEY_SPACING": 0.3141592653589793, "OMEGA_FINAL": 12.0, "T_ACC_START": 0.05, "T_ACC_END": 0.60, "BELT_PATCHES": 32, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "two-pulley velocity-ramped belt drive",
        "mechanism_summary": "Two equal-radius pulleys share a closed belt path; the drive speed ramps to 12 rad/s, and rectangular belt patches move around the tangent-and-arc path with speed `v=r*omega`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with drive angle, omega, belt speed, moving patch position, path length, patch count, pulley geometry, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "role": "kinematic visual belt drive"},
        "bodies": [
            {"name": "reference_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "transparent backing plate"},
            {"name": "left_drive_pulley", "api": "ChBodyEasyCylinder", "radius": 0.09995, "width": 0.12, "fixed": True, "rotation": "drive_angle(t)"},
            {"name": "right_driven_pulley", "api": "ChBodyEasyCylinder", "radius": 0.09995, "width": 0.12, "fixed": True, "rotation": "same angle for visual synchronous motion"},
            {"name": "belt_patches", "api": "ChBodyEasyBox", "count": 32, "fixed": True, "visual": "moving boxes along closed polyline path"},
        ],
        "functions": [
            {"name": "drive_omega", "law": "0 before 0.05 s, linear ramp to 12 rad/s by 0.60 s, then constant"},
            {"name": "drive_angle", "law": "integral of drive_omega"},
        ],
        "equations": ["belt_offset=r*drive_angle", "belt_speed=r*drive_omega", "path_length=2*spacing+2*pi*r"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000248",
        "name": "two-pulley visual belt drive",
        "metadata": metadata,
        "graph": graph,
        "code_file": "two_pulley_belt_drive_curated.py",
        "weak_prompt": "Can you make a PyChrono two-pulley belt-drive visualization with moving belt patches and a no-vis report of belt speed and one patch position?",
        "precise_prompt": "Write a PyChrono two-pulley belt-drive visual demo with pulley radius 0.09995, pulley spacing `0.1*pi`, pulley width 0.12, 32 moving rectangular belt patches, a closed belt path made from two straight tangents and two semicircular arcs, speed law `omega=0` before 0.05 s, linearly ramping to 12 rad/s by 0.60 s, then constant, belt offset `radius*drive_angle`, dt=0.001, visible pulleys, belt centerline, and no-vis diagnostics for drive angle, drive omega, belt speed, max belt speed, sample patch position, path length, patch count, pulley radius, spacing, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual two-pulley belt drive with a speed ramp.",
        "nl2api_precise_user": "Give me the graph for two equal pulleys of radius 0.09995 spaced by 0.1*pi, 32 moving belt patches, and the ramped speed law to 12 rad/s.",
        "think_api2nl_weak": ["Read the graph as a kinematic belt-drive visualization", "Mention two equal pulleys and moving belt patches", "Ask for ramped drive speed and belt speed diagnostics", "Keep the closed path made from tangents and arcs", "Require no-vis patch position output"],
        "think_api2nl_precise": ["Preserve pulley radius, spacing, width, patch count, ramp times, final omega, and dt", "Map pulleys to ChBodyEasyCylinder visuals", "Map belt path to ChVisualShapeSegment centerlines", "Map patch positions from belt_offset=r*angle", "Require path_length and max_belt_speed"],
        "think_nl2api_weak": ["Use ChSystemNSC for the visual scene", "Create fixed visible pulleys and a reference plate", "Build a closed polyline belt path around both pulleys", "Move fixed patch bodies along the path kinematically", "Validate speed, path length, and sample patch position"],
        "think_nl2api_precise": ["Map omega ramp from 0.05 to 0.60 s", "Integrate omega to drive_angle", "Set belt_offset=radius*drive_angle", "Use 32 patch boxes with tangent-aligned rotations", "Expose drive_angle, belt_speed, and path_length"],
        "think_code_weak": ["Build a standalone two-pulley scene", "Draw the belt path and moving patch boxes", "Rotate both pulleys from the integrated speed law", "Sample the closed path for each patch", "Track max belt speed", "Print patch and speed diagnostics"],
        "think_code_precise": ["Use exact radius, spacing, ramp times, final omega, patch count, and dt", "Compute drive_angle as the analytic integral of drive_omega", "Build the path from straight tangent spans and semicircular arcs", "Orient each belt patch along the local tangent", "Print drive, belt, path, geometry, and object-count diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My belt-drive example only rotates two cylinders; it does not show a moving belt or verify the speed ramp. What should I repair?",
        "think_repair": ["Keep the two visible pulleys", "Add a closed tangent-and-arc belt path", "Add moving belt patch bodies sampled around that path", "Use belt_offset=radius*drive_angle", "Print drive omega, belt speed, sample patch, and path length"],
        "repair_answer": "Targeted repair:\n- Add a closed belt path made from the top tangent, right pulley arc, bottom tangent, and left pulley arc.\n- Place rectangular patch bodies along that path and update them with `belt_offset = radius*drive_angle`.\n- Compute `drive_angle` as the integral of the piecewise speed ramp.\n- Print `drive_omega`, `belt_speed`, `max_belt_speed`, `sample_patch`, `path_length`, and object counts in `--no-vis`.",
        "code_note": "This record is intentionally kinematic: the training signal is path-based belt visualization and speed-ramp verification.",
    }


def main() -> int:
    configs = [four_bar_gravity_config(), four_bar_control_config(), hydraulic_config(), belt_drive_config()]
    rows = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch013 initial records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
