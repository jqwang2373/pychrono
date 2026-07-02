#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_007_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def code_answer(code_file: str, variant: str) -> str:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return f"```python\n{variant_code(code, variant)}```"


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def write_batch(new_records: list[dict]) -> None:
    write_jsonl(BATCH_PATH, new_records)


def rigid_pendulum_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000125"
    diagnostics = ["pos", "tip", "angle_z", "omega_z", "pivot_error", "max_pivot_error", "inertia_pivot_z", "energy_delta", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_pendulum.py",
        "source_group": "ports",
        "domain": "rigid_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChBodyEasySphere", "TransformPointLocalToParent"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "MASS": 12.0, "INITIAL_ANGULAR_SPEED": 2.0, "GRAVITY": 9.81, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "rigid rectangular pendulum with left-end revolute support",
        "mechanism_summary": "A 12 kg, 1 m rectangular rigid body starts horizontal with 2 rad/s z angular speed and falls under gravity about a left-end ChLinkLockRevolute pivot.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, angular speed, pivot-error, and energy-delta diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "pendulum", "api": "ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "mass": 12.0, "initial_com": [-0.5, 1.0, 0], "initial_omega_z": 2.0, "visual": "blue bar"},
            {"name": "pivot_marker", "api": "ChBodyEasySphere", "fixed": True, "position": [-1, 1, 0], "visual": "black sphere"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "between": ["pendulum", "ground"], "pivot": [-1, 1, 0], "axis": "z"}],
        "validation": {"equations": ["pivot_error=||body.TransformPointLocalToParent((-L/2,0,0))-pivot||", "I_pivot=m*L^2/3"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono rigid pendulum with a visible bar pinned at one end, and include a headless check that the pivot does not drift?"
    precise_prompt = "Write a PyChrono rigid pendulum demo with ChSystemNSC gravity (0,-9.81,0), a visible 1.0 by 0.1 by 0.1 m rectangular body of mass 12 kg, COM initially at (-0.5,1,0), initial angular speed 2 rad/s about z, a ChLinkLockRevolute at the left end pivot (-1,1,0), pivot/floor visual markers, dt=0.001, and no-vis diagnostics for COM position, tip position, z angle, z angular speed, pivot error, max pivot error, pivot inertia, energy delta, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rigid-pendulum object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a rigid bar pendulum, not a point mass", "Map the left-end support to ChLinkLockRevolute", "Preserve gravity and the initial z angular speed", "Use the transformed local left endpoint for pivot_error", "Ask for angle, angular speed, energy, and body/link diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rigid-pendulum graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 1, width 0.1, mass 12, gravity 9.81, and omega_z=2", "Set the COM at (-0.5,1,0) so the left end is at (-1,1,0)", "Initialize ChLinkLockRevolute at the left-end pivot", "Render the bar and pivot marker", "Validate pivot_error and I_pivot=mL^2/3") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a rigid bar pendulum pinned at one end.", think("Use ChSystemNSC with -y gravity", "Use ChBodyEasyBox for the rectangular pendulum", "Use ChLinkLockRevolute at the left endpoint", "Add fixed markers for pivot and reference", "Report angle, omega, pivot error, and energy drift") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 12 kg, 1 m rigid pendulum with COM (-0.5,1,0), pivot (-1,1,0), and omega_z=2.", think("Map geometry and mass to ChBodyEasyBox", "Map omega_z to SetAngVelLocal", "Map the pivot to ChLinkLockRevolute", "Map the local root check to TransformPointLocalToParent", "Map verification to angle_z, omega_z, pivot_error, and energy_delta") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity in -y", "Create fixed ground and a visible 12 kg rectangular bar", "Set COM and initial z angular velocity", "Attach the bar left end to ground with ChLinkLockRevolute", "Add pivot and floor reference visuals", "Compute pivot_error from the transformed local root point", "Print angle, omega, tip, pivot error, energy delta, and counts") + "\n\n" + code_answer("rigid_pendulum_revolute_curated.py", "weak") + "\n\nThe pivot-error metric is the key no-vis check because it verifies the revolute joint is a physical constraint, not just a drawing.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact geometry, mass, initial pose, angular speed, gravity, and timestep", "Set inertia about z consistently with a slender rectangular bar", "Initialize ChLinkLockRevolute at (-1,1,0)", "Track tip and local root positions through body transforms", "Estimate I_pivot=mL^2/3 for an energy diagnostic", "Print max pivot drift and final angular state", "Keep the code runnable with argparse and --no-vis") + "\n\n" + code_answer("rigid_pendulum_revolute_curated.py", "precise") + "\n\nThis is a rigid-body pendulum model; the bar mass and inertia are part of the dynamics.", metadata),
        record(prefix, 7, "repair", "mixed", "My rigid pendulum script rotates a box visually, but the bar is not actually pinned at the left end. What should I repair?", think("Keep the intended mechanism as a constrained rigid pendulum", "Place the body COM half a length from the pivot", "Add ChLinkLockRevolute at the left endpoint", "Use TransformPointLocalToParent to measure pivot drift", "Report angle_z, omega_z, pivot_error, and energy_delta in no-vis") + "\n\nTargeted repair:\n- Add a real `ChLinkLockRevolute` between the bar and fixed ground at the left-end pivot.\n- Position the COM at `pivot + (L/2,0,0)` for the horizontal start.\n- Give the bar a visible shape and a visible pivot marker.\n- Add `--no-vis` diagnostics for `pivot_error`, `angle_z`, `omega_z`, and `energy_delta`.", metadata),
    ]


