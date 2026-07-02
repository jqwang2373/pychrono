#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000237",
    "pychrono_manual_gold_v2_000238",
    "pychrono_manual_gold_v2_000239",
    "pychrono_manual_gold_v2_000240",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def momentum_config() -> dict:
    diagnostics = ["vx", "x", "momentum_x", "momentum_error", "kinetic_energy", "energy_ratio", "last_sphere_speed", "max_last_sphere_speed", "min_gap", "contacts", "max_contacts", "spheres", "incoming_x", "radius", "restitution", "bodies", "links"]
    metadata = {
        "source_file": "codex/meaningful_demos/momentum_transfer.py",
        "source_group": "meaningful_demos",
        "domain": "elastic_momentum_transfer_row",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChContactMaterialNSC", "ChBodyEasyBox", "ChVisualSystemIrrlicht"],
        "constants": {"RADIUS": 0.35, "SPACING": "2.02*RADIUS", "INCOMING_X": -0.95, "INITIAL_SPEED": 4.0, "RESTITUTION": 0.92, "STEP": 0.0008},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "nearly elastic momentum-transfer sphere row",
        "mechanism_summary": "A low-friction row of seven visible NSC spheres shows Newton-cradle-style momentum transfer from an incoming sphere to the last target sphere.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with row velocities, momentum conservation error, energy ratio, last-sphere speed, contact counts, and geometry constants."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "collision": "BULLET", "solver": "PSOR"},
        "material": {"api": "ChContactMaterialNSC", "friction": 0.0, "restitution": 0.92},
        "bodies": [
            {"name": "incoming_sphere", "api": "ChBodyEasySphere", "radius": 0.35, "initial_position": [-0.95, 0.75, 0], "initial_velocity": [4, 0, 0], "visual": "yellow sphere"},
            {"name": "target_spheres", "api": "ChBodyEasySphere", "count": 6, "spacing": "2.02*radius", "initial_velocity": [0, 0, 0], "visual": "blue row with green final sphere"},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "gray alignment rail"},
        ],
        "equations": ["p_x=sum(m_i*v_i.x)", "E=sum(0.5*m_i*|v_i|^2)", "min_gap=min(|x_i+1-x_i|-2R)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000237",
        "name": "momentum transfer row",
        "metadata": metadata,
        "graph": graph,
        "code_file": "momentum_transfer_row_curated.py",
        "weak_prompt": "Can you make a PyChrono Newton-cradle-style row of spheres where one incoming ball transfers momentum through the row, and print a no-vis momentum/energy check?",
        "precise_prompt": "Write a PyChrono NSC Bullet momentum-transfer row with zero gravity, seven visible spheres of radius 0.35, friction 0, restitution 0.92, an incoming yellow sphere at x=-0.95 with x velocity 4, six target spheres spaced by `2.02*radius`, a visual rail, PSOR solver with 60 iterations, dt=0.0008, and no-vis diagnostics for all x velocities and positions, total x momentum and momentum error, kinetic energy and energy ratio, last-sphere speed and max last-sphere speed, minimum gap, current/max contacts, sphere count, incoming x, radius, restitution, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a small momentum-transfer row of nearly elastic spheres.",
        "nl2api_precise_user": "Give me the graph for seven NSC spheres with radius 0.35, restitution 0.92, zero friction, incoming x=-0.95, initial speed 4, and momentum/energy diagnostics.",
        "think_api2nl_weak": ["Read the graph as a Newton-cradle-like contact row", "Mention visible spheres and an incoming ball", "Ask for low-friction high-restitution contact", "Use p_x=sum(m*v_x) and energy ratio as checks", "Require last-sphere speed and contact diagnostics"],
        "think_api2nl_precise": ["Preserve radius, spacing, incoming pose, speed, restitution, friction, solver, and step", "Map spheres to ChBodyEasySphere with NSC contact", "Map the rail to visual-only alignment geometry", "Use momentum_error and energy_ratio for validation", "Require all row velocities and contacts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity and Bullet collision", "Create one incoming contact sphere and six target spheres", "Use frictionless high-restitution NSC material", "Add a visual rail but keep it non-colliding", "Validate momentum, energy, last-sphere speed, and contacts"],
        "think_nl2api_precise": ["Map R=0.35 and spacing=2.02R", "Map incoming x=-0.95 and vx=4", "Map restitution=0.92 and friction=0", "Map p_x=sum(m_i*v_i.x) and E=sum(0.5*m_i*v_i^2)", "Expose min_gap and max_contacts"],
        "think_code_weak": ["Build the zero-gravity NSC contact system", "Create the visible sphere row with one incoming body", "Use restitution to transfer momentum along the row", "Advance long enough for contact in the validator window", "Compute momentum and kinetic energy before and after", "Print row velocity, last-sphere speed, and contact diagnostics"],
        "think_code_precise": ["Use exact radius, spacing, incoming x, initial speed, restitution, solver, and dt", "Color the incoming, middle, and final spheres distinctly", "Keep the rail as visualization only", "Track max last-sphere speed and max contacts", "Print momentum_error and energy_ratio", "Keep argparse --no-vis runnable"],
        "repair_user": "My momentum-transfer demo looks like a row of balls, but the no-vis run finishes before the incoming sphere hits anything and the diagnostics do not prove momentum transfer. What should I repair?",
        "think_repair": ["Keep the nearly elastic sphere-row mechanism", "Place the incoming sphere close enough for short validation", "Use restitution and low friction on all spheres", "Track total x momentum and kinetic energy", "Print last-sphere speed and contact counts"],
        "repair_answer": "Targeted repair:\n- Use collision-enabled `ChBodyEasySphere` bodies with one shared low-friction, high-restitution `ChContactMaterialNSC`.\n- Put the incoming sphere close enough that a short `--duration 0.2` run reaches the row.\n- Track `p_x=sum(m_i*v_i.x)` and `E=sum(0.5*m_i*|v_i|^2)`.\n- Print every sphere velocity, `momentum_error`, `energy_ratio`, `last_sphere_speed`, `max_last_sphere_speed`, and contact counts.",
        "code_note": "The no-vis output verifies the physical contact transfer, not just the rendered sphere row.",
    }


