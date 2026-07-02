#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_013_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000253",
    "pychrono_manual_gold_v2_000254",
    "pychrono_manual_gold_v2_000255",
    "pychrono_manual_gold_v2_000256",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def prismatic_tsda_config() -> dict:
    diagnostics = ["pos", "vel", "x", "vx", "spring_length", "spring_velocity", "spring_force", "model_force", "load", "max_abs_x", "max_abs_force", "speed", "max_speed", "guide_error", "k", "c", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_linear_spring_damper.py",
        "source_group": "ports",
        "domain": "prismatic_tsda_slider",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"STIFFNESS": 2000.0, "DAMPING": 20.0, "LOAD": 1.0, "MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "prismatic slider with physical TSDA spring-damper",
        "mechanism_summary": "A 1 kg slider is constrained to the x axis by `ChLinkLockPrismatic`, pulled by a +x constant force, and resisted by a physical `ChLinkTSDA` with a coil spring visual.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with x/vx, TSDA length/rate/force, analytic model force, guide error, speed maxima, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "anchor sphere and x rail"},
            {"name": "slider", "api": "ChBodyEasyBox", "mass": 1.0, "size": [0.12, 0.08, 0.08], "visual": "blue box slider"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "axis": "x via Q_ROTATE_Z_TO_X", "between": ["slider", "ground"]},
            {"api": "ChLinkTSDA", "rest_length": 0.0, "k": 2000.0, "c": 20.0, "visual": "red ChVisualShapeSpring coil"},
            {"api": "ChLinkTSDA", "role": "offset visual coil only", "k": 0.0, "c": 0.0},
        ],
        "loads": [{"api": "ChForce", "component": "F_x", "function": "ChFunctionConst(1.0)"}],
        "equations": ["F_s=-k*x-c*vx", "guide_error=|y|+|z|", "x is the TSDA length because rest_length=0"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000253",
        "name": "prismatic TSDA slider",
        "metadata": metadata,
        "graph": graph,
        "code_file": "prismatic_tsda_slider_curated.py",
        "weak_prompt": "Can you make a PyChrono slider on a prismatic guide with a real coil spring-damper and a constant pull force, plus no-vis force diagnostics?",
        "precise_prompt": "Write a PyChrono zero-gravity prismatic slider with a 1 kg blue box, a `ChLinkLockPrismatic` aligned with x using `Q_ROTATE_Z_TO_X`, a physical `ChLinkTSDA` from the slider origin to ground with rest length 0, stiffness 2000, damping 20, a red `ChVisualShapeSpring` coil, an optional offset zero-force coil for readability, a constant `ChForce` of +1 N in x, dt=0.001, and no-vis diagnostics for position, velocity, x, vx, spring length, spring rate, TSDA force, model force `-k*x-c*vx`, load, max displacement, max force, speed, guide error, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a one-dimensional spring-damper slider with a constant force.",
        "nl2api_precise_user": "Give me the object graph for a 1 kg prismatic x-slider with `ChLinkTSDA` k=2000, c=20, rest length 0, and +1 N x load.",
        "think_api2nl_weak": ["Read the graph as a physical 1D slider-spring system", "Mention the prismatic guide and constant pull force", "Require a coil spring visual attached to the TSDA", "Use F_s=-k*x-c*vx as validation", "Ask for guide-error and speed diagnostics"],
        "think_api2nl_precise": ["Preserve mass, stiffness, damping, load, guide orientation, rest length, and dt", "Map the guide to ChLinkLockPrismatic with Q_ROTATE_Z_TO_X", "Map the physical spring to ChLinkTSDA", "Map the x load to ChForce.SetF_x", "Require spring length/rate/force and model_force"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a fixed ground and visible slider body", "Constrain the slider with ChLinkLockPrismatic", "Connect slider to ground with a physical TSDA spring-damper", "Apply a constant +x force and validate force balance"],
        "think_nl2api_precise": ["Map rest_length=0 so TSDA length equals slider x displacement", "Set k=2000 and c=20 on the TSDA", "Attach ChVisualShapeSpring to the physical spring", "Compute model_force=-k*x-c*vx", "Expose guide_error and max_abs_force"],
        "think_code_weak": ["Build the x-axis guide and slider", "Add the physical TSDA with coil visualization", "Apply the constant x load", "Advance the 1D dynamics", "Track displacement, force, speed, and guide error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, k, c, load, guide orientation, and dt", "Use ChLinkLockPrismatic rather than unconstrained motion", "Use ChLinkTSDA for the real spring-damper", "Compute model_force from x and vx", "Track max displacement, max force, and max speed", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My slider-spring example shows a spring, but the box is not actually constrained to a line and the no-vis output only prints x. What should I fix?",
        "think_repair": ["Keep the slider and spring mechanism", "Add ChLinkLockPrismatic along x", "Use ChLinkTSDA for the physical spring", "Apply load through ChForce.SetF_x", "Print spring length, rate, force, model_force, and guide_error"],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkLockPrismatic` initialized with `Q_ROTATE_Z_TO_X` so the slider moves only along x.\n- Use `ChLinkTSDA` with rest length 0, k=2000, c=20, and `ChVisualShapeSpring` for the physical spring.\n- Apply the +x load via `ChForce.SetF_x(ChFunctionConst(1.0))`.\n- In `--no-vis`, print `x`, `vx`, spring length/rate/force, `model_force=-k*x-c*vx`, guide error, and object counts.",
        "code_note": "This record distinguishes a real TSDA spring-damper from a merely decorative spring visual.",
    }


def revolute_torque_config() -> dict:
    diagnostics = ["angle", "omega", "alpha", "expected_angle", "expected_omega", "angle_error", "omega_error", "max_abs_angle_error", "tip", "tip_speed", "max_tip_speed", "torque", "inertia_z", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_revolute_z.py",
        "source_group": "ports",
        "domain": "revolute_z_constant_torque_arm",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkForce", "ChVisualShapeBox", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"TORQUE_Z": 1.0, "INERTIA_Z": 1.0, "MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "revolute-Z arm under constant torque",
        "mechanism_summary": "A visible unit-inertia arm is constrained by a revolute-Z joint and driven through the joint actuator `ForceRz()` with a constant 1 N m torque.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle/rate, expected constant-acceleration solution, errors, tip motion, torque, inertia, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "dark revolute hub"},
            {"name": "arm", "api": "ChBody", "mass": 1.0, "inertia": [1, 1, 1], "visual": "blue arm and red tip marker"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "frame": "origin, z-axis", "actuation": "ForceRz active with torque 1.0"}],
        "equations": ["alpha=tau/Izz", "theta_expected=0.5*alpha*t^2", "omega_expected=alpha*t", "tip_speed=|omega x r_tip|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000254",
        "name": "revolute-Z constant torque arm",
        "metadata": metadata,
        "graph": graph,
        "code_file": "revolute_z_torque_arm_curated.py",
        "weak_prompt": "Can you make a PyChrono revolute-Z arm driven by a constant torque and print whether its angle follows the expected constant-acceleration solution?",
        "precise_prompt": "Write a PyChrono zero-gravity revolute-Z torque test with a 1 kg rigid arm of inertia `(1,1,1)`, a fixed ground hub at the origin, a `ChLinkLockRevolute` about z, active `ForceRz()` applying constant torque 1.0, blue arm and red tip visuals, dt=0.001, and no-vis diagnostics for angle, angular speed, angular acceleration `tau/Izz`, expected angle `0.5*alpha*t^2`, expected speed `alpha*t`, angle/speed errors, max angle error, tip position, tip speed, max tip speed, torque, inertia, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a revolute joint with a constant torque actuator.",
        "nl2api_precise_user": "Give me the graph for a unit-inertia revolute-Z arm with `ForceRz()` applying 1 N m and no gravity.",
        "think_api2nl_weak": ["Read the graph as a joint torque benchmark", "Mention the arm is physically constrained by a revolute-Z joint", "Ask for torque through ForceRz, not direct pose editing", "Use alpha=tau/Izz as validation", "Require angle, omega, and tip diagnostics"],
        "think_api2nl_precise": ["Preserve mass, inertia, torque, zero gravity, joint axis, and dt", "Map the revolute to ChLinkLockRevolute", "Map constant torque to ForceRz.SetActuatorForceTorque", "Map expected theta and omega from constant acceleration", "Require angle_error and omega_error"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground and visible rigid arm", "Add a ChLinkLockRevolute at the origin", "Activate ForceRz with constant torque", "Validate against constant-acceleration rotation"],
        "think_nl2api_precise": ["Map Izz=1 and tau=1 so alpha=1", "Map theta_expected=0.5*t^2", "Map omega_expected=t", "Compute tip position from the arm local marker", "Expose max_abs_angle_error and max_tip_speed"],
        "think_code_weak": ["Build the hub and visible arm body", "Constrain it with a revolute-Z joint", "Apply constant joint torque through ForceRz", "Advance the rotational dynamics", "Compare angle and speed to tau/I", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, inertia, torque, zero gravity, and dt", "Use ChLinkLockRevolute rather than free body rotation", "Set ForceRz active and assign torque", "Compute expected theta and omega analytically", "Track tip speed and angle error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My revolute torque demo sets the body angular velocity manually, so it is not testing the joint actuator. How should I repair it?",
        "think_repair": ["Keep the revolute-Z arm", "Move torque into joint.ForceRz", "Use unit inertia for a simple analytic check", "Compute theta_expected=0.5*t^2", "Print angle and omega errors"],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkLockRevolute` at the origin and call `joint.ForceRz().SetActive(True)`.\n- Apply the torque with `SetActuatorForceTorque(1.0)` instead of overwriting body state.\n- With `Izz=1`, compare the result to `theta=0.5*t^2` and `omega=t`.\n- Print angle, angular speed, expected values, errors, tip motion, and object counts in `--no-vis`.",
        "code_note": "The record teaches joint actuation through `ForceRz()` plus a direct analytic rotation check.",
    }


def orbit_config() -> dict:
    diagnostics = ["pos", "vel", "radius", "radius_error", "max_abs_radius_error", "speed", "circular_speed", "speed_error", "energy_error", "max_abs_energy_error", "angular_momentum_z", "y_over_r", "central_mass", "satellite_mass", "visual_bodies", "system_bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_gravity_orbit.py",
        "source_group": "ports",
        "domain": "newtonian_two_body_orbit_visualizer",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine"],
        "constants": {"CENTRAL_MASS": 1e25, "SATELLITE_MASS": 1e3, "ORBIT_RADIUS": 1e5, "G": 6.6743e-11, "VIS_SCALE": 1e-5},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "Newtonian orbit visualizer",
        "mechanism_summary": "A scaled visual satellite follows an explicitly integrated Newtonian orbit around a fixed central mass; no-vis output checks radius, speed, energy, and angular momentum.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with orbit position/velocity, radius and energy drift, circular speed, angular momentum, y/r, mass constants, and visual object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visual shell plus explicit orbit integration"},
        "bodies": [
            {"name": "central", "api": "ChBodyEasySphere", "fixed": True, "visual": "yellow central body"},
            {"name": "satellite", "api": "ChBodyEasySphere", "position": "scaled physical position", "visual": "blue satellite"},
            {"name": "orbit_guide", "api": "ChBody", "fixed": True, "visual": "ChVisualShapeLine circular guide"},
        ],
        "state": {"pos0": [100000.0, 0, 0], "vel0": [0, "sqrt(G*M/R)", 0], "stepper": "semi-implicit Euler"},
        "equations": ["a=-G*M0*r/|r|^3", "v_c=sqrt(G*M0/R)", "E=0.5*m*|v|^2-G*M0*m/|r|", "h_z=m*(x*vy-y*vx)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000255",
        "name": "Newtonian orbit visualizer",
        "metadata": metadata,
        "graph": graph,
        "code_file": "newtonian_orbit_curated.py",
        "weak_prompt": "Can you make a PyChrono orbit visualizer with a fixed central body, a scaled satellite, and no-vis checks for radius and energy drift?",
        "precise_prompt": "Write a PyChrono Newtonian orbit visualizer with central mass `1e25`, satellite mass `1e3`, physical radius `1e5`, gravitational constant `6.6743e-11`, initial satellite speed `sqrt(G*M/R)`, no global Chrono gravity, explicit semi-implicit Euler update `a=-G*M*r/|r|^3`, visual scale `1/R`, a yellow fixed central sphere, blue satellite sphere, circular guide line, and no-vis diagnostics for physical position/velocity, radius, radius error, max radius error, speed, circular speed, speed error, energy error, max energy error, angular momentum z, `y/R`, mass constants, visual body count, system body count, and links.",
        "nl2api_weak_user": "I need the PyChrono API graph for a scaled Newtonian orbit animation with headless conservation checks.",
        "nl2api_precise_user": "Give me the graph for a satellite at radius 1e5 around mass 1e25 using `a=-G*M*r/r^3`, scaled visuals, and diagnostics for energy/radius drift.",
        "think_api2nl_weak": ["Read the graph as explicit orbital dynamics with PyChrono visualization", "Mention fixed central body, scaled satellite, and orbit guide", "Ask for Newtonian acceleration and circular-speed initialization", "Use radius and energy drift as validation", "Require no-vis conservation diagnostics"],
        "think_api2nl_precise": ["Preserve masses, radius, G, visual scale, and initial circular speed", "Map bodies to visual spheres and a guide line", "Map integration to semi-implicit Euler over a state vector", "Map energy and angular momentum formulas", "Require radius_error, energy_error, and y_over_r"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visualization container", "Create central body, satellite, and orbit guide visuals", "Store physical pos/vel separately from scaled visual position", "Step the Newtonian orbit explicitly", "Validate radius, speed, energy, and angular momentum"],
        "think_nl2api_precise": ["Map v0=sqrt(G*M0/R)", "Map a=-G*M0*r/|r|^3", "Map E=0.5*m*v^2-G*M0*m/r", "Map h_z=m*(x*vy-y*vx)", "Expose visual_bodies and system_bodies separately"],
        "think_code_weak": ["Build the scaled visual orbit scene", "Initialize physical orbit state", "Integrate acceleration and velocity manually", "Update the satellite visual from scaled position", "Track radius and energy drift", "Print no-vis orbital diagnostics"],
        "think_code_precise": ["Use exact masses, G, radius, initial speed, and visual scale", "Use no global gravity because the inverse-square law is explicit", "Advance state with semi-implicit Euler", "Compute energy and angular momentum from physical units", "Track max radius and energy errors", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My orbit demo just moves a sphere around a circle and does not show whether the inverse-square law is being integrated. What should I repair?",
        "think_repair": ["Keep the central body and scaled satellite visuals", "Store physical pos and vel separately", "Integrate a=-G*M*r/|r|^3", "Update the visual from scaled physical position", "Print radius, speed, energy, and angular-momentum diagnostics"],
        "repair_answer": "Targeted repair:\n- Do not prescribe a circular path directly; integrate the state with `a=-G*M*r/|r|^3`.\n- Keep the visual position scaled by `1/R` so the scene is inspectable.\n- Compute circular speed with `sqrt(G*M/R)` for the initial velocity.\n- In `--no-vis`, print radius error, speed error, energy error, angular momentum z, `y/R`, and visual object counts.",
        "code_note": "The record teaches explicit inverse-square dynamics while still using PyChrono bodies for visualization.",
    }


def slider_crank_3d_config() -> dict:
    diagnostics = ["slider", "slider_speed", "max_slider_speed", "crank_omega", "conrod_omega", "joint_gaps", "max_joint_gap", "conrod_norm", "slider_lateral_error", "L_AB", "L_BC", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/slider_crank_3d_test.py",
        "source_group": "ports",
        "domain": "spatial_slider_crank_3d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkLockPrismatic", "ChLinkLockSpherical"],
        "constants": {"L_AB": 0.08, "L_BC": 0.30, "Y_A": 0.10, "Z_A": 0.12, "M_AB": 0.12, "M_BC": 0.50, "M_SLIDER": 2.0, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "spatial slider-crank with spherical rod joints",
        "mechanism_summary": "A 3D crank AB, connecting rod BC, and slider block form a spatial slider-crank using a revolute support, x-prismatic slider guide, and spherical joints at B and C.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with slider pose/speed, crank and conrod angular velocities, spherical/revolute joint gaps, conrod norm, lateral slider error, lengths, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]},
        "geometry": {"A": [0, 0.10, 0.12], "B": [0, 0.10, 0.20], "C": ["sqrt(L_BC^2-Y_A^2-(Z_A+L_AB)^2)", 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "support post, base plate, and slider rails"},
            {"name": "crank_AB", "api": "ChBodyEasyBox", "length_z": 0.08, "mass": 0.12, "initial_ang_vel": [6, 0, 0]},
            {"name": "conrod_BC", "api": "ChBodyEasyBox", "length_x": 0.30, "mass": 0.50, "initial_orientation": "x-axis aligned from B to C"},
            {"name": "slider", "api": "ChBodyEasyBox", "mass": 2.0, "initial_position": "C", "initial_velocity": [0.24, 0, 0]},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["crank_AB", "ground"], "point": "A", "orientation": "Q_ROTATE_Z_TO_X"},
            {"api": "ChLinkLockPrismatic", "between": ["slider", "ground"], "point": "C", "orientation": "Q_ROTATE_Z_TO_X"},
            {"api": "ChLinkLockSpherical", "between": ["conrod_BC", "crank_AB"], "point": "B"},
            {"api": "ChLinkLockSpherical", "between": ["slider", "conrod_BC"], "point": "C"},
        ],
        "equations": ["x_C=sqrt(L_BC^2-Y_A^2-(Z_A+L_AB)^2)", "joint_gap_i=||endpoint_a-endpoint_b||", "slider_lateral_error=|y|+|z|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000256",
        "name": "spatial 3D slider-crank",
        "metadata": metadata,
        "graph": graph,
        "code_file": "spatial_slider_crank_3d_curated.py",
        "weak_prompt": "Can you make a PyChrono 3D slider-crank with spherical rod joints and a no-vis report of slider motion and joint gaps?",
        "precise_prompt": "Write a PyChrono spatial slider-crank with gravity `(0,0,-9.81)`, crank length `L_AB=0.08`, connecting rod length `L_BC=0.30`, support point `A=(0,0.10,0.12)`, crank end `B=(0,0.10,0.20)`, slider point `C=(sqrt(L_BC^2-Y_A^2-(Z_A+L_AB)^2),0,0)`, a 0.12 kg blue crank with initial angular velocity `(6,0,0)`, a 0.50 kg red connecting rod oriented from B to C, a 2 kg yellow slider with initial x velocity 0.24, a revolute joint at A, x-prismatic guide at C, spherical joints at B and C, dt=0.0002, rail/support visuals, and no-vis diagnostics for slider pose/speed, max slider speed, crank and conrod angular velocities, joint gaps, max joint gap, conrod norm, slider lateral error, link lengths, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a spatial slider-crank with a revolute crank, spherical rod joints, and a prismatic slider.",
        "nl2api_precise_user": "Give me the object graph for the 3D slider-crank with AB=0.08, BC=0.30, A=(0,0.10,0.12), B=(0,0.10,0.20), and slider point C solved from the rod length.",
        "think_api2nl_weak": ["Read the graph as a spatial constraint mechanism", "Mention revolute support, two spherical joints, and a prismatic slider", "Ask for visible rods, rails, and joint markers", "Use endpoint gaps as validation", "Require slider speed and angular velocity diagnostics"],
        "think_api2nl_precise": ["Preserve geometry points, masses, inertias, initial velocities, gravity, and dt", "Map the crank support to ChLinkLockRevolute", "Map the slider guide to ChLinkLockPrismatic", "Map B and C to ChLinkLockSpherical", "Require joint gaps and slider lateral error"],
        "think_nl2api_weak": ["Use ChSystemNSC with -z gravity", "Create ground rails, crank, conrod, and slider bodies", "Compute C from the rod-length equation", "Add revolute, prismatic, and spherical constraints", "Validate endpoint gaps and slider motion"],
        "think_nl2api_precise": ["Map x_C=sqrt(L_BC^2-Y_A^2-(Z_A+L_AB)^2)", "Orient the conrod x-axis from B to C", "Use Q_ROTATE_Z_TO_X for crank support and slider guide frames", "Compute gaps from transformed crank/rod endpoints", "Expose max_joint_gap and conrod_norm"],
        "think_code_weak": ["Build the spatial slider-crank geometry", "Add visible support, rails, crank, rod, and slider", "Initialize the four constraints at A, B, and C", "Advance the constrained dynamics", "Compute endpoint joint gaps and slider lateral error", "Print no-vis mechanism diagnostics"],
        "think_code_precise": ["Use exact lengths, points, masses, velocities, gravity, and dt", "Create crank and rod local markers for endpoints", "Use ChLinkLockSpherical for ball joints at B and C", "Use ChLinkLockPrismatic for the x slider guide", "Track max joint gap and slider speed", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My 3D slider-crank has the bodies in the right places, but the connecting rod endpoints drift away from the crank and slider. What should I repair?",
        "think_repair": ["Keep the spatial crank, rod, and slider geometry", "Add spherical joints at B and C", "Add the revolute crank support and prismatic slider guide", "Compute endpoint gaps from local markers", "Print max_joint_gap and slider lateral error"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkLockSpherical` at B between the conrod and crank and at C between the conrod and slider.\n- Keep the support revolute at A and the x-prismatic slider guide at C.\n- Orient the connecting rod from B to C so its local x endpoints match the spherical joint locations.\n- In `--no-vis`, compute the A, B, and C endpoint gaps plus `slider_lateral_error`; those numbers prove the mechanism is constrained, not just drawn.",
        "code_note": "The record emphasizes spatial constraint topology: revolute, prismatic, and spherical joints must all be present and verified.",
    }


def main() -> int:
    configs = [prismatic_tsda_config(), revolute_torque_config(), orbit_config(), slider_crank_3d_config()]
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
