#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_002_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def aux_ref_records() -> list[dict]:
    code = (MANUAL_DIR / "aux_ref_pendulum_curated.py").read_text(encoding="utf-8")
    title = "centroidal body versus auxiliary-reference pendulum"
    summary = "two identical rigid pendulums swing under gravity: the red pendulum uses a normal ChBody with its body frame at the COM, while the blue pendulum uses ChBodyAuxRef with its reference frame at the pin and COM offset by one meter."
    constants = {"ROD_LENGTH": 2.0, "MASS": 1.0, "INERTIA": [0.2, 1.0, 1.0], "PIVOT_BODY": [0, 0, 1], "PIVOT_AUX": [0, 0, -1], "STEP": 0.001}
    diagnostics = ["body_com", "aux_com", "aux_ref", "angles", "body_pivot_error", "aux_ref_error", "com_delta", "max_errors"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/aux_ref.py",
        "source_group": "mbs_misc",
        "domain": "auxiliary_reference_frames",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyAuxRef", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; ChBody and ChBodyAuxRef pendulums have matching COM-relative motion while the aux reference frame stays at the pin."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two bearing cylinders at the pivots"},
            {"name": "centroidal_pendulum", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1, 1], "COM_initial": [1, 0, 1], "visual": "red cylinder centered at COM"},
            {"name": "auxref_pendulum", "api": "ChBodyAuxRef", "mass": 1.0, "COM_to_ref": [1, 0, 0], "ref_initial": [0, 0, -1], "visual": "blue cylinder offset from reference frame"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["ground", "centroidal_pendulum"], "pivot": [0, 0, 1]},
            {"api": "ChLinkLockRevolute", "between": ["ground", "auxref_pendulum"], "pivot": [0, 0, -1]},
        ],
        "validation": {"equations": ["ordinary root = body.TransformPointLocalToParent((-L/2,0,0))", "aux COM = ref + R*(L/2,0,0)", "com_delta = |(COM1-pivot1)-(COM2-pivot2)|"], "diagnostics": diagnostics},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a PyChrono demo that shows why ChBodyAuxRef is useful by comparing it with a normal pendulum body?"
    precise_prompt = "Write a PyChrono comparison of a normal ChBody pendulum and a ChBodyAuxRef pendulum: both are 2 m rods with mass 1 and inertia (0.2,1,1), gravity (0,-9.81,0), one pivot at (0,0,1), the aux-ref pivot at (0,0,-1), COM offset (1,0,0) for the aux body, visible red/blue rods, revolute joints, dt=0.001, and no-vis checks for pivot/reference-frame errors and matching COM-relative motion."
    prefix = "pychrono_manual_gold_v2_000037"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono auxiliary-reference graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a reference-frame comparison, not two unrelated pendulums",
            "Translate normal ChBody as a body whose reference frame is the centroidal frame",
            "Translate ChBodyAuxRef as a body whose reference frame is placed at the pin",
            "Use SetFrameCOMToRef to express the one-meter COM offset",
            "Ask for pivot and COM-relative diagnostics so the two motions can be compared",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono auxiliary-reference graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve rod length 2, mass 1, inertia (0.2,1,1), and gravity",
            "Use a normal ChBody at COM=(1,0,1) with the pin found from local (-L/2,0,0)",
            "Use ChBodyAuxRef with FrameCOMToRef=(1,0,0) and RefToAbs at the pin",
            "Attach one revolute at each pivot",
            "Validate body_pivot_error, aux_ref_error, com_delta, and both angles",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want to model a pendulum whose body reference frame is at the hinge instead of at the center of mass. What PyChrono objects should I use?", think(
            "Use ChSystemNSC with gravity",
            "Create a fixed ground with bearing visuals",
            "Create one ordinary ChBody pendulum for comparison",
            "Create one ChBodyAuxRef pendulum and set FrameCOMToRef to the rod half-length",
            "Attach both rods with ChLinkLockRevolute",
            "Validate reference and COM errors in no-vis mode",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for two 2 m pendulums under gravity: one ChBody whose COM starts at (1,0,1), one ChBodyAuxRef with its reference frame at (0,0,-1) and COM offset (1,0,0), both pinned with revolute joints and checked with pivot/reference errors.", think(
            "Map the normal rod to ChBody plus a centered cylinder visual",
            "Map the reference-at-pin rod to ChBodyAuxRef plus an offset cylinder visual",
            "Use SetFrameCOMToRef before setting FrameRefToAbs for the aux body",
            "Use ChLinkLockRevolute at each absolute pivot",
            "Report body root error, aux reference error, angle pair, and COM-relative delta",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity",
            "Create a fixed ground and two bearing visuals",
            "Create the red pendulum as a normal ChBody whose frame is at the COM",
            "Create the blue pendulum as ChBodyAuxRef and set FrameCOMToRef=(L/2,0,0)",
            "Place the aux reference frame at the hinge with SetFrameRefToAbs",
            "Attach both bodies with ChLinkLockRevolute at their pivots",
            "Print COM positions, aux reference position, angle pair, pivot/reference errors, and COM delta in --no-vis",
            "Keep exact pivots, mass, inertia, and timestep" if strength == "precise" else "Choose readable defaults that preserve the ChBodyAuxRef comparison",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe key check is that the aux body reference frame stays at the hinge while its COM motion matches the ordinary pendulum after subtracting each pivot.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My ChBodyAuxRef pendulum looks wrong: I set the body position like a normal ChBody and the hinge is not at the reference frame. How should I fix it?", think(
        "Keep the intended pendulum with its reference frame at the pin",
        "Use ChBodyAuxRef instead of moving the COM-only frame manually",
        "Call SetFrameCOMToRef to define the COM offset from the body reference frame",
        "Call SetFrameRefToAbs to place the reference frame at the hinge",
        "Attach the revolute joint at that same absolute hinge frame",
        "Validate aux_ref_error and COM-relative motion against a normal pendulum",
    ) + "\n\nTargeted repair:\n- Do not use `SetPos()` as if the aux body reference frame and COM were the same point.\n- Set `pend.SetFrameCOMToRef(ChFramed((1,0,0), QUNIT))` for a 2 m rod whose pin is at one end.\n- Set `pend.SetFrameRefToAbs(ChFramed(pivot, QUNIT))` to place the reference frame at the hinge.\n- Attach `ChLinkLockRevolute` at the same pivot.\n- Add `--no-vis` diagnostics for aux reference error, ordinary-body pivot error, and COM-relative delta.", metadata))
    return records


