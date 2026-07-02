#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_007_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def code_answer(code_file: str, variant: str) -> str:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return f"```python\n{variant_code(code, variant)}```"


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def coordinate_spring_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000137"
    diagnostics = [
        "u",
        "v",
        "exact_u",
        "exact_v",
        "u_error",
        "v_error",
        "max_abs_u_error",
        "spring_length",
        "spring_velocity",
        "spring_force",
        "analytic_force",
        "max_force_delta",
        "static_u",
        "zeta",
        "omega_d",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_damper_tutorial.py",
        "source_group": "ports",
        "domain": "coordinate_spring_damper_tutorial",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 8.0, "INITIAL_DISPLACEMENT": -0.08, "INITIAL_VELOCITY": 1.0, "FORCE_X": 80.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "coordinate spring-damper tutorial mass",
        "mechanism_summary": "A 1.6 kg sphere is constrained to x motion, connected to ground by a coil-rendered ChLinkTSDA, pulled by a constant 80 N load, and checked against the underdamped forced oscillator solution.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact oscillator, spring force, and constraint diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.6, "initial_position": [0.42, 0, 0], "initial_velocity": [1.0, 0, 0], "visual": "blue sphere"},
            {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "visual": "black marker"},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray x rail"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "axis": "x", "between": ["mass", "ground"]},
            {"api": "ChLinkTSDA", "between": ["mass", "ground"], "rest_length": 0.5, "k": 4000.0, "c": 8.0, "visual": "coil"},
        ],
        "loads": [{"api": "ChForce", "body": "mass", "F_x": 80.0}],
        "validation": {"equations": ["m*u_ddot+c*u_dot+k*u=F", "u_static=F/k", "F_s=-k(L-L0)-c*dL/dt"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a small PyChrono spring-damper tutorial where a mass only moves along x, gets a constant pull, and prints an analytic oscillator check?"
    precise_prompt = "Write a PyChrono coordinate spring-damper demo with zero gravity, a 1.6 kg visible sphere at x=0.42, initial vx=1.0, a prismatic x guide, a ChLinkTSDA to ground with rest length 0.5, k=4000 N/m, c=8 Ns/m, a coil spring visual, a constant +80 N x force, dt=0.001, and no-vis diagnostics for u, v, exact_u, exact_v, errors, max displacement error, spring length/velocity/force, analytic force, max force delta, static_u=F/k, damping ratio, damped frequency, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this coordinate spring graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a one-coordinate forced oscillator", "Use ChLinkLockPrismatic to keep the sphere on x", "Use ChLinkTSDA with ChVisualShapeSpring for the physical spring", "Use ChForce for the constant 80 N pull", "Ask for the underdamped solution and spring-force residual as diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this coordinate spring graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass, rest length, initial displacement, initial velocity, stiffness, damping, load, and step", "Map the coordinate constraint to ChLinkLockPrismatic", "Map the oscillator force to ChForce.SetF_x", "Map the spring to ChLinkTSDA and a coil visual", "Require m*u_ddot+c*u_dot+k*u=F validation") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a guided spring-damper mass with a constant horizontal force.", think("Use ChSystemNSC with zero gravity", "Use a visible sphere for the guided mass", "Use ChLinkLockPrismatic for the x-only degree of freedom", "Use ChLinkTSDA with a coil visual for the spring-damper", "Validate with static_u=F/k and the forced oscillator equation") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 1.6 kg x-guided mass with u0=-0.08, v0=1, L0=0.5, k=4000, c=8, and Fx=80.", think("Convert x=L0+u0 to the initial body position", "Map v0 to SetPosDt on the mass", "Use ChLinkLockPrismatic with the joint axis along x", "Use ChLinkTSDA coefficient setters for L0, k, and c", "Map the diagnostics to exact_u, exact_v, force residual, and object counts") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose the source-style constants: m=1.6, L0=0.5, k=4000, c=8, u0=-0.08, v0=1, Fx=80", "Create zero-gravity ChSystemNSC with a visible sphere, anchor, and rail", "Constrain the sphere with ChLinkLockPrismatic", "Connect the sphere to ground using a coil-rendered ChLinkTSDA", "Apply the load with ChForce", "Use the underdamped forced-oscillator solution for exact_u and exact_v", "Print displacement, force residual, oscillator errors, and counts") + "\n\n" + code_answer("coordinate_spring_damper_tutorial_curated.py", "weak") + "\n\nThe no-vis path compares Chrono integration with the closed-form forced oscillator and checks that the TSDA force matches `-k(L-L0)-c*dL/dt`.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use the exact constants and timestep requested", "Create the guide frame so only x motion is allowed", "Use a real ChForce instead of prescribing displacement", "Render the spring as a ChVisualShapeSpring coil", "Compute zeta and omega_d for the underdamped exact solution", "Track maximum displacement error and spring force residual", "Keep argparse with --no-vis, --duration, and --step") + "\n\n" + code_answer("coordinate_spring_damper_tutorial_curated.py", "precise") + "\n\nThis is a compact one-degree-of-freedom benchmark with both physical spring force and analytic validation.", metadata),
        record(prefix, 7, "repair", "mixed", "My spring-damper tutorial moves a sphere by manually setting x(t), and the spring is just a line. What should I repair?", think("Keep the intended model as a one-coordinate forced oscillator", "Replace prescribed motion with ChLinkLockPrismatic plus ChForce", "Use ChLinkTSDA for the spring-damper law", "Render the spring with ChVisualShapeSpring, not a rod", "Validate with m*u_ddot+c*u_dot+k*u=F and force_delta") + "\n\nTargeted repair:\n- Let Chrono integrate the mass; do not overwrite its position each frame.\n- Add a `ChLinkLockPrismatic` to constrain the sphere to the x axis.\n- Add a `ChLinkTSDA` with rest length, stiffness, damping, and a `ChVisualShapeSpring` coil.\n- Apply the constant load with `ChForce.SetF_x(ChFunctionConst(80))`.\n- Add `--no-vis` diagnostics for exact oscillator error and `spring_force - (-k(L-L0)-c*dL/dt)`.", metadata),
    ]


