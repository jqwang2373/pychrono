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
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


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


def oscillator_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000129"
    diagnostics = ["count", "driver", "driver_vel", "first_disp", "middle_disp", "last_disp", "max_abs_displacement", "end_spring_length", "end_spring_force", "max_spring_force", "rest", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/n_mass_oscillator.py",
        "source_group": "ports",
        "domain": "base_driven_n_mass_oscillator",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"N": 12, "MASS": 1.0, "K": 800.0, "D": 2.0, "REST": 0.22, "DRIVE_AMPLITUDE": 0.12, "DRIVE_FREQ": 3.55, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "base-driven n-mass oscillator chain",
        "mechanism_summary": "Twelve 1 kg spheres are connected by coil-rendered ChLinkTSDA springs and driven from the right by a fixed harmonic base body.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with driver, displacement, spring length, and spring-force diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "left_anchor", "api": "ChBody", "fixed": True}, {"name": "masses", "api": "ChBodyEasySphere", "count": 12, "mass_each": 1.0, "spacing": 0.22}, {"name": "driver", "api": "ChBodyEasyBox", "fixed": True, "motion": "x=x0+0.12*sin(3.55*t)"}],
        "links": [{"api": "ChLinkTSDA", "count": 13, "rest_length": 0.22, "k": 800, "c": 2, "visual": "coil"}],
        "validation": {"equations": ["x_driver=A*sin(omega*t)", "disp_i=x_i-(i+1)*REST", "F=-k(L-L0)-c*dL/dt"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono chain oscillator with a dozen masses, coil springs, and a moving base on the right?"
    precise_prompt = "Write a PyChrono n-mass oscillator with zero gravity, 12 visible 1 kg spheres spaced by 0.22 m, 13 ChLinkTSDA springs with rest length 0.22, k=800 N/m, c=2 Ns/m, a fixed right driver box whose x motion is 0.12*sin(3.55*t), coil visuals on every spring, dt=0.001, and no-vis diagnostics for driver displacement/velocity, first/middle/last mass displacement, max displacement, end-spring length/force, max spring force, rest length, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this oscillator API graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a base-driven mass-spring chain", "Preserve twelve masses and thirteen TSDA connectors", "Use the harmonic driver x=A*sin(omega*t)", "Require coil visuals, not rods, for every spring", "Ask for displacement and spring-force diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this oscillator graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve N=12, mass=1, rest=0.22, k=800, c=2, A=0.12, and omega=3.55", "Create ChBodyEasySphere masses in a line", "Attach ChLinkTSDA connectors between neighbors and to the driver", "Move the fixed driver body each step with position and velocity", "Validate first, middle, last displacement and end spring force") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a base-driven chain of spring-mass oscillators.", think("Use ChSystemNSC with zero gravity", "Use visible spheres for the masses", "Use ChLinkTSDA for the internal and driver springs", "Use a fixed driver body with prescribed harmonic motion", "Report displacements and spring-force diagnostics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for 12 masses, rest spacing 0.22, TSDA k=800 c=2, and a right base motion 0.12*sin(3.55*t).", think("Map each mass to ChBodyEasySphere", "Map the right base to a fixed ChBodyEasyBox", "Map the springs to ChLinkTSDA plus ChVisualShapeSpring", "Map the driver velocity to A*omega*cos(omega*t)", "Map no-vis checks to driver, mass displacements, and spring force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create fixed left anchor, 12 visible spheres, and a fixed driver box", "Connect each neighbor with ChLinkTSDA", "Attach ChVisualShapeSpring to every TSDA", "Update driver position and velocity from x=A*sin(omega*t)", "Track mass displacements relative to rest positions", "Print driver, first/middle/last displacement, spring force, and counts") + "\n\n" + code_answer("base_driven_n_mass_oscillator_curated.py", "weak") + "\n\nThe driver is a real fixed body whose position and velocity are updated before each dynamics step, so the final TSDA sees base motion.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact chain count, mass, spacing, stiffness, damping, amplitude, frequency, and timestep", "Initialize masses at (i+1)*REST", "Create one TSDA to ground, neighbor TSDAs, and one final TSDA to the driver", "Render every spring as a coil", "Advance driver motion before stepping", "Compute displacements x_i-(i+1)*REST", "Print all requested driver, displacement, force, and count diagnostics") + "\n\n" + code_answer("base_driven_n_mass_oscillator_curated.py", "precise") + "\n\nThis code keeps the physical signal in the spring links while making the headless output compact enough for validation.", metadata),
        record(prefix, 7, "repair", "mixed", "My oscillator example moves the last mass directly and only draws lines between bodies. What should I repair?", think("Keep the intended model as a chain of dynamic masses", "Add ChLinkTSDA between masses and to the driver", "Use a separate fixed driver body for prescribed base motion", "Render all TSDAs as ChVisualShapeSpring coils", "Validate driver motion, mass displacements, and spring forces") + "\n\nTargeted repair:\n- Do not prescribe the last mass position directly; move a separate fixed driver body.\n- Connect the masses with real `ChLinkTSDA` springs using `k=800`, `c=2`, and `rest_length=0.22`.\n- Add `ChVisualShapeSpring` to every spring link.\n- Print first/middle/last displacement and end-spring force in `--no-vis`.", metadata),
    ]


def revolute_chain_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000130"
    diagnostics = ["last_pos", "tip", "joint_gaps", "max_joint_gap", "links", "joints", "bodies", "chrono_links"]
    metadata = {
        "source_file": "pychrono_demos/ports/revolute_joint_chain.py",
        "source_group": "ports",
        "domain": "global_axis_revolute_joint_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "QuatFromAngleAxis", "TransformPointLocalToParent"],
        "constants": {"LENGTH": 0.4, "WIDTH": 0.1, "AXES": [[0, 0, 1], [1, 1, 1], [1, 0, 0], [0, 0, 1]], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "four-link chain with global-axis revolute joints",
        "mechanism_summary": "Four rectangular links are connected under gravity by revolute joints whose axes are specified in global coordinates, including a diagonal (1,1,1) axis.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with joint closure gaps and tip-position diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "links", "api": "ChBodyEasyBox", "count": 4, "size": [0.4, 0.1, 0.1], "visual": "blue boxes"}], "links": [{"api": "ChLinkLockRevolute", "count": 4, "axes": [[0, 0, 1], [1, 1, 1], [1, 0, 0], [0, 0, 1]]}], "validation": {"equations": ["joint_gap=||child_root-parent_tip||", "joint frame z-axis aligned to requested global axis"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a PyChrono four-link chain with revolute joints whose axes are given in the global frame, and print joint closure errors?"
    precise_prompt = "Write a PyChrono four-link revolute-chain demo with gravity (0,-9.81,0), four visible 0.4 by 0.1 by 0.1 m boxes, initial link directions x, -z, +y, +x, revolute joint axes (0,0,1), (1,1,1), (1,0,0), and (0,0,1), joint markers, dt=0.001, and no-vis diagnostics for last link position, end tip position, each joint closure gap, maximum joint gap, link count, joint count, body count, and Chrono link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this revolute-chain graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a four-link global-axis revolute chain", "Preserve link geometry and the four global joint axes", "Use ChLinkLockRevolute at each joint point", "Add visible boxes and joint markers", "Ask for closure-gap diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this revolute-chain graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 0.4, width 0.1, gravity, directions, and axes", "Build joint frames by rotating local z onto each requested global axis", "Use ChBodyEasyBox links", "Measure child root to parent tip gaps", "Require max_joint_gap and body/link counts") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a short chain of revolute joints with global axes.", think("Use ChSystemNSC with gravity", "Use ChBodyEasyBox for each link", "Use ChLinkLockRevolute for each joint", "Orient each joint frame from global axis data", "Report joint gap and tip diagnostics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for four 0.4 m links with revolute axes z, (1,1,1), x, and z.", think("Map the axis list to normalized ChVector3d values", "Map frame construction to QuatFromAngleAxis", "Map link directions to body pose rotations", "Map each connector to ChLinkLockRevolute", "Map validation to child-root and parent-tip closure") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity", "Create four visible rectangular links in the requested directions", "Construct each joint frame so its z-axis matches the global axis", "Initialize ChLinkLockRevolute between child and parent", "Add small fixed joint markers", "Measure root-to-parent-tip closure for every joint", "Print last link pose, tip, gaps, max gap, and counts") + "\n\n" + code_answer("revolute_joint_chain_curated.py", "weak") + "\n\nThe joint gaps make this more than a visual chain: they check that the revolute closures remain tight.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link length, width, directions, axes, gravity, and timestep", "Use body rotations that align local x with each link direction", "Use QuatFromAngleAxis to orient global-axis joint frames", "Initialize four ChLinkLockRevolute constraints", "Compute each child root from local (-L/2,0,0)", "Compare to ground pivot or parent tip", "Print max_joint_gap and chain counts") + "\n\n" + code_answer("revolute_joint_chain_curated.py", "precise") + "\n\nThis is a compact example of using global-axis data to build Chrono revolute frames.", metadata),
        record(prefix, 7, "repair", "mixed", "My revolute-chain code puts boxes end-to-end but never creates joint frames from the requested global axes. What should I repair?", think("Keep the intended model as a constrained revolute chain", "Normalize each requested global joint axis", "Rotate the joint frame z-axis onto that axis", "Use ChLinkLockRevolute rather than visual-only alignment", "Validate child-root to parent-tip gaps") + "\n\nTargeted repair:\n- Build a `ChFramed` for each joint whose local z-axis matches the requested global axis.\n- Add `ChLinkLockRevolute` between each child link and its parent at the joint point.\n- Add visible joint markers so the axis locations are inspectable.\n- Print per-joint closure gaps and `max_joint_gap` in `--no-vis`.", metadata),
    ]