def spring_pendulum_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000126"
    diagnostics = ["pos", "vel", "length", "extension", "radial_speed", "link_force", "analytic_force", "force_delta", "max_extension", "max_force", "max_length_error", "rest_length", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_pendulum.py",
        "source_group": "ports",
        "domain": "stiff_tsda_spring_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "SPRING_K": 4000.0, "DAMPING_C": 200.0, "GRAVITY": 9.81, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "stiff TSDA spring pendulum",
        "mechanism_summary": "A 2.5 kg sphere starts 0.8 m from a fixed anchor and is connected by a stiff ChLinkTSDA spring-damper under gravity, with the spring rendered as a coil.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with spring length, force, and analytic force diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 2.5, "initial_position": [0.8, 0, 0], "visual": "blue sphere"}, {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "black sphere"}],
        "links": [{"api": "ChLinkTSDA", "between": ["mass", "ground"], "rest_length": 0.8, "k": 4000, "c": 200, "visual": "ChVisualShapeSpring coil"}],
        "validation": {"equations": ["F=-k(L-L0)-c*dL/dt", "force_delta=link_force-analytic_force"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono spring pendulum where the connector is a real stiff TSDA and is drawn as a coil, with no-vis spring-force checks?"
    precise_prompt = "Write a PyChrono spring-pendulum demo with gravity (0,-9.81,0), a 2.5 kg visible sphere initially at (0.8,0,0), a fixed anchor at the origin, a ChLinkTSDA with rest length 0.8, stiffness 4000 N/m, damping 200 Ns/m, ChVisualShapeSpring coil visualization, dt=0.001, and no-vis diagnostics for position, velocity, spring length, extension, radial speed, link force, analytic force F=-k*(L-L0)-c*v, force_delta, max extension, max force, max length error, rest length, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this stiff spring-pendulum object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a TSDA spring pendulum", "Preserve the fixed origin anchor and 2.5 kg sphere", "Use ChLinkTSDA as the physical connector", "Render the connector with ChVisualShapeSpring", "Ask for force_delta from F=-k(L-L0)-c*v") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this stiff spring-pendulum graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve L0=0.8, mass=2.5, k=4000, c=200, and gravity 9.81", "Map the mass to ChBodyEasySphere", "Map the spring to ChLinkTSDA coefficients", "Require a coil visual rather than a rod", "Validate length, extension, radial speed, force, and force_delta") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a mass hanging from a stiff spring-damper pendulum.", think("Use ChSystemNSC with gravity", "Use a visible sphere for the mass", "Use ChLinkTSDA for the spring-damper", "Attach ChVisualShapeSpring to the link", "Report length, extension, force, and analytic-force residual") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 2.5 kg sphere at (0.8,0,0) attached to the origin by a TSDA with L0=0.8, k=4000, c=200.", think("Map rest length and coefficients to TSDA setters", "Map the anchor to a fixed ground body", "Map visualization to ChVisualShapeSpring", "Map validation to F=-k(L-L0)-c*v", "Map no-vis diagnostics to max extension and force_delta") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with -y gravity", "Create fixed ground, anchor marker, and visible 2.5 kg sphere", "Initialize ChLinkTSDA from mass to ground at the origin", "Set rest length, stiffness, and damping", "Attach ChVisualShapeSpring so the spring is a coil", "Compute analytic force F=-k(L-L0)-c*v", "Print state, length, force_delta, max extension, max force, and counts") + "\n\n" + code_answer("stiff_tsda_spring_pendulum_curated.py", "weak") + "\n\nThe spring is a physical `ChLinkTSDA`; the coil visual follows the same link used for the force calculation.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mass, initial position, rest length, k, c, gravity, and timestep", "Keep the mass collision-free but visible", "Add an explicit anchor marker separate from abstract ground", "Use TSDA length and velocity for validation", "Compute force_delta against the same linear spring-damper law", "Track max extension and max force over the run", "Expose --no-vis and visual modes through argparse") + "\n\n" + code_answer("stiff_tsda_spring_pendulum_curated.py", "precise") + "\n\nThis record is useful for teaching that a spring pendulum should not be represented as a rigid rod.", metadata),
        record(prefix, 7, "repair", "mixed", "My spring pendulum uses a distance link and a line segment, so it looks like a rod and has no spring force output. What should I repair?", think("Keep the intended mechanism as a stiff spring pendulum", "Replace the hard distance connector with ChLinkTSDA", "Set rest length, stiffness, and damping", "Add ChVisualShapeSpring for coil rendering", "Validate spring length, force, and analytic-force residual") + "\n\nTargeted repair:\n- Use `ChLinkTSDA` between the mass and fixed ground, not `ChLinkDistance`, if the connector should stretch.\n- Set `SetRestLength(0.8)`, `SetSpringCoefficient(4000)`, and `SetDampingCoefficient(200)`.\n- Attach `ChVisualShapeSpring` to the TSDA so the spring is rendered as a coil.\n- Add `--no-vis` diagnostics for `length`, `extension`, `link_force`, `analytic_force`, and `force_delta`.", metadata),
    ]