def user_grid_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000138"
    diagnostics = ["points", "springs", "free_points", "fixed_points", "static_iterations", "residual", "tip", "tip_y_error", "tip_dx", "tip_dy", "max_abs_y_displacement", "max_spring_stretch", "k", "load_y", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_damper_mass_user_function.py",
        "source_group": "ports",
        "domain": "user_function_spring_grid",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeBox"],
        "constants": {"N_COLS": 24, "N_ROWS": 3, "MASS": 10.0, "STIFFNESS": 4000.0, "LOAD_Y": -0.025, "REFERENCE_TIP_Y": -0.44056224799446486},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "24 by 3 user-force spring grid",
        "mechanism_summary": "A 24 by 3 point grid with a fixed left edge is solved for static equilibrium under a small vertical load using distance-spring residuals, then rendered in PyChrono with visible nodes and coil TSDA links.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with static residual, tip displacement, spring stretch, and visualization object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "grid": {"columns": 24, "rows": 3, "fixed_left_edge": True, "nodes": {"api": "ChBodyEasySphere", "mass": 10.0, "visual": "fixed black nodes and displaced colored nodes"}},
        "edges": {"pattern": "horizontal, vertical, and lower-left to upper-right diagonal springs", "rest_lengths": [1.0, "sqrt(2)"], "k": 4000.0, "visual_api": "ChLinkTSDA + ChVisualShapeSpring"},
        "static_solver": {"force_law": "F=k*(|pb-pa|-L0)*direction", "load_y_per_free_point": -0.025, "fixed_points": 3},
        "validation": {"equations": ["F=k*(L-L0)*n", "||residual||_inf < tolerance", "tip_y_error=tip_y-reference_tip_y"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono spring-grid demo with many visible nodes and coil springs, where the left edge is clamped and the final deflection is checked numerically?"
    precise_prompt = "Write a PyChrono static spring-grid visualization with 24 columns and 3 rows of visible sphere nodes, the left column fixed, horizontal/vertical/diagonal distance springs with k=4000 N/m and rest lengths 1 or sqrt(2), a small load_y=-0.025 on each free node in the equilibrium residual, coil ChLinkTSDA visuals for every spring, rail and clamp visuals, and no-vis diagnostics for point count, spring count, free/fixed counts, Newton iterations, residual, tip position, tip_y_error against -0.44056224799446486, tip dx/dy, max y displacement, max spring stretch, k, load_y, bodies, and links."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this spring-grid graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a clamped spring lattice with a custom distance force law", "Use sphere bodies for nodes and ChLinkTSDA links for visible springs", "Keep the left column fixed", "Solve static equilibrium from F=k*(L-L0)*n under small downward loads", "Ask for residual, tip displacement, stretch, and object counts") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this spring-grid graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve the 24 by 3 grid, fixed left edge, k=4000, load_y=-0.025, and reference tip y", "Preserve the horizontal, vertical, and diagonal spring connectivity", "Render nodes as visible spheres and springs as coils", "Use the static residual equation for the custom force-law part", "Require Newton residual and max stretch diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a clamped spring grid with visible coil springs and a static deflection check.", think("Use ChSystemNSC with no gravity for the visualization system", "Use ChBodyEasySphere for every grid node", "Use fixed bodies for the left edge", "Use ChLinkTSDA plus ChVisualShapeSpring for the spring network", "Attach validation to the external static residual, tip error, and stretch metrics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 24x3 spring lattice with left-edge clamps, k=4000, load_y=-0.025, and horizontal/vertical/diagonal distance springs.", think("Map 72 nodes to ChBodyEasySphere", "Map the fixed left column to SetFixed(True)", "Map the three edge families to ChLinkTSDA visuals with L0=1 or sqrt(2)", "Map the nonlinear static solve to F=k*(L-L0)*direction", "Map verification to residual, tip_y_error, max displacement, max stretch, and counts") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose a 24 by 3 spring grid with a fixed left edge", "Build the horizontal, vertical, and diagonal edge list", "Solve the static equilibrium residual using F=k*(L-L0)*n", "Create PyChrono visible sphere bodies for every node", "Create a ChLinkTSDA with ChVisualShapeSpring for every edge", "Move the fixed visual nodes through a smooth interpolation for visualization", "Print residual, tip, tip error, max displacement, max stretch, and counts") + "\n\n" + code_answer("user_function_spring_grid_curated.py", "weak") + "\n\nThe PyChrono scene teaches the object graph and visualization, while the no-vis check reports the force-law equilibrium that defines the grid deflection.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exactly 24 columns, 3 rows, k=4000, load_y=-0.025, and the reference tip value", "Create the same edge topology as the source mechanism", "Solve the distance-spring residual with a Newton step and line search", "Build visible fixed nodes, free nodes, rails, and clamp", "Attach coil spring visuals to ChLinkTSDA links", "Report the static residual and tip_y_error", "Keep --no-vis, --duration, and --step for validation") + "\n\n" + code_answer("user_function_spring_grid_curated.py", "precise") + "\n\nThis record is intentionally about the mechanism-specific user-force lattice, not a generic chain of springs.", metadata),
        record(prefix, 7, "repair", "mixed", "My spring-grid script only draws straight rods between points and never checks whether the custom spring force equilibrium was solved. What should I repair?", think("Keep the intended model as a distance-spring lattice", "Replace rod-only visuals with ChLinkTSDA coil visuals", "Keep the fixed left edge and edge rest lengths", "Compute residual from F=k*(L-L0)*direction", "Report residual, tip error, and max spring stretch") + "\n\nTargeted repair:\n- Use visible sphere bodies for the grid nodes and `ChVisualShapeSpring` on each `ChLinkTSDA` link.\n- Keep the horizontal, vertical, and diagonal connectivity and the correct rest lengths.\n- Add a static residual check for the custom spring law `F=k*(L-L0)*n`.\n- Print the tip position, `tip_y_error`, infinity-norm residual, and maximum stretch in `--no-vis`.", metadata),
    ]


def deactivation_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000139"
    diagnostics = ["tip_y", "tip_vy", "max_tip_speed", "active_springs", "broken_springs", "total_springs", "chunks", "first_break_time", "max_force_seen", "break_force", "load_y", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/springs_deactivate_connectors.py",
        "source_group": "ports",
        "domain": "spring_deactivation_grid",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst", "SetDisabled"],
        "constants": {"N_COLS": 8, "N_ROWS": 4, "MASS": 10.0, "STIFFNESS": 4000.0, "DAMPING": 10.0, "LOAD_Y": -16.0, "BREAK_FORCE": 400.0, "CHUNK_TIME": 0.005, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "spring deactivation grid",
        "mechanism_summary": "A 4 by 8 spring-mass grid is loaded downward; after each 0.005 s chunk, TSDA links whose force exceeds 400 N are disabled and visually dimmed.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with active/broken spring counts, force threshold, and tip motion diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "grid": {"columns": 8, "rows": 4, "fixed_left_column": True, "mass_per_free_node": 10.0, "load_y": -16.0},
        "springs": {"api": "ChLinkTSDA", "k": 4000.0, "c": 10.0, "rest_lengths": [1.0, "sqrt(2)"], "connectivity": "horizontal, vertical, and diagonal", "visual": "coil"},
        "failure_rule": {"chunk_time": 0.005, "disable_if_abs_force_gt": 400.0, "api": "SetDisabled(True)", "visual_change": "gray disabled spring"},
        "validation": {"equations": ["F_s=-k(L-L0)-c*dL/dt", "active_count=sum(not link.IsDisabled())"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a PyChrono spring grid where overloaded springs break during the run, with coil visualization and a headless active-spring report?"
    precise_prompt = "Write a PyChrono spring-deactivation grid with 8 columns and 4 rows, fixed supports in the left column, 10 kg sphere masses elsewhere, zero gravity, a constant -16 N y load on every free node, horizontal/vertical/diagonal ChLinkTSDA springs with k=4000 N/m, c=10 Ns/m, rest lengths 1 or sqrt(2), ChVisualShapeSpring coil visuals, a break rule that disables springs with abs(force)>400 N after each 0.005 s chunk, dt=0.0005, and no-vis diagnostics for tip_y, tip_vy, max_tip_speed, active/broken/total spring counts, chunk count, first_break_time, max_force_seen, break_force, load_y, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this deactivation-grid graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a loaded spring lattice with connector failure", "Use ChLinkTSDA for physical spring-dampers and coil visuals", "Clamp the left column and load the free nodes downward", "After each chunk, disable links whose force exceeds the threshold", "Ask for active spring counts, force threshold, and tip motion diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this deactivation-grid graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve the 8 by 4 grid, 10 kg masses, k=4000, c=10, load -16, break force 400, and chunk time 0.005", "Preserve horizontal, vertical, and diagonal springs", "Use SetDisabled(True) for failed connectors", "Dim broken spring visuals", "Require active/broken counts and max force diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a spring-mass grid whose springs deactivate when they are overloaded.", think("Use ChSystemNSC with zero gravity", "Use fixed boxes for supports and visible spheres for masses", "Use ChLinkTSDA with ChVisualShapeSpring for all grid springs", "Use ChForce with constant y load on free nodes", "Map the failure rule to SetDisabled(True) after chunked integration") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for an 8x4 loaded spring grid with k=4000, c=10, Fy=-16 per free mass, and springs disabled above 400 N.", think("Map the fixed left column to support bodies", "Map the remaining nodes to ChBodyEasySphere masses", "Map the edge list to ChLinkTSDA links", "Map the threshold check to abs(link.GetForce()) > 400", "Map validation to tip motion, active spring count, chunks, and max force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create an 8 by 4 grid with fixed supports at column 0", "Apply a constant downward ChForce to every free sphere", "Connect horizontal, vertical, and diagonal neighbors with ChLinkTSDA", "Render every spring as a ChVisualShapeSpring coil", "Step dynamics in 0.005 s chunks", "Disable springs whose absolute force exceeds 400 N", "Print tip motion, active/broken spring counts, threshold, max force, and counts") + "\n\n" + code_answer("spring_deactivation_grid_curated.py", "weak") + "\n\nThe failure rule operates on actual TSDA link force, so the record teaches both connector modeling and runtime deactivation.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact grid size, masses, stiffness, damping, load, break threshold, chunk time, and step", "Create support boxes and free mass spheres with visible shapes", "Build the source-style horizontal, vertical, and diagonal spring topology", "Use ChForce for the loads", "Call SetDisabled(True) on overloaded links after each chunk", "Dim disabled spring visuals", "Report active counts, force maxima, tip state, and model counts") + "\n\n" + code_answer("spring_deactivation_grid_curated.py", "precise") + "\n\nThe short no-vis run verifies the deactivation bookkeeping even when no spring has yet crossed the high threshold.", metadata),
        record(prefix, 7, "repair", "mixed", "My overloaded-spring grid deletes springs from a Python list but leaves the Chrono links active, and the plot still shows every spring as healthy. What should I repair?", think("Keep the intended model as a breakable TSDA spring grid", "Check each active link's abs(GetForce()) after a time chunk", "Disable failed connectors with SetDisabled(True)", "Update the spring visual to show the failed state", "Validate active and broken counts plus max_force_seen") + "\n\nTargeted repair:\n- Do not only remove a spring from a Python list; call `spring_link.SetDisabled(True)` on the `ChLinkTSDA` itself.\n- Keep an `active` flag for diagnostics and visual state.\n- Change the failed spring's `ChVisualShapeSpring` color or thickness so the visualization matches the physics.\n- Print `active_springs`, `broken_springs`, `max_force_seen`, and `first_break_time` in `--no-vis`.", metadata),
    ]


def switching_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000140"
    diagnostics = ["pendulum", "mass", "angle_z", "omega_z", "mass_coupled", "support_active", "mass_release", "support_release", "mass_separation", "max_mass_separation", "pivot_error", "max_pivot_error_before_release", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/switching_constraints_pendulum.py",
        "source_group": "ports",
        "domain": "switching_constraint_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute", "ChLinkLockSpherical", "SetDisabled", "TransformPointLocalToParent"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "MASS_RIGID": 12.0, "MASS_POINT": 2.0, "OMEGA0": 4.0, "MASS_RELEASE_TIME": 0.1, "SUPPORT_RELEASE_TIME": 0.3, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "switching constraint pendulum",
        "mechanism_summary": "A rigid box pendulum starts pinned at its left end with a point mass coupled at the center; the mass coupling is disabled after 0.1 s and the support revolute is disabled after 0.3 s.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with release flags, mass separation, pivot error, angle, and angular velocity diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "support", "api": "ChBodyEasyBox", "fixed": True, "position": [-1, 0, 0], "visual": "black block"},
            {"name": "pendulum", "api": "ChBodyEasyBox", "mass": 12.0, "size": [1.0, 0.1, 0.07], "position": [-0.5, 0, 0], "omega_z": 4.0, "visual": "blue bar with endpoint markers"},
            {"name": "point_mass", "api": "ChBodyEasySphere", "mass": 2.0, "position": [-0.5, 0, 0], "initial_velocity": [0, 2.0, 0], "visual": "orange sphere"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "name": "support_joint", "between": ["pendulum", "support"], "pivot": [-1, 0, 0], "disabled_after": 0.3},
            {"api": "ChLinkLockSpherical", "name": "mass_coupling", "between": ["point_mass", "pendulum"], "anchor": [-0.5, 0, 0], "disabled_after": 0.1},
        ],
        "validation": {"equations": ["pivot_error=||pendulum.TransformPointLocalToParent((-L/2,0,0))-pivot||", "mass_separation=||point_mass.pos-pendulum.pos||"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono pendulum where constraints switch off during the run, and print which constraints are still active?"
    precise_prompt = "Write a PyChrono switching-constraint pendulum with gravity (0,-9.81,0), a 12 kg visible 1.0 by 0.1 by 0.07 m rigid pendulum centered at (-0.5,0,0), initial omega_z=4 rad/s and COM velocity (0,2,0), a fixed support at (-1,0,0), a ChLinkLockRevolute at the left endpoint, a 2 kg orange point mass initially coupled to the pendulum center by ChLinkLockSpherical, release the point-mass coupling after t=0.1 s, release the support revolute after t=0.3 s, dt=0.0005, and no-vis diagnostics for pendulum and point-mass positions, angle_z, omega_z, mass_coupled, support_active, release times, mass separation, max mass separation, pivot error, max pivot error before support release, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this switching-constraint graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a rigid pendulum with two constraints that are disabled by time", "Use ChLinkLockRevolute for the support pivot", "Use ChLinkLockSpherical for the temporary point-mass coupling", "Disable the coupling at 0.1 s and the support at 0.3 s", "Ask for active flags, separation, pivot error, angle, and angular velocity") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this switching-constraint graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve the masses, geometry, pivot, initial omega, initial velocity, gravity, and release times", "Map the support to a fixed ChBodyEasyBox", "Map the pendulum and point mass to visible bodies", "Map the two constraints to revolute and spherical links", "Require SetDisabled timing and pivot/separation diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a pendulum whose point-mass coupling and support joint turn off at specified times.", think("Use ChSystemNSC with gravity", "Use a visible rigid box for the pendulum", "Use ChLinkLockRevolute for the support pivot", "Use ChLinkLockSpherical for the temporary attached mass", "Map switching to link.SetDisabled(True) and diagnostics to active flags") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 12 kg rigid pendulum with a 2 kg center mass released at 0.1 s and the pivot released at 0.3 s.", think("Map geometry to a 1 m ChBodyEasyBox with COM at (-0.5,0,0)", "Map the point mass to ChBodyEasySphere at the pendulum center", "Map omega_z=4 and COM velocity (0,2,0)", "Map release logic to SetDisabled on the spherical and revolute links", "Map validation to pivot_error and mass_separation") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose a 1 m, 12 kg rigid box pendulum with a 2 kg point mass at its center", "Create a fixed support and a ChLinkLockRevolute at the left endpoint", "Attach the point mass to the pendulum center with ChLinkLockSpherical", "Apply the initial angular velocity and matching COM velocity", "Disable the spherical link after 0.1 s", "Disable the revolute support after 0.3 s", "Print active flags, angle, omega, separation, pivot error, and counts") + "\n\n" + code_answer("switching_constraint_pendulum_curated.py", "weak") + "\n\nThe diagnostics show the first release during a 0.2 s no-vis run; longer runs also show the support release at 0.3 s.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use the exact geometry, masses, initial velocity, initial omega, gravity, release times, and step", "Place the revolute at the left endpoint and the spherical link at the COM", "Add visible endpoint markers so the pendulum orientation is clear", "Call SetDisabled on the mass coupling at 0.1 s", "Call SetDisabled on the support revolute at 0.3 s", "Compute pivot_error with TransformPointLocalToParent before and after release", "Print release flags, separation, angle, omega, and counts") + "\n\n" + code_answer("switching_constraint_pendulum_curated.py", "precise") + "\n\nThis example is useful for training time-dependent link activation logic, not just fixed-joint construction.", metadata),
        record(prefix, 7, "repair", "mixed", "My switching-constraint pendulum changes booleans in Python, but the mass and support stay constrained forever. What should I repair?", think("Keep the intended model as two real Chrono constraints", "Create ChLinkLockSpherical for the mass coupling and ChLinkLockRevolute for the support", "At release times, call SetDisabled(True) on the links", "Do not only change a Python flag", "Validate with active flags, mass_separation, and pivot_error") + "\n\nTargeted repair:\n- Store the actual `ChLinkLockSpherical` and `ChLinkLockRevolute` objects.\n- At `t>0.1`, call `mass_coupling.SetDisabled(True)`; at `t>0.3`, call `support_joint.SetDisabled(True)`.\n- Keep the booleans only for bookkeeping and logging.\n- Add `--no-vis` diagnostics for `mass_coupled`, `support_active`, `mass_separation`, and pivot error before support release.", metadata),
    ]


def main() -> int:
    groups = [
        ("coordinate_spring_damper_tutorial_records.jsonl", coordinate_spring_records()),
        ("user_function_spring_grid_records.jsonl", user_grid_records()),
        ("spring_deactivation_grid_records.jsonl", deactivation_records()),
        ("switching_constraint_pendulum_records.jsonl", switching_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