def prismatic_chain_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000131"
    diagnostics = ["last_pos", "lateral_errors", "slides", "max_lateral_error", "max_abs_slide", "links", "joints", "bodies", "chrono_links"]
    metadata = {
        "source_file": "pychrono_demos/ports/prismatic_joint_chain.py",
        "source_group": "ports",
        "domain": "global_axis_prismatic_joint_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "QuatFromAngleAxis", "TransformPointLocalToParent"],
        "constants": {"LENGTH": 0.4, "WIDTH": 0.1, "AXES": [[0, 0, 1], [1, 1, 1], [1, 0, 0], [0, 0, 1]], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "four-link chain with global-axis prismatic joints",
        "mechanism_summary": "Four rectangular links are connected by prismatic joints whose allowed sliding axes are specified in global coordinates, with lateral constraint error checked separately from axial slide.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with per-joint lateral error and axial slide diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "links", "api": "ChBodyEasyBox", "count": 4, "size": [0.4, 0.1, 0.1], "visual": "red boxes"}], "links": [{"api": "ChLinkLockPrismatic", "count": 4, "axes": [[0, 0, 1], [1, 1, 1], [1, 0, 0], [0, 0, 1]]}], "validation": {"equations": ["delta=child_root-parent_tip", "lateral_error=||delta-axis*(delta.axis)||", "slide=delta.axis"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono four-link prismatic chain where each slider axis is defined in global coordinates?"
    precise_prompt = "Write a PyChrono prismatic-chain demo with gravity (0,-9.81,0), four visible 0.4 by 0.1 by 0.1 m boxes, initial link directions x, -z, +y, +x, ChLinkLockPrismatic joint axes (0,0,1), (1,1,1), (1,0,0), and (0,0,1), joint markers, dt=0.001, and no-vis diagnostics for last link position, per-joint lateral errors, per-joint axial slides, maximum lateral error, maximum slide magnitude, link count, joint count, body count, and Chrono link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this prismatic-chain graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a global-axis prismatic chain", "Use ChLinkLockPrismatic for sliders", "Preserve the four axis vectors", "Separate lateral constraint error from allowed axial slide", "Ask for slide and lateral-error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this prismatic-chain graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve the link geometry, directions, gravity, timestep, and axes", "Construct joint frames by aligning local z to each global axis", "Use ChLinkLockPrismatic, not revolute joints", "Compute delta, axial slide, and lateral error", "Require max_lateral_error and max_abs_slide") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a chain of prismatic joints with global slider axes.", think("Use ChSystemNSC with gravity", "Use ChBodyEasyBox for the links", "Use ChLinkLockPrismatic for each slider", "Orient frames from global axis vectors", "Report axial slides and lateral constraint errors") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for four prismatic joints with axes z, (1,1,1), x, and z.", think("Map axis vectors to normalized ChVector3d", "Map frame orientation to QuatFromAngleAxis", "Map connectors to ChLinkLockPrismatic", "Map allowed motion to slide=delta dot axis", "Map constraint check to lateral_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity", "Create four visible red box links", "Build each joint frame from the requested global axis", "Initialize ChLinkLockPrismatic between child and parent", "Add visible joint markers", "Compute delta from child root to parent tip", "Print lateral errors, axial slides, max values, and counts") + "\n\n" + code_answer("prismatic_joint_chain_curated.py", "weak") + "\n\nThe no-vis output distinguishes the allowed slide coordinate from unwanted lateral drift.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link geometry, axes, directions, gravity, and timestep", "Rotate each joint frame so local z is the slider axis", "Use ChLinkLockPrismatic for all four joints", "Measure root-to-parent delta in world coordinates", "Project delta onto the slider axis to get slide", "Use the residual as lateral error", "Print all requested slide and constraint diagnostics") + "\n\n" + code_answer("prismatic_joint_chain_curated.py", "precise") + "\n\nThis record is a direct companion to the revolute chain but teaches a different joint constraint and validation metric.", metadata),
        record(prefix, 7, "repair", "mixed", "My prismatic chain accidentally uses revolute joints, and the diagnostics only print body positions. What should I repair?", think("Keep the intended model as a global-axis slider chain", "Replace revolute joints with ChLinkLockPrismatic", "Orient each joint frame along the requested axis", "Compute axial slide and lateral residual separately", "Report max_lateral_error and max_abs_slide") + "\n\nTargeted repair:\n- Use `ChLinkLockPrismatic` for each connector.\n- Build each joint frame so its local z-axis is the requested global slider axis.\n- Print both `slide=delta dot axis` and `lateral_error=||delta-axis*slide||`.\n- Add visible joint markers so the slider locations are inspectable.", metadata),
    ]