def rolling_coin_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000127"
    diagnostics = ["pos", "vel", "omega", "expected_y", "y_error", "center_error", "max_center_error", "rolling_speed", "height_error", "phi0", "radius", "bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_coin.py",
        "source_group": "ports",
        "domain": "ideal_tilted_rolling_coin",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "QuatFromAngleZ", "QuatFromAngleY"],
        "constants": {"PHI0": "pi/180", "RADIUS": 0.01, "WIDTH": 0.001, "MASS": 1.0, "OMEGA_Z": "10*pi", "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "ideal tilted rolling coin trajectory",
        "mechanism_summary": "A thin visible coin is kept on the ideal rolling path with tilt phi0=1 degree, radius 0.01 m, and spin omega_z=10*pi, with center motion checked analytically.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with expected center position and rolling-speed diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray plane"}, {"name": "coin", "api": "ChBodyEasyCylinder", "axis": "x", "radius": 0.01, "width": 0.001, "mass": 1.0, "visual": "blue tilted cylinder with orange spokes"}],
        "kinematics": {"position": ["R*sin(phi0)", "omega_z*R*sin(phi0)*t", "R*cos(phi0)"], "rotation": "QuatFromAngleZ(omega_z*t)*QuatFromAngleY(phi0)", "velocity_y": "omega_z*R*sin(phi0)"},
        "validation": {"equations": ["expected_y=omega_z*R*sin(phi0)*t", "height_error=z-R*cos(phi0)", "center_error=||pos-expected_center||"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono tilted rolling-coin visualization that follows the ideal rolling path and prints a headless center-position check?"
    precise_prompt = "Write a PyChrono ideal rolling coin demo with a fixed gray ground plane, a visible thin ChBodyEasyCylinder coin along the x axis with radius 0.01 m, width 0.001 m, mass 1 kg, tilt phi0=pi/180 about y, spin omega_z=10*pi, prescribed center position (R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0)), orange spoke visuals, dt=0.0005, and no-vis diagnostics for position, velocity, omega, expected_y, y_error, center_error, max_center_error, rolling_speed, height_error, phi0, radius, and body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this ideal rolling-coin graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as prescribed ideal rolling kinematics", "Map the coin to a thin ChBodyEasyCylinder with visible spokes", "Use y(t)=omega*R*sin(phi0)*t as the rolling path", "Use z=R*cos(phi0) as the height check", "Ask for center_error and y_error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this ideal rolling-coin graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve radius 0.01, width 0.001, mass 1, phi0=pi/180, and omega_z=10*pi", "Use QuatFromAngleZ and QuatFromAngleY for orientation", "Prescribe center position from the rolling relation", "Keep ground and spokes visible", "Validate expected_y, height_error, and center_error") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for an ideal tilted rolling coin path.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasyCylinder for the coin", "Use a fixed ChBodyEasyBox for the ground", "Set position and rotation from the analytic rolling path each step", "Report center and height errors") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a radius 0.01 m coin tilted by pi/180 and spinning at 10*pi rad/s on its ideal rolling trajectory.", think("Map geometry to a thin x-axis cylinder", "Map tilt and spin to quaternion products", "Map expected center to R*sin(phi0), omega*R*sin(phi0)*t, R*cos(phi0)", "Map visuals to ground and orange spokes", "Map validation to y_error and center_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Add a fixed gray ground plane", "Create a thin visible cylinder coin with spoke markers", "Prescribe the ideal rolling center position each step", "Set rotation with QuatFromAngleZ(omega*t)*QuatFromAngleY(phi0)", "Set velocity and angular velocity consistently", "Print expected_y, center_error, rolling_speed, height_error, and body count") + "\n\n" + code_answer("ideal_rolling_coin_curated.py", "weak") + "\n\nThis is an ideal-path visualization and verification example; it avoids contact chatter while preserving the rolling kinematic relation.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact radius, width, mass, tilt, spin, and timestep", "Compute expected_center(t) from the rolling relation", "Update body position, rotation, linear velocity, and angular velocity", "Use colored spokes so spin is visible", "Track max center error over the no-vis run", "Report y_error and height_error separately", "Keep the program self-contained with --no-vis") + "\n\n" + code_answer("ideal_rolling_coin_curated.py", "precise") + "\n\nThe no-vis diagnostics prove the prescribed motion follows the same equations used to animate the coin.", metadata),
        record(prefix, 7, "repair", "mixed", "My rolling-coin demo uses a thin cylinder but lets it tumble through the ground, so the output is not useful. What should I repair?", think("Keep the intended mechanism as an ideal rolling trajectory", "Prescribe center position and orientation from the rolling equations", "Use visible spokes to reveal spin", "Avoid relying on fragile thin-cylinder contact for this check", "Validate expected_y, height_error, and center_error") + "\n\nTargeted repair:\n- Prescribe `center=(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))` for the ideal rolling path.\n- Set the coin rotation as `QuatFromAngleZ(omega_z*t) * QuatFromAngleY(phi0)`.\n- Add spoke visuals so spin is inspectable.\n- Print `expected_y`, `y_error`, `height_error`, and `center_error` in `--no-vis`.", metadata),
    ]


