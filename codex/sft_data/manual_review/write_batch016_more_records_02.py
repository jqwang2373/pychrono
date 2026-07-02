#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_016_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000309",
    "pychrono_manual_gold_v2_000310",
    "pychrono_manual_gold_v2_000311",
    "pychrono_manual_gold_v2_000312",
}


def load_existing_rows() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES):
                rows.append(row)
    return rows


def bearing_config() -> dict:
    diagnostics = [
        "shaft_angle",
        "cage_angle",
        "shaft_wz",
        "ball_spin",
        "sample_ball",
        "sample_speed",
        "max_sample_speed",
        "force_z",
        "torque_x",
        "balls",
        "outer_radius",
        "inner_radius",
        "cage_radius",
        "ball_radius",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/ball_bearing_test.py",
        "source_group": "ports",
        "domain": "single_ball_bearing_kinematic_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChVisualShapeSphere", "QuatFromAngleZ"],
        "constants": {
            "OUTSIDE_DIAMETER": 0.080,
            "BORE_DIAMETER": 0.050,
            "WIDTH": 0.016,
            "N_BALLS": 14,
            "RADIUS_CAGE": 0.0325,
            "RADIUS_BALL": 0.004365,
            "SHAFT_RADIUS": 0.025,
            "OMEGA_SHAFT": 12.566370614359172,
            "CAGE_SPEED_RATIO": 0.42,
            "STEP": 0.001,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "single ball bearing kinematic replay",
        "mechanism_summary": "A fixed outer bearing ring, rotating inner shaft, cage, and 14 visible balls replay the bearing kinematics with orbital cage motion, ball spin, axial force, and torque diagnostics.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with shaft/cage angles, ball orbit/spin, force/torque schedule, geometry radii, sample speed, body count, and link count.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "kinematic bearing replay"},
        "bodies": [
            {"api": "ChBody", "name": "fixed_outer_ring", "fixed": True, "visual": "ring beads and mounting cues"},
            {"api": "ChBodyEasyCylinder", "name": "rotating_inner_shaft", "radius": 0.025, "length": 0.120, "fixed": True, "visual": "cylinder plus inner-ring beads"},
            {"api": "ChBody", "name": "bearing_cage", "fixed": True, "visual": "14 cage bead markers"},
            {"api": "ChBodyEasySphere", "name": "bearing_balls", "count": 14, "radius": 0.004365, "visual": "spheres with spin marker dots"},
        ],
        "kinematics": {
            "shaft_angle": "theta_s=omega*t",
            "cage_angle": "theta_c=0.42*theta_s",
            "ball_position": "p_i=R_cage*[cos(theta_c+2*pi*i/N), sin(theta_c+2*pi*i/N), 0]",
            "ball_spin": "omega_ball=-omega_shaft*shaft_radius/ball_radius",
            "force_z": "min(0,-200+200*t)",
            "torque_x": "ramp to 8 N m during the first second",
        },
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000309",
        "name": "single ball bearing kinematic replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "single_ball_bearing_test_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a single ball bearing where I can see the shaft, cage, and balls moving, and also get a short headless printout of the bearing kinematics?",
        "precise_prompt": "Write a PyChrono single-ball-bearing replay with an 80 mm outside diameter, 50 mm bore, 16 mm width, 14 balls, cage radius 0.0325 m, ball radius 0.004365 m, shaft radius 0.025 m, shaft angular speed `2*pi*2` rad/s, cage speed ratio 0.42, visible outer ring, inner shaft, cage markers, spin marker dots on each ball, `force_z=min(0,-200+200*t)`, a first-second torque ramp to 8 N m, dt=0.001, and `--no-vis` diagnostics for shaft/cage angles, shaft angular speed, ball spin, one sample ball position and speed, max sample speed, force, torque, geometry radii, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible ball bearing replay with orbiting balls and a rotating inner shaft.",
        "nl2api_precise_user": "Give me the object graph for a 14-ball bearing replay with an 80 mm outside diameter, 50 mm bore, shaft speed `2*pi*2`, cage ratio 0.42, and headless kinematic diagnostics.",
        "think_api2nl_weak": [
            "Read the graph as a kinematic bearing replay, not a contact solve",
            "Mention the fixed outer ring, rotating shaft, cage, and visible balls",
            "Use theta_s=omega*t and theta_c=0.42*theta_s for the request",
            "Ask for spin marker dots so ball rotation is inspectable",
            "Require force, torque, and sample-ball diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve bearing diameters, width, ball count, cage radius, and ball radius",
            "Map the shaft to ChBodyEasyCylinder and balls to ChBodyEasySphere",
            "Map ring and cage visuals to fixed marker bodies and bead shapes",
            "State ball_spin=-omega_shaft*shaft_radius/ball_radius",
            "Require no-vis output for angles, sample position, speeds, force_z, and torque_x",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with gravity for a simple replay host",
            "Create visible fixed outer ring and rotating inner-shaft bodies",
            "Create one cage body and 14 visible sphere balls",
            "Update positions from p_i=R_cage*[cos(a_i),sin(a_i),0]",
            "Validate sample ball state, force/torque schedule, and object counts",
        ],
        "think_nl2api_precise": [
            "Set omega_shaft=2*pi*2 and cage_angle=0.42*omega_shaft*t",
            "Set ball radius to 0.00873/2 and shaft radius to 0.025",
            "Set ball_spin=-omega_shaft*shaft_radius/ball_radius",
            "Set force_z=min(0,-200+200*t) and torque_x as a 0 to 8 N m ramp",
            "Expose all radii plus sample speed and body/link counts",
        ],
        "think_code_weak": [
            "Build the visible bearing parts first: outer ring, shaft, cage, and 14 balls",
            "Drive shaft and cage rotations analytically instead of solving contact",
            "Compute each ball orbit and spin from omega, cage ratio, and ball radius",
            "Add marker dots to the balls so spin is visible",
            "Print sample ball position, speed, force, torque, and geometry diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            "Use exact bearing dimensions, ball count, shaft speed, cage ratio, and dt",
            "Place balls with angle=cage_angle+2*pi*i/N",
            "Set velocity as omega_cage*R_cage tangent to the orbit",
            "Use force_z=min(0,-200+200*t) and the torque ramp for diagnostics",
            "Report shaft_angle, cage_angle, ball_spin, sample speed, and max speed",
            "Keep all physical bearing parts visible",
        ],
        "repair_user": "My bearing demo only shows a cylinder and I cannot tell where the cage or balls are. It also prints no kinematic checks. How should I repair it?",
        "think_repair": [
            "Keep the bearing mechanism and dimensions",
            "Add visible outer-ring beads, cage markers, and sphere balls",
            "Drive shaft, cage, and ball positions from analytical kinematics",
            "Add a spin marker dot to each ball",
            "Print angles, sample ball state, force, torque, and geometry constants",
        ],
        "repair_answer": "Targeted repair:\n- Do not reduce the bearing to a single shaft cylinder. Add a fixed outer ring visual, a rotating inner shaft visual, a cage marker ring, and 14 visible ball bodies.\n- Update the ball orbit with `p_i=R_cage*(cos(theta_c+2*pi*i/N), sin(theta_c+2*pi*i/N), 0)` and use `theta_c=0.42*omega*t`.\n- Add a small marker dot on each ball so the spin cue is visible.\n- In `--no-vis`, print shaft/cage angles, `ball_spin=-omega*shaft_radius/ball_radius`, sample ball position/speed, force, torque, radii, and object counts.",
        "code_note": "The runnable program is a kinematic bearing replay: the training signal is the visible shaft/cage/ball structure plus deterministic bearing diagnostics.",
    }


