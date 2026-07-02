#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_013_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000257",
    "pychrono_manual_gold_v2_000258",
    "pychrono_manual_gold_v2_000259",
    "pychrono_manual_gold_v2_000260",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def nonlinear_coordinate_spring_config() -> dict:
    diagnostics = ["pos", "vel", "x", "vx", "spring_length", "spring_velocity", "spring_force", "model_force", "load", "max_abs_x", "max_abs_force", "speed", "max_speed", "guide_error", "k", "c", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_coordinate_spring_damper.py",
        "source_group": "ports",
        "domain": "nonlinear_coordinate_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ForceFunctor", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING": 80.0, "LOAD": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "nonlinear coordinate spring-damper slider",
        "mechanism_summary": "A 5 kg mass is constrained to one x coordinate, pulled by a +1 N load, and resisted by a custom TSDA force functor `F=-(0.1*k*u+k*u^3+c*v)` with coil-spring visualization.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with x/vx, nonlinear spring length/rate/force, analytic force-law check, guide error, maxima, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "anchor marker and x rail"},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "visual": "blue sphere constrained to x"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "axis": "x via Q_ROTATE_Z_TO_X"},
            {"api": "ChLinkTSDA", "rest_length": 0.0, "force_functor": "F=-(0.1*k*u+k*u^3+c*v)", "visual": "ChVisualShapeSpring"},
            {"api": "ChLinkTSDA", "role": "offset coil visual only", "k": 0.0, "c": 0.0},
        ],
        "loads": [{"api": "ChForce", "component": "F_x", "function": "ChFunctionConst(1.0)"}],
        "equations": ["u=length-L0=x", "F_s=-(0.1*k*u+k*u^3+c*xdot)", "guide_error=|y|+|z|"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000257",
        "name": "nonlinear coordinate spring-damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "nonlinear_coordinate_spring_curated.py",
        "weak_prompt": "Can you make a PyChrono one-coordinate spring demo where the spring force is nonlinear, not just `k*x`, and print the force-law check in no-vis mode?",
        "precise_prompt": "Write a PyChrono nonlinear coordinate spring-damper slider with zero gravity, a 5 kg blue sphere constrained to x by `ChLinkLockPrismatic`, a physical `ChLinkTSDA` with rest length 0 and a `ForceFunctor` returning `-(0.1*5000*u + 5000*u**3 + 80*v)`, a red `ChVisualShapeSpring` coil plus an offset zero-force coil visual, a constant +1 N `ChForce` in x, dt=0.001, and no-vis diagnostics for position, velocity, x, vx, TSDA length/rate/force, analytic model force, load, max displacement, max force, speed, guide error, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a nonlinear coordinate spring-damper acting on a guided mass.",
        "nl2api_precise_user": "Give me the object graph for a 5 kg x-slider with a custom TSDA force law `-(0.1*k*u+k*u^3+c*v)`, k=5000, c=80, and +1 N load.",
        "think_api2nl_weak": ["Read the graph as a one-coordinate nonlinear spring", "Mention the prismatic guide and custom TSDA force functor", "Ask for a visible coil spring", "Use F_s=-(0.1*k*u+k*u^3+c*v) as validation", "Require guide-error and max-force diagnostics"],
        "think_api2nl_precise": ["Preserve mass, stiffness, damping, load, rest length, and dt", "Map the coordinate guide to ChLinkLockPrismatic", "Map the nonlinear connector to ChLinkTSDA plus ForceFunctor", "Map the body load to ChForce.SetF_x", "Require spring length/rate/force and model_force"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create ground and one visible mass", "Constrain the mass with a prismatic x guide", "Register a TSDA ForceFunctor for the nonlinear law", "Validate force law, displacement, speed, and guide error"],
        "think_nl2api_precise": ["Map u=length-rest=x because L0=0", "Map k=5000, c=80, and load=1", "Map the cubic term k*u^3 separately from the 0.1*k linear term", "Attach ChVisualShapeSpring to the physical TSDA", "Expose max_abs_x and max_abs_force"],
        "think_code_weak": ["Build the guided mass and rail visuals", "Add the prismatic x constraint", "Add a TSDA with a nonlinear force functor", "Apply the +x load", "Track force-law and guide errors", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, force law constants, load, and dt", "Keep the physical connector as ChLinkTSDA", "Compute model_force from x and vx", "Use a coil visual, not a rod", "Track maxima for displacement, force, and speed", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My coordinate spring example uses only `SetSpringCoefficient`, but I need the cubic force law and a useful no-vis force check. What should I repair?",
        "think_repair": ["Keep the guided coordinate mass", "Register a ChLinkTSDA ForceFunctor", "Implement F=-(0.1*k*u+k*u^3+c*v)", "Keep the coil visualization", "Print spring force and analytic model force"],
        "repair_answer": "Targeted repair:\n- Replace the simple linear TSDA setters with a `ForceFunctor` registered on `ChLinkTSDA`.\n- Compute `u=length-rest_length` and return `-(0.1*k*u + k*u**3 + c*vel)`.\n- Keep the prismatic x guide so this is a coordinate spring, not a free 3D body.\n- In `--no-vis`, print TSDA length/rate/force, the analytic model force, x/vx, guide error, and object counts.",
        "code_note": "The important training signal is how to implement and verify a nonlinear TSDA force functor.",
    }


def coordinate_motor_config() -> dict:
    diagnostics = ["coordinate", "offset", "error", "velocity", "offset_velocity", "speed_error", "max_abs_error", "max_abs_speed_error", "pos", "offset_amplitude", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_coordinate_constraint.py",
        "source_group": "ports",
        "domain": "coordinate_position_motor_offset",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkMotorLinearPosition", "ChFunctionInterp", "ChVisualShapeBox"],
        "constants": {"OFFSET": 0.1, "MASS": 5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "x-coordinate position motor with cosine offset",
        "mechanism_summary": "A mass coordinate is prescribed by `ChLinkMotorLinearPosition` using an interpolated cosine-ramp offset `0.5*(1-cos(0.5*pi*t))*0.1`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with coordinate, target offset, position/speed errors, offset velocity, mass pose, amplitude, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "short coordinate rail"},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "visual": "blue motor-driven marker"},
        ],
        "links": [{"api": "ChLinkMotorLinearPosition", "axis": "x via Q_ROTATE_Z_TO_X", "function": "ChFunctionInterp samples of offset(t)"}],
        "equations": ["offset(t)=0.5*(1-cos(0.5*pi*t))*0.1", "offset_dot=0.25*pi*0.1*sin(0.5*pi*t)", "error=x-offset(t)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000258",
        "name": "coordinate position motor offset",
        "metadata": metadata,
        "graph": graph,
        "code_file": "coordinate_motor_offset_curated.py",
        "weak_prompt": "Can you make a PyChrono coordinate motor demo that prescribes a mass's x coordinate with a smooth offset function and prints tracking error?",
        "precise_prompt": "Write a PyChrono `ChLinkMotorLinearPosition` demo with zero gravity, a 5 kg blue sphere, motor frame aligned to x with `Q_ROTATE_Z_TO_X`, motion function sampled into `ChFunctionInterp` from `offset(t)=0.5*(1-cos(0.5*pi*t))*0.1` over 0 to 1 s, a rail visual, dt=0.001, and no-vis diagnostics for coordinate, target offset, coordinate error, velocity, target offset velocity, speed error, maximum position and speed errors, mass pose, offset amplitude, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a prescribed x-coordinate constraint driven by a smooth offset.",
        "nl2api_precise_user": "Give me the object graph for a mass driven by `ChLinkMotorLinearPosition` with offset `0.5*(1-cos(0.5*pi*t))*0.1`.",
        "think_api2nl_weak": ["Read the graph as a coordinate constraint motor", "Mention a prescribed x coordinate rather than a force", "Ask for an interpolated smooth offset law", "Use x-offset and velocity errors as validation", "Require no-vis tracking diagnostics"],
        "think_api2nl_precise": ["Preserve offset amplitude, mass, motor axis, interpolation, and dt", "Map the constraint to ChLinkMotorLinearPosition", "Map the law to sampled ChFunctionInterp points", "Map offset velocity analytically", "Require max position and speed errors"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create ground and a visible mass", "Connect them with a linear position motor along x", "Sample the cosine offset into ChFunctionInterp", "Validate coordinate and velocity tracking"],
        "think_nl2api_precise": ["Map offset(t)=0.5*(1-cos(0.5*pi*t))*0.1", "Map offset_dot=0.25*pi*0.1*sin(0.5*pi*t)", "Use Q_ROTATE_Z_TO_X for the x motor axis", "Clamp the analytic law after 1 s", "Expose error and max_abs_error"],
        "think_code_weak": ["Build the motor-driven mass and rail", "Create an interpolated position law", "Attach ChLinkMotorLinearPosition", "Advance the constrained coordinate", "Compare actual coordinate to the law", "Print tracking diagnostics"],
        "think_code_precise": ["Use exact offset law, mass, axis, and dt", "Sample 101 interpolation points from 0 to 1 s", "Set extrapolation on the function", "Compute position and velocity errors", "Track max errors over the run", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My coordinate constraint demo moves the sphere by setting its position each frame. How should I repair it to use the proper Chrono API?",
        "think_repair": ["Keep the mass and x-coordinate offset law", "Use ChLinkMotorLinearPosition instead of direct SetPos", "Sample the law with ChFunctionInterp", "Initialize the motor axis along x", "Print tracking error and offset velocity"],
        "repair_answer": "Targeted repair:\n- Replace manual `SetPos` updates with `ChLinkMotorLinearPosition` between the mass and ground.\n- Align the motor axis with x using `Q_ROTATE_Z_TO_X`.\n- Build a `ChFunctionInterp` from samples of `offset(t)=0.5*(1-cos(0.5*pi*t))*0.1`.\n- In `--no-vis`, print the actual coordinate, target offset, error, velocity, target velocity, and max errors.",
        "code_note": "The record teaches a prescribed coordinate constraint through Chrono's motor API, not direct pose editing.",
    }


def rigid_bushing_config() -> dict:
    diagnostics = ["pos", "vel", "y", "vy", "bushing_force", "max_abs_y", "speed", "max_speed", "max_force", "elastic_energy", "kinetic_energy", "visual_length", "k", "c_y", "initial_vy", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_rigid_body_spring_damper.py",
        "source_group": "ports",
        "domain": "rigid_body_bushing_launch",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChMatrix66d"],
        "constants": {"STIFFNESS": 500.0, "DAMPING_Y": 5.0, "INITIAL_VY": 1000.0, "MASS": 1.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "high-speed rigid body on translational bushing",
        "mechanism_summary": "A 1 kg box is launched with `vy=1000` while a translational `ChLinkBushing` with xyz stiffness and y damping pulls it back toward the origin; a large coil visual tracks the displacement.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with y/vy, bushing force, peak displacement/speed/force, energy proxy, visual spring length, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "anchor sphere"},
            {"name": "body", "api": "ChBodyEasyBox", "mass": 1.0, "initial_velocity": [0, 1000, 0], "visual": "blue cube"},
        ],
        "links": [
            {"api": "ChLinkBushing", "Kdiag": [500, 500, 500, 0, 0, 0], "Rdiag": [0, 5, 0, 0, 0, 0]},
            {"api": "ChLinkTSDA", "role": "zero-force large coil visual", "k": 0, "c": 0},
        ],
        "equations": ["E_k=0.5*m*|v|^2", "E_s=0.5*k*|x|^2", "F_bushing from ChLinkBushing.GetForce()"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000259",
        "name": "rigid body bushing launch",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_body_bushing_launch_curated.py",
        "weak_prompt": "Can you make a PyChrono rigid body launched into a translational bushing, with a coil visual and a no-vis report of displacement, bushing force, and energy?",
        "precise_prompt": "Write a PyChrono rigid-body bushing demo with zero gravity, a 1 kg blue cube initially at the origin with velocity `(0,1000,0)`, a fixed ground anchor, a `ChLinkBushing` initialized at the origin with translational stiffness diagonal `(500,500,500)` and damping only in y equal to 5, a zero-force `ChLinkTSDA` carrying `ChVisualShapeSpring(0.16,140,18)` as a large coil visual, dt=0.0001, and no-vis diagnostics for position, velocity, y, vy, bushing force vector, max displacement, speed, max speed, max force, elastic and kinetic energy proxies, visual spring length, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a fast rigid body tethered by a translational bushing spring-damper.",
        "nl2api_precise_user": "Give me the object graph for a 1 kg cube launched with vy=1000 into a `ChLinkBushing` with k=500 in xyz and y damping 5.",
        "think_api2nl_weak": ["Read the graph as a rigid-body bushing launch", "Mention the large initial y velocity", "Ask for ChLinkBushing, not a simple TSDA", "Use force and energy proxies as validation", "Require a coil visual that follows the body"],
        "think_api2nl_precise": ["Preserve stiffness, y damping, initial velocity, mass, and dt", "Map K/R diagonals to ChMatrix66d", "Map the physical connector to ChLinkBushing", "Map the coil to a zero-force TSDA visual", "Require max force, energy, and visual length"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a fixed ground anchor and launched cube", "Initialize ChLinkBushing at the origin", "Add a zero-force visual coil", "Validate displacement, velocity, force, and energy"],
        "think_nl2api_precise": ["Map Kdiag=(500,500,500,0,0,0)", "Map Rdiag=(0,5,0,0,0,0)", "Set body initial velocity to (0,1000,0)", "Compute kinetic and elastic energy proxies", "Expose max_abs_y, max_speed, and max_force"],
        "think_code_weak": ["Build the launched rigid body and anchor", "Create the translational bushing matrices", "Attach the bushing between ground and body", "Add a coil visual separate from the connector", "Track force, displacement, speed, and energy", "Print no-vis launch diagnostics"],
        "think_code_precise": ["Use exact mass, initial velocity, K/R diagonals, and dt", "Use ChLinkBushing for the physical spring-damper", "Do not use the visual TSDA as the bushing physics", "Compute energy proxies from position and velocity", "Track max displacement, speed, and force", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My rigid-body bushing demo uses a TSDA between two points, so it does not represent full Cartesian bushing stiffness. What should I repair?",
        "think_repair": ["Keep the launched cube mechanism", "Use ChLinkBushing with 6x6 stiffness and damping matrices", "Put damping only in the y translational entry", "Keep the coil as a visual helper", "Print bushing force and energy proxies"],
        "repair_answer": "Targeted repair:\n- Replace the physical TSDA with `ChLinkBushing` initialized at the origin.\n- Fill a 6x6 stiffness matrix with translational diagonal values `(500,500,500)` and a damping matrix with y damping `5`.\n- Keep the large `ChVisualShapeSpring` on a zero-force visual connector only.\n- In `--no-vis`, print y/vy, bushing force, max displacement, max speed, max force, and energy proxies.",
        "code_note": "The record teaches a translational rigid-body bushing and separates physical stiffness from decorative spring visualization.",
    }


def shaft_config() -> dict:
    diagnostics = ["psi", "speed", "exact", "error", "max_abs_error", "wrapped", "inertia", "initial_psi", "initial_speed", "visual_bodies", "system_bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_rotational_mass_1d.py",
        "source_group": "ports",
        "domain": "rotational_shaft_inertia",
        "api_tags": ["ChSystemNSC", "ChShaft", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"INERTIA": 1.0, "INITIAL_PSI": 1.5, "INITIAL_SPEED": 0.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_013_partial",
        "mechanism_title": "one-dimensional rotational shaft inertia",
        "mechanism_summary": "A `ChShaft` with inertia 1 starts at angle 1.5 rad and speed 0.5 rad/s; a fixed disk visual is rotated from the shaft coordinate and checked against `psi=psi0+omega0*t`.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with shaft angle, speed, exact analytic angle, error, wrapped angle, inertia constants, visual and system body counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "shaft": {"api": "ChShaft", "inertia": 1.0, "initial_angle": 1.5, "initial_speed": 0.5},
        "visual": {"api": "ChBody", "fixed": True, "shapes": ["ChVisualShapeCylinder disk", "ChVisualShapeBox red phase marker"], "rotation": "QuatFromAngleZ(shaft.GetPos())"},
        "equations": ["psi_exact=1.5+0.5*t", "wrapped=atan2(sin(psi),cos(psi))", "error=psi-psi_exact"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000260",
        "name": "rotational shaft inertia",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rotational_shaft_inertia_curated.py",
        "weak_prompt": "Can you make a PyChrono `ChShaft` rotational inertia demo with a disk visual and a no-vis check against constant angular speed?",
        "precise_prompt": "Write a PyChrono one-dimensional rotational mass demo using `ChShaft` with inertia 1, initial coordinate `psi=1.5`, initial angular speed 0.5, no loads, a fixed visual rotor disk with a red phase marker updated from `QuatFromAngleZ(shaft.GetPos())`, dt=0.001, and no-vis diagnostics for psi, speed, exact analytic angle `1.5+0.5*t`, error, max error, wrapped angle, inertia, initial values, visual body count, system body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a one-dimensional rotational inertia with a visual rotor.",
        "nl2api_precise_user": "Give me the graph for `ChShaft` with inertia 1, initial position 1.5, speed 0.5, and a disk visual updated from the shaft angle.",
        "think_api2nl_weak": ["Read the graph as a 1D rotational shaft coordinate", "Mention ChShaft rather than a 3D rigid arm", "Ask for a fixed disk visual driven by shaft.GetPos", "Use psi=psi0+omega0*t as validation", "Require wrapped angle and error diagnostics"],
        "think_api2nl_precise": ["Preserve inertia, initial psi, initial speed, and dt", "Map the rotational DOF to ChShaft", "Map the visual rotor to a fixed ChBody with disk and phase marker", "Map exact angle and wrapped angle equations", "Require visual/system body counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with no gravity", "Create a ChShaft with inertia and initial state", "Create a fixed visual disk body", "Update the disk rotation from the shaft coordinate", "Validate psi, speed, exact angle, and wrapping"],
        "think_nl2api_precise": ["Set shaft inertia=1, pos=1.5, pos_dt=0.5", "Use no loads so speed remains constant", "Update rotor.SetRot(QuatFromAngleZ(psi))", "Compute exact=1.5+0.5*t", "Expose max_abs_error and wrapped angle"],
        "think_code_weak": ["Build a one-dimensional shaft DOF", "Add a disk visual and red phase marker", "Advance the shaft state", "Update the visual rotation from psi", "Compare against constant angular speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact inertia, initial angle, speed, and dt", "Use ChShaft instead of a 3D revolute body", "Keep the visual rotor fixed and driven by the shaft coordinate", "Compute analytic angle and wrapped angle", "Track max angle error", "Print all requested fields", "Keep argparse --no-vis runnable"],
        "repair_user": "My rotational mass demo uses a full rigid body, but I only need a scalar shaft coordinate and a visual disk. What should I repair?",
        "think_repair": ["Keep the scalar rotational inertia idea", "Use ChShaft for the coordinate", "Drive a fixed visual disk from shaft.GetPos", "Check psi=psi0+omega0*t", "Print exact, error, and wrapped angle"],
        "repair_answer": "Targeted repair:\n- Replace the free rigid body with `ChShaft` when you only need one rotational coordinate.\n- Set shaft inertia, initial position, and initial speed directly.\n- Use a fixed `ChBody` disk for visualization and update `SetRot(QuatFromAngleZ(shaft.GetPos()))` each step.\n- In `--no-vis`, print `psi`, speed, exact angle, error, max error, and wrapped angle.",
        "code_note": "The record teaches Chrono's scalar shaft API and how to attach a readable visual rotor to it.",
    }


def main() -> int:
    configs = [nonlinear_coordinate_spring_config(), coordinate_motor_config(), rigid_bushing_config(), shaft_config()]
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
