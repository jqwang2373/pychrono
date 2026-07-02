#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import BATCH_PATH, MANUAL_DIR, make_records, write_jsonl


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    return [json.loads(line) for line in BATCH_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def linear_tsda_config() -> dict:
    diagnostics = [
        "x",
        "velocity",
        "displacement",
        "exact",
        "error",
        "max_abs_error",
        "spring_length",
        "extension",
        "max_abs_extension",
        "spring_force",
        "analytic_force",
        "load",
        "k",
        "c",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/cartesian_spring_damper.py",
        "source_group": "ports",
        "domain": "linear_tsda_oscillator_analytic",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 8.0, "INITIAL_DISPLACEMENT": -0.08, "INITIAL_VELOCITY": 1.0, "FORCE": 80.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "linear TSDA oscillator with analytic reference",
        "mechanism_summary": "A prismatic x-axis mass is driven by a constant force and connected to ground by a coil-rendered linear TSDA spring-damper.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with analytic displacement, error, TSDA length, force, extension, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.6, "initial_position": [0.42, 0, 0], "initial_velocity": [1, 0, 0], "visual": "sphere"},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "sphere"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "axis": "x", "between": ["mass", "ground"]},
            {"api": "ChLinkTSDA", "rest_length": 0.5, "k": 4000.0, "c": 8.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "loads": [{"api": "ChForce", "body": "mass", "force": [80, 0, 0]}],
        "validation": {"equations": ["m*u''+c*u'+k*u=F", "u_exact=e^(-zeta*w0*t)*(c1*cos(w*t)+c2*sin(w*t))+F/k", "F_spring=-k*x-c*v"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000177",
        "name": "linear TSDA oscillator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "linear_tsda_oscillator_curated.py",
        "weak_prompt": "Can you make a PyChrono spring-mass oscillator on a slider, with the spring drawn as a coil and a no-vis check against the analytic displacement?",
        "precise_prompt": "Write a PyChrono linear TSDA oscillator with zero gravity, a 1.6 kg visible sphere constrained by a ChLinkLockPrismatic along x, rest length 0.5, initial displacement -0.08, initial velocity 1.0, ChLinkTSDA stiffness 4000 and damping 8 with ChVisualShapeSpring coil visualization, constant +80 N x-force, dt=0.001, and no-vis diagnostics for x, velocity, displacement, exact displacement, error, max abs error, spring length, extension, max abs extension, Chrono spring force, analytic spring force, load, k, c, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a linear spring-mass slider with a coil-rendered TSDA and analytic check.",
        "nl2api_precise_user": "Give me the graph for a 1.6 kg x-slider with ChLinkTSDA k=4000, c=8, rest length 0.5, initial u=-0.08, v=1, and an 80 N load.",
        "think_api2nl_weak": ["Read the graph as a one-dimensional forced oscillator", "Use ChLinkLockPrismatic to restrict motion to x", "Use ChLinkTSDA for the physical spring-damper", "Render the spring with ChVisualShapeSpring coil geometry", "Ask for analytic displacement and force diagnostics"],
        "think_api2nl_precise": ["Preserve mass, length, k, c, load, initial state, and step", "Map m*u''+c*u'+k*u=F to the analytic reference", "Map extension to spring.GetLength()-L", "Use spring.GetForce and analytic force as a consistency check", "Require max_abs_error and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create ground, anchor marker, and visible mass", "Add ChLinkLockPrismatic along x", "Add ChLinkTSDA with a coil visual", "Validate displacement, extension, and force"],
        "think_nl2api_precise": ["Map the initial position to L+u0", "Map v0 to SetPosDt", "Map k and c to SetSpringCoefficient and SetDampingCoefficient", "Map the constant load to ChForce", "Compute exact displacement for no-vis validation"],
        "think_code_weak": ["Build the zero-gravity slider system", "Add visible anchor, mass, and rail", "Constrain the mass with ChLinkLockPrismatic", "Add a coil-rendered ChLinkTSDA", "Apply the constant x load", "Compare displacement with the analytic solution", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, L, u0, v0, k, c, force, and dt", "Use ChVisualShapeSpring, not a rod, for the spring", "Compute u=x-L and exact u(t)", "Compute extension and analytic force -k*x-c*v", "Track max_abs_error and max_abs_extension", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My slider oscillator uses a visual line for the spring and prints only x. How should I make it a useful PyChrono spring-damper example?",
        "think_repair": ["Keep the x-axis slider oscillator", "Use ChLinkTSDA for the physical spring and damper", "Attach ChVisualShapeSpring for a coil visual", "Add the constant load as ChForce", "Print analytic displacement, extension, and force diagnostics"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLinkTSDA` with rest length 0.5, `SetSpringCoefficient(4000)`, and `SetDampingCoefficient(8)`.\n- Attach `ChVisualShapeSpring` to the TSDA; do not draw the spring as a plain rod.\n- Keep `ChLinkLockPrismatic` so the mass moves only along x.\n- Print `u=x-L`, analytic `u(t)`, error, extension, Chrono spring force, and analytic force in `--no-vis`.",
        "code_note": "The record tests both the physical connector and the visualization: the spring is a coil and the scalar diagnostics match the oscillator equation.",
    }


def cartesian_user_config() -> dict:
    diagnostics = ["x", "q", "v", "spring_force", "load", "total_force", "acceleration", "max_abs_q", "max_abs_force", "energy_proxy", "k", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/cartesian_spring_damper_user_function.py",
        "source_group": "ports",
        "domain": "cartesian_spring_user_force",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "LOAD": 80.0, "INITIAL_DISPLACEMENT": -0.08, "INITIAL_VELOCITY": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "nonlinear Cartesian spring user-force oscillator",
        "mechanism_summary": "A visible mass follows a manually integrated one-dimensional nonlinear Cartesian spring law with constant load and coil-rendered spring geometry.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with nonlinear force, total force, acceleration, displacement extrema, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "manual_integration": "explicit midpoint"},
        "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "kinematically_updated": True, "visual": "sphere"}],
        "links": [{"api": "ChLinkTSDA", "rest_length": 0.5, "k": 0.0, "c": 0.0, "visual": "ChVisualShapeSpring coil for the user-defined force"}],
        "force_law": {"spring_force": "0.5*k*q^2 + sign(v)*10", "total_force": "LOAD - spring_force", "acceleration": "total_force/m"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000178",
        "name": "nonlinear Cartesian user-force oscillator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "cartesian_user_force_oscillator_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a nonlinear Cartesian spring user force, with the mass motion integrated headlessly and a coil spring visual?",
        "precise_prompt": "Write a PyChrono nonlinear Cartesian spring user-force oscillator with zero gravity, rest length 0.5, mass 1.6, initial displacement -0.08, initial velocity 1.0, load 80, force law F_s=0.5*4000*q^2 + sign(v)*10, explicit midpoint integration with source substep 1e-5 and display step 0.001, a ChLinkTSDA carrying a ChVisualShapeSpring coil visual, and no-vis diagnostics for x, q, v, spring force, load, total force, acceleration, max_abs_q, max_abs_force, energy proxy, k, mass, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a one-dimensional mass driven by a custom nonlinear Cartesian spring force.",
        "nl2api_precise_user": "Give me the graph for q''=(80-(0.5*4000*q^2+sign(v)*10))/1.6 with a coil-rendered PyChrono spring visual.",
        "think_api2nl_weak": ["Read the graph as a user-defined force oscillator", "Use manual midpoint integration for q and v", "Use ChLinkTSDA only as the coil-rendered connector", "Keep the force equation explicit", "Ask for nonlinear force and acceleration diagnostics"],
        "think_api2nl_precise": ["Preserve L, m, k, load, initial q/v, and substep", "Map F_s=0.5*k*q^2+sign(v)*10", "Map total force to LOAD-F_s", "Use max_abs_q and max_abs_force as stability checks", "Require object counts and no-vis output"],
        "think_nl2api_weak": ["Use a zero-gravity Chrono scene", "Create a fixed ground and visible kinematic mass", "Add a ChLinkTSDA with ChVisualShapeSpring for the connector visual", "Integrate the scalar nonlinear equation", "Validate q, v, force, and acceleration"],
        "think_nl2api_precise": ["Map q0=-0.08 and v0=1.0", "Map midpoint integration with 1e-5 substeps", "Map the nonlinear force law exactly", "Map x=L+q to the visible mass position", "Track extrema and total force"],
        "think_code_weak": ["Build the zero-gravity visualization scene", "Add a visible mass and fixed wall", "Attach a coil-rendered ChLinkTSDA", "Integrate the scalar user-force equation", "Update the mass position from q", "Track force and displacement extrema", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact L, m, k, load, q0, v0, and substep", "Compute F_s=0.5*k*q^2+sign(v)*10", "Compute a=(LOAD-F_s)/m", "Update x=L+q for the mass", "Use ChVisualShapeSpring for coil visualization", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My custom Cartesian spring example hides the force law and just moves a sphere. What should I add so the training signal is clear?",
        "think_repair": ["Keep the custom scalar oscillator", "Write the nonlinear force law explicitly", "Use a coil visual on the connector", "Print force, total force, and acceleration", "Track displacement and force extrema"],
        "repair_answer": "Targeted repair:\n- State and implement `spring_force = 0.5*k*q*q + sign(v)*10`.\n- Integrate `q''=(LOAD-spring_force)/m` with a small substep.\n- Update the visible mass position with `x=L+q`.\n- Attach a `ChVisualShapeSpring` to the connector so it appears as a coil.\n- Print q, v, spring force, load, total force, acceleration, and extrema in `--no-vis`.",
        "code_note": "This user-force record is useful because the answer exposes the nonlinear equation and validates the scalar force balance.",
    }


def duffing_config() -> dict:
    diagnostics = ["x", "q", "v", "load", "spring_force", "total_force", "acceleration", "max_abs_q", "max_abs_total_force", "frequency_hz", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_damper_user_function_test.py",
        "source_group": "ports",
        "domain": "duffing_spring_swept_load",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING": 4.0, "LOAD0": 80.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "Duffing spring with swept-frequency load",
        "mechanism_summary": "A scalar Duffing oscillator is integrated with a swept sinusoidal load and rendered with a visible mass and coil spring connector.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with swept load, nonlinear spring force, total force, acceleration, frequency, and object-count diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "manual_integration": "RK4"},
        "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "kinematically_updated": True}, {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True}],
        "links": [{"api": "ChLinkTSDA", "visual": "ChVisualShapeSpring coil", "rest_length": 0.5}],
        "force_law": {"spring_force": "0.1*k*q + k*q^3 + c*v", "load": "80*sin(2*pi*(f0+0.5*slope*t)*t)"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000179",
        "name": "Duffing swept-load spring",
        "metadata": metadata,
        "graph": graph,
        "code_file": "duffing_swept_load_curated.py",
        "weak_prompt": "Can you create a PyChrono Duffing spring demo with a swept sinusoidal load, coil visualization, and no-vis force-balance diagnostics?",
        "precise_prompt": "Write a PyChrono Duffing oscillator with zero gravity, rest length 0.5, mass 1.6, force law F_s=0.1*4000*q + 4000*q^3 + 4*v, swept load 80*sin(2*pi*(f0+0.5*slope*t)*t) from f0=0 to sqrt(4000/1.6)/(2*pi) over 50 s, RK4 integration with dt=0.001, visible sphere mass, fixed anchor and rail, ChLinkTSDA with ChVisualShapeSpring coil, and no-vis diagnostics for x, q, v, load, spring force, total force, acceleration, max_abs_q, max_abs_total_force, current frequency, k, c, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a Duffing spring-mass oscillator with a swept-frequency user load.",
        "nl2api_precise_user": "Give me the graph for F_s=0.1*k*q+k*q^3+c*v with k=4000, c=4, m=1.6, and a swept sinusoidal load amplitude 80.",
        "think_api2nl_weak": ["Read the graph as a nonlinear Duffing oscillator", "Use RK4 integration for the scalar equation", "Use ChLinkTSDA with ChVisualShapeSpring for the coil visual", "Represent the swept load explicitly", "Ask for force-balance diagnostics"],
        "think_api2nl_precise": ["Preserve k, c, m, load amplitude, sweep range, and step", "Map F_s=0.1*k*q+k*q^3+c*v", "Map total force to load-F_s", "Map frequency_hz to the sweep law", "Require extrema and object counts"],
        "think_nl2api_weak": ["Use a zero-gravity scene with visible mass and anchor", "Add a coil-rendered TSDA visual", "Integrate q and v with RK4", "Compute swept sinusoidal load and nonlinear spring force", "Validate total force and acceleration"],
        "think_nl2api_precise": ["Map natural frequency sqrt(k/m)/(2*pi)", "Map load sweep over 50 seconds", "Map x=L+q for the visible mass", "Track max_abs_q and max_abs_total_force", "Expose no-vis diagnostics"],
        "think_code_weak": ["Build the visible mass-spring scene", "Add anchor, rail, and coil spring visual", "Implement the Duffing spring force", "Implement the swept load", "Advance q and v with RK4", "Track force/displacement extrema", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact L, m, k, c, LOAD0, sweep law, and dt", "Compute F_s=0.1*k*q+k*q^3+c*v", "Compute load=LOAD0*sweep(t)", "Compute acceleration=(load-F_s)/m", "Use ChVisualShapeSpring for the connector", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My Duffing example has a coil, but the answer never states the nonlinear force or swept load, so it is not useful for training. What should be repaired?",
        "think_repair": ["Keep the Duffing mass-spring visual", "State the nonlinear force law", "State the swept load law", "Print load, spring force, and total force", "Use no-vis extrema for validation"],
        "repair_answer": "Targeted repair:\n- Include `F_s = 0.1*k*q + k*q**3 + c*v` directly in the code and explanation.\n- Include the swept load `80*sin(2*pi*(f0+0.5*slope*t)*t)`.\n- Integrate the scalar equation with RK4 and update the visible mass position.\n- Keep the connector rendered with `ChVisualShapeSpring`.\n- Print load, spring force, total force, acceleration, current sweep frequency, and extrema in `--no-vis`.",
        "code_note": "The high-value signal is the nonlinear force balance plus a real coil visualization, not a generic spring animation.",
    }


def breakable_grid_config() -> dict:
    diagnostics = ["tip", "active_springs", "total_springs", "broken_total", "completed_chunks", "max_force", "break_force", "load_y", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/springs_deactivate_connectors.py",
        "source_group": "ports",
        "domain": "breakable_tsda_spring_grid",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"N_COLS": 8, "N_ROWS": 4, "MASS": 10.0, "STIFFNESS": 4000.0, "DAMPING": 10.0, "LOAD_Y": -16.0, "BREAK_FORCE": 400.0, "CHUNK_TIME": 0.005, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "breakable TSDA spring grid",
        "mechanism_summary": "A 4 by 8 mass/support grid uses coil-rendered TSDA connectors that are disabled in chunks when their force exceeds a break threshold.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip displacement, active/broken spring counts, chunk count, max force, threshold, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "chunked_breaking": True},
        "bodies": [{"name": "fixed_supports", "api": "ChBodyEasyBox", "count": 4}, {"name": "grid_masses", "api": "ChBodyEasySphere", "count": 28, "mass": 10.0, "load": [0, -16, 0]}],
        "links": [{"api": "ChLinkTSDA", "count": 73, "k": 4000.0, "c": 10.0, "break_force": 400.0, "visual": "ChVisualShapeSpring coil"}],
        "validation": {"equations": ["if |spring.GetForce()| > break_force: spring.SetDisabled(True)", "active_springs=sum(active_i)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000180",
        "name": "breakable spring grid",
        "metadata": metadata,
        "graph": graph,
        "code_file": "breakable_spring_grid_curated.py",
        "weak_prompt": "Can you make a PyChrono grid of masses connected by visible coil springs that can break when the spring force gets too high?",
        "precise_prompt": "Write a PyChrono NSC breakable spring grid with zero gravity, 4 rows by 8 columns, fixed support boxes in the first column, 28 visible mass spheres of mass 10 loaded by -16 N in y, 73 ChLinkTSDA connectors across horizontal, vertical, and diagonal neighbor pairs with k=4000, c=10, ChVisualShapeSpring coil visuals, chunk time 0.005, break threshold 400, dt=0.0005, and no-vis diagnostics for tip position, active spring count, total spring count, broken total, completed chunks, max force, break force, load_y, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a breakable spring-damper grid with visible coils.",
        "nl2api_precise_user": "Give me the graph for a 4x8 spring grid with 73 ChLinkTSDA connectors, k=4000, c=10, and break threshold 400.",
        "think_api2nl_weak": ["Read the graph as a breakable spring network", "Use ChBodyEasySphere for loaded masses and boxes for fixed supports", "Use ChLinkTSDA for every connector", "Render each connector with ChVisualShapeSpring coils", "Ask for active/broken spring diagnostics"],
        "think_api2nl_precise": ["Preserve grid size, mass, load, k, c, threshold, chunk time, and step", "Map horizontal, vertical, and diagonal neighbors to TSDA links", "Map breaking to SetDisabled when |force| exceeds threshold", "Track active_springs and max_force", "Require tip position and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed support column and loaded mass nodes", "Connect neighbor pairs with ChLinkTSDA", "Attach ChVisualShapeSpring to every connector", "Deactivate overloaded connectors in chunks"],
        "think_nl2api_precise": ["Map 4x8 grid to 4 supports and 28 masses", "Map 73 connectors from horizontal, vertical, diagonal, and boundary pairs", "Map load_y=-16 to ChForce on each mass", "Map break threshold to a force check after each chunk", "Expose spring counts and max force"],
        "think_code_weak": ["Build the mass/support grid", "Add y-load forces to movable masses", "Create TSDA connectors with coil visuals", "Step dynamics in short chunks", "Disable springs above the break threshold", "Track active count and max force", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact rows, columns, masses, load, k, c, threshold, chunk time, and dt", "Create horizontal, vertical, diagonal, and boundary springs", "Use ChVisualShapeSpring for every spring", "Call SetDisabled(True) on overloaded links", "Track active_springs, broken_total, and max_force", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My spring grid visually dims some lines, but the connectors still apply force after they should break. How do I repair it?",
        "think_repair": ["Keep the spring-grid topology", "Use real ChLinkTSDA connectors", "Measure abs(link.GetForce()) after each chunk", "Call SetDisabled(True) on broken springs", "Report active and broken counts"],
        "repair_answer": "Targeted repair:\n- Store each spring as a `ChLinkTSDA` plus an `active` flag.\n- After each dynamic chunk, compute `abs(link.GetForce())`.\n- If the force exceeds 400 N, call `link.SetDisabled(True)` and mark it inactive.\n- Keep the visual as a `ChVisualShapeSpring` coil and dim it when broken.\n- Print active/total springs, broken_total, max_force, and chunk count in `--no-vis`.",
        "code_note": "The repair record distinguishes visual dimming from actual connector deactivation; the force must stop by disabling the TSDA link.",
    }


def main() -> int:
    configs = [linear_tsda_config(), cartesian_user_config(), duffing_config(), breakable_grid_config()]
    existing = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, existing + new_rows)
    print(f"appended {len(new_rows)} records; batch009 now has {len(existing) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