def imposed_motion_records() -> list[dict]:
    code = (MANUAL_DIR / "imposed_motion_functions_curated.py").read_text(encoding="utf-8")
    title = "imposed position functions and streamed setpoints"
    summary = "three visible bodies are driven by ChLinkMotionImposed: one uses XYZ sine functions plus axis-angle rotation, one follows a closed B-spline path, and one receives streamed position setpoints during the simulation loop."
    constants = {"XYZ_Y_AMPLITUDE": 0.18, "XYZ_Z_AMPLITUDE": 0.10, "XYZ_FREQUENCY": 0.75, "SETPOINT_RADIUS": 0.22, "SETPOINT_OMEGA": 12.0, "STEP": 0.001}
    diagnostics = ["xyz_pos", "xyz_command", "line_pos", "line_command", "setpoint_pos", "setpoint_command", "constraint_norms", "max_constraint_norms", "max_setpoint_speed"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/imposed_motion.py",
        "source_group": "mbs_misc",
        "domain": "imposed_motion_functions",
        "api_tags": ["ChSystemNSC", "ChLinkMotionImposed", "ChFunctionPositionXYZFunctions", "ChFunctionRotationAxis", "ChLineBSpline", "ChFunctionPositionLine", "ChFunctionPositionSetpoint", "ChVisualShapeLine", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; final constraint residuals are small and setpoint motion is updated before stepping."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray reference bar"},
            {"name": "xyz_body", "api": "ChBodyEasyBox", "link": "ChLinkMotionImposed", "position_function": "ChFunctionPositionXYZFunctions", "rotation_function": "ChFunctionRotationAxis"},
            {"name": "line_body", "api": "ChBodyEasyBox", "link": "ChLinkMotionImposed", "position_function": "ChFunctionPositionLine over closed ChLineBSpline", "visual": "path line"},
            {"name": "setpoint_body", "api": "ChBodyEasyBox", "link": "ChLinkMotionImposed", "position_function": "ChFunctionPositionSetpoint updated each step"},
        ],
        "validation": {"equations": ["setpoint(t)=(0.22*cos(12t),0.22*sin(12t),0)", "constraint_norm=||link.GetConstraintViolation()||"], "diagnostics": diagnostics},
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you build a PyChrono demo showing a few ways to impose prescribed motion on bodies, including a streamed setpoint?"
    precise_prompt = "Write a PyChrono imposed-motion demo with three visible boxes: one driven by ChFunctionPositionXYZFunctions with y amplitude 0.18 and z amplitude 0.10 at 0.75 Hz plus ChFunctionRotationAxis, one driven along a closed ChLineBSpline through ChFunctionPositionLine, and one driven by ChFunctionPositionSetpoint updated as (0.22*cos(12t),0.22*sin(12t),0). Use ChLinkMotionImposed, zero gravity, dt=0.001, and no-vis constraint residual diagnostics."
    prefix = "pychrono_manual_gold_v2_000038"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono imposed-motion graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as prescribed motion through ChLinkMotionImposed",
            "Translate XYZ functions as sine-commanded translation plus axis-angle rotation",
            "Translate ChFunctionPositionLine as a body following a B-spline path",
            "Translate ChFunctionPositionSetpoint as a loop-updated command",
            "Ask for command values and link constraint residuals in no-vis mode",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono imposed-motion graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve zero gravity, dt=0.001, sine amplitudes, and streamed circular setpoint",
            "Use ChLinkMotionImposed for all three bodies",
            "Initialize the line and setpoint bodies consistently with their first command",
            "Update the setpoint before each dynamics step",
            "Validate with constraint_norms and max_constraint_norms rather than a naive COM formula",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for prescribed 3D body motion: one sine trajectory, one spline path, and one setpoint that changes in the loop.", think(
            "Use a fixed reference body and three dynamic visible bodies",
            "Attach each dynamic body to the reference with ChLinkMotionImposed",
            "Use ChFunctionPositionXYZFunctions and ChFunctionRotationAxis for the first body",
            "Use ChFunctionPositionLine with a ChLineBSpline for the path body",
            "Use ChFunctionPositionSetpoint and update it before stepping",
            "Validate with command samples and constraint residuals",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for three ChLinkMotionImposed bodies with XYZ sine/axis rotation, closed B-spline path motion, and a streamed circular setpoint. Include the functions, update order, and residual diagnostics.", think(
            "Map the reference to a fixed ChBodyEasyBox",
            "Map the first body to XYZFunctions plus RotationAxis",
            "Map the second body to ChLineBSpline and ChFunctionPositionLine with a path visual",
            "Map the third body to ChFunctionPositionSetpoint updated from (0.22 cos 12t, 0.22 sin 12t, 0)",
            "Expose body positions, command values, final residuals, and maximum residuals",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with a fixed reference body",
            "Create three visible driven boxes",
            "Initialize ChLinkMotionImposed for the XYZ sine/axis-rotation body",
            "Initialize ChLinkMotionImposed for the closed B-spline path body and add a path line visual",
            "Initialize ChFunctionPositionSetpoint before attaching it, then update it before every step",
            "Use constraint residuals from each imposed-motion link as the no-vis validation metric",
            "Print body positions, command samples, residuals, max residuals, and setpoint speed",
            "Keep exact amplitudes, setpoint formula, and timestep" if strength == "precise" else "Choose readable defaults that preserve the imposed-motion patterns",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe code reports command samples and link residuals; that is the right validation surface for `ChLinkMotionImposed` frames.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My imposed-motion bodies jump at the start and my no-vis check compares the body COM to base+function, which gives nonsense errors. How should I repair it?", think(
        "Keep the intended prescribed-motion examples",
        "Initialize bodies consistently with nonzero first commands",
        "For streamed setpoints, call SetSetpoint before the link starts stepping",
        "Update setpoints before DoStepDynamics",
        "Validate ChLinkMotionImposed with GetConstraintViolation rather than a naive COM position formula",
    ) + "\n\nTargeted repair:\n- Set the first setpoint before the simulation starts.\n- If a path function has a nonzero value at t=0, place the body consistently with that command.\n- Update `ChFunctionPositionSetpoint.SetSetpoint(value, time)` before each `DoStepDynamics()` call.\n- Use `link.GetConstraintViolation()` for residual diagnostics.\n- Still print body positions and command samples, but do not label `base + function` as a universal COM error for imposed-motion links.", metadata))
    return records


