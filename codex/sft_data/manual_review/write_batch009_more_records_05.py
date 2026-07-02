#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import BATCH_PATH, MANUAL_DIR, make_records, write_jsonl


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    return [json.loads(line) for line in BATCH_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def pendulum_friction_config() -> dict:
    diagnostics = ["theta", "omega", "com", "com_norm", "tip_speed", "friction_torque", "gravity_torque", "max_abs_omega", "theta_range", "zero_zone", "friction_force", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/pendulum_friction.py",
        "source_group": "ports",
        "domain": "dry_friction_pendulum_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "GRAVITY": 9.81, "ZERO_ZONE_FRICTION": 0.001, "FRICTION_FORCE": 1.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "dry-friction pendulum replay",
        "mechanism_summary": "A rigid pendulum is advanced with a dry-friction torque law and rendered with a visible arm, pivot, tip marker, and offset coil connector visual.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, angular velocity, COM norm, friction/gravity torques, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "manual_integration": "RK4 planar pendulum"},
        "bodies": [{"name": "arm", "api": "ChBodyEasyBox", "kinematic": True, "visual": "rigid arm"}, {"name": "pivot", "api": "ChBodyEasySphere", "fixed": True}, {"name": "tip", "api": "ChBodyEasySphere", "kinematic": True}],
        "links": [{"api": "ChLinkTSDA", "role": "offset dry-friction connector visual", "visual": "ChVisualShapeSpring coil", "k": 0, "c": 0}],
        "force_law": {"gravity_torque": "-m*g*0.5*L*cos(theta)", "friction_torque": "regularized Coulomb torque from tip speed"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000181",
        "name": "dry-friction pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "pendulum_dry_friction_curated.py",
        "weak_prompt": "Can you make a PyChrono pendulum with a dry-friction torque at the tip, show the connector as a coil, and print headless torque diagnostics?",
        "precise_prompt": "Write a PyChrono dry-friction pendulum replay with length 0.8, mass 2.5, gravity 9.81, RK4 step 0.0001, pivot at the origin, arm COM at 0.5*L, dry friction force 1.0 with zero-zone 1e-3 based on tip speed, an offset ChLinkTSDA carrying a ChVisualShapeSpring coil visual for the Cartesian spring-damper connector, and no-vis diagnostics for theta, omega, COM, COM norm, tip speed, friction torque, gravity torque, max abs omega, theta range, zero zone, friction force, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a planar pendulum replay with dry friction and a visible coil connector.",
        "nl2api_precise_user": "Give me the graph for a length 0.8, mass 2.5 pendulum with regularized Coulomb friction force 1.0 at the tip.",
        "think_api2nl_weak": ["Read the graph as a scalar pendulum with dry friction", "Use RK4 for theta and omega", "Render the arm, pivot, and tip as visible bodies", "Use ChLinkTSDA with ChVisualShapeSpring as the offset connector visual", "Ask for torque and COM diagnostics"],
        "think_api2nl_precise": ["Preserve L, m, gravity, friction force, zero zone, and step", "Map gravity torque to -m*g*L/2*cos(theta)", "Map friction torque from tip_speed=L*omega", "Use com_norm=L/2 as a geometry check", "Require max_abs_omega and object counts"],
        "think_nl2api_weak": ["Use a zero-gravity Chrono scene for replay visuals", "Create kinematic arm, pivot, and tip markers", "Create offset proxy bodies for the coil connector", "Advance theta and omega with the dry-friction equation", "Validate torques, tip speed, and COM norm"],
        "think_nl2api_precise": ["Map length and mass to the pendulum inertia", "Map zero-zone Coulomb friction to friction_torque(omega)", "Map x/y COM from theta", "Map the connector visual to ChLinkTSDA plus ChVisualShapeSpring", "Print torque diagnostics in no-vis"],
        "think_code_weak": ["Build the replay scene", "Add visible arm, pivot, and tip marker", "Add an offset coil connector visual", "Integrate theta and omega with RK4", "Compute gravity and friction torque", "Track angular velocity and range", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact length, mass, friction force, zero zone, gravity, and step", "Compute I_pivot=I_com+m*(L/2)^2", "Use regularized Coulomb friction near zero speed", "Set arm pose from theta", "Use ChVisualShapeSpring, not a rod, for the connector", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My friction pendulum draws a connector line at the tip, but it does not show the friction law or useful checks. What should I repair?",
        "think_repair": ["Keep the pendulum replay", "Write the dry-friction torque law explicitly", "Render the connector as a coil spring visual", "Print gravity and friction torques", "Check COM norm and tip speed"],
        "repair_answer": "Targeted repair:\n- Implement `gravity_torque = -m*g*L/2*cos(theta)` and a regularized Coulomb `friction_torque` from `tip_speed=L*omega`.\n- Use RK4 to advance theta and omega.\n- Render the connector with `ChVisualShapeSpring`; do not use a plain line for a spring-damper connector.\n- Print theta, omega, COM norm, tip speed, gravity torque, friction torque, and extrema in `--no-vis`.",
        "code_note": "The diagnostics expose the actual dry-friction equation and keep the connector visually recognizable as a coil.",
    }


def cradle_config() -> dict:
    diagnostics = ["row_first_vx", "row_incoming_vx", "row_energy", "restitution", "contacts", "max_contacts", "total_energy", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/newtons_cradle_restitution.py",
        "source_group": "ports",
        "domain": "newton_cradle_restitution_rows",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChContactMaterialNSC"],
        "constants": {"RADIUS": 0.14, "SPACING_FACTOR": 2.05, "RESTITUTIONS": [1.0, 0.95, 0.8, 0.1], "INCOMING_VX": -1.55, "STEP": 0.00075},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "Newton cradle restitution comparison rows",
        "mechanism_summary": "Four zero-gravity rows of contact spheres compare restitution coefficients while an incoming sphere impacts each row.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with row velocities, row energies, restitution values, contacts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "gravity": [0, 0, 0], "solver": "PSOR"},
        "rows": [{"api": "ChContactMaterialNSC", "restitution": e, "sphere_count": 5, "incoming_vx": -1.55} for e in [1.0, 0.95, 0.8, 0.1]],
        "bodies": [{"api": "ChBodyEasySphere", "radius": 0.14, "contact": "NSC"}, {"api": "ChBodyEasyBox", "role": "visual support"}],
        "validation": {"equations": ["row_energy=sum(0.5*m_i*|v_i|^2)", "contacts=system.GetNumContacts()"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000182",
        "name": "Newton cradle restitution rows",
        "metadata": metadata,
        "graph": graph,
        "code_file": "newton_cradle_restitution_rows_curated.py",
        "weak_prompt": "Can you make a PyChrono Newton-cradle contact demo comparing several restitution values and print row velocities without rendering?",
        "precise_prompt": "Write a PyChrono NSC Newton cradle restitution comparison with Bullet collision, zero gravity, four rows at restitution 1.0, 0.95, 0.8, and 0.1, five visible ChBodyEasySphere bodies per row with radius 0.14, spacing 2.05*radius, the last sphere offset by 0.55 and given vx=-1.55, friction 0, PSOR max iterations 80, dt=0.00075, and no-vis diagnostics for each row's first-sphere vx, incoming-sphere vx, row kinetic energy, restitution, current/max contacts, total energy, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a Newton cradle restitution comparison in PyChrono.",
        "nl2api_precise_user": "Give me the graph for four zero-gravity cradle rows with restitution values 1.0, 0.95, 0.8, and 0.1.",
        "think_api2nl_weak": ["Read the graph as multiple contact rows", "Use ChSystemNSC with Bullet collision", "Use ChContactMaterialNSC restitution per row", "Initialize one incoming sphere per row", "Ask for row velocity and contact diagnostics"],
        "think_api2nl_precise": ["Preserve radius, spacing, restitutions, incoming offset, and vx", "Map each row to five ChBodyEasySphere bodies", "Map material friction to zero", "Compute row kinetic energy from sphere velocities", "Require current/max contacts and object counts"],
        "think_nl2api_weak": ["Use zero gravity to isolate impacts", "Create one NSC material per restitution row", "Create five contact spheres per row", "Offset and launch the incoming sphere", "Validate row velocities and contact counts"],
        "think_nl2api_precise": ["Map e values to ChContactMaterialNSC.SetRestitution", "Map vx=-1.55 to the incoming sphere", "Map PSOR iterations to solver settings", "Compute row_energy=sum(0.5*m*v^2)", "Expose contacts and total energy"],
        "think_code_weak": ["Build the NSC contact system", "Create four visible cradle rows", "Assign restitution-specific materials", "Launch the incoming sphere in each row", "Step contact dynamics", "Compute row velocities and energies", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, spacing, restitution list, vx, solver iterations, and dt", "Create collision-enabled ChBodyEasySphere objects", "Use a fixed support as visual context", "Track max_contacts during stepping", "Compute row and total kinetic energy", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My cradle example uses the same contact material for every row, so the restitution comparison is meaningless. How should I fix it?",
        "think_repair": ["Keep the four-row cradle layout", "Create one NSC material per restitution value", "Assign each row's material to its spheres", "Launch the incoming sphere consistently", "Print row velocities and energy"],
        "repair_answer": "Targeted repair:\n- Build a separate `ChContactMaterialNSC` for each restitution value and assign it to that row's spheres.\n- Keep friction zero so restitution dominates the impact behavior.\n- Launch the incoming sphere with the same initial offset and velocity in every row.\n- Print first-sphere velocity, incoming-sphere velocity, row kinetic energy, restitution, and contact counts in `--no-vis`.",
        "code_note": "The data point teaches contact-material variation, so row-level restitution and velocity/energy diagnostics are essential.",
    }


def rolling_disc_config() -> dict:
    diagnostics = ["wheel", "vy", "speed", "omega", "rolling_indicator", "force_indicator", "contacts", "max_contacts", "pivot_gap", "axle_gap", "max_axle_gap", "radius", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_disc_tangential_forces.py",
        "source_group": "ports",
        "domain": "articulated_rolling_disc_tangential_indicator",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkLockSpherical", "ChLinkLockRevolute", "ChContactMaterialNSC"],
        "constants": {"MASS": 30.0, "RADIUS": 1.8, "ARM_LENGTH": 3.0, "WIDTH": 0.10, "INERTIA_RADIUS": 1.2, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "articulated rolling disc tangential indicator",
        "mechanism_summary": "A large contact wheel rolls at the end of a red articulated arm constrained by a spherical support and a revolute axle.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with wheel state, rolling/force indicators, contact counts, joint gaps, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "bodies": [{"name": "ground", "api": "ChBodyEasyBox", "contact": "NSC high friction"}, {"name": "arm", "api": "ChBodyEasyBox"}, {"name": "wheel", "api": "ChBodyEasyCylinder", "axis": "X", "radius": 1.8, "mass": 30.0, "contact": "NSC"}],
        "links": [{"api": "ChLinkLockSpherical", "role": "arm support"}, {"api": "ChLinkLockRevolute", "role": "wheel axle"}],
        "validation": {"equations": ["rolling_indicator=vy-omega_z*ARM_LENGTH", "force_indicator=1e-3*m*|v|*|omega|", "axle_gap=|wheel_center-arm_tip|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000183",
        "name": "articulated rolling disc",
        "metadata": metadata,
        "graph": graph,
        "code_file": "articulated_rolling_disc_tangent_curated.py",
        "weak_prompt": "Can you build a PyChrono articulated rolling-disc contact demo and print a tangential force-style indicator plus joint-gap checks?",
        "precise_prompt": "Write a PyChrono NSC articulated rolling disc with Bullet collision, gravity [0,0,-9.81], high-friction ground, a red arm of length 3.0 pinned to a fixed support by ChLinkLockSpherical at z=1.8, a blue ChBodyEasyCylinder wheel about X with radius 1.8, width 0.10, mass 30, inertia radius 1.2, a ChLinkLockRevolute axle at the arm tip, initial angular rates from the normal-force relation, dt=0.001, and no-vis diagnostics for wheel position, vy, speed, omega_x/omega_z, rolling indicator, force indicator, contacts, max contacts, pivot gap, axle gap, max axle gap, radius, mass, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a large rolling disc carried by an articulated arm.",
        "nl2api_precise_user": "Give me the graph for a radius 1.8, mass 30 rolling disc on a revolute axle at the end of a 3 m arm.",
        "think_api2nl_weak": ["Read the graph as an articulated rolling contact mechanism", "Use high-friction NSC contact for the wheel and ground", "Use a spherical support for the arm pivot", "Use a revolute joint for the wheel axle", "Ask for rolling, contact, and joint-gap diagnostics"],
        "think_api2nl_precise": ["Preserve mass, radius, arm length, inertia radius, and step", "Map wheel contact to ChBodyEasyCylinder", "Map support and axle to spherical and revolute links", "Compute rolling_indicator and force_indicator", "Require contact counts and axle gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with Bullet collision", "Create fixed ground and support", "Create the arm and wheel bodies", "Connect arm and wheel with spherical/revolute joints", "Validate rolling indicator, contacts, and gaps"],
        "think_nl2api_precise": ["Map the normal-force relation to initial angular rates", "Map wheel inertia to SetInertiaXX", "Map high friction to ChContactMaterialNSC", "Compute axle_gap from wheel center and arm tip", "Expose max_contacts and max_axle_gap"],
        "think_code_weak": ["Build the contact system", "Add high-friction ground", "Add support arm and large wheel", "Add spherical pivot and revolute axle", "Initialize rolling-related angular rates", "Track contacts and joint gaps", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, radius, arm length, inertia radius, gravity, and dt", "Compute omega_x and omega_z from the source relation", "Use ChBodyEasyCylinder for the wheel with spokes", "Compute force_indicator=1e-3*m*|v|*|omega|", "Track pivot and axle closure gaps", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My rolling-disc arm demo moves, but I never check whether the axle joint is staying closed or whether the wheel is in contact. What should I repair?",
        "think_repair": ["Keep the arm-wheel contact mechanism", "Add explicit spherical and revolute joints", "Compute pivot and axle closure gaps", "Read system.GetNumContacts()", "Print rolling and force indicators"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkLockSpherical` at the arm support and `ChLinkLockRevolute` at the wheel axle.\n- Use high-friction `ChContactMaterialNSC` on the wheel and ground.\n- Compute `axle_gap=|wheel_center-arm_tip|` and track its maximum.\n- Print current/max contacts, rolling indicator, force indicator, pivot gap, and axle gap in `--no-vis`.",
        "code_note": "The mechanism needs joint-closure and contact diagnostics; otherwise the tangential-force proxy is not interpretable.",
    }


def frame_config() -> dict:
    diagnostics = ["load_factor", "load", "elbow", "elbow_norm", "tip", "tip_norm", "max_tip_z", "critical_load", "z_ref_at_critical", "nodes", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/right_angle_frame.py",
        "source_group": "ports",
        "domain": "right_angle_frame_static_replay",
        "api_tags": ["ChSystemNSC", "ChVisualShapeSegment", "ChBodyEasySphere"],
        "constants": {"LENGTH": 0.24, "N_ELEMENTS": 16, "FINAL_LOAD_X": 1.2, "FINAL_LOAD_Z": 0.0012, "CRITICAL_LOAD_REF": 1.088, "REF_Z_AT_CRITICAL": 0.035, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "static right-angle frame replay",
        "mechanism_summary": "A thin L-shaped frame replay shows load-dependent nonlinear deformation with node markers, mutable segment visuals, and critical-load reference diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with load factor, elbow/tip displacement, critical-load references, node count, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "static_replay": True},
        "geometry": {"right_angle_frame": {"length": 0.24, "elements_per_leg": 16, "nodes": 33}},
        "visuals": [{"api": "ChVisualShapeSegment", "count": 32, "mutable": True}, {"api": "ChBodyEasySphere", "role": "node markers"}],
        "load": {"final": [1.2, 0, 0.0012], "factor": "smoothstep(t/END_TIME)"},
        "validation": {"equations": ["load_factor=tau^2*(3-2*tau)", "tip_disp=tip_current-tip_reference", "max_tip_z=max(tip_z)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000184",
        "name": "right-angle frame replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "right_angle_frame_replay_curated.py",
        "weak_prompt": "Can you make a PyChrono visualization replay of a loaded right-angle frame and print elbow/tip displacement diagnostics headlessly?",
        "precise_prompt": "Write a PyChrono static right-angle frame replay with zero gravity, two 0.24 m frame legs, 16 elements per leg, 33 node markers, mutable ChVisualShapeSegment visuals for 32 frame segments, smoothstep load factor over 1 s, final load [1.2,0,0.0012], critical load reference 1.088, reference z displacement 0.035, dt=0.001, and no-vis diagnostics for load factor, load x/z, elbow displacement and norm, tip displacement and norm, max tip z, critical load, z reference at critical, node count, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a right-angle frame static response replay with load-displacement diagnostics.",
        "nl2api_precise_user": "Give me the graph for a 0.24 m by 0.24 m right-angle frame replay with 16 elements per leg and final load [1.2,0,0.0012].",
        "think_api2nl_weak": ["Read the graph as a static frame-response replay", "Use mutable ChVisualShapeSegment objects for beam segments", "Use small visible node spheres", "Use smoothstep load interpolation", "Ask for elbow and tip displacement diagnostics"],
        "think_api2nl_precise": ["Preserve length, element count, final load, critical load, and step", "Map nodes to 2*N_ELEMENTS+1", "Map load_factor=tau^2*(3-2*tau)", "Compute elbow/tip displacement from reference points", "Require max_tip_z and object counts"],
        "think_nl2api_weak": ["Use a zero-gravity replay system", "Create mutable segment visuals for the frame", "Create node marker bodies", "Update deformed points from load factor", "Validate load and displacement metrics"],
        "think_nl2api_precise": ["Map 16 elements per leg to 32 segments", "Map final load and critical-load reference constants", "Map elbow and tip displacement calculations", "Track maximum tip z over time", "Expose no-vis node/body counts"],
        "think_code_weak": ["Build the static replay scene", "Create mutable segment bodies", "Create visible node markers", "Compute deformed frame points from load factor", "Update visuals each step", "Compute elbow/tip displacement", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact length, element count, final load, critical reference, and dt", "Use smoothstep tau^2*(3-2*tau)", "Compute reference and deformed frame point arrays", "Compute elbow and tip displacement vectors", "Track max_tip_z", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My right-angle frame replay only draws the final shape, so I cannot train on load-response behavior. What should I add?",
        "think_repair": ["Keep the right-angle frame geometry", "Add a smooth load factor over time", "Update mutable segment visuals each step", "Compute elbow and tip displacements", "Print load and reference diagnostics"],
        "repair_answer": "Targeted repair:\n- Store reference and deformed frame point arrays.\n- Use `load_factor=tau*tau*(3-2*tau)` to animate the response.\n- Update each `ChVisualShapeSegment` from consecutive deformed points.\n- Compute elbow and tip displacement vectors from the reference geometry.\n- Print load factor, load, elbow/tip displacement norms, max tip z, and critical-load references in `--no-vis`.",
        "code_note": "This replay record is not a contact or joint demo; its useful signal is load interpolation and displacement diagnostics tied to the right-angle frame geometry.",
    }


def main() -> int:
    configs = [pendulum_friction_config(), cradle_config(), rolling_disc_config(), frame_config()]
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
