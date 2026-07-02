#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_010_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000197",
    "pychrono_manual_gold_v2_000198",
    "pychrono_manual_gold_v2_000199",
    "pychrono_manual_gold_v2_000200",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def drivetrain_config() -> dict:
    diagnostics = [
        "phi_crank",
        "phi_flywheel",
        "solution_delta",
        "omega_crank",
        "gear_angles",
        "piston_strokes",
        "stroke_span",
        "avg_stroke",
        "support_extensions",
        "max_support_extension",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/drive_train_test.py",
        "source_group": "ports",
        "domain": "four_piston_drivetrain_replay",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"L0": 0.2, "L1": 0.5, "L2": 0.1, "A": 0.025, "DISC_BIG": 0.15, "DISC_SMALL": 0.05, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "four-piston drivetrain visual replay",
        "mechanism_summary": "A visible crank, four rods, four pistons, gear-ratio rotors, a flywheel, torque arrow, and two coil-rendered support springs replay a four-piston drivetrain kinematic cycle.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with crank/flywheel angles, gear ratios, four piston strokes, support spring extensions, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "kinematic drivetrain replay with visible components"},
        "bodies": [
            {"name": "crankshaft", "api": "ChBody", "visual": "offset throws and pins"},
            {"name": "connecting_rods", "api": "ChBodyEasyBox", "count": 4, "visual": "gray rods"},
            {"name": "pistons", "api": "ChBodyEasyCylinder", "count": 4, "axis": "X", "visual": "colored sliding pistons"},
            {"name": "gears_and_flywheel", "api": "ChBodyEasyCylinder", "count": 5, "ratios": [1, 3, 3, 9, 1], "visual": "spoked discs"},
            {"name": "pin_markers", "api": "ChBodyEasySphere", "count": 8, "visual": "crank and wrist pin dots"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "count": 2, "role": "zero-force support coils", "visual": "ChVisualShapeSpring"}
        ],
        "kinematics": {
            "equations": [
                "theta=0.5*alpha*t^2 while torque is active",
                "gear_angles=(theta,3*theta,3*theta,9*theta,theta)",
                "stroke_i=pin_parallel+sqrt(L1^2-pin_perp^2)",
            ]
        },
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000197",
        "name": "four-piston drivetrain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "drivetrain_four_piston_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a four-piston crank drivetrain with visible rods, pistons, gears, a flywheel, and coil support springs, plus a headless stroke summary?",
        "precise_prompt": "Write a PyChrono four-piston drivetrain replay with zero gravity, crank constants L0=0.2, L1=0.5, L2=0.1, A=0.025, gear radii 0.15 and 0.05, gear angle ratios theta, 3*theta, 3*theta, 9*theta, and theta, four visible connecting rods and pistons, eight pin markers, a torque arrow on the last gear, two zero-force ChLinkTSDA coil support springs using ChVisualShapeSpring, dt=0.0001, and no-vis diagnostics for crank/flywheel angles, solution delta, crank speed, gear angles, four piston strokes, stroke span, average stroke, support extensions, max support extension, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible four-piston drivetrain with gear ratios and stroke diagnostics.",
        "nl2api_precise_user": "Give me the API graph for a four-piston crank with four rods, four pistons, 1:3:9 gear visuals, a flywheel, torque arrow, and coil-rendered support springs.",
        "think_api2nl_weak": ["Read the graph as a four-piston drivetrain visual replay", "Mention crank, rods, pistons, gear train, and flywheel", "Keep support springs as coil-rendered TSDA links", "Ask for piston stroke and gear-angle diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve L0, L1, L2, A, gear radii, ratios, and dt", "Map rods to ChBodyEasyBox and pistons to ChBodyEasyCylinder", "Map support coils to ChLinkTSDA plus ChVisualShapeSpring", "Map gear ratios to theta, 3theta, and 9theta", "Require stroke span and support-extension diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed visible drivetrain bodies", "Update crank, rods, pistons, and gears from theta(t)", "Add two zero-force coil support springs", "Validate angles, strokes, extensions, and counts"],
        "think_nl2api_precise": ["Map theta=0.5*alpha*t^2 and gear ratios", "Map piston stroke equation using rod closure", "Map mutable segment visuals to gear links and torque arrow", "Map ChVisualShapeSpring to support coils", "Expose all no-vis drivetrain diagnostics"],
        "think_code_weak": ["Build a zero-gravity Chrono scene", "Create visible crank, rods, pistons, pins, gears, flywheel, and guides", "Render support springs with ChLinkTSDA and ChVisualShapeSpring", "Update kinematics from theta(t) and rod closure", "Track gear angles and four piston strokes", "Track support spring extensions", "Print no-vis diagnostics and object counts"],
        "think_code_precise": ["Use exact dimensions, gear radii, ratios, and dt", "Compute stroke_i=pin_parallel+sqrt(L1^2-pin_perp^2)", "Set gear angles theta, 3theta, 3theta, 9theta, theta", "Use mutable segment visuals for gear links and torque arrow", "Compute stroke_span and support extension maxima", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My drivetrain demo shows pistons and gears, but the support springs are just rods and the no-vis output does not prove the gear ratios or piston strokes. What should I repair?",
        "think_repair": ["Keep the four-piston drivetrain mechanism", "Replace support rods with ChLinkTSDA coil visuals", "Expose gear ratio equations", "Compute rod-closure piston strokes", "Print stroke, angle, and spring-extension diagnostics"],
        "repair_answer": "Targeted repair:\n- Use real `ChLinkTSDA` objects for the two support springs and attach `ChVisualShapeSpring`; do not draw them as rods.\n- Update the gear bodies with `theta`, `3*theta`, `3*theta`, `9*theta`, and `theta` so the ratio chain is explicit.\n- Compute each piston stroke from the crank pin projection and rod closure equation.\n- In `--no-vis`, print crank/flywheel angles, gear angles, all four strokes, stroke span, support spring extensions, and body/link counts.",
        "code_note": "The example is a kinematic drivetrain replay; its training signal is the visible mechanism, gear-ratio equations, coil spring visuals, and stroke verification.",
    }


def mecanum_config() -> dict:
    diagnostics = [
        "chassis",
        "velocity",
        "desired_velocity",
        "wheel_targets",
        "wheel_x",
        "wheel_errors",
        "max_wheel_error",
        "max_speed_error",
        "contacts",
        "max_contacts",
        "friction_angles",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/mecanum_wheel_rolling_disc_test.py",
        "source_group": "ports",
        "domain": "mecanum_wheel_chassis_contact",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkLockRevolute", "ChLoadBodyTorque", "ChLoadBodyForce"],
        "constants": {"R_WHEEL": 0.4, "W_WHEEL": 0.2, "M_CAR": 500.0, "P_CONTROL": 500.0, "CHASSIS_DRIVE_GAIN": 1250.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "four-wheel mecanum rolling-disc chassis",
        "mechanism_summary": "A 500 kg chassis rides on four high-friction SMC wheels, each revolute-mounted on an axle and decorated with diagonal roller cylinders at +/-45 degrees while torque and chassis force controllers drive sideways motion.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with chassis pose/velocity, target and actual wheel speeds, wheel errors, contacts, friction angles, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0.9, "kn": 100000, "gn": 1000},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "contact": True},
            {"name": "chassis", "api": "ChBodyEasyBox", "mass": 500, "visual": "transparent blue body with axle markers"},
            {"name": "wheels", "api": "ChBodyEasyCylinder", "count": 4, "radius": 0.4, "width": 0.2, "visual": "12 diagonal roller cylinders per wheel"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "count": 4, "role": "wheel axles"}],
        "loads": [{"api": "ChLoadBodyTorque", "count": 4}, {"api": "ChLoadBodyForce", "role": "chassis velocity controller"}],
        "equations": ["wheel_targets=(vx-vy+wL, -vx-vy-wL, -vx-vy+wL, vx-vy-wL)/R", "torque=P*(target-omega_x)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000198",
        "name": "mecanum wheel chassis",
        "metadata": metadata,
        "graph": graph,
        "code_file": "mecanum_wheel_chassis_curated.py",
        "weak_prompt": "Can you build a PyChrono mecanum chassis with four visible roller wheels and print a no-vis check for the wheel speed controller?",
        "precise_prompt": "Write a PyChrono SMC mecanum-wheel chassis demo with Bullet collision, gravity [0,0,-9.81], a 500 kg chassis sized 3 by 3 by 0.4, four ChBodyEasyCylinder wheels of radius 0.4 and width 0.2, high-friction ChContactMaterialSMC with kn=kt=1e5 and gn=gt=1e3, four ChLinkLockRevolute axles, 12 diagonal roller visuals per wheel with friction angles [-pi/4, pi/4, pi/4, -pi/4], torque control P=500, chassis drive gain 1250, dt=0.002, and no-vis diagnostics for chassis pose, velocity, desired velocity, target wheel speeds, actual wheel x speeds, wheel errors, max wheel error, max speed error, contacts, max contacts, friction angles, chassis mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a mecanum vehicle with four angled-roller wheels and wheel-speed diagnostics.",
        "nl2api_precise_user": "Give me the API graph for a 500 kg four-wheel mecanum chassis with SMC contact, revolute axles, torque loads, and +/-45 degree roller visuals.",
        "think_api2nl_weak": ["Read the graph as a mecanum-wheel contact chassis", "Mention four revolute-mounted rolling-disc wheels", "Mention diagonal roller visuals, not plain cylinders", "Ask for wheel-speed target and error diagnostics", "Keep contact count and no-vis validation"],
        "think_api2nl_precise": ["Preserve wheel radius, width, chassis mass, gains, material, and dt", "Map wheels to ChBodyEasyCylinder and axles to ChLinkLockRevolute", "Map controllers to ChLoadBodyTorque and ChLoadBodyForce", "Map wheel target equation to mecanum kinematics", "Require target/actual speed and contact diagnostics"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create ground, chassis, and four contact wheels", "Add revolute axle links", "Add torque and chassis drive loads", "Validate wheel targets, errors, chassis velocity, and contacts"],
        "think_nl2api_precise": ["Map the four wheel offsets and friction angles", "Map target speed equation divided by R_WHEEL", "Map torque=P*(target-omega_x)", "Map SMC material stiffness and damping", "Expose max_wheel_error and max_contacts"],
        "think_code_weak": ["Build the SMC contact chassis", "Create four visible mecanum wheels with diagonal rollers", "Attach each wheel to the chassis with a revolute axle", "Apply wheel torque and chassis force controllers", "Step the contact dynamics", "Track speed and wheel-target errors", "Print no-vis controller/contact diagnostics"],
        "think_code_precise": ["Use exact mass, geometry, material, gains, and dt", "Compute mecanum wheel targets from vx, vy, yaw_rate", "Apply torque=P*(target-omega_x) on each wheel", "Use diagonal roller visuals at +/-pi/4", "Track contacts, max wheel error, and max speed error", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My mecanum demo uses four cylinders, but I cannot see the roller direction and there is no evidence that the wheel-speed controller is doing anything. What should I repair?",
        "think_repair": ["Keep the four-wheel mecanum chassis", "Add diagonal roller cylinders to each wheel", "Use revolute axle joints", "Add torque loads for target wheel speeds", "Print target, actual, error, chassis velocity, and contacts"],
        "repair_answer": "Targeted repair:\n- Keep each wheel as a contact cylinder, but add 12 diagonal roller cylinder visuals using the +/-45 degree friction-angle pattern.\n- Connect each wheel to the chassis with `ChLinkLockRevolute`, not a fixed visual offset.\n- Add one `ChLoadBodyTorque` per wheel and update it with `torque=P*(target-omega_x)`.\n- Print target wheel speeds, actual local x wheel speeds, wheel errors, chassis velocity error, contact counts, and friction angles in `--no-vis`.",
        "code_note": "The example uses robust wheel contact plus explicit mecanum kinematics and roller visuals, so the training signal is both the API graph and the controller diagnostics.",
    }


def gear_config() -> dict:
    diagnostics = [
        "rack_x",
        "rack_offset",
        "target_offset",
        "rack_v",
        "shaft_angle",
        "shaft_w",
        "shaft2_angle",
        "shaft2_w",
        "ratio_error",
        "max_offset_error",
        "max_ratio_error",
        "spring_lengths",
        "teeth",
        "module",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/involute_gear_graphics.py",
        "source_group": "ports",
        "domain": "involute_gear_rack_visual_drive",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeBox", "ChVisualShapeLine"],
        "constants": {"MODULE": 0.005, "N_TEETH_0": 16, "N_TEETH_1": 48, "N_TEETH_2": 10, "RACK_STIFFNESS": 2000.0, "RACK_DAMPING": 50.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "involute gear pair and driven rack",
        "mechanism_summary": "Two shafts carry explicit tooth-ring involute gear visuals, an orange rack slides against the small red gear, and rack/gear compliance is shown with coil-rendered TSDA spring-dampers.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with rack target/offset, gear ratio error, angular speeds, spring lengths, tooth counts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "main_shaft", "api": "ChBody", "visual": "shaft plus 16-tooth red gear and 48-tooth green gear"},
            {"name": "secondary_shaft", "api": "ChBody", "visual": "shaft plus 10-tooth blue gear"},
            {"name": "rack", "api": "ChBody", "visual": "orange toothed rack"},
            {"name": "anchors", "api": "ChBodyEasySphere", "visual": "spring anchor"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "name": "rack drive spring", "k": 2000, "c": 50, "visual": "ChVisualShapeSpring"},
            {"api": "ChLinkTSDA", "name": "gear compliance spring", "k": 1000, "c": 20, "visual": "ChVisualShapeSpring"},
        ],
        "equations": ["rack_offset=0.5*(cos(2*pi*t)-1)*0.2", "shaft_angle=-rack_offset/r0", "shaft2_angle=-(r1/r2)*shaft_angle"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000199",
        "name": "involute gear and rack",
        "metadata": metadata,
        "graph": graph,
        "code_file": "involute_gear_rack_curated.py",
        "weak_prompt": "Can you make a PyChrono gear-and-rack visualization with visible teeth and coil spring-dampers, and print a headless gear-ratio check?",
        "precise_prompt": "Write a PyChrono zero-gravity involute gear and rack demo with module 0.005, tooth counts 16, 48, and 10, pitch radii based on m*N/2, an orange rack with 20 visible teeth, a main shaft carrying red and green tooth rings, a secondary shaft carrying a blue gear, rack_offset=0.5*(cos(2*pi*t)-1)*0.2, shaft_angle=-rack_offset/r0, shaft2_angle=-(r1/r2)*shaft_angle, rack drive ChLinkTSDA k=2000 c=50 with ChVisualShapeSpring, gear compliance ChLinkTSDA k=1000 c=20 with ChVisualShapeSpring, dt=0.001, and no-vis diagnostics for rack position, rack offset/target, rack velocity, both shaft angles and speeds, wrapped gear ratio error, max offset error, max ratio error, spring lengths, tooth counts, module, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visible involute gear pair and rack drive with a ratio check.",
        "nl2api_precise_user": "Give me the graph for a module-0.005 gear/rack visual drive with 16, 48, and 10 tooth gears and two coil-rendered TSDA springs.",
        "think_api2nl_weak": ["Read the graph as a gear/rack visual drive", "Mention explicit gear and rack teeth", "Keep both spring-dampers as coil TSDA links", "Mention rack-pinion and gear-ratio equations", "Ask for wrapped ratio-error diagnostics"],
        "think_api2nl_precise": ["Preserve module, tooth counts, pitch radii, stiffness, damping, and dt", "Map tooth rings to repeated ChVisualShapeBox teeth and pitch circles", "Map rack motion to rack_offset(t)", "Map springs to ChLinkTSDA and ChVisualShapeSpring", "Require offset and ratio checks"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create visible gear shafts and toothed rack", "Add rack and gear compliance TSDA coil springs", "Drive rack and gear angles kinematically", "Validate rack target and gear ratio"],
        "think_nl2api_precise": ["Map r=m*N/2 for pitch radii", "Map shaft_angle=-rack_offset/r0", "Map shaft2_angle=-(r1/r2)*shaft_angle", "Use wrapped angle error for 2*pi crossings", "Expose spring lengths and tooth counts"],
        "think_code_weak": ["Build a zero-gravity gear/rack scene", "Draw tooth rings and rack teeth with visual boxes", "Add coil-rendered TSDA springs for rack drive and gear compliance", "Update rack offset and shaft rotations from equations", "Compute wrapped ratio error", "Track max offset and ratio errors", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact module, tooth counts, pitch radii, stiffness, damping, and dt", "Create tooth geometry and pitch-circle visuals", "Compute rack_offset and rack_velocity analytically", "Compute gear angles from rack-pinion equations", "Wrap ratio error through [-pi,pi]", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My gear/rack scene only has smooth discs and a sliding block, and the spring-damper is just a line. How should I make it useful?",
        "think_repair": ["Keep the rack-pinion mechanism", "Draw explicit teeth on gears and rack", "Use ChLinkTSDA with ChVisualShapeSpring for compliance", "Compute shaft angles from rack offset", "Print target offset and wrapped ratio error"],
        "repair_answer": "Targeted repair:\n- Replace smooth gear discs with visible tooth rings and pitch-circle line visuals.\n- Draw the rack with repeated tooth boxes, not just a rectangular slider.\n- Use `ChLinkTSDA` plus `ChVisualShapeSpring` for the rack drive and gear compliance springs.\n- Update `shaft_angle=-rack_offset/r0` and `shaft2_angle=-(r1/r2)*shaft_angle` explicitly.\n- Print rack target error, wrapped gear-ratio error, spring lengths, tooth counts, and body/link counts in `--no-vis`.",
        "code_note": "The code keeps the gear/rack kinematics checkable while making the teeth and coil spring-dampers visible for visualization training.",
    }


def piston_engine_config() -> dict:
    diagnostics = [
        "crank_angle",
        "piston_x",
        "sum_x",
        "mean_x",
        "span",
        "max_abs_sum_x",
        "max_span",
        "conrod_angles",
        "omega_drive",
        "pistons",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/piston_engine.py",
        "source_group": "ports",
        "domain": "kinematic_boxer_piston_engine",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChVisualShapeCylinder", "ChVisualShapeBox", "ChVisualShapeSphere"],
        "constants": {"OMEGA_DRIVE": 6.2831853072, "PISTON_MASS": 0.5, "CONROD_LENGTH": 0.10, "CRANK_ARM_LENGTH": 0.04, "PISTON_RADIUS": 0.02, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "kinematic four-cylinder boxer piston engine",
        "mechanism_summary": "A fixed-axis crankshaft with four phased throws drives four conrods and opposed pistons in a boxer layout, with a transparent engine housing and no-vis balance diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with crank angle, four piston positions, sum/mean/span, conrod angles, drive speed, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "housing", "api": "ChBodyEasyBox", "fixed": True, "visual": "transparent engine block"},
            {"name": "crankshaft", "api": "ChBody", "visual": "red shaft cylinder"},
            {"name": "crank_throws", "api": "ChBody", "count": 4, "visual": "offset arm and pin cylinder"},
            {"name": "conrods", "api": "ChBody", "count": 4, "visual": "blue rods with big/small end spheres"},
            {"name": "pistons", "api": "ChBody", "count": 4, "mass": 0.5, "visual": "brown cylinders"},
        ],
        "kinematics": {"equations": ["height=r*sin(phi1)", "phi2=asin(height/L)", "piston_distance=r*cos(phi1)+L*cos(phi2)", "sum_x=sum(piston_x_i)"]},
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000200",
        "name": "boxer piston engine",
        "metadata": metadata,
        "graph": graph,
        "code_file": "piston_engine_boxer_curated.py",
        "weak_prompt": "Can you make a PyChrono boxer piston-engine animation with four pistons, conrods, a crankshaft, and a no-vis balance summary?",
        "precise_prompt": "Write a PyChrono zero-gravity kinematic boxer piston engine with drive speed 2*pi rad/s, crank phases [0, pi, pi, 0], piston axes [0, pi, pi, 0], piston mass 0.5, piston radius 0.02, piston length 0.05, conrod length 0.10, conrod size 0.10 by 0.02 by 0.02, crank arm length 0.04, four visible crank throws, four blue conrods with end spheres, four visible piston cylinders, a transparent housing, dt=0.002, and no-vis diagnostics for crank angle, four piston x positions, sum_x, mean_x, span, max_abs_sum_x, max_span, conrod angles, drive speed, piston count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a four-cylinder boxer engine animation with piston balance diagnostics.",
        "nl2api_precise_user": "Give me the graph for a kinematic boxer engine with crank phases [0, pi, pi, 0], four rods, four pistons, and slider-crank equations.",
        "think_api2nl_weak": ["Read the graph as a four-cylinder boxer piston engine", "Mention crankshaft, throws, conrods, opposed pistons, and housing", "Map the motion to slider-crank kinematics", "Ask for piston balance diagnostics", "Keep no-vis output explicit"],
        "think_api2nl_precise": ["Preserve phases, drive speed, crank arm, conrod length, piston size, and dt", "Map pistons and conrods to visible ChBody objects", "Map phi2=asin(height/L) and piston distance equations", "Use sum_x and span as balance checks", "Require conrod angle and object-count diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create housing, crankshaft, throws, conrods, and pistons", "Drive crank angle kinematically", "Update rods and pistons from slider-crank closure", "Validate piston positions and balance"],
        "think_nl2api_precise": ["Map crank phases [0,pi,pi,0] and piston axes [0,pi,pi,0]", "Map height=r*sin(phi1)", "Map phi2=asin(height/L)", "Map piston_distance=r*cos(phi1)+L*cos(phi2)", "Expose sum_x, span, and max-span diagnostics"],
        "think_code_weak": ["Build a zero-gravity Chrono scene", "Create transparent housing, crankshaft, throws, rods, and pistons", "Compute slider-crank closure for each cylinder", "Update visible bodies every step", "Track piston balance and span", "Print no-vis engine diagnostics"],
        "think_code_precise": ["Use exact phases, geometry, mass, omega, and dt", "Compute phi2=asin(r*sin(phi1)/L)", "Compute piston_distance=r*cos(phi1)+L*cos(phi2)", "Position rods at crank-pin/piston midpoint", "Track sum_x, max_abs_sum_x, and max_span", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My piston engine demo rotates a crank, but the rods and pistons are not tied to slider-crank geometry and I cannot check boxer balance. What should I repair?",
        "think_repair": ["Keep the boxer engine layout", "Use slider-crank closure for each cylinder", "Move each conrod between crank pin and piston center", "Track opposed piston balance", "Print piston positions, sum_x, span, and conrod angles"],
        "repair_answer": "Targeted repair:\n- Compute each rod and piston pose from slider-crank closure: `height=r*sin(phi1)`, `phi2=asin(height/L)`, and `piston_distance=r*cos(phi1)+L*cos(phi2)`.\n- Use phases `[0, pi, pi, 0]` for the crank throws and opposed piston axes.\n- Add visible crank throws, conrod end spheres, piston cylinders, and a transparent housing.\n- In `--no-vis`, print four piston x positions, `sum_x`, mean, span, max balance error, conrod angles, and object counts.",
        "code_note": "This is a kinematic engine animation; the useful check is whether the opposed piston pairs satisfy the slider-crank equations and balance summary.",
    }


def main() -> int:
    configs = [drivetrain_config(), mecanum_config(), gear_config(), piston_engine_config()]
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