def seismic_config() -> dict:
    diagnostics = ["base_x", "base_v", "stiff_x", "isolated_x", "stiff_drift", "isolated_drift", "peak_drifts", "spring_forces", "max_forces", "input_amp", "freq", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "codex/meaningful_demos/seismic_isolation.py",
        "source_group": "meaningful_demos",
        "domain": "seismic_isolation_tsda_comparison",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeBox"],
        "constants": {"AMP": 0.35, "FREQ": 1.15, "STIFF_K": 700.0, "STIFF_C": 7.0, "ISOLATED_K": 75.0, "ISOLATED_C": 18.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "stiff versus isolated structure on shaking bases",
        "mechanism_summary": "Two visible structures ride sinusoidally moved bases through TSDA isolators: a stiff red support and a softer, more damped blue isolated support.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with base input, drifts, spring forces, peak drifts/forces, isolator constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "input": {"equation": "x_base=0.35*sin(2*pi*1.15*t)", "velocity": "0.35*2*pi*1.15*cos(2*pi*1.15*t)"},
        "bodies": [
            {"name": "stiff_base", "api": "ChBody", "fixed": True, "visual": "gray base and anchor post"},
            {"name": "isolated_base", "api": "ChBody", "fixed": True, "visual": "gray base and anchor post"},
            {"name": "stiff_structure", "api": "ChBodyEasyBox", "mass": 10.0, "visual": "red tower"},
            {"name": "isolated_structure", "api": "ChBodyEasyBox", "mass": 10.0, "visual": "blue tower"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "between": ["stiff_structure", "stiff_base"], "rest_length": 0.75, "k": 700.0, "c": 7.0, "visual": "red coil"},
            {"api": "ChLinkTSDA", "between": ["isolated_structure", "isolated_base"], "rest_length": 0.75, "k": 75.0, "c": 18.0, "visual": "blue coil"},
        ],
        "validation": {"equations": ["drift=x_structure-x_base", "F=-k*(L-L0)-c*Ldot"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000238",
        "name": "seismic isolation comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "seismic_isolation_pair_curated.py",
        "weak_prompt": "Can you make a PyChrono seismic-isolation comparison with a stiff structure and a softer isolated one on the same shaking input, with coil springs and no-vis drift/force diagnostics?",
        "precise_prompt": "Write a PyChrono zero-gravity seismic-isolation comparison with two moving fixed bases driven by `x=0.35*sin(2*pi*1.15*t)`, two 10 kg visible box structures, a stiff red `ChLinkTSDA` isolator with rest length 0.75, k=700, c=7, and a blue isolated `ChLinkTSDA` with rest length 0.75, k=75, c=18. Render both isolators as `ChVisualShapeSpring` coils, use dt=0.001, and print no-vis diagnostics for base x/velocity, both structure x positions, drift relative to base, peak drifts, current/max spring forces, input amplitude, frequency, k/c values, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for comparing a stiff support and a soft damped seismic isolator.",
        "nl2api_precise_user": "Give me the graph for two TSDA-supported structures on sine-moving bases: k/c 700/7 versus 75/18, amplitude 0.35, frequency 1.15 Hz.",
        "think_api2nl_weak": ["Read the graph as a two-structure seismic isolation comparison", "Mention the same sinusoidal base input for both cases", "Ask for TSDA springs rendered as coils", "Use drift=x_structure-x_base and spring force as diagnostics", "Require peak drift and max force checks"],
        "think_api2nl_precise": ["Preserve base input amplitude/frequency, masses, rest length, k/c pairs, and dt", "Map the base motion to SetPos and SetPosDt each step", "Map isolators to ChLinkTSDA with ChVisualShapeSpring", "Use F=-k*(L-L0)-c*Ldot", "Require stiff versus isolated drift and force outputs"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create two fixed moving bases with visual anchor posts", "Create two dynamic structure boxes", "Connect each structure to its base with a TSDA coil", "Validate base input, drifts, and spring forces"],
        "think_nl2api_precise": ["Map x_base=0.35*sin(2*pi*1.15*t)", "Map stiff isolator k=700 c=7", "Map isolated support k=75 c=18", "Map rest length 0.75 and structure mass 10", "Expose peak_drifts and max_forces"],
        "think_code_weak": ["Build the two-base, two-structure system", "Move both bases with the same sine input each step", "Attach stiff and soft-damped TSDA links", "Render both isolators as coil springs", "Track structure drift relative to base", "Print drift and force diagnostics"],
        "think_code_precise": ["Use exact amplitude, frequency, k/c values, rest length, mass, and dt", "Update fixed base position and velocity before stepping", "Use ChLinkTSDA for the isolators, not visual rods", "Track peak drift and max force for each case", "Print constants and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My seismic-isolation scene moves two platforms, but the springs are just visual lines and the no-vis output does not compare drift or force. What should I repair?",
        "think_repair": ["Keep the stiff-versus-isolated comparison", "Drive both bases with the same sine displacement and velocity", "Use real ChLinkTSDA isolators", "Render each isolator with ChVisualShapeSpring", "Print drift and force metrics for both structures"],
        "repair_answer": "Targeted repair:\n- Replace line-only connectors with `ChLinkTSDA` isolators.\n- Set rest length, stiffness, and damping separately for the stiff and isolated cases.\n- Add `ChVisualShapeSpring` to each TSDA link.\n- In `--no-vis`, update the base sine motion, then print base x/velocity, structure drift, peak drift, spring forces, max forces, and object counts.",
        "code_note": "The example teaches base excitation plus TSDA isolation, with the drift comparison tied directly to the sine input.",
    }


def tmd_config() -> dict:
    diagnostics = ["no_damper_x", "tmd_tower_x", "absorber_x", "relative_absorber_x", "peak_x", "max_absorber_relative", "support_forces", "absorber_force", "max_absorber_force", "tower_mass", "absorber_mass", "support_k", "absorber_k", "support_c", "absorber_c", "bodies", "links"]
    metadata = {
        "source_file": "codex/meaningful_demos/tuned_mass_damper.py",
        "source_group": "meaningful_demos",
        "domain": "tuned_mass_damper_tsda",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"TOWER_MASS": 20.0, "ABSORBER_MASS": 2.0, "SUPPORT_K": 85.0, "SUPPORT_C": 0.9, "ABSORBER_K": 8.5, "ABSORBER_C": 1.6, "INITIAL_OFFSET": 0.65, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "tuned mass damper on a flexible tower",
        "mechanism_summary": "A plain tower and a tower with a small yellow absorber mass start displaced; support and absorber TSDA coil springs show the tuned-mass-damper load path.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tower and absorber positions, relative absorber motion, peak displacement, support/absorber forces, constants, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "plain_anchor", "api": "ChBodyEasyBox", "fixed": True},
            {"name": "tmd_anchor", "api": "ChBodyEasyBox", "fixed": True},
            {"name": "plain_tower", "api": "ChBodyEasyBox", "mass": 20.0, "initial_x": 0.65, "visual": "red tower"},
            {"name": "tower_with_tmd", "api": "ChBodyEasyBox", "mass": 20.0, "initial_x": 0.65, "visual": "blue tower"},
            {"name": "absorber", "api": "ChBodyEasyBox", "mass": 2.0, "initial_x": 0.65, "visual": "yellow top mass"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "between": ["plain_tower", "plain_anchor"], "rest_length": 0.9, "k": 85.0, "c": 0.9, "visual": "red coil"},
            {"api": "ChLinkTSDA", "between": ["tower_with_tmd", "tmd_anchor"], "rest_length": 0.9, "k": 85.0, "c": 0.9, "visual": "blue coil"},
            {"api": "ChLinkTSDA", "between": ["absorber", "tower_with_tmd"], "rest_length": 0.4, "k": 8.5, "c": 1.6, "visual": "yellow coil"},
        ],
        "validation": {"equations": ["relative_absorber_x=x_absorber-x_tower", "peak_x=max(|x_tower|)", "F=-k*(L-L0)-c*Ldot"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000239",
        "name": "tuned mass damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "tuned_mass_damper_curated.py",
        "weak_prompt": "Can you make a PyChrono tuned mass damper demo with a plain tower next to a tower carrying a small absorber mass, using visible coil springs and headless peak-displacement checks?",
        "precise_prompt": "Write a PyChrono zero-gravity tuned-mass-damper comparison with two 20 kg visible tower boxes starting at x=0.65, two fixed anchor boxes at x=-0.9, support `ChLinkTSDA` springs with rest length 0.9, k=85, c=0.9, and a 2 kg yellow absorber box on the second tower connected by a `ChLinkTSDA` with rest length 0.4, k=8.5, c=1.6. Render all springs as `ChVisualShapeSpring` coils, use dt=0.001, and print no-vis diagnostics for plain tower x, TMD tower x, absorber x, absorber relative x, peak tower displacements, max absorber relative motion, support forces, absorber force/max force, masses, stiffness/damping constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a tower with and without a tuned mass damper.",
        "nl2api_precise_user": "Give me the graph for two 20 kg towers, a 2 kg absorber, support TSDA k=85 c=0.9, absorber TSDA k=8.5 c=1.6, and peak/relative-motion diagnostics.",
        "think_api2nl_weak": ["Read the graph as a tuned mass damper comparison", "Mention the plain tower and absorber-equipped tower", "Ask for TSDA coil springs, not rods", "Use relative absorber motion and peak x as checks", "Require support and absorber force outputs"],
        "think_api2nl_precise": ["Preserve masses, initial offset, support and absorber rest lengths, k/c values, and dt", "Map anchors and towers to visible ChBodyEasyBox bodies", "Map all load paths to ChLinkTSDA", "Use relative_absorber_x=x_absorber-x_tower", "Require max absorber force and object counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed anchors and two tower bodies", "Add a small absorber mass to one tower", "Connect support and absorber springs with ChLinkTSDA", "Validate peak tower x and relative absorber motion"],
        "think_nl2api_precise": ["Map tower mass 20 and absorber mass 2", "Map support TSDA L0=0.9 k=85 c=0.9", "Map absorber TSDA L0=0.4 k=8.5 c=1.6", "Map initial x offset 0.65", "Expose peak_x, max_absorber_relative, and forces"],
        "think_code_weak": ["Build the two-tower zero-gravity comparison", "Create fixed anchors and visible boxes", "Attach support TSDA links to both towers", "Attach a smaller absorber to one tower with another TSDA", "Render every spring as a coil", "Print peak displacement, relative motion, and force diagnostics"],
        "think_code_precise": ["Use exact masses, offsets, rest lengths, stiffness, damping, and dt", "Create the absorber as a separate dynamic body", "Use ChLinkTSDA for both support and absorber paths", "Track peak tower displacement and absorber relative displacement", "Print spring forces and constants", "Keep argparse --no-vis runnable"],
        "repair_user": "My tuned-mass-damper demo has the yellow mass drawn on top of the tower, but it is not a separate dynamic body and the connector is not a real spring. What should I repair?",
        "think_repair": ["Keep the plain-versus-TMD comparison", "Create the absorber as its own ChBodyEasyBox", "Connect it to the tower with ChLinkTSDA", "Render the absorber link as a coil spring", "Print relative absorber motion and force diagnostics"],
        "repair_answer": "Targeted repair:\n- Make the absorber a separate dynamic body with its own mass and inertia.\n- Connect the absorber to the tower with `ChLinkTSDA`, not a decorative line.\n- Attach `ChVisualShapeSpring` to the support springs and absorber spring.\n- In `--no-vis`, print tower x positions, absorber x, `x_absorber-x_tower`, peak tower displacement, absorber spring force, and constants.",
        "code_note": "The record emphasizes that a tuned mass damper is a coupled second mass with its own spring-damper, not a visual attachment.",
    }


def double_pendulum_config() -> dict:
    diagnostics = ["pend1", "pend2", "pivot2", "angles", "lengths", "max_length_error", "max_angle_gap", "speeds", "max_speed", "mass", "inertia", "bodies", "links"]
    metadata = {
        "source_file": "mbs/double_pendulum/double-pendulum.py",
        "source_group": "mbs",
        "domain": "double_pendulum_revolute_chain",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder"],
        "constants": {"MASS": 1.0, "LENGTH": 1.0, "INERTIA": [0.2, 1.0, 1.0], "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "double pendulum with two revolute joints",
        "mechanism_summary": "Two visible cylindrical pendulum links are connected by revolute joints: the first to ground and the second to the moving tip of the first link.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with link positions, computed moving pivot, angles, length errors, speeds, mass/inertia, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "pivot cylinder"},
            {"name": "pendulum_1", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1, 1], "initial_com": [1, 0, 1], "visual": "red cylinder length 2"},
            {"name": "pendulum_2", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1, 1], "initial_com": [3, 0, 1], "visual": "blue cylinder length 2"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["ground", "pendulum_1"], "pivot": [0, 0, 1]},
            {"api": "ChLinkLockRevolute", "between": ["pendulum_1", "pendulum_2"], "pivot": [2, 0, 1]},
        ],
        "validation": {"equations": ["pivot2=pivot1+2*(COM1-pivot1)", "length_i=|COM_i-pivot_i|", "theta=atan2(-dy,dx)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000240",
        "name": "double pendulum chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "double_pendulum_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono double pendulum with two visible links and a no-vis check that reports angles, hinge geometry, and speeds?",
        "precise_prompt": "Write a PyChrono gravity double-pendulum demo with a fixed ground pivot at `(0,0,1)`, two dynamic `ChBody` links of mass 1 and inertia `(0.2,1,1)`, red and blue cylinder visuals of length 2, the first COM initially at `(1,0,1)`, the second COM at `(3,0,1)`, a `ChLinkLockRevolute` from ground to the first link at `(0,0,1)`, another `ChLinkLockRevolute` from first link to second link at `(2,0,1)`, dt=0.005, and no-vis diagnostics for both COM positions, moving second pivot estimate, link angles, link lengths, max length error, max angle gap, speeds, max speed, mass, inertia, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a two-link double pendulum connected by revolute joints.",
        "nl2api_precise_user": "Give me the graph for a double pendulum with COMs at `(1,0,1)` and `(3,0,1)`, revolute pivots at `(0,0,1)` and `(2,0,1)`, mass 1, inertia `(0.2,1,1)`, and angle/length diagnostics.",
        "think_api2nl_weak": ["Read the graph as a two-link revolute pendulum chain", "Mention visible red and blue cylindrical links", "Ask for no-vis angles, moving pivot, and speed checks", "Use length_i=|COM_i-pivot_i| for validation", "Require body and link counts"],
        "think_api2nl_precise": ["Preserve gravity, masses, inertias, COM positions, pivots, and step", "Map both joints to ChLinkLockRevolute", "Map visuals to ChVisualShapeCylinder on ChBody links", "Compute the moving second pivot from the first link COM", "Require max length error and max angle gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create fixed ground and two dynamic pendulum bodies", "Attach cylinder visuals to both links", "Add two ChLinkLockRevolute joints", "Validate angles, lengths, speeds, and object counts"],
        "think_nl2api_precise": ["Map first pivot to (0,0,1)", "Map second pivot initially to (2,0,1)", "Map COM positions to (1,0,1) and (3,0,1)", "Map mass and inertia values", "Expose max_length_error and max_speed"],
        "think_code_weak": ["Build the ground and two pendulum bodies", "Add red and blue cylinder visuals", "Initialize the two revolute joints", "Advance the gravity-driven double pendulum", "Compute angles from COM-to-pivot vectors", "Print length errors, speeds, and counts"],
        "think_code_precise": ["Use exact pivots, COMs, mass, inertia, visuals, gravity, and dt", "Represent the second pivot as the moving tip of the first link", "Use ChLinkLockRevolute for both hinges", "Compute theta=atan2(-dy,dx)", "Track max length error and max angle gap", "Keep argparse --no-vis runnable"],
        "repair_user": "My double pendulum renders two cylinders, but I connected the second link to a fixed world point instead of the moving end of the first link. How should I repair it?",
        "think_repair": ["Keep the two-link pendulum mechanism", "Use a revolute joint from ground to link one", "Use another revolute joint between link one and link two", "Compute the second pivot from the first link motion for diagnostics", "Print link lengths and angle checks"],
        "repair_answer": "Targeted repair:\n- Keep `pendulum_1` and `pendulum_2` as separate dynamic bodies.\n- Initialize the first `ChLinkLockRevolute` between ground and link one at `(0,0,1)`.\n- Initialize the second `ChLinkLockRevolute` between link one and link two at the shared hinge, initially `(2,0,1)`.\n- In `--no-vis`, estimate the moving second pivot as `pivot1 + 2*(COM1-pivot1)` and print link lengths, angles, speeds, and max length error.",
        "code_note": "The key modeling point is that the second hinge is body-to-body, not a second fixed ground hinge.",
    }


def main() -> int:
    configs = [momentum_config(), seismic_config(), tmd_config(), double_pendulum_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
