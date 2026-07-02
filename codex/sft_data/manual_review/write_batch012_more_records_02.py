#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000229",
    "pychrono_manual_gold_v2_000230",
    "pychrono_manual_gold_v2_000231",
    "pychrono_manual_gold_v2_000232",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def tsda_config() -> dict:
    diagnostics = ["rest", "k", "c", "max_length_error", "max_force", "max_body_gap", "body_positions", "spring_lengths", "spring_forces", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/spring.py",
        "source_group": "mbs",
        "domain": "dual_tsda_spring_pair",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeBox", "ChVisualShapeSphere"],
        "constants": {"REST_LENGTH": 1.5, "SPRING_COEF": 50.0, "DAMPING_COEF": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "side-by-side TSDA spring-damper pair",
        "mechanism_summary": "Two visible boxes hang from fixed anchor markers through identical translational spring-dampers rendered with coil `ChVisualShapeSpring` visuals; the run compares length, rate, and force symmetry.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with spring lengths, rates, forces, expected linear force, symmetry gap, maxima, constants, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two anchor spheres at x=-1 and x=1"},
            {"name": "red_body", "api": "ChBody", "mass": 1.0, "initial_position": [-1, -3, 0], "visual": "red box"},
            {"name": "blue_body", "api": "ChBody", "mass": 1.0, "initial_position": [1, -3, 0], "visual": "blue box"},
        ],
        "links": [
            {"api": "ChLinkTSDA", "between": ["red_body", "ground"], "rest_length": 1.5, "k": 50.0, "c": 1.0, "visual": "ChVisualShapeSpring coil"},
            {"api": "ChLinkTSDA", "between": ["blue_body", "ground"], "rest_length": 1.5, "k": 50.0, "c": 1.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "equations": ["F=-k*(length-L0)-c*length_rate", "max_body_gap=|y_red-y_blue|", "max_length_error=max(|length-L0|)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000229",
        "name": "dual TSDA spring pair",
        "metadata": metadata,
        "graph": graph,
        "code_file": "dual_tsda_spring_pair_curated.py",
        "weak_prompt": "Can you make a PyChrono spring-damper demo with two boxes hanging from anchors, both springs shown as coils, and a no-vis comparison of spring lengths and forces?",
        "precise_prompt": "Write a PyChrono zero-gravity TSDA comparison with two 1 kg box bodies at `(-1,-3,0)` and `(1,-3,0)`, fixed anchor markers at `(-1,0,0)` and `(1,0,0)`, two `ChLinkTSDA` connectors with rest length 1.5, spring coefficient 50, damping 1, each rendered with `ChVisualShapeSpring(0.05,80,15)`, dt=0.001, and no-vis diagnostics for rest length, k, c, max length error, max force, body symmetry gap, each body position/velocity, each spring length/rate/force, expected linear force, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for two visible coil spring-dampers pulling boxes toward fixed anchors.",
        "nl2api_precise_user": "Give me the graph for two identical `ChLinkTSDA` springs with L0=1.5, k=50, c=1, box bodies at y=-3, and coil spring visuals.",
        "think_api2nl_weak": ["Read the graph as a two-spring TSDA comparison", "Mention two boxes, two anchors, and coil spring visuals", "Ask for force and length diagnostics", "Use F=-k(x-L0)-c*v as the validation law", "Require no-vis symmetry checks"],
        "think_api2nl_precise": ["Preserve rest length, stiffness, damping, anchor points, body positions, mass, and step", "Map both connectors to ChLinkTSDA", "Map spring visualization to ChVisualShapeSpring coils", "Map expected force to the linear spring-damper law", "Require max_force and max_body_gap"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground anchors and two dynamic boxes", "Connect each box to an anchor with ChLinkTSDA", "Render both springs as coils", "Validate lengths, rates, forces, and symmetry"],
        "think_nl2api_precise": ["Map L0=1.5, k=50, c=1", "Map anchors to local ground points at x=-1 and x=1", "Map bodies to red and blue ChBody boxes", "Map F=-k*(length-L0)-c*rate", "Expose max_length_error and max_force"],
        "think_code_weak": ["Build the ground, anchors, and two bodies", "Add two TSDA links with identical coefficients", "Attach ChVisualShapeSpring to each link", "Advance the zero-gravity oscillator", "Compute expected spring forces", "Print length, force, and symmetry diagnostics"],
        "think_code_precise": ["Use exact body positions, rest length, k, c, mass, and dt", "Render springs as coil springs, not rods", "Compute expected force from length and rate", "Track max length error, max force, and body gap", "Print both body states and both spring states", "Keep argparse --no-vis runnable"],
        "repair_user": "My spring demo uses two straight line visuals, so it is hard to tell they are spring-dampers, and it does not print force consistency. What should I repair?",
        "think_repair": ["Keep the two body-anchor TSDA setup", "Attach ChVisualShapeSpring to each ChLinkTSDA", "Set rest length, stiffness, and damping explicitly", "Compute F=-k*(length-L0)-c*rate", "Print length, rate, force, and body symmetry"],
        "repair_answer": "Targeted repair:\n- Use real `ChLinkTSDA` connectors and attach `ChVisualShapeSpring` to each link.\n- Set `SetRestLength(1.5)`, `SetSpringCoefficient(50)`, and `SetDampingCoefficient(1)` explicitly.\n- In `--no-vis`, print each spring length, extension rate, Chrono force, expected `F=-k*(length-L0)-c*rate`, and a symmetry gap between the two bodies.",
        "code_note": "The important training signal is that translational springs should be modeled with TSDA links and rendered as coils.",
    }


def friction_config() -> dict:
    diagnostics = ["rolling0_x", "rolling9_x", "rolling_speeds", "rolling_friction", "spin_rates", "spinning_friction", "contacts", "max_contacts", "max_rolling_speed", "max_spin_rate", "spheres", "radius", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/friction.py",
        "source_group": "mbs",
        "domain": "rolling_spinning_friction_rows",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChContactMaterialNSC", "ChCollisionShapeBox", "ChVisualShapeBox"],
        "constants": {"ROW_COUNT": 10, "RADIUS": 0.5, "INITIAL_ANGSPEED": 10.0, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "rolling and spinning friction sphere rows",
        "mechanism_summary": "Ten rolling spheres and ten in-place spinning spheres use increasing NSC rolling or spinning friction coefficients inside a contact bin with floor and walls.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with sample rolling positions/speeds, spin rates, friction coefficients, contact counts, maxima, sphere count, radius, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "gravity": [0, -9.81, 0], "solver": "APGD"},
        "material": {"api": "ChContactMaterialNSC", "base_friction": 0.4, "rolling_range": [0.0, 0.045], "spinning_range": [0.0, 0.018]},
        "bodies": [
            {"name": "bin", "api": "ChBody", "fixed": True, "collision_shapes": "floor plus four walls"},
            {"name": "rolling_spheres", "api": "ChBodyEasySphere", "count": 10, "radius": 0.5, "initial_velocity": [5, 0, 0], "initial_omega": [0, 0, -10]},
            {"name": "spinning_spheres", "api": "ChBodyEasySphere", "count": 10, "radius": 0.5, "initial_omega": [0, 20, 0]},
        ],
        "equations": ["rolling_friction_i=(i/10)*0.05", "spinning_friction_i=(i/10)*0.02", "v0=omega0*R"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000230",
        "name": "rolling and spinning friction rows",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rolling_spinning_friction_rows_curated.py",
        "weak_prompt": "Can you build a PyChrono contact demo that shows rolling friction and spinning friction side by side with rows of spheres and prints contact/speed diagnostics?",
        "precise_prompt": "Write a PyChrono NSC Bullet contact friction demo with a floor-and-wall bin, ten rolling spheres of radius 0.5 and density 1000 starting at x=-7 with `omega_z=-10` and x velocity 5, rolling friction coefficients `(i/10)*0.05`, ten separate spinning spheres with `omega_y=20` and spinning friction coefficients `(i/10)*0.02`, base friction 0.4, APGD solver, dt=0.005, and no-vis diagnostics for sample rolling x positions, sample rolling speeds, rolling friction endpoints, sample spin rates, spinning friction endpoints, current/max contacts, max rolling speed, max spin rate, sphere count, radius, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for comparing rolling and spinning friction on contact spheres.",
        "nl2api_precise_user": "Give me the graph for ten rolling NSC spheres with rolling friction 0 to 0.045 and ten spinning spheres with spinning friction 0 to 0.018.",
        "think_api2nl_weak": ["Read the graph as a friction-coefficient comparison", "Mention rolling row, spinning row, and contact bin", "Ask for contacts and sample speed/rate diagnostics", "Keep rolling and spinning friction separated", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve radius, density, row count, initial velocities, friction ranges, solver, and step", "Map material setters SetRollingFriction and SetSpinningFriction", "Map the bin to collision boxes", "Map sample diagnostics to first and last spheres", "Require contact counts and maxima"],
        "think_nl2api_weak": ["Use ChSystemNSC with Bullet collision", "Create a contact bin", "Create rolling spheres with increasing rolling friction", "Create spinning spheres with increasing spinning friction", "Validate sample speeds, spin rates, and contacts"],
        "think_nl2api_precise": ["Map rolling_i=(i/10)*0.05", "Map spinning_i=(i/10)*0.02", "Map rolling initial speed v=omega*R=5", "Map APGD solver and dt=0.005", "Expose max_contacts and max_spin_rate"],
        "think_code_weak": ["Build the NSC contact bin", "Create rolling friction materials per sphere", "Create spinning friction materials per sphere", "Assign initial linear and angular velocities", "Advance contact dynamics", "Print sample friction diagnostics"],
        "think_code_precise": ["Use exact row count, radius, density, velocities, friction ranges, and step", "Use ChContactMaterialNSC.SetRollingFriction and SetSpinningFriction", "Add floor and wall collision shapes", "Track contact count and max speeds", "Print first/last row metrics", "Keep argparse --no-vis runnable"],
        "repair_user": "My friction demo sets ordinary Coulomb friction but does not isolate rolling friction from spinning friction. What should I repair?",
        "think_repair": ["Keep the sphere-bin contact scene", "Create separate materials for rolling and spinning rows", "Set rolling friction only on rolling spheres", "Set spinning friction only on spinning spheres", "Print sample speeds, spin rates, and contact counts"],
        "repair_answer": "Targeted repair:\n- Give each rolling-row sphere its own `ChContactMaterialNSC` and call `SetRollingFriction((i/10)*0.05)`.\n- Give each spinning-row sphere its own material and call `SetSpinningFriction((i/10)*0.02)`.\n- Preserve base friction on all sphere materials and put them in a collision-enabled bin.\n- In `--no-vis`, print first/last rolling speeds, first/last spin rates, friction coefficients, contacts, and maxima.",
        "code_note": "The record separates rolling resistance from drilling/spinning friction, instead of treating all contact friction as one scalar.",
    }


def imposed_motion_config() -> dict:
    diagnostics = ["imposed_links", "max_radius", "max_speed", "setpoint", "body_positions", "body_speeds", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/imposed_motion.py",
        "source_group": "mbs",
        "domain": "imposed_motion_function_gallery",
        "api_tags": ["ChSystemNSC", "ChLinkMotionImposed", "ChFunctionPositionXYZFunctions", "ChFunctionRotationAxis", "ChFunctionPositionLine", "ChLineBSpline", "ChFunctionPositionSetpoint", "ChFunctionRotationABCFunctions"],
        "constants": {"STEP": 0.001, "SETPOINT_RADIUS": 0.2, "SETPOINT_OMEGA": 12.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "imposed motion function gallery",
        "mechanism_summary": "Four bodies are driven by `ChLinkMotionImposed` using XYZ sine plus axis rotation, closed B-spline position, streamed position setpoints, and ABC Cardan angle rotation functions.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with four imposed link count, body positions/speeds, setpoint law, max radius, max speed, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC"},
        "bodies": [{"name": "reference_floor", "api": "ChBodyEasyBox", "fixed": True}, {"name": "moved_bodies", "api": "ChBodyEasyBox", "count": 4}],
        "links": [
            {"api": "ChLinkMotionImposed", "position": "ChFunctionPositionXYZFunctions with sine y/z", "rotation": "ChFunctionRotationAxis with sine angle"},
            {"api": "ChLinkMotionImposed", "position": "ChFunctionPositionLine over closed ChLineBSpline"},
            {"api": "ChLinkMotionImposed", "position": "ChFunctionPositionSetpoint updated to 0.2*[cos(12t),sin(12t),0]"},
            {"api": "ChLinkMotionImposed", "rotation": "ChFunctionRotationABCFunctions in Cardan XYZ"},
        ],
        "equations": ["p_set=(0.2*cos(12*t),0.2*sin(12*t),0)", "axis_angle=pi*sin(2*pi*0.15*t)", "ABC=(0.3*sin(2*pi*2*t),0.2*t,0)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000231",
        "name": "imposed motion gallery",
        "metadata": metadata,
        "graph": graph,
        "code_file": "imposed_motion_gallery_curated.py",
        "weak_prompt": "Can you make a PyChrono demo that compares several ways to impose body motion, with a headless summary of where the driven bodies are?",
        "precise_prompt": "Write a PyChrono imposed-motion gallery with a fixed floor and four visible boxes driven by `ChLinkMotionImposed`: one using `ChFunctionPositionXYZFunctions` with sine y/z functions and `ChFunctionRotationAxis` about normalized `(1,1,1)`, one using `ChFunctionPositionLine` on a closed cubic `ChLineBSpline`, one using `ChFunctionPositionSetpoint` updated as `(0.2*cos(12t),0.2*sin(12t),0)`, and one using `ChFunctionRotationABCFunctions` with Cardan XYZ angles A=`0.3*sin(2*pi*2*t)` and B=`0.2*t`; include the spline path visual, dt=0.001, and no-vis diagnostics for imposed link count, max radius, max speed, setpoint law, each body position/speed, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for several `ChLinkMotionImposed` position and rotation function examples.",
        "nl2api_precise_user": "Give me the graph for four imposed-motion bodies: XYZ sine plus axis rotation, B-spline position, streamed circular setpoint, and ABC Cardan rotation.",
        "think_api2nl_weak": ["Read the graph as an imposed-motion function gallery", "Mention four different ChLinkMotionImposed use cases", "Ask for body position and speed diagnostics", "Keep setpoint and spline visuals explicit", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve the sine XYZ, axis rotation, spline, setpoint, ABC functions, and step", "Map every driven body to ChLinkMotionImposed", "Map spline path to ChLineBSpline plus ChVisualShapeLine", "Map setpoint p=(0.2*cos(12t),0.2*sin(12t),0)", "Require max_radius and max_speed"],
        "think_nl2api_weak": ["Use a fixed reference floor", "Create four visible driven bodies", "Attach one ChLinkMotionImposed per body", "Assign different position/rotation function families", "Validate body poses and link count"],
        "think_nl2api_precise": ["Map ChFunctionPositionXYZFunctions for sine y/z", "Map ChFunctionRotationAxis around normalized (1,1,1)", "Map ChFunctionPositionLine over a closed spline", "Map ChFunctionPositionSetpoint update each step", "Map ChFunctionRotationABCFunctions in Cardan XYZ"],
        "think_code_weak": ["Build the reference floor and four bodies", "Configure four imposed-motion links", "Update the streamed setpoint every step", "Draw the spline path", "Track body radius and speed maxima", "Print headless pose diagnostics"],
        "think_code_precise": ["Use exact function families and setpoint law", "Create a closed cubic B-spline path", "Use ChFunctionRamp as the spline space function", "Update ChFunctionPositionSetpoint with time", "Track max_radius and max_speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My imposed-motion script only moves one body and does not show which motion function is being tested. How should I repair it?",
        "think_repair": ["Keep ChLinkMotionImposed as the central API", "Create separate bodies for different function families", "Add XYZ sine, spline, setpoint, and ABC rotation examples", "Draw the spline curve", "Print body positions, speeds, and link count"],
        "repair_answer": "Targeted repair:\n- Use one `ChLinkMotionImposed` per driven body, not one reused link.\n- Add distinct function families: `ChFunctionPositionXYZFunctions`, `ChFunctionRotationAxis`, `ChFunctionPositionLine`, `ChFunctionPositionSetpoint`, and `ChFunctionRotationABCFunctions`.\n- Draw the B-spline path with `ChVisualShapeLine`.\n- In `--no-vis`, update the setpoint each step and print body positions/speeds, max radius, max speed, and object counts.",
        "code_note": "The record teaches how different Chrono motion-function APIs attach to `ChLinkMotionImposed`.",
    }


def bushing_config() -> dict:
    diagnostics = ["cylinder", "weight", "current_distance", "rest_distance", "max_distance_error", "max_cylinder_disp", "max_weight_speed", "kt", "ct", "kr", "cr", "weight_mass", "bodies", "links"]
    metadata = {
        "source_file": "mbs/misc/link_bushing.py",
        "source_group": "mbs",
        "domain": "bushing_with_hanging_weight",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkDistance", "ChLinkBushing", "ChMatrix66d", "ChVisualShapeSegment"],
        "constants": {"TRANSLATIONAL_STIFFNESS": 50000.0, "TRANSLATIONAL_DAMPING": 1000.0, "ROTATIONAL_STIFFNESS": 3000.0, "ROTATIONAL_DAMPING": 20.0, "WEIGHT_MASS": 50.0, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "bushing-supported cylinder with hanging weight",
        "mechanism_summary": "A fixed cube supports a cylinder through a 6D `ChLinkBushing`; a 50 kg green weight hangs from the cylinder through a distance link with a mutable visual segment.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with cylinder and weight poses, distance-link error, bushing displacement metrics, stiffness/damping matrices, mass, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "cube", "api": "ChBodyEasyBox", "fixed": True, "visual": "black support cube"},
            {"name": "cylinder", "api": "ChBodyEasyCylinder", "radius": 0.2, "length": 1.0, "visual": "blue supported cylinder"},
            {"name": "weight", "api": "ChBodyEasyBox", "mass": 50.0, "initial_position": [0, -1, 0.5], "visual": "green hanging box"},
        ],
        "links": [
            {"api": "ChLinkDistance", "between": ["weight", "cylinder"], "points": [[0, 0, 0], [0, 0, 0.5]], "visual": "mutable green segment"},
            {"api": "ChLinkBushing", "between": ["cube", "cylinder"], "frame": [0, 0.5, 0], "Kdiag": [50000, 50000, 50000, 3000, 3000, 3000], "Rdiag": [1000, 1000, 1000, 20, 20, 20]},
        ],
        "equations": ["distance_error=GetCurrentDistance()-rest_distance", "bushing displacement proxy=|cylinder position|", "max_weight_speed=max(|v_weight|)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000232",
        "name": "bushing hanging weight",
        "metadata": metadata,
        "graph": graph,
        "code_file": "bushing_hanging_weight_curated.py",
        "weak_prompt": "Can you make a PyChrono demo of a cylinder held by a bushing while a heavy weight hangs from it, with a visible distance link and no-vis bushing diagnostics?",
        "precise_prompt": "Write a PyChrono bushing demo with gravity `[0,-9.81,0]`, a fixed black cube support, a blue cylinder of radius 0.2 and length 1.0 connected to the cube by `ChLinkBushing` at frame `(0,0.5,0)`, diagonal stiffness matrix `[50000,50000,50000,3000,3000,3000]`, diagonal damping `[1000,1000,1000,20,20,20]`, a 50 kg green box weight initially at `(0,-1,0.5)`, a `ChLinkDistance` from the weight to the cylinder point `(0,0,0.5)`, a mutable green segment visual for that link, dt=0.005, and no-vis diagnostics for cylinder pose, weight pose, current/rest distance, max distance error, max cylinder displacement, max weight speed, stiffness/damping constants, weight mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a bushing-supported cylinder loaded by a hanging weight.",
        "nl2api_precise_user": "Give me the graph for a `ChLinkBushing` with 6x6 diagonal stiffness/damping plus a 50 kg weight attached by `ChLinkDistance`.",
        "think_api2nl_weak": ["Read the graph as a compliant bushing support with a hanging load", "Mention cube, cylinder, weight, bushing, and distance link", "Ask for visible link segment and bushing diagnostics", "Keep 6D stiffness/damping matrices explicit", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve bushing frame, K/R diagonal values, weight mass, link endpoints, gravity, and step", "Map K and R to ChMatrix66d", "Map the hanging connector to ChLinkDistance", "Map the line visual to a mutable segment", "Require distance error and cylinder displacement metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create fixed support, compliant cylinder, and hanging weight", "Add ChLinkBushing between support and cylinder", "Add ChLinkDistance between weight and cylinder", "Validate distance and bushing displacement"],
        "think_nl2api_precise": ["Map translational stiffness/damping into first three diagonal matrix entries", "Map rotational stiffness/damping into last three diagonal entries", "Map distance link endpoints", "Map weight mass=50", "Expose max_distance_error and max_cylinder_disp"],
        "think_code_weak": ["Build the cube, cylinder, and weight bodies", "Fill ChMatrix66d stiffness and damping diagonals", "Initialize the ChLinkBushing at the support frame", "Initialize the ChLinkDistance load connector", "Update a mutable line visual", "Print headless distance and displacement diagnostics"],
        "think_code_precise": ["Use exact masses, geometry, K/R matrix values, gravity, and dt", "Create ChMatrix66d diagonals for translation and rotation", "Use ChLinkBushing for the compliant support", "Use ChLinkDistance for the hanging weight connector", "Track distance error, cylinder displacement, and weight speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My bushing demo has the cube, cylinder, and weight, but the connector line is stale and I cannot tell whether the distance link or bushing is behaving. What should I repair?",
        "think_repair": ["Keep the bushing-supported cylinder and hanging weight", "Fill 6x6 stiffness and damping matrices explicitly", "Add a ChLinkDistance load connector", "Update the visual segment every step", "Print distance error and bushing displacement diagnostics"],
        "repair_answer": "Targeted repair:\n- Build `ChMatrix66d` stiffness and damping matrices with translational entries in rows 0-2 and rotational entries in rows 3-5.\n- Initialize `ChLinkBushing(cube, cylinder, frame, K, R)` at `(0,0.5,0)`.\n- Add a `ChLinkDistance` from the 50 kg weight to the cylinder end point and update a mutable line segment from `GetEndPoint1Abs()` to `GetEndPoint2Abs()`.\n- In `--no-vis`, print current/rest distance, max distance error, cylinder displacement, weight speed, K/R constants, and object counts.",
        "code_note": "The record ties bushing matrix setup to load-path diagnostics through the hanging distance link.",
    }


def main() -> int:
    configs = [tsda_config(), friction_config(), imposed_motion_config(), bushing_config()]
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
