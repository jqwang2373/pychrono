#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_011_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000213",
    "pychrono_manual_gold_v2_000214",
    "pychrono_manual_gold_v2_000215",
    "pychrono_manual_gold_v2_000216",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def lugre_config() -> dict:
    diagnostics = ["x", "v", "z", "z_dt", "drive", "spring_force", "friction", "g_value", "max_abs_friction", "max_abs_spring", "max_abs_z", "ref25_error", "sigma0", "sigma1", "sigma2", "fc", "fs", "vs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/lugre_friction_ode1.py",
        "source_group": "ports",
        "domain": "lugre_friction_ode1_spring_mass",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment"],
        "constants": {"MASS": 1.0, "SPRING_K": 2.0, "SIGMA0": 100000.0, "SIGMA1": 316.2277660168, "SIGMA2": 0.4, "FC": 1.0, "FS": 1.5, "VS": 0.001, "DRIVE_SPEED": 0.1, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "LuGre ODE1 friction spring-mass",
        "mechanism_summary": "A moving drive point pulls a visible mass through a coil spring while the LuGre bristle state z is integrated with RK4 and visual arrows show spring and friction forces.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with LuGre coordinates, drive, force balance, Stribeck g(v), maxima, parameters, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visual PyChrono scene driven by an RK4 LuGre ODE1 update"},
        "bodies": [
            {"name": "drive_point", "api": "ChBodyEasySphere", "fixed": True, "motion": "x_d=DRIVE_SPEED*t", "visual": "green drive marker"},
            {"name": "sliding_mass", "api": "ChBodyEasySphere", "mass": 1.0, "fixed": True, "motion": "x from integrated state", "visual": "blue mass marker"},
            {"name": "rail_ground", "api": "ChBody", "fixed": True, "visual": "rail and start/reference markers"},
        ],
        "links": [{"api": "ChLinkTSDA", "between": ["sliding_mass", "drive_point"], "role": "zero-force coil visual for the pulling spring", "visual": "ChVisualShapeSpring"}],
        "equations": ["g(v)=(Fc+(Fs-Fc)*exp(-(v/Vs)^2))/sigma0", "z_dot=v-z*abs(v)/g(v)", "F_f=sigma0*z+sigma1*z_dot+sigma2*v", "m*x_ddot=k*(drive-x)-F_f"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000213",
        "name": "LuGre ODE1 friction spring-mass",
        "metadata": metadata,
        "graph": graph,
        "code_file": "lugre_friction_ode1_curated.py",
        "weak_prompt": "Can you make a PyChrono LuGre friction demo where a moving support pulls a mass through a visible spring, and the no-vis run prints the bristle state and force balance?",
        "precise_prompt": "Write a PyChrono LuGre ODE1 spring-mass visualization with zero gravity, mass 1.0, spring stiffness 2.0, drive x_d=0.1*t, sigma0=1e5, sigma1=sqrt(1e5), sigma2=0.4, Coulomb friction Fc=1.0, static friction Fs=1.5, Stribeck velocity Vs=0.001, RK4 step 1e-4, a visible drive marker, sliding mass marker, coil spring, spring/friction force arrows, and no-vis diagnostics for x, v, z, z_dot, drive, spring force, friction force, g(v), max friction, max spring force, max |z|, 25 s reference error when applicable, constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a LuGre friction mass pulled by a moving spring support.",
        "nl2api_precise_user": "Give me the graph for a LuGre ODE1 benchmark with sigma0=1e5, sigma2=0.4, Fc=1, Fs=1.5, Vs=0.001, drive speed 0.1, and a visible zero-force TSDA spring.",
        "think_api2nl_weak": ["Read the graph as a LuGre bristle-friction ODE coupled to PyChrono visuals", "Mention the moving drive point, mass, and coil spring", "Include the bristle state z and force balance", "Ask for friction and spring force diagnostics", "Keep the no-vis RK4 run"],
        "think_api2nl_precise": ["Preserve the LuGre constants, drive speed, spring stiffness, and step", "Map markers to ChBodyEasySphere bodies", "Map the visible spring to ChLinkTSDA plus ChVisualShapeSpring", "Use z_dot=v-z*abs(v)/g(v) and F_f=sigma0*z+sigma1*z_dot+sigma2*v", "Require maxima and parameter echo diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create a fixed moving drive marker and fixed displayed mass marker", "Integrate the three ODE1 coordinates with RK4", "Render the drive spring as a coil TSDA", "Validate x, v, z, spring force, friction, and maxima"],
        "think_nl2api_precise": ["Map g(v) from the Stribeck friction law", "Map x_dot=v and m*v_dot=k*(drive-x)-F_f", "Map drive=0.1*t", "Map arrows to mutable ChVisualShapeSegment visuals", "Expose g_value, z_dot, and ref25_error"],
        "think_code_weak": ["Build the PyChrono visual rail scene", "Integrate the LuGre ODE1 state with RK4", "Move the drive and mass markers from the state", "Render the pulling spring as a coil", "Draw spring/friction force arrows", "Track force and bristle maxima", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact LuGre constants, spring stiffness, drive speed, and step", "Compute g(v), z_dot, friction, and spring force", "Advance x, v, z with RK4", "Update fixed visual bodies from the integrated state", "Track max_abs_friction, max_abs_spring, and max_abs_z", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My LuGre example plots x and v, but the PyChrono scene does not show what the spring and friction forces are doing. What should I repair?",
        "think_repair": ["Keep the LuGre ODE1 equations", "Add a visible drive marker, mass marker, and coil spring", "Compute g(v), z_dot, spring force, and friction", "Use force arrows for spring and friction directions", "Print bristle state and force maxima in no-vis"],
        "repair_answer": "Targeted repair:\n- Keep the LuGre equations explicit: `g(v)`, `z_dot`, and `F_f=sigma0*z+sigma1*z_dot+sigma2*v`.\n- Add a moving drive marker and displayed mass marker, connected by a zero-force `ChLinkTSDA` with `ChVisualShapeSpring`.\n- Add mutable segment arrows for spring force and friction force.\n- In `--no-vis`, print x, v, z, z_dot, drive, spring force, friction, `g(v)`, max force magnitudes, max |z|, constants, and object counts.",
        "code_note": "This record teaches how to pair a custom friction ODE with readable PyChrono visuals and force-balance validation.",
    }


def ball_bearing_config() -> dict:
    diagnostics = ["shaft_angle", "cage_angle", "shaft_wz", "ball_spin", "sample_ball", "sample_speed", "max_sample_speed", "load_z", "torque_x", "bearings", "balls_per_bearing", "total_balls", "outer_radius", "inner_radius", "cage_radius", "ball_radius", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/ball_bearing_model.py",
        "source_group": "ports",
        "domain": "visual_two_ball_bearing_shaft",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSphere"],
        "constants": {"OUTSIDE_DIAMETER": 0.08, "BORE_DIAMETER": 0.05, "WIDTH": 0.016, "N_BALLS": 14, "RADIUS_CAGE": 0.0325, "RADIUS_BALL": 0.004365, "OMEGA_SHAFT": 12.5663706144, "CAGE_SPEED_RATIO": 0.42, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "visual two-ball-bearing shaft",
        "mechanism_summary": "Two fixed outer rings support a spinning shaft with inner rings, cages, and 28 individual visible ball bodies whose orbit and spin are updated from bearing kinematics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with shaft/cage angles, sample ball position and speed, load/torque schedules, bearing counts, radii, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "role": "visual bearing kinematics"},
        "bodies": [
            {"name": "shaft_inner_rings", "api": "ChBodyEasyCylinder", "radius": 0.025, "length": 0.12, "fixed": True, "angular_speed_z": "2*pi*2"},
            {"name": "outer_rings", "api": "ChBody", "count": 2, "fixed": True, "visual": "beaded outer ring tracks"},
            {"name": "cages", "api": "ChBody", "count": 2, "fixed": True, "angular_speed_z": "0.42*shaft_wz"},
            {"name": "balls", "api": "ChBodyEasySphere", "count": 28, "radius": 0.004365, "fixed": True, "visual": "individual balls with spin patch"},
        ],
        "equations": ["shaft_angle=omega*t", "cage_angle=0.42*shaft_angle", "ball_spin=-omega*shaft_radius/ball_radius", "ball_i=(R_c*cos(cage_angle+2*pi*i/N), R_c*sin(...), z_offset)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000214",
        "name": "visual two-ball-bearing shaft",
        "metadata": metadata,
        "graph": graph,
        "code_file": "visual_ball_bearing_curated.py",
        "weak_prompt": "Can you make a PyChrono visual demo of a shaft supported by two ball bearings, with separate balls, cages, ring geometry, and headless kinematic diagnostics?",
        "precise_prompt": "Write a PyChrono visual two-ball-bearing shaft demo with outside diameter 0.080, bore diameter 0.050, bearing width 0.016, two bearing stations at +/-0.3*shaft_length, 14 balls per bearing, cage radius 0.0325, ball radius 0.00873/2, shaft radius 0.025, shaft length 0.120, shaft speed 2*pi*2 rad/s, cage speed ratio 0.42, beaded inner/outer ring visuals, individual `ChBodyEasySphere` balls with spin patches, dt=0.001, and no-vis diagnostics for shaft angle, cage angle, shaft angular speed, ball spin, sample ball position and speed, max sample speed, scheduled load_z, scheduled torque_x, bearing count, balls per bearing, total balls, radii, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual two-bearing shaft with individual ball elements.",
        "nl2api_precise_user": "Give me the graph for two visual ball bearings with 14 balls each, cage ratio 0.42, shaft speed 4*pi rad/s, and sample ball diagnostics.",
        "think_api2nl_weak": ["Read the graph as explicit bearing kinematics", "Mention two outer rings, cages, shaft, and separate balls", "Ask for sample ball and speed diagnostics", "Include scheduled load and torque scalars", "Keep no-vis validation"],
        "think_api2nl_precise": ["Preserve diameters, width, ball count, radii, speed, cage ratio, and step", "Map shaft and inner rings to ChBodyEasyCylinder plus bead visuals", "Map balls to individual ChBodyEasySphere bodies", "Use ball_spin=-omega*shaft_radius/ball_radius", "Require counts and radii in the diagnostic line"],
        "think_nl2api_weak": ["Use ChSystemNSC for a visual kinematic bearing scene", "Create shaft, two outer rings, two cages, and ball bodies", "Update shaft, cage, and ball poses from time", "Add spin patches so ball rotation is readable", "Validate sample position, speed, counts, and radii"],
        "think_nl2api_precise": ["Map two bearing offsets to +/-0.3*shaft_length", "Map cage_angle=0.42*shaft_angle", "Map each ball angle by 2*pi*i/N", "Map load_z and torque_x as schedule diagnostics", "Expose max_sample_speed"],
        "think_code_weak": ["Build the visual bearing assembly", "Add beaded outer rings and inner ring visuals", "Create cages and individual ball bodies", "Update shaft/cage/ball kinematics every step", "Track sample ball speed", "Print no-vis kinematic and count diagnostics"],
        "think_code_precise": ["Use exact bearing diameters, ball count, radii, speed, cage ratio, and dt", "Compute shaft_angle, cage_angle, and ball_spin", "Set every ball position and angular velocity", "Track sample speed across the run", "Report load_z and torque_x schedules", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My ball-bearing visualization only rotates the shaft; the balls are static beads, so it does not teach the bearing motion. How should I repair it?",
        "think_repair": ["Keep the two-bearing shaft geometry", "Represent balls as individual ChBodyEasySphere objects", "Update cage angle and each ball position over time", "Compute ball spin from shaft radius and ball radius", "Print sample ball position, speed, counts, and radii"],
        "repair_answer": "Targeted repair:\n- Keep fixed outer rings and a rotating shaft/inner-ring body.\n- Make each ball its own `ChBodyEasySphere`, not just a static visual bead.\n- Update `cage_angle=CAGE_SPEED_RATIO*shaft_angle`, each ball orbit angle, and `ball_spin=-omega*shaft_radius/ball_radius` every step.\n- Add a small visual patch to each ball so spin is readable.\n- In `--no-vis`, print shaft angle, cage angle, sample ball position/speed, load and torque schedules, counts, radii, and object counts.",
        "code_note": "The record focuses on explicit bearing kinematics and visible rolling elements rather than hiding the mechanism inside a helper.",
    }


def roller_bearing_config() -> dict:
    diagnostics = ["inner_angle", "cage_angle", "inner_wz", "roller_spin", "sample_roller", "sample_speed", "max_sample_speed", "radial_error", "rollers", "outer_radius", "inner_radius", "cage_radius", "roller_radius", "cage_speed_ratio", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/roller_bearing_model.py",
        "source_group": "ports",
        "domain": "visual_roller_bearing_kinematics",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeSphere", "ChVisualShapeBox"],
        "constants": {"WIDTH": 0.12, "ROLLER_RADIUS": 0.10, "OUTER_RADIUS": 0.60, "INNER_RADIUS": 0.40, "N_ROLLERS": 8, "OMEGA_INNER": 12.5663706144, "CAGE_RADIUS": 0.50, "CAGE_SPEED_RATIO": 0.4, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "visual roller bearing kinematics",
        "mechanism_summary": "A fixed beaded outer race, rotating inner race, cage, and eight visible cylindrical rollers are updated from annular bearing kinematics with radial-error checks.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with inner/cage angles, roller spin, sample roller state, radial error, radii, ratio, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -10, 0], "role": "visual roller bearing kinematics"},
        "bodies": [
            {"name": "outer_race", "api": "ChBody", "fixed": True, "visual": "beaded annular outer race"},
            {"name": "inner_race", "api": "ChBodyEasyCylinder", "radius": 0.40, "width": 0.24, "fixed": True, "angular_speed_z": "2*pi*2"},
            {"name": "cage", "api": "ChBody", "fixed": True, "radius": 0.50, "angular_speed_z": "0.4*inner_wz"},
            {"name": "rollers", "api": "ChBodyEasyCylinder", "count": 8, "radius": 0.10, "width": 0.12, "visual": "orange rollers with black spokes"},
        ],
        "equations": ["cage_radius=outer_radius-roller_radius", "cage_speed_ratio=inner_radius/(inner_radius+outer_radius)", "roller_spin=-omega_inner*inner_radius/roller_radius", "radial_error=sqrt(x^2+y^2)-cage_radius"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000215",
        "name": "visual roller bearing kinematics",
        "metadata": metadata,
        "graph": graph,
        "code_file": "visual_roller_bearing_curated.py",
        "weak_prompt": "Can you build a PyChrono roller bearing visualization with a fixed outer race, spinning inner race, moving cage, individual rollers, and a no-vis radial-error check?",
        "precise_prompt": "Write a PyChrono visual roller-bearing kinematics demo with width 0.12, roller radius 0.10, outer radius 0.60, inner radius 0.40, eight `ChBodyEasyCylinder` rollers, inner race speed 2*pi*2 rad/s, cage radius outer_radius-roller_radius=0.50, cage speed ratio inner_radius/(inner_radius+outer_radius)=0.4, beaded outer race, orange rollers with black spokes, dt=0.001, and no-vis diagnostics for inner angle, cage angle, inner angular speed, roller spin, sample roller position, sample speed, max sample speed, radial error, roller count, radii, cage speed ratio, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a visual roller bearing with individually moving rollers.",
        "nl2api_precise_user": "Give me the graph for an eight-roller annular bearing with inner radius 0.4, outer radius 0.6, roller radius 0.1, and cage ratio 0.4.",
        "think_api2nl_weak": ["Read the graph as a roller bearing kinematic scene", "Mention fixed outer race, rotating inner race, cage, and rollers", "Ask for radial-error validation", "Keep individual roller bodies explicit", "Require no-vis sample roller diagnostics"],
        "think_api2nl_precise": ["Preserve width, radii, roller count, speed, ratio, and step", "Map inner race and rollers to ChBodyEasyCylinder", "Map ring/race visuals to beaded ChBody shapes", "Use roller_spin=-omega*inner_radius/roller_radius", "Require radial_error and sample speed"],
        "think_nl2api_weak": ["Use ChSystemNSC for visual kinematics", "Create outer race, inner race, cage, and rollers", "Update all roller positions from cage angle", "Spin rollers from inner race speed", "Validate radial error and object counts"],
        "think_nl2api_precise": ["Map cage_radius=outer_radius-roller_radius", "Map cage_speed_ratio=inner/(inner+outer)", "Map roller positions around the cage", "Map radial_error=sqrt(x^2+y^2)-cage_radius", "Expose max_sample_speed"],
        "think_code_weak": ["Build the annular bearing scene", "Add beaded outer race and rotating inner cylinder", "Create a cage and eight visible rollers", "Update cage, roller orbit, and roller spin", "Track sample speed and radial error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact radii, roller count, speed, cage ratio, and dt", "Compute inner_angle and cage_angle", "Set each roller position and angular velocity", "Compute radial_error for the sample roller", "Track max_sample_speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My roller bearing scene has the races and rollers, but the rollers do not orbit on a consistent cage radius. How should I repair it?",
        "think_repair": ["Keep the outer race, inner race, cage, and rollers", "Compute cage_radius=outer_radius-roller_radius", "Update roller positions from cage_angle+2*pi*i/N", "Compute roller spin from inner race speed", "Print radial error and sample speed"],
        "repair_answer": "Targeted repair:\n- Compute `CAGE_RADIUS=OUTER_RADIUS-ROLLER_RADIUS` and keep every roller center on that radius.\n- Update `cage_angle=CAGE_SPEED_RATIO*inner_angle` and set each roller position from `cage_angle+2*pi*i/N`.\n- Set roller spin as `-OMEGA_INNER*INNER_RADIUS/ROLLER_RADIUS` and add a spoke visual so it is readable.\n- In `--no-vis`, print sample roller position, speed, radial error, radii, cage ratio, and object counts.",
        "code_note": "The record teaches the bearing geometry by checking the cage radius, not just by drawing a ring of cylinders.",
    }


def flyball_config() -> dict:
    diagnostics = ["slider_z", "slider_range", "shaft_phase", "ball_r", "max_ball_radius", "spring_lengths", "spring_forces", "max_spring_force", "omega_z0", "beta0", "spring_k", "spring_c", "bushings", "springs", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/stiff_flyball_governor.py",
        "source_group": "ports",
        "domain": "stiff_flyball_governor_compliant_links",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChMatrix66d"],
        "constants": {"LENGTH_SHAFT": 1.0, "LENGTH_ROD": 1.0, "SLIDER_Z0": 0.5, "BETA0": 0.5235987756, "OMEGA_Z0": 1.0053096491, "SPRING_K": 4000.0, "SPRING_C": 200.0, "SPRING_L0": 0.5, "JOINT_K": 20000.0, "JOINT_D": 1000.0, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_011_partial",
        "mechanism_title": "stiff flyball governor with compliant link visuals",
        "mechanism_summary": "A spinning shaft, guided slider, two flyball rods, compliant bushing supports, and two real slider-to-rod TSDA coil springs reproduce the flyball governor layout with stable kinematic updates and spring-force diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with slider position/range, shaft phase, flyball radii, spring lengths/forces, maxima, constants, bushing/spring counts, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81], "role": "stable kinematic governor layout with compliant-link API objects"},
        "bodies": [
            {"name": "shaft", "api": "ChBodyEasyCylinder", "mass": 0.3, "length": 1.0, "angular_speed_z": 1.0053096491, "visual": "blue shaft with hinge markers"},
            {"name": "slider", "api": "ChBodyEasyBox", "mass": 3.0, "initial_z": 0.5, "visual": "gold slider with spring pins"},
            {"name": "flyball_rods", "api": "ChBody", "count": 2, "mass": "rod+flyball", "visual": "rod box plus red flyball sphere"},
            {"name": "ground_base", "api": "ChBody", "fixed": True, "visual": "governor support base"},
        ],
        "links": [
            {"api": "ChLinkBushing", "count": 4, "role": "shaft support, slider guide, and two rod hinge compliant supports"},
            {"api": "ChLinkTSDA", "count": 2, "between": ["slider", "flyball_rods"], "k": 4000.0, "c": 200.0, "rest_length": 0.5, "visual": "ChVisualShapeSpring coil"},
        ],
        "equations": ["shaft_phase=omega_z0*t", "beta=beta0+0.06*sin(2*pi*1.2*t)", "slider_z=z0+0.035*(1-cos(2*pi*1.2*t))", "F_s=k*(L-L0)", "ball_r=sqrt(x_ball^2+y_ball^2)"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000216",
        "name": "stiff flyball governor with compliant link visuals",
        "metadata": metadata,
        "graph": graph,
        "code_file": "stiff_flyball_governor_curated.py",
        "weak_prompt": "Can you make a PyChrono flyball governor demo with a spinning shaft, slider, two flyball rods, visible compliant springs, and a no-vis check for ball radius and spring force?",
        "precise_prompt": "Write a PyChrono stiff flyball governor layout with gravity [0,0,-9.81], shaft length 1.0, rod length 1.0, slider z0=0.5, hinge spacing X_AB=0.1, initial rod angle beta0=30 degrees, shaft angular speed 0.16*2*pi, shaft mass 0.3, slider mass 3.0, rod mass 0.3, flyball mass 5.0, two slider-to-rod `ChLinkTSDA` springs with k=4000, c=200, rest length 0.5, four `ChLinkBushing` compliant supports for shaft, slider guide, and rod hinges, coil spring visuals, dt=0.0005, and no-vis diagnostics for slider z/range, shaft phase, two ball radii, max ball radius, spring lengths, spring forces, max spring force, omega_z0, beta0, spring constants, bushing count, spring count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a flyball governor with visible compliant slider-to-rod springs.",
        "nl2api_precise_user": "Give me the graph for a stiff flyball governor with a 1 m shaft, 1 m rods, beta0=30 degrees, omega_z0=0.16*2*pi, four bushing supports, and two k=4000 TSDA springs.",
        "think_api2nl_weak": ["Read the graph as a flyball governor mechanism", "Mention shaft, slider, rods, flyballs, bushings, and coil springs", "Ask for ball radius and spring force diagnostics", "Keep compliant supports explicit", "Require no-vis validation"],
        "think_api2nl_precise": ["Preserve lengths, masses, beta0, omega, spring constants, and step", "Map shaft/slider/rods to visible PyChrono bodies", "Map compliant supports to ChLinkBushing", "Map slider-to-rod springs to ChLinkTSDA plus ChVisualShapeSpring", "Require slider range, ball radii, and spring force metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create a shaft, slider, two rods, and two flyballs", "Add bushing links for compliant support points", "Add two real TSDA coil springs from slider to rods", "Validate slider position, ball radius, spring lengths, and forces"],
        "think_nl2api_precise": ["Map shaft_phase=omega_z0*t", "Map beta and slider_z kinematics for a stable short run", "Map F_s=k*(L-L0)", "Map ball_r=sqrt(x^2+y^2)", "Expose bushing and spring counts"],
        "think_code_weak": ["Build the governor body layout", "Add visible shaft, slider, rods, flyballs, and support base", "Create compliant bushing API links", "Create two TSDA coil springs with k, c, and rest length", "Update shaft phase, rod angle, and slider height", "Track ball radius and spring forces", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact shaft/rod lengths, masses, beta0, omega, springs, and step", "Compute rod COM and flyball local points", "Initialize four ChLinkBushing supports", "Initialize two ChLinkTSDA springs with ChVisualShapeSpring", "Compute spring_lengths, F_s=k*(L-L0), and ball radii", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My flyball governor demo has rods and a slider, but the compliant joints and slider-to-rod springs are not visible or checked. How should I repair it?",
        "think_repair": ["Keep the shaft, slider, two rods, and flyballs", "Add ChLinkBushing supports for shaft, guide, and hinges", "Use real ChLinkTSDA slider-to-rod springs", "Render the springs as coils", "Print slider range, ball radii, spring lengths, forces, and counts"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkBushing` objects for the shaft support, slider guide, and two rod hinge supports so the compliant-link API is explicit.\n- Use two `ChLinkTSDA` springs from the slider pins to the rod spring points with `k=4000`, `c=200`, and `L0=0.5`.\n- Attach `ChVisualShapeSpring` to both TSDA links so they render as coils, not rods.\n- In `--no-vis`, print slider z/range, shaft phase, flyball radii, spring lengths, spring forces, max spring force, bushing count, spring count, and object counts.",
        "code_note": "The record keeps the flyball governor mechanism readable by separating bushing support links from the two physical slider-to-rod coil springs.",
    }


def main() -> int:
    configs = [lugre_config(), ball_bearing_config(), roller_bearing_config(), flyball_config()]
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
