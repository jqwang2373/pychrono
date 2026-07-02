#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_006_accepted_partial.jsonl"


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


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def distance_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000105"
    diagnostics = ["pos", "vel", "distance", "length_error", "radius", "target_length", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_distance_constraint.py",
        "source_group": "ports",
        "domain": "distance_constraint_mass",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChBodyEasyCylinder"],
        "constants": {"LENGTH": 1.0, "MASS": 50.0, "GRAVITY": [0, -9.81, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "distance-constrained 50 kg mass",
        "mechanism_summary": "A 50 kg visible sphere starts 1 m from a fixed anchor and is constrained by ChLinkDistance while gravity swings it like a fixed-length pendulum.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with distance and length-error diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.045, "visual": "black sphere"}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 50.0, "radius": 0.07, "initial_position": [1, 0, 0], "visual": "red sphere"}], "links": [{"api": "ChLinkDistance", "between": ["mass", "ground"], "target_length": 1.0}], "validation": {"equations": ["length_error=GetCurrentDistance()-L", "radius=|pos-anchor|"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono demo of a heavy point mass held exactly one meter from a fixed anchor, with a quick headless check that the distance constraint is staying tight?"
    precise_prompt = "Write a PyChrono distance-constraint demo with ChSystemNSC gravity (0,-9.81,0), a fixed anchor at the origin, a visible 50 kg sphere initially at (1,0,0), a ChLinkDistance with target length 1.0 m from the mass to ground, dt=0.001, and no-vis diagnostics for position, velocity, current distance, length_error=distance-1.0, radius, target length, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono mechanism graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a gravity-driven fixed-distance pendulum", "Translate ChLinkDistance as the real constraint that enforces |p-anchor|=L", "Mention visible anchor and mass bodies", "Use length_error=GetCurrentDistance()-L as the validation metric", "Ask for no-vis position, velocity, distance, and body/link diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono mechanism graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve gravity (0,-9.81,0), mass 50 kg, initial position (1,0,0), and length 1 m", "Preserve ChLinkDistance instead of replacing it with a spring", "Keep visible red mass and black anchor sphere", "Require dt=0.001 and a --no-vis path", "Validate current distance, length_error, radius, mass, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a fixed-length mass-and-anchor constraint under gravity.", think("Use ChSystemNSC with y gravity", "Use ChBodyEasySphere for the visible mass and anchor", "Use ChLinkDistance to enforce |p-anchor|=1", "Keep an optional visual reference cylinder separate from the constraint", "Report distance and length error in no-vis") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 50 kg sphere constrained one meter from ground by ChLinkDistance.", think("Map the mass to ChBodyEasySphere with mass 50", "Map the fixed point to a ground body and visible anchor sphere", "Map the connector to ChLinkDistance with target_length 1.0", "Map gravity to ChSystemNSC.SetGravitationalAcceleration", "Map verification to GetCurrentDistance, radius, and length_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity along negative y", "Create fixed ground and visible anchor sphere at the origin", "Create a 50 kg visible mass sphere at (1,0,0)", "Initialize ChLinkDistance with target length 1.0", "Add a thin visual reference cylinder for the initial span", "Step with dt=0.001 in --no-vis mode", "Print position, velocity, distance, length_error, radius, mass, bodies, and links") + "\n\n" + code_answer("distance_constraint_mass_curated.py", "weak") + "\n\nThe diagnostic length error is the main check that the PyChrono distance constraint is enforcing the one-meter radius.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact 50 kg sphere and fixed anchor geometry", "Use ChLinkDistance rather than a spring or visual-only rod", "Set the target length to 1.0 m and start the mass at (1,0,0)", "Step the system under y gravity at 0.001 s", "Compute length_error=GetCurrentDistance()-1.0", "Compute radius=|pos-anchor| as an independent geometric check", "Print all requested diagnostics in the no-vis path") + "\n\n" + code_answer("distance_constraint_mass_curated.py", "precise") + "\n\nThis code keeps the constraint, anchor visualization, and numerical distance check explicit.", metadata),
        record(prefix, 7, "repair", "mixed", "This distance demo was modeled with a spring, so the mass stretches away from the anchor. How should I repair it?", think("Keep the mechanism as a fixed-length constraint, not a compliant spring", "Replace the spring with ChLinkDistance and target length L=1", "Keep visible anchor and mass spheres", "Measure GetCurrentDistance after stepping", "Report length_error=distance-L so validation catches drift") + "\n\nTargeted repair:\n- Use `ChLinkDistance` between the mass and ground with target length `1.0`.\n- Keep a visible anchor sphere at the origin and a visible mass sphere at `(1,0,0)`.\n- Do not use `ChLinkTSDA` for this record; a spring would allow stretch.\n- Add `--no-vis` diagnostics for current distance, `length_error`, radius, position, velocity, body count, and link count.", metadata),
    ]


def coordinate_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000106"
    diagnostics = ["coordinate", "command", "tracking_error", "offset_amplitude", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_coordinate_constraint.py",
        "source_group": "ports",
        "domain": "coordinate_motor_offset",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkMotorLinearPosition", "ChFunctionInterp", "ChBodyEasyBox"],
        "constants": {"OFFSET": 0.1, "MASS": 5.0, "GRAVITY": [0, 0, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "interpolated x-coordinate motor",
        "mechanism_summary": "A 5 kg visible sphere is driven along x by ChLinkMotorLinearPosition using an interpolated half-cosine offset command with 0.1 m amplitude.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with command tracking error near zero."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "mass": 5.0, "radius": 0.055, "visual": "blue sphere"}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray guide"}], "links": [{"api": "ChLinkMotorLinearPosition", "axis": "x", "motion_function": "ChFunctionInterp sampled from 0.5*(1-cos(0.5*pi*t))*0.1"}], "validation": {"equations": ["x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1", "tracking_error=x-x_cmd"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a small PyChrono demo where a mass is prescribed along x by a smooth coordinate command, and print the tracking error headlessly?"
    precise_prompt = "Write a PyChrono coordinate motor demo with zero gravity, a 5 kg visible sphere, a fixed gray guide rail, ChLinkMotorLinearPosition aligned with x, a ChFunctionInterp command x(t)=0.5*(1-cos(0.5*pi*t))*0.1 sampled from 0 to 1 s, dt=0.001, and no-vis diagnostics for coordinate, command, tracking_error, offset amplitude, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this coordinate-motor graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a prescribed x-coordinate, not free dynamics", "Translate ChLinkMotorLinearPosition as the active constraint/motor", "Mention the half-cosine command x_cmd(t)", "Keep the guide rail and sphere visible", "Ask for tracking_error=x-x_cmd in --no-vis") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this coordinate-motor graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve zero gravity, mass 5 kg, and x-axis motor alignment", "Preserve command x(t)=0.5*(1-cos(0.5*pi*t))*0.1", "Use ChFunctionInterp sampled over 0 to 1 s", "Require a visual mass and guide rail", "Validate coordinate, command, tracking_error, amplitude, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the API graph for a small PyChrono x-position motor with a smooth offset command.", think("Use ChSystemNSC with zero gravity", "Use a visible sphere as the driven coordinate body", "Use ChLinkMotorLinearPosition aligned to x", "Use ChFunctionInterp for the command curve", "Report commanded and actual x plus tracking error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a ChLinkMotorLinearPosition command x(t)=0.5*(1-cos(0.5*pi*t))*0.1.", think("Map the body to a 5 kg ChBodyEasySphere", "Map the x guide to ChLinkMotorLinearPosition with Q_ROTATE_Z_TO_X", "Map the command samples to ChFunctionInterp.AddPoint", "Map the visual guide to a fixed ChBodyEasyBox", "Map validation to x-coordinate and tracking_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a 5 kg blue sphere and fixed gray guide rail", "Initialize ChLinkMotorLinearPosition along the x axis", "Build a ChFunctionInterp from the half-cosine offset formula", "Step with dt=0.001 in --no-vis", "Compute command with the same equation used by the motor", "Print coordinate, command, tracking_error, amplitude, mass, bodies, and links") + "\n\n" + code_answer("coordinate_motor_offset_curated.py", "weak") + "\n\nThe motor is validated by comparing the actual x-coordinate with the same command curve assigned to PyChrono.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Instantiate the exact 5 kg sphere and fixed rail", "Initialize ChLinkMotorLinearPosition with x-axis frame orientation", "Sample x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1 into ChFunctionInterp", "Set extrapolation so validation past the sample range is defined", "Run at dt=0.001 with no gravity", "Compute tracking_error=x-x_cmd(t)", "Print the requested command, coordinate, amplitude, mass, body, and link diagnostics") + "\n\n" + code_answer("coordinate_motor_offset_curated.py", "precise") + "\n\nThis code is a prescribed-coordinate demo: the important diagnostic is motor tracking, not force response.", metadata),
        record(prefix, 7, "repair", "mixed", "My coordinate demo uses an unconstrained force, so the mass does not follow the requested x(t) curve. What should I repair?", think("Use a position motor because the coordinate is prescribed", "Align ChLinkMotorLinearPosition with the x axis", "Put x_cmd(t) into ChFunctionInterp", "Keep a visible guide rail and mass sphere", "Add tracking_error=x-x_cmd diagnostics") + "\n\nTargeted repair:\n- Replace the force-only body with `ChLinkMotorLinearPosition` between the mass and ground.\n- Align the motor frame with x using `Q_ROTATE_Z_TO_X`.\n- Use `ChFunctionInterp` samples of `0.5*(1-cos(0.5*pi*t))*0.1` as the motion function.\n- Add a `--no-vis` path that prints actual coordinate, command, and tracking error.", metadata),
    ]


def torsional_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000107"
    diagnostics = ["angle_z", "omega_z", "spring_torque", "applied_torque", "static_angle", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_torsional_spring_damper.py",
        "source_group": "ports",
        "domain": "torsional_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkRSDA", "ChVisualShapeRotSpring", "ChVisualShapeLine"],
        "constants": {"STIFFNESS": 2000.0, "DAMPING": 20.0, "TORQUE": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "torsional spring-damper arm",
        "mechanism_summary": "A rigid arm rotates about a z-axis revolute joint, receives a 1 N m torque, and is resisted by a ChLinkRSDA with k=2000 N m/rad and c=20 N m s/rad.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with angle, angular velocity, and spring torque diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "torsion arm", "api": "ChBody", "mass": 1.0, "inertia": [1, 1, 1], "visual": "blue arm and red tip"}], "links": [{"api": "ChLinkLockRevolute", "axis": "z", "actuator_torque": 1.0}, {"api": "ChLinkRSDA", "rest_angle": 0.0, "k": 2000.0, "c": 20.0, "visual": "rotational coil"}], "validation": {"equations": ["T_s=-k*theta-c*omega", "theta_static=T/k"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono torsional spring-damper demo with a rotating arm, visible coil, and a headless check for angle and torque?"
    precise_prompt = "Write a PyChrono torsional spring-damper demo with zero gravity, a 1 kg rigid arm rotating about a z-axis ChLinkLockRevolute, an applied revolute Rz torque of 1 N m, a ChLinkRSDA to ground with rest angle 0, k=2000 N m/rad, c=20 N m s/rad, rotational spring visualization, dt=0.001, and no-vis diagnostics for angle_z, omega_z, spring torque, applied torque, static_angle=T/k, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this torsional spring API graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as rotational spring-damper dynamics", "Translate ChLinkLockRevolute as the z-axis hinge", "Translate ChLinkRSDA as T_s=-k*theta-c*omega", "Mention the visible arm, tip marker, and rotational coil", "Ask for static_angle=T/k and torque diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this torsional spring API graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve k=2000, c=20, applied torque 1, and rest angle 0", "Preserve the revolute z-axis joint and RSDA link", "Keep zero gravity so angular response is torque/spring dominated", "Require rotational spring visualization rather than a straight marker", "Validate angle_z, omega_z, spring torque, static_angle, bodies, and links") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a hinged arm with a torsional spring and damper.", think("Use ChBody for the arm with explicit visuals", "Use ChLinkLockRevolute to allow only z rotation", "Use ChLinkRSDA for torsional stiffness and damping", "Apply a torque through the revolute Rz actuator", "Report angle, angular velocity, spring torque, and static angle") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a z-hinged arm with ChLinkRSDA k=2000, c=20, and a 1 N m applied torque.", think("Map the hinge to ChLinkLockRevolute", "Map torque input to ForceRz().SetActuatorForceTorque(1)", "Map torsion to ChLinkRSDA setters", "Map visualization to ChVisualShapeRotSpring and a visible arm body", "Map verification to theta_static=T/k and spring.GetTorque()") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a visible rigid arm with a red tip marker", "Constrain it with a ChLinkLockRevolute at the origin", "Activate revolute Rz torque with 1 N m", "Add ChLinkRSDA with k=2000 and c=20", "Use rotational spring visuals so the torsion is visible", "Print angle_z, omega_z, spring torque, applied torque, static_angle, bodies, and links") + "\n\n" + code_answer("torsional_spring_damper_curated.py", "weak") + "\n\nThe response is rotational: `static_angle=T/k` gives the scale for the small angular displacement.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Build the exact arm and z-axis revolute joint", "Use ForceRz on the revolute link for the 1 N m applied torque", "Attach ChLinkRSDA between arm and ground with rest angle 0", "Set k=2000 N m/rad and c=20 N m s/rad", "Attach ChVisualShapeRotSpring plus a coil visual at the hinge", "Step at dt=0.001", "Print angle, angular velocity, spring torque, applied torque, static angle, constants, bodies, and links") + "\n\n" + code_answer("torsional_spring_damper_curated.py", "precise") + "\n\nThis is not a translational spring; the RSDA torque and angular diagnostics are the training signal.", metadata),
        record(prefix, 7, "repair", "mixed", "My torsional spring demo uses a linear TSDA and the arm is not actually a z-axis hinge. What should I repair?", think("Use a revolute joint for the rotational DOF", "Use ChLinkRSDA for torsional stiffness and damping", "Apply torque through the revolute Rz actuator", "Visualize rotation with ChVisualShapeRotSpring", "Validate angle_z, omega_z, spring torque, and static_angle=T/k") + "\n\nTargeted repair:\n- Replace the translational spring with `ChLinkRSDA` initialized between the arm and ground.\n- Add `ChLinkLockRevolute` at the hinge so the arm only rotates about z.\n- Apply the external torque through `revolute.ForceRz().SetActuatorForceTorque(1.0)`.\n- Use `ChVisualShapeRotSpring` for a rotational coil and print angular diagnostics in `--no-vis`.", metadata),
    ]


def orbit_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000108"
    diagnostics = ["pos", "vel", "radius", "radius_error", "y_over_R", "energy_drift", "G", "visual_bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_gravity_orbit.py",
        "source_group": "ports",
        "domain": "newtonian_gravity_orbit",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine", "ChLinePoly"],
        "constants": {"MASS_CENTER": 1.0e25, "MASS_SATELLITE": 1.0e3, "RADIUS": 1.0e5, "G": 6.6743e-11},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "Newtonian gravity orbit visualizer",
        "mechanism_summary": "A satellite state is integrated with a Newtonian inverse-square acceleration around a massive fixed center while PyChrono visual bodies show the center, satellite, and orbit guide.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with radius and energy-drift diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "visual host for manual orbit integration"}, "bodies": [{"name": "massive center", "api": "ChBodyEasySphere", "mass": 1.0e25, "fixed": True, "visual": "yellow sphere"}, {"name": "satellite", "api": "ChBodyEasySphere", "mass": 1.0e3, "visual": "blue sphere"}, {"name": "orbit guide", "api": "ChVisualShapeLine", "visual": "unit-circle line"}], "state": {"initial_position": [100000, 0, 0], "initial_speed": "sqrt(G*M/R)"}, "update": {"equation": "a=-G*M*r/|r|^3", "integrator": "explicit Euler for compact demo"}, "validation": {"equations": ["radius_error=|r|-R", "energy=0.5*|v|^2-G*M/|r|"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a compact PyChrono visualization of a satellite orbit using Newtonian gravity, with a no-vis radius and energy-drift check?"
    precise_prompt = "Write a PyChrono Newtonian orbit demo with a fixed central visual sphere, a visible satellite, an orbit guide line, M=1e25 kg, satellite mass 1e3 kg, initial radius R=1e5 m, G=6.6743e-11, initial speed sqrt(G*M/R), acceleration a=-G*M*r/|r|^3, scaled visualization coordinates, and no-vis diagnostics for position, velocity, radius, radius_error=|r|-R, y_over_R, energy drift, G, and visual body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this gravity-orbit graph into a natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a Newtonian orbit visualizer", "Translate a=-G*M*r/|r|^3 as the force model", "Mention that PyChrono bodies are used for visible center, satellite, and orbit guide", "Use scaled coordinates so the large physical radius is visible", "Ask for radius_error and energy_drift diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this gravity-orbit graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve M=1e25, satellite mass 1e3, R=1e5, and G=6.6743e-11", "Preserve circular-orbit speed sqrt(G*M/R)", "Preserve acceleration a=-G*M*r/|r|^3", "Keep center, satellite, and orbit-guide visuals", "Validate radius_error, y_over_R, energy drift, G, and visual body count") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a simple two-body gravity orbit visualizer.", think("Use ChSystemNSC as a visualization and timing container", "Use visible spheres for the central body and satellite", "Use ChLinePoly and ChVisualShapeLine for the orbit guide", "Integrate the satellite state with a=-G*M*r/|r|^3", "Report radius error and energy drift") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a Newtonian orbit with M=1e25, R=1e5, G=6.6743e-11, and scaled PyChrono visuals.", think("Map the massive center to a fixed ChBodyEasySphere", "Map the satellite to a visible sphere whose pose follows the integrated state", "Map the orbit guide to ChLinePoly attached to a fixed body", "Map the physics update to explicit velocity and position updates", "Map validation to radius_error and energy_drift") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create a zero-gravity ChSystemNSC as the visual host", "Add fixed central sphere, satellite sphere, and circular orbit guide", "Store physical position and velocity separately from scaled visual pose", "Use a=-G*M*r/|r|^3 at every step", "Set v0=sqrt(G*M/R) for a near-circular orbit", "Compute radius_error=|r|-R and an energy proxy", "Print position, velocity, radius, radius_error, y_over_R, energy drift, G, and visual body count") + "\n\n" + code_answer("newtonian_gravity_orbit_curated.py", "weak") + "\n\nThe physical state remains in meters while the PyChrono bodies provide scaled visualization and no-vis diagnostics.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use constants M=1e25, m=1e3, R=1e5, and G=6.6743e-11", "Initialize r=(R,0,0) and v=(0,sqrt(G*M/R),0)", "Integrate a=-G*M*r/|r|^3 with the requested step size", "Scale satellite pose by 1/R for visualization", "Draw the central body and orbit guide as visible PyChrono shapes", "Compute energy=0.5*|v|^2-G*M/|r|", "Print the requested radius, energy, position, velocity, and visual-body diagnostics") + "\n\n" + code_answer("newtonian_gravity_orbit_curated.py", "precise") + "\n\nThis code teaches the orbit equation and keeps validation numerical instead of relying on a visual window.", metadata),
        record(prefix, 7, "repair", "mixed", "My gravity-orbit demo just animates a circle and does not check the inverse-square dynamics. What should I repair?", think("Keep the visible center, satellite, and orbit guide", "Store physical state in meters, separate from scaled visuals", "Update acceleration with a=-G*M*r/|r|^3", "Use v0=sqrt(G*M/R) for the initial tangential speed", "Print radius_error and energy_drift so no-vis catches fake circular motion") + "\n\nTargeted repair:\n- Do not only prescribe a circular path; integrate the state with `a=-G*M*r/|r|^3`.\n- Keep the physical position in meters and scale only the rendered satellite pose.\n- Initialize the tangential speed with `sqrt(G*M/R)`.\n- Add no-vis diagnostics for radius, `radius_error`, `y_over_R`, and energy drift.", metadata),
    ]


def main() -> int:
    groups = [
        ("distance_constraint_mass_records.jsonl", distance_records()),
        ("coordinate_motor_offset_records.jsonl", coordinate_records()),
        ("torsional_spring_damper_records.jsonl", torsional_records()),
        ("newtonian_gravity_orbit_records.jsonl", orbit_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
