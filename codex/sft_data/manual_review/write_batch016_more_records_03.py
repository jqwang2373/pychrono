#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_016_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000313",
    "pychrono_manual_gold_v2_000314",
    "pychrono_manual_gold_v2_000315",
    "pychrono_manual_gold_v2_000316",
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


def oscillator_config() -> dict:
    diagnostics = ["u", "exact", "error", "length", "rest_length", "spring_force", "load", "k", "c", "mass", "damping_ratio", "omega0", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_damper_tutorial_new.py",
        "source_group": "ports",
        "domain": "forced_tsda_tutorial_oscillator",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 8.0, "INITIAL_DISPLACEMENT": -0.08, "INITIAL_VELOCITY": 1.0, "FORCE": 80.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "forced TSDA tutorial oscillator",
        "mechanism_summary": "A one-dimensional mass slides on a prismatic guide, connected to ground by a coil-rendered TSDA and driven by a constant x-force, with an analytic damped-oscillator reference check.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, exact solution, error, spring length/force, load, k/c/m, damping ratio, natural frequency, coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "1D forced spring-damper oscillator"},
        "bodies": [
            {"api": "ChBody", "name": "fixed_ground", "fixed": True},
            {"api": "ChBodyEasySphere", "name": "mass", "mass": 1.6, "initial_position": [0.42, 0, 0], "initial_velocity": [1.0, 0, 0], "visual": "blue sphere"},
            {"api": "ChBodyEasySphere", "name": "anchor_marker", "fixed": True, "visual": "dark sphere"},
            {"api": "ChBodyEasyBox", "name": "guide_rail_and_load_cue", "visual": "rail plus force cue"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "between": ["mass", "ground"], "axis": "x"},
            {"api": "ChLinkTSDA", "between": ["mass", "ground"], "rest_length": 0.5, "k": 4000, "c": 8, "visual": "ChVisualShapeSpring coil"},
        ],
        "loads": [{"api": "ChForce", "body": "mass", "force": [80, 0, 0]}],
        "validation": {"diagnostics": diagnostics, "equations": ["u=x-L", "omega0=sqrt(k/m)", "zeta=c/(2*sqrt(k*m))", "u_exact=e^(-omega0*zeta*t)*(c1*cos(omega*t)+c2*sin(omega*t))+F/k"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000313",
        "name": "forced TSDA tutorial oscillator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "tsda_tutorial_forced_oscillator_curated.py",
        "weak_prompt": "Can you make a small PyChrono spring-damper tutorial where a mass slides on x, the spring is drawn as a real coil, and the no-vis output compares against the analytic oscillator solution?",
        "precise_prompt": "Write a PyChrono forced TSDA oscillator with zero gravity, a 1.6 kg visible sphere constrained by an x-axis prismatic joint, rest length 0.5 m, initial displacement -0.08 m, initial velocity 1.0 m/s, `ChLinkTSDA` stiffness 4000 N/m, damping 8 Ns/m, a constant +80 N x-force, an anchor marker and guide rail, the spring rendered with `ChVisualShapeSpring`, dt=0.001, and `--no-vis` diagnostics for displacement, exact damped-oscillator displacement, error, current length, rest length, spring force, applied load, k, c, mass, damping ratio, natural frequency, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a one-dimensional forced mass-spring-damper with a visible coil spring and analytic check.",
        "nl2api_precise_user": "Give me the API graph for a 1.6 kg prismatic mass, k=4000, c=8, rest length 0.5, initial u=-0.08, v=1, and a +80 N load.",
        "think_api2nl_weak": ["Read the graph as a one-degree-of-freedom TSDA tutorial", "Mention the prismatic guide and visible mass", "Require the TSDA to render as ChVisualShapeSpring", "Use u=x-L and spring_force as validation outputs", "Ask for an analytic damped-oscillator reference"],
        "think_api2nl_precise": ["Preserve mass, rest length, initial displacement, initial velocity, force, stiffness, damping, and step", "Map the moving body to ChBodyEasySphere", "Map the x guide to ChLinkLockPrismatic", "Map the spring-damper to ChLinkTSDA plus ChVisualShapeSpring", "Require omega0, damping ratio, exact solution, and error diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground and a visible moving mass", "Constrain the mass with ChLinkLockPrismatic along x", "Connect mass to ground with ChLinkTSDA and a coil visual", "Validate displacement, exact reference, spring force, and object counts"],
        "think_nl2api_precise": ["Set u0=-0.08 so x0=L+u0=0.42", "Set omega0=sqrt(k/m) and zeta=c/(2*sqrt(k*m))", "Apply ChForce with constant Fx=80", "Use u_exact for the analytic regression", "Expose visible_coils=1 plus bodies and links"],
        "think_code_weak": ["Build the visible anchor, mass, rail, and load cue", "Add an x-axis prismatic joint for one-dimensional motion", "Add the TSDA with k, c, rest length, and a coil visual", "Apply the constant x-force to the mass", "Compute exact damped forced-oscillator displacement", "Print displacement, error, spring force, and coil count"],
        "think_code_precise": ["Use exact mass, k, c, L, u0, v0, force, and dt", "Compute omega0=sqrt(k/m), zeta=c/(2*sqrt(k*m)), and static displacement F/k", "Compare numerical u=x-L against the closed-form solution", "Report spring length and GetForce output", "Keep the spring visualization as ChVisualShapeSpring", "Keep argparse --no-vis runnable"],
        "repair_user": "My TSDA oscillator runs, but the spring is drawn like a plain line and I cannot tell whether the numeric motion matches the tutorial equation. How should I repair it?",
        "think_repair": ["Keep the mass, prismatic guide, TSDA, and constant load", "Replace the line spring visual with ChVisualShapeSpring", "Compute the analytic damped forced response", "Print displacement, exact value, error, length, and spring force", "Report visible_coils, bodies, and links"],
        "repair_answer": "Targeted repair:\n- Keep the one-dimensional prismatic mass and the `ChLinkTSDA` connector.\n- Add `ChVisualShapeSpring` directly to the TSDA so it renders as a coil.\n- Add a visible anchor marker and rail so the oscillator is inspectable.\n- Compute `omega0=sqrt(k/m)`, `zeta=c/(2*sqrt(k*m))`, and the closed-form forced damped displacement.\n- In `--no-vis`, print `u=x-L`, exact displacement, error, spring length, spring force, load, k/c/m, damping ratio, natural frequency, coil count, bodies, and links.",
        "code_note": "The record combines a minimal visible PyChrono TSDA setup with a numerical-vs-analytic regression check.",
    }


def grid_config() -> dict:
    diagnostics = ["center", "avg_free_z", "min_free_z", "max_free_speed", "nodes", "fixed_nodes", "free_nodes", "springs", "horizontal", "vertical", "diagonal", "k", "c", "rest", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_damper_masspoint_grid.py",
        "source_group": "ports",
        "domain": "spring_mass_grid_6x4",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"NODES_X": 6, "NODES_Y": 4, "REST": 1.0, "MASS": 0.5, "STIFFNESS": 1000.0, "DAMPING": 5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "6 by 4 spring-mass grid",
        "mechanism_summary": "A 6 by 4 grid of visible mass nodes has fixed left/right columns and horizontal, vertical, and diagonal TSDA coil springs, sagging under z-gravity with center and free-node diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with center position, free-node z statistics, speed, node counts, horizontal/vertical/diagonal spring counts, k/c/rest, coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81], "role": "spring-mass lattice"},
        "bodies": [{"api": "ChBodyEasySphere", "name": "grid_nodes", "count": 24, "mass": 0.5, "fixed": "left and right columns", "visual": "spheres"}, {"api": "ChBodyEasyBox", "name": "support_rail", "fixed": True, "visual": "thin rail"}],
        "links": [
            {"api": "ChLinkTSDA", "name": "horizontal_springs", "count": 20, "rest_length": 1.0, "k": 1000, "c": 5, "visual": "coil"},
            {"api": "ChLinkTSDA", "name": "vertical_springs", "count": 18, "rest_length": 1.0, "k": 1000, "c": 5, "visual": "coil"},
            {"api": "ChLinkTSDA", "name": "diagonal_springs", "count": 30, "rest_length": "sqrt(2)", "k": 1000, "c": 5, "visual": "coil"},
        ],
        "validation": {"diagnostics": diagnostics, "equations": ["springs=4*(6-1)+(4-1)*6+2*(4-1)*(6-1)=68", "avg_free_z=sum(z_free)/16", "min_free_z=min(z_free)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000314",
        "name": "6 by 4 spring-mass grid",
        "metadata": metadata,
        "graph": graph,
        "code_file": "spring_mass_grid_6x4_curated.py",
        "weak_prompt": "Can you make a PyChrono spring-mass sheet with fixed side columns, diagonal bracing springs, and a no-vis report that shows how the middle sags?",
        "precise_prompt": "Write a PyChrono 6 by 4 spring-mass grid with z-gravity -9.81, 24 visible `ChBodyEasySphere` nodes, mass 0.5 per node, left and right columns fixed, spacing/rest length 1 m, horizontal springs between adjacent columns, vertical springs between adjacent rows, both diagonal spring families with rest length `sqrt(2)`, all springs as `ChLinkTSDA` with k=1000 and c=5, every spring rendered as a `ChVisualShapeSpring` coil, dt=0.001, and `--no-vis` diagnostics for center-node position, average/min free-node z, max free-node speed, node/fixed/free counts, horizontal/vertical/diagonal spring counts, k, c, rest, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a fixed-edge spring-mass grid with diagonal coil springs.",
        "nl2api_precise_user": "Give me the API graph for a 6x4 node grid with 68 TSDA coil springs, fixed side columns, k=1000, c=5, and z-gravity.",
        "think_api2nl_weak": ["Read the graph as a deforming spring-mass lattice", "Mention fixed left/right columns and gravity sag", "Call out horizontal, vertical, and both diagonal spring families", "Require coil visuals for all TSDAs", "Use center position and free-node z statistics for validation"],
        "think_api2nl_precise": ["Preserve the 6 by 4 node count, 1 m spacing, mass, k, c, and gravity", "Map each node to ChBodyEasySphere", "Map every connector to ChLinkTSDA with ChVisualShapeSpring", "Compute 20 horizontal, 18 vertical, and 30 diagonal springs", "Require visible_coils=68 and body/link counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity in negative z", "Create 24 visible node bodies and fix both side columns", "Add horizontal and vertical TSDA coil springs at rest length 1", "Add two diagonal TSDA families at rest length sqrt(2)", "Validate center, avg/min free z, speed, counts, and coil total"],
        "think_nl2api_precise": ["Set fixed_nodes=2*4=8 and free_nodes=16", "Set horizontal=4*(6-1)=20", "Set vertical=(4-1)*6=18", "Set diagonal=2*(4-1)*(6-1)=30", "Expose springs=68, visible_coils=68, bodies, and links"],
        "think_code_weak": ["Build the node grid as visible sphere bodies", "Fix the two side columns and leave interior nodes dynamic", "Add TSDA springs for horizontal, vertical, and diagonal topology", "Render every spring with ChVisualShapeSpring, not rods", "Advance under z-gravity and collect free-node statistics", "Print center position, sag metrics, spring counts, and coil count"],
        "think_code_precise": ["Use exact 6x4 dimensions, mass, rest length, k, c, gravity, and dt", "Index nodes as row*NODES_X+col", "Use rest=sqrt(2) for diagonal connectors", "Compute avg_free_z, min_free_z, and max free-node speed", "Report horizontal/vertical/diagonal counts and visible_coils=68", "Keep --no-vis validation fast"],
        "repair_user": "My spring grid has the masses, but many connectors are just straight lines and I do not know whether the diagonal bracing is complete. What should I repair?",
        "think_repair": ["Keep the 6x4 mass grid and fixed side columns", "Use ChLinkTSDA for horizontal, vertical, and diagonal connectors", "Attach ChVisualShapeSpring to every TSDA", "Count the three spring families explicitly", "Print center sag, free-node z statistics, and visible coil count"],
        "repair_answer": "Targeted repair:\n- Add all three connector families: 20 horizontal, 18 vertical, and 30 diagonal `ChLinkTSDA` springs.\n- Attach `ChVisualShapeSpring` to every spring so the grid is not visualized as rods.\n- Keep left and right columns fixed and all interior nodes dynamic.\n- In `--no-vis`, print center-node position, average/min free-node z, max free-node speed, node counts, spring-family counts, k/c/rest, visible coil count, bodies, and links.",
        "code_note": "The example makes the grid topology inspectable: every physical node is visible and every spring-damper is a coil.",
    }


def sparse_lattice_config() -> dict:
    diagnostics = ["tip", "center", "center_y", "avg_y_shift", "max_free_speed", "rows", "cols", "markers", "fixed_markers", "loaded_markers", "springs", "horizontal", "vertical", "diagonal", "load_y", "k", "c", "guide_links", "visible_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/sparse_matrix_spring_damper_test.py",
        "source_group": "ports",
        "domain": "sparse_spring_damper_lattice",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChLinkLockPrismatic", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"N_COLS": 72, "N_ROWS": 6, "MASS": 10.0, "STIFFNESS": 4000.0, "DAMPING": 10.0, "LOAD_Y": -0.025, "REST": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "sparse spring-damper lattice",
        "mechanism_summary": "A 72 by 6 marker lattice is loaded by small y-forces, constrained near the fixed edge with a prismatic guide, and connected by 1141 coil-rendered TSDA springs for sparse-system stress testing.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip/center positions, y-shift, speed, lattice dimensions, marker/load counts, spring-family counts, load/k/c, guide link count, coil count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "large sparse spring lattice"},
        "bodies": [{"api": "ChBodyEasySphere", "name": "markers", "count": 432, "fixed": "first column", "mass": 10.0, "visual": "green/free and dark/fixed spheres"}, {"api": "ChBodyEasyBox", "name": "coordinate_guide_rail", "fixed": True, "visual": "gray rail"}],
        "links": [
            {"api": "ChLinkTSDA", "name": "horizontal_springs", "count": 426, "rest_length": 1.0, "k": 4000, "c": 10, "visual": "coil"},
            {"api": "ChLinkTSDA", "name": "vertical_springs", "count": 360, "rest_length": 1.0, "k": 4000, "c": 10, "visual": "coil"},
            {"api": "ChLinkTSDA", "name": "diagonal_springs", "count": 355, "rest_length": "sqrt(2)", "k": 4000, "c": 10, "visual": "coil"},
            {"api": "ChLinkLockPrismatic", "name": "coordinate_guide", "role": "y-coordinate constraint near fixed edge"},
        ],
        "loads": [{"api": "ChForce", "count": 426, "force": [0, -0.025, 0]}],
        "validation": {"diagnostics": diagnostics, "equations": ["markers=72*6", "springs=426+360+355=1141", "loaded_markers=(72-1)*6", "avg_y_shift=mean(y_i-y_i0)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000315",
        "name": "sparse spring-damper lattice",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sparse_spring_lattice_curated.py",
        "weak_prompt": "Can you make a large PyChrono spring lattice that stresses the sparse system assembly, but still draws every connector as a coil and prints enough counts to catch missing links?",
        "precise_prompt": "Write a PyChrono sparse spring-damper lattice with 72 columns and 6 rows, 432 visible marker spheres, the first column fixed, 426 loaded free markers with constant y-load -0.025, zero gravity, 426 horizontal TSDA springs, 360 vertical TSDA springs, 355 diagonal TSDA springs, k=4000, c=10, rest length 1 for horizontal/vertical and `sqrt(2)` for diagonals, one `ChLinkLockPrismatic` guide near the fixed edge, every TSDA rendered with `ChVisualShapeSpring`, dt=0.001, and `--no-vis` diagnostics for tip and center positions, center_y, average y-shift, max free speed, rows, columns, marker/fixed/loaded counts, spring-family counts, load_y, k, c, guide-link count, visible coil count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a large sparse spring-damper lattice with all connectors visible as coils.",
        "nl2api_precise_user": "Give me the API graph for a 72x6 marker lattice with 1141 TSDA coil springs, 426 small y-loads, and one prismatic guide constraint.",
        "think_api2nl_weak": ["Read the graph as a sparse-system spring benchmark", "Mention the 72 by 6 lattice and fixed first column", "Call out horizontal, vertical, and diagonal spring families", "Require coil visuals for all TSDA links", "Ask for counts and y-shift diagnostics"],
        "think_api2nl_precise": ["Preserve 432 markers, 426 loads, 1141 springs, k, c, load_y, and rest lengths", "Map markers to ChBodyEasySphere", "Map the guide to ChLinkLockPrismatic plus a visible rail", "Map each connector to ChLinkTSDA with ChVisualShapeSpring", "Require tip, center, avg_y_shift, max speed, and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a 72x6 marker grid and fix the first column", "Apply a small negative-y ChForce to every free marker", "Add TSDA coil springs for horizontal, vertical, and diagonal topology", "Add one prismatic guide and validate link/load counts"],
        "think_nl2api_precise": ["Set markers=72*6=432", "Set loaded_markers=(72-1)*6=426", "Set horizontal=426, vertical=360, diagonal=355", "Set springs=1141 and links=1142 with the guide", "Expose visible_coils=1141, body count, and tip/center metrics"],
        "think_code_weak": ["Build the large marker lattice as visible spheres", "Fix the first column and load all other markers in y", "Create the three spring families with TSDA links and coil visuals", "Add a prismatic guide near the fixed edge", "Advance a short run and compute tip, center, y-shift, and speed", "Print topology counts so missing connectors are obvious"],
        "think_code_precise": ["Use exact rows, columns, mass, load_y, k, c, rest length, and dt", "Index markers with row*N_COLS+col", "Add 426 horizontal, 360 vertical, and 355 diagonal springs", "Attach ChVisualShapeSpring to each TSDA", "Report loaded markers, guide links, visible coils, bodies, and links", "Keep 0.2 s no-vis validation under the timeout"],
        "repair_user": "My sparse spring lattice runs slowly and I cannot tell if all 1141 connectors are present or if they are just line segments. What should I repair?",
        "think_repair": ["Keep the 72x6 lattice and small y-loads", "Count horizontal, vertical, and diagonal spring families", "Attach ChVisualShapeSpring to every TSDA", "Add the prismatic guide and visible rail", "Print topology counts, y-shift, speed, coil count, bodies, and links"],
        "repair_answer": "Targeted repair:\n- Build all 432 marker bodies and fix the first column.\n- Apply the -0.025 y-load to all 426 free markers.\n- Add the complete TSDA topology: 426 horizontal, 360 vertical, and 355 diagonal springs.\n- Attach `ChVisualShapeSpring` to every TSDA so the connectors are coils.\n- Keep the prismatic guide near the fixed edge and print tip/center positions, average y-shift, max free speed, spring-family counts, `visible_coils=1141`, body count, and link count.",
        "code_note": "This record is intentionally topology-heavy: the no-vis output proves the large lattice was built rather than replaced by a small template.",
    }


def hydraulic_config() -> dict:
    diagnostics = ["angle_z", "distance", "target", "target_error", "connector_force", "user_force", "pressures", "pressure_delta", "pressure_rates", "valves", "system_pressure", "piston_area", "damping", "visible_coils", "gauge_segments", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/hydraulics_user_function.py",
        "source_group": "ports",
        "domain": "hydraulic_user_function_actuator",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkTSDA", "ChVisualShapeSpring", "ForceFunctor", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 1.0, "MASS_ARM": 120.0, "GRAVITY": 9.81, "ACTUATOR_L0": 0.3535533905932738, "PISTON_AREA": 0.01, "OIL_BULK_MODULUS": 100000000000.0, "NOMINAL_FLOW": 2.0e-5, "SYSTEM_PRESSURE": 20000000.0, "INITIAL_PRESSURE": 2000000.0, "DAMPING_HA": 200000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "hydraulic user-function actuator arm",
        "mechanism_summary": "A rigid arm pivots on a revolute hinge and is driven by a TSDA connector whose force functor integrates two hydraulic chamber pressures, with coil actuator visualization and pressure/force gauge segments.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with arm angle, actuator distance/target/error, connector/user force, chamber pressures/rates, valve commands, pressure constants, coil count, gauge count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "hydraulic actuator arm"},
        "bodies": [
            {"api": "ChBody", "name": "ground", "fixed": True, "visual": "floor, hinge marker, ground mount"},
            {"api": "ChBodyEasyBox", "name": "rigid_arm", "mass": 120.0, "size": [1.0, 0.1, 0.1], "visual": "arm with hinge and mount markers"},
            {"api": "ChVisualShapeSegment", "name": "pressure_and_force_gauges", "count": 3, "visual": "mutable bars"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["arm", "ground"], "frame": "hinge at origin"},
            {"api": "ChLinkTSDA", "between": ["arm_mount", "ground_mount"], "rest_length": 0.3535533905932738, "force_functor": "hydraulic chamber pressure ODE", "visual": "ChVisualShapeSpring coil"},
        ],
        "hydraulics": {"areas": [0.01, 0.01], "initial_pressures": [2.0e6, 2.0e6], "system_pressure": 2.0e7, "tank_pressure": 0.0, "bulk_modulus": 1.0e11, "nominal_flow": 2.0e-5, "damping": 2.0e5},
        "validation": {"diagnostics": diagnostics, "equations": ["target=(clamp(1-cos(pi*t),0.5,1.5)-0.5)*0.1+L0", "F=-p0*A0+p1*A1+v*d", "dp/dt=K/V*(flow +/- A*v)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000316",
        "name": "hydraulic user-function actuator arm",
        "metadata": metadata,
        "graph": graph,
        "code_file": "hydraulic_user_function_arm_curated.py",
        "weak_prompt": "Can you make a PyChrono hydraulic actuator example where a hinged arm is driven by a pressure-based user force, with a coil actuator and headless pressure diagnostics?",
        "precise_prompt": "Write a PyChrono hydraulic user-function actuator with gravity [0,-9.81,0], a 1 m by 0.1 m by 0.1 m visible arm of mass 120 kg, a ground hinge at the origin, a revolute joint, a `ChLinkTSDA` from arm local mount (-0.25,0,0) to ground mount (0,-0.25,0), rest length `sqrt(2*(0.25)**2)`, zero linear k/c on the connector, a `ForceFunctor` that integrates two chamber pressures with piston areas 0.01, hose volumes 1, bulk modulus 1e11, nominal flow 2e-5, system pressure 2e7, tank pressure 0, initial pressure 2e6, hydraulic damping 2e5, target length `(clamp(1-cos(pi*t),0.5,1.5)-0.5)*0.1+L0`, a `ChVisualShapeSpring` coil on the actuator, three pressure/force gauge segments, dt=0.001, and `--no-vis` diagnostics for arm angle, actuator distance, target, target error, connector force, user-force sign, chamber pressures, pressure delta, pressure rates, valve commands, pressure constants, piston area, damping, visible coil count, gauge segment count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a hinged arm driven by a hydraulic pressure user-function actuator.",
        "nl2api_precise_user": "Give me the API graph for a revolute arm with a TSDA actuator whose ForceFunctor integrates two hydraulic chamber pressures and prints valve/pressure diagnostics.",
        "think_api2nl_weak": ["Read the graph as a hydraulic actuator, not a simple linear spring", "Mention the hinged arm, TSDA connector, and pressure ForceFunctor", "Require the actuator to be drawn as a coil spring", "Ask for pressure gauges and headless chamber diagnostics", "Use target_error and pressure_delta as validation signals"],
        "think_api2nl_precise": ["Preserve arm geometry, mass, hinge, mount points, L0, pressure constants, and damping", "Map the hinge to ChLinkLockRevolute", "Map the actuator to ChLinkTSDA with a registered ForceFunctor", "Map gauges to mutable ChVisualShapeSegment bars", "Require distance, target, force, pressure, valve, coil, and object diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity in negative y", "Create fixed ground and a visible rigid arm", "Attach the arm to ground with a revolute joint", "Attach a TSDA actuator and register a hydraulic ForceFunctor", "Validate actuator length, target, pressure states, valves, and coil/gauge counts"],
        "think_nl2api_precise": ["Set L0=sqrt(2*(0.25)^2)", "Set valve command proportional to target-length minus actual length", "Integrate dp0/dt and dp1/dt from bulk modulus, volumes, flows, and actuator velocity", "Set F=-p0*A0+p1*A1+v*d", "Expose connector_force, user_force, pressure_delta, visible_coils, and gauge_segments"],
        "think_code_weak": ["Build the visible ground, hinge, arm, and actuator mount markers", "Create a revolute joint at the arm hinge", "Create a TSDA connector with zero linear k/c and register the hydraulic functor", "Render the actuator with ChVisualShapeSpring and add pressure gauge segments", "Integrate pressure states inside the force functor", "Print actuator, pressure, valve, and object diagnostics"],
        "think_code_precise": ["Use exact arm dimensions, mass, mount points, pressure constants, damping, and dt", "Compute target length from the clamped cosine command", "Advance pressure with small internal substeps inside the ForceFunctor", "Return the Chrono TSDA force sign while reporting the user-force sign", "Report target_error, pressure rates, valve commands, coil count, and gauge count", "Keep argparse --no-vis runnable"],
        "repair_user": "My hydraulic arm example currently behaves like a plain spring and the visualization hides the actuator state. How should I repair it?",
        "think_repair": ["Keep the revolute arm and actuator mount geometry", "Replace the plain spring law with a registered ForceFunctor", "Integrate two chamber pressures and valve commands", "Render the actuator as a ChVisualShapeSpring coil", "Print distance, target, force, pressures, rates, valves, gauges, bodies, and links"],
        "repair_answer": "Targeted repair:\n- Keep the rigid arm, ground body, and revolute hinge.\n- Use a `ChLinkTSDA` between the arm mount and ground mount, but set its linear k/c to zero and register a hydraulic `ForceFunctor`.\n- In the functor, update chamber pressures with the bulk-modulus flow equations and compute `F=-p0*A0+p1*A1+v*d`.\n- Render the actuator with `ChVisualShapeSpring` and add separate pressure/force gauge segments.\n- In `--no-vis`, print arm angle, actuator distance, target, target error, connector force, user-force sign, pressures, pressure delta, pressure rates, valve commands, pressure constants, visible coil count, gauge segments, bodies, and links.",
        "code_note": "The example teaches how to wrap a stateful hydraulic pressure law inside a PyChrono TSDA force functor while preserving actuator visualization.",
    }


def main() -> int:
    configs = [oscillator_config(), grid_config(), sparse_lattice_config(), hydraulic_config()]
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
