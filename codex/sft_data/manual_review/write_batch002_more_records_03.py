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
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def universal_joint_records() -> list[dict]:
    code = (MANUAL_DIR / "universal_joint_curated.py").read_text(encoding="utf-8")
    title = "bent universal-joint shaft speed transfer"
    summary = "an input shaft driven by an angle motor transmits rotation through a ChLinkUniversal to a second shaft held by a cylindrical support at a 30 degree bend angle."
    constants = {"HALF_LENGTH": 2.0, "BEND_ANGLE": "pi/6", "INPUT_SPEED": 1.0, "STEP": 0.001}
    diagnostics = ["input_angle", "bend_angle", "omega1_z", "omega2_z", "ratio", "expected_ratio", "ratio_error"]
    metadata = {
        "source_file": "pychrono_demos/mbs/universal_joint/universal_joint_simulation.py",
        "source_group": "mbs_universal_joint",
        "domain": "shaft_coupling",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkMotorRotationAngle", "ChFunctionRamp", "ChLinkLockCylindrical", "ChLinkUniversal", "ChVisualShapeBox", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis passed; 0.5 and 1.0 s runs show changing output/input speed ratio for a 30 degree universal joint."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two gray shaft supports"},
            {"name": "input_shaft", "api": "ChBody", "mass": 1.0, "position": [0, 0, -2], "visual": "red shaft and cross pin"},
            {"name": "output_shaft", "api": "ChBody", "mass": 1.0, "bend_angle": "pi/6 about global X", "visual": "blue shaft and cross pin"},
        ],
        "links": [
            {"name": "input_angle_motor", "api": "ChLinkMotorRotationAngle", "angle_function": "ChFunctionRamp(0,1)", "between": ["ground", "input_shaft"]},
            {"name": "output_cylindrical_support", "api": "ChLinkLockCylindrical", "between": ["ground", "output_shaft"]},
            {"name": "central_universal_joint", "api": "ChLinkUniversal", "between": ["input_shaft", "output_shaft"]},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["theta=t for ramp slope 1", "output/input speed ratio changes with theta and bend angle"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono universal-joint demo where a driven input shaft turns a bent output shaft, and print a no-vis speed-ratio check?"
    precise_prompt = "Write a PyChrono universal joint shaft demo with half-length 2, bend angle pi/6, zero gravity, a ChLinkMotorRotationAngle using a ramp angle at 1 rad/s on the input shaft, a cylindrical support on the output shaft, a ChLinkUniversal at the center, visible shaft/cross-pin geometry, dt=0.001, and no-vis omega ratio diagnostics."
    prefix = "pychrono_manual_gold_v2_000027"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono universal-joint graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as rotational speed transfer through a bent shaft coupling",
            "Translate the angle motor as the driven input shaft",
            "Mention the cylindrical support on the output shaft and the central universal joint",
            "Keep the visible red and blue shafts plus cross pins in the request",
            "Ask for output/input speed ratio diagnostics in no-vis mode",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono universal-joint graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve half-length 2, bend angle pi/6, zero gravity, and ramp slope 1 rad/s",
            "Require ChLinkMotorRotationAngle for the input shaft",
            "Require ChLinkLockCylindrical on the output shaft and ChLinkUniversal between shafts",
            "Use local shaft angular velocities to compute omega2/omega1",
            "Request input_angle, omega1_z, omega2_z, ratio, expected_ratio, and ratio_error",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a universal joint: a motorized input shaft, a bent output shaft, and a speed-ratio check. What should it contain?", think(
            "Use ChSystemNSC with gravity disabled",
            "Create fixed supports and two visible shaft bodies",
            "Drive the input shaft with ChLinkMotorRotationAngle and ChFunctionRamp",
            "Hold the output shaft with ChLinkLockCylindrical and connect shafts with ChLinkUniversal",
            "Validate by comparing local z angular velocities and ratio variation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for two shafts with half-length 2 and bend angle pi/6, an input angle motor ramping at 1 rad/s, an output cylindrical support, a central universal joint, and no-vis omega ratio diagnostics.", think(
            "Map ground supports, input shaft, and output shaft to visible bodies",
            "Map the input drive to ChLinkMotorRotationAngle with a ramp function",
            "Map the output support to ChLinkLockCylindrical at the bent shaft end",
            "Map the center coupling to ChLinkUniversal",
            "Expose bend angle, input angle, shaft angular velocities, speed ratio, and ratio error",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with fixed support visuals",
            "Create a red input shaft and a blue output shaft at a pi/6 bend angle",
            "Drive the input shaft with ChLinkMotorRotationAngle and ChFunctionRamp(0,1)",
            "Constrain the output shaft end with ChLinkLockCylindrical",
            "Connect the two shafts at the center using ChLinkUniversal",
            "Read local z angular velocities from both shafts",
            "Print input angle, bend angle, omega ratio, expected ratio, and ratio error in --no-vis",
            "Keep exact shaft length, bend angle, and ramp speed constants" if strength == "precise" else "Choose readable defaults that preserve the universal-joint speed-transfer mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe diagnostic is not constant-speed equality; for a bent universal joint the output/input speed ratio changes with phase.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A universal-joint demo shows two bent shafts, but they are only visual bodies and there is no actual ChLinkUniversal or output speed diagnostic. How should I repair it?", think(
        "Keep the intended bent shaft coupling",
        "Use an angle motor to drive the input shaft rather than manually spinning visuals",
        "Add a ChLinkUniversal at the shaft intersection",
        "Support the output shaft with ChLinkLockCylindrical",
        "Validate by printing local shaft angular velocities and output/input ratio",
    ) + "\n\nTargeted repair:\n- Add `ChLinkMotorRotationAngle` with a ramp function on the input shaft.\n- Add `ChLinkLockCylindrical` between ground and the bent output shaft.\n- Add `ChLinkUniversal` between the two shafts at the central coupling frame.\n- Keep red/blue shaft and cross-pin visuals so the joint orientation is inspectable.\n- Add `--no-vis` diagnostics for `omega1_z`, `omega2_z`, `ratio`, and `ratio_error`.", metadata))
    return records


def planar_spring_records() -> list[dict]:
    code = (MANUAL_DIR / "planar_spring_curated.py").read_text(encoding="utf-8")
    title = "planar-constrained body with TSDA spring"
    summary = "an orange box is constrained by ChLinkLockPlanar to move in the xy plane while a real ChLinkTSDA spring-damper connects it to an elevated ground anchor."
    constants = {"SPRING_K": 100.0, "SPRING_C": 5.0, "REST_LENGTH": 1.9, "GROUND_ANCHOR": [0, 0, 2], "INITIAL_BODY_POS": [-1.25, -0.75, 0.1], "STEP": 0.005}
    diagnostics = ["pos", "xy_speed", "omega", "spring_length", "spring_force", "max_plane_error", "max_spring_force"]
    metadata = {
        "source_file": "pychrono_demos/mbs/sliding_body_plannar_constraints/sliding_body_plannar_constraint.py",
        "source_group": "mbs_planar_constraint",
        "domain": "planar_constraint_spring",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPlanar", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSphere", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis passed; 0.5 and 1.0 s checks show bounded plane error and real spring force."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray xy guide plate"},
            {"name": "sliding_body", "api": "ChBodyEasyBox", "initial_position": [-1.25, -0.75, 0.1], "initial_omega": [0.1, 0.1, 0.1], "visual": "orange box"},
        ],
        "links": [
            {"name": "xy_plane_constraint", "api": "ChLinkLockPlanar", "between": ["ground_plate", "sliding_body"], "plane_normal": "global Z"},
            {"name": "spring_to_anchor", "api": "ChLinkTSDA", "between": ["ground_plate", "sliding_body"], "ground_anchor": [0, 0, 2], "rest_length": 1.9, "stiffness": 100.0, "damping": 5.0, "visual": "blue coil"},
        ],
        "simulation": {"step": 0.005, "short_validation_duration": 0.05},
        "validation": {"equations": ["F=-k*(length-L0)-c*v", "planar constraint keeps z offset nearly constant"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono planar-constraint demo where a box slides on an xy plate while a real spring-damper pulls it from an elevated anchor?"
    precise_prompt = "Write a PyChrono planar spring demo with zero gravity, a fixed 3x2 plate, a 0.5 m orange box initially at (-1.25,-0.75,0.1) with local angular velocity (0.1,0.1,0.1), a ChLinkLockPlanar xy constraint, a ChLinkTSDA from ground anchor (0,0,2) to the body with k=100 c=5 L0=1.9, coil visualization, dt=0.005, and no-vis spring/plane-error diagnostics."
    prefix = "pychrono_manual_gold_v2_000028"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono planar-spring graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a planar constraint plus a real TSDA spring-damper",
            "Translate ChLinkLockPlanar as keeping the body on the xy guide plane",
            "Mention that the spring is a physical ChLinkTSDA and should render as a coil",
            "Keep the elevated ground anchor and orange sliding body in the request",
            "Ask for spring force, spring length, and plane-error no-vis diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono planar-spring graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve body size, initial position, initial angular velocity, and zero gravity",
            "Require ChLinkLockPlanar with global-Z plane normal",
            "Require ChLinkTSDA from ground anchor (0,0,2) to body center with k=100 c=5 L0=1.9",
            "Render the spring as ChVisualShapeSpring, not as a straight rod",
            "Request position, xy_speed, omega, spring length, spring force, and max_plane_error",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a body constrained to a plane and pulled by a real spring-damper from an overhead anchor. What should it include?", think(
            "Use ChSystemNSC with gravity disabled",
            "Create a fixed plate and one dynamic visible box",
            "Constrain the box with ChLinkLockPlanar",
            "Connect the box to the elevated ground anchor with ChLinkTSDA and a coil visual",
            "Validate with plane error, spring length, spring force, and xy speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a planar constrained 0.5 m box at (-1.25,-0.75,0.1), an xy ChLinkLockPlanar constraint, a TSDA to ground anchor (0,0,2) with k=100 c=5 L0=1.9, coil visual, and spring/plane diagnostics.", think(
            "Map the plate and orange box to ChBodyEasyBox bodies",
            "Use ChLinkLockPlanar to remove out-of-plane motion",
            "Use ChLinkTSDA for the elevated-anchor spring-damper",
            "Add ChVisualShapeSpring and an anchor marker for readable visualization",
            "Expose body position, xy speed, angular velocity, spring length/force, and max plane error",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with a fixed plate and visible orange box",
            "Initialize the box at (-1.25,-0.75,0.1) with local angular velocity",
            "Attach ChLinkLockPlanar so the box remains on the xy plane",
            "Attach ChLinkTSDA from ground anchor (0,0,2) to the body center",
            "Set k=100, c=5, L0=1.9 and render the TSDA as a coil spring",
            "Track plane error, xy speed, spring length, spring force, and maximum spring force",
            "Print concise diagnostics in --no-vis",
            "Keep exact geometry, spring, and step constants" if strength == "precise" else "Choose readable defaults that preserve the planar-spring mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe spring is a real `ChLinkTSDA` with coil visualization; the planar constraint is what prevents the body from leaving the guide plane.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A planar sliding-body example has a spring drawn between the plate and box, but it is only a visual line and the body is not actually constrained to the xy plane. How should I repair it?", think(
        "Keep the intended sliding body on a plane",
        "Add ChLinkLockPlanar between the ground plate and the body",
        "Replace the visual-only line with a ChLinkTSDA using k/c/rest length",
        "Render the TSDA with ChVisualShapeSpring so it looks like a spring",
        "Validate with spring force and max_plane_error diagnostics",
    ) + "\n\nTargeted repair:\n- Add `ChLinkLockPlanar` with a frame whose normal is global Z.\n- Create a real `ChLinkTSDA` from the elevated ground anchor to the body center.\n- Set `spring.SetSpringCoefficient(100)`, `spring.SetDampingCoefficient(5)`, and `spring.SetRestLength(1.9)`.\n- Attach `ChVisualShapeSpring` to the TSDA instead of using a rod or line-only visual.\n- Add `--no-vis` diagnostics for body position, spring length, spring force, and maximum plane error.", metadata))
    return records


def main() -> int:
    groups = [
        ("universal_joint_records.jsonl", universal_joint_records()),
        ("planar_spring_records.jsonl", planar_spring_records()),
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
