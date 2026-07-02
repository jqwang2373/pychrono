#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
ACCEPTED = MANUAL_DIR / "batch_001_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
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


def distance_pendulum_records() -> list[dict]:
    code = (MANUAL_DIR / "distance_constraint_pendulum_curated.py").read_text(encoding="utf-8")
    title = "single distance-constrained pendulum"
    summary = "one visible bob constrained to remain exactly 0.8 m from a fixed anchor by ChLinkDistance while gravity swings it downward."
    constants = {"LENGTH": 0.8, "MASS": 2.5, "GRAVITY": 9.81, "STEP": 0.001}
    diagnostics = ["length", "link_distance", "length_error", "bob_position", "bob_velocity", "speed"]
    source_file = "pychrono_demos/ports/single_distance_constraint_pendulum.py"
    metadata = {
        "source_file": source_file,
        "source_group": "codex_manual_review",
        "domain": "constraint_pendulum",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis run printed length_error about 1.5e-07 plus bob position and velocity",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0], "visual": "dark anchor sphere"},
            {"name": "bob", "api": "ChBodyEasySphere", "mass": 2.5, "initial_position": [0.8, 0, 0], "visual": "red pendulum bob"},
        ],
        "links": [
            {"name": "length_constraint", "api": "ChLinkDistance", "between": ["bob", "ground"], "length": 0.8, "visual": "mutable segment guide"}
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equation": "|bob-anchor| = LENGTH", "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a small PyChrono pendulum where the bob is held at a fixed distance from a ground anchor, with a visible length guide and a no-vis length-error check?"
    precise_prompt = "Build a PyChrono distance-constraint pendulum with LENGTH=0.8, MASS=2.5, gravity [0,-9.81,0], initial bob position [0.8,0,0], dt=0.001, a visible anchor/bob/length segment, and no-vis diagnostics for current distance, length error, bob position, velocity, and speed."
    prefix = "pychrono_manual_gold_v2_000016"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono distance-pendulum graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as one bob constrained by ChLinkDistance, not a spring pendulum",
            "Translate the exact constraint |bob-anchor|=L into user language",
            "Mention visible anchor, bob, and length guide",
            "Use length_error as the main headless validation metric",
            "Keep gravity-driven swing behavior in the request",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono distance-pendulum graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve LENGTH=0.8, MASS=2.5, gravity [0,-9.81,0], and dt=0.001",
            "Specify ChLinkDistance rather than ChLinkTSDA",
            "Include the initial bob position at [L,0,0]",
            "Require a visible segment guide for the distance constraint",
            "Request link distance, computed distance, length error, position, velocity, and speed",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a simple distance-constrained pendulum, not a spring pendulum. What bodies and link should I use?", think(
            "Use ChSystemNSC with gravity along -y",
            "Create fixed ground, a fixed anchor marker, and a dynamic sphere bob",
            "Add ChLinkDistance with prescribed length from bob to ground",
            "Add a mutable segment visual between anchor and bob",
            "Plan no-vis diagnostics around distance error and bob speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a PyChrono pendulum using ChLinkDistance: L=0.8, m=2.5, gravity -y, bob starts at [0.8,0,0], visible anchor and length segment, and no-vis length-error diagnostics.", think(
            "Map the bob and anchor marker to visible sphere bodies",
            "Keep the ground body abstract and fixed",
            "Use ChLinkDistance length=0.8 as the physical constraint",
            "Represent the line as visualization, not as a spring force",
            "Expose distance, link_distance, length_error, position, velocity, and speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity [0,-9.81,0]",
            "Create fixed ground and anchor marker plus a dynamic visible bob",
            "Initialize ChLinkDistance with rest length L=0.8",
            "Render the constraint with a mutable segment guide from anchor to bob",
            "Advance with --no-vis support and print |bob-anchor|-L",
            "Report bob position, velocity, and speed so constraint drift is visible",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe segment is only the visual guide; the physical constraint is `ChLinkDistance`.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A pendulum example was implemented with a stiff spring and a rod visual, but I actually need an exact fixed-length pendulum. How should I repair it?", think(
        "Keep the intended one-bob pendulum with fixed length",
        "Replace the spring-damper physics with ChLinkDistance",
        "Keep the segment as a visual guide only",
        "Use the equation |bob-anchor|=L as the validation target",
        "Add --no-vis distance and length-error diagnostics",
    ) + "\n\nTargeted repair:\n- Replace the `ChLinkTSDA` spring with `ChLinkDistance` initialized to `LENGTH=0.8`.\n- Keep the fixed anchor marker and dynamic visible bob.\n- Draw a segment from anchor to bob so the exact length constraint can be inspected.\n- Do not use spring force as the validation metric; use `length_error = |bob-anchor|-L`.\n- In `--no-vis`, print current distance, link distance, length error, bob position, velocity, and speed.", metadata))
    return records


