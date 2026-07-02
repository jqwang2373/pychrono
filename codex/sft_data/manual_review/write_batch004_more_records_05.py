#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
HELPER_PATH = MANUAL_DIR / "write_batch004_more_records_02.py"

spec = importlib.util.spec_from_file_location("batch004_helpers", HELPER_PATH)
helpers = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(helpers)


def planar_records() -> list[dict]:
    diagnostics = ["body_pos", "body_speed", "planar_constraints", "planar_violation", "max_abs_z", "spring_length", "spring_velocity", "spring_force", "spring_visual"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/planar.py",
        "source_group": "mbs_misc",
        "domain": "planar_joint_with_tsda_spring",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPlanar", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"],
        "constants": {"STEP": 0.005, "REST_LENGTH": 1.9, "SPRING_K": 100.0, "DAMPING_C": 5.0, "INITIAL_POS": [-1.25, -0.75, 0.1]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "plane-plane joint with TSDA coil spring",
        "mechanism_summary": "a box body is constrained by ChLinkLockPlanar to stay in an XY plane while a ChLinkTSDA spring-damper pulls it toward a ground anchor; the spring is visualized with ChVisualShapeSpring.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after handling dynamic-vector constraint violation output."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "ground", "api": "ChBodyEasyBox", "fixed": True}, {"name": "sliding_body", "api": "ChBodyEasyBox", "initial_pos": [-1.25, -0.75, 0.1], "initial_ang_vel": [0.1, 0.1, 0.1], "visual": "orange box"}],
        "constraints": [{"api": "ChLinkLockPlanar", "between": ["ground", "sliding_body"], "frame": [-1.25, -0.75, 0], "plane_normal": "local z"}],
        "spring": {"api": "ChLinkTSDA", "between": ["ground", "sliding_body"], "anchors": [[0, 0, 2], [0, 0, 0]], "rest_length": 1.9, "k": 100, "c": 5, "visual": "ChVisualShapeSpring"},
        "validation": {"equations": ["F=-k*(L-L0)-c*v", "planar_violation=||constraint residual||"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000081",
        code_file="mbs_planar_spring_constraint_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono demo where a box is constrained to a plane and pulled by a visible coil spring?",
        precise_request="Write a PyChrono ChSystemNSC demo with zero gravity, a fixed 3x2x0.1 ground box, a 0.5 m sliding box at (-1.25,-0.75,0.1) with local angular velocity (0.1,0.1,0.1), a ChLinkLockPlanar at (-1.25,-0.75,0), and a ChLinkTSDA from ground anchor (0,0,2) to body anchor (0,0,0) with rest length 1.9, k=100, c=5, rendered as ChVisualShapeSpring, plus no-vis diagnostics for body pose/speed, planar constraint count/violation, max abs z, spring length, velocity, force, and max force.",
        api2nl_weak_steps=("Read the graph as a planar constraint plus TSDA spring demo", "Preserve the ChLinkLockPlanar mechanism", "Mention the spring as a coil visual, not a rod", "Ask for constraint violation and spring force diagnostics", "Use zero gravity and the source initial angular velocity"),
        api2nl_precise_steps=("Preserve box sizes, initial pose, and anchor points", "Map planar constraint to ChLinkLockPlanar", "Map spring force to F=-k*(L-L0)-c*v", "Attach ChVisualShapeSpring to the TSDA", "Validate planar violation, max_abs_z, spring length, and force"),
        nl2api_weak_prompt="I need the PyChrono object graph for a planar joint with a visible TSDA spring.",
        nl2api_precise_prompt="Give me the API graph for ChLinkLockPlanar plus ChLinkTSDA with rest length 1.9, k=100, c=5, and ChVisualShapeSpring.",
        nl2api_weak_steps=("Use ChSystemNSC with zero gravity", "Create ground and sliding box bodies", "Add ChLinkLockPlanar", "Add ChLinkTSDA with coil visualization", "Expose spring and constraint diagnostics"),
        nl2api_precise_steps=("Map body dimensions and initial state", "Map planar frame and spring anchors", "Map rest length, stiffness, and damping", "Use dynamic-vector norm for constraint violation", "Expose force, velocity, max_abs_z, and visual type"),
        nl2code_common_steps=("Build fixed ground and moving body with visible box shapes", "Initialize ChLinkLockPlanar at the source plane frame", "Create ChLinkTSDA with rest length, stiffness, and damping", "Attach ChVisualShapeSpring to the spring link", "Run no-vis with zero gravity", "Print planar constraint violation and spring length/velocity/force diagnostics"),
        nl2code_weak_tail="Choose stable source parameters and preserve coil spring visualization",
        nl2code_precise_tail="Keep exact anchors, initial state, spring constants, rest length, and timestep",
        code_explanation="The spring is rendered with `ChVisualShapeSpring`, matching the physical TSDA spring rather than drawing a misleading rigid rod.",
        repair_prompt="My planar-joint demo draws a line for the spring and does not check the planar constraint. What should I repair?",
        repair_steps=("Keep ChLinkLockPlanar for the plane-plane constraint", "Keep ChLinkTSDA for the spring-damper", "Attach ChVisualShapeSpring to the TSDA", "Compute norm of dynamic constraint violation vectors", "Print spring length, velocity, and force"),
        repair_text="Targeted repair:\n- Use `ChLinkLockPlanar`, not a visual-only plane.\n- Use `ChLinkTSDA` and attach `chrono.ChVisualShapeSpring(...)`; do not draw the spring as a rod.\n- Report `GetNumConstraintsBilateral()` and the norm of `GetConstraintViolation()`.\n- Print spring length, velocity, force, rest length, stiffness, and damping in `--no-vis`.",
    )


def tsda_records() -> list[dict]:
    diagnostics = ["body1", "body2", "lengths", "velocities", "forces", "force_delta", "max_force_delta", "spring_visuals"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/spring.py",
        "source_group": "mbs_misc",
        "domain": "tsda_default_vs_force_functor",
        "api_tags": ["ChSystemNSC", "ChLinkTSDA", "ForceFunctor", "RegisterForceFunctor", "ChVisualShapeSpring", "ChVisualShapeBox"],
        "constants": {"STEP": 0.001, "REST_LENGTH": 1.5, "SPRING_K": 50.0, "DAMPING_C": 1.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "ChLinkTSDA default coefficients versus Python ForceFunctor",
        "mechanism_summary": "two side-by-side masses use equivalent TSDA laws: one through spring/damping coefficients and one through a Python ForceFunctor registered on ChLinkTSDA; both springs use ChVisualShapeSpring.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after retaining the Python force functor reference to avoid callback lifetime crashes."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "ground", "visual": "two anchor spheres"}, {"name": "body_1", "mass": 1, "pos": [-1, -3, 0], "visual": "red box"}, {"name": "body_2", "mass": 1, "pos": [1, -3, 0], "visual": "blue box"}],
        "springs": [{"api": "ChLinkTSDA", "mode": "coefficients", "k": 50, "c": 1, "L0": 1.5, "visual": "ChVisualShapeSpring"}, {"api": "ChLinkTSDA", "mode": "ForceFunctor", "law": "F=-k*(L-L0)-c*v", "visual": "ChVisualShapeSpring"}],
        "validation": {"equations": ["force_delta=|F_coeff-F_functor|", "length_delta=|L_coeff-L_functor|"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000082",
        code_file="mbs_tsda_functor_springs_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono demo comparing a normal TSDA spring to the same spring law implemented with a Python force functor?",
        precise_request="Write a PyChrono zero-gravity ChSystemNSC demo with two 1 kg box bodies at (-1,-3,0) and (1,-3,0). Connect the first to a ground anchor with ChLinkTSDA using rest length 1.5, k=50, c=1. Connect the second with ChLinkTSDA.RegisterForceFunctor implementing F=-k*(L-L0)-c*v with the same constants. Render both springs as ChVisualShapeSpring and add no-vis diagnostics for both lengths, velocities, forces, force_delta, max_force_delta, length_delta, max_length_delta, and body positions.",
        api2nl_weak_steps=("Read the graph as a TSDA API comparison", "Preserve both coefficient and ForceFunctor implementations", "Mention that both springs use coil visuals", "Ask for force and length deltas as validation", "Keep the functor lifetime safe"),
        api2nl_precise_steps=("Preserve rest length, stiffness, and damping", "Map the custom force to ForceFunctor.evaluate", "Register the functor on the second ChLinkTSDA", "Retain the functor reference to avoid callback lifetime failures", "Validate force_delta and length_delta"),
        nl2api_weak_prompt="I need the PyChrono object graph for comparing ChLinkTSDA built-in coefficients with a custom force functor.",
        nl2api_precise_prompt="Give me the API graph for two TSDA springs with L0=1.5, k=50, c=1, one coefficient-based and one registered Python ForceFunctor.",
        nl2api_weak_steps=("Use two ChLinkTSDA links", "Configure one through SetSpringCoefficient and SetDampingCoefficient", "Configure one through RegisterForceFunctor", "Attach ChVisualShapeSpring to both", "Expose force and length deltas"),
        nl2api_precise_steps=("Map bodies and anchors symmetrically", "Map the force equation exactly", "Preserve reference to the ForceFunctor object", "Use coil visuals for both springs", "Validate equal forces and lengths"),
        nl2code_common_steps=("Create ground anchors and two visible mass boxes", "Create the first ChLinkTSDA with built-in k and c", "Create a ForceFunctor subclass for the same law", "Register and retain the functor for the second ChLinkTSDA", "Attach ChVisualShapeSpring to both springs", "Print length, velocity, force, force_delta, and length_delta diagnostics"),
        nl2code_weak_tail="Choose symmetric initial conditions so the two spring laws should match",
        nl2code_precise_tail="Keep exact rest length, stiffness, damping, positions, masses, and timestep",
        code_explanation="The custom functor object is retained in the model dictionary so the Python callback remains alive during simulation.",
        repair_prompt="My custom TSDA force functor example crashes or shows rods instead of springs. How should I fix it?",
        repair_steps=("Keep a Python reference to the ForceFunctor object", "Register it on ChLinkTSDA", "Attach ChVisualShapeSpring to both links", "Compare functor and coefficient forces", "Print force_delta and length_delta"),
        repair_text="Targeted repair:\n- Store the `MySpringForce()` object somewhere that lives as long as the simulation; otherwise callback lifetime can crash Python.\n- Use `spring.RegisterForceFunctor(force_functor)` for the custom law.\n- Add `ChVisualShapeSpring` to both TSDA links.\n- In no-vis mode, print both forces and `force_delta` to prove the functor matches the built-in coefficients.",
    )


def ujoint_records() -> list[dict]:
    diagnostics = ["bend_angle_deg", "motor_angle", "omega_local_z", "speed_delta", "universal_violation", "cylindrical_violation", "links"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/ujoint.py",
        "source_group": "mbs_misc",
        "domain": "universal_joint_bent_shafts",
        "api_tags": ["ChLinkMotorRotationAngle", "ChFunctionRamp", "ChLinkLockCylindrical", "ChLinkUniversal", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"STEP": 0.001, "HALF_LENGTH": 2.0, "BEND_ANGLE_DEG": 30.0, "RAMP_RATE": 1.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "bent-shaft universal joint with motor and cylindrical support",
        "mechanism_summary": "two shafts meet at a 30 degree universal joint; the input shaft is driven by ChLinkMotorRotationAngle, the output shaft is supported by ChLinkLockCylindrical, and ChLinkUniversal enforces the cross constraint.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after handling dynamic-vector constraint violation output."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "geometry": {"half_length": 2.0, "bend_angle": "pi/6", "visuals": ["shaft boxes", "cross cylinders", "ground support cylinders"]},
        "links": [{"api": "ChLinkMotorRotationAngle", "function": "ChFunctionRamp(0,1)", "location": "input shaft origin"}, {"api": "ChLinkLockCylindrical", "location": "output shaft support"}, {"api": "ChLinkUniversal", "location": "global origin", "frame": "rotated by bend angle"}],
        "validation": {"equations": ["speed_delta=|omega1_z-omega2_z|", "violation=||GetConstraintViolation()||"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000083",
        code_file="mbs_universal_joint_shaft_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono universal-joint demo with two bent shafts and a no-vis check of the joint constraints?",
        precise_request="Write a PyChrono universal joint demo with zero gravity, shaft half-length 2, bend angle pi/6, an input shaft driven by ChLinkMotorRotationAngle with ChFunctionRamp(0,1), an output shaft supported by ChLinkLockCylindrical, a ChLinkUniversal at the global origin, visible shaft boxes and cross cylinders, and no-vis diagnostics for motor angle, local z angular velocities, speed delta, universal/cylindrical constraint violation norms, constraint counts, bend angle, and link types.",
        api2nl_weak_steps=("Read the graph as a bent-shaft universal joint", "Preserve the input motor, output cylindrical support, and universal joint", "Mention 30 degree bend angle", "Ask for angular velocity and constraint violation checks", "Keep visual shaft and cross geometry"),
        api2nl_precise_steps=("Preserve half length, bend angle, and ramp rate", "Map input actuation to ChLinkMotorRotationAngle", "Map output support to ChLinkLockCylindrical", "Map shaft coupling to ChLinkUniversal", "Validate omega delta and dynamic-vector constraint norms"),
        nl2api_weak_prompt="I need the PyChrono object graph for a universal joint connecting two angled shafts.",
        nl2api_precise_prompt="Give me the API graph for two shafts at pi/6 bend angle using ChLinkMotorRotationAngle, ChLinkLockCylindrical, and ChLinkUniversal.",
        nl2api_weak_steps=("Create two shaft bodies and fixed ground", "Add motor on the input shaft", "Add cylindrical support on the output shaft", "Add universal joint at the origin", "Expose angular velocities and constraint violations"),
        nl2api_precise_steps=("Map geometry to half-length and bend angle", "Map ramp motor rate to ChFunctionRamp", "Map output support frame to the rotated shaft", "Map universal frame to global origin", "Validate speed_delta and constraint norms"),
        nl2code_common_steps=("Build the ground visuals and two shaft bodies", "Drive shaft 1 with ChLinkMotorRotationAngle and ChFunctionRamp", "Support shaft 2 with ChLinkLockCylindrical", "Connect shafts with ChLinkUniversal", "Run no-vis with zero gravity", "Print motor angle, local angular velocities, speed delta, and constraint violation norms"),
        nl2code_weak_tail="Choose source geometry so the universal joint motion is clear and stable",
        nl2code_precise_tail="Keep exact half length, bend angle, link types, motor ramp, and timestep",
        code_explanation="The output reports both kinematic transmission and constraint residuals, so it verifies the joint rather than only showing two cylinders.",
        repair_prompt="My universal-joint demo uses two shafts but no real ChLinkUniversal diagnostic. What should I repair?",
        repair_steps=("Keep ChLinkUniversal at the shaft intersection", "Use a motor on the input shaft", "Use cylindrical support on the output shaft", "Compute dynamic-vector constraint residual norms", "Print angular velocity transfer diagnostics"),
        repair_text="Targeted repair:\n- Add `ChLinkUniversal` between the two shaft bodies at the joint center.\n- Drive the input shaft with `ChLinkMotorRotationAngle` and a ramp function.\n- Support the output shaft with `ChLinkLockCylindrical` to avoid redundant constraints.\n- In no-vis mode, print local angular velocities, `speed_delta`, and universal/cylindrical constraint violation norms.",
    )


def crank_records() -> list[dict]:
    diagnostics = ["motor_angle", "motor_speed", "piston_x", "piston_vx", "piston_travel", "samples", "prismatic_violation", "joints"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/crank_plot.py",
        "source_group": "mbs_misc",
        "domain": "slider_crank_plot_diagnostics",
        "api_tags": ["ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkMotorRotationSpeed", "ChFunctionConst", "ChLinkLockRevolute", "ChLinkLockPrismatic", "ChVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "CRANK_RADIUS": 0.4, "ROD_LENGTH": 1.5, "MOTOR_SPEED": "pi"},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_004_partial",
        "mechanism_title": "slider-crank with angle-position plotting diagnostics",
        "mechanism_summary": "a motorized crank, connecting rod, and prismatic piston reproduce the source plotting demo by collecting motor angle, piston position, and piston speed samples.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after handling dynamic-vector prismatic violation output."},
    }
    graph = {
        "bodies": [{"name": "truss", "fixed": True}, {"name": "crank", "api": "ChBodyEasyCylinder", "radius": 0.4}, {"name": "rod", "api": "ChBodyEasyBox", "length": 1.5}, {"name": "piston", "api": "ChBodyEasyCylinder"}],
        "links": [{"api": "ChLinkMotorRotationSpeed", "speed": "pi rad/s"}, {"api": "ChLinkLockRevolute", "name": "crank-rod"}, {"api": "ChLinkLockRevolute", "name": "rod-piston"}, {"api": "ChLinkLockPrismatic", "name": "piston-truss"}],
        "plot_data": ["motor angle", "piston x position", "piston x speed"],
        "validation": {"equations": ["piston_travel=max(x)-min(x)", "prismatic_violation=||constraint residual||"], "diagnostics": diagnostics},
    }
    return helpers.make_records(
        prefix="pychrono_manual_gold_v2_000084",
        code_file="mbs_slider_crank_plot_curated.py",
        metadata=metadata,
        graph=graph,
        weak_request="Can you make a PyChrono slider-crank demo that collects the same angle-position data the plotting example would use?",
        precise_request="Write a PyChrono slider-crank demo with a fixed truss, crank radius 0.4 at center (-1,0.5,0), rod length 1.5, a ChLinkMotorRotationSpeed running at pi rad/s, revolute joints at crank-rod and rod-piston, a prismatic piston-truss joint aligned with x, and no-vis diagnostics that collect motor angle, piston x position, piston x speed, sample count, piston travel, min/max piston x, and prismatic constraint violation.",
        api2nl_weak_steps=("Read the graph as a slider-crank plotting demo", "Preserve the motor, two revolute joints, and prismatic joint", "Mention angle-position-speed sample collection", "Ask for piston travel and constraint checks", "Keep crank radius and rod length visible"),
        api2nl_precise_steps=("Preserve crank center, radius, rod length, and motor speed", "Map motor to ChLinkMotorRotationSpeed", "Map crank-rod and rod-piston to revolute joints", "Map piston guide to ChLinkLockPrismatic", "Validate sample count, piston travel, and prismatic residual"),
        nl2api_weak_prompt="I need the PyChrono API graph for a slider-crank demo that records piston position versus crank angle.",
        nl2api_precise_prompt="Give me the API graph for crank_plot.py: motor speed pi, crank radius 0.4, rod length 1.5, two revolute joints, one prismatic piston guide, and plotting-style diagnostics.",
        nl2api_weak_steps=("Create truss, crank, rod, and piston bodies", "Drive crank with ChLinkMotorRotationSpeed", "Add two revolute joints", "Add the prismatic piston guide", "Expose angle, piston position, speed, travel, and residual diagnostics"),
        nl2api_precise_steps=("Map the source dimensions and frames", "Map motor speed to ChFunctionConst(pi)", "Map joint locations from crank center and rod length", "Collect plot arrays in no-vis", "Validate prismatic constraint residual and piston travel"),
        nl2code_common_steps=("Build the truss, crank, rod, and piston bodies", "Add the constant-speed crank motor", "Connect crank-rod and rod-piston with revolute joints", "Constrain piston with a prismatic joint along x", "Collect motor angle, piston x, and piston vx samples", "Print piston travel, sample count, motor angle, and prismatic violation"),
        nl2code_weak_tail="Choose the source geometry so the angle-position data is meaningful",
        nl2code_precise_tail="Keep exact crank radius, rod length, motor speed, joint layout, and timestep",
        code_explanation="The no-vis path keeps the original plotting intent by collecting angle, position, and speed samples even when Matplotlib is not used.",
        repair_prompt="My slider-crank example animates but does not collect the plotting data or verify the prismatic piston guide. What should I repair?",
        repair_steps=("Keep the motorized crank and joint topology", "Collect angle, piston position, and piston speed arrays", "Compute piston travel from min/max x", "Measure prismatic constraint violation", "Print sample count in no-vis"),
        repair_text="Targeted repair:\n- Use `ChLinkMotorRotationSpeed` with `ChFunctionConst(pi)` for the crank.\n- Keep the two revolute joints and the piston `ChLinkLockPrismatic` guide.\n- Collect `motor.GetMotorAngle()`, `piston.GetPos().x`, and `piston.GetPosDt().x` during no-vis runs.\n- Print `piston_travel`, `samples`, and the norm of `joint_c.GetConstraintViolation()`.",
    )


def main() -> int:
    groups = [
        ("mbs_planar_spring_constraint_records.jsonl", planar_records()),
        ("mbs_tsda_functor_springs_records.jsonl", tsda_records()),
        ("mbs_universal_joint_shaft_records.jsonl", ujoint_records()),
        ("mbs_slider_crank_plot_records.jsonl", crank_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        helpers.write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    helpers.append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
