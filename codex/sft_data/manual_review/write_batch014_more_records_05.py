#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_014_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000281",
    "pychrono_manual_gold_v2_000282",
    "pychrono_manual_gold_v2_000283",
    "pychrono_manual_gold_v2_000284",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def load_user_function_config() -> dict:
    diagnostics = ["python_pos", "python_vel", "python_norm", "python_load", "symbolic_pos", "symbolic_vel", "symbolic_norm", "symbolic_load", "result", "reference", "reference_error", "mass", "rest_length", "stiffness", "damping", "load", "omega", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/load_user_function_test.py",
        "source_group": "ports",
        "domain": "load_user_function_spring_mass_pair",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"MASS": 1.0, "REST_LENGTH": 1.0, "INITIAL_X": 1.05, "STIFFNESS": 100.0, "DAMPING": 1.0, "LOAD": 10.0, "OMEGA": "4*pi", "SOURCE_STEP": 0.005, "REPLAY_STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "load-user-function spring mass comparison",
        "mechanism_summary": "Two zero-gravity point masses compare a rotating Python load function with a symbolic cosine load while both radial spring-dampers are shown as coil springs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with both mass states, load vectors, norms, constants, result/reference error, and body/link counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visual host for two integrated mass-point ODEs"},
        "state": {
            "variables": ["x", "y", "z", "vx", "vy", "vz"],
            "initial": [1.05, 0, 0, 0, 0, 0],
            "integrator": "RK4",
            "equations": ["F_s=-(k*(r-L0)+c*v_r)*r_hat", "F_py=[10*sin(4*pi*t),10*cos(4*pi*t),0]", "F_sym=[10*cos(4*pi*t),0,0]", "a=(F_s+F_load)/m"],
        },
        "bodies": [
            {"api": "ChBodyEasySphere", "name": "PythonUserFunction anchor and mass", "visual": "dark anchor plus blue mass sphere"},
            {"api": "ChBodyEasySphere", "name": "SymbolicUserFunction anchor and mass", "visual": "dark anchor plus green mass sphere"},
        ],
        "links": [{"api": "ChLinkTSDA", "count": 2, "visual": "ChVisualShapeSpring coil on each spring-damper"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "mutable load arrows for both load functions"}],
        "validation": {"equations": ["python_norm=||p_py||", "symbolic_norm=||p_sym||", "result=python_norm+symbolic_norm"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000281",
        "name": "load user-function spring pair",
        "metadata": metadata,
        "graph": graph,
        "code_file": "load_user_function_springs_curated.py",
        "weak_prompt": "Can you make a PyChrono demo with two spring-mounted point masses, one driven by a rotating Python load function and the other by a cosine load, with proper coil spring visuals and a no-vis comparison?",
        "precise_prompt": "Write a PyChrono zero-gravity two-case spring-mass load-function replay with `m=1`, `L0=1`, initial position `(1.05,0,0)`, `k=100`, `c=1`, load amplitude 10, angular frequency `4*pi`, RK4 replay step 0.001, one Python-load case `F=[10*sin(4*pi*t),10*cos(4*pi*t),0]`, one symbolic-load case `F=[10*cos(4*pi*t),0,0]`, anchor/mass spheres for both cases, two `ChLinkTSDA` coil spring visuals, mutable load arrows, and no-vis diagnostics for both positions, velocities, load vectors, norms, result, reference/error, constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for two load-function spring masses, including actual spring visualization and state diagnostics.",
        "nl2api_precise_user": "Give me the graph for two 1 kg radial spring masses with `k=100`, `c=1`, `L0=1`, Python rotating load, symbolic cosine load, RK4 state replay, and two coil springs.",
        "think_api2nl_weak": ["Read the graph as two comparable load-function mass-point systems", "Mention the two load laws in natural language", "Require anchor and mass visuals for each case", "Require coils on both spring-dampers", "Use norms and load vectors for no-vis validation"],
        "think_api2nl_precise": ["Preserve mass, rest length, initial position, stiffness, damping, load amplitude, and omega", "Map both ODE states to RK4 replay", "Map spring visuals to ChLinkTSDA plus ChVisualShapeSpring", "Map the load vectors to mutable arrow segments", "Require result and reference_error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create two fixed visual lanes with anchor and mass spheres", "Integrate each point-mass state with the spring-damper radial force", "Attach one visible coil spring per lane", "Validate positions, velocities, loads, and norms"],
        "think_nl2api_precise": ["Set r_hat=p/||p|| and v_r=v dot r_hat", "Use F_s=-(k*(r-L0)+c*v_r)*r_hat", "Use the rotating Python load and the cosine symbolic load", "Compute result=||p_py||+||p_sym||", "Expose constants plus body/link counts"],
        "think_code_weak": ["Build a zero-gravity PyChrono visual host", "Implement the two load laws and RK4 point-mass integration", "Create anchor and mass spheres for both cases", "Add ChLinkTSDA coils and load arrows", "Advance the replay and print comparison diagnostics"],
        "think_code_precise": ["Use exact mass, rest length, initial state, k, c, load, omega, and step", "Compute spring force from radial stretch and radial velocity", "Update mass positions and velocities after each RK4 step", "Print both state vectors, loads, norms, result, and reference error", "Keep argparse --no-vis runnable"],
        "repair_user": "My load-function spring demo computes two point-mass states, but the springs are invisible and the output only reports one scalar. What should I repair?",
        "think_repair": ["Keep the two load functions and point-mass ODEs", "Add anchor and mass visuals for both lanes", "Render each spring with ChVisualShapeSpring", "Draw the current load vector as an arrow", "Print both states, loads, norms, and constants"],
        "repair_answer": "Targeted repair:\n- Keep the Python rotating load and the cosine load as separate cases.\n- Add a fixed anchor body and visible mass sphere for each case.\n- Attach each mass to its anchor with a `ChLinkTSDA` carrying a `ChVisualShapeSpring` coil.\n- Add mutable load arrows so the forcing direction is inspectable.\n- In `--no-vis`, print both positions, velocities, load vectors, norms, result/reference error, constants, and object counts.",
        "code_note": "The code makes the two load functions directly comparable and keeps the spring-damper visualization explicit.",
    }


def linear_fem_block_config() -> dict:
    diagnostics = ["factor", "tip", "source_tip", "current_norm", "source_norm", "reference", "reference_error", "load_y", "length", "nodes", "element", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/linear_fem_generic_ode2_test.py",
        "source_group": "ports",
        "domain": "linear_fem_generic_ode2_block_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 4.0, "WIDTH": 1.0, "HEIGHT": 1.0, "RIGHT_PLANE_LOAD_Y": -20000.0, "TARGET_TIP": [-0.07561723475265847, -0.42046930823607603, 0.0001934540937925318], "REFERENCE_NORM": 0.3876719712975609, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "linear GenericODE2 FEM block replay",
        "mechanism_summary": "A fixed-left 4 m C3D8-style block replay shows the right-plane load response through visible nodes, deformed centerline, edge lines, and tip sensor diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with factor, tip/source vectors, norms, load, mesh hints, node count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "GenericODE2 block deformation replay"},
        "fem_replay": {
            "element_hint": "Abaqus C3D8 block",
            "length": 4.0,
            "left_boundary": "fixed plane",
            "right_plane_load": [0, -20000.0, 0],
            "target_tip": [-0.07561723475265847, -0.42046930823607603, 0.0001934540937925318],
            "equations": ["factor=0.70+0.30*sin(2*pi*0.8*t)", "u(x)=target_tip*(x/L)^2*factor", "source_norm=||target_tip||"],
        },
        "bodies": [{"api": "ChBodyEasyBox", "role": "transparent block and fixed left clamp"}, {"api": "ChBodyEasySphere", "count": 82, "role": "81 visible nodes plus tip sensor"}],
        "visuals": [{"api": "ChVisualShapeLine", "role": "mutable centerline and four edge curves"}, {"api": "ChVisualShapeSegment", "role": "mesh and load guides"}],
        "validation": {"equations": ["current_norm=||factor*target_tip||", "reference_error=source_norm-reference"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000282",
        "name": "linear FEM GenericODE2 block",
        "metadata": metadata,
        "graph": graph,
        "code_file": "linear_fem_block_replay_curated.py",
        "weak_prompt": "Can you build a PyChrono visualization replay of a linear FEM block with a fixed left face, right-plane load, visible nodes, and no-vis tip-deflection diagnostics?",
        "precise_prompt": "Write a PyChrono linear FEM GenericODE2 block replay for a 4 m by 1 m by 1 m C3D8-style block, left face fixed, right-plane load `[0,-2e4,0]`, source tip vector `(-0.07561723475265847,-0.42046930823607603,0.0001934540937925318)`, deformation factor `0.70+0.30*sin(2*pi*0.8*t)`, 81 visible node spheres, transparent block and clamp visuals, mutable centerline and edge curves, tip sensor marker, dt=0.001, and no-vis diagnostics for factor, tip/current/source vectors, current/source/reference norms, reference error, load, length, node count, element hint, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for replaying a small linear FEM block deformation with visible mesh nodes and tip checks.",
        "nl2api_precise_user": "Give me the graph for a fixed-left 4 m C3D8-style block with right-plane load -20000 in y, target tip vector, 81 visible nodes, mutable centerline, and norm diagnostics.",
        "think_api2nl_weak": ["Read the graph as a linear block deformation replay", "Mention the fixed left face and loaded right plane", "Ask for visible nodes plus deformed center and edge curves", "Use the source tip vector as the reference shape", "Require tip norm diagnostics"],
        "think_api2nl_precise": ["Preserve block size, load vector, target tip vector, reference norm, and step", "Map the clamp/block to ChBodyEasyBox visuals", "Map visible nodes and tip sensor to ChBodyEasySphere", "Map centerline and edges to mutable ChVisualShapeLine", "Require source_norm and reference_error"],
        "think_nl2api_weak": ["Use ChSystemNSC as a replay visual host", "Create the transparent block and fixed clamp", "Create an 9-by-3-by-3 visible node grid", "Update nodes from a quadratic deflection field", "Validate with tip vector and norms"],
        "think_nl2api_precise": ["Use u(x)=target_tip*(x/L)^2*factor", "Set factor=0.70+0.30*sin(2*pi*0.8*t)", "Place the tip marker at L plus current displacement", "Compute current_norm and source_norm", "Expose load, length, nodes, element hint, and counts"],
        "think_code_weak": ["Build the visual block scene", "Generate the 81 node markers", "Update the deformed point field over time", "Update mutable centerline and edge curves", "Compute tip and norm diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact dimensions, load, target tip, reference norm, and dt", "Compute quadratic deformation from x/L", "Update every node and the tip sensor", "Compute current_norm, source_norm, and reference_error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My FEM block replay only shows a solid box and does not expose the source tip deflection or node deformation. What should I repair?",
        "think_repair": ["Keep the block replay concept", "Add visible node spheres across the block volume", "Add mutable centerline and edge curves", "Drive deformation from the source tip vector", "Print tip vector and norm diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep the transparent block and fixed left clamp, but add an explicit 9-by-3-by-3 visible node grid.\n- Update node positions with `u(x)=target_tip*(x/L)^2*factor`.\n- Add a mutable centerline, four edge curves, and a tip sensor sphere.\n- In `--no-vis`, print factor, current tip, source tip, current/source/reference norms, load, length, node count, and object counts.",
        "code_note": "The record turns the FEM result into inspectable geometry and numerical checks instead of a static box.",
    }


def system_user_functions_config() -> dict:
    diagnostics = ["case_positions", "case_extensions", "case_forces", "visible_coils", "broken", "stopped_mass_x", "result", "reference", "reference_error", "rest_length", "mass", "stiffness", "damping", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/main_system_user_functions_test.py",
        "source_group": "ports",
        "domain": "system_user_function_spring_suite",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"CASES": ["SpringDamper", "BreakSpring", "StopMass", "ReplicateSpringDamper"], "L": 1.2, "MASS": 8.0, "SPRING": 12000.0, "DAMPER": 20.0, "BREAK_TIME": 0.45, "STOP_TIME": 0.35, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "system user-function spring suite",
        "mechanism_summary": "Four user-function cases are replayed side by side: SpringDamper, BreakSpring, StopMass, and ReplicateSpringDamper, each with its own fixed support, mass sphere, callback marker, and coil spring visual.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with four case states, visible coil count, broken/stopped status, constants, reference/error, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "system-level user-function replay"},
        "cases": [
            {"name": "SpringDamper", "equation": "F=-k*q-d*qdot"},
            {"name": "BreakSpring", "equation": "F=-k*q-d*qdot before break; F=0 after break threshold"},
            {"name": "StopMass", "equation": "mass coordinate is held fixed after stop threshold"},
            {"name": "ReplicateSpringDamper", "equation": "same spring-damper law as SpringDamper"},
        ],
        "bodies": [{"api": "ChBodyEasyBox", "count": 4, "role": "fixed coordinate markers"}, {"api": "ChBodyEasySphere", "count": 8, "role": "mass bodies and callback markers"}],
        "links": [{"api": "ChLinkTSDA", "count": 4, "rest_length": 1.2, "k": 12000.0, "c": 20.0, "visual": "ChVisualShapeSpring coils"}],
        "validation": {"equations": ["extension_i=x_i-anchor_i-L", "F_i=-k*q_i-d*v_i unless broken", "result=sum(1+abs(q_i))"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000283",
        "name": "system user-function spring suite",
        "metadata": metadata,
        "graph": graph,
        "code_file": "main_system_user_functions_curated.py",
        "weak_prompt": "Can you make a PyChrono scene that shows several system-level spring user-function cases side by side, including break and stop behavior, with every spring drawn as a coil and a headless diagnostic summary?",
        "precise_prompt": "Write a PyChrono system user-function spring suite with four cases `SpringDamper`, `BreakSpring`, `StopMass`, and `ReplicateSpringDamper`, zero gravity, rest length 1.2, mass 8, spring coefficient 12000, damping 20, break threshold at 0.45 s, stop threshold at 0.35 s, a fixed coordinate marker and mass sphere per case, a callback status marker per case, four `ChLinkTSDA` spring-dampers with `ChVisualShapeSpring` coils, coordinate guides, dt=0.001, and no-vis diagnostics for case positions, extensions, velocities/forces, visible coil count, broken flag, stopped mass x, result/reference error, constants, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a four-case user-function spring suite with break, stop, and replicated spring behavior.",
        "nl2api_precise_user": "Give me the graph for four spring user-function cases using `L=1.2`, `m=8`, `k=12000`, `d=20`, break at 0.45 s, stop at 0.35 s, and one coil spring per case.",
        "think_api2nl_weak": ["Read the graph as a suite of four user-function spring cases", "Mention SpringDamper, BreakSpring, StopMass, and ReplicateSpringDamper", "Ask for separate visual rows with mass and support bodies", "Require ChVisualShapeSpring coils on all spring cases", "Use broken/stopped flags and case forces for validation"],
        "think_api2nl_precise": ["Preserve case names, L, mass, k, d, thresholds, and step", "Map supports to ChBodyEasyBox and masses to ChBodyEasySphere", "Map all four connectors to ChLinkTSDA with coils", "Compute extensions and forces per case", "Require visibleCoils, reference_error, and counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create four parallel case rows", "Add one support, mass, callback marker, and coil per row", "Implement break and stop status in the replay state", "Validate all case positions and spring forces"],
        "think_nl2api_precise": ["Use F=-k*q-d*v for active spring cases", "Set BreakSpring force to zero after the break threshold", "Hold StopMass position after the stop threshold", "Set ReplicateSpringDamper equal to the base spring-damper law", "Expose result, flags, constants, and object counts"],
        "think_code_weak": ["Build the four-row PyChrono scene", "Create visible support and mass bodies for each case", "Attach a ChVisualShapeSpring coil to each TSDA", "Update each case state and callback marker", "Compute forces, flags, and reference error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact suite constants and thresholds", "Compute per-case q, v, force, and x position", "Use real coil visuals for all four springs", "Track broken and stopped status", "Print all requested constants and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My system user-function test has the four cases, but the spring-damper rows do not show actual coils and I cannot see which case stopped or broke. What should I repair?",
        "think_repair": ["Keep the four user-function cases", "Create one visible row per case", "Add a coil spring visual for each TSDA", "Add callback/status markers", "Print positions, extensions, forces, and flags"],
        "repair_answer": "Targeted repair:\n- Add a fixed support, mass sphere, and callback marker for each of the four cases.\n- Attach each mass to its support with a `ChLinkTSDA` and a `ChVisualShapeSpring` coil.\n- Update `BreakSpring` and `StopMass` status explicitly during replay.\n- In `--no-vis`, print each case position, extension, velocity/force, visible coil count, broken/stopped state, reference error, and object counts.",
        "code_note": "The generated code makes the user-function cases visually inspectable while preserving the break/stop diagnostics.",
    }


def duffing_user_spring_config() -> dict:
    diagnostics = ["x", "q", "v", "load", "linear_force", "cubic_force", "damping_force", "internal_force", "total_force", "acceleration", "max_abs_q", "reference", "reference_error", "rest_length", "mass", "stiffness", "damping", "force", "solver", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/perf_spring_damper_user_function.py",
        "source_group": "ports",
        "domain": "duffing_user_function_spring_performance",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"L": 0.5, "MASS": 1.6, "SPRING": 4000.0, "DAMPER": 4.0, "FORCE": 80.0, "U0": 0.0, "V0": 0.0, "SOLVER": "GeneralizedAlpha", "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "Duffing user-function spring performance replay",
        "mechanism_summary": "A one-dimensional mass uses the nonlinear user spring law `0.1*k*u + k*u^3 + d*v` under a swept harmonic load, with a visible mass, coordinate guide, load arrow, and coil spring.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, velocity, swept load, force terms, reference/error, solver label, visible coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "one-dimensional Duffing spring replay"},
        "state": {
            "variables": ["u", "v"],
            "initial": [0.0, 0.0],
            "integrator": "RK4 replay",
            "equations": ["F_s=0.1*k*u+k*u^3+d*v", "F_load=80*sin(2*pi*f(t)*t)", "a=(F_load-F_s)/m"],
            "solver_label": "GeneralizedAlpha",
        },
        "bodies": [{"api": "ChBodyEasyBox", "role": "fixed coordinate marker"}, {"api": "ChBodyEasySphere", "role": "visible mass point"}],
        "links": [{"api": "ChLinkTSDA", "count": 1, "rest_length": 0.5, "visual": "ChVisualShapeSpring coil"}],
        "visuals": [{"api": "ChVisualShapeSegment", "role": "coordinate guide and swept-load arrow"}],
        "validation": {"equations": ["linear_force=0.1*k*u", "cubic_force=k*u^3", "damping_force=d*v", "reference_error=x-reference"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000284",
        "name": "Duffing user spring performance replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "duffing_user_spring_perf_curated.py",
        "weak_prompt": "Can you make a PyChrono Duffing-style user spring benchmark with a swept load, a real coil spring visual, and a no-vis breakdown of the nonlinear force terms?",
        "precise_prompt": "Write a PyChrono one-dimensional Duffing user-function spring replay with zero gravity, `L=0.5`, `m=1.6`, `k=4000`, `d=4`, load amplitude 80, initial displacement and velocity zero, solver label `GeneralizedAlpha`, nonlinear internal force `F_s=0.1*k*u + k*u^3 + d*v`, swept harmonic load, RK4 step 0.001, a fixed coordinate marker, visible mass sphere, one `ChLinkTSDA` coil spring visual, coordinate guide, load arrow, and no-vis diagnostics for x, displacement, velocity, load, linear/cubic/damping/internal/total force, acceleration, max displacement, reference/error, constants, solver label, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a Duffing user-function spring with swept forcing and explicit coil visualization.",
        "nl2api_precise_user": "Give me the graph for a 1.6 kg Duffing spring mass with `L=0.5`, `k=4000`, `d=4`, force amplitude 80, `F_s=0.1*k*u+k*u^3+d*v`, and one visible coil spring.",
        "think_api2nl_weak": ["Read the graph as a nonlinear coordinate spring benchmark", "Mention the swept external load", "Ask for a mass, fixed coordinate marker, guide, and load arrow", "Require the spring to be a coil visual", "Use force-term diagnostics for validation"],
        "think_api2nl_precise": ["Preserve L, mass, k, d, force amplitude, initial state, step, and solver label", "Map the state to u and v with RK4 replay", "Map the spring visual to ChLinkTSDA plus ChVisualShapeSpring", "Break internal force into linear, cubic, and damping terms", "Require reference_error, visibleCoils, and counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create one fixed coordinate marker and one mass body", "Attach a single visible coil spring", "Drive the coordinate by the Duffing force balance", "Validate with load and nonlinear force terms"],
        "think_nl2api_precise": ["Compute F_s=0.1*k*u+k*u^3+d*v", "Compute a=(F_load-F_s)/m", "Use a swept harmonic load with amplitude 80", "Set x=L+u for the visible mass", "Expose solver label, reference error, and object counts"],
        "think_code_weak": ["Build the single-mass PyChrono scene", "Implement the Duffing force law and swept load", "Integrate the coordinate state with RK4", "Render the spring as a ChVisualShapeSpring coil", "Draw the load arrow and print force diagnostics"],
        "think_code_precise": ["Use exact mass, rest length, k, d, load amplitude, initial state, and dt", "Compute linear, cubic, damping, internal, and total forces", "Update the mass body and load arrow every step", "Track max displacement and reference error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My Duffing spring benchmark draws only a guide line, so the spring is not visible and the output does not separate cubic damping and load terms. How should I repair it?",
        "think_repair": ["Keep the one-dimensional Duffing coordinate", "Add a fixed marker and visible mass sphere", "Render the spring with ChVisualShapeSpring", "Draw the swept load as an arrow", "Print linear, cubic, damping, load, and total-force terms"],
        "repair_answer": "Targeted repair:\n- Keep the nonlinear force law `0.1*k*u + k*u^3 + d*v`.\n- Add a `ChLinkTSDA` with `ChVisualShapeSpring` between the fixed coordinate marker and the mass; do not use a plain rod as the spring.\n- Add a mutable load arrow for the swept harmonic force.\n- In `--no-vis`, print displacement, velocity, load, linear/cubic/damping/internal/total force, acceleration, reference error, solver label, visible coil count, and object counts.",
        "code_note": "The code exposes the nonlinear force decomposition while giving the spring an actual coil visual.",
    }


def main() -> int:
    configs = [load_user_function_config(), linear_fem_block_config(), system_user_functions_config(), duffing_user_spring_config()]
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
