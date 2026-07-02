#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_015_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000297",
    "pychrono_manual_gold_v2_000298",
    "pychrono_manual_gold_v2_000299",
    "pychrono_manual_gold_v2_000300",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def timestepper_pendulum_config() -> dict:
    diagnostics = ["modified_angle", "full_angle", "angle_diff", "tip_delta", "modified_tip", "full_tip", "omega_z", "pivot_errors", "mass", "half_length", "gravity", "step", "bodies", "links", "joints", "loads"]
    metadata = {
        "source_file": "pychrono_demos/ports/compare_full_modified_newton.py",
        "source_group": "ports",
        "domain": "implicit_timestepper_pendulum_comparison",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLoadContainer", "ChLoadBodyForce", "ChTimestepper"],
        "constants": {"HALF_LENGTH": 0.5, "WIDTH": 0.05, "DEPTH": 0.08, "MASS": 12.0, "GRAVITY": 9.81, "STEP": 0.02},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "implicit timestepper pendulum comparison",
        "mechanism_summary": "A rectangular pendulum under a body force is solved with linearized implicit Euler and full implicit Euler, both using a visible revolute pivot and tip marker.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with two timestepper angles, tip delta, angular velocities, pivot errors, force/load counts, and object counts."},
    }
    graph = {
        "systems": [
            {"api": "ChSystemNSC", "timestepper": "Type_EULER_IMPLICIT_LINEARIZED", "role": "modified-like pendulum solve"},
            {"api": "ChSystemNSC", "timestepper": "Type_EULER_IMPLICIT", "role": "full-like pendulum solve"},
        ],
        "bodies": [{"api": "ChBodyEasyBox", "name": "rectangular_pendulum", "mass": 12.0, "size": [1.0, 0.1, 0.08], "visual": "colored bar with pivot and tip marker"}],
        "links": [{"api": "ChLinkLockRevolute", "pivot": [0, 0, 0], "role": "left-end hinge"}],
        "loads": [{"api": "ChLoadBodyForce", "force": [0, -117.72, 0], "application": "pendulum center"}],
        "validation": {"diagnostics": diagnostics, "equations": ["angle_diff=theta_full-theta_linearized", "tip_delta=||tip_full-tip_linearized||", "pivot_error=||p_left-pivot||"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000297",
        "name": "implicit timestepper pendulum comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "timestepper_pendulum_compare_curated.py",
        "weak_prompt": "Can you make a PyChrono comparison of two implicit timestepper choices on the same revolute pendulum, and print how far the angles and tips diverge?",
        "precise_prompt": "Write a PyChrono timestepper comparison for a 12 kg rectangular pendulum with half length 0.5, width 0.05, depth 0.08, a revolute pivot at the left end, zero system gravity, a `ChLoadBodyForce` equivalent to 9.81 m/s^2 downward gravity, one run with `ChTimestepper.Type_EULER_IMPLICIT_LINEARIZED`, one run with `ChTimestepper.Type_EULER_IMPLICIT`, dt=0.02, visible pivot/tip markers, and no-vis diagnostics for both angles, angle difference, tip delta, tip coordinates, angular velocities, pivot errors, mass/length/gravity constants, body/link counts, joint count, and load count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a pendulum solved twice with two implicit timesteppers.",
        "nl2api_precise_user": "Give me the graph for a 12 kg box pendulum with a revolute pivot and body force, comparing linearized implicit Euler to full implicit Euler.",
        "think_api2nl_weak": ["Read the graph as two separate solves of the same pendulum", "Mention the revolute pivot and gravity-equivalent body force", "Ask for visible pivot and tip markers", "Use angle_diff and tip_delta as validation", "Keep both timestepper APIs explicit"],
        "think_api2nl_precise": ["Preserve mass, dimensions, half length, gravity force, and dt", "Map the bar to ChBodyEasyBox", "Map the hinge to ChLinkLockRevolute", "Map gravity loading to ChLoadBodyForce", "Require pivot error and object-count diagnostics"],
        "think_nl2api_weak": ["Use two ChSystemNSC instances", "Assign the two timestepper types", "Create the same revolute pendulum in each system", "Apply an equivalent gravity body force", "Validate angle, tip, and pivot errors"],
        "think_nl2api_precise": ["Set body mass to 12 and length to 1.0", "Set inertia for the slender bar", "Initialize the hinge at the left endpoint", "Compute angle_diff=theta_full-theta_linearized", "Expose tip_delta and angular velocity values"],
        "think_code_weak": ["Build a single-system helper for the pendulum", "Run the helper with two timestepper types", "Add visual pivot and tip markers", "Compute angles and tip positions", "Print comparison diagnostics", "Keep argparse --no-vis runnable"],
        "think_code_precise": ["Use exact geometry, mass, force, and timestep values", "Set Type_EULER_IMPLICIT_LINEARIZED for the first solve", "Set Type_EULER_IMPLICIT for the second solve", "Compute pivot_error from the left endpoint", "Report joints, loads, bodies, and links", "Keep the visual scene readable"],
        "repair_user": "My timestepper comparison only prints two final angles, so I cannot tell if the hinge constraint stayed valid. What should I add?",
        "think_repair": ["Keep the two-solver pendulum setup", "Compute angle_diff and tip_delta", "Check the pivot point against the hinge location", "Print angular velocities and load/joint counts", "Add pivot and tip marker visuals"],
        "repair_answer": "Targeted repair:\n- Keep the two systems separate so each timestepper choice is actually used.\n- Print `angle_diff=theta_full-theta_linearized` and `tip_delta=||tip_full-tip_linearized||`.\n- Compute a pivot error from the left endpoint to verify the revolute constraint.\n- Add visible pivot and tip markers, and report joint/load counts so the comparison is inspectable.",
        "code_note": "The record teaches timestepper comparison without hiding the hinge and load setup.",
    }


def cable_circle_config() -> dict:
    diagnostics = ["elements", "nodes", "contact_segments", "large_gap", "small_gap", "min_abs_gap", "tip", "EA", "EI", "tip_load", "contact_k", "contact_d", "circles", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_contact_circle.py",
        "source_group": "ports",
        "domain": "ancf_cable_circle_contact_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 2.0, "ELEMENTS": 8, "YOUNG_MODULUS": 207000000000.0, "WIDTH": 0.001, "HEIGHT": 0.001, "CONTACT_STIFFNESS": 1000.0, "CONTACT_DAMPING": 20.0, "CIRCLE_RADII": [0.2, 0.1]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "ANCF cable contact with two circular obstacles",
        "mechanism_summary": "A clamped cable replay shows the sagged ANCF centerline, nine visible nodes, two circular obstacles, contact markers, and gap-normal segments.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with cable/node counts, large/small circle gaps, tip position, EA/EI/tip-load constants, contact constants, and visual object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "static cable-circle contact replay"},
        "bodies": [
            {"api": "ChVisualShapeLine", "name": "cable_centerline", "points": 65, "role": "sagged cable contact state"},
            {"api": "ChBodyEasySphere", "name": "cable_nodes", "count": 9, "role": "visible ANCF nodes"},
            {"api": "ChVisualShapeLine", "name": "circle_obstacles", "count": 2, "radii": [0.2, 0.1]},
            {"api": "ChVisualShapeSegment", "name": "gap_normals", "count": 2, "role": "contact gap indicators"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["EA=E*A", "EI=E*I", "gap=||p_contact-c||-R", "tip_load=3*EI/L^2"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000298",
        "name": "ANCF cable-circle contact replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_cable_circle_contact_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono visualization of a clamped flexible cable sagging over two circular obstacles, with contact-point and gap diagnostics?",
        "precise_prompt": "Write a PyChrono ANCF-style cable-circle contact replay with zero gravity, cable length 2.0, eight elements, nine visible nodes, E=2.07e11, width=height=0.001, `EA=E*A`, `EI=E*I`, two visible circle obstacles centered near x=1.5/radius 0.2 and x=0.5/radius 0.1, contact stiffness 1000, damping 20, a clamped left end, a sagged green cable centerline, active contact markers and gap-normal segments, and no-vis diagnostics for element/node/contact segment counts, large and small circle gaps, min absolute gap, tip coordinates, EA, EI, tip-load estimate, contact constants, circle count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono object graph for a cable touching two circular obstacles, with visible contact gaps.",
        "nl2api_precise_user": "Give me the graph for an eight-element cable replay with two circular obstacles, EA/EI diagnostics, and gap-normal markers.",
        "think_api2nl_weak": ["Read the graph as a static cable contact replay", "Mention the two circle obstacles and visible nodes", "Ask for contact markers and gap normals", "Use gap and tip diagnostics", "Keep EA/EI constants visible"],
        "think_api2nl_precise": ["Preserve length, element count, material dimensions, E, k, and d", "Map the cable to a ChVisualShapeLine centerline", "Map nodes and contact points to visible spheres", "Compute gaps from contact point to circle radius", "Require tip, EA, EI, and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visual replay host", "Draw the sagged cable as a line", "Add node spheres and a clamp marker", "Draw two circular obstacle outlines", "Validate with gaps, tip, and material constants"],
        "think_nl2api_precise": ["Compute A=w*h and I=w*h^3/12", "Compute EA=E*A and EI=E*I", "Find nearest cable points to each circle", "Compute gap=||p-c||-R", "Expose contact segment and node counts"],
        "think_code_weak": ["Build the visual replay system", "Draw frame, clamp, cable, circles, and nodes", "Place contact markers at nearest points", "Draw gap-normal segments", "Compute material and gap diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact cable length, elements, E, width, height, and obstacle radii", "Generate the sagged cable curve deterministically", "Calculate large_gap and small_gap", "Compute tip_load=3*EI/L^2", "Report visual body/link counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My cable-circle contact replay only draws a green curve; it does not show which obstacle is active or how close the cable is to contact. What should I repair?",
        "think_repair": ["Keep the cable centerline replay", "Draw both circle obstacles", "Add contact markers at nearest cable points", "Draw gap-normal segments", "Print large/small gaps and material constants"],
        "repair_answer": "Targeted repair:\n- Add visible outlines for both circular obstacles.\n- Place contact markers at the nearest cable points and draw normal segments from the circle surface to the cable.\n- Print `large_gap`, `small_gap`, `min_abs_gap`, tip coordinates, EA, EI, and contact stiffness/damping.\n- Add node spheres and a clamp marker so the cable topology is visible.",
        "code_note": "The replay is not just a curve; it shows the contact geometry and the gap computation.",
    }


def friction_roll_config() -> dict:
    diagnostics = ["elements", "nodes", "segments_per_element", "total_contact_segments", "visible_contact_samples", "tip", "reference", "reference_error", "EA", "EI", "rhoA", "contact_k", "contact_d", "mu", "friction_velocity_penalty", "roll_radius", "roll_mass", "roll_inertia", "torque_z", "support_k", "support_d", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_contact_friction_test.py",
        "source_group": "ports",
        "domain": "ancf_frictional_cable_roll_contact",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 2.0, "ELEMENTS": 8, "ROLL_RADIUS": 0.3, "ROLL_MASS": 1.0, "ROLL_INERTIA": 0.001, "CONTACT_STIFFNESS": 1000.0, "CONTACT_DAMPING": 40.0, "FRICTION_COEFFICIENT": 2.0, "SUPPORT_STIFFNESS": 100.0, "SUPPORT_DAMPING": 5.0, "TORQUE_Z": -0.1},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "frictional ANCF cable-roll contact replay",
        "mechanism_summary": "A cable wraps over a visible rigid roll with contact sample markers, stick-slip cue, torque cue, and two native `ChLinkTSDA` coil support springs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with contact-sample counts, tip/reference error, EA/EI/rhoA, friction/contact constants, roll properties, support constants, visible coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "frictional cable-roll contact replay"},
        "bodies": [
            {"api": "ChBodyEasyCylinder", "name": "rigid_roll", "radius": 0.3, "mass": 1.0, "visual": "blue cylinder plus outline"},
            {"api": "ChVisualShapeLine", "name": "cable_centerline", "role": "deformed cable over roll"},
            {"api": "ChBodyEasySphere", "name": "contact_samples", "count": 20, "role": "visible contact segment samples"},
        ],
        "links": [{"api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring coil support springs", "spring_label": 100, "damping_label": 5}],
        "validation": {"diagnostics": diagnostics, "equations": ["reference_error=tip_y-reference", "EA=0.1*E*A", "EI=E*I", "contact_segments=elements*segments_per_element"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000299",
        "name": "frictional ANCF cable-roll contact replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_friction_roll_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono replay of a flexible cable rubbing over a roll, with friction/contact samples and real coil spring supports for the roll?",
        "precise_prompt": "Write a PyChrono frictional cable-roll contact replay with zero gravity, cable length 2.0, eight elements, nine visible nodes, eight contact samples per element, a fixed visible roll of radius 0.3, mass 1.0, inertia label 0.001 at `(1.5,-0.5,0)`, contact stiffness 1000, damping 40, friction coefficient 2.0, friction velocity penalty 10, torque cue `Tz=-0.1`, two visible coordinate support springs with `ChLinkTSDA` plus `ChVisualShapeSpring`, support labels k=100 and d=5, contact sample markers, stick-slip cue, and no-vis diagnostics for segment/sample counts, tip/reference error, EA, EI, rhoA, contact/friction constants, roll properties, support constants, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono graph for a cable sliding on a roll with friction markers and coil support springs.",
        "nl2api_precise_user": "Give me the graph for an eight-element cable replay over a radius-0.3 roll, friction mu=2, contact k=1000, damping=40, and two TSDA coil supports.",
        "think_api2nl_weak": ["Read the graph as a frictional cable-roll contact replay", "Mention roll, cable, contact samples, friction cue, and torque cue", "Require native TSDA coil support springs", "Use tip/reference error and contact-sample counts", "Keep friction and support constants explicit"],
        "think_api2nl_precise": ["Preserve cable length, elements, roll radius/mass/inertia, contact k/d, mu, and support labels", "Map the roll to ChBodyEasyCylinder", "Map cable and outlines to ChVisualShapeLine", "Map supports to ChLinkTSDA plus ChVisualShapeSpring", "Require visible_coils and reference_error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC as a replay host", "Draw the deformed cable over the roll", "Add contact sample spheres near the roll", "Attach two visible TSDA coil supports to the roll", "Validate tip error, samples, friction constants, and counts"],
        "think_nl2api_precise": ["Compute total_contact_segments=8*8", "Compute EA and EI from section constants", "Use reference_error=tip_y-reference", "Represent torque and friction as visual cues", "Expose roll/support constants and visible coil count"],
        "think_code_weak": ["Build the visual frame, cable, and roll", "Add roll outline, torque cue, and friction cue", "Add visible node/contact sample markers", "Add two TSDA coil support springs", "Compute reference and material diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact material, roll, contact, friction, and support constants", "Generate the cable curve over the roll", "Place contact samples from segment midpoints", "Add ChVisualShapeSpring to each TSDA support", "Report visible_coils, bodies, and links", "Keep argparse --no-vis runnable"],
        "repair_user": "My cable-roll friction replay shows the roll and cable, but the support springs are just straight lines and I cannot see the contact samples. How should I repair it?",
        "think_repair": ["Keep the cable-roll friction mechanism", "Use ChLinkTSDA with ChVisualShapeSpring for supports", "Add contact sample markers around the roll", "Add friction and torque cues", "Print sample counts, constants, and visible coil count"],
        "repair_answer": "Targeted repair:\n- Replace line-only support drawings with two `ChLinkTSDA` links and attach `ChVisualShapeSpring` so they render as coils.\n- Add visible contact sample markers around the roll contact region.\n- Add torque and stick-slip cue segments so the friction direction is understandable.\n- In `--no-vis`, print contact sample counts, tip/reference error, contact/friction constants, support labels, visible coil count, and object counts.",
        "code_note": "This record specifically teaches that spring supports should be PyChrono coil visuals, not rods.",
    }


def belt_config() -> dict:
    diagnostics = ["time", "elements", "nodes", "sections", "contact_segments", "contact_markers", "patches", "path_length", "source_reference", "drive_angle", "torque_z", "right_wheel_damping", "EA", "EI", "rhoA", "prestretch", "prestretch_force", "axial_damping", "contact_k", "contact_d", "dry_friction", "search_cells", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_general_contact_circle.py",
        "source_group": "ports",
        "domain": "ancf_general_contact_belt_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"ELEMENTS_PER_SECTION": 8, "SECTIONS": 4, "ELEMENTS": 32, "NODE_COUNT": 32, "WHEEL_RADIUS": 0.5, "DISTANCE_WHEELS": 2.0, "TORQUE_Z": -20.0, "DAMPING_WHEEL_1": 1.0, "CONTACT_STIFFNESS": 100000.0, "CONTACT_DAMPING": 100.0, "DRY_FRICTION": 0.5, "PRESTRETCH": -0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "general-contact ANCF belt around two wheels",
        "mechanism_summary": "A closed ANCF-style belt replay wraps around two pulleys with moving patches, visible nodes, wheel contact samples, torque/friction/damping cues, and source material/contact labels.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with element/node/section counts, contact segment/sample counts, belt path length, drive angle, torque/damping labels, material/contact constants, search cells, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "moving belt visual replay"},
        "bodies": [
            {"api": "ChBodyEasyCylinder", "count": 2, "role": "torque-driven and damped wheels", "radius": 0.5},
            {"api": "ChVisualShapeLine", "role": "closed belt path and friction highlight"},
            {"api": "ChBodyEasyBox", "count": 40, "role": "moving belt contact patches"},
            {"api": "ChBodyEasySphere", "count": 32, "role": "visible ANCF nodes"},
            {"api": "ChBodyEasySphere", "count": 22, "role": "wheel-belt contact sample markers"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["drive_angle=0.5*Tz*t^2/m_wheel", "prestretch_force=prestretch*EA", "contact_segments=elements*8"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000300",
        "name": "general-contact ANCF belt replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_general_contact_belt_curated.py",
        "weak_prompt": "Can you build a PyChrono replay of a flexible belt running around two wheels, with moving belt patches, contact markers, and torque/friction cues?",
        "precise_prompt": "Write a PyChrono general-contact belt replay with two wheels separated by 2.0 m, wheel radius 0.5, four ANCF-style belt sections with 8 elements each, 32 visible nodes, eight contact segments per cable element, 40 moving belt patch visuals, visible wheel-belt contact sample markers, torque cue `Tz=-20` on the left wheel, damping label 1.0 on the right wheel, material constants `E=1e10`, width=height=0.002, `EA=E*A`, `EI=E*I`, rhoA from 1000 kg/m^3, prestretch -0.002, axial damping 400, contact stiffness 1e5, damping 100, dry friction 0.5, search cells `(16,8,1)`, dt=0.001, and no-vis diagnostics for element/node/section counts, contact segment/sample counts, patch count, path length, reference scalar, drive angle, torque/damping/material/contact constants, search cells, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a two-pulley flexible belt replay with contact samples.",
        "nl2api_precise_user": "Give me the graph for a 32-element belt around two radius-0.5 wheels with 40 moving patches, dry friction 0.5, contact k=1e5, and torque-driven left wheel.",
        "think_api2nl_weak": ["Read the graph as a closed belt around two wheels", "Mention moving belt patches and node markers", "Ask for torque, friction, and damping cues", "Use drive_angle and contact segment counts for validation", "Keep material/contact constants explicit"],
        "think_api2nl_precise": ["Preserve wheel geometry, section/element counts, contact segments, torque, damping, prestretch, and friction", "Map pulleys to ChBodyEasyCylinder", "Map belt patches to ChBodyEasyBox", "Map nodes and contact samples to ChBodyEasySphere", "Require search cells and material diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with negative-y gravity", "Create two visible wheels and a closed belt path", "Add moving patch bodies along the path", "Add node and contact sample markers", "Validate drive angle, path length, constants, and counts"],
        "think_nl2api_precise": ["Build the closed path from top line, right arc, bottom line, and left arc", "Set drive_angle=0.5*Tz*t^2/m", "Set prestretch_force=prestretch*EA", "Expose 32 nodes and 256 contact segments", "Report dry friction and search tree cells"],
        "think_code_weak": ["Build the two-pulley visual scene", "Draw closed belt lines and moving patches", "Place node and contact sample markers", "Update patches from path samples each step", "Add torque, friction, and damping cues", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact counts, wheel radius, torque, friction, and material constants", "Compute path_length from polyline segments", "Move patch positions by wheel angle offset", "Compute drive_angle at the run time", "Report patch/contact marker counts and search cells", "Keep argparse --no-vis runnable"],
        "repair_user": "My belt replay only draws a static loop, so it is hard to tell where contact and drive torque are represented. What should I add?",
        "think_repair": ["Keep the two-pulley closed belt path", "Add moving belt patch bodies", "Add node and wheel-contact markers", "Add torque/friction/damping cue segments", "Print drive angle, contact counts, and material constants"],
        "repair_answer": "Targeted repair:\n- Add moving rectangular belt patches sampled along the closed path instead of a single static line.\n- Add visible node markers and wheel-belt contact sample markers.\n- Add torque, dry-friction, and damping cue segments to clarify what each wheel is doing.\n- In `--no-vis`, print drive angle, path length, contact segment/sample counts, prestretch force, material/contact constants, search cells, and object counts.",
        "code_note": "The record turns a static belt sketch into an inspectable general-contact replay with moving patches and contact markers.",
    }


def main() -> int:
    configs = [timestepper_pendulum_config(), cable_circle_config(), friction_roll_config(), belt_config()]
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
