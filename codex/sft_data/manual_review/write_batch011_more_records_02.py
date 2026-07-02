#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_011_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000209",
    "pychrono_manual_gold_v2_000210",
    "pychrono_manual_gold_v2_000211",
    "pychrono_manual_gold_v2_000212",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def contact_coordinate_config() -> dict:
    diagnostics = ["y", "vy", "penetration", "max_penetration", "approx_normal_force", "contacts", "max_contacts", "max_speed", "radius", "mass", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_coordinate_test.py",
        "source_group": "ports",
        "domain": "stiff_contact_coordinate_stop",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"RADIUS": 0.05, "MASS": 0.25, "GRAVITY": 9.81, "CONTACT_STIFFNESS": 2000000.0, "CONTACT_DAMPING": 200.0, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "stiff one-dimensional contact-coordinate stop",
        "mechanism_summary": "A visible SMC sphere falls along the y direction onto a stiff contact stop, with a height guide and penalty-contact diagnostics for penetration and approximate normal force.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with y/vy, penetration, approximate normal force, contact count, speed, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, -9.81, 0]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.0, "restitution": 0.02, "kn": 2000000.0, "gn": 200.0, "kt": 2000000.0, "gt": 200.0},
        "bodies": [
            {"name": "contact_stop_floor", "api": "ChBodyEasyBox", "size": [0.7, 0.018, 0.22], "fixed": True, "contact": True, "top_surface_y": 0.0},
            {"name": "falling_sphere", "api": "ChBodyEasySphere", "radius": 0.05, "mass": 0.25, "initial_position": [0, 0.10, 0], "contact": True, "visual": "red sphere"},
            {"name": "height_guide", "api": "ChBodyEasyBox", "role": "visual y-height guide with ticks", "fixed": True},
        ],
        "equations": ["penetration=max(0,RADIUS-y)", "F_n~kn*penetration+gn*max(0,-vy)", "density=m/(4/3*pi*R^3)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000209",
        "name": "stiff contact-coordinate stop",
        "metadata": metadata,
        "graph": graph,
        "code_file": "contact_coordinate_stop_curated.py",
        "weak_prompt": "Can you make a tiny PyChrono contact-stop demo where a sphere drops onto a stiff floor and the headless run tells me penetration and contact force scale?",
        "precise_prompt": "Write a PyChrono SMC one-dimensional contact-coordinate stop with Bullet collision, gravity [0,-9.81,0], a radius-0.05 sphere of mass 0.25 starting at y=0.10, a fixed contact floor whose top is y=0, material friction 0, restitution 0.02, kn=kt=2e6, gn=gt=200, dt=0.0002, visible height guide ticks, and no-vis diagnostics for y, vy, penetration, max penetration, approximate normal force, contacts, max contacts, max speed, radius, mass, stiffness, damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a small sphere settling onto a stiff contact stop.",
        "nl2api_precise_user": "Give me the API graph for a radius-0.05, mass-0.25 SMC sphere dropping onto a frictionless contact floor with kn=2e6 and gn=200.",
        "think_api2nl_weak": ["Read the graph as a one-axis penalty contact stop", "Mention the SMC sphere and fixed floor", "Ask for visible height reference geometry", "Use penetration and contact force scale as diagnostics", "Keep the no-vis run short"],
        "think_api2nl_precise": ["Preserve radius, mass, gravity, stiffness, damping, and step", "Map the floor and sphere to contact-enabled easy bodies", "Use penetration=max(0,R-y)", "Use F_n~kn*penetration+gn*max(0,-vy)", "Require contact counts and max speed"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet contact", "Create a fixed floor with top surface at y=0", "Create a visible contact sphere above the floor", "Use high normal stiffness and damping", "Validate penetration, force scale, contacts, and speed"],
        "think_nl2api_precise": ["Map mass and radius to sphere density", "Map contact constants to ChContactMaterialSMC", "Map gravity along negative y", "Add visual height ticks for the initial and contact heights", "Expose max_penetration and approximate normal force diagnostics"],
        "think_code_weak": ["Build the SMC contact-stop scene", "Add the fixed floor, falling sphere, and height guide", "Compute penetration from sphere center height", "Estimate normal force from the penalty law", "Track max penetration, contacts, and speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, mass, gravity, material, and step", "Set floor top at y=0 and initial sphere y=R+0.05", "Compute density from m/(4/3*pi*R^3)", "Compute F_n~kn*d+gn*closing_speed", "Track current and maximum penetration/contact metrics", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My contact-coordinate stop example only prints the sphere height, so I cannot tell if the floor contact is stiff enough. What should I add?",
        "think_repair": ["Keep the sphere-on-stop mechanism", "Use contact-enabled SMC sphere and floor bodies", "Compute penetration=max(0,R-y)", "Estimate normal force from stiffness and damping", "Print contact count, max penetration, and max speed"],
        "repair_answer": "Targeted repair:\n- Use `ChSystemSMC` and a `ChContactMaterialSMC` with explicit `kn`, `gn`, `kt`, and `gt`.\n- Make both the floor and sphere collision-enabled, with the floor top surface at y=0.\n- Add visible height ticks so the initial height and stop height are readable.\n- In `--no-vis`, print `penetration=max(0,R-y)`, max penetration, approximate normal force, contact counts, max speed, and the material constants.",
        "code_note": "The record is anchored on a stiff one-dimensional contact law: the useful checks are penetration, force scale, and actual contact count.",
    }


def sliding_sphere_config() -> dict:
    diagnostics = ["pos", "velocity", "omega", "tangential_speed", "roll_speed", "slip", "max_abs_slip", "distance_x", "min_z", "penetration", "max_penetration", "contacts", "max_contacts", "friction", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_implicit_2.py",
        "source_group": "ports",
        "domain": "preloaded_sliding_sphere_smc_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"RADIUS": 0.05, "MASS": 0.025, "GRAVITY": 10.0, "CONTACT_STIFFNESS": 1000.0, "CONTACT_DAMPING": 0.2, "FRICTION": 0.1, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "preloaded sliding sphere contact",
        "mechanism_summary": "A small SMC sphere is preloaded into a floor and launched tangentially, with a stripe and guide rail showing sliding/rolling while diagnostics report slip and penetration.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sphere pose, velocity, omega, slip, travel, penetration, contact count, friction, stiffness/damping, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -10.0]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.1, "restitution": 0.02, "kn": 1000.0, "gn": 0.2, "kt": 1000.0, "gt": 0.2},
        "bodies": [
            {"name": "large_contact_floor", "api": "ChBodyEasyBox", "size": [2.5, 2.5, 0.025], "fixed": True, "contact": True},
            {"name": "visible_floor_patch_and_rail", "api": "ChBodyEasyBox", "role": "non-contact visual floor patch and sliding direction guide", "fixed": True},
            {"name": "sliding_sphere", "api": "ChBodyEasySphere", "radius": 0.05, "mass": 0.025, "initial_position": [-0.4, 0, "R-m*g/(0.5*kn)"], "initial_velocity": [1, 0, 0], "visual": "red sphere with black stripe"},
        ],
        "equations": ["preload_z=R-m*g/(0.5*kn)", "penetration=max(0,R-z)", "slip=sqrt(vx^2+vy^2)-R*|omega_y|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000210",
        "name": "preloaded sliding sphere contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "preloaded_sliding_sphere_contact_curated.py",
        "weak_prompt": "Can you build a PyChrono sliding-contact sphere test where the sphere starts slightly preloaded into the floor, then moves sideways while I can check slip in no-vis mode?",
        "precise_prompt": "Write a PyChrono SMC preloaded sliding sphere contact demo with Bullet collision, gravity [0,0,-10], radius 0.05, mass 0.025, friction 0.1, restitution 0.02, kn=kt=1000, gn=gt=0.2, floor top at z=0, initial sphere x=-0.4, z=R-m*g/(0.5*kn), initial velocity [1,0,0], a visible floor patch, sliding guide rail, a black stripe on the sphere, dt=0.0002, and no-vis diagnostics for pose, velocity, angular velocity, tangential speed, rolling speed R*|omega_y|, slip, max absolute slip, x travel, min z, penetration, max penetration, contacts, max contacts, friction, stiffness, damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a preloaded sphere sliding over a soft-contact floor.",
        "nl2api_precise_user": "Give me the API graph for a friction-0.1 SMC sphere with radius 0.05, mass 0.025, preload z=R-mg/(0.5kn), and initial x velocity 1.",
        "think_api2nl_weak": ["Read the graph as a preloaded sliding contact test", "Mention the floor, striped sphere, and guide rail", "Ask for slip rather than only position", "Keep friction and contact stiffness visible", "Require no-vis contact and penetration diagnostics"],
        "think_api2nl_precise": ["Preserve radius, mass, friction, gravity, kn, gn, preload, and step", "Map floor and sphere to SMC contact bodies", "Map preload_z=R-m*g/(0.5*kn)", "Compute slip=sqrt(vx^2+vy^2)-R*|omega_y|", "Require travel, penetration, and contact counts"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet contact", "Create a fixed contact floor and visual guide", "Create a preloaded contact sphere with side velocity", "Add a stripe to reveal spin", "Validate slip, penetration, contacts, and travel"],
        "think_nl2api_precise": ["Map material constants to ChContactMaterialSMC", "Map preload height from mass, gravity, and stiffness", "Map tangential velocity to SetPosDt", "Map roll_speed to radius times omega_y", "Expose max_abs_slip and max_penetration"],
        "think_code_weak": ["Build the SMC floor-contact scene", "Create the preloaded striped sphere", "Advance sliding contact with friction", "Compute tangential and rolling speed", "Track max slip, penetration, contacts, and travel", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, material, preload, velocity, gravity, and dt", "Compute preload_z=R-m*g/(0.5*kn)", "Compute penetration=max(0,R-z)", "Compute slip from tangential speed and omega_y", "Track max_abs_slip, min_z, and max_contacts", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My sliding sphere contact demo moves sideways, but I cannot tell whether it is sliding or rolling, and the preload is hidden. What should I repair?",
        "think_repair": ["Keep the preloaded sliding sphere setup", "Compute the preload height from R-mg/(0.5kn)", "Add a visible stripe to the sphere", "Compare tangential speed to R*|omega_y|", "Print slip, penetration, travel, and contacts"],
        "repair_answer": "Targeted repair:\n- Compute the initial preload explicitly as `z=R-m*g/(0.5*kn)` and print the resulting penetration.\n- Add a stripe visual to the sphere so angular motion is visible.\n- Report `tangential_speed`, `roll_speed=R*abs(omega_y)`, and `slip=tangential_speed-roll_speed`.\n- Track max absolute slip, x travel, min z, contact counts, and the friction/stiffness constants in `--no-vis`.",
        "code_note": "The useful training signal is the preload plus a sliding-vs-rolling diagnostic, not just a sphere falling onto a floor.",
    }


def contact_curve_config() -> dict:
    diagnostics = ["slot_pin", "slot_contact", "slot_error", "max_slot_error", "bucket_pin", "bucket_contact", "bucket_error", "max_bucket_error", "slot_offset", "bucket_angle", "solution_norm_like", "k", "d", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_curve_example.py",
        "source_group": "ports",
        "domain": "slot_bucket_contact_curve_visualization",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment", "ChVisualShapeBox", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 2.0, "PIN_RADIUS": 0.075, "CONTACT_STIFFNESS": 2000000.0, "CONTACT_DAMPING": 5000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "slot and bucket contact-curve visualization",
        "mechanism_summary": "Two side-by-side kinematic contact-curve scenes show a driven slot lever and a bucket lever, with closest-point markers and normal segments updated from polyline contact geometry.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with slot and bucket pin/contact points, errors, actuation offset, bucket angle, stiffness/damping, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic visualization of contact-curve geometry"},
        "bodies": [
            {"name": "slot_curve", "api": "ChVisualShapeLine", "points": "two-arc slot polyline", "visual": "blue curve"},
            {"name": "bucket_curve", "api": "ChVisualShapeLine", "points": "four-point bucket polyline", "visual": "blue curve"},
            {"name": "driven_slot_lever", "api": "ChBody", "fixed": True, "visual": "lever box plus pin sphere", "pin_local": [-2, 0, 0]},
            {"name": "bucket_pin_lever", "api": "ChBody", "fixed": True, "visual": "lever box plus pin sphere", "pin_local": [1, 0, 0]},
            {"name": "contact_helpers", "api": "ChVisualShapeSegment", "count": 2, "visual": "closest-point markers and normal segments"},
        ],
        "equations": ["slot_offset=-0.7*(cos(2*pi*t)-1)", "bucket_angle=0.36*sin(2*pi*t+0.4)", "contact_error=min_{q on polyline} ||pin-q||"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000211",
        "name": "slot and bucket contact-curve visualization",
        "metadata": metadata,
        "graph": graph,
        "code_file": "contact_curve_slot_bucket_curated.py",
        "weak_prompt": "Can you make a PyChrono visualization of contact curves: one driven pin in a curved slot and another pin moving in a bucket-shaped curve, with closest-point diagnostics?",
        "precise_prompt": "Write a PyChrono zero-gravity contact-curve visualization with two side-by-side scenes: a length-2 driven slot lever with pin radius 0.075 moving by offset -0.7*(cos(2*pi*t)-1), and a bucket lever with angle 0.36*sin(2*pi*t+0.4), blue polyline curves, lever boxes, pin spheres, closest-point markers, mutable normal segments, stiffness/damping constants 2e6 and 5e3 for diagnostics, dt=0.001, and no-vis diagnostics for slot pin/contact point/error/max error, bucket pin/contact point/error/max error, slot offset, bucket angle, solution_norm_like, stiffness, damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual contact-curve demo with a slotted lever and a bucket curve.",
        "nl2api_precise_user": "Give me the graph for a two-scene contact-curve visualization with a length-2 lever, radius-0.075 pins, polyline closest-point markers, and no-vis error metrics.",
        "think_api2nl_weak": ["Read the graph as kinematic contact-curve geometry", "Mention both the driven slot and bucket scenes", "Ask for closest-point markers and normal segments", "Request contact-error diagnostics", "Keep it runnable without rendering"],
        "think_api2nl_precise": ["Preserve length, pin radius, actuation laws, stiffness, damping, and step", "Map curves to ChVisualShapeLine polylines", "Map levers to fixed ChBody visual assemblies", "Compute contact_error=min distance to a polyline", "Require both current and maximum errors"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create slot and bucket curve polylines", "Create two kinematically updated lever bodies", "Add marker spheres and mutable normal segments", "Validate closest-point errors and actuation state"],
        "think_nl2api_precise": ["Map slot_offset=-0.7*(cos(2*pi*t)-1)", "Map bucket_angle=0.36*sin(2*pi*t+0.4)", "Map closest-point projection onto each polyline segment", "Map pin points from lever transforms", "Expose max_slot_error and max_bucket_error"],
        "think_code_weak": ["Build the zero-gravity visual scene", "Draw the slot and bucket curves as polylines", "Move both levers kinematically", "Project pins to closest curve points", "Update marker and normal-segment visuals", "Track max closest-point errors", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact length, pin radius, motion laws, constants, and dt", "Build a two-arc slot polyline and four-point bucket polyline", "Compute closest point on each segment", "Update lever poses and helper visuals each step", "Track current and max contact errors", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My contact-curve visualization shows the pins, but I cannot see where each pin is closest to the curve or measure the gap. What should I repair?",
        "think_repair": ["Keep the slotted and bucket lever scenes", "Represent each curve as a polyline visual", "Project each pin to its closest curve point", "Add marker spheres and mutable normal segments", "Print current and max contact errors"],
        "repair_answer": "Targeted repair:\n- Draw both curves using `ChVisualShapeLine` polylines, not only static background geometry.\n- For each pin, project onto every curve segment and keep the minimum-distance point.\n- Add a green marker at the closest point and a mutable yellow `ChVisualShapeSegment` from the curve point to the pin.\n- In `--no-vis`, print both pin/contact coordinates, current errors, max errors, actuation offset, bucket angle, and object counts.",
        "code_note": "This is a geometry-heavy visual record: the important API signal is mutable visual contact helpers plus closest-point validation.",
    }


def bushing_rows_config() -> dict:
    diagnostics = ["phis", "com0", "com1", "com2", "spring_extensions", "max_abs_phi", "min_com_y", "max_speed", "max_spring_extension", "metric", "k", "c", "mass", "bushings", "visual_springs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_2d_test.py",
        "source_group": "ports",
        "domain": "rigid_body_bushing_pendulum_rows",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment", "ChForce", "ChMatrix66d"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "MASS": 12.0, "GRAVITY": 9.81, "STIFFNESS": 500000.0, "DAMPING": 5000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "three-row rigid-body bushing pendulum comparison",
        "mechanism_summary": "Three visible rigid pendulum rows compare COM/reference conventions using XY support bushings, explicit gravity loads, centerline/bead visuals, and zero-force TSDA coil spring visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with row yaw angles, COM positions, coil extensions, maxima, stiffness/damping/mass, bushing count, spring count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "loads": "explicit ChForce gravity on each row"},
        "bodies": [
            {"name": "support_anchors", "api": "ChBodyEasySphere", "count": 3, "fixed": True, "positions": "(-L,L+y_offset,z_offset)"},
            {"name": "pendulum_rows", "api": "ChBodyEasyBox", "count": 3, "mass": 12.0, "size": [1.0, 0.1, 0.1], "visual": "colored box, joint marker, COM marker, mutable centerline, bead markers"},
            {"name": "reference_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "transparent backing plate"},
        ],
        "links": [
            {"api": "ChLinkBushing", "count": 3, "frame": "support point", "stiffness_diag": [500000.0, 500000.0, 0, 0, 0, 0], "damping_diag": [5000.0, 5000.0, 0, 0, 0, 0]},
            {"api": "ChLinkTSDA", "count": 3, "role": "zero-force visible support coils", "visual": "ChVisualShapeSpring"},
        ],
        "equations": ["gravity_force=(0,-m*g,0)", "phi=atan2(2*(q0*q3+q1*q2),1-2*(q2^2+q3^2))", "spring_extension=L_current-L_rest"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000212",
        "name": "three-row rigid-body bushing pendulum comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_body_bushing_rows_curated.py",
        "weak_prompt": "Can you make a PyChrono comparison of three rigid pendulum rows held by compliant bushing supports, with actual coil visuals and a headless summary of angles and spring extensions?",
        "precise_prompt": "Write a PyChrono three-row rigid-body bushing pendulum comparison with zero system gravity, three length-1 width-0.1 box pendulums of mass 12 at y offsets 0.42, 0, and -0.42 with z offsets 0, 0.22, and 0.44, explicit gravity force [0,-m*9.81,0] on each body, three fixed support anchors, three `ChLinkBushing` XY supports with stiffness diag [5e5,5e5,0,0,0,0] and damping diag [5e3,5e3,0,0,0,0], three zero-force `ChLinkTSDA` support coils rendered by `ChVisualShapeSpring`, colored body centerline/bead visuals, dt=0.001, and no-vis diagnostics for yaw angles, all COM positions, coil spring extensions, max absolute yaw, minimum COM y, max speed, max spring extension, metric, stiffness, damping, mass, bushing count, visual spring count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for three rigid pendulum rows connected to compliant bushing supports with visible coils.",
        "nl2api_precise_user": "Give me the graph for three mass-12 rigid bodies with XY `ChLinkBushing` supports, explicit gravity loads, and three zero-force TSDA coil visuals.",
        "think_api2nl_weak": ["Read the graph as a three-row bushing-supported pendulum comparison", "Mention explicit gravity loads and zero system gravity", "Keep bushing supports and coil visuals separate", "Ask for yaw, COM, and spring-extension diagnostics", "Keep no-vis validation"],
        "think_api2nl_precise": ["Preserve length, width, mass, offsets, stiffness, damping, gravity, and step", "Map pendulums to ChBodyEasyBox rows", "Map supports to ChLinkBushing with diagonal matrices", "Map visible coils to zero-force ChLinkTSDA plus ChVisualShapeSpring", "Require row yaw, COM, and extension metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create three anchors and three visible rigid rows", "Apply explicit ChForce gravity to each row", "Add XY bushing supports and visible coils", "Validate yaw, COM motion, spring extension, and counts"],
        "think_nl2api_precise": ["Map each row's y and z offsets", "Map stiffness and damping diagonals into ChMatrix66d", "Map yaw_z from the body quaternion", "Map spring_extension=L_current-L_rest", "Expose max_abs_phi, min_com_y, max_speed, and object counts"],
        "think_code_weak": ["Build the three-row rigid-body scene", "Add anchors, pendulum boxes, COM markers, and centerlines", "Apply explicit gravity forces", "Connect each row with a ChLinkBushing", "Render each support with a coil TSDA", "Track yaw, COM, speed, and spring extension", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact row offsets, mass, stiffness, damping, gravity, and dt", "Create diagonal ChMatrix66d stiffness and damping matrices", "Apply ChForce gravity on every pendulum body", "Use zero-force ChLinkTSDA plus ChVisualShapeSpring for visible coils", "Compute yaw_z and spring extensions", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My rigid-body bushing comparison uses bushings, but the supports are invisible and the no-vis output does not show if the three rows behave the same. How should I repair it?",
        "think_repair": ["Keep the three bushing-supported rigid rows", "Add visual anchors, COM markers, centerline segments, and beads", "Add zero-force ChLinkTSDA coils at each support", "Compute yaw from each body quaternion", "Print COM positions, spring extensions, row maxima, and counts"],
        "repair_answer": "Targeted repair:\n- Keep the real support mechanics in `ChLinkBushing` with explicit stiffness and damping matrices.\n- Add separate zero-force `ChLinkTSDA` objects with `ChVisualShapeSpring` so each support renders as a coil instead of disappearing.\n- Add COM markers and mutable centerline/bead visuals for all three bodies.\n- In `--no-vis`, print the three yaw angles, COM positions, coil extensions, max yaw, min COM y, max speed, bushing count, visual spring count, and object counts.",
        "code_note": "The record separates physical bushing compliance from visualization-only coil springs and checks all three rows numerically.",
    }


def main() -> int:
    configs = [contact_coordinate_config(), sliding_sphere_config(), contact_curve_config(), bushing_rows_config()]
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
