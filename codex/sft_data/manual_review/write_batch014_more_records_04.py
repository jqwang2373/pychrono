#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_014_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000277",
    "pychrono_manual_gold_v2_000278",
    "pychrono_manual_gold_v2_000279",
    "pychrono_manual_gold_v2_000280",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def flexible_rotor_config() -> dict:
    diagnostics = ["center_gap", "avg_internal_gap", "min_internal_gap", "max_internal_gap", "omega_left_x", "omega_right_x", "omega_mismatch_x", "bearing_k", "bearing_d", "internal_k", "internal_d", "torque_x", "internal_springs", "bearing_coils", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/flexible_rotor_3d_test.py",
        "source_group": "ports",
        "domain": "flexible_rotor_two_half_coil_springs",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadBodyTorque"],
        "constants": {"LENGTH": 1.0, "MASS": 1.0, "BEARING_K": 800.0, "INTERNAL_K": 3200.0, "TORQUE_X": 0.5, "N_INTERNAL_SPRINGS": 4, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "two-half flexible rotor with internal coil springs",
        "mechanism_summary": "Two short rotor halves are supported by bearing bushings and connected by four perimeter Cartesian spring-dampers; all bearing/internal springs have explicit coil visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with center gap, internal marker gaps, x-spin of both halves, spring constants, torque, coil counts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "left_rotor_half", "api": "ChBody", "mass": 1.0, "visual": "blue disk, shaft stub, axes, perimeter markers"},
            {"name": "right_rotor_half", "api": "ChBody", "mass": 1.0, "visual": "red disk, shaft stub, axes, perimeter markers"},
            {"name": "bearing_supports", "api": "ChBodyEasyBox", "count": 2, "fixed": True},
        ],
        "links": [
            {"api": "ChLinkBushing", "count": 2, "role": "bearing Cartesian spring-dampers", "k": [800, 800, 800], "c": "2*zeta*sqrt(k/m)"},
            {"api": "ChLinkBushing", "count": 4, "role": "internal perimeter Cartesian spring-dampers", "k": [3200, 3200, 3200]},
            {"api": "ChLinkTSDA", "count": 6, "visual": "ChVisualShapeSpring coils for bearings and internal springs"},
        ],
        "loads": [{"api": "ChLoadBodyTorque", "body": "left_rotor_half", "torque": [0.5, 0, 0]}],
        "validation": {"equations": ["gap_i=||right_marker_i-left_marker_i||", "omega_mismatch_x=omega_left_x-omega_right_x"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000277",
        "name": "two-half flexible rotor",
        "metadata": metadata,
        "graph": graph,
        "code_file": "flexible_rotor_3d_coils_curated.py",
        "weak_prompt": "Can you make a PyChrono flexible-rotor demo where two rotor halves are tied together by visible coil springs and bearing supports, with a no-vis gap check?",
        "precise_prompt": "Write a PyChrono two-half flexible rotor with zero gravity, two 1 kg rotor halves, disk radius 0.5, rotor length 0.1, two Cartesian bearing bushings with `k=800`, damping ratio 0.002, four perimeter internal Cartesian bushings with `k=3200`, internal damping ratio 0.2, an x torque of 0.5 on the left half, explicit `ChLinkTSDA` coil visuals for all four internal springs and both bearing springs, visible shaft/disk/axis/perimeter markers, dt=0.001, and no-vis diagnostics for center gap, average/min/max internal marker gaps, left/right x angular speed, x-speed mismatch, bearing/internal stiffness and damping, torque, internal spring count, bearing coil count, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a two-piece rotor connected by internal spring-dampers and bearing coils.",
        "nl2api_precise_user": "Give me the graph for a flexible rotor with two halves, two bearing bushings, four perimeter internal bushings, six coil visuals, and a 0.5 N m x torque.",
        "think_api2nl_weak": ["Read the graph as a two-half flexible rotor", "Mention bearing bushings and internal perimeter spring-dampers", "Ask for coils on every spring visual", "Use marker gaps to verify the internal connection", "Require angular speed and stiffness diagnostics"],
        "think_api2nl_precise": ["Preserve masses, geometry, bearing k, internal k, damping ratios, torque, and dt", "Map physical spring-dampers to ChLinkBushing", "Map every visible spring to ChLinkTSDA plus ChVisualShapeSpring", "Compute internal marker gaps from transformed local markers", "Require coil counts and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create two visible rotor half bodies", "Add two bearing Cartesian bushings", "Add four internal perimeter bushings", "Add six coil visuals and torque load", "Validate gaps and x-spin"],
        "think_nl2api_precise": ["Set bearing damping from zeta=0.002", "Set internal damping from zeta=0.2", "Place four spring markers around radius 0.5", "Use ChLoadBodyTorque on the left half", "Expose center_gap, marker gaps, omega mismatch, constants, and counts"],
        "think_code_weak": ["Build supports and two rotor halves", "Add physical bushings for bearing and internal stiffness", "Add ChVisualShapeSpring coils for all springs", "Apply x torque to the left half", "Run no-vis dynamics", "Print gap, speed, constant, and count diagnostics"],
        "think_code_precise": ["Use exact rotor geometry and inertias", "Create bearing and internal bushing matrices", "Create coil-only TSDA links for visualization", "Measure transformed perimeter marker gaps", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My flexible rotor model uses bushing stiffness, but visually the internal springs are missing and I only print the rotor positions. What should I repair?",
        "think_repair": ["Keep the two-half rotor and bushing stiffness", "Add TSDA coil visuals for internal and bearing springs", "Place internal markers around the rotor radius", "Compute transformed marker gaps", "Print gap and angular-speed diagnostics"],
        "repair_answer": "Targeted repair:\n- Keep `ChLinkBushing` for the physical Cartesian spring-dampers.\n- Add separate `ChLinkTSDA` links with `ChVisualShapeSpring` for all four internal springs and both bearing supports.\n- Add perimeter marker spheres at the internal spring endpoints.\n- Print center gap, per-spring gap statistics, left/right x angular speeds, stiffness/damping constants, torque, and coil counts in `--no-vis`.",
        "code_note": "The important distinction is physical stiffness in bushings plus separate coil visuals for inspectable springs.",
    }


def laval2d_config() -> dict:
    diagnostics = ["shaft", "orbit_radius", "omega_z", "force", "force_mag", "omega0", "omega_initial", "stiffness", "damping", "eccentricity", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/laval_rotor_2d_test.py",
        "source_group": "ports",
        "domain": "planar_laval_rotor_bearing_whirl",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadBodyForce"],
        "constants": {"MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING_RATIO": 0.005, "EPS": 0.01, "OMEGA_INITIAL": 25.0, "LOAD_AMPLITUDE": 0.35, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "planar Laval rotor with bearing coil",
        "mechanism_summary": "A planar Laval rotor spins with eccentric shaft marker, Cartesian bearing bushing, forward/backward lateral force option, and an offset coil visual for the bearing support.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with shaft orbit, spin, applied lateral force, frequency constants, stiffness/damping, eccentricity, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "rotor", "api": "ChBody", "mass": 1.6, "visual": "disc, spoke, eccentric shaft marker"}, {"name": "support", "api": "ChBodyEasyBox", "fixed": True}],
        "links": [{"api": "ChLinkBushing", "role": "x/y bearing spring-damper", "k": [4000, 4000, 0], "c": [0.8, 0.8, 0]}, {"api": "ChLinkTSDA", "visual": "offset coil bearing spring"}],
        "loads": [{"api": "ChLoadBodyForce", "equation": ["Fx=0.35*sin(omega_initial*t)", "Fy=sign*0.35*cos(phi_z)"], "application_point": [0, -0.01, 0]}],
        "validation": {"equations": ["orbit_radius=sqrt(shaft_x^2+shaft_y^2)", "force_mag=sqrt(Fx^2+Fy^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000278",
        "name": "planar Laval rotor",
        "metadata": metadata,
        "graph": graph,
        "code_file": "laval_rotor_2d_curated.py",
        "weak_prompt": "Can you build a small PyChrono Laval rotor with an eccentric shaft marker, a bearing spring drawn as a coil, and a no-vis orbit-force summary?",
        "precise_prompt": "Write a PyChrono planar Laval rotor with zero gravity, mass 1.6, disc radius 0.5, visible disc radius 0.16, bearing stiffness 4000 in x/y, damping ratio 0.005 giving damping 0.8, eccentricity 0.01, initial z spin `0.5*sqrt(k/m)=25`, lateral force amplitude 0.35 with forward/backward sign option, one `ChLinkBushing` bearing, one offset `ChLinkTSDA` coil visual, visible support/disc/spoke/shaft marker, dt=0.001, and no-vis diagnostics for shaft position, orbit radius, omega_z, force vector/magnitude, omega0, initial omega, stiffness, damping, eccentricity, body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for a planar Laval rotor on a Cartesian bearing with a visible support spring.",
        "nl2api_precise_user": "Give me the graph for a 1.6 kg planar Laval rotor with k=4000, c=0.8, eccentricity 0.01, z spin 25, and a 0.35 lateral whirl force.",
        "think_api2nl_weak": ["Read the graph as a planar Laval rotor", "Mention the eccentric shaft marker", "Ask for bushing bearing plus coil visual", "Use orbit radius and force magnitude for validation", "Require forward/backward force option"],
        "think_api2nl_precise": ["Preserve mass, stiffness, damping, eccentricity, spin, force amplitude, and dt", "Map the bearing to ChLinkBushing", "Map the visual spring to ChLinkTSDA plus ChVisualShapeSpring", "Compute shaft point from the rotor transform", "Require force and orbit diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create support and visible rotor body", "Attach Cartesian bearing bushing", "Add offset coil spring visual", "Apply lateral force at eccentric shaft point", "Validate shaft orbit and force"],
        "think_nl2api_precise": ["Set omega0=sqrt(k/m)", "Set omega_initial=0.5*omega0", "Use Fx=A*sin(omega_initial*t)", "Use Fy=sign*A*cos(phi_z)", "Compute orbit_radius and force_mag"],
        "think_code_weak": ["Build support and rotor visuals", "Add ChLinkBushing bearing", "Add coil visual for the support spring", "Update rotating force each step", "Run no-vis dynamics", "Print orbit, force, and constant diagnostics"],
        "think_code_precise": ["Use exact constants and force law", "Compute shaft marker with TransformPointLocalToParent", "Compute force magnitude and orbit radius", "Expose mode, stiffness, damping, and counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My Laval rotor has the bearing bushing, but the bearing spring is just a line and the output does not show the orbit force. How should I repair it?",
        "think_repair": ["Keep the bushing as the physical bearing", "Replace the line with a ChVisualShapeSpring coil", "Compute the eccentric shaft marker position", "Update the lateral force from rotor phase", "Print orbit radius and force magnitude"],
        "repair_answer": "Targeted repair:\n- Keep `ChLinkBushing` for the Cartesian bearing stiffness/damping.\n- Add an offset `ChLinkTSDA` with `ChVisualShapeSpring` for the bearing visual.\n- Compute the shaft point from the rotor local eccentric marker.\n- Update the lateral force every step from spin phase and mode sign.\n- In `--no-vis`, print shaft position, orbit radius, omega, force vector/magnitude, constants, and object counts.",
        "code_note": "The code separates the physical bushing from the visual coil, which is the key PyChrono modeling detail.",
    }


def eigenmode_config() -> dict:
    diagnostics = ["mode", "omega", "first_omegas", "phase", "mass_x", "max_abs_mode", "modal_norm", "max_abs_displacement", "spring_energy", "mass", "stiffness", "damping", "masses", "springs", "visible_bodies", "chrono_bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/n_mass_oscillator_eigenmodes.py",
        "source_group": "ports",
        "domain": "n_mass_spring_chain_eigenmodes",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "numpy.linalg.eigh"],
        "constants": {"N": 12, "MASS": 1.0, "STIFFNESS": 800.0, "DAMPING": 2.0, "REST": 0.2, "MODE_AMPLITUDE": 0.08, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "12-mass spring-chain eigenmode replay",
        "mechanism_summary": "A 12-mass 1D spring chain assembles the stiffness matrix, computes eigenmodes with `numpy.linalg.eigh`, normalizes each mode, and animates a selected mode through visible mass spheres and coil springs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed for mode 3 with first six eigenfrequencies, modal phase, endpoint positions, displacement amplitude, spring energy proxy, constants, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "modal replay visual host"},
        "state": {"matrix": "12x12 stiffness/mass-normalized matrix", "equations": ["K_00 += k", "K_i_i += k, K_i+1_i+1 += k, K_i_i+1 -= k", "omega=sqrt(lambda)"], "mode_animation": "x_i=(i+1)*REST+A*phi_i*sin(omega*t)"},
        "bodies": [{"api": "ChBodyEasySphere", "count": 12, "role": "fixed visual mass markers"}, {"api": "ChBodyEasySphere", "role": "fixed anchor"}],
        "links": [{"api": "ChLinkTSDA", "count": 12, "k": 800, "c": 2, "visual": "coil springs"}],
        "validation": {"equations": ["modal_norm=||phi||", "spring_energy=sum(0.5*k*(u_i-u_i-1)^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000279",
        "name": "12-mass eigenmode chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "n_mass_eigenmode_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono demo that shows the eigenmodes of a 1D chain of masses and springs, with coil springs and a no-vis frequency summary?",
        "precise_prompt": "Write a PyChrono 12-mass 1D spring-chain eigenmode replay with mass 1, stiffness 800, damping 2, rest spacing 0.2, selected mode default 3, amplitude 0.08, zero gravity, a stiffness matrix solved with `numpy.linalg.eigh`, normalized mode shapes, visible mass spheres, a fixed anchor, 12 `ChLinkTSDA` coil springs, dt=0.001, and no-vis diagnostics for selected mode, omega, first six omegas, modal phase, first/last mass x positions, max absolute mode value, modal norm, max displacement, spring-energy proxy, mass/stiffness/damping, mass count, spring count, visible body count, Chrono body count, and link count.",
        "nl2api_weak_user": "I need a PyChrono API graph for visualizing eigenmodes of a mass-spring chain.",
        "nl2api_precise_user": "Give me the graph for a 12-mass spring chain with k=800, c=2, rest spacing 0.2, and mode-shape animation from the stiffness eigenvectors.",
        "think_api2nl_weak": ["Read the graph as a modal replay of a spring chain", "Mention matrix eigenvalue solve", "Ask for visible masses and coil springs", "Use first eigenfrequencies as validation", "Require selected mode diagnostics"],
        "think_api2nl_precise": ["Preserve N, mass, k, c, rest spacing, amplitude, and mode index", "Map mass markers to ChBodyEasySphere", "Map springs to ChLinkTSDA with ChVisualShapeSpring", "Compute omega=sqrt(lambda)", "Require modal norm and spring energy proxy"],
        "think_nl2api_weak": ["Use ChSystemNSC as a visual host", "Assemble the fixed-free chain stiffness matrix", "Compute eigenpairs with eigh", "Animate positions from the chosen normalized mode", "Validate frequencies and displacement amplitude"],
        "think_nl2api_precise": ["Add wall stiffness at the first mass", "Normalize each eigenvector by max absolute component", "Use x_i=(i+1)*REST+A*phi_i*sin(omega*t)", "Compute spring energy from relative modal displacements", "Expose visible and Chrono body counts"],
        "think_code_weak": ["Assemble the 12x12 matrix", "Compute eigenfrequencies and mode shapes", "Create visible masses and coil springs", "Advance replay time without physical dynamics", "Compute modal displacement and energy proxy", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact chain constants and mode default", "Normalize eigenvectors consistently", "Update mass positions from the selected mode", "Report first six omegas and endpoint positions", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My eigenmode chain draws masses, but it does not compute the actual modes and the springs are not shown as coils. What should I repair?",
        "think_repair": ["Keep the mass-spring chain", "Assemble and solve the stiffness eigenproblem", "Normalize each mode shape", "Render every spring as a ChVisualShapeSpring coil", "Print frequency and mode diagnostics"],
        "repair_answer": "Targeted repair:\n- Build the 12-by-12 stiffness matrix for the wall-plus-neighbor spring chain.\n- Use `numpy.linalg.eigh(K/M)` and `omega=sqrt(lambda)`.\n- Normalize each mode shape by its largest component.\n- Animate mass positions from the selected mode and render all springs with `ChVisualShapeSpring`.\n- In `--no-vis`, print first frequencies, selected mode, endpoint positions, max displacement, energy proxy, and counts.",
        "code_note": "The training signal is the matrix-to-visualization mapping, not just drawing a row of masses.",
    }


def fwbw_config() -> dict:
    diagnostics = ["mode", "pos", "radial_offset", "omega_x", "force", "force_mag", "torque_x", "omega0", "stiffness", "damping", "bearing_count", "coil_count", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_rotor_3d_fwbw.py",
        "source_group": "ports",
        "domain": "forward_backward_whirl_laval_rotor",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadBodyTorque", "ChLoadBodyForce"],
        "constants": {"LENGTH": 1.0, "MASS": 2.0, "RADIUS": 0.75, "STIFFNESS": 800.0, "TORQUE_X": 0.4, "LOAD_FACTOR": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_014_partial",
        "mechanism_title": "forward/backward whirl Laval rotor",
        "mechanism_summary": "A torque-driven 3D Laval rotor is supported by two Cartesian bearing bushings and excited by a rotating lateral force with selectable forward/backward sign; both bearing springs are shown as coil visuals.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed in backward-whirl mode with rotor position, radial offset, x spin, rotating force vector, torque, support constants, bearing/coil counts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "rotor", "api": "ChBody", "mass": 2.0, "visual": "disc, shaft, body axes"}, {"name": "bearing_supports", "api": "ChBodyEasyBox", "count": 2, "fixed": True}],
        "links": [{"api": "ChLinkBushing", "count": 2, "role": "left/right Cartesian bearing supports", "k": [800, 800, 800]}, {"api": "ChLinkTSDA", "count": 2, "visual": "bearing coil springs"}],
        "loads": [{"api": "ChLoadBodyTorque", "torque": [0.4, 0, 0]}, {"api": "ChLoadBodyForce", "equation": ["Fy=sign*cos(phi_x)", "Fz=sin(phi_x)"], "application_point": [0.7, 0, 0]}],
        "validation": {"equations": ["radial_offset=sqrt(y^2+z^2)", "force_mag=sqrt(Fy^2+Fz^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000280",
        "name": "forward/backward whirl rotor",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_rotor_fwbw_curated.py",
        "weak_prompt": "Can you make a PyChrono Laval rotor that can show forward or backward whirl, with bearing coil visuals and a no-vis force/orbit check?",
        "precise_prompt": "Write a PyChrono forward/backward whirl Laval rotor with zero gravity, length 1, mass 2, rotor radius 0.75, disk length 0.2, bearing stiffness 800, damping ratio 0.002, x torque 0.4, lateral load factor 1.0, selectable `--mode fw|bw` using `Fy=sign*cos(phi_x)`, `Fz=sin(phi_x)`, two Cartesian bearing bushings, two `ChLinkTSDA` coil bearing visuals, visible supports/disc/shaft/body axes/force arrow, dt=0.001, and no-vis diagnostics for mode, rotor position, radial offset, x angular speed, force vector/magnitude, torque, omega0, stiffness, damping, bearing count, coil count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a torque-driven Laval rotor with forward/backward rotating lateral force.",
        "nl2api_precise_user": "Give me the graph for a 2 kg Laval rotor with k=800 bearings, x torque 0.4, rotating force `Fy=sign*cos(phi_x)`, `Fz=sin(phi_x)`, and coil bearing visuals.",
        "think_api2nl_weak": ["Read the graph as a forward/backward whirl rotor", "Mention torque-driven spin and rotating force", "Ask for two bearing bushings and coil visuals", "Use radial offset and force magnitude for validation", "Require mode sign in diagnostics"],
        "think_api2nl_precise": ["Preserve length, mass, radius, stiffness, damping ratio, torque, force law, and dt", "Map physical supports to ChLinkBushing", "Map visual springs to ChLinkTSDA coils", "Update force from rotor x phase", "Require bearing/coil counts and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create rotor and two fixed supports", "Add two Cartesian bearing bushings", "Add two coil visuals", "Apply torque and rotating lateral force", "Validate radial offset and force vector"],
        "think_nl2api_precise": ["Set omega0=sqrt(2*k/m)", "Set damping=2*omega0*zeta*m", "Use sign=-1 for backward whirl and +1 for forward whirl", "Compute force_mag and radial_offset", "Expose mode, torque, constants, and counts"],
        "think_code_weak": ["Build the rotor/support scene", "Add bushing bearings and coil visuals", "Apply x torque and rotating side force", "Advance no-vis dynamics", "Compute radial offset and force magnitude", "Print diagnostics"],
        "think_code_precise": ["Use exact rotor constants and inertia", "Compute force from current x rotation angle", "Draw a mutable force arrow", "Report mode, position, omega, force, and support constants", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My FW/BW rotor only applies torque; it does not update the lateral whirl force or draw the bearing springs properly. What should I repair?",
        "think_repair": ["Keep the Laval rotor and torque", "Add rotating force from rotor phase", "Use mode sign for forward/backward whirl", "Render bearing springs as coils", "Print radial offset and force vector"],
        "repair_answer": "Targeted repair:\n- Add the lateral `ChLoadBodyForce` at the off-center shaft point.\n- Update it every step with `Fy=sign*cos(phi_x)` and `Fz=sin(phi_x)`.\n- Keep physical bearing stiffness in `ChLinkBushing` links.\n- Add separate `ChLinkTSDA` + `ChVisualShapeSpring` bearing coil visuals.\n- In `--no-vis`, print mode, rotor position, radial offset, omega_x, force vector/magnitude, torque, constants, bearing count, and coil count.",
        "code_note": "The record emphasizes force phase, whirl direction, and coil-bearing visualization.",
    }


def main() -> int:
    configs = [flexible_rotor_config(), laval2d_config(), eigenmode_config(), fwbw_config()]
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
