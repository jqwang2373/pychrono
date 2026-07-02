#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_016_accepted_partial.jsonl"
NEW_PREFIXES = {f"pychrono_manual_gold_v2_{idx:06d}" for idx in range(317, 325)}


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


def config_from_spec(spec: dict) -> dict:
    diagnostics = spec["diagnostics"]
    metadata = {
        "source_file": spec["source_file"],
        "source_group": "ports",
        "domain": spec["domain"],
        "api_tags": spec["api_tags"],
        "constants": spec["constants"],
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": spec["name"],
        "mechanism_summary": spec["summary"],
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": spec["validation_note"],
        },
    }
    focus = spec["focus"]
    api = spec["api_focus"]
    validation = spec["validation_focus"]
    repair = spec["repair_focus"]
    return {
        "prefix": spec["prefix"],
        "name": spec["name"],
        "metadata": metadata,
        "graph": spec["graph"],
        "code_file": spec["code_file"],
        "weak_prompt": spec["weak_prompt"],
        "precise_prompt": spec["precise_prompt"],
        "nl2api_weak_user": spec["nl2api_weak_user"],
        "nl2api_precise_user": spec["nl2api_precise_user"],
        "think_api2nl_weak": [
            f"Read the graph as {focus}",
            f"Mention {api}",
            f"Ask for the visual elements: {spec['visual_focus']}",
            f"Use {validation} as no-vis validation",
            f"Keep {spec['key_constants']} explicit",
        ],
        "think_api2nl_precise": [
            f"Preserve {spec['key_constants']}",
            f"Map the main bodies and links through {api}",
            f"Map the validation equations to {validation}",
            f"Require visible bodies and mechanism-specific markers",
            f"Require the printed diagnostics: {', '.join(diagnostics[:6])}",
        ],
        "think_nl2api_weak": [
            f"Choose a PyChrono system for {focus}",
            f"Create bodies for {spec['body_focus']}",
            f"Create links or kinematic updates for {api}",
            f"Add visualization for {spec['visual_focus']}",
            f"Validate with {validation}",
        ],
        "think_nl2api_precise": [
            f"Set {spec['key_constants']}",
            f"Use equations {spec['equations']}",
            f"Expose diagnostics {', '.join(diagnostics[:5])}",
            f"Include object counts and no-vis execution",
            f"Keep the graph parameterized for this specific demo",
        ],
        "think_code_weak": [
            f"Build the visible PyChrono scene for {focus}",
            f"Implement {api}",
            f"Add visual cues: {spec['visual_focus']}",
            f"Advance or replay the mechanism with {spec['equations']}",
            f"Print {validation}",
            f"Keep argparse --no-vis runnable",
        ],
        "think_code_precise": [
            f"Use exact constants {spec['key_constants']}",
            f"Compute the mechanism state from {spec['equations']}",
            f"Create all visible bodies named for their physical role",
            f"Preserve diagnostics {', '.join(diagnostics[:7])}",
            f"Report body/link counts for validation",
            f"Keep the code self-contained for extraction",
        ],
        "repair_user": spec["repair_user"],
        "think_repair": [
            f"Keep the original mechanism: {focus}",
            f"Repair the API usage around {api}",
            f"Add missing visualization for {spec['visual_focus']}",
            f"Add no-vis diagnostics for {validation}",
            f"Check {repair}",
        ],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }


