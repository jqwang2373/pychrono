#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_010_accepted_partial.jsonl"


def single_pendulum_config() -> dict:
    diagnostics = ["com", "velocity", "angle", "hinge_gap", "max_hinge_gap", "tip", "min_com_y", "max_speed", "energy_proxy", "mass", "length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/mbs/single_pendulum/SinglePendulum.py",
        "source_group": "mbs",
        "domain": "official_single_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 2.0, "MASS": 1.0, "RADIUS": 0.2, "HINGE": [0, 0, 1], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "official-style single rigid pendulum",
        "mechanism_summary": "A visible cylindrical rigid pendulum starts horizontal and swings under negative-y gravity about a z-axis revolute hinge at [0,0,1].",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with COM, hinge gap, angle, tip, energy, and object-count diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "pivot cylinder"},
            {"name": "pendulum", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1.0, 1.0], "initial_com": [1, 0, 1], "visual": "red cylinder plus tip marker"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "between": ["ground", "pendulum"], "world_frame": [0, 0, 1]}],
        "validation": {"equations": ["hinge_gap=|world(local_hinge)-hinge|", "angle=atan2(body_x.y, body_x.x)", "energy=0.5*m*|v|^2+m*g*y"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000185",
        "name": "single rigid pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "official_single_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono single rigid pendulum like the basic MBS example, with a visible cylinder body and a no-vis hinge error check?",
        "precise_prompt": "Write a PyChrono NSC single rigid pendulum with gravity [0,-9.81,0], a 1 kg ChBody whose COM starts at [1,0,1], inertia [0.2,1,1], a red cylinder visual of length 2 and radius 0.2 along the body x-axis, a z-axis ChLinkLockRevolute hinge at [0,0,1], a fixed ground pivot visual, dt=0.001, and no-vis diagnostics for COM, velocity, angle, hinge gap, max hinge gap, tip position, min COM y, max speed, energy proxy, mass, length, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a simple rigid pendulum using a revolute joint.",
        "nl2api_precise_user": "Give me the graph for a 2 m, 1 kg cylindrical pendulum hinged at [0,0,1] and initially horizontal.",
        "think_api2nl_weak": ["Read the graph as a rigid-body pendulum", "Use ChBody rather than a point mass", "Use ChLinkLockRevolute for the hinge", "Add a cylinder visual aligned with the body x-axis", "Ask for hinge-gap and angle diagnostics"],
        "think_api2nl_precise": ["Preserve length, mass, inertia, COM, hinge frame, gravity, and step", "Map the cylinder to ChVisualShapeCylinder with a rotation", "Compute hinge_gap from the local hinge endpoint", "Use atan2 on the body x-axis for angle", "Require energy and tip-position diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with negative-y gravity", "Create a fixed ground with pivot visual", "Create a visible ChBody pendulum", "Connect it by ChLinkLockRevolute", "Validate hinge closure and COM motion"],
        "think_nl2api_precise": ["Map COM [1,0,1] to SetPos", "Map inertia [0.2,1,1] to SetInertiaXX", "Map hinge [0,0,1] to the revolute frame", "Compute tip and hinge points from local body coordinates", "Expose --no-vis diagnostics"],
        "think_code_weak": ["Build the NSC pendulum system", "Add visible ground pivot and pendulum cylinder", "Initialize the pendulum horizontal", "Add the revolute hinge", "Step under gravity", "Track hinge gap and speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, inertia, length, radius, hinge, gravity, and dt", "Attach a cylinder and tip marker to the pendulum body", "Compute angle=atan2(axis_y,axis_x)", "Track max_hinge_gap and min_com_y", "Compute energy_proxy=0.5*m*v^2+m*g*y", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My single-pendulum script draws a cylinder, but I cannot tell if the hinge is actually holding. What should I add?",
        "think_repair": ["Keep the rigid pendulum and revolute joint", "Compute the world position of the local hinge endpoint", "Compare it with the fixed hinge frame", "Track maximum hinge gap", "Print COM, angle, tip, and energy diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep the pendulum as a real `ChBody` with a cylinder visual.\n- Use `ChLinkLockRevolute` at the fixed world hinge, not a decorative pivot only.\n- Compute `hinge_gap = |world(local_hinge) - hinge_world|` after each step.\n- Print COM, velocity, angle, tip position, max hinge gap, and an energy proxy in `--no-vis`.",
        "code_note": "The core correctness check is revolute closure at the hinge, not just that the cylinder swings visually.",
    }


def slider_crank_config() -> dict:
    diagnostics = ["angle", "expected_angle", "piston_x", "piston_vx", "analytic_x", "pos_error", "max_pos_error", "crank_pin_gap", "wrist_gap", "max_joint_gap", "crank_radius", "rod_length", "motor_speed", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/mbs/slider_crank/SliderCrank.py",
        "source_group": "mbs",
        "domain": "official_motorized_slider_crank",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkMotorRotationSpeed", "ChLinkLockRevolute", "ChLinkLockPrismatic"],
        "constants": {"CRANK_CENTER": [-1, 0.5, 0], "CRANK_RADIUS": 0.4, "ROD_LENGTH": 1.5, "MOTOR_SPEED": 3.141592653589793, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "official-style motorized slider crank",
        "mechanism_summary": "A flywheel crank is motorized at constant angular speed, driving a connecting rod and a piston constrained by a prismatic guide.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with motor angle, analytic piston x, joint closure gaps, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC"},
        "bodies": [{"name": "floor", "api": "ChBodyEasyBox", "fixed": True}, {"name": "crank", "api": "ChBodyEasyCylinder"}, {"name": "rod", "api": "ChBodyEasyBox"}, {"name": "piston", "api": "ChBodyEasyCylinder"}],
        "links": [
            {"api": "ChLinkMotorRotationSpeed", "between": ["crank", "floor"], "speed": "pi rad/s"},
            {"api": "ChLinkLockRevolute", "role": "crank pin"},
            {"api": "ChLinkLockRevolute", "role": "wrist pin"},
            {"api": "ChLinkLockPrismatic", "role": "piston guide", "axis": "x"},
        ],
        "validation": {"equations": ["x=r*cos(theta)+sqrt(L^2-(r*sin(theta))^2)", "joint_gap=|world_point_a-world_point_b|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000186",
        "name": "official slider crank",
        "metadata": metadata,
        "graph": graph,
        "code_file": "official_slider_crank_curated.py",
        "weak_prompt": "Can you build a PyChrono slider-crank with a motorized flywheel, rod, and piston, and include a no-vis piston travel check?",
        "precise_prompt": "Write a PyChrono slider-crank using a floor truss, crank center [-1,0.5,0], crank radius 0.4, crank thickness 0.1, rod length 1.5, a flywheel cylinder driven by ChLinkMotorRotationSpeed at pi rad/s, revolute joints at the crank pin and wrist pin, an x-axis ChLinkLockPrismatic piston guide, dt=0.001, and no-vis diagnostics for motor angle, expected angle, piston x/vx, analytic piston x, position error, max position error, crank-pin gap, wrist-pin gap, max joint gap, crank radius, rod length, motor speed, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a motorized slider-crank mechanism.",
        "nl2api_precise_user": "Give me the graph for a crank radius 0.4 and rod length 1.5 slider-crank driven at pi rad/s.",
        "think_api2nl_weak": ["Read the graph as a motorized slider-crank", "Use a motor link for the crank drive", "Use revolute joints at crank and wrist pins", "Use a prismatic joint for piston x travel", "Ask for analytic piston and joint-gap diagnostics"],
        "think_api2nl_precise": ["Preserve crank center, radius, rod length, motor speed, and step", "Map ChLinkMotorRotationSpeed to pi rad/s", "Map piston guide to ChLinkLockPrismatic with x axis", "Use x=r*cos(theta)+sqrt(L^2-(r*sin(theta))^2)", "Require motor angle and closure gaps"],
        "think_nl2api_weak": ["Create floor, crank, rod, and piston bodies", "Drive the crank with ChLinkMotorRotationSpeed", "Connect rod to crank and piston with revolute joints", "Constrain piston with a prismatic joint", "Validate piston x and joint gaps"],
        "think_nl2api_precise": ["Map the flywheel to ChBodyEasyCylinder", "Map rod to ChBodyEasyBox", "Map piston to ChBodyEasyCylinder", "Map analytic piston travel from crank angle", "Expose no-vis diagnostics"],
        "think_code_weak": ["Build the four-body mechanism", "Add the constant-speed motor", "Add crank-pin and wrist-pin revolutes", "Add the piston prismatic guide", "Step the mechanism", "Compare piston x with analytic kinematics", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, motor speed, and dt", "Compute expected_angle=omega*t", "Compute analytic_x from crank radius and rod length", "Compute crank-pin and wrist-pin gaps", "Track max position error and joint gap", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My slider-crank animation moves, but I never verify the piston position or joint closure. What should I repair?",
        "think_repair": ["Keep the motorized slider-crank topology", "Compute analytic piston x from motor angle", "Measure crank-pin and wrist-pin closure gaps", "Track maximum position error", "Print diagnostics in no-vis mode"],
        "repair_answer": "Targeted repair:\n- Read `motor.GetMotorAngle()` and compare it with `omega*t`.\n- Compute the analytic piston coordinate from `r*cos(theta)+sqrt(L^2-(r*sin(theta))^2)`.\n- Measure crank-pin and wrist-pin closure gaps from body endpoint positions.\n- Print piston x, piston vx, position error, max error, and joint gaps in `--no-vis`.",
        "code_note": "This record grounds the mechanism in actual kinematics rather than only rendering the moving parts.",
    }


def basic_tsda_config() -> dict:
    diagnostics = ["position", "velocity", "length", "extension", "radial_speed", "spring_force", "analytic_force", "min_y", "max_extension", "max_speed", "mass", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/basic_tutorial_2024.py",
        "source_group": "ports",
        "domain": "basic_tsda_gravity_mass",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"INITIAL_LENGTH": 2.0, "MASS": 12.0, "STIFFNESS": 500.0, "DAMPING": 10.0, "GRAVITY": 9.81, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "basic gravity-loaded TSDA mass",
        "mechanism_summary": "A 12 kg visible mass starts at [2,0,0], hangs from a fixed anchor through a coil-rendered TSDA spring-damper, and falls under negative-y gravity.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with position, spring length/force, radial speed, gravity sag, and object-count diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 12.0, "initial_position": [2, 0, 0]}], "links": [{"api": "ChLinkTSDA", "rest_length": 2.0, "k": 500.0, "c": 10.0, "visual": "ChVisualShapeSpring coil"}], "validation": {"equations": ["extension=|p|-L0", "radial_speed=(p dot v)/|p|", "F=-k*extension-c*radial_speed"], "diagnostics": diagnostics}}
    return {
        "prefix": "pychrono_manual_gold_v2_000187",
        "name": "basic TSDA gravity mass",
        "metadata": metadata,
        "graph": graph,
        "code_file": "basic_tsda_gravity_mass_curated.py",
        "weak_prompt": "Can you make a basic PyChrono mass-on-spring tutorial with gravity, a coil spring visual, and no-vis spring force diagnostics?",
        "precise_prompt": "Write a PyChrono NSC tutorial system with gravity [0,-9.81,0], a fixed anchor at the origin, a visible 12 kg ChBodyEasySphere mass initially at [2,0,0], a ChLinkTSDA to ground with rest length 2.0, stiffness 500, damping 10, ChVisualShapeSpring coil visualization, dt=0.002, and no-vis diagnostics for position, velocity, current length, extension, radial speed, Chrono spring force, analytic spring force, min y, max extension, max speed, mass, k, c, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a basic gravity-loaded mass attached to a spring-damper.",
        "nl2api_precise_user": "Give me the graph for a 12 kg sphere at [2,0,0] connected to ground by a TSDA with L0=2, k=500, c=10.",
        "think_api2nl_weak": ["Read the graph as a gravity-loaded TSDA mass", "Use ChBodyEasySphere for mass and anchor visuals", "Use ChLinkTSDA for the spring-damper", "Render the connector with ChVisualShapeSpring", "Ask for length, force, and sag diagnostics"],
        "think_api2nl_precise": ["Preserve mass, rest length, k, c, gravity, and step", "Map extension to |p|-L0", "Map radial speed to p dot v / |p|", "Compute analytic force -k*x-c*v_radial", "Require min_y and max extension"],
        "think_nl2api_weak": ["Use ChSystemNSC with negative-y gravity", "Create fixed ground and anchor marker", "Create visible mass sphere at [L0,0,0]", "Add ChLinkTSDA with coil visual", "Validate spring length and force"],
        "think_nl2api_precise": ["Map initial length 2 to rest length and starting x", "Map mass 12 to SetMass", "Map k=500 and c=10 to TSDA setters", "Compute force diagnostics from radial motion", "Expose no-vis output"],
        "think_code_weak": ["Build the gravity-driven TSDA system", "Add visible anchor and mass", "Attach a coil-rendered spring-damper", "Step the mass under gravity", "Compute length, extension, and radial speed", "Track sag and max speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, initial length, k, c, gravity, and dt", "Use ChVisualShapeSpring, not a line, for the spring", "Compute extension=length-L0", "Compute analytic_force=-k*extension-c*radial_speed", "Track min_y and max_extension", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My basic spring tutorial shows a red ball falling, but the spring is just a line and there is no force check. What should I fix?",
        "think_repair": ["Keep the mass-anchor TSDA mechanism", "Use ChVisualShapeSpring for the connector", "Compute spring length and extension", "Compute radial speed and analytic force", "Print sag and force diagnostics"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLinkTSDA` from the mass to ground with L0=2, k=500, c=10.\n- Attach `ChVisualShapeSpring` so the spring renders as a coil.\n- Compute `extension=|p|-L0` and `radial_speed=(p dot v)/|p|`.\n- Print Chrono force, analytic force, min y, max extension, and max speed in `--no-vis`.",
        "code_note": "The useful signal is the gravity-loaded TSDA force balance plus correct coil visualization.",
    }


def gravity_config() -> dict:
    diagnostics = ["outer", "outer_speed", "outer_sum", "exact_error", "max_radius_error", "outer_energy", "satellites", "star_mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/connector_gravity_system.py",
        "source_group": "ports",
        "domain": "newtonian_gravity_satellite_orbits",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine"],
        "constants": {"G": 6.6743e-11, "MASS_STAR": 1e20, "MASS_SATELLITE": 1000.0, "ORBIT_RADII": [200000.0, 400000.0, 800000.0, 1000000.0], "STEP": 1000.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "Newtonian gravity satellite orbit replay",
        "mechanism_summary": "Four light satellites orbit a massive central body under inverse-square gravity, using RK4 integration and scaled sphere visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with outer orbit state, exact circular-orbit error, radius error, energy, and object counts."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "manual_integration": "RK4 inverse-square gravity"}, "bodies": [{"name": "star", "api": "ChBodyEasySphere", "fixed": True, "mass_parameter": 1e20}, {"name": "satellites", "api": "ChBodyEasySphere", "count": 4, "kinematically_updated": True}], "equations": {"acceleration": "a=-G*M*r/|r|^3", "circular_speed": "v=sqrt(G*M/r)"}, "validation": {"diagnostics": diagnostics}}
    return {
        "prefix": "pychrono_manual_gold_v2_000188",
        "name": "Newtonian gravity satellites",
        "metadata": metadata,
        "graph": graph,
        "code_file": "newtonian_gravity_orbits_curated.py",
        "weak_prompt": "Can you make a PyChrono satellite-orbit demo with a central body and four satellites, and print a no-vis orbital error check?",
        "precise_prompt": "Write a PyChrono Newtonian gravity orbit replay with zero built-in gravity, G=6.6743e-11, central mass 1e20, four 1000 kg satellites at radii 2e5, 4e5, 8e5, and 1e6 with circular speeds sqrt(G*M/r), RK4 integration step 1000, scaled visible sphere positions using 1e-6, and no-vis diagnostics for outer satellite position, outer speed, coordinate sum, exact circular-orbit error, max radius error, outer energy, satellite count, star mass, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a small Newtonian satellite orbit demo in PyChrono.",
        "nl2api_precise_user": "Give me the graph for four circular orbits around a 1e20 kg central mass using a=-G*M*r/|r|^3.",
        "think_api2nl_weak": ["Read the graph as an inverse-square gravity orbit replay", "Use ChSystemNSC only for visualization and time", "Use RK4 to integrate satellite positions", "Show star and satellites as visible spheres", "Ask for orbit error and energy diagnostics"],
        "think_api2nl_precise": ["Preserve G, star mass, satellite mass, radii, scale, and step", "Map initial speed to sqrt(G*M/r)", "Map acceleration to -G*M*r/|r|^3", "Compare outer satellite with exact circular position", "Require radius error and energy"],
        "think_nl2api_weak": ["Create a zero-gravity Chrono scene", "Add fixed central star visual", "Add four kinematic satellite visuals", "Integrate physical states with RK4", "Validate against circular orbit formulas"],
        "think_nl2api_precise": ["Map each radius to an initial position and velocity", "Map scale 1e-6 to visual positions", "Compute exact circular position for the outer orbit", "Compute specific energy-like diagnostic", "Expose no-vis orbital errors"],
        "think_code_weak": ["Build the orbit visualization system", "Initialize star and satellites", "Integrate inverse-square acceleration with RK4", "Update scaled satellite visuals", "Compute outer exact circular orbit", "Track max radius error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact G, masses, radii, visual scale, and step", "Compute acceleration=-G*M*r/r^3", "Set initial velocity sqrt(G*M/r)", "Compute exact_error against circular_position(r,t)", "Compute orbital energy", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My orbit demo just moves dots on circles and does not verify the gravity equation. What should I repair?",
        "think_repair": ["Keep the star and satellite visuals", "Integrate the inverse-square acceleration", "Initialize circular velocities from sqrt(G*M/r)", "Compare with exact circular positions", "Print radius and energy diagnostics"],
        "repair_answer": "Targeted repair:\n- Maintain physical state vectors in real units, not just visual positions.\n- Integrate `a=-G*M*r/|r|^3` with RK4.\n- Initialize each satellite with `v=sqrt(G*M/r)`.\n- Update the visible bodies using a scale factor only for rendering.\n- Print outer exact-position error, max radius error, speed, and orbital energy in `--no-vis`.",
        "code_note": "The record teaches inverse-square gravity and RK4 validation, while Chrono supplies the visible bodies and timing shell.",
    }


def main() -> int:
    configs = [single_pendulum_config(), slider_crank_config(), basic_tsda_config(), gravity_config()]
    rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch010 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
