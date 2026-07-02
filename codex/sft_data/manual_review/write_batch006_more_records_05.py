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


def ancf_cable_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000121"
    diagnostics = [
        "nodes",
        "elements",
        "end_pos",
        "ux",
        "uy",
        "tip_deflection",
        "reference_ux",
        "reference_error",
        "section_area",
        "young_modulus",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_object_ancf_cable.py",
        "source_group": "ports",
        "domain": "static_ancf_cable_cantilever",
        "api_tags": [
            "ChSystemSMC",
            "ChMesh",
            "ChBuilderCableANCF",
            "ChBeamSectionCable",
            "ChLinkNodeFrame",
            "ChLinkNodeSlopeFrame",
            "ChSolverSparseQR",
            "ChVisualShapeFEA",
        ],
        "constants": {
            "RHO_A": 78.0,
            "EA": 1000000.0,
            "EI": 833.3333333333333,
            "LENGTH": 2.0,
            "ELEMENTS": 32,
            "SECTION_AREA": 0.01,
            "GRAVITY": 9.81,
            "REFERENCE_UX": -0.5013058140308901,
        },
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "static ANCF cable cantilever",
        "mechanism_summary": "A 32-element ANCF cable is clamped at the left node with position and slope constraints, solved statically under gravity, and checked by free-end displacement.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "Static no-vis solve passed with 33 nodes, 32 elements, and free-end displacement diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, -9.81, 0], "solver": "ChSolverSparseQR"},
        "mesh": {"api": "ChMesh", "automatic_gravity": True},
        "section": {"api": "ChBeamSectionCable", "area": 0.01, "young_modulus": 1.0e8, "inertia": 8.333333333333333e-6, "density": 7800.0},
        "elements": [{"api": "ChBuilderCableANCF", "count": 32, "start": [0, 0, 0], "end": [2, 0, 0]}],
        "constraints": [
            {"api": "ChLinkNodeFrame", "node": "left root", "body": "fixed anchor"},
            {"api": "ChLinkNodeSlopeFrame", "node": "left root", "direction": [1, 0, 0]},
        ],
        "visualization": ["ChVisualShapeFEA beam moment", "node dots", "root marker", "undeformed reference line", "free-end marker"],
        "validation": {"equations": ["ux=end_x-L", "reference_error=ux-reference_ux", "tip_deflection=||end-[L,0,0]||"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono FEA demo of a clamped ANCF cable sagging under gravity, with a headless check of the free-end displacement?"
    precise_prompt = "Write a PyChrono static ANCF cable cantilever with ChSystemSMC, a ChMesh using automatic gravity, 32 ChBuilderCableANCF elements from (0,0,0) to (2,0,0), ChBeamSectionCable area 0.01, Young modulus 1e8, inertia 8.333333333333333e-6, density 7800, left-node ChLinkNodeFrame and ChLinkNodeSlopeFrame constraints with slope direction (1,0,0), SparseQR static nonlinear solve, FEA beam/node-dot visualization, and no-vis diagnostics for node count, element count, end_pos, ux, uy, tip_deflection, reference_ux, reference_error, section area, and Young modulus."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono FEA object graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a clamped ANCF cable static solve", "Map ChBuilderCableANCF to a 32-element cable from x=0 to x=2", "Map ChLinkNodeFrame and ChLinkNodeSlopeFrame to root clamping", "Use gravity and SparseQR static nonlinear solving", "Ask for free-end displacement and reference-error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono FEA object graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length, element count, section area, Young modulus, density, and gravity", "Preserve root position and slope constraints", "Use ChVisualShapeFEA for beam moment and node dots", "Use ux=end_x-L and reference_error=ux-reference_ux", "Require a no-vis static solve with node, element, and end-position diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a static ANCF cable cantilever under gravity.", think("Use ChSystemSMC because this is an FEA cable problem", "Create ChMesh and ChBeamSectionCable", "Build the cable with ChBuilderCableANCF", "Clamp the left node by position and slope links", "Validate free-end displacement after static solving") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 2 m ANCF cable with 32 elements, area 0.01, Young modulus 1e8, density 7800, clamped root, and SparseQR static solve.", think("Map the beam section constants to ChBeamSectionCable setters", "Map the geometry to ChBuilderCableANCF.BuildBeam", "Map the clamp to ChLinkNodeFrame plus ChLinkNodeSlopeFrame", "Map visualization to FEA moment coloring and node dots", "Map verification to ux, uy, tip_deflection, and reference_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemSMC with gravity in -y", "Create a ChMesh with automatic gravity", "Create ChBeamSectionCable from EA, EI, area, and density", "Build 32 ANCF cable elements from root to free end", "Clamp the root node with position and slope links", "Add FEA beam, node, root, reference-line, and free-end visuals", "Run a static nonlinear solve and print free-end displacement diagnostics") + "\n\n" + code_answer("ancf_cable_static_curated.py", "weak") + "\n\nThe no-vis output reports the cable mesh size and the static free-end sag, so the FEA setup is checkable without opening Irrlicht.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mesh, section, gravity, and reference constants", "Compute Young modulus as EA/area and inertia as EI/Young", "Initialize ChBuilderCableANCF with 32 elements", "Clamp the left node by ChLinkNodeFrame and ChLinkNodeSlopeFrame", "Use SparseQR before DoStaticNonlinear", "Add FEA visualization and fixed body markers", "Print ux=end_x-L, uy, tip_deflection, and reference_error") + "\n\n" + code_answer("ancf_cable_static_curated.py", "precise") + "\n\nThis version keeps the static solve and visualization in the same model, while the headless path only emits the numerical cable diagnostics.", metadata),
        record(prefix, 7, "repair", "mixed", "My ANCF cable script creates nodes and elements, but the left end still moves and the visualization only shows a blank mesh. What should I fix?", think("Keep the intended model as a clamped ANCF cable", "Add both node position and node slope constraints at the root", "Enable FEA beam and node-dot visualization", "Use SparseQR before the static nonlinear solve", "Validate ux, uy, tip_deflection, and reference_error after solving") + "\n\nTargeted repair:\n- Add `ChLinkNodeFrame` to constrain the root node position to a fixed anchor body.\n- Add `ChLinkNodeSlopeFrame` and set its absolute slope direction to `(1,0,0)` so the cable is clamped rather than pinned.\n- Add `ChVisualShapeFEA` for beam data and node dots, plus root/free-end markers.\n- Run the static solve with `ChSolverSparseQR` and print `ux=end_x-L`, `uy`, `tip_deflection`, and `reference_error` in `--no-vis`.", metadata),
    ]


