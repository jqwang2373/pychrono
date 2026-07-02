#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_011_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000205",
    "pychrono_manual_gold_v2_000206",
    "pychrono_manual_gold_v2_000207",
    "pychrono_manual_gold_v2_000208",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def car_config() -> dict:
    diagnostics = ["car", "velocity", "speed", "max_speed", "yaw", "drive_omega", "all_omega", "steer", "drive_torque", "contacts", "max_contacts", "axle_gaps", "max_axle_gap", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/car_rolling_disc_test.py",
        "source_group": "ports",
        "domain": "four_wheel_steered_rolling_disc_car",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkLockRevolute", "ChLoadBodyTorque"],
        "constants": {"R_WHEEL": 0.4, "W_WHEEL": 0.1, "L_CAR": 3.0, "W_CAR": 2.0, "M_CAR": 500.0, "R_STEERING": 5.0, "DRIVE_TORQUE": -200.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "four-wheel steered rolling-disc car",
        "mechanism_summary": "A 500 kg chassis rides on four SMC contact wheel cylinders with revolute axle joints, front steering geometry, and body-fixed drive torques on the two rear wheels.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with chassis motion, drive wheel speeds, steering angles, contacts, axle closure gaps, mass, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.8, "kn": 100000, "gn": 1000},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "contact": True},
            {"name": "chassis", "api": "ChBodyEasyBox", "mass": 500, "size": [1.89, 3.0, 0.4], "visual": "transparent red body with axle markers"},
            {"name": "wheels", "api": "ChBodyEasyCylinder", "count": 4, "radius": 0.4, "width": 0.1, "visual": "striped rolling discs"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "count": 4, "role": "steered wheel axles"}],
        "loads": [{"api": "ChLoadBodyTorque", "count": 2, "body_fixed_torque": [-200, 0, 0], "duration": 4.0}],
        "equations": ["front_left_steer=atan(L_CAR/R_STEERING)", "front_right_steer=atan(L_CAR/(W_CAR+R_STEERING))", "axle_gap_i=||chassis.TransformPointLocalToParent(offset_i)-wheel_i.pos||"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000205",
        "name": "four-wheel steered rolling-disc car",
        "metadata": metadata,
        "graph": graph,
        "code_file": "four_wheel_steered_car_curated.py",
        "weak_prompt": "Can you make a PyChrono four-wheel car demo with rolling-disc wheels, front steering, rear drive torque, and a no-vis summary of wheel speeds and axle gaps?",
        "precise_prompt": "Write a PyChrono SMC four-wheel rolling-disc car with Bullet collision, gravity [0,0,-9.81], a 500 kg chassis of length 3, width 2, height 0.4, four wheel cylinders of radius 0.4 and width 0.1, high-friction contact material with kn=kt=1e5 and gn=gt=1e3, four `ChLinkLockRevolute` axle joints, front steering angles atan(3/5) and atan(3/7), rear wheel body-fixed drive torques [-200,0,0] until 4 s, dt=0.002, striped wheel visuals, and no-vis diagnostics for chassis position, velocity, speed, max speed, yaw, drive wheel omega, all wheel omega, steering angles, drive torque, contacts, max contacts, axle closure gaps, max axle gap, mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a simple four-wheel car with steered front rolling discs and driven rear wheels.",
        "nl2api_precise_user": "Give me the graph for a 500 kg four-wheel SMC car with radius-0.4 rolling-disc wheels, steering geometry, revolute axles, and rear drive torques.",
        "think_api2nl_weak": ["Read the graph as a rolling-disc car contact model", "Mention front steering and rear drive torque", "Keep wheel/chassis visuals and axle joints explicit", "Ask for contact and axle-gap diagnostics", "Keep no-vis validation"],
        "think_api2nl_precise": ["Preserve mass, geometry, wheel sizes, steering radius, torque, material, and dt", "Map wheels to ChBodyEasyCylinder and axles to ChLinkLockRevolute", "Map rear torques to ChLoadBodyTorque", "Map steering equations with atan", "Require speed, omega, contact, and axle closure metrics"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet contact", "Create ground, chassis, and four contact wheels", "Add four revolute axle joints with steering frames", "Apply two rear-wheel torque loads", "Validate chassis motion, wheel speed, contacts, and axle gaps"],
        "think_nl2api_precise": ["Map wheel offsets from car width/length", "Map steering angles atan(L/R) and atan(L/(W+R))", "Map drive torque active before DRIVE_END", "Compute axle_gap_i from wheel and chassis points", "Expose max_speed and max_contacts diagnostics"],
        "think_code_weak": ["Build the SMC car scene", "Create visible chassis, striped wheels, and ground", "Connect wheels with steered revolute joints", "Apply rear wheel drive torques", "Advance contact dynamics", "Track speed, contacts, and axle closure", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, mass, material, steering, torque, and dt", "Compute front steering angles from radius geometry", "Use ChLoadBodyTorque on the two rear wheels", "Compute axle_gaps from transformed chassis offsets", "Track max contacts, speed, and axle gap", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My four-wheel car demo moves, but I cannot tell whether the front wheels are actually steered or whether the wheel joints stay closed. What should I add?",
        "think_repair": ["Keep the SMC four-wheel car", "Use steering-frame revolute joints for the front wheels", "Keep rear wheel drive torques explicit", "Compute each axle closure gap", "Print wheel speeds, steering angles, contacts, and gaps"],
        "repair_answer": "Targeted repair:\n- Initialize each wheel axle with a `ChLinkLockRevolute` frame whose axis includes the steering angle.\n- Apply rear drive using `ChLoadBodyTorque` on the two rear wheel bodies.\n- Add visible wheel stripes and axle markers so rotation and steering are readable.\n- In `--no-vis`, print steering angles, all wheel angular speeds, contact counts, axle closure gaps, chassis speed, and yaw.",
        "code_note": "The training signal is the combination of SMC wheel contact, steered revolute axle frames, rear torque loads, and axle-gap validation.",
    }


def cylinder_bed_config() -> dict:
    diagnostics = ["pos", "velocity", "omega_y", "roll_speed", "slip", "max_slip", "contacts", "max_contacts", "contact_spheres", "min_height", "max_omega_y", "qnorm", "radius", "width", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_cylinder_trigs.py",
        "source_group": "ports",
        "domain": "cylinder_on_fixed_contact_sphere_bed",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"RADIUS": 0.25, "WIDTH": 0.25, "MARKER_RADIUS": 0.02, "N_PLANE": 6, "X_FACTOR": 5, "OMEGA_Y": 10.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "rolling cylinder on fixed contact-sphere bed",
        "mechanism_summary": "A native SMC contact cylinder with spoke visuals rolls over a grid of 217 fixed contact spheres that represent a triangulated bed of markers.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with cylinder pose/velocity, rolling slip, contact counts, marker count, min height, omega, qnorm, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.1, "kn": 20000, "gn": 10},
        "bodies": [
            {"name": "fixed_sphere_bed", "api": "ChBodyEasySphere", "count": 217, "radius": 0.02, "fixed": True, "contact": True},
            {"name": "reference_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "transparent plate under markers"},
            {"name": "rolling_cylinder", "api": "ChBodyEasyCylinder", "axis": "Y", "radius": 0.25, "width": 0.25, "initial_velocity": [2.5, 0, 0], "initial_omega": [0, 10, 0], "visual": "blue cylinder with spokes"},
        ],
        "validation": {"equations": ["roll_speed=R*omega_y", "slip=v_x-roll_speed", "qnorm=sqrt(||pos||^2+||vel||^2+||omega||^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000206",
        "name": "cylinder on contact-sphere bed",
        "metadata": metadata,
        "graph": graph,
        "code_file": "cylinder_on_sphere_bed_curated.py",
        "weak_prompt": "Can you make a PyChrono contact demo where a cylinder rolls over a bed of fixed contact spheres, with no-vis slip and contact diagnostics?",
        "precise_prompt": "Write a PyChrono SMC cylinder-on-sphere-bed contact demo with Bullet collision, gravity [0,0,-9.81], cylinder radius 0.25, width 0.25 along the Y axis, fixed contact-sphere markers of radius 0.02 arranged as (6*5+1) by (6+1), material friction 0.1, kn=kt=20000, gn=gt=10, initial cylinder velocity [R*10,0,0], angular velocity [0,10,0], spoke visuals, dt=0.001, and no-vis diagnostics for cylinder pose, velocity, omega_y, roll_speed, slip, max_slip, contacts, max_contacts, contact-sphere count, min height, max omega_y, qnorm, radius, width, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a cylinder rolling over a fixed bed of contact spheres.",
        "nl2api_precise_user": "Give me the graph for an SMC cylinder with radius 0.25 rolling on 217 fixed sphere markers with slip diagnostics.",
        "think_api2nl_weak": ["Read the graph as cylinder contact over discrete marker spheres", "Mention the fixed sphere bed and spoke cylinder", "Mention SMC material stiffness and friction", "Ask for slip and contact-count diagnostics", "Keep no-vis validation"],
        "think_api2nl_precise": ["Preserve radius, width, marker count, material, initial velocity, omega, and dt", "Map marker bed to fixed ChBodyEasySphere bodies", "Map cylinder to ChBodyEasyCylinder on Y axis", "Compute roll_speed=R*omega_y and slip", "Require qnorm, min height, and contacts"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create fixed sphere marker grid and visual plate", "Create a rolling contact cylinder with spokes", "Initialize velocity and omega for rolling", "Validate slip, contacts, and height"],
        "think_nl2api_precise": ["Map marker grid count to (N*X_FACTOR+1)*(N+1)", "Map material setters for friction, kn, gn, kt, gt", "Map initial v_x=R*OMEGA_Y", "Compute max_slip and max_contacts", "Expose radius and width diagnostics"],
        "think_code_weak": ["Build the SMC contact system", "Add fixed contact spheres in a grid", "Add the rolling cylinder with spoke visuals", "Step the contact dynamics", "Track rolling slip and contacts", "Track min height and omega", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact marker grid, cylinder geometry, material, and dt", "Initialize v_x=R*omega_y", "Compute roll_speed=R*omega_y", "Compute slip=v_x-roll_speed", "Track max_slip, contacts, min_height, and qnorm", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My cylinder-bed contact demo only prints the marker count, so I cannot tell whether the cylinder is rolling or just sliding. What should I repair?",
        "think_repair": ["Keep the cylinder on fixed marker spheres", "Compute rolling speed from omega_y", "Compare v_x to R*omega_y", "Track contact counts and minimum height", "Print qnorm and geometry constants"],
        "repair_answer": "Targeted repair:\n- Add spoke visuals to the cylinder so rotation is visible.\n- Initialize `v_x=R*omega_y` and report `roll_speed=R*omega_y`.\n- Print `slip=v_x-roll_speed`, `max_slip`, contact count, max contacts, marker count, min cylinder height, qnorm, radius, and width in `--no-vis`.\n- Keep the sphere bed fixed and contact-enabled so the contact signal is meaningful.",
        "code_note": "This record separates the fixed sphere-bed geometry from the rolling cylinder and validates the mechanism through slip and contact counts.",
    }


def distance_config() -> dict:
    diagnostics = ["p0", "p1", "sum_p0", "length_errors", "max_length_error", "speed0", "speed1", "max_speed", "min_y", "energy_proxy", "mass", "length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/coordinate_vector_constraint.py",
        "source_group": "ports",
        "domain": "coordinate_vector_distance_double_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkDistance", "ChVisualShapeSegment"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "coordinate-vector distance constrained double pendulum",
        "mechanism_summary": "Two visible point masses form a double pendulum under gravity, with native `ChLinkDistance` constraints replacing coordinate-vector distance equations and mutable segment visuals showing both constrained spans.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mass positions, two length errors, max length error, speeds, min y, energy proxy, mass/length constants, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "visual": "black anchor"},
            {"name": "mass0", "api": "ChBodyEasySphere", "mass": 2.5, "initial_position": [0.8, 0, 0], "visual": "blue sphere"},
            {"name": "mass1", "api": "ChBodyEasySphere", "mass": 2.5, "initial_position": [1.6, 0, 0], "visual": "red sphere"},
            {"name": "span_visuals", "api": "ChVisualShapeSegment", "count": 2, "visual": "mutable black distance spans"},
        ],
        "links": [{"api": "ChLinkDistance", "count": 2, "rest_length": 0.8}],
        "validation": {"equations": ["e0=||p0-anchor||-L", "e1=||p1-p0||-L", "energy_proxy=0.5*m*(v0^2+v1^2)+m*g*(y0+y1)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000207",
        "name": "coordinate-vector distance double pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "coordinate_vector_distance_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono point-mass double pendulum using distance constraints, with visible constraint segments and a no-vis length-error report?",
        "precise_prompt": "Write a PyChrono coordinate-vector style double pendulum with gravity [0,-9.81,0], two visible `ChBodyEasySphere` point masses of mass 2.5 at [0.8,0,0] and [1.6,0,0], a fixed anchor sphere at the origin, two `ChLinkDistance` constraints of rest length 0.8, mutable segment visuals for both constrained spans, dt=0.001, and no-vis diagnostics for p0, p1, sum_p0, both length errors, max length error, both speeds, max speed, min y, energy proxy, mass, length, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a double pendulum made from two point masses and distance constraints.",
        "nl2api_precise_user": "Give me the graph for two mass-2.5 spheres with two length-0.8 `ChLinkDistance` constraints and mutable span visuals.",
        "think_api2nl_weak": ["Read the graph as a constrained point-mass double pendulum", "Mention two native distance links", "Mention mutable segment visuals for the constraints", "Ask for length errors and energy proxy", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve masses, length, initial positions, gravity, and dt", "Map point masses to ChBodyEasySphere", "Map coordinate-vector constraints to ChLinkDistance", "Map visuals to mutable ChVisualShapeSegment spans", "Require both length errors and max error"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create fixed anchor and two visible masses", "Add two ChLinkDistance constraints", "Add mutable segment visuals for both spans", "Validate length errors, speeds, min y, and energy"],
        "think_nl2api_precise": ["Map e0=||p0-anchor||-L", "Map e1=||p1-p0||-L", "Map energy proxy from kinetic and gravitational terms", "Track max_speed and max_length_error", "Expose mass and length constants"],
        "think_code_weak": ["Build the point-mass pendulum", "Create visible anchor and two mass spheres", "Connect anchor-mass and mass-mass with ChLinkDistance", "Update mutable segment visuals", "Step the dynamics under gravity", "Track distance errors and speeds", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, length, initial positions, gravity, and dt", "Initialize two ChLinkDistance constraints", "Compute e0 and e1 from world positions", "Compute energy_proxy=0.5*m*(v0^2+v1^2)+m*g*(y0+y1)", "Track max length error, max speed, and min y", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My coordinate-vector pendulum shows two spheres, but the constraints are invisible and I do not know whether the lengths are being maintained. What should I repair?",
        "think_repair": ["Keep the two-mass distance constrained pendulum", "Use ChLinkDistance for both spans", "Add mutable segment visuals for the constraints", "Compute both length errors", "Print max error, speeds, min y, and counts"],
        "repair_answer": "Targeted repair:\n- Add two real `ChLinkDistance` constraints: anchor-to-mass0 and mass0-to-mass1.\n- Add mutable `ChVisualShapeSegment` spans so the constraints are visible during rendering.\n- Compute `||p0-anchor||-L` and `||p1-p0||-L` each step.\n- Print both length errors, maximum length error, speeds, minimum y, energy proxy, and body/link counts in `--no-vis`.",
        "code_note": "The example is useful because the geometric constraints are both visible and numerically checked through two independent length errors.",
    }


def extended_coordinate_config() -> dict:
    diagnostics = ["x", "velocity", "forces", "bristle", "gear_w", "ratio_error", "spring_lengths", "max_abs_x", "max_abs_force", "max_limit_violation", "limit", "gear_ratio", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/coordinate_spring_damper_ext.py",
        "source_group": "ports",
        "domain": "extended_coordinate_spring_friction_limit_gear",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadBodyForce", "ChLinkMotorRotationSpeed", "ChFunctionConst"],
        "constants": {"MASS": 0.5, "STIFFNESS": 100.0, "DAMPING": 2.8284271247, "INITIAL_VELOCITY": 10.0, "FRICTION_DYNAMIC": 1.4715, "LIMIT": 0.95, "LIMIT_STIFFNESS": 800.0, "GEAR_RATIO": -0.3333333333, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "extended coordinate spring/friction/limit/gear connector suite",
        "mechanism_summary": "Three prismatic coordinate rows demonstrate regularized friction, bristle-like friction, and limit stops with coil visuals, while two motorized gears show a -1/3 speed ratio.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with three row positions/velocities/forces, bristle state, gear speeds, ratio error, spring lengths, maxima, limit violation, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "coordinate_rows", "api": "ChBodyEasyBox", "count": 3, "mass": 0.5, "initial_velocity": [10, 0, 0], "visual": "three colored prismatic masses with coil visuals"},
            {"name": "gears", "api": "ChBodyEasyCylinder", "count": 2, "visual": "input/output gear discs with spokes"},
            {"name": "limit_stops", "api": "ChBodyEasyBox", "count": 2, "fixed": True},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "count": 3, "axis": "X"},
            {"api": "ChLinkTSDA", "count": 3, "role": "zero-force coil visuals"},
            {"api": "ChLinkMotorRotationSpeed", "count": 2, "speeds": [6.2831853, -2.0943951]},
        ],
        "loads": [{"api": "ChLoadBodyForce", "count": 3, "force_laws": ["regularized friction spring", "bristle friction spring", "limit stop penalty"]}],
        "validation": {"equations": ["F_regular=-k*x-c*v+friction(v)", "F_limit=-kL*(x-limit)-cL*max(v,0)", "ratio_error=w1-GEAR_RATIO*w0"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000208",
        "name": "extended coordinate spring/friction/limit/gear connector suite",
        "metadata": metadata,
        "graph": graph,
        "code_file": "coordinate_spring_ext_curated.py",
        "weak_prompt": "Can you make a PyChrono demo with several 1D coordinate connector effects: friction spring, bristle friction, limit stops, and a small gear-ratio check?",
        "precise_prompt": "Write a PyChrono extended coordinate connector demo with zero gravity, three 0.5 kg prismatic x-slider rows starting at velocity 10, stiffness 100, damping 2*0.10*sqrt(100/0.5), regularized friction using tanh terms, a bristle row with state z_dot=v-25*abs(v)*z and force -120*z, a limit-stop row with limit 0.95, stop stiffness 800 and damping 80, zero-force `ChLinkTSDA` coil visuals for all three rows, two `ChLinkMotorRotationSpeed` gear discs with speeds 2*pi and -2*pi/3, dt=0.0005, and no-vis diagnostics for row positions, velocities, forces, bristle state, gear speeds, ratio error, spring lengths, max absolute x, max absolute force, max limit violation, limit, gear ratio, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a compact coordinate-connector suite with friction, bristle, stops, and a gear-ratio case.",
        "nl2api_precise_user": "Give me the graph for three prismatic coordinate rows with explicit force laws, three coil visuals, and two motorized gears with a -1/3 speed ratio.",
        "think_api2nl_weak": ["Read the graph as an extended 1D coordinate connector suite", "Mention regularized friction, bristle friction, limit stops, and gear ratio", "Keep coil spring visuals separate from explicit force loads", "Ask for row force and gear ratio diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve masses, stiffness, damping, friction constants, limit, gear speeds, and dt", "Map rows to ChBodyEasyBox plus ChLinkLockPrismatic", "Map explicit force laws to ChLoadBodyForce", "Map visuals to zero-force ChLinkTSDA coils", "Require max force, limit violation, and ratio error"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create three prismatic slider rows", "Add explicit load forces for friction and stops", "Add two motorized gears for ratio checking", "Validate row positions, forces, bristle, and gear speeds"],
        "think_nl2api_precise": ["Map F_regular=-k*x-c*v+friction(v)", "Map bristle update z_dot=v-25*abs(v)*z", "Map limit stop force outside +/-limit", "Map gear speed motors to 2*pi and -2*pi/3", "Expose max_abs_force and max_limit_violation"],
        "think_code_weak": ["Build the zero-gravity coordinate connector scene", "Create three visible prismatic slider rows", "Render each row with a coil TSDA visual", "Apply explicit regularized, bristle, and limit-stop forces", "Add two speed-motor gear discs", "Track row maxima and gear ratio error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact constants, force laws, gear speeds, and dt", "Update ChLoadBodyForce every step", "Integrate the bristle internal state", "Clamp explicit row forces for stable validation", "Compute ratio_error=w1-GEAR_RATIO*w0", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My extended coordinate connector demo has three sliding masses, but the force laws are hidden and the spring visuals are just rods. How should I repair it?",
        "think_repair": ["Keep the three coordinate rows", "Write the regularized, bristle, and limit-stop force equations explicitly", "Use ChLoadBodyForce for each row", "Use ChLinkTSDA plus ChVisualShapeSpring for coil visuals", "Print row forces, bristle state, limit violation, and gear ratio"],
        "repair_answer": "Targeted repair:\n- Put each coordinate force law in the code: regularized friction spring, bristle state force, and limit-stop penalty.\n- Apply the forces through `ChLoadBodyForce` on prismatic slider bodies.\n- Use zero-force `ChLinkTSDA` objects with `ChVisualShapeSpring` so every connector is rendered as a coil, not a rod.\n- Add the two speed-motor gear discs and print `ratio_error=w1-GEAR_RATIO*w0`.\n- In `--no-vis`, print row positions, velocities, forces, bristle state, spring lengths, max force, max limit violation, gear speeds, and object counts.",
        "code_note": "The record teaches explicit coordinate connector force laws with readable coil visuals and a separate gear-ratio validation path.",
    }


def main() -> int:
    configs = [car_config(), cylinder_bed_config(), distance_config(), extended_coordinate_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"preserved {len(rows)} existing records; appended {len(new_rows)} records; total {len(rows) + len(new_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
