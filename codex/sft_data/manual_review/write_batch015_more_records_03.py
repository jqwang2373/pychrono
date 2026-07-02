#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_015_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000293",
    "pychrono_manual_gold_v2_000294",
    "pychrono_manual_gold_v2_000295",
    "pychrono_manual_gold_v2_000296",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def falling_quad_config() -> dict:
    diagnostics = [
        "avg_sphere_z",
        "min_sphere_z",
        "max_sphere_z",
        "avg_sphere_speed",
        "max_sphere_speed",
        "top_z",
        "top_vz",
        "top_omega",
        "top_omega_norm",
        "max_top_omega",
        "top_sphere_gap",
        "min_top_sphere_gap",
        "contacts",
        "max_contacts",
        "spheres",
        "radius",
        "mass",
        "top_size",
        "kn",
        "gn",
        "friction",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/create_sphere_quad_contact2.py",
        "source_group": "ports",
        "domain": "falling_top_quad_sphere_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment"],
        "constants": {"RADIUS": 0.1, "MASS": 0.2, "N_SPHERES": 5, "TOP_SIZE": 0.8, "TOP_THICKNESS": 0.05, "CONTACT_STIFFNESS": 200000.0, "CONTACT_DAMPING": 20.0, "FRICTION": 0.2, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "falling quad plate over rolling spheres",
        "mechanism_summary": "Five visible SMC contact spheres roll between a fixed lower quad plate and a falling translucent top quad plate with edge markers.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sphere height/speed, top plate position/rotation, plate-sphere gap, contact counts, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.2, "restitution": 0.05, "kn": 200000, "gn": 20, "kt": 200000, "gt": 20},
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "fixed_lower_quad_plate", "fixed": True, "contact": True, "visual": "translucent plate with edge segments"},
            {"api": "ChBodyEasySphere", "name": "rolling_spheres", "count": 5, "radius": 0.1, "mass": 0.2, "initial_layout": "circle of radius 2R with tangential velocity", "visual": "colored spheres with stripes"},
            {"api": "ChBodyEasyBox", "name": "falling_upper_quad_plate", "size": [0.8, 0.8, 0.05], "contact": True, "visual": "red translucent top plate with edges"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["top_sphere_gap=(top_z-0.5*top_thickness)-(max(sphere_z)+R)", "top_omega_norm=||omega_top||", "contacts=system.GetNumContacts()"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000293",
        "name": "falling top quad sphere contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "falling_top_quad_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono demo where five small spheres roll under a falling square plate, with visible plate edges and a headless contact summary?",
        "precise_prompt": "Write a PyChrono SMC sphere/quad contact demo with Bullet collision, gravity `(0,0,-9.81)`, five visible `ChBodyEasySphere` bodies of radius 0.1 and mass 0.2 arranged on a circle of radius `2R`, tangential speed 1.0, a fixed lower `ChBodyEasyBox` plate, a falling upper quad plate of size `0.8 x 0.8 x 0.05`, `ChContactMaterialSMC` friction 0.2, restitution 0.05, `kn=kt=2e5`, `gn=gt=20`, dt=0.0005, edge visuals on both plates, sphere stripe visuals, and no-vis diagnostics for sphere height/speed, top z/velocity/omega, plate-sphere gap, contacts, material constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a falling plate resting on several rolling contact spheres.",
        "nl2api_precise_user": "Give me the object graph for five 0.1-radius SMC spheres between a fixed lower plate and a falling 0.8 square top plate using kn 2e5 and damping 20.",
        "think_api2nl_weak": ["Read the graph as spheres trapped between two contact plates", "Mention the top plate falls and can rotate", "Ask for visible sphere stripes and plate edges", "Use plate-sphere gap and contact counts for validation", "Keep material constants explicit"],
        "think_api2nl_precise": ["Preserve radius, mass, count, top size, stiffness, damping, friction, and step", "Map plates to ChBodyEasyBox with collision enabled", "Map spheres to ChBodyEasySphere with tangential velocities", "Compute top_sphere_gap from top bottom and sphere tops", "Require top omega and contact diagnostics"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create a fixed lower contact plate", "Create five visible rolling spheres", "Create a falling contact-enabled top plate", "Validate heights, gap, angular velocity, and contacts"],
        "think_nl2api_precise": ["Set sphere positions on a circle of radius 2R", "Set tangential sphere velocity from phi", "Set top initial z to 2R+0.5*thickness", "Set material kn, gn, kt, gt, and friction", "Expose max contacts and min plate-sphere gap"],
        "think_code_weak": ["Build the SMC contact system", "Add the lower plate, spheres, and top plate", "Add stripe and edge visuals", "Advance the contact dynamics", "Compute plate-sphere clearance and top omega", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, count, material, top geometry, and dt", "Track min_top_sphere_gap and max_top_omega", "Compute sphere height and speed statistics", "Print contact counts and material constants", "Report body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My sphere/plate contact scene runs, but I cannot tell whether the top plate is actually squeezing the spheres or just falling through them. What should I add?",
        "think_repair": ["Keep the two-plate SMC contact setup", "Render plate edges and sphere stripes", "Compute top_sphere_gap from top bottom and sphere top height", "Track top angular velocity and contacts", "Print material constants and object counts"],
        "repair_answer": "Targeted repair:\n- Use collision-enabled `ChBodyEasyBox` plates and `ChBodyEasySphere` spheres with the same `ChContactMaterialSMC`.\n- Add edge segments to both plates and stripe visuals to the spheres.\n- In `--no-vis`, print `top_sphere_gap`, `min_top_sphere_gap`, top z/velocity/omega, sphere height/speed statistics, and contact counts.\n- Keep stiffness, damping, friction, sphere count, and object counts in the output.",
        "code_note": "The diagnostics distinguish plate support/contact from simple free fall.",
    }


def post_newton_config() -> dict:
    diagnostics = ["y", "vy", "speed", "penetration", "max_penetration", "normal_force_est", "max_normal_force_est", "contacts", "max_contacts", "height_error", "radius", "mass", "kn", "gn", "initial_y", "initial_vy", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/post_newton_step_contact_test.py",
        "source_group": "ports",
        "domain": "post_step_smc_contact_switch",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment"],
        "constants": {"RADIUS": 0.05, "MASS": 0.25, "GRAVITY": 9.81, "CONTACT_STIFFNESS": 20000.0, "CONTACT_DAMPING": 0.0, "INITIAL_Y": 0.06, "INITIAL_VY": -1.0, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "post-step SMC contact switch",
        "mechanism_summary": "A small sphere starts just above a contact floor with downward velocity, then switches into SMC floor contact while a mutable gauge shows height and penetration.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with y, vy, penetration, normal-force estimate, contact counters, contact constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, -9.81, 0]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.0, "restitution": 0.0, "kn": 20000, "gn": 0.0},
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "contact_floor", "fixed": True, "contact": True},
            {"api": "ChBodyEasySphere", "name": "falling_sphere", "radius": 0.05, "mass": 0.25, "initial_y": 0.06, "initial_vy": -1.0},
            {"api": "ChVisualShapeSegment", "name": "mutable_penetration_gauge", "role": "height/penetration visual"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["penetration=max(0,R-y)", "normal_force_est=kn*penetration+gn*max(0,-vy)", "height_error=y-R"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000294",
        "name": "post-step SMC contact switch",
        "metadata": metadata,
        "graph": graph,
        "code_file": "post_newton_contact_switch_curated.py",
        "weak_prompt": "Can you build a small PyChrono contact-switch test where a sphere starts just above a floor, hits it, and prints penetration/contact diagnostics?",
        "precise_prompt": "Write a PyChrono SMC post-step contact switch demo with Bullet collision, gravity `(0,-9.81,0)`, a fixed contact floor, a red `ChBodyEasySphere` of radius 0.05 and mass 0.25 starting at y=0.06 with `vy=-1`, `ChContactMaterialSMC` friction 0, restitution 0, `kn=kt=20000`, `gn=gt=0`, dt=0.0005, a visible zero-penetration plane and mutable height gauge, and no-vis diagnostics for y, vy, speed, penetration, max penetration, estimated normal force, max normal force, contacts/max contacts, height error, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a sphere that transitions from free motion into floor contact.",
        "nl2api_precise_user": "Give me the API graph for a 0.05-radius sphere at y=0.06 with vy=-1 contacting a fixed floor using SMC kn 20000 and no damping.",
        "think_api2nl_weak": ["Read the graph as a single contact switch test", "Mention the sphere starts barely above the floor", "Ask for penetration and contact counters", "Include a visual height gauge", "Keep stiffness and initial state visible"],
        "think_api2nl_precise": ["Preserve R, mass, initial y/vy, gravity, kn, damping, and step", "Map floor and sphere to contact-enabled easy bodies", "Map material setters to friction, restitution, kn, gn, kt, gt", "Compute penetration=max(0,R-y)", "Require normal-force and height-error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create a fixed contact floor", "Create a sphere just above the floor with downward velocity", "Add gauge and zero-height visuals", "Validate penetration and contact counts"],
        "think_nl2api_precise": ["Set gravity along negative y", "Set floor top at y=0", "Set sphere center y=R+0.01", "Estimate normal force from penetration and normal speed", "Expose max penetration and max contacts"],
        "think_code_weak": ["Build the SMC sphere-floor setup", "Add floor, sphere, zero-height marker, and gauge", "Advance through the impact window", "Compute penetration and height error", "Track contacts and normal-force estimate", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact initial state, material constants, and dt", "Update the mutable gauge each step", "Track max_penetration and max_normal_force_est", "Print current and maximum contact counts", "Report constants and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My one-sphere contact test prints y and velocity, but I still cannot tell when the contact constraint becomes active. What should I repair?",
        "think_repair": ["Keep the one-sphere SMC contact model", "Compute penetration from y and radius", "Estimate normal force from stiffness and penetration", "Track contact counts through the run", "Add a visible zero-penetration plane and gauge"],
        "repair_answer": "Targeted repair:\n- Compute `penetration=max(0,R-y)` every step and print both current and maximum penetration.\n- Track `system.GetNumContacts()` and `max_contacts`.\n- Estimate the normal penalty force as `kn*penetration + gn*max(0,-vy)`.\n- Add a zero-penetration floor marker and a mutable height gauge so the visualization shows when the sphere crosses contact height.",
        "code_note": "The record teaches the contact switch directly: height error, penetration, and contact counters all move together.",
    }


def long_curve_config() -> dict:
    diagnostics = ["lead", "avg_speed", "avg_spring_length", "min_spring_length", "max_spring_length", "max_spring_error", "path_length", "balls", "visible_coils", "rail_width", "contact_k", "contact_d", "spring_k", "spring_d", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_curve_with_long_curve.py",
        "source_group": "ports",
        "domain": "long_contact_curve_ball_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"BALL_RADIUS": 0.05, "BALL_MASS": 0.1, "BALL_SPACING": 0.15, "RAIL_WIDTH": 0.104, "SPRING_STIFFNESS": 2000.0, "SPRING_DAMPING": 1.0, "CHAIN_SPEED": -5.0, "CONTACT_STIFFNESS": 200000.0, "CONTACT_DAMPING": 50.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "long contact curve ball chain with coil springs",
        "mechanism_summary": "Five driven balls move along a long visible guide with offset rails, contact markers, normal segments, and real `ChLinkTSDA` coil springs between adjacent balls.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with lead ball pose, average speed, spring lengths, path length, rail width, contact/spring constants, coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic long-curve contact visualization"},
        "bodies": [
            {"api": "ChVisualShapeLine", "name": "centerline_and_offset_rails", "role": "long closed contact guide"},
            {"api": "ChBodyEasySphere", "name": "driven_balls", "count": 5, "radius": 0.05, "mass": 0.1, "fixed": True, "motion": "sampled along closed path at chain speed"},
            {"api": "ChVisualShapeSegment", "name": "contact_normals", "count": 5, "role": "rail-to-ball contact normal visuals"},
        ],
        "links": [{"api": "ChLinkTSDA", "count": 4, "rest_length": 0.15, "spring": 2000, "damping": 1, "visual": "ChVisualShapeSpring coil"}],
        "validation": {"diagnostics": diagnostics, "equations": ["x_i=sample_path(speed*t+i*spacing)", "spring_length_i=||p_{i+1}-p_i||", "max_spring_error=max(|length_i-rest|)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000295",
        "name": "long contact curve ball chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "long_curve_contact_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono long guide-curve visualization with several balls moving around it, contact markers, and visible coil springs between the balls?",
        "precise_prompt": "Write a PyChrono long contact-curve ball-chain demo with zero gravity, five visible fixed `ChBodyEasySphere` balls of radius 0.05 and mass 0.1 driven along a closed polyline guide at speed -5, ball spacing 0.15, two offset rail line visuals with rail width 0.104, contact markers and mutable normal segments for each ball, four `ChLinkTSDA` spring-dampers between adjacent balls with rest length 0.15, stiffness 2000, damping 1, `ChVisualShapeSpring` coil visuals, diagnostic contact constants `k=2e5`, `d=50`, dt=0.001, and no-vis diagnostics for lead ball pose, average speed, spring length range, max spring error, path length, ball/coil count, constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono object graph for balls following a long guide curve with inter-ball spring coils.",
        "nl2api_precise_user": "Give me the graph for five driven balls on a closed guide, rail width 0.104, speed -5, spacing 0.15, and four visible TSDA coil springs.",
        "think_api2nl_weak": ["Read the graph as a kinematic contact-curve chain", "Mention centerline rails, balls, contact normals, and coils", "Ask for actual TSDA links for springs", "Use spring length and lead ball diagnostics", "Keep the guide runnable headless"],
        "think_api2nl_precise": ["Preserve ball radius/mass/count, speed, spacing, rail width, spring k/d, and dt", "Map rails to ChVisualShapeLine", "Map balls to visible ChBodyEasySphere bodies", "Map inter-ball connections to ChLinkTSDA plus ChVisualShapeSpring", "Require spring length range and max error"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Draw a closed guide curve and offset rails", "Drive five balls along sampled path positions", "Connect adjacent balls with TSDA coil springs", "Validate lead pose, speeds, and spring lengths"],
        "think_nl2api_precise": ["Sample position by speed*t+i*spacing", "Offset rails by half rail width", "Use alternating rail-side contact markers", "Compute spring length from adjacent ball centers", "Expose contact and spring constants"],
        "think_code_weak": ["Build the path, rails, and reference plate", "Create visible driven balls", "Add contact markers and mutable normal segments", "Connect adjacent balls with visible TSDA coils", "Advance and update the kinematic positions", "Print no-vis spring/path diagnostics"],
        "think_code_precise": ["Use exact path speed, spacing, rail width, and spring constants", "Update ball positions and velocities from path tangent", "Compute length_i=||p_{i+1}-p_i||", "Track max spring error", "Report ball count, coil count, and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My guide-curve chain currently draws straight rods between balls instead of springs, and there is no headless check for whether the spacing is correct. What should I repair?",
        "think_repair": ["Keep the driven guide-curve ball chain", "Replace rod-only visuals with ChLinkTSDA plus ChVisualShapeSpring", "Compute adjacent center distances", "Track max spacing error", "Add contact markers and normal segments"],
        "repair_answer": "Targeted repair:\n- Use `ChLinkTSDA` between adjacent balls and attach `ChVisualShapeSpring`; springs should render as coils, not rods.\n- Keep the balls visibly moving along the guide curve and draw both offset rails.\n- Add contact point markers and mutable normal segments from the rail to each ball.\n- In `--no-vis`, print spring length range, `max_spring_error`, lead ball pose, path length, ball count, coil count, and object counts.",
        "code_note": "The visual spring links and the spring-length diagnostics make the chain inspectable both onscreen and headless.",
    }


def sphere_triangle2_config() -> dict:
    diagnostics = ["left_avg_z", "right_avg_z", "avg_z_delta", "left_min_z", "right_min_z", "speed_sums", "spin_sums", "position_norm", "max_position_norm", "min_avg_z", "contacts", "max_contacts", "spheres", "groups", "radius", "mass", "friction", "restitution", "kn", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/sphere_triangle_test2.py",
        "source_group": "ports",
        "domain": "sphere_triangle_dual_group_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChVisualShapeSegment"],
        "constants": {"RADIUS": 0.1, "MASS": 0.2, "CONTACT_STIFFNESS": 20000.0, "CONTACT_DAMPING": 0.0, "FRICTION": 0.2, "RESTITUTION": 0.75, "PATCH_SIZE": 1.0, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "dual sphere-triangle contact comparison",
        "mechanism_summary": "Two side-by-side SMC sphere piles share the same two-triangle contact floor visuals and material settings while group-wise height, spin, speed, and contact diagnostics are compared.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with left/right average heights, min heights, speed/spin sums, position norm, contact counts, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.2, "restitution": 0.75, "kn": 20000, "gn": 0},
        "bodies": [
            {"api": "ChBodyEasyBox", "count": 2, "role": "contact floors with two triangle-mesh overlays and included-edge markers"},
            {"api": "ChBodyEasySphere", "count": 14, "role": "two matching sphere piles, seven spheres per group", "radius": 0.1, "base_mass": 0.2, "visual": "colored spheres with rotation stripes"},
            {"api": "ChBodyEasySphere", "count": 2, "role": "small fixed group markers"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["avg_z_delta=left_avg_z-right_avg_z", "position_norm=sqrt(sum_i ||p_i||^2)", "speed_sum=sum_i ||v_i||"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000296",
        "name": "dual sphere-triangle contact comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sphere_triangle_solver_compare_curated.py",
        "weak_prompt": "Can you make a PyChrono contact comparison with two identical piles of spheres on triangle-patch floors, and print side-by-side height/contact diagnostics?",
        "precise_prompt": "Write a PyChrono SMC sphere-triangle comparison with Bullet collision, gravity `(0,0,-9.81)`, two side-by-side contact floors at x=-1.2 and x=1.2, each floor drawn as two triangle mesh patches with included-edge segment markers, seven contact spheres per group with radius 0.1, base mass 0.2, one leading sphere with doubled mass, initial velocity `(0.1,2,0)`, and spin `omega_x=-20`, `ChContactMaterialSMC` friction 0.2, restitution 0.75, `kn=kt=20000`, `gn=gt=0`, dt=0.0002, visible sphere stripes, group markers, and no-vis diagnostics for left/right average/min z, height delta, speed sums, spin sums, position norm, min average z, contacts/max contacts, sphere/group counts, material constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono graph for comparing two sphere piles on triangle contact patches.",
        "nl2api_precise_user": "Give me the graph for two matching seven-sphere groups on two-triangle SMC floors with kn 20000, restitution 0.75, and group-wise diagnostics.",
        "think_api2nl_weak": ["Read the graph as a dual sphere-triangle contact comparison", "Mention two matching sphere piles and triangle floor overlays", "Ask for included-edge and rotation stripe visuals", "Use group-wise height, speed, and contact diagnostics", "Keep material constants explicit"],
        "think_api2nl_precise": ["Preserve sphere count, radius, masses, leading-sphere velocity/spin, material constants, offsets, and step", "Map floors to collision boxes with triangle mesh visuals", "Map spheres to ChBodyEasySphere bodies", "Compute avg_z_delta and position_norm", "Require contact and object counts"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create two contact floors with triangle patch overlays", "Spawn two matching seven-sphere piles", "Add stripe visuals and group markers", "Validate side-by-side heights, speeds, spins, and contacts"],
        "think_nl2api_precise": ["Use the triangular row layout for seven spheres", "Double the leading sphere mass and give it velocity/spin", "Set material friction, restitution, stiffness, and damping", "Compute group avg/min z and speed/spin sums", "Expose max contacts and max position norm"],
        "think_code_weak": ["Build the SMC comparison scene", "Add two triangle-patch contact floors", "Add two matching sphere groups with visible stripes", "Step contact dynamics", "Compute group-wise height and speed metrics", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact sphere layout, material constants, and dt", "Create triangle mesh overlays and edge markers on each floor", "Track max_contacts, min_avg_z, and max_position_norm", "Compute speed_sums and spin_sums per group", "Report constants and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My sphere-triangle comparison only prints one global norm, so I cannot see whether the two sides diverge. What should I repair?",
        "think_repair": ["Keep the two side-by-side sphere groups", "Compute per-group average and minimum z", "Compute speed and spin sums per group", "Keep contact counts and position norm", "Print material constants and counts"],
        "repair_answer": "Targeted repair:\n- Keep separate lists for the two sphere groups instead of flattening everything immediately.\n- Print `left_avg_z`, `right_avg_z`, `avg_z_delta`, `left_min_z`, and `right_min_z`.\n- Add group-wise speed and spin sums so the initial kicked sphere is visible in diagnostics.\n- Track `contacts`, `max_contacts`, `position_norm`, material constants, sphere/group counts, and object counts.",
        "code_note": "The comparison is useful because the two groups remain separately measurable in both visualization and no-vis output.",
    }


def main() -> int:
    configs = [falling_quad_config(), post_newton_config(), long_curve_config(), sphere_triangle2_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    rows.extend(new_rows)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
