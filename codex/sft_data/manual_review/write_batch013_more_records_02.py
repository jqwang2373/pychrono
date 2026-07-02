#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_013_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000249",
    "pychrono_manual_gold_v2_000250",
    "pychrono_manual_gold_v2_000251",
    "pychrono_manual_gold_v2_000252",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def sphere_contact_config() -> dict:
    diagnostics = ["pos", "vel", "omega", "speed", "max_speed", "penetration", "max_penetration", "contacts", "max_contacts", "impact_time_estimate", "coordinate_sum", "radius", "mass", "kn", "gn", "friction", "restitution", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_implicit_1.py",
        "source_group": "ports",
        "domain": "smc_sphere_floor_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasyBox", "ChBodyEasySphere"],
        "constants": {"LENGTH": 1.0, "RADIUS": 0.05, "MASS": 0.025, "GRAVITY": 10.0, "KN": 1000.0, "GN": 0.2, "FRICTION": 0.8, "RESTITUTION": 0.02, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "SMC falling sphere and floor contact",
        "mechanism_summary": "A 25 g red sphere falls under -z gravity toward a contact-enabled floor using SMC stiffness, damping, friction, and restitution settings.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sphere pose/velocity, impact forecast, penetration, contact counters, material constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -10.0]},
        "material": {"api": "ChContactMaterialSMC", "kn": 1000.0, "gn": 0.2, "kt": 1000.0, "gt": 0.2, "friction": 0.8, "restitution": 0.02},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "size": [1.0, 1.0, 0.025], "fixed": True, "contact": True, "visual": "translucent floor"},
            {"name": "sphere", "api": "ChBodyEasySphere", "radius": 0.05, "mass": 0.025, "initial_pos": [-0.1, -0.1, 0.55], "contact": True, "visual": "red sphere"},
        ],
        "equations": ["penetration=max(0,R-z)", "impact_time=sqrt(2*(z-R)/g)", "coordinate_sum=|x|+|y|+|z|+|omega|_1"],
        "simulation": {"dt": 0.0002, "duration": "user controlled"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000249",
        "name": "SMC sphere-floor contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "smc_sphere_floor_contact_curated.py",
        "weak_prompt": "Can you make a small PyChrono SMC contact demo with a sphere falling onto a floor, and print contact and penetration diagnostics without opening a window?",
        "precise_prompt": "Write a PyChrono SMC sphere-floor contact demo with Bullet collision, gravity `(0,0,-10)`, a fixed floor box of size `(1,1,0.025)`, a red contact sphere of radius 0.05, mass 0.025, initial position `(-0.1,-0.1,0.55)`, `ChContactMaterialSMC` with friction 0.8, restitution 0.02, `kn=1000`, `gn=0.2`, `kt=1000`, `gt=0.2`, dt=0.0002, visible height ticks, and no-vis diagnostics for position, velocity, angular velocity, speed, max speed, penetration, max penetration, contacts, max contacts, estimated time to impact, coordinate sum, material constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a soft-contact sphere falling toward a floor.",
        "nl2api_precise_user": "Give me the object graph for a 25 g radius-0.05 SMC sphere above a fixed floor with kn=1000, gn=0.2, friction 0.8, and restitution 0.02.",
        "think_api2nl_weak": ["Read the graph as a single-body SMC contact benchmark", "Mention a falling sphere and contact-enabled floor", "Ask for SMC material parameters, not NSC defaults", "Use penetration and contact count as validation", "Include impact-time estimate for short no-vis runs"],
        "think_api2nl_precise": ["Preserve radius, mass, start height, gravity, material constants, and dt", "Map floor and sphere to contact-enabled easy bodies", "Map kn/gn/kt/gt/friction/restitution to ChContactMaterialSMC", "Use penetration=max(0,R-z)", "Require contacts, max penetration, and coordinate_sum"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create one fixed contact floor", "Create one visible contact sphere", "Assign SMC stiffness, damping, friction, and restitution", "Validate pose, penetration, contacts, and speed"],
        "think_nl2api_precise": ["Map the floor size to (1,1,0.025)", "Map sphere mass and radius to density and SetMass", "Map gravity to -z with magnitude 10", "Map impact_time=sqrt(2*(z-R)/g)", "Expose material constants and object counts"],
        "think_code_weak": ["Build the SMC system and contact material", "Add the translucent floor and visible red sphere", "Advance gravity-driven motion", "Track max speed, max penetration, and max contacts", "Estimate remaining free-fall time to contact", "Print contact-ready no-vis diagnostics"],
        "think_code_precise": ["Use exact radius, mass, floor size, start pose, material values, gravity, and dt", "Set Bullet collision and contact-enabled ChBodyEasy bodies", "Compute penetration from sphere center height", "Track max speed and contact counters during stepping", "Print all requested diagnostics and constants", "Keep argparse --no-vis runnable"],
        "repair_user": "My sphere contact script uses SMC bodies but it never prints whether contact is happening or how close the sphere is to impact. What should I repair?",
        "think_repair": ["Keep the SMC sphere-floor setup", "Use contact-enabled floor and sphere bodies", "Set the SMC material constants explicitly", "Compute penetration and impact-time estimate", "Print contact counters and material constants"],
        "repair_answer": "Targeted repair:\n- Create both the floor and sphere with `collide=True` and the same `ChContactMaterialSMC`.\n- Set `kn`, `gn`, tangential stiffness/damping, friction, and restitution explicitly.\n- In `--no-vis`, compute `penetration=max(0,R-z)`, track `max_penetration`, and print current/max contact counts.\n- For short validation runs before impact, also print `impact_time_estimate=sqrt(2*(z-R)/g)` so the output still verifies the contact setup.",
        "code_note": "The record focuses on SMC contact readiness: material settings, free-fall state, penetration, and contact counters are all explicit.",
    }


def cartesian_bushing_config() -> dict:
    diagnostics = ["pos", "vel", "uy", "static_y", "error_y", "max_abs_error", "bushing_force", "speed", "max_speed", "visual_length", "k", "c_y", "load_y", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_cartesian_spring_damper.py",
        "source_group": "ports",
        "domain": "cartesian_bushing_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"ANCHOR": [1.0, 1.0, 0.0], "MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING_Y": 250.0, "LOAD_Y": -5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "Cartesian bushing spring-damper with visible coil",
        "mechanism_summary": "A 5 kg mass is connected to ground by a translational diagonal `ChLinkBushing`; a constant -y force produces the static displacement `uy=F/k`, while a zero-force TSDA renders a coil spring.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with y displacement, static reference, bushing force, spring visual length, speed, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "anchor sphere and vertical rail"},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "position": [1.0, 1.0, 0.0], "visual": "blue sphere"},
        ],
        "links": [
            {"api": "ChLinkBushing", "frame": [1.0, 1.0, 0.0], "Kdiag": [5000.0, 5000.0, 5000.0, 0, 0, 0], "Rdiag": [0, 250.0, 0, 0, 0, 0]},
            {"api": "ChLinkTSDA", "role": "visual only", "k": 0, "c": 0, "visual": "ChVisualShapeSpring coil"},
        ],
        "loads": [{"api": "ChForce", "component": "F_y", "function": "ChFunctionConst(-5)"}],
        "equations": ["uy=y-anchor_y", "uy_static=F_y/k", "error_y=uy-uy_static"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000250",
        "name": "Cartesian bushing spring-damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "cartesian_bushing_spring_curated.py",
        "weak_prompt": "Can you make a PyChrono mass on a Cartesian spring-damper bushing, with a visible coil spring and a no-vis check against the static displacement?",
        "precise_prompt": "Write a PyChrono Cartesian spring-damper example with zero gravity, a 5 kg blue sphere at anchor `(1,1,0)`, a `ChLinkBushing` at that frame with translational stiffness diagonal `(5000,5000,5000)` and damping only in y equal to 250, a constant `ChForce` with `F_y=-5`, a separate zero-force `ChLinkTSDA` carrying `ChVisualShapeSpring(0.035,70,9)` so the spring is a coil, dt=0.001, and no-vis diagnostics for position, velocity, y displacement, static displacement `F/k`, error, max error, bushing force vector, speed, max speed, visual spring length, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a mass attached to ground by a Cartesian bushing spring and damper.",
        "nl2api_precise_user": "Give me the object graph for a 5 kg mass at `(1,1,0)` with a `ChLinkBushing` k=5000 in xyz, y damping 250, and a constant -5 N y load.",
        "think_api2nl_weak": ["Read the graph as a Cartesian bushing connector", "Mention the physical connector is ChLinkBushing", "Ask for a visible coil spring separately", "Use uy_static=F/k as validation", "Require bushing force and displacement diagnostics"],
        "think_api2nl_precise": ["Preserve anchor, mass, K/R diagonals, load, and dt", "Map translational stiffness to a 6x6 bushing matrix", "Map damping only to the y translational entry", "Map ChForce.SetF_y(ChFunctionConst(-5))", "Require error_y and visual spring length"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground and a visible sphere mass", "Connect them with ChLinkBushing", "Add a direct constant force in y", "Add a zero-force TSDA only for coil visualization", "Validate static displacement and bushing force"],
        "think_nl2api_precise": ["Map Kdiag=(5000,5000,5000,0,0,0)", "Map Rdiag=(0,250,0,0,0,0)", "Map uy_static=-5/5000", "Map the coil visual to ChVisualShapeSpring", "Expose max_abs_error and speed diagnostics"],
        "think_code_weak": ["Build the bushing-connected mass", "Use diagonal 6x6 matrices for stiffness and damping", "Apply the constant y load", "Add a separate zero-force coil spring visual", "Advance the system and compare to F/k", "Print displacement, force, and visual diagnostics"],
        "think_code_precise": ["Use exact anchor, mass, stiffness, damping, load, and dt", "Use ChLinkBushing for the real Cartesian connector", "Avoid using the visual TSDA as the physical spring", "Compute uy, static_y, and error_y", "Track max error and max speed", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My Cartesian spring demo uses a line segment as the spring and does not show the bushing force or static error. What should I repair?",
        "think_repair": ["Keep the mass and anchor", "Use ChLinkBushing for the real Cartesian stiffness", "Add a zero-force TSDA only for the coil visual", "Apply the -y constant load", "Print uy, F/k, error, and bushing force"],
        "repair_answer": "Targeted repair:\n- Use `ChLinkBushing` with diagonal translational stiffness and damping matrices for the physical connector.\n- Add the load through `ChForce.SetF_y(ChFunctionConst(-5))`.\n- Render the spring as a zero-force `ChLinkTSDA` with `ChVisualShapeSpring`, not as a rod.\n- In `--no-vis`, print `uy`, `static_y=F/k`, `error_y`, bushing force, speed, and visual spring length.",
        "code_note": "The training signal is the split between a real Cartesian bushing and a separate coil visualization.",
    }


def distance_constraint_config() -> dict:
    diagnostics = ["pos", "vel", "distance", "length_error", "max_abs_error", "angle", "speed", "max_speed", "max_drop", "length", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_distance_constraint.py",
        "source_group": "ports",
        "domain": "distance_constraint_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 1.0, "MASS": 50.0, "GRAVITY": [0, -9.81, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "distance-constrained point-mass pendulum",
        "mechanism_summary": "A 50 kg mass starts one meter from a fixed anchor and is constrained by `ChLinkDistance`; a mutable segment visual follows the true anchor-to-mass distance.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mass pose, distance, length error, max error, angle, speed, drop, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0], "visual": "black anchor"},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 50.0, "position": [1.0, 0.0, 0.0], "visual": "red bob"},
        ],
        "links": [{"api": "ChLinkDistance", "between": ["mass", "ground"], "rest_length": 1.0, "visual": "mutable segment"}],
        "equations": ["distance=||mass.pos-anchor||", "length_error=distance-1", "angle=atan2(y,x)", "max_drop=max(-y)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000251",
        "name": "distance constraint pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "distance_constraint_pendulum_curated.py",
        "weak_prompt": "Can you make a simple PyChrono distance-constraint pendulum with a visible anchor-to-mass line and a no-vis check of the constraint error?",
        "precise_prompt": "Write a PyChrono distance-constraint pendulum with `ChSystemNSC`, gravity `(0,-9.81,0)`, a fixed anchor at the origin, a 50 kg red sphere initially at `(1,0,0)`, a `ChLinkDistance` with length 1.0 between the mass and ground, a mutable visual segment from the anchor to the mass, dt=0.001, and no-vis diagnostics for position, velocity, current distance, length error, max absolute error, angle `atan2(y,x)`, speed, max speed, max drop, length, mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a point mass constrained to stay a fixed distance from a ground anchor.",
        "nl2api_precise_user": "Give me the object graph for a 50 kg mass at `(1,0,0)` constrained by `ChLinkDistance` to length 1 under y gravity.",
        "think_api2nl_weak": ["Read the graph as a distance-constraint pendulum", "Mention a fixed anchor and one moving mass", "Ask for ChLinkDistance instead of a spring", "Use length_error as validation", "Require a visible mutable line"],
        "think_api2nl_precise": ["Preserve mass, length, initial pose, gravity, and dt", "Map the connector to ChLinkDistance", "Map the bob and anchor to visible spheres", "Map angle=atan2(y,x) and max_drop", "Require max_abs_error and speed diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create fixed ground and anchor marker", "Create a moving red mass sphere", "Connect mass to ground with ChLinkDistance", "Validate distance, angle, speed, and drop"],
        "think_nl2api_precise": ["Map rest length=1.0 and initial mass position=(1,0,0)", "Use ChLinkDistance.Initialize with local points at each body origin", "Update a mutable segment for visualization", "Compute length_error=distance-L", "Expose max_abs_error, max_speed, and max_drop"],
        "think_code_weak": ["Build the anchor and mass bodies", "Add the physical ChLinkDistance constraint", "Render the current connector with a mutable segment", "Advance under gravity", "Track maximum distance error and speed", "Print constraint diagnostics"],
        "think_code_precise": ["Use exact length, mass, initial pose, gravity, and dt", "Keep the segment visual separate from the physical constraint", "Compute distance and angle from the mass position", "Track max_abs_error, max_speed, and max_drop", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My pendulum demo uses a visual line but the mass does not maintain a fixed distance from the anchor. What should I repair?",
        "think_repair": ["Keep the anchor and bob visuals", "Add a real ChLinkDistance connector", "Update the line visual from current positions", "Compute distance-L every step", "Print max_abs_error and bob motion diagnostics"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkDistance` between the moving mass and fixed ground anchor with rest length 1.0.\n- Treat the line as a visualization only; update it from the current anchor and mass positions.\n- In `--no-vis`, compute `length_error = current_distance - 1.0` and track `max_abs_error`.\n- Print bob position, velocity, angle, speed, max drop, and object counts.",
        "code_note": "This record teaches a true fixed-length constraint and explicitly checks its numerical closure.",
    }


def torsional_rsda_config() -> dict:
    diagnostics = ["angle", "angle_rate", "spring_torque", "model_torque", "actuator_torque", "max_abs_angle", "max_abs_torque", "tip", "tip_speed", "max_tip_speed", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_torsional_spring_damper.py",
        "source_group": "ports",
        "domain": "torsional_rsda_arm",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "ChVisualShapeRotSpring", "ChVisualShapeLine"],
        "constants": {"STIFFNESS": 2000.0, "DAMPING": 20.0, "ACTUATOR_TORQUE": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "torsional spring-damper arm with unit torque",
        "mechanism_summary": "A rigid arm rotates about a revolute-Z joint; `ForceRz()` applies a unit torque while a `ChLinkRSDA` with rotary spring visualization resists motion with `T=-k*theta-c*omega`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, rate, RSDA torque, model torque, unit actuator torque, tip motion, max values, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "hub at revolute axis"},
            {"name": "arm", "api": "ChBody", "mass": 1.0, "inertia": [1, 1, 1], "visual": "blue arm plus red tip sphere"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "force": "ForceRz active with torque 1.0"},
            {"api": "ChLinkRSDA", "rest_angle": 0.0, "k": 2000.0, "c": 20.0, "visual": "ChVisualShapeRotSpring plus flat torsion coil"},
        ],
        "equations": ["T_model=-k*theta-c*theta_dot", "tip_speed=|v_body+omega x r_tip|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000252",
        "name": "torsional RSDA arm",
        "metadata": metadata,
        "graph": graph,
        "code_file": "torsional_rsda_arm_curated.py",
        "weak_prompt": "Can you make a PyChrono revolute arm with a torsional spring-damper at the joint, a visible rotary spring, and a no-vis torque-law check?",
        "precise_prompt": "Write a PyChrono torsional spring-damper arm with zero gravity, a 1 kg rigid arm of inertia `(1,1,1)`, a `ChLinkLockRevolute` about z at the origin, active `ForceRz()` applying a constant torque of 1.0, a `ChLinkRSDA` at the same frame with rest angle 0, stiffness 2000, damping 20, `ChVisualShapeRotSpring(0.22,40)` plus a flat coil visual, dt=0.001, and no-vis diagnostics for angle, angle rate, RSDA torque, model torque `-k*theta-c*theta_dot`, actuator torque, max angle, max torque, tip position, tip speed, max tip speed, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a rigid arm resisted by a torsional spring-damper at a revolute joint.",
        "nl2api_precise_user": "Give me the object graph for a revolute-Z arm with `ForceRz` torque 1.0 and a `ChLinkRSDA` torsional spring with k=2000 and c=20.",
        "think_api2nl_weak": ["Read the graph as a torsional connector demo", "Mention the revolute arm, unit torque, and RSDA", "Ask for rotary spring visualization, not a straight rod", "Use T=-k*theta-c*theta_dot as validation", "Require angle, torque, and tip diagnostics"],
        "think_api2nl_precise": ["Preserve stiffness, damping, actuator torque, inertia, rest angle, and dt", "Map the driving torque to revolute.ForceRz", "Map the resisting connector to ChLinkRSDA", "Map visuals to ChVisualShapeRotSpring and a flat coil", "Require model_torque and max torque outputs"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a visible arm body and fixed ground hub", "Add a revolute-Z joint with active ForceRz", "Add ChLinkRSDA at the same frame", "Validate angle, rate, torque law, and tip motion"],
        "think_nl2api_precise": ["Map k=2000, c=20, rest angle=0", "Map actuator torque=1.0 on ForceRz", "Compute model torque from -k*theta-c*theta_dot", "Compute tip speed from angular velocity and tip radius", "Expose max_abs_angle and max_abs_torque"],
        "think_code_weak": ["Build the revolute arm and hub", "Activate a constant Rz torque on the hinge", "Add the RSDA torsional spring-damper", "Render it as a rotary spring and flat coil", "Track angle, rate, torque, and tip speed", "Print no-vis torque-law diagnostics"],
        "think_code_precise": ["Use exact k, c, torque, inertia, rest angle, and dt", "Initialize ChLinkLockRevolute and ChLinkRSDA at the same frame", "Use ChVisualShapeRotSpring for the connector visual", "Compute model_torque=-k*theta-c*theta_dot", "Track max angle, torque, and tip speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My torsional spring example shows an arm rotating, but the spring is visualized as a line and there is no torque-law check. What should I repair?",
        "think_repair": ["Keep the revolute arm mechanism", "Add ChLinkRSDA at the hinge", "Use ChVisualShapeRotSpring for the spring visual", "Apply unit torque through ForceRz", "Print angle, rate, spring torque, and model torque"],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkRSDA` at the same frame as the revolute joint with k=2000, c=20, and rest angle 0.\n- Apply the external unit torque through `revolute.ForceRz()`, not by directly overwriting the body state.\n- Use `ChVisualShapeRotSpring` or a coil curve so the torsional spring is not a straight rod.\n- In `--no-vis`, print angle, angle rate, RSDA torque, `model_torque=-k*theta-c*theta_dot`, tip speed, and maxima.",
        "code_note": "The record teaches the dedicated RSDA torsional connector and checks its torque law explicitly.",
    }


def main() -> int:
    configs = [sphere_contact_config(), cartesian_bushing_config(), distance_constraint_config(), torsional_rsda_config()]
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
