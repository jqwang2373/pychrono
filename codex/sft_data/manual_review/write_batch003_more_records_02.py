#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_003_accepted_partial.jsonl"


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
    code = (MANUAL_DIR / "fea_ancf_cable_curated.py").read_text(encoding="utf-8")
    title = "ANCF cable element with a rigid tip body"
    summary = "a single ChElementCableANCF connects two ChNodeFEAxyzD nodes, fixes the root node, applies a vertical force at the tip node, and couples that tip to a rigid body with node-frame and node-slope constraints."
    diagnostics = ["nodes", "elements", "tip", "root", "body_pos", "tip_body_gap", "max_gap", "max_tip_y", "end_force", "cable_length"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/cables.py",
        "source_group": "fea_misc",
        "domain": "fea_ancf_cable",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzD", "ChBeamSectionCable", "ChElementCableANCF", "ChLinkNodeFrame", "ChLinkNodeSlopeFrame", "ChVisualShapeFEA"],
        "constants": {"CABLE_LENGTH": 0.10, "CABLE_DIAMETER": 0.015, "END_FORCE": [0, 3, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.02 and 0.2 s no-vis runs passed; tip-body gap stays near zero while the loaded ANCF cable deflects."},
    }
    graph = {
        "system": {"api": "ChSystemSMC"},
        "mesh": {"api": "ChMesh", "nodes": 2, "elements": 1},
        "nodes": [
            {"name": "root", "api": "ChNodeFEAxyzD", "position": [0, 0, -0.2], "slope": [1, 0, 0], "fixed": True},
            {"name": "tip", "api": "ChNodeFEAxyzD", "position": [0.1, 0, -0.2], "slope": [1, 0, 0], "force": [0, 3, 0]},
        ],
        "element": {"api": "ChElementCableANCF", "section": "ChBeamSectionCable diameter 0.015, E=0.01e9"},
        "rigid_body": {"api": "ChBodyEasyBox", "connected_to_tip_by": ["ChLinkNodeFrame", "ChLinkNodeSlopeFrame"]},
        "validation": {"equations": ["tip_body_gap=||node_tip - body.TransformPointLocalToParent((-0.05,0,0))||", "cable_length=||tip-root||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a small PyChrono FEA example with an ANCF cable, a load at the free end, and a rigid body attached to the cable tip?"
    precise = "Write a PyChrono FEA ANCF cable demo: two ChNodeFEAxyzD nodes from (0,0,-0.2) to (0.1,0,-0.2), ChBeamSectionCable diameter 0.015 and E=0.01e9, root node fixed, tip force (0,3,0), a small rigid box attached at the tip with ChLinkNodeFrame and ChLinkNodeSlopeFrame, FEA visualization, dt=0.001, and no-vis diagnostics for node counts, tip position, body position, tip-body gap, and cable length."
    prefix = "pychrono_manual_gold_v2_000049"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono FEA cable graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an ANCF cable model with a rigid body coupled to the free node",
            "Translate ChNodeFEAxyzD as position-plus-slope cable nodes",
            "Translate ChElementCableANCF and ChBeamSectionCable as the deformable cable",
            "Mention the tip force and fixed root node",
            "Ask for tip-body gap and cable-length diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono FEA cable graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve cable length, diameter, modulus, fixed root, and tip force",
            "Create exactly two ChNodeFEAxyzD nodes and one ChElementCableANCF",
            "Attach the rigid box to the tip with both position and slope links",
            "Use ChVisualShapeFEA for the cable and node markers",
            "Validate node/element counts, tip displacement, tip-body gap, max gap, and cable length",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a loaded ANCF cable whose free end carries a little rigid body.", think(
            "Use ChSystemSMC and ChMesh",
            "Create two ChNodeFEAxyzD cable nodes",
            "Use ChBeamSectionCable and ChElementCableANCF",
            "Fix the root node and apply a force to the free node",
            "Connect the free node to a rigid body with ChLinkNodeFrame and ChLinkNodeSlopeFrame",
            "Report tip position, body position, gap, and cable length",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for one 0.1 m ANCF cable element with diameter 0.015, root fixed, tip force (0,3,0), and a rigid body connected to the tip by node-frame and node-slope links.", think(
            "Map the mesh to ChMesh with two FEA nodes and one ANCF cable element",
            "Map the cross-section to ChBeamSectionCable",
            "Map the load to node_b.SetForce",
            "Map the rigid attachment to ChLinkNodeFrame and ChLinkNodeSlopeFrame",
            "Expose tip_body_gap, max_gap, max_tip_y, and cable_length",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC and add a ChMesh",
            "Create root and tip ChNodeFEAxyzD nodes with initial slope along X",
            "Create ChBeamSectionCable and one ChElementCableANCF",
            "Fix the root and apply the vertical force at the tip",
            "Create a visible rigid body and attach it to the cable tip with node-frame and node-slope links",
            "Use MINRES and ChVisualShapeFEA for robust FEA visualization",
            "Print node/element counts, tip, body, gap, max gap, max tip y, force, and cable length",
            "Keep exact cable geometry, material, force, and timestep" if strength == "precise" else "Choose stable defaults that preserve the loaded cable-tip-body coupling",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe gap diagnostic verifies that the rigid body is physically constrained to the ANCF cable tip.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My ANCF cable tip body follows visually, but it is not actually constrained to the FEA node. What should I repair?", think(
        "Keep the intended cable with a rigid end body",
        "Use ChLinkNodeFrame for tip position coupling",
        "Use ChLinkNodeSlopeFrame for cable slope/body orientation coupling",
        "Set the slope direction in absolute coordinates",
        "Validate the repair with a tip-to-body anchor gap",
    ) + "\n\nTargeted repair:\n- Add the cable nodes and `ChElementCableANCF` to a `ChMesh`.\n- Attach the rigid body with `fea.ChLinkNodeFrame.Initialize(tip_node, body)`.\n- Add `fea.ChLinkNodeSlopeFrame` and call `SetDirectionInAbsoluteCoords((1,0,0))`.\n- Do not use a visual line or box as the only connection.\n- Print `tip_body_gap` in `--no-vis`; it should remain near zero.", metadata))
    return rows


def euler_beam_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_euler_beam_curated.py").read_text(encoding="utf-8")
    title = "Euler-Bernoulli beam pair with mixed boundary constraints"
    summary = "three ChNodeFEAxyzrot nodes and two ChElementBeamEuler elements form a short beam chain; the middle node receives a force, the end receives torque, one end is fully constrained, and the other support constrains only y/z translation."
    diagnostics = ["nodes", "elements", "node_positions", "mid_disp", "max_mid_disp", "applied_force", "tip_torque", "support_modes"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/beams.py",
        "source_group": "fea_misc",
        "domain": "fea_euler_beam",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzrot", "ChBeamSectionEulerAdvanced", "ChElementBeamEuler", "ChLinkMateGeneric", "ChSolverMINRES", "ChVisualShapeFEA"],
        "constants": {"BEAM_LENGTH": 0.10, "FORCE_NODE2": [4, 2, 0], "TORQUE_NODE3": [0, -0.04, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.02 and 0.2 s no-vis runs passed; middle node deflects under force while constraints hold the end supports."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "solver": "ChSolverMINRES"},
        "mesh": {"api": "ChMesh", "nodes": "3 ChNodeFEAxyzrot", "elements": "2 ChElementBeamEuler"},
        "section": {"api": "ChBeamSectionEulerAdvanced", "rectangular": [0.012, 0.025], "E": 10000000.0, "G": 3000000.0},
        "loads": [{"node": "node2", "force": [4, 2, 0]}, {"node": "node3", "torque": [0, -0.04, 0]}],
        "constraints": [{"node": "node3", "api": "ChLinkMateGeneric", "mode": "xyz+rot fixed"}, {"node": "node1", "api": "ChLinkMateGeneric", "mode": "y,z translations only"}],
        "validation": {"diagnostics": diagnostics, "equations": ["mid_disp=||node2-current - node2-initial||"]},
    }
    weak = "Can you build a compact PyChrono FEA beam demo with Euler beam elements, mixed supports, and a no-vis deflection check?"
    precise = "Write a PyChrono Euler-Bernoulli FEA beam demo with three ChNodeFEAxyzrot nodes at x=0,0.1,0.2, two ChElementBeamEuler elements, rectangular section 0.012 x 0.025, E=0.01e9, G=0.3E, force (4,2,0) on the middle node, torque (0,-0.04,0) on the tip node, a fully fixed tip support, a root support that constrains y and z only, MINRES solver, dt=0.001, and no-vis node displacement diagnostics."
    prefix = "pychrono_manual_gold_v2_000050"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono Euler-beam graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as an Euler-Bernoulli beam chain",
            "Translate ChNodeFEAxyzrot as beam nodes with rotational DOFs",
            "Translate ChElementBeamEuler and ChBeamSectionEulerAdvanced as the beam model",
            "Mention mixed boundary constraints through ChLinkMateGeneric",
            "Ask for node displacement and load diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono Euler-beam graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the three node coordinates, two elements, rectangular section, and material constants",
            "Apply the middle-node force and tip torque",
            "Constrain node3 fully and node1 in y/z only using ChLinkMateGeneric",
            "Use MINRES because FEA should not rely on the default contact solver",
            "Validate node positions, mid-node displacement, and load constants",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a short Euler beam with a loaded middle node and mixed end constraints.", think(
            "Use ChSystemSMC and ChMesh",
            "Create three ChNodeFEAxyzrot nodes",
            "Create two ChElementBeamEuler elements with ChBeamSectionEulerAdvanced",
            "Apply force and torque directly to FEA nodes",
            "Use ChLinkMateGeneric for full and partial supports",
            "Report node positions and middle-node displacement",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for three Euler beam nodes, two beam elements, force (4,2,0) at the middle node, torque (0,-0.04,0) at the tip, and mixed ChLinkMateGeneric supports.", think(
            "Map the node chain to ChNodeFEAxyzrot objects",
            "Map the beam section to ChBeamSectionEulerAdvanced",
            "Map the two elements to ChElementBeamEuler",
            "Map constraints to full node3 clamp and y/z-only node1 support",
            "Expose node count, element count, mid displacement, force, torque, and support modes",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC with a ChMesh",
            "Create three ChNodeFEAxyzrot nodes and two ChElementBeamEuler elements",
            "Configure ChBeamSectionEulerAdvanced with the rectangular section and material constants",
            "Apply force to node2 and torque to node3",
            "Use ChLinkMateGeneric for full and partial support constraints",
            "Use MINRES and FEA visual shapes",
            "Print node positions, mid displacement, max mid displacement, applied force, tip torque, and support modes",
            "Keep exact node coordinates, section dimensions, force, torque, and support constraints" if strength == "precise" else "Choose stable defaults that preserve the Euler-beam mixed-support mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe middle-node displacement is the main smoke test that the beam, loads, and constraints are active.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My Euler beam example uses FEA nodes, but the supports behave like rigid body constraints and the beam barely solves. What should I repair?", think(
        "Keep the Euler beam formulation",
        "Use ChNodeFEAxyzrot nodes and ChElementBeamEuler elements",
        "Use ChLinkMateGeneric initialized on FEA node frames for supports",
        "Set constrained coordinates explicitly for full and partial supports",
        "Use MINRES for the FEA solve and validate node displacement",
    ) + "\n\nTargeted repair:\n- Use `fea.ChNodeFEAxyzrot` for Euler beam nodes.\n- Connect beam elements with `fea.ChElementBeamEuler.SetNodes(...)` and a `ChBeamSectionEulerAdvanced` section.\n- Initialize `ChLinkMateGeneric` with the node frame and set constrained coordinates explicitly.\n- Switch to `ChSolverMINRES` for the FEA system.\n- Print node count, element count, and middle-node displacement in `--no-vis`.", metadata))
    return rows


def load_container_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_load_container_curated.py").read_text(encoding="utf-8")
    title = "FEA beam load container with wrench, distributed load, and gravity loader"
    summary = "a two-node Euler beam is clamped at one end and receives three load-container entries: a tip ChLoadBeamWrench, a ChLoadBeamWrenchDistributed, and a ChLoaderGravity wrapped in ChLoad; the static solve reports beam-tip deflection."
    diagnostics = ["nodes", "elements", "loads", "beam_tip", "tip_deflection_y", "end_wrench", "distributed", "gravity_loader", "static_solve"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/loads_static.py",
        "source_group": "fea_misc",
        "domain": "fea_load_container",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzrot", "ChElementBeamEuler", "ChLoadContainer", "ChLoadBeamWrench", "ChLoadBeamWrenchDistributed", "ChLoaderGravity", "ChSolverMINRES"],
        "constants": {"END_WRENCH": [0, -0.2, 0], "DISTRIBUTED_LOAD": [0, -0.1, 0], "BEAM_LENGTH": 2.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "Stable subset of loads_static.py accepted; Python ChLoadCustom path segfaulted in this environment, so final code covers the wrench/distributed/gravity load-container APIs and records the custom-load risk in repair data."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "solver": "ChSolverMINRES", "analysis": "DoStaticLinear"},
        "mesh": {"api": "ChMesh", "nodes": "2 ChNodeFEAxyzrot", "elements": "1 ChElementBeamEuler"},
        "constraint": {"api": "ChLinkMateGeneric", "node": "nodeA", "mode": "clamped xyz+rot"},
        "load_container": [
            {"api": "ChLoadBeamWrench", "application": 1.0, "force": [0, -0.2, 0]},
            {"api": "ChLoadBeamWrenchDistributed", "force_per_unit": [0, -0.1, 0]},
            {"api": "ChLoad(ChLoaderGravity(element))"},
        ],
        "validation": {"diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono FEA load-container demo that statically bends a beam using tip, distributed, and gravity loads?"
    precise = "Write a PyChrono FEA static-load demo with a two-node ChElementBeamEuler beam of length 2 m, rectangular section 0.1 x 0.2, a clamped nodeA, ChLoadContainer containing ChLoadBeamWrench at application 1.0 with force (0,-0.2,0), ChLoadBeamWrenchDistributed with force per unit (0,-0.1,0), and ChLoad(ChLoaderGravity(element)). Use MINRES, DoStaticLinear, and no-vis diagnostics for load count and beam-tip deflection."
    prefix = "pychrono_manual_gold_v2_000051"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono FEA load graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a load-container static beam solve",
            "Translate ChLoadBeamWrench as a concentrated end load",
            "Translate ChLoadBeamWrenchDistributed as a load per unit length",
            "Translate ChLoaderGravity wrapped in ChLoad as a volumetric gravity load",
            "Ask for static tip deflection and load count diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono FEA load graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the two-node Euler beam, clamp, section dimensions, and three load entries",
            "Add each load to a ChLoadContainer before solving",
            "Disable automatic mesh gravity when using an explicit gravity loader",
            "Use MINRES and DoStaticLinear",
            "Validate load count, tip position, and y deflection",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a clamped FEA beam with a load container holding a tip wrench, a distributed wrench, and gravity.", think(
            "Use ChSystemSMC and ChMesh",
            "Create two ChNodeFEAxyzrot nodes and one ChElementBeamEuler",
            "Clamp nodeA with ChLinkMateGeneric",
            "Create ChLoadContainer and add the three load objects",
            "Run DoStaticLinear with MINRES",
            "Report tip deflection",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for the stable part of the FEA static-load example: ChLoadBeamWrench, ChLoadBeamWrenchDistributed, ChLoaderGravity, MINRES, and a static tip-deflection check.", think(
            "Map the beam to one Euler element and two rotational FEA nodes",
            "Map the clamp to ChLinkMateGeneric with all coordinates constrained",
            "Map the load container to three load objects",
            "Map gravity to ChLoad(ChLoaderGravity(element)) and disable automatic gravity",
            "Expose nodes, elements, loads, beam_tip, and tip_deflection_y",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC with one ChMesh and one Euler beam element",
            "Clamp nodeA with ChLinkMateGeneric",
            "Create a ChLoadContainer and add concentrated, distributed, and gravity loads",
            "Set mesh automatic gravity off when using ChLoaderGravity",
            "Use MINRES and DoStaticLinear for the static solve",
            "Print node count, element count, load count, tip position, y deflection, and load values",
            "Keep exact beam length, load magnitudes, static solve, and solver choice" if strength == "precise" else "Choose stable defaults that preserve the load-container static bending pattern",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis record intentionally uses the stable load-container APIs; Python custom-load subclasses need separate validation in this environment.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My FEA static-load script adds loads, but the beam does not bend and the custom Python load crashes during solve. What should I repair first?", think(
        "Keep the load-container beam example",
        "Verify each stable load is added to ChLoadContainer",
        "Clamp the beam with ChLinkMateGeneric before the static solve",
        "Disable automatic gravity when adding an explicit ChLoaderGravity load",
        "Use MINRES and DoStaticLinear for the stable baseline",
        "Treat Python ChLoadCustom as a separate high-risk extension that must be validated alone",
    ) + "\n\nTargeted repair:\n- Add `ChLoadBeamWrench`, `ChLoadBeamWrenchDistributed`, and `ChLoad(ChLoaderGravity(element))` to a `ChLoadContainer` that is itself added to the system.\n- Clamp the root node with `ChLinkMateGeneric.SetConstrainedCoords(True, True, True, True, True, True)`.\n- Call `mesh.SetAutomaticGravity(False)` if you explicitly add a gravity loader.\n- Use `ChSolverMINRES` and `DoStaticLinear()` for the static baseline.\n- Add Python `ChLoadCustom` only after the stable load-container case passes no-vis validation.", metadata))
    return rows


def hexa_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_hexa_plate_curated.py").read_text(encoding="utf-8")
    title = "single hexa ANCF brick plate under gravity"
    summary = "one ChElementHexaANCF_3813 solid element uses eight ChNodeFEAxyz nodes, clamps the x=0 face, applies gravity in -Z, and integrates with HHT while reporting the free-corner displacement."
    diagnostics = ["nodes", "elements", "fixed_nodes", "tip", "tip_disp", "max_tip_disp", "min_tip_z", "element", "dimensions"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/brick.py",
        "source_group": "fea_misc",
        "domain": "fea_hexa_ancf_solid",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyz", "ChContinuumElastic", "ChElementHexaANCF_3813", "ChVisualShapeFEA", "ChSolverMINRES", "ChTimestepperHHT"],
        "constants": {"DX": 0.50, "DY": 0.25, "DZ": 0.05, "DENSITY": 500.0, "YOUNG_MODULUS": 210000.0, "POISSON_RATIO": 0.3, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.01 and 0.2 s no-vis runs passed; corrected initial tip copy so displacement diagnostics are nonzero and meaningful."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, 0, -9.81], "solver": "ChSolverMINRES", "timestepper": "ChTimestepperHHT"},
        "mesh": {"api": "ChMesh", "nodes": 8, "elements": 1},
        "material": {"api": "ChContinuumElastic", "density": 500, "E": 210000, "nu": 0.3},
        "element": {"api": "ChElementHexaANCF_3813", "inert_flex_vec": [0.5, 0.25, 0.05], "nodes": "8 ChNodeFEAxyz"},
        "boundary_conditions": {"fixed_nodes": "all nodes with x=0"},
        "validation": {"equations": ["tip_disp=||tip(t)-tip(0)||", "min_tip_z=min tip.z during run"], "diagnostics": diagnostics},
    }
    weak = "Can you make a tiny PyChrono solid FEA demo with one ANCF hexa brick, a clamped face, gravity, and a no-vis tip displacement check?"
    precise = "Write a PyChrono FEA solid-element demo with one ChElementHexaANCF_3813 brick of dimensions 0.50 x 0.25 x 0.05, eight ChNodeFEAxyz nodes, ChContinuumElastic material density 500, E=2.1e5, nu=0.3, fixed x=0 face, gravity (0,0,-9.81), MINRES plus HHT alpha=-0.2, dt=0.002, surface FEA visualization, and no-vis diagnostics for nodes, elements, fixed nodes, tip displacement, max displacement, and min tip z."
    prefix = "pychrono_manual_gold_v2_000052"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono hexa-brick graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a solid ANCF brick element test",
            "Translate the eight nodes and one ChElementHexaANCF_3813 as the plate mesh",
            "Mention the fixed x=0 face and gravity in -Z",
            "Mention MINRES and HHT for implicit FEA integration",
            "Ask for tip displacement and minimum tip z diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono hexa-brick graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve dimensions, eight-node layout, material constants, and fixed face",
            "Use ChContinuumElastic and ChElementHexaANCF_3813",
            "Set InertFlexVec and the nine EAS alpha values",
            "Use HHT with alpha -0.2 and MINRES",
            "Validate tip displacement, max displacement, min tip z, and fixed-node count",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a one-element ANCF hexahedral plate falling under gravity with one face clamped.", think(
            "Use ChSystemSMC and ChMesh",
            "Create eight ChNodeFEAxyz nodes for one brick",
            "Fix all nodes on the x=0 face",
            "Create ChContinuumElastic and ChElementHexaANCF_3813",
            "Use MINRES and HHT",
            "Report tip displacement and min tip z",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a single ChElementHexaANCF_3813 plate with dimensions 0.50, 0.25, 0.05, elastic material, fixed x=0 nodes, gravity in -Z, and an HHT no-vis displacement check.", think(
            "Map the mesh to eight ChNodeFEAxyz nodes",
            "Map the material to ChContinuumElastic",
            "Map the solid element to ChElementHexaANCF_3813 with SetInertFlexVec",
            "Map boundary conditions to node.SetFixed(True) for x=0 nodes",
            "Expose node count, element count, fixed-node count, tip displacement, max displacement, and min tip z",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC and ChMesh",
            "Create eight ChNodeFEAxyz nodes for one hexahedral solid element",
            "Fix the nodes on the x=0 face",
            "Create ChContinuumElastic and ChElementHexaANCF_3813 with the inertial flex vector",
            "Add surface/reference FEA visualization",
            "Use MINRES and HHT for implicit integration",
            "Print node/element/fixed counts, tip position, tip displacement, max displacement, min tip z, and element name",
            "Keep exact dimensions, material constants, gravity, HHT settings, and timestep" if strength == "precise" else "Choose stable defaults that preserve the clamped solid-element plate behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis displacement must copy the initial tip coordinates; otherwise a mutable node position reference can hide the deformation.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My hexa ANCF plate prints zero displacement even though the tip position changed. What is wrong with my validation?", think(
        "Keep the solid ANCF brick setup",
        "Check whether the initial tip position was stored as a mutable node reference",
        "Copy initial x/y/z values into a separate ChVector3d before stepping",
        "Track max displacement during the integration loop",
        "Report fixed-node count and min tip z to confirm boundary conditions and gravity",
    ) + "\n\nTargeted repair:\n- Do not store `start_tip = tip_node.GetPos()` if that object may update with the node.\n- Copy the initial coordinates: `p0 = tip.GetPos(); start_tip = ChVector3d(p0.x, p0.y, p0.z)`.\n- Compute `tip_disp = ||tip.GetPos() - start_tip||` after stepping.\n- Track `max_tip_disp` and `min_tip_z` inside the time loop.\n- Also print node count, element count, and fixed-node count so the solid element and clamp are verified.", metadata))
    return rows


def main() -> int:
    groups = [
        ("fea_ancf_cable_records.jsonl", ancf_cable_records()),
        ("fea_euler_beam_records.jsonl", euler_beam_records()),
        ("fea_load_container_records.jsonl", load_container_records()),
        ("fea_hexa_plate_records.jsonl", hexa_records()),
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