def motor_records() -> list[dict]:
    code = (MANUAL_DIR / "motor_gallery_curated.py").read_text(encoding="utf-8")
    title = "prescribed rotation and linear motor gallery"
    summary = "four small mechanisms compare a constant rotation-speed motor, a sine rotation-angle motor, a sine linear-position motor, and a sine linear-speed motor using visible stator/rotor and guide/slider pairs."
    constants = {"ROT_SPEED": "pi/2", "ANGLE_AMPLITUDE": 0.55, "ANGLE_FREQUENCY": 0.5, "LINEAR_POSITION_AMPLITUDE": 0.55, "LINEAR_SPEED_AMPLITUDE": 1.15, "STEP": 0.002}
    diagnostics = ["rot_speed", "rot_angle", "lin_pos", "lin_speed", "max_errors"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/motors.py",
        "source_group": "mbs_misc",
        "domain": "motor_constraints",
        "api_tags": ["ChSystemNSC", "ChLinkMotorRotationSpeed", "ChLinkMotorRotationAngle", "ChLinkMotorLinearPosition", "ChLinkMotorLinearSpeed", "ChFunctionConst", "ChFunctionSine", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; motor states match their ChFunction setpoints or speeds within small residuals."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "motors": [
            {"api": "ChLinkMotorRotationSpeed", "function": "ChFunctionConst(pi/2)", "diagnostic": "GetMotorAngleDt"},
            {"api": "ChLinkMotorRotationAngle", "function": "ChFunctionSine(0.55,0.5)", "diagnostic": "GetMotorAngle"},
            {"api": "ChLinkMotorLinearPosition", "function": "ChFunctionSine(0.55,0.5)", "frame": "Q_ROTATE_Z_TO_X", "diagnostic": "GetMotorPos"},
            {"api": "ChLinkMotorLinearSpeed", "function": "ChFunctionSine(1.15,0.5,pi/2)", "frame": "Q_ROTATE_Z_TO_X", "diagnostic": "GetMotorPosDt"},
        ],
        "bodies": ["visible fixed stators", "visible rotors", "visible fixed guides", "visible sliders"],
        "validation": {"equations": ["angle motor: theta(t)=f(t)", "speed motor: omega(t)=f(t)", "linear motor: x(t) or v(t)=f(t)"], "diagnostics": diagnostics},
        "simulation": {"step": 0.002, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a compact PyChrono motor demo that compares prescribed rotation and linear motors with no-vis checks?"
    precise_prompt = "Write a PyChrono motor gallery with zero gravity: a ChLinkMotorRotationSpeed at pi/2 rad/s, a ChLinkMotorRotationAngle using ChFunctionSine(0.55,0.5), a ChLinkMotorLinearPosition using ChFunctionSine(0.55,0.5), and a ChLinkMotorLinearSpeed using ChFunctionSine(1.15,0.5,pi/2). Use visible stator/rotor and guide/slider pairs, Q_ROTATE_Z_TO_X for linear motors, dt=0.002, and no-vis errors between motor state and function value."
    prefix = "pychrono_manual_gold_v2_000039"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono motor graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a comparison of prescribed motor APIs",
            "Translate rotation-speed as a motor that constrains angular velocity",
            "Translate rotation-angle as a motor that constrains angular displacement",
            "Translate linear-position and linear-speed motors as guide/slider examples",
            "Ask for no-vis checks against the ChFunction values",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono motor graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the four motor APIs and their exact ChFunction constants",
            "Use visible stator/rotor and guide/slider pairs",
            "Rotate the linear motor frame with Q_ROTATE_Z_TO_X so the motor axis is along the guide",
            "Validate speed, angle, position, and speed states against each function",
            "Report maximum errors over the no-vis run",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want a PyChrono API graph that teaches the difference between rotation-speed, rotation-angle, linear-position, and linear-speed motors. What should it contain?", think(
            "Use zero gravity so motor setpoints are easy to inspect",
            "Create one stator/rotor pair for each rotational motor",
            "Create one guide/slider pair for each linear motor",
            "Connect them with the four prescribed motor link classes",
            "Validate with GetMotorAngleDt, GetMotorAngle, GetMotorPos, and GetMotorPosDt",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for four prescribed motors with pi/2 rotation speed, sine rotation angle, sine linear position, sine linear speed, visible guide/slider geometry, correct linear motor frame orientation, and no-vis state-vs-function errors.", think(
            "Map each motor type to its own visible mini-mechanism",
            "Use ChFunctionConst for the speed motor and ChFunctionSine for the other commands",
            "Use Q_ROTATE_Z_TO_X for linear motor frames",
            "Keep collision off so contact does not hide the motor behavior",
            "Expose instantaneous state/function pairs and max errors",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC",
            "Create visible stator/rotor pairs for rotational motors",
            "Create visible guide/slider pairs for linear motors",
            "Initialize ChLinkMotorRotationSpeed and compare GetMotorAngleDt to the const function",
            "Initialize ChLinkMotorRotationAngle and compare GetMotorAngle to the sine function",
            "Initialize ChLinkMotorLinearPosition and ChLinkMotorLinearSpeed with Q_ROTATE_Z_TO_X",
            "Print state/function pairs and maximum errors in --no-vis",
            "Keep exact functions and timestep" if strength == "precise" else "Choose readable defaults that preserve the motor comparison",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe diagnostic pairs show which motors prescribe displacement and which prescribe speed.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My motor demo uses the right-looking bodies, but the sliders move on the wrong axis and the no-vis check only prints body positions. How should I repair it?", think(
        "Keep the intended motor comparison",
        "Use the specific motor class for the quantity being prescribed",
        "Orient linear motor frames so their local Z motor axis maps to the guide direction",
        "Compare motor internal state to the ChFunction command",
        "Report max error over the run",
    ) + "\n\nTargeted repair:\n- Use `ChLinkMotorRotationSpeed` for prescribed angular speed and `ChLinkMotorRotationAngle` for prescribed angle.\n- Use `ChLinkMotorLinearPosition` for prescribed slider position and `ChLinkMotorLinearSpeed` for prescribed slider velocity.\n- Initialize linear motors with `ChFramed(position, chrono.Q_ROTATE_Z_TO_X)` when the guide is along X.\n- Validate with `GetMotorAngleDt()`, `GetMotorAngle()`, `GetMotorPos()`, and `GetMotorPosDt()` against the corresponding `ChFunction.GetVal(t)`.\n- Keep visible stator/rotor and guide/slider bodies so the viewer teaches the same API distinction.", metadata))
    return records