def bungee_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000132"
    diagnostics = ["jumper", "jumper_vel", "min_jumper_y", "first_length", "last_length", "max_rope_stretch", "max_rope_force", "rope_nodes", "springs", "jumper_mass", "k", "c", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/bungee_jump.py",
        "source_group": "ports",
        "domain": "mass_spring_bungee_jumper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"NODE_COUNT": 34, "ROPE_LENGTH": 44.0, "JUMPER_HEIGHT": 1.8, "JUMPER_MASS": 90.0, "ROPE_MASS": 18.0, "SPRING_K": 1800.0, "SPRING_D": 85.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "mass-spring bungee jumper",
        "mechanism_summary": "A rigid-body jumper is attached to a long visible rope modeled as 34 nodes connected by coil-rendered ChLinkTSDA spring-damper segments under gravity.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with jumper state, rope stretch, and rope-force diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "bridge", "api": "ChBodyEasyBox", "fixed": True}, {"name": "jumper", "api": "ChBody", "mass": 90.0, "visual": "torso, legs, head"}, {"name": "rope_nodes", "api": "ChBodyEasySphere", "count": 34, "mass_total": 18.0}], "links": [{"api": "ChLinkTSDA", "count": 34, "k": 1800, "c": 85, "visual": "large coil segments"}], "validation": {"equations": ["stretch_i=L_i-L0_i", "max_rope_force=max(|F_i|)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono bungee-jump demo where the rope is a chain of visible coil spring-dampers attached to a rigid jumper?"
    precise_prompt = "Write a PyChrono mass-spring bungee demo with gravity (0,-9.81,0), a fixed bridge and anchor, a 90 kg visible rigid-body jumper initially near y=0.9 with vx=0.25 and z angular velocity -0.2*pi, 34 rope nodes with total rope mass 18 kg, ChLinkTSDA rope segments using k=1800 N/m and c=85 Ns/m, coil visuals on every rope segment, dt=0.002, and no-vis diagnostics for jumper position/velocity, minimum jumper y, first and last rope segment length, max rope stretch, max rope force, rope node count, spring count, jumper mass, k, c, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this bungee API graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a long mass-spring bungee rope", "Use a rigid visible jumper body", "Model rope nodes as small visible spheres", "Use ChLinkTSDA with coil visuals for every segment", "Ask for stretch and rope-force diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this bungee graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve node count 34, jumper mass 90, rope mass 18, k=1800, c=85, and dt=0.002", "Create bridge, tower, anchor, rope nodes, and jumper visuals", "Connect adjacent rope nodes and jumper with ChLinkTSDA", "Use coil visuals on every rope segment", "Validate max stretch, max force, and jumper min y") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a bungee jumper attached to a spring-damper rope.", think("Use ChSystemNSC with gravity", "Use fixed bridge and anchor bodies", "Use a visible rigid jumper body", "Use many ChBodyEasySphere rope nodes", "Connect the rope with ChLinkTSDA and report stretch/force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 90 kg jumper and 34-node rope with TSDA segments k=1800 and c=85.", think("Map the jumper to ChBody with composite visuals", "Map the rope to node bodies with distributed rope mass", "Map every rope segment to ChLinkTSDA", "Map visualization to large coil segments", "Map verification to max_rope_stretch and max_rope_force") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity", "Build fixed bridge, tower, and anchor visuals", "Create a 90 kg rigid jumper with torso, legs, and head visuals", "Create 34 rope nodes along a curved initial rope path", "Connect adjacent nodes and the jumper with ChLinkTSDA", "Attach ChVisualShapeSpring to every rope segment", "Print jumper state, min y, rope stretch, rope force, and counts") + "\n\n" + code_answer("bungee_mass_spring_curated.py", "weak") + "\n\nThe rope is modeled as physical spring-damper links, and every segment has a coil visual so it reads as an elastic bungee rather than a rigid cable.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact node count, masses, stiffness, damping, initial jumper state, and timestep", "Build bridge and anchor bodies as fixed visual references", "Distribute rope mass over visible node spheres", "Set each TSDA rest length from the initial segment length", "Use 0.92 times initial length so the rope is initially slightly tensioned", "Track max segment stretch and force", "Print all requested jumper and rope diagnostics") + "\n\n" + code_answer("bungee_mass_spring_curated.py", "precise") + "\n\nThe no-vis checks focus on physical rope response: segment stretch, segment force, and jumper vertical motion.", metadata),
        record(prefix, 7, "repair", "mixed", "My bungee demo draws a curve from bridge to jumper but the rope has no physical elasticity. What should I repair?", think("Keep the intended mechanism as a mass-spring rope", "Add rope node bodies along the curve", "Connect nodes with ChLinkTSDA spring-dampers", "Render every TSDA as ChVisualShapeSpring", "Validate max stretch, max force, and jumper min y") + "\n\nTargeted repair:\n- Replace the decorative curve with a chain of rope node bodies.\n- Connect adjacent rope nodes and the final node to the jumper using `ChLinkTSDA`.\n- Set spring and damping coefficients on every segment and attach `ChVisualShapeSpring` coils.\n- Add `--no-vis` diagnostics for `max_rope_stretch`, `max_rope_force`, `jumper` position/velocity, and `min_jumper_y`.", metadata),
    ]


def main() -> int:
    groups = [
        ("base_driven_n_mass_oscillator_records.jsonl", oscillator_records()),
        ("revolute_joint_chain_records.jsonl", revolute_chain_records()),
        ("prismatic_joint_chain_records.jsonl", prismatic_chain_records()),
        ("bungee_mass_spring_records.jsonl", bungee_records()),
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
