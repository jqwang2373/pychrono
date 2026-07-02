#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_014_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000273",
    "pychrono_manual_gold_v2_000274",
    "pychrono_manual_gold_v2_000275",
    "pychrono_manual_gold_v2_000276",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def ode1_config() -> dict:
    diagnostics = [
        "q0",
        "q1",
        "exact_q0",
        "exact_q1",
        "state_error",
        "equilibrium",
        "rhs_force",
        "spring_residual",
        "energy_proxy",
        "omega",
        "stiffness",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/object_generic_ode1.py",
        "source_group": "ports",
        "domain": "generic_ode1_forced_oscillator",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine"],
        "constants": {"OMEGA": 10.0, "STIFFNESS": 100.0, "LOAD": 1.0, "INITIAL_Q0": 1.0, "INITIAL_Q1": 0.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "generic ODE1 forced oscillator replay",
        "mechanism_summary": "A first-order state `q'=[q1, -100*q0+1]` is replayed as a visible mass-spring oscillator, with exact harmonic solution checks.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with RK4 state, exact solution, state error, equilibrium, residual force, energy proxy, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "ODE replay visual host"},
        "state": {
            "variables": ["q0", "q1"],
            "equations": ["q0'=q1", "q1'=-100*q0+1", "q0_exact=0.01+0.99*cos(10*t)"],
            "initial": [1.0, 0.0],
            "integrator": "RK4",
        },
        "bodies": [
            {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "visual": "dark anchor sphere"},
            {"name": "coordinate_mass", "api": "ChBodyEasySphere", "fixed": True, "visual": "blue moving coordinate mass"},
            {"name": "phase_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "red phase-space marker"},
        ],
        "links": [{"name": "equivalent_coil", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "physical_force": "disabled"}],
        "validation": {"equations": ["state_error=||q_rk4-q_exact||", "spring_residual=1-100*q0", "energy_proxy=0.5*q1^2+0.5*k*(q0-0.01)^2"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000273",
        "name": "generic ODE1 oscillator",
        "metadata": metadata,
        "graph": graph,
        "code_file": "generic_ode1_oscillator_curated.py",
        "weak_prompt": "Can you make a PyChrono demo that replays a simple two-state ODE1 oscillator as a moving mass with a real coil visual, and prints an exact-solution error without rendering?",
        "precise_prompt": "Write a PyChrono ODE1 oscillator replay for `q0'=q1`, `q1'=-100*q0+1`, initial state `(1,0)`, exact solution `q0=0.01+0.99*cos(10*t)`, RK4 step 0.001, zero gravity, a fixed anchor sphere, a visible coordinate mass sphere, a phase-space marker, a `ChLinkTSDA` coil visual with no physical force, a constant-force arrow, and no-vis diagnostics for q0, q1, exact q0/q1, state error, equilibrium, RHS force, spring residual, energy proxy, omega, stiffness, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for showing a first-order oscillator state as a mass-spring style visualization.",
        "nl2api_precise_user": "Give me the API graph for the ODE1 state `q'=[q1,-100*q0+1]` with exact harmonic validation and a coil spring visual.",
        "think_api2nl_weak": ["Read the graph as an ODE replay, not a free Chrono dynamic solve", "Mention the two state variables and exact check", "Ask for a visible mass, phase marker, and coil spring", "Use state_error and residual force for validation", "Require a no-vis summary"],
        "think_api2nl_precise": ["Preserve q0'=q1 and q1'=-100*q0+1", "Preserve initial state, omega, stiffness, load, and RK4 step", "Map the mass and phase marker to ChBodyEasySphere", "Map the coil to ChLinkTSDA with ChVisualShapeSpring", "Require exact state error and energy proxy"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Integrate the ODE1 state externally with RK4", "Move visible fixed bodies from the solved state", "Render the equivalent spring as a coil", "Validate against the exact oscillator solution"],
        "think_nl2api_precise": ["Set equilibrium to F/k=0.01", "Use q0_exact=0.01+0.99*cos(10*t)", "Compute q1_exact=-9.9*sin(10*t)", "Compute spring_residual=1-100*q0", "Expose state_error, energy_proxy, and object counts"],
        "think_code_weak": ["Implement the two-state RK4 solver", "Build a zero-gravity visual host system", "Add visible anchor, moving mass, phase marker, and coil", "Update visuals from q0 and q1", "Compare against the exact solution", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact ODE, initial state, constants, and dt", "Add an exact phase-space trace", "Keep the coil visual separate from physical forcing", "Compute residual force and energy proxy", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My ODE1 oscillator example just moves a sphere, so it is hard to tell whether the state integration is correct. What should I repair?",
        "think_repair": ["Keep the ODE1 oscillator state", "Add an exact harmonic reference", "Render q0 as a mass and q1 as a phase marker", "Use a coil spring visual instead of a line", "Print state_error and residual force"],
        "repair_answer": "Targeted repair:\n- Integrate `q0'=q1`, `q1'=-100*q0+1` with a small RK4 step.\n- Add the exact solution `q0=0.01+0.99*cos(10*t)` and `q1=-9.9*sin(10*t)`.\n- Move the mass sphere from `q0` and the phase marker from `(q0,q1)`.\n- Render the equivalent spring with `ChVisualShapeSpring` on a `ChLinkTSDA`.\n- In `--no-vis`, print state error, equilibrium, residual force, energy proxy, and object counts.",
        "code_note": "The runnable program teaches how to make an ODE replay verifiable instead of only visually plausible.",
    }


def rotor_config() -> dict:
    diagnostics = [
        "mid_disp",
        "mid_vel",
        "orbit_radius",
        "sweep_frequency",
        "unbalance_force",
        "force_mag",
        "first_mode_hz",
        "freq_reference_error",
        "regression",
        "effective_mass",
        "effective_stiffness",
        "effective_damping",
        "visible_bodies",
        "chrono_bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/object_generic_ode2_test.py",
        "source_group": "ports",
        "domain": "reduced_generic_ode2_rotor_sweep",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyCylinder", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"REFERENCE_FREQ_HZ": 57.63178639764625, "M_EFF": 5.0, "SWEEP_F0": 50.0, "SWEEP_F1": 250.0, "UNBALANCE_FORCE": 2000.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "reduced Generic ODE2 rotor sweep",
        "mechanism_summary": "A Jeffcott-style reduced rotor uses a supported first-mode frequency, swept unbalance load, gyroscopic coupling, visible rotor nodes, bearing coils, and whirl trace.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with capped 0.05 s rotor state, sweep frequency, force vector, orbit radius, mode reference, effective parameters, visible body count, and links."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "reduced rotor replay"},
        "state": {
            "variables": ["x", "y", "vx", "vy"],
            "equations": ["m*xdd=Fx-c*vx-k*x-g*vy", "m*ydd=Fy-c*vy-k*y+g*vx", "g=0.018*2*pi*f(t)"],
            "sweep": "f(t)=50+(250-50)*t/5",
            "integrator": "RK4",
        },
        "bodies": [
            {"api": "ChBodyEasySphere", "name": "rotor_nodes", "count": 5, "visual": "mode-shape node spheres"},
            {"api": "ChBodyEasyCylinder", "name": "unbalance_disc", "visual": "orange disc at force station"},
            {"api": "ChBodyEasySphere", "name": "bearing_anchors", "count": 4, "fixed": True},
        ],
        "links": [{"api": "ChLinkTSDA", "count": 4, "role": "visible bearing coil springs", "physical_force": "disabled"}],
        "validation": {"equations": ["orbit_radius=sqrt(x^2+y^2)", "force_mag=sqrt(Fx^2+Fy^2)", "regression=x_mid"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000274",
        "name": "reduced rotor sweep",
        "metadata": metadata,
        "graph": graph,
        "code_file": "reduced_rotor_sweep_curated.py",
        "weak_prompt": "Can you make a PyChrono rotor demo that shows a swept unbalance force exciting a reduced shaft mode, with bearing springs drawn as coils and a no-vis whirl summary?",
        "precise_prompt": "Write a PyChrono reduced rotor sweep replay with five shaft nodes over length 0.5, first supported mode reference 57.63178639764625 Hz, effective mass 5, stiffness `m*(2*pi*f)^2`, damping ratio 0.018, gyroscopic coefficient 0.018, swept frequency from 50 to 250 Hz over 5 s, unbalance force amplitude 2000 scaled by current/maximum frequency, RK4 step 0.0001 capped at 0.05 s, visible shaft node spheres, an orange unbalance disc at z=0.15, four bearing coil visuals, a force arrow, a mid-node trace, and no-vis diagnostics for mid displacement/velocity, orbit radius, sweep frequency, force vector/magnitude, first-mode reference, frequency error, regression scalar, effective mass/stiffness/damping, visible body count, Chrono body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a reduced rotor with a swept unbalance load and bearing coil visuals.",
        "nl2api_precise_user": "Give me the graph for a 5-node reduced rotor mode with f1=57.63178639764625 Hz, 50-250 Hz sweep, gyroscopic coupling, and four bearing support coils.",
        "think_api2nl_weak": ["Read the graph as a reduced rotor mode, not a full mesh", "Mention swept unbalance and gyroscopic coupling", "Ask for bearing supports rendered as coils", "Use orbit radius and force magnitude as diagnostics", "Require a no-vis whirl summary"],
        "think_api2nl_precise": ["Preserve mode frequency, effective mass, damping, gyro coefficient, sweep, and force amplitude", "Map rotor nodes to visible spheres", "Map supports to ChLinkTSDA coil visuals", "Update nodes by the mode shape", "Require frequency reference and regression scalar"],
        "think_nl2api_weak": ["Use ChSystemNSC as visual host", "Integrate x/y reduced rotor coordinates", "Apply swept unbalance force in the transverse plane", "Render shaft nodes, disc, bearing coils, and force arrow", "Validate with mid-node state and orbit radius"],
        "think_nl2api_precise": ["Use k=m*(2*pi*f1)^2", "Use c=2*zeta*sqrt(k*m)", "Use f(t)=50+(250-50)*t/5", "Use gyro=0.018*2*pi*f(t)", "Compute force_mag and orbit_radius"],
        "think_code_weak": ["Implement the reduced rotor RK4 equations", "Build visible shaft nodes and disc", "Add four bearing coil visuals", "Draw swept force and whirl trace", "Compute orbit, force, and frequency diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact rotor constants and sweep law", "Cap replay time at 0.05 s like the reduced model", "Update all nodes from the mode shape", "Compute force_mag, orbit_radius, and regression", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My rotor sweep demo has a moving point but no bearing visuals or force diagnostics. What should I repair?",
        "think_repair": ["Keep the reduced x/y rotor state", "Add visible shaft nodes and unbalance disc", "Render support springs as coils", "Draw the swept unbalance force vector", "Print orbit and force diagnostics"],
        "repair_answer": "Targeted repair:\n- Compute the reduced rotor coordinates from `m*xdd + c*xd + k*x + gyro*y_dot = Fx(t)` and its y counterpart.\n- Add five visible rotor nodes and connect them with shaft segments.\n- Add four `ChLinkTSDA` support visuals with `ChVisualShapeSpring`; do not draw bearing springs as rods.\n- Draw the unbalance force arrow at the force station.\n- In `--no-vis`, print mid displacement/velocity, orbit radius, sweep frequency, force vector/magnitude, mode reference, and counts.",
        "code_note": "The record focuses on the reduced rotor API plan and validation signals, not on a full finite-element mesh.",
    }


def lugre_config() -> dict:
    diagnostics = [
        "drive_x",
        "ode_state",
        "ode_friction",
        "position_state",
        "position_friction",
        "x_error",
        "friction_error",
        "spring_force",
        "stribeck_limit",
        "reference_error",
        "sigma",
        "visible_bodies",
        "chrono_bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/lugre_friction_test.py",
        "source_group": "ports",
        "domain": "lugre_friction_ode1_comparison",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"MASS": 1.0, "SPRING_K": 2.0, "SIGMA0": 100000.0, "SIGMA1": 316.22776601683796, "SIGMA2": 0.4, "FC": 1.0, "FS": 1.5, "VS": 0.001, "DRIVE_SPEED": 0.1, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "LuGre friction ODE1 comparison",
        "mechanism_summary": "Two driven slider tracks compare the LuGre bristle ODE1 model with a position-level stick-slip approximation, both rendered with moving drive points, sliding masses, coil springs, and force arrows.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with LuGre state, position-level state, friction forces, spring force, Stribeck limit, comparison errors, sigma constants, visible body count, and links."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "friction comparison replay"},
        "state": {
            "lugre": ["x'=v", "v'=(k*(drive-x)-friction)/m", "z'=v-z*abs(v)/(g(v)/sigma0)"],
            "friction": "F=sigma0*z+sigma1*z_dot+sigma2*v",
            "stribeck": "g(v)=Fc+(Fs-Fc)*exp(-(v/Vs)^2)",
            "position_level": "stick/slip approximation using elastic force limit",
        },
        "bodies": [{"api": "ChBodyEasySphere", "role": "two drive points and two sliding masses"}],
        "links": [{"api": "ChLinkTSDA", "count": 2, "visual": "coil springs between drive points and masses"}],
        "validation": {"equations": ["x_error=x_lugre-x_position", "friction_error=F_lugre-F_position", "spring_force=k*(drive-x_lugre)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000275",
        "name": "LuGre friction comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "lugre_friction_comparison_curated.py",
        "weak_prompt": "Can you build a PyChrono friction comparison where a LuGre bristle model and a stick-slip approximation run side by side with coil springs and force arrows?",
        "precise_prompt": "Write a PyChrono LuGre friction comparison with mass 1, drive speed 0.1, drive spring k=2, `sigma0=1e5`, `sigma1=sqrt(sigma0)`, `sigma2=0.4`, `Fc=1`, `Fs=1.5`, `Vs=0.001`, RK4 step 0.0001 for the ODE1 bristle state `(x,v,z)`, a position-level stick/slip approximation using step at least 0.0005, two visible slider tracks with moving drive spheres, sliding mass spheres, `ChLinkTSDA` coil spring visuals, spring/friction arrows, and no-vis diagnostics for drive x, ODE state, ODE friction, position-level state, position friction, x error, friction error, spring force, Stribeck limit, reference error, sigma constants, visible body count, Chrono body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for comparing LuGre bristle friction with a simpler stick-slip slider.",
        "nl2api_precise_user": "Give me the graph for a LuGre slider with sigma0=1e5, sigma2=0.4, Fc=1, Fs=1.5, Vs=0.001 and a side-by-side position-level friction track.",
        "think_api2nl_weak": ["Read the graph as two driven slider tracks", "Mention the LuGre bristle coordinate z", "Ask for a position-level comparison track", "Use coil spring visuals and force arrows", "Require friction and comparison-error diagnostics"],
        "think_api2nl_precise": ["Preserve k, drive speed, sigma constants, Stribeck constants, and steps", "Map drive and mass markers to ChBodyEasySphere", "Map springs to ChLinkTSDA with ChVisualShapeSpring", "Compute LuGre and position-level friction separately", "Require x_error and friction_error"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Integrate LuGre ODE1 state by RK4", "Integrate stick/slip analogue by explicit steps", "Render two parallel tracks with coils", "Validate drive, friction, and state errors"],
        "think_nl2api_precise": ["Use z_dot=v-z*abs(v)/(g(v)/sigma0)", "Use F=sigma0*z+sigma1*z_dot+sigma2*v", "Use g(v)=Fc+(Fs-Fc)*exp(-(v/Vs)^2)", "Compute spring_force=k*(drive-x)", "Print sigma constants and body/link counts"],
        "think_code_weak": ["Implement LuGre and position-level solvers", "Build two visual slider tracks", "Render springs as coils and forces as arrows", "Update drive and mass positions from each state", "Compute friction and comparison errors", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact LuGre constants, drive speed, mass, k, and steps", "Solve the ODE1 track with RK4", "Solve the position-level track with stick/slip state", "Compute Stribeck limit and spring force", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My friction example only prints displacement and hides the bristle state, so I cannot tell whether the LuGre model is being used. What should I repair?",
        "think_repair": ["Keep the driven slider setup", "Add LuGre bristle coordinate z", "Add the Stribeck limit and friction equation", "Compare against a position-level stick/slip track", "Print friction and error diagnostics"],
        "repair_answer": "Targeted repair:\n- Track the LuGre state `(x, v, z)`, not just the slider displacement.\n- Compute `g(v)=Fc+(Fs-Fc)*exp(-(v/Vs)^2)` and `F=sigma0*z+sigma1*z_dot+sigma2*v`.\n- Add a second position-level stick/slip approximation for comparison.\n- Render both drive-to-mass connections as `ChVisualShapeSpring` coils.\n- In `--no-vis`, print both states, both friction forces, spring force, Stribeck limit, and comparison errors.",
        "code_note": "The record teaches the friction law and the API visualization choices together.",
    }


def explicit_cable_config() -> dict:
    diagnostics = [
        "tip",
        "eigen_f6",
        "eigen_reference",
        "eigen_error",
        "linear_tip_y",
        "replay_scale",
        "regression",
        "reference",
        "regression_error",
        "elements",
        "nodes",
        "dof",
        "tip_load_y",
        "EA",
        "EI",
        "rhoA",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/manual_explicit_integrator.py",
        "source_group": "ports",
        "domain": "manual_explicit_cable_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine", "ChVisualShapeSegment", "numpy.linalg.eigvals"],
        "constants": {"LENGTH": 2.0, "ELEMENTS": 4, "NODE_COUNT": 5, "DOF": 15, "TIP_LOAD_Y": -1000.0, "EI": 17.25, "EA_REDUCED": 2070.0, "RHO_A": 78.0, "STEP": 1.0e-5},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "manual explicit cable replay",
        "mechanism_summary": "A four-element cable/beam matrix model assembles mass and stiffness matrices, advances a manual explicit-Euler tip-load response, rescales the replay, and validates eigenfrequency plus final tip displacement.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with capped 0.05 s replay tip, eigen frequency, linear tip displacement, replay scale, regression value, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "manual explicit replay visual host"},
        "state": {
            "matrix_size": 15,
            "elements": 4,
            "equations": ["M*a=F-K*q", "q_{n+1}=q_n+dt*v_n", "v_{n+1}=v_n+dt*a_n"],
            "load": {"node": "tip", "force_y": -1000.0},
        },
        "bodies": [{"api": "ChBodyEasySphere", "count": 5, "role": "visible cable nodes"}],
        "visuals": [{"api": "ChVisualShapeLine", "role": "mutable cable centerline"}, {"api": "ChVisualShapeSegment", "role": "moving load arrow and reference axes"}],
        "validation": {"equations": ["eigen_f6=sqrt(lambda_6)/(2*pi)", "regression=eigen_f6+tip_y", "regression_error=regression-reference"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000276",
        "name": "manual explicit cable replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "manual_explicit_cable_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono replay of a small cable/beam explicit integrator, with visible nodes, a moving tip-load arrow, and a no-vis eigen/tip regression check?",
        "precise_prompt": "Write a PyChrono manual explicit cable replay for a 2 m beam/cable with 4 elements, 5 nodes, 15 DOFs, `E=2.07e11*1e-5`, section 0.1 by 0.1, `EI=17.25`, reduced `EA=2070`, `rhoA=78`, a `-1000 N` y tip load, explicit Euler update `a=M^-1(F-Kq)`, `q+=dt*v`, `v+=dt*a` over 0.05 s with 5000 steps, eigenfrequency check on mode 6, visible node spheres, a mutable centerline, undeformed reference, moving load arrow, and no-vis diagnostics for tip position, eigen frequency/reference/error, linear tip y, replay scale, regression/reference/error, element/node/DOF counts, load, EA/EI/rhoA, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for replaying a manually integrated cable with a tip-load and eigenfrequency check.",
        "nl2api_precise_user": "Give me the object graph for a 4-element, 15-DOF explicit cable matrix replay with a -1000 N tip load and mode-6 eigenfrequency validation.",
        "think_api2nl_weak": ["Read the graph as a matrix replay of a flexible cable", "Mention explicit Euler update and tip load", "Ask for visible nodes and mutable centerline", "Use eigen frequency and tip displacement as validation", "Require material constants in no-vis output"],
        "think_api2nl_precise": ["Preserve length, elements, DOF, EI, EA, rhoA, load, and step count", "Map nodes to ChBodyEasySphere visuals", "Map centerline to ChVisualShapeLine", "Map load arrow to mutable segments", "Require regression=eigen_f6+tip_y"],
        "think_nl2api_weak": ["Use ChSystemNSC as visual host", "Assemble mass and stiffness matrices", "Advance q and v with explicit Euler", "Render the centerline and moving nodes", "Validate eigen frequency and tip displacement"],
        "think_nl2api_precise": ["Use M*a=F-K*q", "Compute eigen_f6 from solve(M,K)", "Use replay_scale to match the final tip y reference", "Compute regression=eigen_f6+tip_y", "Expose element counts and material constants"],
        "think_code_weak": ["Assemble the small beam matrices", "Run the explicit Euler replay", "Build visible node and line visuals", "Draw the tip load arrow", "Compute eigen and regression diagnostics", "Print no-vis output"],
        "think_code_precise": ["Use exact geometry, material, load, elements, and step count", "Compute mass/stiffness once with numpy", "Interpolate stored samples for visualization", "Update the mutable centerline and node spheres", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My explicit cable replay draws a bent line, but it does not prove the matrix integration or eigenvalue check. What should I repair?",
        "think_repair": ["Keep the cable replay", "Assemble M and K from the element constants", "Advance q and v explicitly from M*a=F-K*q", "Compute mode-6 eigenfrequency", "Print regression error and material constants"],
        "repair_answer": "Targeted repair:\n- Assemble the 15-by-15 mass and stiffness matrices from the four cable/beam elements.\n- Use `a=M^-1(F-Kq)`, then `q+=dt*v`, `v+=dt*a` for the manual explicit update.\n- Render all five nodes and the mutable centerline instead of only drawing a static line.\n- Add a moving `-1000 N` tip-load arrow.\n- In `--no-vis`, print tip position, mode-6 eigenfrequency, final tip displacement, replay scale, regression error, and material constants.",
        "code_note": "The record connects a numerical integration mechanism to a visible PyChrono replay and a compact regression check.",
    }


def main() -> int:
    configs = [ode1_config(), rotor_config(), lugre_config(), explicit_cable_config()]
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
