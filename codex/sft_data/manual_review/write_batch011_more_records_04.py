#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_011_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000217",
    "pychrono_manual_gold_v2_000218",
    "pychrono_manual_gold_v2_000219",
    "pychrono_manual_gold_v2_000220",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def stribeck_config() -> dict:
    diagnostics = ["v_band", "dynamic_friction", "static_offset", "stiffness", "rel_damping", "u", "v", "friction", "add_force", "spring_length", "max_spring_length", "max_abs_u", "max_abs_friction", "max_band_speed", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mass_spring_friction_interactive.py",
        "source_group": "ports",
        "domain": "interactive_stribeck_friction_mass",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBody", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"DYNAMIC_FRICTION": 40.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "interactive Stribeck friction mass with belt and spring",
        "mechanism_summary": "A visible mass oscillates on a moving belt, connected to a fixed anchor by a coil spring, while Stribeck-like friction and optional load arrows are updated from interactive parameter schedules.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with band speed, friction constants, stiffness/damping schedules, displacement, velocity, friction force, spring length, maxima, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic replay of an interactive mass-spring-friction parameter study"},
        "bodies": [
            {"name": "moving_band", "api": "ChBodyEasyBox", "fixed": True, "visual": "moving grey belt band"},
            {"name": "mass", "api": "ChBodyEasyBox", "fixed": True, "motion": "x=0.5+u(t)", "visual": "blue mass block"},
            {"name": "spring_anchor", "api": "ChBody", "fixed": True, "visual": "anchor sphere"},
        ],
        "links": [{"api": "ChLinkTSDA", "between": ["mass", "spring_anchor"], "role": "zero-force visible coordinate spring", "visual": "ChVisualShapeSpring"}],
        "visuals": [{"api": "ChVisualShapeSegment", "count": 2, "role": "friction and optional-load arrows"}],
        "equations": ["v_band=4+3*sin(0.35*t)^2", "u=0.065*sin(10*t)*exp(-0.03*t)", "v=du/dt", "F_f=(40+offset*exp(-|v|/0.1))*sign(v)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000217",
        "name": "interactive Stribeck friction mass",
        "metadata": metadata,
        "graph": graph,
        "code_file": "interactive_stribeck_friction_mass_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a mass on a moving belt with Stribeck-style friction, a visible spring, and a no-vis summary of the friction and displacement history?",
        "precise_prompt": "Write a PyChrono zero-gravity interactive Stribeck friction mass demo with a moving belt visual, a blue mass block, a fixed anchor, a zero-force `ChLinkTSDA` rendered with `ChVisualShapeSpring`, dynamic friction 40, band speed `4+3*sin(0.35*t)^2`, static offset ramping from about 3 to 10, stiffness `400+220*sin(0.55*t)^2`, relative damping `0.002+0.018*sin(0.40*t)^2`, displacement `0.065*sin(10*t)*exp(-0.03*t)`, friction `(40+offset*exp(-abs(v)/0.1))*sign(v)`, friction/load arrows, dt=0.001, and no-vis diagnostics for band speed, dynamic friction, static offset, stiffness, damping, displacement, velocity, friction, add-force state, spring length, max spring length, max displacement, max friction, max band speed, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual Stribeck friction mass on a moving belt with a spring.",
        "nl2api_precise_user": "Give me the graph for a belt-driven friction mass with dynamic friction 40, scheduled static offset, scheduled stiffness/damping, a zero-force TSDA coil, and force arrows.",
        "think_api2nl_weak": ["Read the graph as an interactive mass-spring-friction replay", "Mention the moving belt, mass, anchor, spring, and arrows", "Ask for Stribeck friction and displacement diagnostics", "Keep the TSDA spring visual explicit", "Require no-vis maxima and object counts"],
        "think_api2nl_precise": ["Preserve the band speed, displacement, stiffness, damping, and friction formulas", "Map the mass and belt to ChBodyEasyBox visuals", "Map the visible spring to ChLinkTSDA plus ChVisualShapeSpring", "Map arrows to mutable ChVisualShapeSegment visuals", "Require spring length and maxima diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create the belt, mass, anchor, and visible spring", "Update mass and belt kinematically from schedules", "Compute Stribeck-like friction from velocity", "Validate displacement, friction, spring length, and maxima"],
        "think_nl2api_precise": ["Map v_band=4+3*sin(0.35*t)^2", "Map u=0.065*sin(10*t)*exp(-0.03*t)", "Map F_f=(40+offset*exp(-|v|/0.1))*sign(v)", "Map scheduled stiffness and relative damping", "Expose max_abs_u, max_abs_friction, and max_band_speed"],
        "think_code_weak": ["Build the visual friction mass scene", "Add belt, mass, anchor, spring, and arrows", "Update kinematic state from time schedules", "Compute velocity and Stribeck-like friction", "Track spring length and maxima", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact schedules and dt", "Render the spring as a coil through ChLinkTSDA", "Use mutable segments for friction and load arrows", "Compute friction from velocity and static offset", "Track max spring length, max displacement, max friction, and max belt speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My belt-friction mass demo moves, but it does not show the spring or tell me whether the friction law is changing with the scheduled parameters. What should I repair?",
        "think_repair": ["Keep the moving belt and mass", "Add a visible TSDA coil between mass and anchor", "Compute scheduled band speed, stiffness, damping, and static offset", "Compute friction from velocity and Stribeck-like offset", "Print friction, displacement, spring length, and maxima"],
        "repair_answer": "Targeted repair:\n- Add a fixed anchor and a zero-force `ChLinkTSDA` with `ChVisualShapeSpring` so the connector renders as a coil.\n- Compute and print the scheduled `v_band`, static offset, stiffness, and relative damping.\n- Compute `F_f=(40+offset*exp(-abs(v)/0.1))*sign(v)` and display it with a mutable arrow.\n- In `--no-vis`, print displacement, velocity, friction, add-force state, spring length, maxima, and object counts.",
        "code_note": "The record teaches the friction parameter schedule and the visual spring/arrow representation rather than a generic oscillator.",
    }


def rotor_runup_config() -> dict:
    diagnostics = ["shaft", "omega", "omega_x_hz", "max_omega_x", "max_shaft_radius", "spring_extensions", "max_spring_extension", "torque_x", "eps", "omega0", "k", "c", "bushings", "visual_springs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_rotor_3d_runup.py",
        "source_group": "ports",
        "domain": "torque_driven_laval_rotor_runup",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadBodyTorque", "ChLoadContainer", "ChMatrix66d"],
        "constants": {"LENGTH": 1.0, "MASS": 2.0, "RADIUS": 0.75, "DISK_LENGTH": 0.2, "STIFFNESS": 800.0, "DAMPING": 0.22627417, "TORQUE_X": 0.2, "EPS": 0.00148, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "torque-driven Laval rotor runup",
        "mechanism_summary": "An eccentric disk/shaft rotor receives a body-fixed x torque and is supported by two Cartesian bushing bearings with zero-force TSDA coil visuals that show bearing compliance.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with shaft point, angular velocity, speed in Hz, bearing spring extensions, max shaft radius, torque, eccentricity, stiffness/damping, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "rotor", "api": "ChBody", "mass": 2.0, "inertia": ["Jxx=0.5*m*R^2", "Jyy=Jzz=0.25*m*R^2+m*disk_length^2/12"], "visual": "disk, eccentric shaft, COM marker, shaft marker, body axes"},
            {"name": "bearing_supports", "api": "ChBodyEasyBox", "count": 2, "fixed": True, "positions": [[-0.5, 0, 0], [0.5, 0, 0]]},
        ],
        "links": [
            {"api": "ChLinkBushing", "count": 2, "role": "Cartesian bearing spring-dampers", "k": [800, 800, 800], "c": [0.22627417, 0.22627417, 0.22627417]},
            {"api": "ChLinkTSDA", "count": 2, "role": "zero-force visible bearing coils", "visual": "ChVisualShapeSpring"},
        ],
        "loads": [{"api": "ChLoadBodyTorque", "body_fixed_torque": [0.2, 0, 0]}],
        "equations": ["omega0=sqrt(2*k/m)", "c=2*omega0*zeta*m", "shaft=rotor.TransformPointLocalToParent([0,-eps,0])", "omega_x_hz=omega_x/(2*pi)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000218",
        "name": "torque-driven Laval rotor runup",
        "metadata": metadata,
        "graph": graph,
        "code_file": "laval_rotor_runup_curated.py",
        "weak_prompt": "Can you make a PyChrono Laval rotor runup demo with eccentric shaft geometry, bearing spring-dampers, visible bearing coils, and no-vis rotor-speed diagnostics?",
        "precise_prompt": "Write a PyChrono torque-driven Laval rotor runup with zero gravity, length 1.0, disk mass 2.0, disk radius 0.75, disk length 0.2, eccentricity eps=0.00148, bearing anchors at x=+/-0.5, two `ChLinkBushing` Cartesian bearing supports with stiffness 800 and damping 2*sqrt(2*800/2)*0.002*2, a body-fixed `ChLoadBodyTorque` [0.2,0,0], visible disk/shaft/body axes, two zero-force TSDA bearing coils rendered by `ChVisualShapeSpring`, dt=0.001, and no-vis diagnostics for shaft marker position, angular velocity, omega_x_hz, max omega_x, max shaft radius, coil spring extensions, max extension, torque, eps, omega0, stiffness, damping, bushing count, visual spring count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a torque-driven eccentric Laval rotor with bearing coils.",
        "nl2api_precise_user": "Give me the graph for a mass-2 Laval rotor with eps=0.00148, two k=800 Cartesian bushing bearings, c from zeta=0.002, and a body-fixed x torque 0.2.",
        "think_api2nl_weak": ["Read the graph as a Laval rotor runup", "Mention eccentric shaft geometry, bearing bushings, and torque", "Keep visible coil springs separate from physical bushings", "Ask for shaft marker and speed diagnostics", "Keep no-vis validation"],
        "think_api2nl_precise": ["Preserve mass, inertia formulas, eps, stiffness, damping, torque, and step", "Map rotor to ChBody with disk and shaft visuals", "Map bearings to ChLinkBushing", "Map visible coils to zero-force ChLinkTSDA", "Require omega_x_hz, shaft radius, and spring extension metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create rotor, supports, bushing bearings, and visual coils", "Apply body-fixed x torque through ChLoadBodyTorque", "Compute shaft marker from the rotor transform", "Validate angular speed and bearing extension"],
        "think_nl2api_precise": ["Map Jxx and Jyy/Jzz from disk formulas", "Map omega0=sqrt(2*k/m)", "Map c=2*omega0*zeta*m", "Map torque=[0.2,0,0] in body coordinates", "Expose max_shaft_radius and max_spring_extension"],
        "think_code_weak": ["Build the rotor, supports, bearings, and coils", "Add body-fixed torque load", "Step the rigid body with gyro torque enabled", "Track shaft marker radius and angular speed", "Track visual bearing coil extensions", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, inertia, eps, stiffness, damping, torque, and dt", "Create two ChLinkBushing bearing supports", "Add two zero-force TSDA coil visuals", "Compute shaft=rotor.TransformPointLocalToParent([0,-eps,0])", "Track max omega and spring extension", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My Laval rotor runup has a spinning disk, but the bearing compliance is invisible and the output only prints time. What should I repair?",
        "think_repair": ["Keep the eccentric torque-driven rotor", "Add two ChLinkBushing bearing supports", "Add separate zero-force TSDA coil visuals", "Track shaft marker displacement and omega_x", "Print bearing spring extensions and constants"],
        "repair_answer": "Targeted repair:\n- Represent the bearing supports with `ChLinkBushing` objects and diagonal translational stiffness/damping matrices.\n- Add separate zero-force `ChLinkTSDA` links with `ChVisualShapeSpring` so bearing compliance is visible as coils.\n- Apply the runup torque with `ChLoadBodyTorque(rotor,[0.2,0,0],True)`.\n- In `--no-vis`, print shaft marker position, angular velocity, omega_x in Hz, max shaft radius, spring extensions, torque, eps, stiffness, damping, and object counts.",
        "code_note": "The training signal is the rotor-bearing-torque structure plus bearing extension diagnostics.",
    }


def sphere_triangle_config() -> dict:
    diagnostics = ["spheres", "avg_z", "min_z", "max_z", "min_avg_z", "avg_speed", "max_speed", "max_speed_seen", "position_norm", "contacts", "max_contacts", "radius", "mass", "friction", "restitution", "k", "c", "patch_a", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/sphere_triangle_test.py",
        "source_group": "ports",
        "domain": "six_sphere_triangle_patch_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChVisualShapeSegment"],
        "constants": {"RADIUS": 0.1, "MASS": 1.6, "CONTACT_STIFFNESS": 100000.0, "CONTACT_DAMPING": 0.0, "FRICTION": 0.2, "RESTITUTION": 0.5, "GRAVITY": 10.0, "PATCH_A": 0.25, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "six-sphere triangle-patch SMC contact",
        "mechanism_summary": "Six SMC spheres move over a square patch drawn as two triangle mesh visuals with edge markers, while the contact floor handles the bounce/friction solve.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sphere count, height statistics, speed statistics, contact counts, material constants, patch size, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -10]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.2, "restitution": 0.5, "kn": 100000.0, "gn": 0.0, "kt": 100000.0, "gt": 0.0},
        "bodies": [
            {"name": "contact_floor", "api": "ChBodyEasyBox", "size": [1.6, 1.6, 0.02], "fixed": True, "contact": True, "visual": "two triangle mesh patches plus edges"},
            {"name": "spheres", "api": "ChBodyEasySphere", "count": 6, "radius": 0.1, "mass": 1.6, "initial_velocity": "radial xy velocities of magnitude about 1.2", "visual": "orange spheres with rotation stripe"},
            {"name": "checker_tiles", "api": "ChBodyEasyBox", "count": 9, "fixed": True, "visual": "transparent patch scale reference"},
        ],
        "equations": ["density=m/(4/3*pi*R^3)", "position_norm=sqrt(sum_i ||p_i||^2)", "contact_count=system.GetNumContacts()"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000219",
        "name": "six-sphere triangle-patch SMC contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "six_sphere_triangle_patch_contact_curated.py",
        "weak_prompt": "Can you create a PyChrono contact demo with six spheres bouncing across a two-triangle patch, and print height/contact statistics without rendering?",
        "precise_prompt": "Write a PyChrono SMC sphere-triangle patch contact demo with Bullet collision, gravity [0,0,-10], six visible spheres of radius 0.1 and mass 1.6, radial xy initial velocities of magnitude about 1.2, a fixed contact floor at z=0, two visible triangle mesh patches with edge segments using patch size 0.25, contact material friction 0.2, restitution 0.5, kn=kt=1e5, gn=gt=0, dt=0.0002, and no-vis diagnostics for sphere count, avg/min/max z, min avg z, avg speed, max speed, max speed seen, position norm, contacts, max contacts, radius, mass, friction, restitution, stiffness, damping, patch size, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for six contact spheres moving over a square patch drawn from two triangles.",
        "nl2api_precise_user": "Give me the graph for six radius-0.1 SMC spheres over a two-triangle patch with friction 0.2, restitution 0.5, and kn=1e5.",
        "think_api2nl_weak": ["Read the graph as a sphere-triangle patch contact scene", "Mention six contact spheres and two triangle visuals", "Ask for contact counts and height/speed statistics", "Keep material constants visible", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve radius, mass, material, patch size, gravity, and step", "Map floor to contact-enabled ChBodyEasyBox", "Map triangle patch visuals to ChTriangleMeshConnected", "Map spheres to ChBodyEasySphere with radial velocities", "Require min/max z, speed, contacts, and position_norm"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet contact", "Create the contact floor and triangle visuals", "Create six visible contact spheres", "Assign radial initial xy velocities", "Validate heights, speeds, and contacts"],
        "think_nl2api_precise": ["Map density=m/(4/3*pi*R^3)", "Map material SetFriction, SetRestitution, SetKn, and SetGn", "Map patch corners from PATCH_A", "Map contact_count=system.GetNumContacts()", "Expose max_contacts and max_speed_seen"],
        "think_code_weak": ["Build the SMC contact patch", "Draw two triangle mesh visuals and edge segments", "Spawn six striped contact spheres", "Advance contact dynamics", "Track height, speed, and contact statistics", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact sphere, material, patch, gravity, and dt constants", "Create the fixed contact floor and triangle mesh visuals", "Compute density from mass and radius", "Initialize six radial velocities", "Track min_avg_z, max_speed_seen, and max_contacts", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My sphere-triangle demo has spheres and a floor, but it does not show the triangle patch or tell me whether contacts are happening. What should I repair?",
        "think_repair": ["Keep the six-sphere SMC contact setup", "Add two triangle mesh visuals and edge segments", "Use contact-enabled floor and spheres", "Track contact count plus height and speed stats", "Print material constants and object counts"],
        "repair_answer": "Targeted repair:\n- Add two `ChTriangleMeshConnected` visuals on the contact floor, with edge `ChVisualShapeSegment` markers so the patch is inspectable.\n- Make the spheres collision-enabled `ChBodyEasySphere` bodies with the SMC material.\n- Report `system.GetNumContacts()` and `max_contacts` in `--no-vis`.\n- Print avg/min/max z, speed statistics, position norm, material constants, patch size, and object counts.",
        "code_note": "The record ties the visual triangle patch to actual SMC contact statistics for the six moving spheres.",
    }


def reeving_config() -> dict:
    diagnostics = ["drive_angle", "drive_omega", "rope_offset", "rope_speed", "max_rope_speed", "first_pulley_wz", "sample_marker", "max_marker_z", "path_length", "pulleys", "tracers", "rope_marker_radius", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/reeving_system.py",
        "source_group": "ports",
        "domain": "nine_pulley_reeving_path_visual",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChBodyEasyBox", "ChBody", "ChVisualShapeLine"],
        "constants": {"PULLEYS": 9, "TRACE_COUNT": 44, "PULLEY_WIDTH": 0.12, "ROPE_Z": 0.085, "ROPE_MARKER_RADIUS": 0.032, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "nine-pulley reeving path visual",
        "mechanism_summary": "A closed reeving path wraps around nine visible pulleys; the first pulley drive angle sets rope offset, pulley spin, and 44 moving rope marker positions along a computed polyline path.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with drive angle/omega, rope speed/offset, first pulley angular speed, sample marker position, path length, pulley/tracer counts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "visual kinematic reeving route"},
        "bodies": [
            {"name": "pulleys", "api": "ChBodyEasyCylinder", "count": 9, "fixed": True, "radii": [0.3, 0.3, 0.3, 0.4, 0.4, 0.4, 0.4, 0.3, 0.4], "visual": "blue pulleys with spokes and markers"},
            {"name": "rope_path", "api": "ChVisualShapeLine", "role": "closed path built from pulley arc geometry"},
            {"name": "rope_markers", "api": "ChBodyEasySphere", "count": 44, "fixed": True, "visual": "red moving rope tracers"},
            {"name": "reference_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "background scale plate"},
        ],
        "equations": ["drive_omega=max(10*t,5)", "drive_angle=5*t for t<=0.5 else 5*t^2+1.25", "rope_offset=r0*drive_angle", "pulley_wz=side*drive_omega*r0/r_i"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000220",
        "name": "nine-pulley reeving path visual",
        "metadata": metadata,
        "graph": graph,
        "code_file": "reeving_nine_pulley_path_curated.py",
        "weak_prompt": "Can you make a PyChrono reeving-system visualization with a rope routed around several pulleys, moving rope markers, and no-vis path-speed diagnostics?",
        "precise_prompt": "Write a PyChrono nine-pulley reeving-path visualization with pulley centers/radii `[(0,0,0.3,L),(1,0,0.3,R),(1,1,0.3,R),(2,1,0.4,R),(3,1,0.4,R),(4,1,0.4,L),(5,1,0.4,R),(5,-1,0.3,L),(0,-1,0.4,L)]`, pulley width 0.12, rope z 0.085, 44 red rope markers of radius 0.032, a closed polyline path generated from shortest pulley arcs, drive angle `5*t` for t<=0.5 and `5*t^2+1.25` afterward, drive omega `max(10*t,5)`, pulley angular speed `side*drive_omega*r0/r_i`, dt=0.001, and no-vis diagnostics for drive angle, drive omega, rope offset, rope speed, max rope speed, first pulley angular speed, sample marker position, max marker z, path length, pulley count, tracer count, marker radius, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual reeving route with pulleys and moving rope markers.",
        "nl2api_precise_user": "Give me the graph for a nine-pulley reeving path with 44 rope tracers, drive_omega=max(10t,5), and pulley angular speeds scaled by radius.",
        "think_api2nl_weak": ["Read the graph as a reeving path visualization", "Mention nine pulleys, a closed rope path, and moving markers", "Ask for drive and rope speed diagnostics", "Keep pulley radius scaling explicit", "Require no-vis path length and counts"],
        "think_api2nl_precise": ["Preserve pulley centers, radii, side labels, tracer count, drive laws, and step", "Map pulleys to ChBodyEasyCylinder", "Map rope path to ChVisualShapeLine", "Map rope markers to ChBodyEasySphere", "Require path length, sample marker, and first pulley angular speed"],
        "think_nl2api_weak": ["Use ChSystemNSC for visual kinematics", "Create the pulleys and closed polyline path", "Create rope tracer spheres", "Update rope offset and pulley rotations from drive laws", "Validate rope speed, marker position, and path length"],
        "think_nl2api_precise": ["Map drive_omega=max(10*t,5)", "Map drive_angle piecewise in time", "Map rope_offset=r0*drive_angle", "Map pulley_wz=side*drive_omega*r0/r_i", "Expose max_rope_speed and path_length"],
        "think_code_weak": ["Build the nine-pulley visual scene", "Generate the closed path from pulley arcs", "Add rope path lines and tracer spheres", "Update pulley rotations and tracer positions", "Track max rope speed and marker z", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact pulley geometry, marker count, drive laws, and dt", "Build shortest-arc polyline sections around each pulley", "Sample tracers along the path using rope_offset", "Set pulley angular velocity from radius scaling", "Track max_rope_speed and max_marker_z", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My reeving visualization draws pulleys but the rope markers do not move consistently with pulley radius. What should I repair?",
        "think_repair": ["Keep the nine-pulley path geometry", "Compute a closed polyline path from pulley arcs", "Use rope_offset=r0*drive_angle", "Scale each pulley angular speed by r0/r_i and side sign", "Print rope speed, first pulley speed, sample marker, and path length"],
        "repair_answer": "Targeted repair:\n- Generate the rope route as a closed polyline from each pulley's incoming and outgoing tangent arc.\n- Move tracer spheres by sampling the path at `rope_offset + i*spacing`.\n- Compute `rope_offset=r0*drive_angle` and `pulley_wz=side*drive_omega*r0/r_i` for every pulley.\n- In `--no-vis`, print drive angle, drive omega, rope offset, rope speed, first pulley angular speed, sample marker, path length, pulley/tracer counts, and object counts.",
        "code_note": "The record teaches reeving geometry through path sampling and radius-scaled pulley motion.",
    }


def main() -> int:
    configs = [stribeck_config(), rotor_runup_config(), sphere_triangle_config(), reeving_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"preserved {len(rows)} existing records; appended {len(new_rows)} records; total {len(rows) + len(new_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