def three_springs_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000122"
    diagnostics = ["pos", "vel", "distance", "distance_error", "max_distance_error", "spring_lengths", "spring_forces", "max_spring_force", "applied_force", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/three_springs_distance.py",
        "source_group": "ports",
        "domain": "distance_constraint_with_two_tsda_springs",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce"],
        "constants": {"LENGTH": 0.1, "MASS": 2.5, "STIFFNESS": 4000.0, "DAMPING": 20.0, "FORCE": 10.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "distance-constrained mass with two springs",
        "mechanism_summary": "A 2.5 kg mass is held at fixed distance from one anchor, connected to two other anchors by coil-rendered TSDAs, and pulled by a constant x force.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with distance error, spring force, and applied force diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "distance_anchor", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0]},
            {"name": "spring_anchor_x", "api": "ChBodyEasySphere", "fixed": True, "position": [0.1, 0.1, 0]},
            {"name": "spring_anchor_z", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0.1, 0.1]},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 2.5, "position": [0, 0.1, 0], "visual": "blue sphere"},
        ],
        "links": [
            {"api": "ChLinkDistance", "between": ["mass", "distance_anchor"], "distance": 0.1, "visual": "red segment"},
            {"api": "ChLinkTSDA", "between": ["mass", "spring_anchor_x"], "rest_length": 0.1, "k": 4000, "c": 20, "visual": "coil"},
            {"api": "ChLinkTSDA", "between": ["mass", "spring_anchor_z"], "rest_length": 0.1, "k": 4000, "c": 20, "visual": "coil"},
        ],
        "loads": [{"api": "ChForce", "body": "mass", "F_x": 10.0}],
        "validation": {"equations": ["distance_error=current_distance-imposed_distance", "F_s=-k(L-L0)-c*dLdt"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a small PyChrono mass connected to three anchors: one exact distance link, two visible springs, and a sideways force?"
    precise_prompt = "Write a PyChrono zero-gravity demo with three fixed anchor spheres at (0,0,0), (0.1,0.1,0), and (0,0.1,0.1), a visible 2.5 kg mass sphere initially at (0,0.1,0), a ChLinkDistance of length 0.1 to the first anchor, two ChLinkTSDA springs to the other anchors with rest length 0.1, k=4000, c=20, coil visuals, a +10 N x force on the mass, dt=0.001, and no-vis diagnostics for position, velocity, distance error, spring lengths, spring forces, max spring force, applied force, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this three-anchor object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as one exact distance constraint plus two spring-dampers", "Preserve the three anchor positions and 2.5 kg mass", "Mention the +x applied force", "Ask for coil visuals for the springs", "Use distance_error and spring forces as validation") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this three-anchor object graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 0.1, mass 2.5, k=4000, c=20, and force 10", "Map ChLinkDistance to the exact lower-anchor constraint", "Map the two ChLinkTSDA links to coil-rendered springs", "Use zero gravity and dt=0.001", "Require distance, force, and count diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a mass held by one distance constraint and two springs.", think("Use ChSystemNSC with zero gravity", "Represent anchors and mass with visible spheres", "Use ChLinkDistance for the exact length", "Use two ChLinkTSDA links for elastic connectors", "Use ChForce for the horizontal load and report constraint error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 2.5 kg mass at (0,0.1,0), a distance length of 0.1, two TSDA springs with k=4000 and c=20, and a +10 N x load.", think("Map the exact lower tether to ChLinkDistance", "Map both elastic tethers to ChLinkTSDA", "Map the load to ChForce.SetF_x", "Map spring visualization to ChVisualShapeSpring", "Map verification to distance_error and spring force diagnostics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Add three fixed anchor spheres and one 2.5 kg mass sphere", "Attach ChLinkDistance from the mass to the lower anchor", "Attach two ChLinkTSDA springs to the upper anchors", "Render both TSDAs as coil springs", "Apply +10 N in x with ChForce", "Print distance error, spring lengths, forces, applied force, bodies, and links") + "\n\n" + code_answer("three_springs_distance_curated.py", "weak") + "\n\nThe distance link is the hard constraint; the two coil-rendered TSDAs are the elastic restoring paths.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact anchor coordinates, mass, length, stiffness, damping, force, and timestep", "Initialize ChLinkDistance with imposed distance 0.1", "Initialize both TSDA endpoints in body-relative coordinates", "Attach ChVisualShapeSpring to each TSDA", "Advance the same model in visual and no-vis modes", "Track max_distance_error and max_spring_force", "Print all requested state, force, and object-count diagnostics") + "\n\n" + code_answer("three_springs_distance_curated.py", "precise") + "\n\nThe headless diagnostics make it clear whether the exact distance constraint and the elastic connectors are both active.", metadata),
        record(prefix, 7, "repair", "mixed", "My three-anchor example draws three lines, but the mass is not actually constrained and the springs are not visible as springs. What should I repair?", think("Keep one connector as a true distance constraint", "Replace decorative elastic lines with ChLinkTSDA links", "Attach ChVisualShapeSpring to the two spring-dampers", "Apply the horizontal load to the mass with ChForce", "Validate current distance minus imposed distance and spring forces") + "\n\nTargeted repair:\n- Use `ChLinkDistance` for the exact lower-anchor connector and print `distance_error`.\n- Use two `ChLinkTSDA` links for the elastic connectors, with `SetSpringCoefficient(4000)` and `SetDampingCoefficient(20)`.\n- Add `ChVisualShapeSpring` to each TSDA; do not render springs as rigid rods.\n- Apply the +x load through `ChForce` and add `--no-vis` diagnostics for spring lengths, forces, and max distance error.", metadata),
    ]