def controlled_double_pendulum_records() -> list[dict]:
    code = (MANUAL_DIR / "controlled_double_pendulum_curated.py").read_text(encoding="utf-8")
    title = "angle-motor controlled double pendulum"
    summary = "two visible rigid links connected by angle motors: the first tracks an absolute sinusoidal angle and the second tracks a relative sinusoidal angle with opposite sign."
    constants = {"LENGTH": 1.0, "WIDTH": 0.055, "MASS": 1.0, "GRAVITY": 9.81, "OMEGA": 0.5, "STEP": 0.001}
    diagnostics = ["motor_count", "phi0", "relative_angle", "desired_angles", "angle_errors", "tip_position"]
    source_file = "pychrono_demos/ports/angle_motor_controlled_double_pendulum.py"
    metadata = {
        "source_file": source_file,
        "source_group": "codex_manual_review",
        "domain": "controlled_multibody",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkMotorRotationAngle", "ChFunctionSine", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis run printed two angle motors, tracked angles, errors around 1.5e-07, and tip position",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "support_marker", "api": "ChBodyEasySphere", "fixed": True, "position": [-0.5, 0, 0]},
            {"name": "upper_link", "api": "ChBodyEasyBox", "mass": 1.0, "size": [1.0, 0.055, 0.055], "visual": "blue link with end markers"},
            {"name": "lower_link", "api": "ChBodyEasyBox", "mass": 1.0, "size": [1.0, 0.055, 0.055], "visual": "red link with end markers"},
            {"name": "reference_plate", "api": "ChBodyEasyBox", "fixed": True, "visual": "translucent planar reference"},
        ],
        "links": [
            {"name": "absolute_angle_motor", "api": "ChLinkMotorRotationAngle", "between": ["upper_link", "ground"], "function": "+0.5*pi*sin(0.5*pi*t)"},
            {"name": "relative_angle_motor", "api": "ChLinkMotorRotationAngle", "between": ["lower_link", "upper_link"], "function": "-0.5*pi*sin(0.5*pi*t)"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["phi0_ref=+0.5*pi*sin(OMEGA*pi*t)", "rel_ref=-0.5*pi*sin(OMEGA*pi*t)"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a PyChrono controlled double pendulum with two visible links, angle motors at the base and middle joint, and a no-vis report comparing the joint angles to their sinusoidal targets?"
    precise_prompt = "Write a PyChrono two-link controlled pendulum with LENGTH=1.0, WIDTH=0.055, MASS=1.0, gravity [0,-9.81,0], dt=0.001, ChLinkMotorRotationAngle at the base and between links, target angles +0.5*pi*sin(0.5*pi*t) and -0.5*pi*sin(0.5*pi*t), visible link-end markers, and no-vis angle-error plus tip diagnostics."
    prefix = "pychrono_manual_gold_v2_000017"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono controlled-pendulum graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a controlled two-link mechanism, not a passive revolute double pendulum",
            "Translate the two ChLinkMotorRotationAngle joints into user language",
            "Mention absolute and relative sinusoidal target angles",
            "Keep visible bars, joint markers, and reference plate in the request",
            "Ask for no-vis angle tracking and tip-position diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono controlled-pendulum graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve link length, width, mass, gravity, omega, and time step",
            "Specify one base angle motor and one relative angle motor",
            "Keep the two target functions with opposite signs",
            "Require visible link end markers so the joints are readable",
            "Request phi0, relative angle, desired values, errors, and tip position",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want a PyChrono API plan for a double pendulum where motors prescribe the base and relative joint angles. What should the object graph look like?", think(
            "Use ChSystemNSC with two box links and fixed ground",
            "Add ChLinkMotorRotationAngle at the base joint",
            "Add another ChLinkMotorRotationAngle between the two links",
            "Drive both motors with ChFunctionSine functions of opposite signs",
            "Plan diagnostics for actual angles, desired angles, errors, and tip position",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a controlled two-link pendulum using ChLinkMotorRotationAngle: length 1 m, mass 1 kg links, base target +0.5*pi*sin(0.5*pi*t), relative target -0.5*pi*sin(0.5*pi*t), visible markers, and no-vis angle error checks.", think(
            "Map each rigid link to ChBodyEasyBox with marker visuals",
            "Place the base motor between upper link and ground",
            "Place the relative motor between lower and upper link",
            "Represent the sinusoidal targets as ChFunctionSine",
            "Expose motor count, angle errors, and tip location in validation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity and two visible rigid links",
            "Add support marker, translucent plane, and endpoint markers for visual clarity",
            "Use ChLinkMotorRotationAngle at the base for absolute angle control",
            "Use a second ChLinkMotorRotationAngle between links for relative control",
            "Set ChFunctionSine targets matching +/-0.5*pi*sin(0.5*pi*t)",
            "In --no-vis, compute yaw angles, target errors, motor count, and tip position",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis is a prescribed-angle motor demo; the diagnostics check tracking error rather than passive energy.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A controlled double pendulum record accidentally used free revolute joints, so the links just swing under gravity and never track the requested angles. How should I repair it?", think(
        "Keep the intended two-link controlled pendulum",
        "Replace passive revolute joints with ChLinkMotorRotationAngle",
        "Use one motor for the absolute base angle and one for the relative joint angle",
        "Drive them with opposite-sign sinusoidal targets",
        "Validate by comparing actual yaw and relative yaw to the targets",
    ) + "\n\nTargeted repair:\n- Use `ChLinkMotorRotationAngle` instead of passive `ChLinkLockRevolute` joints.\n- Attach the first motor between the upper link and ground at the base pivot.\n- Attach the second motor between the lower link and upper link at the middle joint.\n- Set target functions `+0.5*pi*sin(0.5*pi*t)` and `-0.5*pi*sin(0.5*pi*t)`.\n- Keep visible link markers and print actual angles, desired angles, errors, motor count, and tip position in `--no-vis`.", metadata))
    return records