def specs() -> list[dict]:
    return [
        {
            "prefix": "pychrono_manual_gold_v2_000317",
            "name": "high-order swept-load spring user-function oscillator",
            "source_file": "pychrono_demos/ports/spring_damper_user_function_numba_jit.py",
            "domain": "high_order_duffing_sweep_user_function",
            "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
            "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 4.0, "LOAD0": 80.0, "FREQ1": 7.957747154594767, "REFERENCE_FINAL_X": 0.5065575583026249},
            "diagnostics": ["x", "displacement", "velocity", "load", "spring_force", "reference_x", "reference_error", "path_delta", "k", "c", "mass", "freq1", "polynomial_terms", "visible_coils", "bodies", "links"],
            "summary": "A scalar high-order Duffing-like oscillator is replayed with a visible mass, coil spring visual, swept sinusoidal load cue, polynomial force indicator, and regular/JIT-analogue path comparison.",
            "validation_note": "0.2 s no-vis run passed with displacement, velocity, swept load, polynomial spring force, reference error, path delta, constants, coil count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"api": "ChBodyEasySphere", "name": "oscillator_mass", "visual": "sphere"}, {"api": "ChBody", "name": "fixed_anchor_and_rail", "visual": "wall, rail, reference mark"}], "links": [{"api": "ChLinkTSDA", "visual": "coil only", "force": "q^1, q^3, q^5, q^7 plus damping in scalar replay"}], "validation": {"equations": ["F_s=0.1*k*q+k*q^3+1e-3*k*q^5+1e-6*k*q^7+c*v", "F_load=80*sin(2*pi*(0.5*slope*t)*t)"], "diagnostics": ["x", "load", "spring_force", "path_delta"]}},
            "weak_prompt": "Can you make a PyChrono demo of a high-order spring user function with a swept load, a coil spring visual, and a no-vis check comparing the regular and JIT-style paths?",
            "precise_prompt": "Write a PyChrono high-order swept-load oscillator with L=0.5, m=1.6, k=4000, c=4, load amplitude 80, frequency sweep from 0 to sqrt(k/m)/(2*pi) over 50 s, spring force `0.1*k*q + k*q^3 + 1e-3*k*q^5 + 1e-6*k*q^7 + c*v`, RK4 scalar replay, visible mass/anchor/rail, coil spring visual, load and polynomial-force indicators, and `--no-vis` diagnostics for x, displacement, velocity, load, spring force, reference x, reference error, path delta, k, c, mass, final sweep frequency, polynomial term count, visible coils, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono graph for a high-order spring user-function oscillator with a swept load and coil visual.",
            "nl2api_precise_user": "Give me the API graph for the Duffing-style oscillator with q, q^3, q^5, q^7 force terms, m=1.6, k=4000, c=4, and a swept 80 N load.",
            "focus": "a high-order scalar spring user-function oscillator",
            "api_focus": "ChLinkTSDA for the coil visual plus scalar RK4 force replay",
            "visual_focus": "mass sphere, fixed anchor, rail, load arrow, polynomial force bar, coil spring",
            "body_focus": "the mass, anchor, rail, and force indicators",
            "validation_focus": "x, displacement, velocity, load, spring_force, reference_error, and path_delta",
            "key_constants": "L=0.5, m=1.6, k=4000, c=4, load0=80, freq1=sqrt(k/m)/(2*pi)",
            "equations": "F_s=0.1*k*q+k*q^3+1e-3*k*q^5+1e-6*k*q^7+c*v and q_dd=(F_load-F_s)/m",
            "repair_focus": "the spring must be a coil and the two force paths must produce path_delta=0",
            "repair_user": "My high-order spring example only reports a final x value, and the spring is drawn as a plain line. How should I repair it?",
            "repair_answer": "Targeted repair:\n- Keep the swept-load scalar oscillator and the high-order polynomial spring force.\n- Add a visible mass, anchor, rail, load arrow, and polynomial-force indicator.\n- Attach `ChVisualShapeSpring` to the TSDA so the spring renders as a coil.\n- Use the same scalar RK4 path for the regular and JIT-style paths and report `path_delta`.\n- In `--no-vis`, print x, displacement, velocity, load, spring force, reference error, constants, coil count, bodies, and links.",
            "code_note": "The code keeps the user-function physics explicit while making the spring visualization and path comparison testable.",
            "code_file": "high_order_duffing_sweep_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000318",
            "name": "open ANCF reeving replay",
            "source_file": "pychrono_demos/ports/reeving_system_open.py",
            "domain": "open_ancf_reeving_drive",
            "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChVisualShapeLine"],
            "constants": {"RADIUS": 0.45, "N_ANCF_NODES": 50, "CONTACT_STIFFNESS": 100000.0, "CONTACT_DAMPING": 200.0, "DRY_FRICTION": 1.0, "MASS_LOAD": 2.0, "EA": 4000.0, "EI": 0.0013333333333333335},
            "diagnostics": ["nANCFnodes", "contact_pulleys", "guide_circles", "path_length", "drive_q", "drive_q_t", "drive_q_tt", "mass_load", "rhoA", "EA", "EI", "contact_k", "contact_d", "mu", "trace_markers", "sample_marker", "bodies", "links"],
            "summary": "An open cable reeving path runs through five guide circles, with three active contact pulleys, two end weights, moving cable markers, and constant-acceleration drive diagnostics.",
            "validation_note": "0.2 s no-vis run passed with guide/contact pulley counts, path length, drive q/velocity/acceleration, load/material/contact constants, sample marker, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"api": "ChBodyEasyCylinder", "name": "guide_and_contact_pulleys", "count": 5}, {"api": "ChBodyEasySphere", "name": "moving_cable_markers", "count": 56}, {"api": "ChBodyEasySphere", "name": "end_weights", "count": 2}], "visuals": [{"api": "ChVisualShapeLine", "name": "open cable path"}], "validation": {"equations": ["q(t) uses piecewise constant acceleration", "EA=E*A", "EI=E*I"], "diagnostics": ["path_length", "drive_q", "sample_marker"]}},
            "weak_prompt": "Can you create a PyChrono replay of an open reeving cable running over several pulleys, with moving cable markers and no-vis drive/path diagnostics?",
            "precise_prompt": "Write a PyChrono open ANCF-style reeving replay with five guide circles of radius 0.45, three active contact pulleys, 50 ANCF node label, 56 moving cable markers, two 2 kg end weights, contact stiffness 1e5, contact damping 200, dry friction 1, E=1e9, width=height=0.002, rhoA=0.004, EA=4000, EI=0.0013333333333333335, piecewise constant-acceleration drive q sequence 0, 2.5/R, -2.5/R, 0, and `--no-vis` diagnostics for node count, contact/guide counts, path length, drive q/q_t/q_tt, mass load, rhoA, EA, EI, contact constants, mu, trace markers, sample marker, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono object graph for an open reeving cable path over five pulleys with moving node markers.",
            "nl2api_precise_user": "Give me the API graph for an open 50-node ANCF cable replay with 5 guide circles, 3 contact pulleys, 56 tracers, and constant-acceleration drive diagnostics.",
            "focus": "an open ANCF-style reeving path over guide circles",
            "api_focus": "fixed pulley bodies, cable centerline visuals, and kinematic tracer updates",
            "visual_focus": "five pulleys, cable centerline, moving red cable markers, and two end weights",
            "body_focus": "guide pulleys, contact pulleys, cable tracers, end weights, and frame plate",
            "validation_focus": "path length, drive q/q_t/q_tt, material constants, contact constants, and sample marker",
            "key_constants": "R=0.45, nodes=50, contact_k=1e5, contact_d=200, mu=1, EA=4000, EI=0.001333",
            "equations": "piecewise constant-acceleration q(t), rope_offset=R*q, EA=E*A, EI=E*I",
            "repair_focus": "the open cable path and moving tracer markers must be visible and counted",
            "repair_user": "My reeving replay has pulleys but no visible cable travel and the no-vis output does not show the drive profile. What should I repair?",
            "repair_answer": "Targeted repair:\n- Keep all five guide circles and identify the three active contact pulleys.\n- Draw the open cable centerline and add moving tracer markers along the path.\n- Add visible end-weight markers at the two cable ends.\n- Reproduce the piecewise constant-acceleration drive q(t) and print q, q_t, and q_tt.\n- In `--no-vis`, print path length, node/contact counts, material constants, contact constants, sample marker, bodies, and links.",
            "code_note": "The replay emphasizes the cable routing and drive schedule rather than hiding the reeving mechanism in a helper.",
            "code_file": "open_reeving_ancf_replay_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000319",
            "name": "spatial 3D slider-crank benchmark",
            "source_file": "pychrono_demos/ports/slider_crank_3d_benchmark.py",
            "domain": "spatial_slider_crank_3d_benchmark",
            "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBody", "ChVisualShapeBox"],
            "constants": {"L_AB": 0.08, "L_BC": 0.30, "Y_A": 0.10, "Z_A": 0.12, "M_AB": 0.12, "M_BC": 0.50, "M_SLIDER": 2.0, "STEP": 0.0002},
            "diagnostics": ["slider_x", "crank_w", "conrod_norm", "A", "B", "C", "L_AB", "L_BC", "masses", "joints", "bodies", "links"],
            "summary": "A spatial 3D slider-crank benchmark is shown with a vertical-offset crank, spherical rod joints, slider guide, visible crank/rod/slider bodies, and geometric point diagnostics.",
            "validation_note": "0.2 s no-vis run passed with slider position, crank angular speed, conrod norm, A/B/C geometry points, lengths, masses, joint count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]}, "bodies": [{"api": "ChBodyEasyBox", "name": "crank_AB"}, {"api": "ChBodyEasyBox", "name": "rod_BC"}, {"api": "ChBodyEasyBox", "name": "slider"}], "constraints": ["revolute at A", "spherical at B", "spherical at C", "prismatic slider guide"], "validation": {"equations": ["B=A+[0,-L_AB*sin(theta),L_AB*cos(theta)]", "C_x=sqrt(L_BC^2-B_y^2-B_z^2)"]}},
            "weak_prompt": "Can you make a PyChrono 3D slider-crank benchmark with visible crank, rod, slider, and no-vis geometry diagnostics?",
            "precise_prompt": "Write a PyChrono spatial slider-crank benchmark with L_AB=0.08, L_BC=0.30, A=(0,0.10,0.12), masses 0.12, 0.50, and 2.0, z-gravity, visible ground support, crank AB, connecting rod BC, slider block, revolute/spherical/prismatic joint roles, crank angular speed 6 rad/s in the replay, and `--no-vis` diagnostics for slider_x, crank angular speed, conrod norm, A/B/C point coordinates, lengths, masses, joint count, body count, and link count.",
            "nl2api_weak_user": "I need the PyChrono graph for a spatial slider-crank benchmark with a vertical-offset crank and slider guide.",
            "nl2api_precise_user": "Give me the API graph for a 3D slider-crank with A=(0,0.10,0.12), AB=0.08, BC=0.30, spherical rod joints, and prismatic slider.",
            "focus": "a spatial 3D slider-crank benchmark",
            "api_focus": "visible bodies plus revolute, spherical, and prismatic joint roles",
            "visual_focus": "ground support, crank, conrod, slider, and joint markers",
            "body_focus": "crank AB, rod BC, slider, and support frame",
            "validation_focus": "slider_x, crank_w, conrod_norm, and A/B/C points",
            "key_constants": "L_AB=0.08, L_BC=0.30, Y_A=0.10, Z_A=0.12, masses 0.12/0.50/2.0",
            "equations": "B=A+[0,-L_AB*sin(theta),L_AB*cos(theta)] and C_x=sqrt(L_BC^2-B_y^2-B_z^2)",
            "repair_focus": "the spatial point geometry and joint roles must be inspectable",
            "repair_user": "My 3D slider-crank example shows three boxes, but the spatial joint geometry is not clear and there is no no-vis check. What should I repair?",
            "repair_answer": "Targeted repair:\n- Keep the spatial A/B/C geometry and the crank, rod, and slider as separate visible bodies.\n- Add markers for A, B, and C so the revolute/spherical/prismatic joint roles are inspectable.\n- Compute B from the crank angle and compute slider `C_x=sqrt(L_BC^2-B_y^2-B_z^2)`.\n- In `--no-vis`, print slider_x, crank angular speed, conrod norm, A/B/C coordinates, lengths, masses, joint count, bodies, and links.",
            "code_note": "The code is a compact spatial benchmark replay that exposes the 3D geometry instead of flattening it into a planar slider-crank.",
            "code_file": "spatial_slider_crank_3d_benchmark_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000320",
            "name": "fixed and floating slider-crank comparison",
            "source_file": "pychrono_demos/ports/slider_crank_floating_test.py",
            "domain": "fixed_floating_slider_crank_support",
            "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeRotSpring"],
            "constants": {"L1": 0.1, "L2": 0.3, "M1": 0.2, "M2": 0.2, "M3": 0.4, "TORQUE": 0.1, "SUPPORT_K": 5000.0, "SUPPORT_D": 50.0, "SOURCE_TEST_SUM": 0.5916491633788333},
            "diagnostics": ["fixed_x", "floating_x", "sum", "source_sum", "delta", "floating_base", "torque", "support_k", "support_d", "visible_coils", "bodies", "links"],
            "summary": "A fixed-frame and a floating-frame slider-crank are displayed side by side; the floating frame has visible x/y support coil springs and diagnostics comparing slider positions.",
            "validation_note": "0.2 s no-vis run passed with fixed/floating slider travel, summed result, reference delta, floating base motion, torque, support k/d, coil count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "cases": [{"name": "fixed_frame", "bodies": ["base", "crank", "rod", "slider"]}, {"name": "floating_frame", "bodies": ["base", "crank", "rod", "slider"], "support": "x/y coil springs plus torsional spring role"}], "validation": {"equations": ["sum=fixed_x+floating_x", "support_force=-k*x-d*v"], "diagnostics": ["fixed_x", "floating_x", "delta", "floating_base"]}},
            "weak_prompt": "Can you make a PyChrono comparison between a fixed-base slider-crank and a floating-base one with visible support springs?",
            "precise_prompt": "Write a PyChrono fixed/floating slider-crank comparison with L1=0.1, L2=0.3, masses 0.2, 0.2, 0.4, torque 0.1, support stiffness 5000, support damping 50, two side-by-side cases, visible crank/rod/slider bodies, visible floating-frame x/y support coil springs, and `--no-vis` diagnostics for fixed slider x, floating slider x, their sum, reference sum 0.5916491633788333, delta, floating-base x/y/angle proxy, torque, support k/d, visible coil count, body count, and link count.",
            "nl2api_weak_user": "I need the PyChrono object graph for fixed and floating slider-crank cases shown side by side.",
            "nl2api_precise_user": "Give me the API graph for a fixed/floating slider-crank comparison with support springs k=5000, d=50, L1=0.1, L2=0.3, and slider-sum diagnostics.",
            "focus": "a fixed-frame and floating-frame slider-crank comparison",
            "api_focus": "slider-crank bodies plus ChLinkTSDA coil support springs for the floating frame",
            "visual_focus": "two cases, crank/rod/slider bodies, joint markers, and floating support coils",
            "body_focus": "fixed and floating bases, cranks, rods, sliders, and support markers",
            "validation_focus": "fixed_x, floating_x, summed slider position, reference delta, and floating-base motion",
            "key_constants": "L1=0.1, L2=0.3, torque=0.1, support_k=5000, support_d=50",
            "equations": "sum=fixed_x+floating_x and support force=-k*x-d*v",
            "repair_focus": "the floating support springs and slider-sum diagnostic must be present",
            "repair_user": "My floating slider-crank looks like the fixed case, and I cannot see the support springs or the reference slider-sum check. What should I repair?",
            "repair_answer": "Targeted repair:\n- Keep the fixed and floating cases side by side with separate crank, rod, and slider visuals.\n- Add visible x and y coordinate support springs on the floating frame using `ChVisualShapeSpring`.\n- Preserve the support constants k=5000 and d=50 and the torque input.\n- In `--no-vis`, print fixed_x, floating_x, their sum, reference sum, delta, floating-base motion, support constants, visible coil count, bodies, and links.",
            "code_note": "The example focuses on the contrast between fixed and floating support conditions and makes the support springs visible.",
            "code_file": "slider_crank_fixed_floating_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000321",
            "name": "ANCF belt-driven slider-crank replay",
            "source_file": "pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive.py",
            "domain": "ancf_belt_driven_slider_crank",
            "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
            "constants": {"BELT_ELEMENTS": 60, "L0": 0.51, "R0": 0.05, "R1": 0.10, "OMEGA_TARGET": 80.0, "CONTROLLER_GAIN": 5.0, "MU": 0.7, "CONTACT_K": 1000000.0, "CONTACT_D": 1000.0, "BEARING_K": 400000.0, "BEARING_D": 800.0},
            "diagnostics": ["belt_elements", "L0", "r0", "r1", "omega0", "controller_gain", "mu", "contact_k", "contact_d", "preload", "rhoA", "EA", "EI", "bearing_k", "bearing_d", "slider_x", "patches", "node_markers", "visible_coils", "bodies", "links"],
            "summary": "A closed ANCF-style belt loop drives a 3D slider-crank, with two unequal pulleys, moving belt patches, visible cable nodes, bearing coil springs, and contact/material diagnostics.",
            "validation_note": "0.2 s no-vis run passed with belt/pulley geometry, controller speed, contact/material constants, bearing spring constants, slider position, patch/node counts, coil count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"api": "ChBodyEasyCylinder", "name": "belt_pulleys", "count": 2}, {"api": "ChBodyEasyBox", "name": "crank_rod_slider"}, {"api": "ChBodyEasyBox", "name": "belt_patches", "count": 54}], "links": [{"api": "ChLinkTSDA", "name": "bearing_coils", "count": 2, "visual": "coil"}], "validation": {"equations": ["belt speed from omega0*r0", "slider from crank angle"], "diagnostics": ["omega0", "slider_x", "EA", "EI"]}},
            "weak_prompt": "Can you make a PyChrono replay of a belt-driven 3D slider-crank with moving belt patches and visible bearing springs?",
            "precise_prompt": "Write a PyChrono ANCF-style belt-driven slider-crank replay with belt elements 60, L0=0.51, pulley radii r0=0.05 and r1=0.10, target speed 80, controller gain 5, friction 0.7, contact stiffness 1e6, contact damping 1000, belt rhoA=0.1, EA=2e5, EI=1.6666666666666667, bearing k=4e5, bearing d=800, 54 moving belt patches, 50 visible cable node markers, two bearing coil springs, and `--no-vis` diagnostics for belt/pulley constants, omega0, controller gain, contact/material values, bearing values, slider_x, patch/node counts, visible coil count, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono graph for an ANCF-style belt loop driving a 3D slider-crank.",
            "nl2api_precise_user": "Give me the API graph for the 60-element belt-driven slider-crank with r0=0.05, r1=0.10, omega target 80, and bearing coil springs.",
            "focus": "an ANCF-style belt-driven 3D slider-crank",
            "api_focus": "pulley bodies, belt patch replay, slider-crank bodies, and TSDA bearing coils",
            "visual_focus": "two pulleys, closed belt patches, cable node markers, crank, rod, slider, and bearing coils",
            "body_focus": "pulleys, belt patches, cable nodes, crank, connecting rod, slider, and bearing markers",
            "validation_focus": "belt constants, omega0, contact parameters, bearing constants, slider_x, and coil count",
            "key_constants": "belt_elements=60, L0=0.51, r0=0.05, r1=0.10, omega_target=80, mu=0.7",
            "equations": "angle1=-angle0*r0/r1 and slider_x from the crank-slider geometry",
            "repair_focus": "belt markers and bearing springs must not be missing",
            "repair_user": "My belt-driven slider-crank only shows the crank and slider; the belt nodes and bearing springs are missing. How should I repair it?",
            "repair_answer": "Targeted repair:\n- Add the two pulleys, moving belt patches, and visible cable node markers.\n- Preserve the belt-element count, pulley radii, controller gain, friction, contact stiffness/damping, and belt EA/EI/rhoA constants.\n- Add visible bearing support springs as `ChLinkTSDA` links with `ChVisualShapeSpring` coils.\n- In `--no-vis`, print omega0, controller/contact/material values, bearing constants, slider_x, patch and node counts, visible coil count, bodies, and links.",
            "code_note": "The replay keeps the belt drive visible and validates both the belt constants and the slider-crank state.",
            "code_file": "slider_crank_belt_drive_replay_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000322",
            "name": "ANCF belt controller slider-crank replay",
            "source_file": "pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive2.py",
            "domain": "ancf_belt_controller_slider_crank",
            "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
            "constants": {"BELT_ELEMENTS": 50, "L0": 0.50, "R0": 0.05, "R1": 0.10, "OMEGA_TARGET": 100.0, "CONTROLLER_GAIN": 30.0, "MU": 0.9, "CONTACT_K": 1000000.0, "CONTACT_D": 200.0, "BEARING_K": 50000.0, "BEARING_D": 1000.0, "PRELOAD": 10000.0},
            "diagnostics": ["belt_elements", "L0", "r0", "r1", "omega0", "controller_gain", "mu", "contact_k", "contact_d", "preload", "rhoA", "EA", "EI", "bearing_k", "bearing_d", "slider_x", "patches", "node_markers", "visible_coils", "bodies", "links"],
            "summary": "A faster P-controlled ANCF-style belt loop drives the same 3D slider-crank with stronger controller gain, preload, different contact damping, moving patches, cable nodes, and bearing coil visuals.",
            "validation_note": "0.2 s no-vis run passed with controller speed 100, preload, belt/pulley geometry, contact/material constants, bearing constants, slider position, marker counts, coil count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "controller": {"omega_target": 100, "gain": 30, "preload": 10000}, "bodies": [{"api": "ChBodyEasyCylinder", "name": "controlled_pulleys", "count": 2}, {"api": "ChBodyEasyBox", "name": "belt_patches", "count": 54}, {"api": "ChBodyEasyBox", "name": "slider_crank_bodies"}], "links": [{"api": "ChLinkTSDA", "name": "bearing_coils", "count": 2, "visual": "coil"}]},
            "weak_prompt": "Can you make the faster belt-controller version of the slider-crank replay, including preload and visible bearing coil springs?",
            "precise_prompt": "Write a PyChrono ANCF-style belt-controller slider-crank replay with belt elements 50, L0=0.50, r0=0.05, r1=0.10, target speed 100, controller gain 30, friction 0.9, contact stiffness 1e6, contact damping 200, preload 1e4, belt rhoA=0.1, EA=2e5, EI=1.6666666666666667, bearing k=5e4, bearing d=1000, 54 moving patches, 50 cable node markers, two bearing coil springs, and `--no-vis` diagnostics for all constants, omega0, slider_x, patch/node counts, visible coils, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono graph for the high-gain belt-controller slider-crank with preload.",
            "nl2api_precise_user": "Give me the API graph for a 50-element belt-controller slider-crank with omega target 100, gain 30, mu=0.9, preload 1e4, and bearing coils.",
            "focus": "a high-gain ANCF-style belt-controller slider-crank",
            "api_focus": "controller pulley replay, belt markers, slider-crank bodies, and bearing TSDA coils",
            "visual_focus": "controller disk, driven disk, moving belt patches, cable node markers, crank/rod/slider, and bearing coils",
            "body_focus": "controller and driven pulleys, belt markers, crank, connecting rod, slider, and bearing marker bodies",
            "validation_focus": "omega0=100, preload, contact/material constants, bearing constants, slider_x, and visible coils",
            "key_constants": "belt_elements=50, L0=0.50, r0=0.05, r1=0.10, omega_target=100, gain=30, preload=1e4",
            "equations": "omega0=target*smoothstep(0,0.18,t), angle1=-angle0*r0/r1, slider_x from crank geometry",
            "repair_focus": "preload, controller gain, and bearing coil diagnostics must be preserved",
            "repair_user": "My second belt-controller slider-crank looks identical to the low-gain case and loses the preload diagnostics. How should I repair it?",
            "repair_answer": "Targeted repair:\n- Use the controller-specific constants: 50 belt elements, omega target 100, gain 30, mu 0.9, contact damping 200, bearing k=5e4, and preload 1e4.\n- Keep moving belt patches and cable node markers so the belt is visible.\n- Add bearing support coils with `ChVisualShapeSpring`.\n- In `--no-vis`, print omega0, preload, contact/material constants, bearing constants, slider_x, patch/node counts, visible coils, bodies, and links.",
            "code_note": "This variant is intentionally separate from the lower-gain belt replay: the controller gain, preload, and contact damping are part of the training signal.",
            "code_file": "slider_crank_belt_controller_replay_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000323",
            "name": "CMS ACME publication slider-crank replay",
            "source_file": "pychrono_demos/ports/publication_slider_crank_cms_acme.py",
            "domain": "cms_acme_flexible_slider_crank",
            "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeLine"],
            "constants": {"CMS_N_MODES": 8, "T_END": 0.075, "APPLIED_TORQUE": 2.5, "STIFFNESS_SCALE": 0.3333333333333333, "MASS_SCALE": 0.34522292993630575, "MASS_RAYLEIGH": 0.0001, "STIFFNESS_RAYLEIGH": 1e-05},
            "diagnostics": ["CMS", "tEnd", "applied_torque", "stiffness_scale", "mass_scale", "rayleigh", "crank_pin", "slider_x", "mesh_nodes", "mode_line_points", "bodies", "links"],
            "summary": "A CMS ACME flexible slider-crank replay shows modal crank/conrod/piston bodies, visible mesh nodes, a local modal deflection line, and publication-scale stiffness/mass/Rayleigh diagnostics.",
            "validation_note": "0.2 s no-vis run passed with CMS mode count, time horizon, torque, stiffness/mass scales, Rayleigh damping, crank pin, slider position, mesh-node count, mode-line count, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"api": "ChBodyEasyBox", "name": "flexible_crank_modal_body"}, {"api": "ChBodyEasyBox", "name": "flexible_conrod_modal_body"}, {"api": "ChBodyEasyBox", "name": "piston"}], "visuals": [{"api": "ChVisualShapeLine", "name": "modal_deflection_line"}, {"api": "ChBodyEasySphere", "name": "visible_mesh_nodes", "count": 42}], "validation": {"diagnostics": ["CMS", "stiffness_scale", "mass_scale", "rayleigh", "slider_x"]}},
            "weak_prompt": "Can you make a PyChrono CMS-style flexible slider-crank replay with visible mesh nodes and modal deflection diagnostics?",
            "precise_prompt": "Write a PyChrono CMS ACME publication-style slider-crank replay with 8 CMS modes, tEnd=0.075, applied torque 2.5, stiffness scale 70/210, mass scale 2710/7850, Rayleigh damping (1e-4 mass, 1e-5 stiffness), visible modal crank, conrod, and piston bodies, 42 mesh-node markers, a 33-point conrod modal deflection line, and `--no-vis` diagnostics for CMS mode count, tEnd, applied torque, stiffness/mass scales, Rayleigh pair, crank-pin position, slider_x, mesh nodes, mode-line points, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono graph for a CMS flexible slider-crank replay with mesh node markers.",
            "nl2api_precise_user": "Give me the API graph for an 8-mode CMS ACME slider-crank replay with torque 2.5, stiffness/mass scaling, Rayleigh damping, and modal deflection line.",
            "focus": "a CMS flexible slider-crank modal replay",
            "api_focus": "visible modal bodies, mesh-node markers, and ChVisualShapeLine modal deflection",
            "visual_focus": "flexible crank, flexible conrod, piston, 42 mesh nodes, joint markers, and 33-point deflection line",
            "body_focus": "modal crank body, modal conrod body, piston, mesh nodes, and joint markers",
            "validation_focus": "CMS mode count, torque, scale factors, Rayleigh damping, crank pin, and slider_x",
            "key_constants": "CMS=8, tEnd=0.075, torque=2.5, stiffness_scale=70/210, mass_scale=2710/7850",
            "equations": "cms_angle(t)=28*t+0.5*torque*min(t,0.025)^2*120 and slider geometry from crank angle",
            "repair_focus": "modal node visuals and damping/scale diagnostics must not be omitted",
            "repair_user": "My CMS slider-crank replay only shows rigid bars and loses the modal nodes and scale factors. How should I repair it?",
            "repair_answer": "Targeted repair:\n- Keep separate modal crank, conrod, and piston bodies.\n- Add visible mesh-node markers and a deflection polyline on the conrod.\n- Preserve CMS=8, applied torque, stiffness scale, mass scale, and Rayleigh damping constants.\n- In `--no-vis`, print mode count, tEnd, torque, scale factors, Rayleigh pair, crank pin, slider_x, mesh-node count, mode-line count, bodies, and links.",
            "code_note": "The replay keeps the CMS-specific quantities visible and numerically checkable instead of reducing the demo to a rigid slider-crank.",
            "code_file": "cms_acme_publication_slider_crank_curated.py",
        },
        {
            "prefix": "pychrono_manual_gold_v2_000324",
            "name": "slider-crank genetic optimization replay",
            "source_file": "pychrono_demos/ports/genetic_optimization_slider_crank.py",
            "domain": "slider_crank_genetic_optimization",
            "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"],
            "constants": {"L1": 0.1, "L2": 0.3, "M1": 0.4, "M2": 0.2, "M3": 0.1, "S1_OPT": -0.075, "S2_OPT": -0.15, "GENERATIONS": 30, "POPULATION": 50, "EXPECTED_OPTIMUM": 3.431258094752888e-05},
            "diagnostics": ["generations", "population", "evaluations", "stiffness", "best_s1", "best_s2", "best_objective", "opt_s1", "opt_s2", "expected_optimum", "L1", "L2", "masses", "torque", "omega", "bodies", "links"],
            "summary": "A deterministic genetic-search replay optimizes slider-crank center-of-mass offsets s1/s2, shows the mechanism and COM markers, and reports best values against analytic optimum constants.",
            "validation_note": "0.2 s no-vis run passed with generation/population/evaluation counts, best s1/s2/objective, analytic optimum, expected optimum, mechanism constants, torque, speed, and object counts.",
            "graph": {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "optimization": {"generations": 30, "population": 50, "variables": ["s1", "s2"], "objective": "floating-frame oscillation surrogate"}, "bodies": [{"api": "ChBodyEasyBox", "name": "slider_crank_mechanism"}, {"api": "ChBodyEasySphere", "name": "COM_and_optimum_markers"}], "validation": {"equations": ["s1_opt=-L1*(m2+m3)/m1", "s2_opt=-(m3/m2)*L2"], "diagnostics": ["best_s1", "best_s2", "best_objective"]}},
            "weak_prompt": "Can you make a PyChrono replay of a slider-crank genetic optimization, showing the mechanism and reporting the best center-of-mass offsets?",
            "precise_prompt": "Write a PyChrono slider-crank genetic optimization replay with L1=0.1, L2=0.3, masses m1=0.4, m2=0.2, m3=0.1, analytic optimum `s1=-L1*(m2+m3)/m1=-0.075`, `s2=-(m3/m2)*L2=-0.15`, expected optimum 3.431258094752888e-05, support stiffness 5000, torque 0.1, omega 31.415927, 30 generations, 50 population, deterministic random seed, visible crank/rod/slider and COM/optimum markers, and `--no-vis` diagnostics for generations, population, evaluations, stiffness, best s1/s2/objective, analytic optimum, expected optimum, lengths, masses, torque, omega, bodies, and links.",
            "nl2api_weak_user": "I need the PyChrono graph for a slider-crank optimization replay with center-of-mass markers.",
            "nl2api_precise_user": "Give me the API graph for a deterministic 30x50 genetic search over slider-crank s1/s2 offsets with analytic optimum checks.",
            "focus": "a slider-crank center-of-mass genetic optimization replay",
            "api_focus": "visible slider-crank bodies plus deterministic genetic search state",
            "visual_focus": "crank, rod, slider, optimized COM markers, and analytic optimum marker",
            "body_focus": "floating support frame, crank, rod, slider, COM markers, and optimum marker",
            "validation_focus": "generation/population counts, best s1/s2/objective, analytic optimum, and expected optimum",
            "key_constants": "L1=0.1, L2=0.3, m1=0.4, m2=0.2, m3=0.1, generations=30, population=50",
            "equations": "s1_opt=-L1*(m2+m3)/m1 and s2_opt=-(m3/m2)*L2",
            "repair_focus": "the optimizer must report both searched best values and analytic optimum checks",
            "repair_user": "My slider-crank optimization example only draws the linkage and loses the best s1/s2 and analytic optimum checks. What should I repair?",
            "repair_answer": "Targeted repair:\n- Keep the visible slider-crank mechanism and add COM markers for the optimized crank and rod offsets.\n- Run a deterministic search over s1 and s2 with 30 generations and population 50.\n- Preserve the analytic optimum equations for s1 and s2 and the expected optimum scalar.\n- In `--no-vis`, print generations, population, evaluations, best s1/s2/objective, analytic optimum values, expected optimum, lengths, masses, torque, omega, bodies, and links.",
            "code_note": "The example turns the optimization demo into a reproducible training item with both mechanism geometry and optimizer diagnostics.",
            "code_file": "genetic_slider_crank_optimizer_curated.py",
        },
    ]


def main() -> int:
    configs = [config_from_spec(spec) for spec in specs()]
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