def belt_config() -> dict:
    diagnostics = [
        "elements",
        "nodes",
        "sections",
        "contact_segments",
        "omega0",
        "belt_speed",
        "roll_center",
        "roll_spring_k",
        "roll_spring_d",
        "roll_offset",
        "mu",
        "contact_k",
        "contact_d",
        "rhoA",
        "EA",
        "EI",
        "dEA",
        "preStretch",
        "preStretchForce",
        "source_h",
        "source_tEnd",
        "patches",
        "contact_markers",
        "visible_coils",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_belt_drive.py",
        "source_group": "ports",
        "domain": "ancf_belt_drive_roll_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {
            "ELEMENTS_PER_SECTION": 32,
            "SECTIONS": 4,
            "ELEMENTS": 128,
            "CONTACT_SEGMENTS_PER_CABLE": 8,
            "CONTACT_STIFFNESS": 100000.0,
            "CONTACT_DAMPING": 100.0,
            "DRY_FRICTION": 0.5,
            "EA": 40000.0,
            "EI": 0.013333333333333334,
            "AXIAL_DAMPING": 400.0,
            "PRESTRETCH": -0.002,
            "PRESTRETCH_FORCE": -80.0,
            "ROLL_STIFFNESS": 0.01,
            "ROLL_DAMPING": 1.0e-6,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "ANCF belt-drive roll replay",
        "mechanism_summary": "A closed belt loop wraps two pulleys and a spring-mounted measurement roll with moving belt patches, contact markers, force bars, and a true coil TSDA visual for the roll spring.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with belt discretization, contact segment count, drive speed, roll center, spring constants, material stiffness, prestretch, visible coil count, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "belt-drive visual and diagnostic replay"},
        "bodies": [
            {"api": "ChBodyEasyCylinder", "name": "velocity_controlled_wheel", "radius": 0.5, "visual": "blue pulley"},
            {"api": "ChBodyEasyCylinder", "name": "damped_wheel", "radius": 0.5, "visual": "green pulley"},
            {"api": "ChBodyEasyCylinder", "name": "spring_mounted_measurement_roll", "radius": 0.1, "visual": "roll cylinder"},
            {"api": "ChBodyEasyBox", "name": "belt_patches", "count": 64, "visual": "moving belt segment boxes"},
        ],
        "links": [{"api": "ChLinkTSDA", "name": "measurement_roll_spring", "k": 0.01, "c": 1.0e-6, "visual": "ChVisualShapeSpring coil"}],
        "belt": {"sections": 4, "elements_per_section": 32, "nodes": 128, "contact_segments": 1024, "prestretch": -0.002},
        "validation": {
            "diagnostics": diagnostics,
            "equations": ["elements=4*32", "contact_segments=elements*8", "belt_speed=omega0*wheel_radius", "F_pre=EA*prestretch"],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000310",
        "name": "ANCF belt-drive roll replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_belt_drive_roll_curated.py",
        "weak_prompt": "Can you build a PyChrono belt-drive scene with two large pulleys, a spring-loaded measurement roll, moving belt patches, and a headless check of the belt/contact constants?",
        "precise_prompt": "Write a PyChrono ANCF-style belt-drive replay with 4 belt sections, 32 elements per section, 128 nodes, 8 contact segments per cable element, two 0.5 m radius wheels separated by 2 m, a 0.1 m measurement roll, dry friction 0.5, contact stiffness 1e5, contact damping 100, density-area 0.004, EA=40000, EI=0.013333333333333334, axial damping 400, prestretch -0.002 with prestretch force -80, drive `omega0=min(0.5*t,10)`, belt speed `omega0*0.5`, and a roll `ChLinkTSDA` with k=0.01, c=1e-6, rest offset -1. Render the spring as `ChVisualShapeSpring`, not as a rod, and print no-vis diagnostics for discretization, contact segments, drive speed, roll center, spring constants, friction/contact values, stiffness values, prestretch, source step/end time, patch count, marker count, visible coils, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a belt drive with moving belt visuals, pulleys, and a spring-mounted measurement roll.",
        "nl2api_precise_user": "Give me the API graph for a 128-element closed belt replay with two 0.5 m pulleys, a 0.1 m measurement roll, 1024 contact segments, and a coil TSDA roll spring.",
        "think_api2nl_weak": [
            "Read the graph as a belt-drive replay with visible discretization",
            "Mention two pulleys, moving belt patches, and the measurement roll",
            "Require the roll spring to use ChVisualShapeSpring",
            "Ask for contact and prestretch diagnostics",
            "Use contact_segments=elements*8 and belt_speed=omega0*R as checks",
        ],
        "think_api2nl_precise": [
            "Preserve section count, element count, contact segments, wheel radii, and roll radius",
            "Map pulleys and roll to visible cylinders",
            "Map the measurement spring to ChLinkTSDA plus ChVisualShapeSpring",
            "Map belt patches and contact markers to visible bodies",
            "Require EA, EI, dEA, prestretch, friction, contact_k, and contact_d in output",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC as the replay host with gravity",
            "Create two fixed pulley cylinders and one roll cylinder",
            "Create moving belt patch bodies along a closed path",
            "Attach a ChLinkTSDA coil spring to the measurement roll",
            "Validate element counts, contact segments, belt speed, and roll spring data",
        ],
        "think_nl2api_precise": [
            "Set elements=4*32 and nodes=128",
            "Set contact_segments=128*8",
            "Set omega0=min(0.5*t,10) and belt_speed=omega0*0.5",
            "Set F_pre=EA*prestretch=-80",
            "Expose visible_coils=1, patches=64, contact_markers=36, bodies, and links",
        ],
        "think_code_weak": [
            "Build the pulleys, roll, belt loop, markers, and belt patches as visible bodies",
            "Animate belt patches by sampling a closed polyline path",
            "Drive omega0 from the source ramp and compute belt_speed",
            "Attach the measurement roll to an anchor with ChLinkTSDA",
            "Render that TSDA with ChVisualShapeSpring as a coil",
            "Print discretization, contact, prestretch, spring, and object diagnostics",
        ],
        "think_code_precise": [
            "Use exact belt sections, elements, nodes, contact segments, radii, stiffnesses, and damping",
            "Build contact and force cue markers so the belt mechanism is inspectable",
            "Use belt_speed=omega0*WHEEL_RADIUS for the moving patch phase",
            "Set roll spring rest length with roll_offset=-ROLL_FORCE/k",
            "Report visible_coils so a rod-like spring visualization is caught",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My belt-drive demo uses a straight rod for the roll spring and gives no contact-discretization checks. What should I repair?",
        "think_repair": [
            "Keep the belt-drive pulleys, roll, and belt path",
            "Replace the rod-like spring visual with ChVisualShapeSpring",
            "Show moving belt patches and contact markers",
            "Print elements, nodes, contact_segments, and prestretch force",
            "Report spring k/c, friction/contact values, visible_coils, bodies, and links",
        ],
        "repair_answer": "Targeted repair:\n- Keep the two pulley bodies, measurement roll, and moving belt patches.\n- Model the roll support as a `ChLinkTSDA` and attach `ChVisualShapeSpring(...)` so the spring is a coil, not a rod.\n- Add contact markers and force bars so the belt/contact layout is visible.\n- In `--no-vis`, print `elements=128`, `nodes=128`, `contact_segments=1024`, `belt_speed=omega0*0.5`, roll center, spring `k/c`, friction, contact stiffness/damping, `EA`, `EI`, axial damping, prestretch, prestretch force, visible coil count, body count, and link count.",
        "code_note": "The example keeps the belt-drive mechanism readable and explicitly validates the spring visualization as a coil.",
    }


def beam_tutorial_config() -> dict:
    diagnostics = [
        "source_t",
        "elements",
        "nodes_per_beam",
        "GE_tip",
        "ANCF_base_x",
        "ANCF_phi",
        "ANCF_tip",
        "EA",
        "EI",
        "GA",
        "rhoA",
        "rhoI",
        "time_scale",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/beam_tutorial.py",
        "source_group": "ports",
        "domain": "dual_beam_tutorial_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {
            "ELEMENTS": 16,
            "LENGTH": 2.0,
            "YOUNG_MODULUS": 200000000000.0,
            "DENSITY": 7800.0,
            "HEIGHT": 0.005,
            "WIDTH": 0.01,
            "EA": 10000000.0,
            "EI": 20.833333333333332,
            "GA": 3267973.8562091505,
            "TIME_SCALE": 20.0,
            "STEP": 0.002,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "dual beam tutorial replay",
        "mechanism_summary": "A visual replay compares a geometrically exact beam centerline and an ANCF cable centerline, including node markers, free-tip markers, a moving base, smooth-step base translation/rotation, and stiffness diagnostics.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with source-time scaling, beam/cable tip positions, smooth-step base motion, stiffness and density terms, time scale, body count, and link count.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "dual beam tutorial visual replay"},
        "bodies": [
            {"api": "ChVisualShapeLine", "name": "geometrically_exact_beam_centerline", "nodes": 17, "visual": "blue mutable polyline"},
            {"api": "ChVisualShapeLine", "name": "ancf_cable_centerline", "nodes": 17, "visual": "green mutable polyline"},
            {"api": "ChBodyEasySphere", "name": "beam_and_cable_node_markers", "count": 34, "visual": "visible spheres"},
            {"api": "ChBodyEasySphere", "name": "free_tip_and_moving_base_markers", "count": 3, "visual": "large colored markers"},
        ],
        "motion": {
            "source_time": "20*t",
            "base_x": "SmoothStep(source_t,2,4,0,0.5)",
            "base_phi": "SmoothStep(source_t,5,10,0,pi)",
        },
        "validation": {
            "diagnostics": diagnostics,
            "equations": ["A=w*h", "I=w*h^3/12", "EA=E*A", "EI=E*I", "GA=ks*G*A"],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000311",
        "name": "dual beam tutorial replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "beam_tutorial_dual_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono tutorial-style scene that compares a geometrically exact beam and an ANCF cable, with visible nodes and a headless check of the base motion and tip positions?",
        "precise_prompt": "Write a PyChrono dual-beam tutorial replay with 16 elements over a 2 m beam, E=2e11, density 7800, width 0.01, height 0.005, EA=1e7, EI=20.833333333333332, shear term GA=3267973.8562091505, zero gravity, source time `20*t`, a GE beam centerline, an ANCF cable centerline, 17 visible nodes per line, large free-tip markers, a moving base marker, base translation `SmoothStep(source_t,2,4,0,0.5)`, base rotation `SmoothStep(source_t,5,10,0,pi)`, and `--no-vis` diagnostics for source time, element/node counts, both tip positions, ANCF base x, ANCF phi, EA, EI, GA, rhoA, rhoI, time scale, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a beam tutorial replay that shows two beam formulations side by side.",
        "nl2api_precise_user": "Give me the API graph for a 16-element GE-beam and ANCF-cable comparison with smooth-step base translation/rotation and stiffness diagnostics.",
        "think_api2nl_weak": [
            "Read the graph as a two-formulation beam tutorial",
            "Mention the GE beam, ANCF cable, node markers, tips, and moving base",
            "Ask for smooth-step base translation and rotation",
            "Use source_t=20*t as the replay clock",
            "Require tip positions and stiffness diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve length, element count, section dimensions, material, and time scale",
            "Map centerlines to mutable ChVisualShapeLine shapes",
            "Map nodes and tips to visible ChBodyEasySphere markers",
            "Map base motion to SmoothStep intervals 2-4 and 5-10 in source time",
            "Require EA, EI, GA, rhoA, rhoI, base pose, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with zero gravity as a replay host",
            "Create two mutable centerlines for the beam and cable",
            "Add visible markers for every node plus the free tips",
            "Move the ANCF base by smooth-step translation and rotation",
            "Validate source time, base pose, tip positions, and stiffness terms",
        ],
        "think_nl2api_precise": [
            "Set nodes_per_beam=16+1",
            "Compute A=0.01*0.005 and I=0.01*0.005^3/12",
            "Compute EA=E*A, EI=E*I, rhoA=rho*A, and rhoI=rho*I",
            "Compute GA=ks*E/(2*(1+nu))*A",
            "Expose source_t=20*t, ANCF_base_x, ANCF_phi, tips, bodies, and links",
        ],
        "think_code_weak": [
            "Build a zero-gravity replay scene with two visible centerlines",
            "Create node markers so the 16-element discretization is visible",
            "Animate the ANCF cable base with smooth-step x and phi functions",
            "Compute GE and ANCF tip positions from the replay shapes",
            "Print source time, base motion, stiffness, and object diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            "Use exact material, section, length, element count, and time-scale constants",
            "Use source_t=20*t and smooth-step intervals 2-4 and 5-10",
            "Compute EA, EI, GA, rhoA, and rhoI from section equations",
            "Draw GE and ANCF centerlines with different colors and node markers",
            "Report both tip positions plus ANCF base x and phi",
            "Keep the visual replay and no-vis diagnostics synchronized",
        ],
        "repair_user": "My beam tutorial replay has two curves but no node markers, no moving-base diagnostic, and no stiffness numbers. How should I repair it?",
        "think_repair": [
            "Keep the GE beam and ANCF cable comparison",
            "Add visible node markers and free-tip markers for both lines",
            "Animate and report the ANCF base x and phi smooth-step motion",
            "Compute EA, EI, GA, rhoA, and rhoI from the section constants",
            "Print tip positions, time scale, source time, bodies, and links",
        ],
        "repair_answer": "Targeted repair:\n- Add 17 visible node markers to each centerline and larger markers for both free tips.\n- Add a moving-base marker and a short axis segment for the ANCF cable base.\n- Keep `source_t=20*t`, `base_x=SmoothStep(source_t,2,4,0,0.5)`, and `base_phi=SmoothStep(source_t,5,10,0,pi)` explicit.\n- In `--no-vis`, print both tip positions, base x, base phi, `EA`, `EI`, `GA`, `rhoA`, `rhoI`, time scale, body count, and link count.",
        "code_note": "The record teaches the tutorial mechanism as a visible side-by-side replay with enough numerical diagnostics to catch lost base motion or section constants.",
    }


def cantilever_config() -> dict:
    diagnostics = [
        "nodes",
        "elements",
        "tip_load",
        "tip",
        "displacement",
        "reference32",
        "error",
        "EA",
        "EI",
        "rhoA",
        "visible_node_markers",
        "arrow_segments",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_cantilever_test.py",
        "source_group": "ports",
        "domain": "static_ancf_cable_cantilever",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChBuilderCableANCF", "ChBeamSectionCable", "ChSolverSparseQR", "ChVisualShapeFEA", "ChVisualShapeSegment", "ChBodyEasySphere"],
        "constants": {
            "LENGTH": 2.0,
            "YOUNG_MODULUS": 207000000000.0,
            "DENSITY": 7800.0,
            "WIDTH": 0.1,
            "HEIGHT": 0.1,
            "AREA": 0.01,
            "INERTIA": 8.333333333333335e-6,
            "TIP_LOAD": 1293750.0000000002,
            "ELEMENTS": 32,
            "REFERENCE_UX_32": -0.508537277761696,
            "REFERENCE_UY_32": -1.2072398264650905,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "static ANCF cable cantilever",
        "mechanism_summary": "A 32-element ANCF cable cantilever is statically loaded at the tip, solved with SparseQR, visualized with FEA beam data, node markers, a clamp, a reference beam, a loaded-tip marker, and a load arrow.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with node/element counts, tip load, tip displacement, reference error, EA/EI/rhoA, visible node-marker count, arrow segment count, body count, and link count.",
        },
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, 0, 0], "solver": "ChSolverSparseQR"},
        "fea": {
            "mesh": "ChMesh with gravity disabled",
            "builder": "ChBuilderCableANCF",
            "section": {"api": "ChBeamSectionCable", "area": 0.01, "E": 2.07e11, "I": 8.333333333333335e-6, "density": 7800},
            "boundary_conditions": ["node 0 fixed", "tip force [0,-1293750,0]", "DoStaticNonlinear(40)"],
            "visual": "ChVisualShapeFEA beam colors plus node-dot glyphs",
        },
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "fixed_clamp", "visual": "clamp block"},
            {"api": "ChBodyEasyBox", "name": "undeformed_reference_beam", "visual": "thin reference beam"},
            {"api": "ChBodyEasySphere", "name": "visible_node_markers", "count": 33},
            {"api": "ChVisualShapeSegment", "name": "tip_load_arrow", "segments": 3},
        ],
        "validation": {
            "diagnostics": diagnostics,
            "equations": ["tip_load=3*E*I/L^2", "EA=E*A", "EI=E*I", "rhoA=rho*A", "error=u_tip-reference32"],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000312",
        "name": "static ANCF cable cantilever",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_cantilever_static_curated.py",
        "weak_prompt": "Can you make a PyChrono static ANCF cantilever example with the beam actually visible, node markers, a load arrow, and a headless check against a 32-element reference displacement?",
        "precise_prompt": "Write a PyChrono static ANCF cable cantilever with `ChSystemSMC`, zero gravity, length 2 m, E=2.07e11, density 7800, square 0.1 m by 0.1 m section, area 0.01, inertia `0.1*0.1**3/12`, 32 `ChBuilderCableANCF` elements, first node fixed, tip force `3*E*I/L**2` in negative y, `ChBeamSectionCable`, `ChSolverSparseQR`, `DoStaticNonlinear(40)`, FEA beam visualization, visible node markers, a clamp, an undeformed reference beam, a loaded-tip marker, a three-segment load arrow, and `--no-vis` diagnostics for nodes, elements, tip load, tip position, displacement, reference displacement (-0.508537277761696, -1.2072398264650905), reference error, EA, EI, rhoA, visible node-marker count, arrow segment count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a statically loaded ANCF cantilever with visible FEA shape, node markers, and reference-error diagnostics.",
        "nl2api_precise_user": "Give me the API graph for a 32-element ANCF cable cantilever solved statically with SparseQR and checked against the known 32-element tip displacement.",
        "think_api2nl_weak": [
            "Read the graph as a static FEA cantilever, not a rigid-body beam",
            "Mention ChBuilderCableANCF, fixed root, and tip force",
            "Ask for FEA visualization plus node markers and load arrow",
            "Use tip_load=3*E*I/L^2 as the load equation",
            "Require reference displacement error and stiffness diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve length, material, section, element count, tip load, and reference values",
            "Map the mesh to ChMesh, ChBeamSectionCable, and ChBuilderCableANCF",
            "Map the solver to ChSolverSparseQR and DoStaticNonlinear(40)",
            "Map visualization to ChVisualShapeFEA, node markers, clamp, reference beam, and load arrow",
            "Require EA, EI, rhoA, visible marker count, arrow segments, bodies, and links",
        ],
        "think_nl2api_weak": [
            "Use ChSystemSMC with zero gravity and an FEA mesh",
            "Build 32 ANCF cable elements from root to tip",
            "Fix the root node and apply a negative-y tip force",
            "Solve statically with SparseQR then freeze nodes for display",
            "Validate tip displacement, reference error, node markers, arrow segments, and stiffness terms",
        ],
        "think_nl2api_precise": [
            "Set A=0.1*0.1 and I=0.1*0.1^3/12",
            "Set tip_load=3*E*I/L^2",
            "Set EA=E*A, EI=E*I, and rhoA=rho*A",
            "Set reference32=(-0.508537277761696,-1.2072398264650905)",
            "Expose nodes=33, elements=32, visible_node_markers=33, arrow_segments=3, bodies, and links",
        ],
        "think_code_weak": [
            "Build the ANCF cable mesh and section from the cantilever dimensions",
            "Fix the first node and apply the analytical tip load",
            "Solve the static nonlinear problem with SparseQR",
            "Add FEA beam visuals plus separate visible node markers",
            "Add clamp, reference beam, tip marker, and load arrow",
            "Print displacement, reference error, stiffness values, and visualization counts",
        ],
        "think_code_precise": [
            "Use exact length, E, density, section, 32 elements, and reference displacement",
            "Compute tip_load=3*E*I/L^2 from the section inertia",
            "Use ChBuilderCableANCF, ChBeamSectionCable, ChSolverSparseQR, and DoStaticNonlinear(40)",
            "Add ChVisualShapeFEA and extra marker/arrow bodies so the beam is inspectable",
            "Report tip, displacement, reference error, EA, EI, rhoA, markers, arrows, bodies, and links",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My ANCF cantilever solves, but the rendered scene is almost invisible and the output does not compare the tip displacement with the reference value. What should I repair?",
        "think_repair": [
            "Keep the static ANCF mesh and tip load",
            "Add ChVisualShapeFEA plus visible node markers",
            "Add a clamp, undeformed reference beam, tip marker, and load arrow",
            "Compute tip displacement and error against the 32-element reference",
            "Print EA, EI, rhoA, marker count, arrow segments, bodies, and links",
        ],
        "repair_answer": "Targeted repair:\n- Keep the `ChMesh`, `ChBuilderCableANCF`, fixed root node, tip force, SparseQR solver, and `DoStaticNonlinear(40)` solve.\n- Add `ChVisualShapeFEA` for beam coloring and node glyphs, then add separate visible node spheres so the 32-element discretization is easy to inspect.\n- Add a clamp, an undeformed reference beam, a loaded-tip marker, and a three-segment arrow for the negative-y load.\n- In `--no-vis`, print nodes, elements, `tip_load=3*E*I/L^2`, tip displacement, reference displacement, error, `EA`, `EI`, `rhoA`, visible marker count, arrow segment count, body count, and link count.",
        "code_note": "The example keeps the FEA solve intact while making the static cantilever visually and numerically checkable.",
    }


def main() -> int:
    configs = [bearing_config(), belt_config(), beam_tutorial_config(), cantilever_config()]
    rows = load_existing_rows()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    rows.extend(new_rows)
    write_jsonl(BATCH_PATH, rows)
    print(f"preserved {len(rows) - len(new_rows)} existing records; added {len(new_rows)} records; wrote {len(rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