def shaker_records() -> list[dict]:
    code = (MANUAL_DIR / "shaker_stack_curated.py").read_text(encoding="utf-8")
    title = "imposed-motion shaking table with a brick stack"
    summary = "a fixed floor carries a table constrained by ChLinkLockLock with sine Y/Z motion; a six-brick stack rests on the collision-enabled table so Bullet NSC contacts respond to the imposed shaking."
    constants = {"BRICK_COUNT": 6, "BRICK_SIZE": [0.25, 0.12, 0.12], "TABLE_SIZE": [1.0, 0.20, 1.0], "SHAKE_Y_AMPLITUDE": 0.001, "SHAKE_Z_AMPLITUDE": 0.12, "SHAKE_FREQUENCY": 1.5, "SOLVER_ITERATIONS": 70, "STEP": 0.0005}
    diagnostics = ["table_pos", "commanded_motion", "brick_count", "contact_count", "max_contacts", "top_brick_pos", "min_top_y", "max_table_abs_z", "solver_iterations"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/earthquake.py",
        "source_group": "mbs_misc",
        "domain": "shaking_table_contacts",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChContactMaterialNSC", "ChCollisionShapeBox", "ChVisualShapeBox", "ChLinkLockLock", "ChFunctionSine", "ChSolver"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 and 0.5 s no-vis runs passed; table motion follows the sine commands and the brick stack maintains active contacts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "collision_system": "BULLET", "solver_iterations": 70},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBody", "fixed": True, "collision": "box floor"},
            {"name": "table", "api": "ChBody", "collision": "1.0 x 0.2 x 1.0 box", "link": "ChLinkLockLock with imposed Y/Z motion"},
            {"name": "brick[i]", "api": "ChBody", "count": 6, "collision": "0.25 x 0.12 x 0.12 boxes", "visual": "alternating colors"},
        ],
        "links": [{"api": "ChLinkLockLock", "between": ["table", "floor"], "motion_y": "0.001*sin(2*pi*1.5*t)", "motion_z": "0.12*sin(2*pi*1.5*t)"}],
        "validation": {"equations": ["commanded table motion comes from ChFunctionSine", "max_contacts=max(system.GetNumContacts())"], "diagnostics": diagnostics},
        "simulation": {"step": 0.0005, "short_validation_duration": 0.05},
    }
    weak_prompt = "Can you make a small PyChrono shaking-table demo with a stack of bricks and contact diagnostics?"
    precise_prompt = "Write a PyChrono Bullet NSC shaking-table demo with gravity, a fixed collision floor, a 1.0 x 0.2 x 1.0 collision table, six 0.25 x 0.12 x 0.12 bricks stacked vertically, a ChLinkLockLock that imposes table motion Y=0.001*sin(2*pi*1.5*t) and Z=0.12*sin(2*pi*1.5*t), 70 solver iterations, dt=0.0005, visible boxes, and no-vis diagnostics for table motion, contacts, top-brick motion, and max table displacement."
    prefix = "pychrono_manual_gold_v2_000040"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono shaking-table graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an imposed-motion contact demo",
            "Translate ChLinkLockLock as the table constraint with prescribed Y/Z sine motion",
            "Translate the brick stack as collision-enabled bodies resting on the table",
            "Mention Bullet NSC and solver iterations for contact stability",
            "Ask for table command, contact count, max contacts, and top-brick diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono shaking-table graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve six bricks, box sizes, gravity, Bullet collision, and 70 solver iterations",
            "Use ChLinkLockLock between table and fixed floor",
            "Set MotionY and MotionZ with the two sine commands",
            "Use collision shapes and visual shapes for every physical body",
            "Validate table position, command values, contact_count, max_contacts, top brick position, and min_top_y",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a little earthquake-style shaking table with a brick stack. What objects and links should I use?", think(
            "Use ChSystemNSC with gravity and Bullet collision",
            "Create a fixed collision floor and a collision-enabled table",
            "Create a stack of visible collision bricks",
            "Constrain the table to the floor with ChLinkLockLock",
            "Attach sine ChFunction objects to MotionY and MotionZ",
            "Validate commanded table motion and contact activity",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a six-brick stack on a sine-driven table: Bullet NSC, gravity, ChLinkLockLock table-to-floor, MotionY amplitude 0.001, MotionZ amplitude 0.12, frequency 1.5 Hz, solver iterations 70, and contact/top-brick no-vis metrics.", think(
            "Map the floor, table, and bricks to collision-enabled bodies",
            "Use ChContactMaterialNSC with friction and small compliance",
            "Use ChLinkLockLock to block unwanted relative DOFs while prescribing Y/Z motion",
            "Use ChFunctionSine for both table motion components",
            "Expose table_pos, commanded_motion, contact_count, max_contacts, top_brick_pos, and min_top_y",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity, Bullet collision, and enough solver iterations",
            "Create a fixed floor and a dynamic table with matching collision and visual boxes",
            "Connect table to floor with ChLinkLockLock",
            "Set MotionY and MotionZ using ChFunctionSine commands",
            "Create six collision-enabled bricks with visible boxes",
            "Track max_contacts and min_top_y during stepping",
            "Print table position, command values, contact metrics, top-brick position, max table Z, and solver iterations",
            "Keep exact sizes, amplitudes, frequency, solver iterations, and timestep" if strength == "precise" else "Choose readable defaults that preserve the shaking-table mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe important difference from a visual animation is that the table is physically constrained by `ChLinkLockLock`, so the brick contacts respond to the imposed motion.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My shaking-table script animates a table mesh, but the bricks do not really respond to the motion in the physics. What should I repair?", think(
        "Keep the intended earthquake-style table and brick stack",
        "Make the table a collision-enabled physical body, not only a visual mesh",
        "Constrain the table to the floor with ChLinkLockLock",
        "Apply sine commands through SetMotionY and SetMotionZ",
        "Ensure bricks and table have collision shapes and contact material",
        "Validate with max_contacts, table_pos, commanded_motion, and top-brick motion",
    ) + "\n\nTargeted repair:\n- Build the floor, table, and bricks as physical bodies with collision shapes and visual shapes.\n- Connect the table to the fixed floor with `ChLinkLockLock`.\n- Use `link.SetMotionY(ChFunctionSine(...))` and `link.SetMotionZ(ChFunctionSine(...))` instead of moving only the rendered table.\n- Set gravity and Bullet collision on the system.\n- Track `max_contacts` during the no-vis loop and print the top brick position so the stack response is measurable.", metadata))
    return records


def main() -> int:
    groups = [
        ("aux_ref_pendulum_records.jsonl", aux_ref_records()),
        ("imposed_motion_functions_records.jsonl", imposed_motion_records()),
        ("motor_gallery_records.jsonl", motor_records()),
        ("shaker_stack_records.jsonl", shaker_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)

    existing: list[dict] = []
    new_sources = {r["metadata"]["source_file"] for r in new_records}
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} batch 002 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