def universal_joint_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000128"
    diagnostics = ["omega1_local", "omega2_local", "omega2_abs_z", "analytical_speed", "speed_error", "max_abs_speed_error", "bend_angle", "input_speed", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/universal_joint.py",
        "source_group": "ports",
        "domain": "universal_joint_speed_transmission",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkMotorRotationSpeed", "ChLinkLockCylindrical", "ChLinkUniversal", "ChVisualShapeCylinder", "ChVisualShapeBox"],
        "constants": {"LENGTH": 1.0, "RADIUS": 0.3, "OMEGA": 10.0, "BEND_ANGLE": "45 deg", "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "angled universal joint speed transmission",
        "mechanism_summary": "Two angled visual shafts are driven through a ChLinkUniversal with a constant-speed motor on the input shaft and a cylindrical support on the output shaft.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with local angular speeds and analytical universal-joint speed diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "ground", "api": "ChBody", "fixed": True, "visual": "two supports"}, {"name": "input_shaft", "api": "ChBody", "visual": "blue shaft and yoke"}, {"name": "output_shaft", "api": "ChBody", "rotation": "45 deg about x", "visual": "green shaft and yoke"}, {"name": "cross", "api": "ChBody", "fixed": True, "visual": "universal cross marker"}],
        "links": [
            {"api": "ChLinkMotorRotationSpeed", "between": ["ground", "input_shaft"], "speed": 10.0},
            {"api": "ChLinkLockCylindrical", "between": ["ground", "output_shaft"], "axis": "bent shaft axis"},
            {"api": "ChLinkUniversal", "between": ["input_shaft", "output_shaft"], "bend_angle": "45 deg"},
        ],
        "validation": {"equations": ["omega_out=omega*cos(beta)/(1-cos(gamma+pi/2)^2*sin(beta)^2)"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono universal-joint demo with two angled shafts, a constant-speed input motor, and a no-vis check of the output shaft speed?"
    precise_prompt = "Write a PyChrono universal joint demo with zero gravity, two visible shafts of length 1.0 and radius scale 0.3, output shaft bent 45 degrees about x, ChLinkMotorRotationSpeed driving the input at 10 rad/s, ChLinkLockCylindrical supporting the output shaft, ChLinkUniversal at the origin, visible yokes and cross marker, dt=0.001, and no-vis diagnostics for input local angular velocity, output local angular velocity, absolute output z speed, analytical universal-joint speed, speed error, maximum speed error, bend angle, input speed, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this universal-joint object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as an angled universal-joint shaft pair", "Map the input rotation to ChLinkMotorRotationSpeed", "Map the output support to ChLinkLockCylindrical", "Map the shaft coupling to ChLinkUniversal", "Ask for output speed compared to the analytical universal-joint relation") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this universal-joint graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 1, radius scale 0.3, bend angle 45 degrees, and input speed 10", "Use visible blue and green shaft/yoke shapes", "Use ChLinkMotorRotationSpeed, ChLinkLockCylindrical, and ChLinkUniversal", "Compute the analytical speed with beta and gamma", "Require local omega and speed-error diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a driven universal joint with angled shafts.", think("Use ChSystemNSC with zero gravity", "Use visual ChBody shafts and a fixed support", "Use ChLinkMotorRotationSpeed for the input", "Use ChLinkUniversal at the shaft intersection", "Validate output local speed against the analytical relation") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 45-degree universal joint driven at 10 rad/s, with cylindrical support on the output shaft.", think("Map the input shaft to a motorized body", "Map the output shaft to a body rotated by QuatFromAngleX(beta)", "Map output support to ChLinkLockCylindrical", "Map the central coupling to ChLinkUniversal", "Map verification to omega_out formula and speed_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create fixed supports, two visible shafts, yokes, and a cross marker", "Drive the input shaft with ChLinkMotorRotationSpeed", "Support the output shaft with ChLinkLockCylindrical", "Connect shafts with ChLinkUniversal at the origin", "Compute omega_out=omega*cos(beta)/(1-cos(gamma+pi/2)^2*sin(beta)^2)", "Print local angular speeds, analytical speed, speed error, and counts") + "\n\n" + code_answer("universal_joint_speed_curated.py", "weak") + "\n\nThe output shaft speed is not constant; the no-vis diagnostics expose the speed ripple expected from a single universal joint.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact shaft length, radius scale, bend angle, input speed, and timestep", "Initialize the input and output shaft poses consistently", "Set motor speed through ChFunctionConst", "Add ChLinkLockCylindrical and ChLinkUniversal constraints", "Use colored yokes and a central cross visual", "Compare abs output local z speed to the analytical relation", "Print max speed error over the no-vis run") + "\n\n" + code_answer("universal_joint_speed_curated.py", "precise") + "\n\nThis program keeps the mechanical links in Chrono and uses the closed-form speed relation only as a diagnostic.", metadata),
        record(prefix, 7, "repair", "mixed", "My universal-joint scene has two spinning cylinders, but there is no actual joint and the output speed is not checked. What should I repair?", think("Keep the intended mechanism as an angled shaft coupling", "Add ChLinkUniversal at the intersection", "Add ChLinkMotorRotationSpeed on the input shaft", "Add ChLinkLockCylindrical support on the output shaft", "Validate local output speed against the analytical universal-joint formula") + "\n\nTargeted repair:\n- Add a real `ChLinkUniversal` between the input and output shafts at the joint center.\n- Drive the input with `ChLinkMotorRotationSpeed`, not a visual-only rotation update.\n- Support the output shaft with `ChLinkLockCylindrical` along its bent axis.\n- Print `omega1_local`, `omega2_local`, `analytical_speed`, and `speed_error` in `--no-vis`.", metadata),
    ]


def main() -> int:
    groups = [
        ("rigid_pendulum_revolute_records.jsonl", rigid_pendulum_records()),
        ("stiff_tsda_spring_pendulum_records.jsonl", spring_pendulum_records()),
        ("ideal_rolling_coin_records.jsonl", rolling_coin_records()),
        ("universal_joint_speed_records.jsonl", universal_joint_records()),
    ]
    rows: list[dict] = []
    for filename, group in groups:
        write_jsonl(MANUAL_DIR / filename, group)
        rows.extend(group)
    write_batch(rows)
    print(f"wrote {len(rows)} records for batch007 partial")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