def user_force_records() -> list[dict]:
    code = (MANUAL_DIR / "cartesian_spring_damper_user_function_curated.py").read_text(encoding="utf-8")
    title = "nonlinear user-force spring-damper replay"
    summary = "a 1D mass point whose x displacement is advanced with an explicit midpoint integrator under load 80 N and nonlinear user force 0.5*k*q^2 + 10*sign(v)."
    constants = {
        "LENGTH": 0.5,
        "MASS": 1.6,
        "STIFFNESS": 4000.0,
        "LOAD": 80.0,
        "INITIAL_DISPLACEMENT": -0.08,
        "INITIAL_VELOCITY": 1.0,
        "SOURCE_STEP": 1.0e-5,
        "STEP": 0.001,
    }
    diagnostics = ["displacement", "x", "velocity", "user_force", "load", "total_force", "acceleration"]
    source_file = "pychrono_demos/ports/cartesian_spring_damper_user_force_replay.py"
    metadata = {
        "source_file": source_file,
        "source_group": "codex_manual_review",
        "domain": "nonlinear_spring_replay",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeLine", "ChVisualShapeSegment", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis run printed nonlinear user force, total force, displacement, velocity, and acceleration",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "wall, rest marker, and rail"},
            {"name": "anchor", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0]},
            {"name": "mass", "api": "ChBodyEasySphere", "fixed": True, "replayed_position": "x=LENGTH+q(t)", "visual": "blue sphere"},
        ],
        "links": [
            {"name": "visual_spring", "api": "ChLinkTSDA", "rest_length": 0.5, "stiffness": 0.0, "damping": 0.0, "visual": "coil analogue"}
        ],
        "force_model": {
            "equations": ["F_user = 0.5*k*q^2 + 10*sign(v)", "a = (LOAD - F_user)/MASS"],
            "integrator": "explicit midpoint with SOURCE_STEP=1e-5",
        },
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono demo that replays a 1D mass under a nonlinear user-defined spring force, with a visible coil, load arrow, and a no-vis printout of the force balance?"
    precise_prompt = "Write a PyChrono Cartesian user-force spring replay with LENGTH=0.5, MASS=1.6, k=4000, LOAD=80, q0=-0.08, v0=1.0, source substep=1e-5, display dt=0.001, force law F_user=0.5*k*q^2+10*sign(v), visible mass/anchor/coil/load arrow, and no-vis displacement, velocity, user_force, total_force, and acceleration diagnostics."
    prefix = "pychrono_manual_gold_v2_000018"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono nonlinear user-force graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a replay of a nonlinear user force, not a normal linear TSDA spring",
            "Translate F_user=0.5*k*q^2+10*sign(v) into the request",
            "Mention the coil as a visual analogue for inspection",
            "Keep the constant load arrow and nonlinear-force indicator",
            "Ask for no-vis force balance and acceleration diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono nonlinear user-force graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve LENGTH=0.5, MASS=1.6, k=4000, LOAD=80, q0=-0.08, v0=1.0, and SOURCE_STEP=1e-5",
            "State that the mass position is replayed from an explicit midpoint integration",
            "Keep ChLinkTSDA as a zero-stiffness visual analogue, not the physics source",
            "Require visible coil, load arrow, and force indicator",
            "Request displacement, velocity, user force, total force, and acceleration",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a 1D mass replay driven by a nonlinear user force rather than a built-in linear spring. Can you outline it?", think(
            "Use ChSystemNSC with gravity disabled",
            "Create fixed visual bodies for ground, anchor, rail, and replayed mass",
            "Represent the coil with ChLinkTSDA/ChVisualShapeSpring but set coefficients to zero",
            "Integrate q and v externally with the user force law",
            "Plan diagnostics for force balance and acceleration",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a PyChrono replay where q is integrated with F_user=0.5*k*q^2+10*sign(v), a=(80-F_user)/1.6, q0=-0.08, v0=1.0, source step 1e-5, visible coil/load arrow, and no-vis force diagnostics.", think(
            "Map the visual mechanism separately from the nonlinear force model",
            "Use a visible mass body whose position is updated to x=L+q",
            "Keep the TSDA link as a visual analogue with ChVisualShapeSpring",
            "Use explicit midpoint integration for q and v",
            "Expose user_force, total_force, acceleration, displacement, and velocity",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC for visualization and timing",
            "Create fixed visual ground, anchor, rail, and a replayed visible mass body",
            "Define F_user=0.5*k*q^2+10*sign(v) and a=(LOAD-F_user)/MASS",
            "Integrate q and v with an explicit midpoint substep",
            "Render a coil analogue, load arrow, and nonlinear-force indicator",
            "Print displacement, x, velocity, user_force, total_force, and acceleration in --no-vis",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe important distinction is that the nonlinear equation drives the replay; the TSDA link is only the coil visual analogue.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A user-force spring example was simplified into a normal linear TSDA spring, so it lost the nonlinear force law and the force-balance diagnostics. How should I repair it?", think(
        "Keep the intended nonlinear user-force replay",
        "Restore F_user=0.5*k*q^2+10*sign(v)",
        "Integrate q and v explicitly rather than letting a linear TSDA define the physics",
        "Keep coil and load visuals for inspection",
        "Validate with user_force, total_force, acceleration, displacement, and velocity",
    ) + "\n\nTargeted repair:\n- Restore `F_user = 0.5*k*q*q + 10*sign(v)` and `a = (LOAD - F_user)/MASS`.\n- Integrate the scalar q/v state with a small explicit midpoint substep.\n- Update the visible mass position to `x = LENGTH + q`.\n- Keep a coil visual, but do not replace the nonlinear law with ordinary `ChLinkTSDA` stiffness.\n- In `--no-vis`, print displacement, velocity, `user_force`, `total_force`, and acceleration.", metadata))
    return records


def main() -> None:
    groups = [
        ("distance_constraint_pendulum_records.jsonl", distance_pendulum_records()),
        ("controlled_double_pendulum_records.jsonl", controlled_double_pendulum_records()),
        ("cartesian_spring_damper_user_function_records.jsonl", user_force_records()),
    ]
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)

    new_records = [item for _filename, rows in groups for item in rows]
    new_sources = {item["metadata"]["source_file"] for item in new_records}
    existing = []
    if ACCEPTED.exists():
        for line in ACCEPTED.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"].get("source_file") not in new_sources:
                existing.append(item)
    write_jsonl(ACCEPTED, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} accepted records")


if __name__ == "__main__":
    main()
