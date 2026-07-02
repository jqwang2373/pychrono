#!/usr/bin/env python3
from __future__ import annotations

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"


def limited_revolute_config() -> dict:
    diagnostics = ["angle", "limits", "range_seen", "violation", "max_violation", "pos", "speed", "max_speed", "mass", "length", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/rev_limits.py",
        "source_group": "mbs",
        "domain": "limited_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualShapeSegment"],
        "constants": {"MIN_ANGLE": 0.0, "MAX_ANGLE": 2.356194490192345, "MASS": 1.0, "PENDULUM_LENGTH": 2.92, "COM_RADIUS": 1.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "revolute pendulum with active angular limits",
        "mechanism_summary": "A horizontal pendulum falls under gravity through a ChLinkLockRevolute whose Rz coordinate is limited between 0 and 0.75*pi; colored limit rays show the allowed sector.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, limit range, violation, body pose, speed, maximum speed, mass, length, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "joint cylinder plus min/max limit rays"},
            {"name": "pendulum", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1, 1], "initial_com": [1.5, 0, 0], "visual": "red cylinder plus tip marker"},
        ],
        "links": [{"name": "limited_revolute", "api": "ChLinkLockRevolute", "limits": {"coordinate": "Rz", "min": 0.0, "max": "0.75*pi", "active": True}}],
        "equations": ["angle=atan2(-pendulum.y, pendulum.x)", "violation=max(min_angle-angle, angle-max_angle, 0)", "speed=|COM_velocity|"],
        "simulation": {"dt": 0.001, "duration": "user controlled"},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000225",
        "name": "limited revolute pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "limited_revolute_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono pendulum with a revolute joint that physically stops at angular limits, and print whether the limit range is being violated in a no-vis run?",
        "precise_prompt": "Write a PyChrono `ChLinkLockRevolute` limit demo with gravity `[0,-9.81,0]`, a fixed ground joint at the origin, a 1 kg pendulum body whose COM starts at `(1.5,0,0)`, inertia `(0.2,1,1)`, a red cylinder visual of length 2.92, active `LimitRz()` with min angle 0 and max angle `0.75*pi`, visible min/max limit rays, dt=0.001, and no-vis diagnostics for current angle, limits, seen range, instantaneous violation, max violation, COM position, speed, max speed, mass, length, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a pendulum whose revolute joint has angular stops.",
        "nl2api_precise_user": "Give me the graph for a 1 kg horizontal pendulum with `ChLinkLockRevolute.LimitRz()` active from 0 to 0.75*pi.",
        "think_api2nl_weak": ["Read the graph as a revolute-joint limit demo", "Mention the gravity pendulum and active Rz stops", "Ask for visible sector rays and pendulum visuals", "Use angle and violation as diagnostics", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve min/max angles, mass, inertia, COM radius, pendulum length, gravity, and step", "Map the joint to ChLinkLockRevolute, not ChLinkRevolute", "Map LimitRz active/min/max setters", "Map limit rays to ChVisualShapeSegment", "Require range_seen and max_violation"],
        "think_nl2api_weak": ["Use ChSystemNSC with y gravity", "Create fixed ground and visible pendulum body", "Connect them with ChLinkLockRevolute", "Activate LimitRz with lower and upper stops", "Validate angle, violation, and speed"],
        "think_nl2api_precise": ["Map COM=(1.5,0,0), mass=1, inertia=(0.2,1,1)", "Map min=0 and max=0.75*pi", "Map angle=atan2(-y,x)", "Map violation against the limit interval", "Expose body/link counts"],
        "think_code_weak": ["Build the limited pendulum scene", "Add joint cylinder and limit-ray visuals", "Create the pendulum body with cylinder and tip marker", "Attach ChLinkLockRevolute and activate LimitRz", "Advance gravity dynamics", "Print angle and limit diagnostics"],
        "think_code_precise": ["Use exact mass, inertia, COM radius, length, limits, gravity, and dt", "Use ChLinkLockRevolute because it supports LimitRz", "Draw min/max rays from the joint", "Compute angle from COM position", "Track seen range, violation, and max speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My revolute pendulum swings, but it ignores the angular stops and the visualization does not show where the limits are. What should I repair?",
        "think_repair": ["Keep the gravity pendulum", "Use ChLinkLockRevolute instead of a generic revolute formulation", "Activate LimitRz and set min/max values", "Draw the lower and upper limit rays", "Print angle, violation, range_seen, and max_violation"],
        "repair_answer": "Targeted repair:\n- Use `ChLinkLockRevolute`; the Rz limit API belongs on this lock-style revolute link.\n- Call `rev.LimitRz().SetActive(True)`, then set min and max to `0` and `0.75*pi`.\n- Add visible segment rays from the joint along the two limiting angles.\n- In `--no-vis`, compute `angle=atan2(-y,x)` from the pendulum COM and print current/max limit violation, seen range, speed, and object counts.",
        "code_note": "The record focuses on the actual angular stop API and verification of the limit interval, not just a pendulum animation.",
    }


def prismatic_force_config() -> dict:
    diagnostics = ["force", "slider_link", "slider_body", "expected", "errors", "pair_gap", "max_gap", "max_speed", "amplitude", "freq", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/prismatic_force.py",
        "source_group": "mbs",
        "domain": "actuated_prismatic_force_pair",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockPrismatic", "ChLinkForce", "ChForce", "ChFunctionSine", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"AMPLITUDE": 4.0, "FREQUENCY": 1.0, "SLIDER_MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "paired prismatic sliders driven by link force and body force",
        "mechanism_summary": "Two sliders constrained by parallel prismatic joints receive the same sine force, one through `prismatic.ForceZ()` and one through a direct `ChForce`, so their displacement can be compared against the analytic double integral.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sine force, both slider positions/velocities, analytic expected state, errors, pair gap, max gap, max speed, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two grey rails"},
            {"name": "link_force_slider", "api": "ChBody", "mass": 1.0, "initial_position": [-4, 0, -1], "visual": "red cylinder"},
            {"name": "body_force_slider", "api": "ChBody", "mass": 1.0, "initial_position": [-4, 0, 1], "visual": "blue cylinder"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "between": ["link_force_slider", "ground"], "actuation": "ForceZ active with ChFunctionSine(4,1)"},
            {"api": "ChLinkLockPrismatic", "between": ["body_force_slider", "ground"], "actuation": "direct ChForce.SetF_x(ChFunctionSine(4,1))"},
        ],
        "equations": ["F(t)=4*sin(2*pi*t)", "x=x0+(A/omega)*(t-sin(omega*t)/omega)", "v=(A/omega)*(1-cos(omega*t))"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000226",
        "name": "prismatic force pair",
        "metadata": metadata,
        "graph": graph,
        "code_file": "prismatic_force_pair_curated.py",
        "weak_prompt": "Can you make a PyChrono demo comparing a prismatic-joint force actuator with a direct body force on a second slider, and print whether the two sliders match?",
        "precise_prompt": "Write a PyChrono zero-gravity prismatic force comparison with two 1 kg sliders starting at x=-4 on rails z=-1 and z=1, both constrained by `ChLinkLockPrismatic` frames rotated with `QuatFromAngleY(pi/2)`, the first driven through `prismatic.ForceZ().SetActive(True)` and `ChFunctionSine(4,1)`, the second driven through `ChForce.SetF_x(ChFunctionSine(4,1))`, dt=0.001, rail and cylinder visuals, and no-vis diagnostics for force, both slider x/v states, analytic expected x/v, errors, pair gap, max gap, max speed, amplitude, frequency, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for comparing link-force and body-force actuation on prismatic sliders.",
        "nl2api_precise_user": "Give me the graph for two 1 kg prismatic sliders driven by the same `4*sin(2*pi*t)` force, one via `ForceZ()` and one via `ChForce`.",
        "think_api2nl_weak": ["Read the graph as an actuation comparison", "Mention two parallel prismatic sliders and rails", "Distinguish link force from direct body force", "Ask for pair gap and analytic error diagnostics", "Require a no-vis run"],
        "think_api2nl_precise": ["Preserve amplitude, frequency, slider mass, start positions, frame rotation, and step", "Map ForceZ activation on the first prismatic link", "Map ChForce.SetF_x on the second slider", "Map x(t) and v(t) analytic checks", "Require pair_gap and max_gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create two visible sliders and rails", "Constrain each slider with ChLinkLockPrismatic", "Drive one link force and one body force with the same sine", "Validate both against the analytic displacement"],
        "think_nl2api_precise": ["Map F(t)=4*sin(2*pi*t)", "Map x=x0+(A/omega)*(t-sin(omega*t)/omega)", "Map prismatic frames rotated so Z acts along x", "Map ChForce.SetF_x for the reference slider", "Expose errors, pair_gap, and max_speed"],
        "think_code_weak": ["Build ground rails and two slider bodies", "Add two prismatic joints along x", "Activate ForceZ on one joint", "Attach a direct ChForce to the other slider", "Advance zero-gravity dynamics", "Print slider comparison diagnostics"],
        "think_code_precise": ["Use exact mass, force amplitude/frequency, start positions, and dt", "Initialize prismatic frames with QuatFromAngleY(pi/2)", "Use ChFunctionSine for both actuators", "Compute analytic x/v for constant mass response", "Track pair gap and max speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My prismatic-force example moves one slider, but I cannot compare the link actuator to a direct body force or verify the sine force response. What should I repair?",
        "think_repair": ["Keep the two-rail prismatic setup", "Drive one slider through prismatic.ForceZ", "Drive the second through ChForce.SetF_x", "Use the same ChFunctionSine for both", "Print analytic x/v errors and pair gap"],
        "repair_answer": "Targeted repair:\n- Add a second prismatic slider constrained on a parallel rail.\n- Use `ForceZ().SetActive(True)` and `SetActuatorModulation(ChFunctionSine(4,1))` on the first prismatic joint.\n- Add a direct `ChForce` with `SetF_x(ChFunctionSine(4,1))` to the second slider.\n- In `--no-vis`, print both x/velocity pairs, the analytic double-integral x/v, error terms, pair gap, max gap, and object counts.",
        "code_note": "The record teaches the difference between prismatic link-force actuation and direct body-force actuation using a shared analytic check.",
    }


def rsda_config() -> dict:
    diagnostics = ["pos", "lin_vel", "omega_parent", "omega_local", "angle", "angle_rate", "torque", "max_abs_torque", "max_abs_angle", "max_speed", "k", "c", "rest", "inertia", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/rot_spring.py",
        "source_group": "mbs",
        "domain": "tilted_rotational_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "ChVisualShapeRotSpring", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"SPRING_COEF": 40.0, "DAMPING_COEF": 2.0, "REST_ANGLE": 0.5235987755982988, "OMEGA0": 5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "tilted rotational spring-damper pendulum",
        "mechanism_summary": "A pendulum rotates about an axis tilted by pi/6 around x; a visible `ChLinkRSDA` rotational spring is shown at the joint while the no-vis path integrates the torsional spring equation explicitly.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with body pose, linear/angular velocities, angle, rate, torque, maxima, k/c/rest constants, inertia, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "tilted joint-axis cylinder"},
            {"name": "pendulum", "api": "ChBody", "mass": 1.0, "inertia": [1, 1, 1], "initial_offset": [1.5, 0, 0], "visual": "sphere plus cylinder arm"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "frame": "joint at (1,0,0), rotated pi/6 about x"},
            {"api": "ChLinkRSDA", "visual": "ChVisualShapeRotSpring", "torque_law": "T=-40*(theta-pi/6)-2*theta_dot"},
        ],
        "equations": ["I*theta_ddot=-k*(theta-theta0)-c*theta_dot", "v=omega_axis x rotated_offset", "T=-k*(theta-rest)-c*theta_dot"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000227",
        "name": "tilted rotational spring-damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "tilted_rsda_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono rotational spring-damper demo with a tilted revolute axis, a visible coil-style rotary spring, and a no-vis torque check?",
        "precise_prompt": "Write a PyChrono tilted rotational spring-damper demo with zero gravity, joint position `(1,0,0)`, joint frame `QuatFromAngleX(pi/6)`, pendulum offset `(1.5,0,0)`, initial angular speed 5 rad/s about the tilted z axis, mass 1, inertia `(1,1,1)`, a `ChLinkLockRevolute`, a `ChLinkRSDA` rendered with `ChVisualShapeRotSpring(0.5,40)`, torque law `T=-40*(theta-pi/6)-2*theta_dot`, dt=0.001, and no-vis diagnostics for body position, linear velocity, parent/local angular velocity, angle, angle rate, torque, max absolute torque, max absolute angle, max speed, k, c, rest angle, inertia, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a pendulum with a tilted rotational spring damper at the joint.",
        "nl2api_precise_user": "Give me the graph for a `ChLinkRSDA` rotary spring with k=40, c=2, rest angle pi/6, tilted joint frame, and visible rotary spring shape.",
        "think_api2nl_weak": ["Read the graph as a rotational spring-damper pendulum", "Mention the tilted revolute axis and visible rotary spring", "Ask for torque and angle-rate diagnostics", "Keep the spring law explicit", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve k, c, rest angle, initial omega, joint pose, offset, inertia, and step", "Map the hinge to ChLinkLockRevolute", "Map the rotary spring to ChLinkRSDA plus ChVisualShapeRotSpring", "Map T=-k(theta-rest)-c*theta_dot", "Require max torque, max angle, and velocity diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a tilted joint frame and pendulum body", "Add ChLinkLockRevolute for the hinge", "Add ChLinkRSDA with a rotary spring visual", "Validate angle, rate, torque, and speeds"],
        "think_nl2api_precise": ["Map rev frame at (1,0,0) rotated pi/6 about x", "Map initial omega=5 along the tilted z axis", "Map torque T=-40*(theta-pi/6)-2*theta_dot", "Map ChVisualShapeRotSpring(0.5,40)", "Expose inertia and object counts"],
        "think_code_weak": ["Build the tilted hinge and pendulum visuals", "Add revolute and RSDA links", "Render the rotational spring as a rotary coil", "Integrate the scalar torsional spring equation", "Update pose from the tilted axis", "Print torque and angle diagnostics"],
        "think_code_precise": ["Use exact k, c, rest angle, initial omega, inertia, joint pose, and dt", "Avoid drawing the rotary spring as a straight rod", "Use ChLinkRSDA with ChVisualShapeRotSpring for the visual connector", "Integrate I*theta_ddot=-k(theta-rest)-c*theta_dot", "Track max torque, angle, and speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My rotational spring example just shows a rod near a hinge and does not report the torque law. What should I repair?",
        "think_repair": ["Keep the tilted hinge and pendulum", "Add ChLinkRSDA at the same joint frame", "Render it with ChVisualShapeRotSpring", "Compute T=-k(theta-rest)-c*theta_dot", "Print angle, rate, torque, and maxima"],
        "repair_answer": "Targeted repair:\n- Add a `ChLinkRSDA` initialized at the same tilted joint frame as the revolute hinge.\n- Attach `ChVisualShapeRotSpring(0.5, 40)` so the connector reads as a rotational spring, not a rod.\n- Use and print the law `T=-k*(theta-rest)-c*theta_dot` with k=40, c=2, rest=pi/6.\n- In `--no-vis`, report body pose, angular velocities, angle/rate, torque, maxima, and object counts.",
        "code_note": "The record emphasizes rotary spring visualization and torque-law verification for a tilted hinge.",
    }


def gear_pulley_config() -> dict:
    diagnostics = ["omega", "ratios", "carrier_angle", "carrier_speed", "max_carrier_speed", "belt_spans", "max_belt_speed", "motor_speed", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/gears.py",
        "source_group": "mbs",
        "domain": "gear_pulley_constraint_train",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkMotorRotationSpeed", "ChLinkLockGear", "ChLinkLockPulley", "ChVisualShapeSegment"],
        "constants": {"RAD_A": 2.0, "RAD_B": 4.0, "RAD_C": 10.0, "RAD_D": 5.0, "RAD_E": 2.0, "MOTOR_SPEED": 6.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "gear and synchronous pulley constraint train",
        "mechanism_summary": "A constant-speed gear A drives an epicyclic A-B-C gear set, a side bevel gear D, and a synchronous belt pulley E using `ChLinkLockGear` and `ChLinkLockPulley` constraints with visible belt spans.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with gear angular speeds, target ratios, carrier angle/speed, belt span lengths, max belt speed, motor speed, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "timestepper": "EULER_IMPLICIT_PROJECTED"},
        "bodies": [
            {"name": "truss", "api": "ChBodyEasyBox", "fixed": True},
            {"name": "carrier_train", "api": "ChBodyEasyBox", "joint": "revolute to truss"},
            {"name": "gear_A", "api": "ChBodyEasyCylinder", "radius": 2.0, "actuation": "ChLinkMotorRotationSpeed 6 rad/s"},
            {"name": "gear_B", "api": "ChBodyEasyCylinder", "radius": 4.0, "joint": "revolute to carrier"},
            {"name": "gear_D", "api": "ChBodyEasyCylinder", "radius": 5.0, "joint": "side revolute"},
            {"name": "pulley_E", "api": "ChBodyEasyCylinder", "radius": 2.0, "joint": "side revolute"},
        ],
        "links": [
            {"api": "ChLinkLockGear", "name": "A-B external", "ratio": "radA/radB=0.5", "enforce_phase": True},
            {"api": "ChLinkLockGear", "name": "B-C internal", "ratio": "radB/radC=0.4", "epicyclic": True},
            {"api": "ChLinkLockGear", "name": "A-D bevel", "ratio": 1.0},
            {"api": "ChLinkLockPulley", "name": "D-E synchronous belt", "radii": [5.0, 2.0], "enforce_phase": True},
        ],
        "equations": ["radC=2*radB+radA", "ratio_AB=radA/radB", "ratio_BC=radB/radC", "belt_speed=omega_D*radD=omega_E*radE"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000228",
        "name": "gear pulley constraint train",
        "metadata": metadata,
        "graph": graph,
        "code_file": "gear_pulley_constraint_train_curated.py",
        "weak_prompt": "Can you build a PyChrono gear-train demo with gear constraints, an internal ring gear, a bevel side gear, a synchronous pulley belt, and a no-vis report of the speeds and ratios?",
        "precise_prompt": "Write a PyChrono gear/pulley constraint train with zero gravity, fixed truss, carrier bar revolute at the origin, gear A radius 2 driven by `ChLinkMotorRotationSpeed` at 6 rad/s, gear B radius 4 on the carrier at interaxis 6, internal ring gear C represented by the fixed truss with radius `2*4+2=10`, side bevel gear D radius 5, pulley E radius 2, `ChLinkLockGear` constraints A-B ratio 0.5 with phase enforcement, B-C ratio 0.4 with `SetEpicyclic(True)`, A-D ratio 1, `ChLinkLockPulley` D-E with radii 5 and 2 and phase enforcement, mutable belt span visuals, dt=0.001, and no-vis diagnostics for angular speeds, target ratios, carrier angle/speed, max carrier speed, belt span lengths, max belt speed, motor speed, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a constrained gear and pulley train.",
        "nl2api_precise_user": "Give me the graph for gear A radius 2 driving gear B radius 4, an internal ring gear radius 10, a 1:1 bevel gear, and a 5-to-2 synchronous pulley belt.",
        "think_api2nl_weak": ["Read the graph as a constraint-based gear train", "Mention external gear, internal epicyclic gear, bevel gear, and pulley belt", "Ask for angular-speed and belt diagnostics", "Keep target ratios visible", "Require a no-vis run"],
        "think_api2nl_precise": ["Preserve radii, motor speed, gear ratios, epicyclic flag, pulley radii, and step", "Map gear constraints to ChLinkLockGear", "Map the belt to ChLinkLockPulley", "Map belt spans to mutable ChVisualShapeSegment", "Require carrier and belt speed diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create truss, carrier, gears, and pulley bodies", "Add revolute support joints and speed motor", "Add ChLinkLockGear constraints for A-B, B-C, and A-D", "Add ChLinkLockPulley and validate speeds"],
        "think_nl2api_precise": ["Map radC=2*radB+radA=10", "Map A-B ratio=2/4 and B-C ratio=4/10", "Map SetEpicyclic(True) for the internal ring", "Map pulley radii 5 and 2", "Expose belt_spans and max_belt_speed"],
        "think_code_weak": ["Build the fixed truss and carrier", "Create visible cylindrical gears and pulley", "Drive gear A with a constant-speed motor", "Connect gears with ChLinkLockGear constraints", "Connect side gear and pulley with ChLinkLockPulley", "Print speed, ratio, carrier, and belt diagnostics"],
        "think_code_precise": ["Use exact radii, positions, ratios, motor speed, and dt", "Set shaft frames for gear constraints consistently", "Enable phase enforcement where the source mechanism uses it", "Use SetEpicyclic(True) for the internal ring constraint", "Draw top and bottom belt spans from the pulley link", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My gear train is just animated cylinders, so it does not teach the Chrono gear or pulley constraints. What should I repair?",
        "think_repair": ["Keep the visible gear and pulley bodies", "Add ChLinkLockGear constraints with correct shaft frames and ratios", "Use SetEpicyclic(True) for the internal ring gear", "Add ChLinkLockPulley for the belt", "Print speeds, ratios, carrier motion, and belt spans"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkLockGear` for the external A-B mesh with ratio `radA/radB` and phase enforcement.\n- Add a second `ChLinkLockGear` for B against the fixed internal ring and call `SetEpicyclic(True)`.\n- Add the bevel A-D gear as a 1:1 gear constraint, then connect D and E with `ChLinkLockPulley` and radii 5 and 2.\n- Draw the pulley top and bottom spans from `GetBeltUpPos*` and `GetBeltBottomPos*`.\n- In `--no-vis`, print angular speeds, target ratios, carrier motion, belt span lengths, and object counts.",
        "code_note": "The record teaches constraint-based gears and pulleys rather than visual-only rotating cylinders.",
    }


def main() -> int:
    configs = [limited_revolute_config(), prismatic_force_config(), rsda_config(), gear_pulley_config()]
    rows = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch012 initial records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
