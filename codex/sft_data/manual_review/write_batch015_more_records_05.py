#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_015_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000301",
    "pychrono_manual_gold_v2_000302",
    "pychrono_manual_gold_v2_000303",
    "pychrono_manual_gold_v2_000304",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def dense_cable_contact_config() -> dict:
    diagnostics = [
        "elements",
        "nodes",
        "contact_connectors",
        "segments_per_element",
        "total_contact_segments",
        "visible_contact_samples",
        "large_gap",
        "small_gap",
        "min_abs_gap",
        "tip",
        "polyline_length",
        "EA_scaled",
        "EI",
        "rhoA",
        "tip_load",
        "full_node_load",
        "contact_k",
        "contact_d",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_contact_circle_2.py",
        "source_group": "ports",
        "domain": "dense_ancf_cable_circle_contact",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {
            "LENGTH": 2.0,
            "ELEMENTS": 32,
            "NODES": 33,
            "CONTACT_SEGMENTS_PER_ELEMENT": 8,
            "TOTAL_CONTACT_SEGMENTS": 512,
            "YOUNG_MODULUS": 207000000000.0,
            "WIDTH": 0.001,
            "HEIGHT": 0.001,
            "DENSITY": 7800.0,
            "CONTACT_STIFFNESS": 1000.0,
            "CONTACT_DAMPING": 0.0,
            "GRAVITY_LOAD_SCALE": 400.0,
            "CIRCLE_RADII": [0.30, 0.10],
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "dense ANCF cable-circle contact replay",
        "mechanism_summary": "A 32-element cable contact replay shows a loaded sagged cable, two circular obstacles, 33 node markers, contact sample markers, active gap normals, and load cue segments.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with dense contact-segment counts, obstacle gaps, tip/polyline values, section stiffness constants, nodal load, contact constants, and visual object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "dense cable-contact visual replay"},
        "bodies": [
            {"api": "ChVisualShapeLine", "name": "cable_centerline", "points": 129, "role": "loaded sagging centerline"},
            {"api": "ChBodyEasySphere", "name": "ancf_nodes", "count": 33, "role": "node markers along the cable"},
            {"api": "ChVisualShapeLine", "name": "circle_obstacles", "count": 2, "centers": [[1.3, -0.5, 0], [0.5, -0.15, 0]], "radii": [0.30, 0.10]},
            {"api": "ChBodyEasySphere", "name": "contact_samples", "count": 15, "role": "representative contact-segment samples"},
            {"api": "ChVisualShapeSegment", "name": "gap_normals", "count": 2, "role": "nearest cable-to-circle gap indicators"},
            {"api": "ChVisualShapeSegment", "name": "load_cues", "role": "distributed nodal load arrows"},
        ],
        "validation": {
            "diagnostics": diagnostics,
            "equations": [
                "A=w*h",
                "I=w*h^3/12",
                "EA_scaled=0.1*E*A",
                "EI=E*I",
                "gap=||p_contact-c||-R",
                "full_node_load=400*rhoA*(L/elements)",
            ],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000301",
        "name": "dense ANCF cable-circle contact replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "dense_ancf_circle_contact_curated.py",
        "weak_prompt": "Can you make a PyChrono replay of a dense flexible cable contacting two round obstacles, with enough markers that I can see the contact samples instead of just a smooth curve?",
        "precise_prompt": "Write a PyChrono dense cable-circle contact replay with zero gravity, cable length 2.0, 32 elements, 33 node markers, 8 contact samples per element connector, 512 total contact segments, E=2.07e11, density 7800, width=height=0.001, scaled axial stiffness `EA=0.1*E*A`, `EI=E*I`, gravity-load scale 400, circle centers `(1.3,-0.5,0)` radius 0.30 and `(0.5,-0.15,0)` radius 0.10, contact stiffness 1000, damping 0, a visible clamped root, cable centerline, obstacle outlines, representative contact sample markers, gap-normal segments, nodal load cues, and no-vis diagnostics for element/node/contact counts, both gaps, min absolute gap, tip, polyline length, EA, EI, rhoA, tip load, full node load, contact constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a dense cable replay that shows two circular contacts and a lot of visible contact samples.",
        "nl2api_precise_user": "Give me the graph for a 32-element cable with 33 nodes, 512 contact segments, two circle obstacles, EA/EI diagnostics, gap normals, and distributed load cues.",
        "think_api2nl_weak": [
            "Read the object graph as a dense cable contact replay, not a rod model",
            "Mention the two circular obstacles, node markers, and contact sample markers",
            "Ask for gap-normal segments and nodal load cues",
            "Use min_abs_gap, tip, and polyline_length as validation outputs",
            "Keep EA_scaled and EI in the request so the section mechanics are not lost",
        ],
        "think_api2nl_precise": [
            "Preserve 32 elements, 33 nodes, 8 samples per connector, and 512 total segments",
            "Map the cable to a mutable ChVisualShapeLine centerline with separate node spheres",
            "Map the obstacle geometry to two line outlines with radii 0.30 and 0.10",
            "Compute A=w*h, I=w*h^3/12, EA_scaled=0.1*E*A, and EI=E*I",
            "Require gap, load, contact, body-count, and link-count diagnostics",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC as the replay host with zero gravity",
            "Draw the sagged cable as a visual line and add 33 node spheres",
            "Draw two circle obstacle outlines and representative contact samples",
            "Add nearest-point gap normal segments and load arrows",
            "Validate with gap values, tip position, material constants, and object counts",
        ],
        "think_nl2api_precise": [
            "Create constants for L=2.0, elements=32, nodes=33, and segment length 0.0625",
            "Set total_contact_segments=2*elements*8",
            "Compute rhoA=density*w*h and full_node_load=400*rhoA*segment_length",
            "Sample the deterministic cable curve for contact and polyline length checks",
            "Expose diagnostics matching the source contact density and stiffness labels",
        ],
        "think_code_weak": [
            "Build a standalone NSC visual replay with argparse and --no-vis",
            "Generate a deterministic sagged cable curve around the two circle obstacles",
            "Add visible root, centerline, node spheres, circle outlines, and contact sample spheres",
            "Draw gap normals from the closest cable points to each circle",
            "Compute EA_scaled, EI, rhoA, gaps, tip, and polyline length",
            "Print compact no-vis diagnostics tied to the contact geometry",
        ],
        "think_code_precise": [
            "Use the exact element count, contact segment count, material constants, and circle geometry",
            "Use ChVisualShapeLine for the cable and obstacle outlines",
            "Use ChBodyEasySphere markers for nodes and contact samples",
            "Calculate large_gap, small_gap, and min_abs_gap from nearest sampled points",
            "Calculate full_node_load and tip_load from the beam-section constants",
            "Report bodies and links so missing visualization is caught",
        ],
        "repair_user": "My cable-contact replay has a nice centerline, but it hides the actual contact density and does not show the load or gap directions. How should I fix it?",
        "think_repair": [
            "Keep the dense cable centerline and two circle obstacles",
            "Add node spheres and representative contact sample markers",
            "Draw gap-normal segments from the circle surfaces to the cable",
            "Add nodal load cue arrows instead of relying on text labels only",
            "Print segment counts, gap metrics, EA/EI, load, and object counts",
        ],
        "repair_answer": "Targeted repair:\n- Keep the cable as a curved visual replay, but add visible node spheres for all 33 nodes.\n- Add representative contact sample markers so the 512-segment contact density is visible.\n- Draw gap-normal segments for both circle obstacles and print `large_gap`, `small_gap`, and `min_abs_gap`.\n- Add nodal load cue segments and print `EA_scaled`, `EI`, `rhoA`, `tip_load`, `full_node_load`, and contact constants.\n- Report body/link counts so missing visualization is caught during review.",
        "code_note": "The example is intentionally a dense contact replay: the training signal is the cable contact topology, not a simple rod or two-point spring.",
    }


def finite_segment_config() -> dict:
    diagnostics = [
        "t",
        "segments",
        "L",
        "segment_length",
        "polyline_length",
        "avg_segment",
        "min_segment",
        "max_segment",
        "tip_y",
        "tip_speed_proxy",
        "rhoA",
        "mass",
        "EI",
        "rotational_spring_stiffness",
        "gravity",
        "visual_rotational_springs",
        "joint_markers",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/finite_segment_method.py",
        "source_group": "ports",
        "domain": "finite_segment_flexible_beam_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSpring"],
        "constants": {
            "LENGTH": 2.0,
            "SEGMENTS": 64,
            "SEGMENT_LENGTH": 0.03125,
            "SEGMENT_WIDTH": 0.05,
            "RHO_A": 1.0,
            "MASS": 2.0,
            "EI": 1.0,
            "ROTATIONAL_SPRING_STIFFNESS": 32.0,
            "GRAVITY": 9.81,
            "STEP": 0.001,
            "END_TIME": 4.0,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "finite-segment flexible beam replay",
        "mechanism_summary": "A 64-segment beam replay shows the undeformed and deformed centerlines, visible finite bodies, joint markers, tip trace, gravity cue, and 63 coil-shaped rotational spring markers.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with segment length statistics, tip displacement/speed proxy, beam mass and stiffness labels, gravity, visible rotational spring count, joint marker count, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "finite-segment beam replay"},
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "finite_segments", "count": 64, "size": [0.03125, 0.05, 0.05], "visual": "small beam segment boxes"},
            {"api": "ChBodyEasySphere", "name": "joint_markers", "count": 65, "role": "node/joint positions"},
            {"api": "ChVisualShapeLine", "name": "deformed_centerline", "points": 65},
            {"api": "ChVisualShapeLine", "name": "undeformed_centerline", "points": 65},
            {"api": "ChVisualShapeSpring", "name": "rotational_spring_coils", "count": 63, "role": "curved coil cues at interior joints"},
        ],
        "validation": {
            "diagnostics": diagnostics,
            "equations": [
                "segment_length=L/segments",
                "mass=rhoA*L",
                "k_theta=EI/segment_length",
                "avg_segment=polyline_length/segments",
                "tip_speed_proxy=(tip_y(t)-tip_y(t-dt))/dt",
            ],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000302",
        "name": "finite-segment flexible beam replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "finite_segment_beam_curated.py",
        "weak_prompt": "Can you build a PyChrono finite-segment beam visualization where the joints and bending springs are actually visible, and print a short no-vis check for the tip and segment lengths?",
        "precise_prompt": "Write a PyChrono finite-segment flexible beam replay with length 2.0, 64 finite segments, segment length 0.03125, segment width 0.05, `rhoA=1`, total mass 2.0, `EI=1`, gravity 9.81, timestep 0.001, a fixed root marker, undeformed and deformed centerlines, 64 visible segment boxes, 65 joint markers, a tip trace, a gravity arrow, and 63 visible rotational spring coils with stiffness label `EI/ds=32`; include a no-vis path that reports time, segment counts, length statistics, tip y, tip speed proxy, rhoA, mass, EI, rotational spring stiffness, gravity, spring and joint marker counts, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a finite-segment flexible beam with visible joints and rotational spring coils.",
        "nl2api_precise_user": "Give me the graph for a 2 m beam split into 64 segments, with 65 joint markers, 63 rotational spring coil cues, EI=1, rhoA=1, and tip diagnostics.",
        "think_api2nl_weak": [
            "Read the graph as a flexible beam approximation made of finite segments",
            "Mention visible segment bodies, joint markers, and coil-shaped rotational springs",
            "Ask for undeformed/deformed centerlines and a tip trace",
            "Use tip_y and segment length statistics for validation",
            "Keep EI, rhoA, gravity, and k_theta labels in the request",
        ],
        "think_api2nl_precise": [
            "Preserve L=2, 64 segments, ds=0.03125, rhoA=1, mass=2, EI=1, and gravity=9.81",
            "Map segment bodies to ChBodyEasyBox visuals",
            "Map joint positions to ChBodyEasySphere markers",
            "Map rotational compliance to ChVisualShapeSpring coil cues, not straight rods",
            "Require tip speed proxy and object-count diagnostics",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with negative-y gravity for the replay",
            "Create 64 segment boxes following the deformed centerline",
            "Create 65 joint markers and two centerline curves",
            "Create 63 visual rotational spring coils at interior joints",
            "Validate with polyline length, tip displacement, and spring counts",
        ],
        "think_nl2api_precise": [
            "Compute ds=L/64 and k_theta=EI/ds=32",
            "Compute mass=rhoA*L",
            "Sample a deterministic cantilever-like deformed curve",
            "Compute avg/min/max segment length from adjacent points",
            "Expose tip_y and tip_speed_proxy in no-vis output",
        ],
        "think_code_weak": [
            "Build a self-contained NSC replay with --no-vis and --duration",
            "Sample finite beam points from a deterministic bending curve",
            "Orient each visible segment box between adjacent points",
            "Place joint spheres at every sampled point",
            "Render rotational spring cues as coils around interior joints",
            "Print beam length, tip, stiffness, and visualization counts",
        ],
        "think_code_precise": [
            "Use exact segment count, ds, rhoA, mass, EI, gravity, and timestep constants",
            "Draw both undeformed and deformed centerlines",
            "Create 64 finite segment bodies and 65 marker bodies",
            "Create 63 ChVisualShapeSpring-style rotational coil cues",
            "Calculate polyline_length and avg/min/max segment statistics",
            "Report counts so a missing spring visualization fails review",
        ],
        "repair_user": "My finite-segment beam is just a deformed line, so reviewers cannot see the segment bodies or where the bending springs are. What should I add?",
        "think_repair": [
            "Keep the finite-segment beam curve and root reference",
            "Add visible segment boxes between neighboring beam nodes",
            "Add joint marker spheres at all 65 points",
            "Render rotational springs as coil cues at the interior joints",
            "Print segment length statistics, tip motion, and visualization counts",
        ],
        "repair_answer": "Targeted repair:\n- Add one visible segment body for each of the 64 finite segments and orient it between adjacent nodes.\n- Add 65 joint markers so the finite discretization is inspectable.\n- Add 63 coil-shaped rotational spring visuals at the interior joints; do not draw them as rods.\n- Print `polyline_length`, average/min/max segment length, `tip_y`, `tip_speed_proxy`, `k_theta=EI/ds`, and the spring/joint/body counts.",
        "code_note": "This record teaches the finite-segment mechanism: body boxes, joint markers, and coil bending cues are part of the model explanation.",
    }


def genetic_optimization_config() -> dict:
    diagnostics = [
        "generations",
        "population",
        "evaluations",
        "best_mass",
        "best_spring",
        "best_force",
        "best_error",
        "expected_optimum",
        "expected_parameter_variation",
        "analytic_parameter_variation",
        "test_result_analogue",
        "reference",
        "damping",
        "u0",
        "v0",
        "candidate_dots",
        "best_dots",
        "visible_coils",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/genetic_optimization_test.py",
        "source_group": "ports",
        "domain": "spring_mass_genetic_optimization_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChFunctionConst", "ChForce"],
        "constants": {
            "LENGTH": 0.5,
            "REFERENCE_MASS": 1.6,
            "REFERENCE_STIFFNESS": 4000.0,
            "REFERENCE_FORCE": 80.0,
            "DAMPING": 8.0,
            "INITIAL_DISPLACEMENT": -0.08,
            "INITIAL_VELOCITY": 1.0,
            "T_END": 1.0,
            "SENSOR_STEP": 0.002,
            "OBJECTIVE_STEPS": 1000,
            "GENERATIONS": 2,
            "POPULATION": 10,
            "SEED": 0,
            "RANGE_REDUCTION": 0.70,
            "FORCE_BOUNDS": [1.0, 1000.0],
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "deterministic spring-mass parameter search",
        "mechanism_summary": "A reference spring-mass-damper oscillator is paired with a two-generation deterministic parameter search, a visible slider/spring/load scene, and a parameter-plane cloud of evaluated candidates.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with generation/population counts, best mass/stiffness/force/error, expected comparison scalars, oscillator constants, candidate/best marker counts, coil count, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visible oscillator plus parameter-search replay"},
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "ground_and_rail", "role": "fixed frame and prismatic guide"},
            {"api": "ChBodyEasySphere", "name": "slider_mass", "mass": "best_mass from search", "initial_displacement": -0.08},
            {"api": "ChBodyEasySphere", "name": "candidate_cloud", "count": 20, "role": "evaluated parameter samples"},
            {"api": "ChBodyEasySphere", "name": "generation_best_markers", "count": 2, "role": "best candidate per generation"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "between": ["ground", "slider_mass"], "axis": "x"},
            {"api": "ChLinkTSDA", "between": ["ground", "slider_mass"], "rest_length": 0.5, "k": "best_spring", "c": 8.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "loads": [{"api": "ChForce", "function": "ChFunctionConst(best_force)", "direction": "x"}],
        "validation": {
            "diagnostics": diagnostics,
            "equations": [
                "m*u''+d*u'+k*u=F",
                "objective=sqrt(sum((u_candidate-u_ref)^2))/1000*T_end",
                "zeta=d/(2*sqrt(k*m))",
                "static=F/k",
            ],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000303",
        "name": "spring-mass genetic optimization replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "genetic_optimization_spring_mass_curated.py",
        "weak_prompt": "Can you make a PyChrono spring-mass demo that shows a tiny parameter search trying to match a reference oscillator, including the best candidate and the evaluated points?",
        "precise_prompt": "Write a PyChrono deterministic spring-mass-damper optimization replay with rest length 0.5, reference mass 1.6, stiffness 4000, force 80, damping 8, initial displacement -0.08, initial velocity 1.0, analytic displacement samples every 0.002 s over 1.0 s, two search generations, population 10, seed 0, force bounds 1 to 1000, range reduction 0.70, a visible prismatic slider mass connected to ground by a `ChLinkTSDA` coil spring, a constant x force using `ChForce`/`ChFunctionConst`, a parameter-plane cloud for all candidates, best-per-generation markers, and no-vis diagnostics for generation/population/evaluation counts, best mass/stiffness/force/error, expected optimum and variation scalars, analytic variation, test-result analogue, reference constants, damping, initial state, candidate marker counts, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a spring-mass oscillator with a small deterministic parameter search visualized next to it.",
        "nl2api_precise_user": "Give me the graph for a two-generation, 10-candidate spring-mass-damper search with a TSDA coil spring, prismatic guide, constant force, and candidate cloud diagnostics.",
        "think_api2nl_weak": [
            "Read the graph as a parameter-search wrapper around a spring-mass oscillator",
            "Mention the visible slider, prismatic guide, TSDA coil spring, and force arrow",
            "Ask for the evaluated candidate cloud and generation-best markers",
            "Use best_error and parameter variation as validation",
            "Keep the oscillator equation m*u''+d*u'+k*u=F explicit",
        ],
        "think_api2nl_precise": [
            "Preserve the reference mass, stiffness, force, damping, initial state, generations, population, and seed",
            "Map the oscillator to ChLinkLockPrismatic plus ChLinkTSDA",
            "Map the force to ChForce with ChFunctionConst",
            "Map search samples to visible candidate marker bodies",
            "Require best parameters, error, variation scalars, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with zero gravity for a one-axis oscillator",
            "Create a fixed ground, slider mass, prismatic guide, and TSDA coil spring",
            "Apply a constant x force to the slider",
            "Evaluate a deterministic candidate population against analytic displacement",
            "Visualize candidate points and validate with best_error and counts",
        ],
        "think_nl2api_precise": [
            "Set the reference oscillator to m=1.6, k=4000, d=8, F=80, u0=-0.08, v0=1",
            "Use the damped oscillator solution to generate reference histories",
            "Evaluate two populations of ten candidates with seed 0 and narrowed bounds",
            "Set the visible TSDA spring to the best candidate stiffness",
            "Expose best parameters, expected scalars, and candidate marker counts",
        ],
        "think_code_weak": [
            "Implement the analytic damped oscillator objective",
            "Run the deterministic two-generation random search",
            "Build a visible slider-mass scene for the best candidate",
            "Use ChLinkLockPrismatic and ChLinkTSDA with a coil spring visual",
            "Draw the candidate cloud and best markers",
            "Print no-vis optimization and oscillator diagnostics",
        ],
        "think_code_precise": [
            "Use exact reference constants, population, seed, force bounds, and range reduction",
            "Compute objective from displacement histories sampled every 0.002 s",
            "Use ChForce plus ChFunctionConst for the best constant force",
            "Render the spring as ChVisualShapeSpring, not a line",
            "Report expected_optimum, expected_parameter_variation, and test_result_analogue",
            "Report visible_coils, bodies, and links for validation",
        ],
        "repair_user": "My optimization demo prints a best error, but the spring-mass system is not constrained and the spring is drawn like a straight line. What should I repair?",
        "think_repair": [
            "Keep the spring-mass-damper objective and candidate search",
            "Constrain the mass with ChLinkLockPrismatic so motion is one-dimensional",
            "Use ChLinkTSDA and attach ChVisualShapeSpring for the spring",
            "Apply the best constant force with ChForce and ChFunctionConst",
            "Print best parameters, variation scalars, candidate counts, coil count, and links",
        ],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkLockPrismatic` between the fixed ground and slider mass so the oscillator has one translational DOF.\n- Replace line-only spring graphics with a real `ChLinkTSDA` and attach `ChVisualShapeSpring` so the spring is rendered as a coil.\n- Apply the selected load through `ChForce` with `ChFunctionConst(best_force)`.\n- Show the search with candidate cloud markers and best-per-generation markers.\n- In no-vis mode, print best mass/stiffness/force/error, expected comparison scalars, candidate counts, visible coil count, bodies, and links.",
        "code_note": "The record connects the API graph to the equation `m*u'' + d*u' + k*u = F` and the visual search diagnostics.",
    }


def rigid_body_imu_config() -> dict:
    diagnostics = [
        "t",
        "omega_local",
        "omega_norm",
        "max_omega",
        "rot",
        "sensor",
        "acc_local",
        "acc_norm",
        "max_acc",
        "torque_local",
        "force_global",
        "mass",
        "inertia_x",
        "sensor_radius",
        "trace_points",
        "bodies",
        "links",
        "loads",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_imu_test.py",
        "source_group": "ports",
        "domain": "rigid_body_imu_local_sensor_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLoadContainer", "ChLoadBodyTorque", "ChLoadBodyForce", "ChVisualShapeSphere", "ChVisualShapeCylinder"],
        "constants": {
            "MASS": 2.0,
            "INERTIA": [0.2, 0.2, 0.2],
            "HALF_SIZE": 0.25,
            "LOCAL_SENSOR": [0.05, 0.05, 0.05],
            "ANGLE_XX": 3.141592653589793,
            "ANGLE_YY": 1.5707963267948966,
            "ANGLE_ZZ": 1.5707963267948966,
            "STEP": 0.001,
            "END_TIME": 4.0,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_015_partial",
        "mechanism_title": "rigid body with local IMU-style sensor",
        "mechanism_summary": "A free rigid body carries a local sensor point while piecewise local torques rotate the body; the visualization includes body axes, sensor marker, torque/force cues, and a sensor trace.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with local angular velocity, rotation vector, global sensor point, local acceleration, torque/force values, mass/inertia/sensor constants, trace count, body count, and load count.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "free rigid body IMU replay"},
        "bodies": [
            {"api": "ChBodyEasyBox", "name": "imu_body", "mass": 2.0, "size": [0.5, 0.5, 0.5], "inertia": [0.2, 0.2, 0.2], "visual": "translucent cube plus local axes"},
            {"api": "ChVisualShapeSphere", "name": "local_sensor_marker", "position_local": [0.05, 0.05, 0.05]},
            {"api": "ChVisualShapeLine", "name": "sensor_trace", "role": "global path of the local sensor point"},
        ],
        "loads": [
            {"api": "ChLoadBodyTorque", "frame": "local", "schedule": "x+, x-, z+, z-, y+, y- over 0.5 s intervals"},
            {"api": "ChLoadBodyForce", "frame": "global", "optional_general_mode": True},
        ],
        "validation": {
            "diagnostics": diagnostics,
            "equations": [
                "alpha_local=tau_local/I",
                "sensor_global=body.TransformPointLocalToParent(sensor_local)",
                "a_local=(v(t)-v(t-dt))/dt in the body frame",
                "sensor_radius=||sensor_local||",
            ],
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000304",
        "name": "rigid body IMU replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_body_imu_curated.py",
        "weak_prompt": "Can you make a PyChrono rigid-body IMU-style demo where a little sensor point rides on the body, and the headless output tells me angular velocity and local acceleration?",
        "precise_prompt": "Write a PyChrono free rigid-body IMU replay with zero gravity, a 2 kg cube of half-size 0.25 and inertia `(0.2,0.2,0.2)`, a local sensor point `(0.05,0.05,0.05)`, local torque schedule `+x` for 0 to 0.5 s, `-x` for 0.5 to 1.0 s, `+z` for 1.0 to 1.5 s, `-z` for 1.5 to 2.0 s, `+y` for 2.0 to 2.5 s, `-y` for 2.5 to 3.0 s, torque magnitudes derived from `I*pi*4` for x and `I*(pi/2)*4` for y/z, optional general-mode global force cues, a translucent cube, local x/y/z axes, visible sensor marker, torque arrow, sensor trace, and no-vis diagnostics for time, local angular velocity, omega norm/max, rotation vector, global sensor position, local acceleration norm/max, current torque, current force, mass, inertia, sensor radius, trace point count, body count, link count, and load count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a free rigid body with a local IMU point and scheduled body torques.",
        "nl2api_precise_user": "Give me the graph for a 2 kg cube with inertia 0.2 on each axis, local sensor point (0.05,0.05,0.05), local torque schedule over x/z/y axes, and IMU diagnostics.",
        "think_api2nl_weak": [
            "Read the graph as a free rigid body carrying an IMU-like local point",
            "Mention scheduled local torques and optional global force cues",
            "Ask for body axes, sensor marker, torque arrow, and sensor trace",
            "Use omega_local, sensor position, and acc_local as validation outputs",
            "Keep mass, inertia, and sensor offset visible in the request",
        ],
        "think_api2nl_precise": [
            "Preserve mass=2, inertia=(0.2,0.2,0.2), half_size=0.25, and sensor=(0.05,0.05,0.05)",
            "Map the rigid body to a visual ChBodyEasyBox-style cube",
            "Map local torque loading to ChLoadBodyTorque",
            "Map optional global force cue to ChLoadBodyForce",
            "Require local acceleration, angular velocity, trace, load, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with zero gravity for a free body",
            "Create one cube body with explicit mass and inertia",
            "Attach local axis visuals and a local sensor marker",
            "Apply piecewise local torques using a load container",
            "Validate sensor transform, omega, acceleration, torque, and load counts",
        ],
        "think_nl2api_precise": [
            "Set torque magnitudes from I*pi*4 for x and I*(pi/2)*4 for y/z",
            "Use half-second intervals for x, z, and y positive/negative torque phases",
            "Transform the local sensor point to global coordinates each step",
            "Estimate local acceleration from velocity differences",
            "Expose omega_norm, max_omega, acc_norm, max_acc, and trace_points",
        ],
        "think_code_weak": [
            "Build a free rigid-body NSC scene with argparse and --no-vis",
            "Create a visible cube body with local axes and sensor marker",
            "Apply scheduled local torque and optional global force loads",
            "Update torque, force, sensor marker, and trace visuals each step",
            "Compute omega_local, sensor_global, and local acceleration",
            "Print concise no-vis IMU diagnostics",
        ],
        "think_code_precise": [
            "Use exact mass, inertia, half-size, sensor offset, timestep, and torque schedule",
            "Represent torque with ChLoadBodyTorque and global force with ChLoadBodyForce",
            "Compute alpha_local=tau/I and integrate the short replay consistently",
            "Transform sensor_local to parent coordinates for the trace",
            "Calculate acceleration from finite differences in the body frame",
            "Report loads, bodies, links, and trace count",
        ],
        "repair_user": "My IMU test only prints body position, and the sensor point is not visible. I also cannot tell which torque is active. What should I repair?",
        "think_repair": [
            "Keep the free rigid body and local sensor offset",
            "Add a visible sensor marker and body-local axes",
            "Add a torque arrow and optional force cue",
            "Compute sensor_global, omega_local, and local acceleration",
            "Print current torque, force, trace count, loads, and object counts",
        ],
        "repair_answer": "Targeted repair:\n- Add a visible marker at the local sensor offset and update its global position every step.\n- Draw local body axes and a torque arrow so the active torque phase is clear.\n- Use a `ChLoadContainer` with `ChLoadBodyTorque` for scheduled local torques, and `ChLoadBodyForce` only when the optional force mode is enabled.\n- Compute and print `omega_local`, the global sensor position, finite-difference local acceleration, torque, force, trace point count, load count, and body/link counts.",
        "code_note": "The record focuses on IMU-style observables: local angular velocity, transformed sensor position, and local acceleration under scheduled loads.",
    }


def main() -> int:
    configs = [dense_cable_contact_config(), finite_segment_config(), genetic_optimization_config(), rigid_body_imu_config()]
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