def stribeck_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000123"
    diagnostics = ["x", "vx", "extension", "spring_length", "link_velocity", "load", "friction", "link_force", "analytic_force", "force_delta", "max_extension", "max_speed", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/spring_mass_friction.py",
        "source_group": "ports",
        "domain": "spring_mass_stribeck_friction",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ForceFunctor", "RegisterForceFunctor", "ChVisualShapeSpring", "ChForce"],
        "constants": {"LENGTH": 1.0, "STIFFNESS": 1600.0, "MASS": 1.0, "LOAD_AMPLITUDE": 200.0, "FRICTION_NORMAL_FORCE": 20.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "spring-mass oscillator with regularized Stribeck friction",
        "mechanism_summary": "A 1 kg mass is pulled by a time-dependent x load while a custom ChLinkTSDA ForceFunctor combines linear spring force and regularized Stribeck friction.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with custom force, friction, and force-delta diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [{"name": "ground", "api": "ChBody", "fixed": True, "visual": "wall and rail"}, {"name": "mass", "api": "ChBodyEasyBox", "mass": 1.0, "initial_position": [1, 0, 0], "visual": "orange box"}],
        "links": [{"api": "ChLinkTSDA", "mode": "ForceFunctor", "rest_length": 1.0, "law": "F=-k(L-L0)-N*stribeck(v)", "k": 1600.0, "normal_force": 20.0, "visual": "coil"}],
        "loads": [{"api": "ChForce", "body": "mass", "F_x": "200 before t=0.5, then 40"}],
        "validation": {"equations": ["stribeck(v)=regularized Coulomb/Stribeck law", "force_delta=link_force-analytic_force"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono spring-mass example with a custom Stribeck friction law, a changing pull force, and a no-vis force check?"
    precise_prompt = "Write a PyChrono zero-gravity spring-mass-friction demo with a 1 kg visible box initially at x=1.0, a wall/rail visual, a ChLinkTSDA to ground with rest length 1.0 using a ForceFunctor law F=-1600*(L-L0)-20*stribeck(v), a visible coil spring, a ChForce x load of 200 N until t=0.5 and 40 N afterward, dt=0.0001, and no-vis diagnostics for x, vx, extension, spring length, link velocity, load, friction, link force, independently computed analytic force, force_delta, max extension, max speed, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this spring-friction object graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a 1D spring mass with friction in the TSDA force law", "Map the Stribeck term to a Python ForceFunctor", "Map the changing x load to ChForce updates", "Keep the spring rendered as a coil", "Ask for force_delta to validate the custom law") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this spring-friction object graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1, rest length 1, stiffness 1600, normal force 20, and load schedule", "Use ChLinkTSDA.RegisterForceFunctor for the nonlinear force", "Retain the functor object during simulation", "Use dt=0.0001 for the stiff custom law", "Require friction, link_force, analytic_force, and force_delta diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a spring mass with Stribeck friction inside the spring law.", think("Use ChSystemNSC with zero gravity", "Use a visible mass and fixed support", "Use ChLinkTSDA with ForceFunctor", "Use ChForce for the time-dependent pull", "Validate the custom force by recomputing it from length and velocity") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 1 kg mass at x=1, TSDA rest length 1, k=1600, normal friction force 20, and a 200 N then 40 N x load.", think("Map the nonlinear law to ForceFunctor.evaluate", "Map the load schedule to ChForce.SetF_x updates", "Map the rail and wall to fixed visual shapes", "Map the spring visual to ChVisualShapeSpring", "Map verification to force_delta and max extension") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC with a wall and rail", "Create a visible 1 kg box at x=1", "Subclass ForceFunctor for F=-k(L-L0)-N*stribeck(v)", "Register and retain the functor on ChLinkTSDA", "Attach a ChVisualShapeSpring coil", "Update ChForce from 200 N to 40 N after t=0.5", "Print length, velocity, friction, link force, analytic force, force_delta, max extension, and object counts") + "\n\n" + code_answer("stribeck_spring_mass_curated.py", "weak") + "\n\nThe `force_delta` line is the important check: it compares Chrono's reported TSDA force to the same Stribeck law recomputed in Python.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact constants for length, stiffness, mass, load schedule, normal force, and timestep", "Implement the regularized Stribeck function with a small velocity zone", "Return -k extension minus friction from ForceFunctor.evaluate", "Retain the functor reference to keep callbacks alive", "Use ChForce.SetF_x to update the pull force", "Render the TSDA as a coil spring", "Print all requested state, force, and validation diagnostics") + "\n\n" + code_answer("stribeck_spring_mass_curated.py", "precise") + "\n\nThis is a physical Chrono TSDA model: the custom force is applied by the link, not just plotted afterward.", metadata),
        record(prefix, 7, "repair", "mixed", "My spring-mass-friction code hard-codes the displacement in a plot and never applies the friction law through Chrono. What should I repair?", think("Keep the intended mechanism as a dynamic mass attached to a TSDA", "Move the nonlinear law into a ForceFunctor callback", "Retain the callback object so it remains alive", "Drive the mass with a real ChForce load schedule", "Validate link_force against the independently recomputed analytic force") + "\n\nTargeted repair:\n- Replace the plotted-only spring with a real `ChLinkTSDA` between the mass and ground.\n- Implement the Stribeck term in a `chrono.ForceFunctor` and call `spring.RegisterForceFunctor(functor)`.\n- Keep `functor` in the returned model data so the Python callback is not garbage-collected.\n- Add a real `ChForce` for the x load and update it as the load schedule changes.\n- Print `friction`, `link_force`, `analytic_force`, and `force_delta` in `--no-vis`.", metadata),
    ]


def pendulum_friction_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000124"
    diagnostics = ["angle_z", "omega_z", "tip", "tip_speed", "reported_friction_torque", "functor_torque", "torque_sign_residual", "gravity_torque", "max_abs_friction_torque", "pivot_error", "max_pivot_error", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/pendulum_friction.py",
        "source_group": "ports",
        "domain": "frictional_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkRSDA", "TorqueFunctor", "RegisterTorqueFunctor", "ChVisualShapeRotSpring"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "GRAVITY": 9.81, "ZERO_ZONE_FRICTION": 0.001, "FRICTION_FORCE": 1.0, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "frictional revolute pendulum",
        "mechanism_summary": "A 0.8 m rigid pendulum falls under gravity about a z-axis revolute joint while a ChLinkRSDA TorqueFunctor applies regularized dry friction at the tip.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with pivot-error and torque sign diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [{"name": "ground", "api": "ChBody", "fixed": True, "visual": "support"}, {"name": "arm", "api": "ChBodyEasyBox", "mass": 2.5, "length": 0.8, "initial_com": [0.4, 0, 0], "visual": "gray arm with red tip"}],
        "links": [
            {"api": "ChLinkLockRevolute", "axis": "z", "pivot": [0, 0, 0]},
            {"api": "ChLinkRSDA", "mode": "TorqueFunctor", "law": "tau=-L*F*sign(omega) with linear zero zone", "visual": "rotational spring glyph"},
        ],
        "validation": {"equations": ["tip_speed=L*omega", "tau_functor=regularized dry-friction torque", "pivot_error=||arm_root-pivot||"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono rigid pendulum with a revolute pivot and a regularized dry-friction torque, plus a no-vis check for pivot drift and torque?"
    precise_prompt = "Write a PyChrono frictional revolute pendulum with gravity (0,-9.81,0), a visible 0.8 m arm of mass 2.5 kg starting horizontal with COM at (0.4,0,0), a z-axis ChLinkLockRevolute at the origin, a ChLinkRSDA TorqueFunctor implementing tip dry friction with zero-zone 0.001 and friction force 1.0 N so tau depends on tip_speed=0.8*omega, a rotational spring glyph visual, dt=0.0001, and no-vis diagnostics for angle_z, omega_z, tip position, tip speed, reported friction torque, functor torque, torque sign residual, gravity torque, max friction torque, pivot error, max pivot error, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this frictional pendulum graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a rigid pendulum with revolute pivot", "Map ChLinkRSDA TorqueFunctor to the dry-friction torque", "Use tip_speed=L*omega in the torque law", "Keep the red tip and rotational glyph visible", "Ask for pivot_error and torque diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this frictional pendulum graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 0.8, mass 2.5, gravity 9.81, zero-zone 0.001, and friction force 1", "Preserve the z-axis revolute at the origin", "Use ChLinkRSDA.RegisterTorqueFunctor for friction", "Use a rotational spring glyph as a connector visual", "Validate angle, omega, tip speed, torque sign, and pivot drift") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a revolute pendulum with dry friction at the tip.", think("Use ChSystemNSC with -y gravity", "Use ChBodyEasyBox for the visible arm", "Use ChLinkLockRevolute at the pivot", "Use ChLinkRSDA with TorqueFunctor for friction", "Report pivot error and torque diagnostics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 0.8 m, 2.5 kg pendulum with a z revolute at the origin and a regularized dry-friction torque tau(tip_speed).", think("Map the rigid arm to ChBodyEasyBox and set inertia", "Map the pivot to ChLinkLockRevolute", "Map the torque law to a TorqueFunctor registered on ChLinkRSDA", "Map visualization to arm, tip marker, pivot marker, and rotational glyph", "Map validation to tip_speed, torque_sign_residual, and pivot_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity in -y", "Create a visible horizontal arm and fixed pivot marker", "Constrain the arm root with ChLinkLockRevolute", "Subclass TorqueFunctor for regularized dry friction at the tip", "Register and retain the functor on ChLinkRSDA", "Add a rotational spring glyph so the torque element is visible", "Print angle, omega, tip speed, torque sign residual, gravity torque, and pivot error") + "\n\n" + code_answer("frictional_revolute_pendulum_curated.py", "weak") + "\n\nThe `torque_sign_residual` accounts for the sign convention between the registered functor and the link-reported torque.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact length, mass, gravity, zero-zone, friction force, and timestep", "Place the COM half a length from the pivot", "Initialize a z-axis ChLinkLockRevolute at the origin", "Implement tau from tip_speed=L*omega in TorqueFunctor.evaluate", "Register the functor on ChLinkRSDA and keep it alive", "Measure pivot error from the transformed local arm root", "Print all requested torque, state, and constraint diagnostics") + "\n\n" + code_answer("frictional_revolute_pendulum_curated.py", "precise") + "\n\nThis keeps the friction torque in Chrono's link model while still exposing enough diagnostics to verify the mechanism headlessly.", metadata),
        record(prefix, 7, "repair", "mixed", "My pendulum-friction script just subtracts a number from the plotted angle; the pivot is not constrained and the friction is not a Chrono torque. What should I repair?", think("Keep the intended model as a revolute rigid pendulum", "Add a real ChLinkLockRevolute at the pivot", "Move the dry-friction law into a TorqueFunctor", "Register the functor on ChLinkRSDA and keep its reference", "Validate pivot_error and torque_sign_residual") + "\n\nTargeted repair:\n- Use `ChLinkLockRevolute` at the origin so the arm root stays fixed.\n- Implement the friction law in a `chrono.TorqueFunctor` and register it on `ChLinkRSDA`.\n- Keep the torque functor object alive in the model dictionary.\n- Add a visible arm, pivot marker, red tip marker, and rotational connector glyph.\n- Print `tip_speed`, reported torque, functor torque, `torque_sign_residual`, and `pivot_error` in `--no-vis`.", metadata),
    ]


def main() -> int:
    groups = [
        ("ancf_cable_static_records.jsonl", ancf_cable_records()),
        ("three_springs_distance_records.jsonl", three_springs_records()),
        ("stribeck_spring_mass_records.jsonl", stribeck_records()),
        ("frictional_revolute_pendulum_records.jsonl", pendulum_friction_records()),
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
