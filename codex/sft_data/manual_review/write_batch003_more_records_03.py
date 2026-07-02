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


def ancf_beam_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_ancf_beam_cantilever_curated.py").read_text(encoding="utf-8")
    title = "ANCF beam cantilever with ramped tip force"
    summary = "an SMC FEA mesh builds either ChElementBeamANCF_3243 or ChElementBeamANCF_3333 beam elements, fixes the root node, disables automatic mesh gravity, and applies a cosine-ramped Z tip force while HHT integration reports free-end displacement."
    diagnostics = ["element", "nodes", "elements", "tip", "tip_disp", "max_tip_disp", "tip_force_z", "ramp_formula", "length"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/beamsANCF.py",
        "source_group": "fea_misc",
        "domain": "fea_ancf_beam",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChMaterialBeamANCF", "ChNodeFEAxyzDDD", "ChNodeFEAxyzDD", "ChElementBeamANCF_3243", "ChElementBeamANCF_3333", "ChSolverMINRES", "ChTimestepperHHT", "ChVisualShapeFEA"],
        "constants": {"LENGTH": 5.0, "WIDTH": 0.10, "THICKNESS": 0.10, "RHO": 8000.0, "YOUNG": 4.0e8, "FMAX_Z": -500.0, "RAMP_TIME": 2.0, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.02 and 0.2 s no-vis runs passed for the default 3243 element; 3333 also passed a 0.02 s smoke run."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, 0, -9.8], "solver": "ChSolverMINRES", "timestepper": "ChTimestepperHHT"},
        "mesh": {"api": "ChMesh", "automatic_gravity": False},
        "material": {"api": "ChMaterialBeamANCF", "rho": 8000, "E": 400000000.0, "nu": 0, "shear_correction": "10*(1+nu)/(12+11*nu)"},
        "element_options": [
            {"name": "3243", "nodes": "ChNodeFEAxyzDDD", "element": "ChElementBeamANCF_3243", "elements": 8},
            {"name": "3333", "nodes": "ChNodeFEAxyzDD", "element": "ChElementBeamANCF_3333", "elements": 8},
        ],
        "load": {"location": "free tip node", "force": "Fz(t)=0.5*Fmax*(1-cos(pi*t/tc)), Fmax=-500 N, tc=2 s"},
        "visualization": ["FEA surface wireframe", "node dots", "undeformed reference"],
        "validation": {"equations": ["tip_disp=||tip(t)-tip(0)||"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono ANCF cantilever beam demo with a ramped load at the free end and a headless tip-deflection check?"
    precise = "Write a PyChrono ANCF beam cantilever that supports both ChElementBeamANCF_3243 and ChElementBeamANCF_3333, length 5 m, 0.10 x 0.10 m cross section, rho=8000, E=4e8, fixed root, mesh gravity disabled, cosine-ramped tip force Fz=0.5*(-500)*(1-cos(pi*t/2)) N, HHT integration, FEA wireframe/node visualization, dt=0.002, and no-vis diagnostics for element type, node count, element count, tip position, tip displacement, max displacement, and applied force."
    prefix = "pychrono_manual_gold_v2_000053"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono ANCF beam graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a flexible ANCF cantilever, not a rigid rod",
            "Translate the 3243/3333 options as two ANCF beam element families",
            "Preserve the fixed root and time-ramped free-end force",
            "Mention FEA surface and node visualization",
            "Ask for tip displacement and applied-force diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono ANCF beam graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve length, section dimensions, density, Young modulus, and shear correction",
            "Expose an element-type switch for ChElementBeamANCF_3243 and ChElementBeamANCF_3333",
            "Use ChNodeFEAxyzDDD for 3243 and ChNodeFEAxyzDD with two directors for 3333",
            "Apply the cosine ramp Fz(t)=0.5*Fmax*(1-cos(pi*t/tc)) at the free tip",
            "Validate element type, counts, tip displacement, max displacement, and tip_force_z",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a flexible ANCF beam cantilever with a ramped tip load.", think(
            "Use ChSystemSMC and ChMesh for the FEA model",
            "Create a ChMaterialBeamANCF section from rho, E, nu, and shear correction",
            "Create either 3243 or 3333 ANCF beam elements",
            "Fix the first node and load the last node in Z",
            "Use HHT and FEA visuals",
            "Report tip displacement and tip force",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for an 8-element, 5 m ANCF beam cantilever with selectable 3243/3333 elements and a cosine-ramped -Z tip load.", think(
            "Map the model to a ChMesh with automatic gravity disabled",
            "Map the material to ChMaterialBeamANCF",
            "Map the two element choices to their required ANCF node types",
            "Map the load to tip.SetForce using the cosine ramp equation",
            "Expose element, node/element counts, tip, tip_disp, max_tip_disp, and force",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC, ChMesh, ChMaterialBeamANCF, MINRES, and HHT",
            "Populate the mesh with 3243 nodes/elements by default and keep a 3333 option",
            "Fix the root node and disable automatic mesh gravity",
            "Compute Fz(t)=0.5*Fmax*(1-cos(pi*t/tc)) and apply it to the free tip node",
            "Add FEA surface wireframe plus node-dot visualization",
            "Print element type, counts, tip position, tip displacement, max displacement, force, and beam length",
            "Keep exact geometry, material, ramp force, HHT settings, and timestep" if strength == "precise" else "Choose stable defaults that preserve the ANCF cantilever and ramped-tip-load behavior",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis path verifies the flexible beam through tip displacement and the actual ramp force applied at the last node.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My ANCF beam demo blocks on input and has no reliable headless check. It also hides which element family is being used. How should I repair it?", think(
        "Keep the ANCF cantilever mechanism",
        "Replace interactive input with an argparse element-type option",
        "Use the correct node class for each ANCF element family",
        "Apply the time-ramped tip force inside the stepping loop",
        "Add FEA surface/node visuals and no-vis displacement diagnostics",
    ) + "\n\nTargeted repair:\n- Replace `input()` with `--element-type {3243,3333}` so automated runs do not hang.\n- Use `ChNodeFEAxyzDDD` with `ChElementBeamANCF_3243`; use `ChNodeFEAxyzDD` plus two director vectors with `ChElementBeamANCF_3333`.\n- Keep `mesh.SetAutomaticGravity(False)` if the benchmark is driven by the tip load, not gravity.\n- Add `ChVisualShapeFEA` surface and node-dot visuals.\n- Print `tip_disp`, `max_tip_disp`, and `tip_force_z` under `--no-vis`.", metadata))
    return rows


def ancf_shell_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_ancf_shell_plate_curated.py").read_text(encoding="utf-8")
    title = "ANCF shell plate with fixed edge and gravity"
    summary = "a 10 by 2 grid of ChElementShellANCF_3423 elements uses ChNodeFEAxyzD nodes with directors, fixes the x=0 edge, applies -Z gravity, and integrates with HHT while tracking the free-corner displacement."
    diagnostics = ["nodes", "elements", "fixed_nodes", "tip", "tip_disp", "max_tip_disp", "min_tip_z", "element", "grid", "thickness"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/shellsANCF.py",
        "source_group": "fea_misc",
        "domain": "fea_ancf_shell",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzD", "ChMaterialShellANCF", "ChElementShellANCF_3423", "ChSolverMINRES", "ChTimestepperHHT", "ChVisualShapeFEA"],
        "constants": {"PLATE_X": 1.0, "PLATE_Y": 0.10, "THICKNESS": 0.01, "DIV_X": 10, "DIV_Y": 2, "RHO": 500.0, "YOUNG": 2.1e7, "STEP": 0.005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.02 and 0.2 s no-vis runs passed; free corner moves under gravity while the fixed x=0 edge stays constrained."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, 0, -9.8], "solver": "ChSolverMINRES", "timestepper": "ChTimestepperHHT"},
        "mesh": {"api": "ChMesh", "grid": [10, 2], "nodes": "33 ChNodeFEAxyzD", "elements": "20 ChElementShellANCF_3423"},
        "material": {"api": "ChMaterialShellANCF", "rho": 500, "E": [21000000.0, 21000000.0, 21000000.0], "nu": [0.3, 0.3, 0.3], "G": "E/(2*(1+nu))"},
        "boundary_conditions": {"fixed_edge": "all nodes with x=0"},
        "visualization": ["node speed colormap", "surface wireframe with undeformed reference", "node dots"],
        "validation": {"equations": ["tip_disp=||tip(t)-tip(0)||", "min_tip_z=min tip.z"], "diagnostics": diagnostics},
    }
    weak = "Can you make a small ANCF shell plate in PyChrono, clamped on one edge and sagging under gravity, with a no-vis tip check?"
    precise = "Write a PyChrono ANCF shell plate demo using a 1.0 by 0.10 m plate, thickness 0.01, 10 by 2 ChElementShellANCF_3423 elements, ChNodeFEAxyzD nodes with directors (0,0,1), fixed x=0 edge, ChMaterialShellANCF with rho=500 and E=(2.1e7,2.1e7,2.1e7), gravity (0,0,-9.8), MINRES plus HHT alpha=-0.2, dt=0.005, FEA surface/node visuals, and no-vis diagnostics for free-corner displacement and min tip z."
    prefix = "pychrono_manual_gold_v2_000054"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono ANCF shell graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a flexible ANCF shell plate",
            "Translate ChNodeFEAxyzD as shell nodes with director vectors",
            "Translate ChElementShellANCF_3423 as four-node ANCF shell elements",
            "Mention the fixed x=0 edge and -Z gravity",
            "Ask for free-corner displacement and minimum z diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono ANCF shell graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the 10 by 2 mesh, plate dimensions, thickness, material vectors, and gravity",
            "Create ChNodeFEAxyzD nodes and cast them for ChElementShellANCF_3423.SetNodes",
            "Clamp the x=0 edge",
            "Use MINRES and HHT with the specified tolerances",
            "Validate node/element/fixed counts, tip displacement, max displacement, and min tip z",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a gravity-loaded ANCF shell plate with one edge clamped.", think(
            "Use ChSystemSMC and ChMesh",
            "Create ChNodeFEAxyzD nodes on a rectangular grid",
            "Create ChMaterialShellANCF and ChElementShellANCF_3423 elements",
            "Fix the x=0 edge",
            "Use HHT and FEA visual shapes",
            "Report free-corner displacement",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a 10x2 ANCF shell plate using ChElementShellANCF_3423, fixed x=0 edge, gravity in -Z, and free-corner displacement diagnostics.", think(
            "Map the grid to 33 ChNodeFEAxyzD nodes",
            "Map each cell to one ChElementShellANCF_3423 with one layer",
            "Map isotropic-like material constants to ChMaterialShellANCF vectors",
            "Map the support to node.SetFixed(True) on the first column",
            "Expose tip displacement, max tip displacement, min tip z, and grid size",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC, ChMesh, MINRES, and HHT",
            "Create a rectangular grid of ChNodeFEAxyzD nodes with director (0,0,1)",
            "Cast nodes to ChNodeFEAxyzD and connect ChElementShellANCF_3423 elements",
            "Add one material layer per shell element",
            "Fix the x=0 edge and let gravity drive the plate",
            "Add speed colormap, undeformed wireframe, and node-dot FEA visualization",
            "Print node/element/fixed counts, tip position, displacement, max displacement, min tip z, grid, and thickness",
            "Keep exact plate dimensions, divisions, material constants, gravity, HHT settings, and timestep" if strength == "precise" else "Choose stable defaults that preserve the clamped ANCF shell sagging mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe tip displacement and min-tip-z diagnostics make the shell deformation visible even in headless validation.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My ANCF shell script creates nodes and elements, but the plate does not assemble correctly and the no-vis output is not useful. What should I fix?", think(
        "Keep the ANCF shell grid and fixed-edge mechanism",
        "Use ChNodeFEAxyzD nodes with director vectors",
        "Cast nodes before passing them to ChElementShellANCF_3423.SetNodes",
        "Add a ChMaterialShellANCF layer with thickness on every element",
        "Track free-corner displacement using a copied initial position",
    ) + "\n\nTargeted repair:\n- Build the shell grid from `fea.ChNodeFEAxyzD(position, director)` nodes.\n- Use `CastToChNodeFEAbase` and `CastToChNodeFEAxyzD` before `ChElementShellANCF_3423.SetNodes(...)`.\n- Call `element.AddLayer(thickness, angle, material)` for every element.\n- Fix the x=0 edge, not just one corner, if the request asks for a clamped edge.\n- Print `tip_disp`, `max_tip_disp`, and `min_tip_z` in `--no-vis`.", metadata))
    return rows


def bst_shell_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_bst_shell_grid_curated.py").read_text(encoding="utf-8")
    title = "BST triangular shell grid with boundary-neighbor nodes"
    summary = "a 6 by 6 rectangular grid is split into 72 ChElementShellBST triangular shell elements, with Kirchhoff material, explicit neighbor nodes for bending, a fixed x=0 edge, gravity in -Y, and a free-corner displacement diagnostic."
    diagnostics = ["nodes", "elements", "fixed_nodes", "tip", "tip_disp", "max_tip_disp", "min_tip_y", "element", "grid", "triangles"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/shellsBST.py",
        "source_group": "fea_misc",
        "domain": "fea_bst_shell",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyz", "ChElasticityKirchhoffIsothropic", "ChMaterialShellKirchhoff", "ChElementShellBST", "ChSolverMINRES", "ChTimestepperEulerImplicitLinearized", "ChVisualShapeFEA"],
        "constants": {"GRID_X": 6, "GRID_Z": 6, "TRIANGLES": 72, "THICKNESS": 0.01, "DENSITY": 100.0, "YOUNG": 6.0e4, "STEP": 0.002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with finite free-corner displacement and 72 BST triangles."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "gravity": [0, -9.81, 0], "solver": "ChSolverMINRES", "timestepper": "ChTimestepperEulerImplicitLinearized"},
        "mesh": {"api": "ChMesh", "nodes": 49, "elements": "72 ChElementShellBST triangles", "grid": [6, 6]},
        "material": {"api": "ChMaterialShellKirchhoff", "elasticity": "ChElasticityKirchhoffIsothropic(E=6e4, nu=0)", "density": 100},
        "element_pattern": "two ChElementShellBST triangles per rectangular cell with adjacent boundary-neighbor nodes or None at free boundaries",
        "boundary_conditions": {"fixed_edge": "x=0 node column"},
        "validation": {"equations": ["tip_disp=||tip(t)-tip(0)||", "min_tip_y=min tip.y"], "diagnostics": diagnostics},
    }
    weak = "Can you make a PyChrono triangular BST shell grid that bends under gravity and prints a no-vis free-corner displacement?"
    precise = "Write a PyChrono BST shell demo with a 1 by 1 grid split into 6 by 6 cells and 72 ChElementShellBST triangles, ChNodeFEAxyz nodes, ChElasticityKirchhoffIsothropic(E=6e4, nu=0), ChMaterialShellKirchhoff density 100, thickness 0.01, fixed x=0 edge, gravity (0,-9.81,0), MINRES plus EulerImplicitLinearized, dt=0.002, FEA shell and node-dot visualization, and no-vis diagnostics for node/triangle counts, fixed nodes, free-corner displacement, max displacement, and min tip y."
    prefix = "pychrono_manual_gold_v2_000055"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono BST-shell graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a triangular Kirchhoff/BST shell mesh",
            "Translate two ChElementShellBST triangles per cell as the shell discretization",
            "Mention neighbor nodes because BST bending uses adjacent triangle information",
            "Preserve the fixed edge and gravity direction",
            "Ask for free-corner displacement and triangle-count diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono BST-shell graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve 49 nodes, 72 BST triangles, thickness, density, E, nu, and gravity",
            "Create ChNodeFEAxyz nodes on the square grid",
            "Pass boundary-neighbor nodes to ChElementShellBST.SetNodes and use None on outer boundaries",
            "Use MINRES and EulerImplicitLinearized",
            "Validate fixed count, tip displacement, max displacement, min tip y, grid, and triangle count",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono API graph for a fixed-edge triangular shell sheet using BST elements.", think(
            "Use ChSystemSMC and ChMesh",
            "Create ChNodeFEAxyz grid nodes",
            "Create ChMaterialShellKirchhoff from Kirchhoff isotropic elasticity",
            "Split each rectangular cell into two ChElementShellBST triangles",
            "Fix the x=0 edge and integrate under gravity",
            "Report free-corner displacement",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a 6x6 BST triangular shell mesh with Kirchhoff material, fixed x=0 edge, gravity in -Y, and no-vis tip displacement diagnostics.", think(
            "Map the mesh to 49 ChNodeFEAxyz nodes",
            "Map the shell elements to 72 ChElementShellBST triangles",
            "Map neighbor data to SetNodes(..., boundary_1, boundary_2, boundary_3)",
            "Map the material to ChElasticityKirchhoffIsothropic plus ChMaterialShellKirchhoff",
            "Expose node count, triangle count, fixed count, tip_disp, max_tip_disp, and min_tip_y",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC, ChMesh, MINRES, and EulerImplicitLinearized",
            "Create the square ChNodeFEAxyz grid and fix the x=0 edge",
            "Create Kirchhoff isotropic elasticity and ChMaterialShellKirchhoff",
            "Create two ChElementShellBST triangles per cell with neighbor nodes where available",
            "Add shell-resolution and node-dot FEA visuals",
            "Integrate under gravity and track the free corner",
            "Print counts, fixed nodes, tip, tip displacement, max displacement, min tip y, grid, and triangle count",
            "Keep exact grid size, thickness, density, E, gravity, solver, and timestep" if strength == "precise" else "Choose stable defaults that preserve the BST triangular-shell grid mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis example is about triangular shell bending; the neighbor nodes in `SetNodes` are part of the physical shell formulation, not visualization geometry.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My BST shell grid renders triangles, but the bending response is wrong and boundary cells look suspicious. What should I repair?", think(
        "Keep the triangular BST shell mesh",
        "Check the two-triangle-per-cell node ordering",
        "Provide neighbor nodes to ChElementShellBST.SetNodes for interior bending terms",
        "Use None only where the triangle is on the external boundary",
        "Validate with triangle count and free-corner displacement",
    ) + "\n\nTargeted repair:\n- Do not call `SetNodes` with only the three triangle vertices for every element; interior BST elements need adjacent boundary-neighbor nodes.\n- Split each quad cell into two consistently ordered triangles.\n- Pass `None` only when a neighbor is outside the mesh boundary.\n- Add `ChVisualShapeFEA` shell and node-dot visuals so the triangular grid can be inspected.\n- Print `elements=2*GRID_X*GRID_Z`, `fixed_nodes`, `tip_disp`, and `min_tip_y` in no-vis mode.", metadata))
    return rows


def reissner_shell_records() -> list[dict]:
    code = (MANUAL_DIR / "fea_reissner_shell_cantilever_curated.py").read_text(encoding="utf-8")
    title = "Reissner four-node shell cantilever with static tip load"
    summary = "a 12 by 1 cantilever strip uses ChElementShellReissner4 elements and ChNodeFEAxyzrot nodes, fixes the root edge, applies a lumped transverse load to the free edge, solves statically with SparseQR, and reports the average free-edge displacement."
    diagnostics = ["nodes", "elements", "fixed_nodes", "loaded_nodes", "tip", "tip_disp", "tip_disp_norm", "load_y", "static_solve"]
    metadata = {
        "source_file": "pychrono_demos/fea/misc/shells.py",
        "source_group": "fea_misc",
        "domain": "fea_reissner_shell_static",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzrot", "ChElasticityReissnerIsothropic", "ChMaterialShellReissner", "ChElementShellReissner4", "ChSolverSparseQR", "ChTimestepperEulerImplicit", "ChVisualShapeFEA"],
        "constants": {"RECT_LENGTH": 10.0, "RECT_WIDTH": 1.0, "RECT_THICKNESS": 0.10, "DIV_LENGTH": 12, "DIV_WIDTH": 1, "YOUNG": 1.2e6, "TIP_LOAD_Y": 4.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_003_partial",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "Static no-vis run passed with finite free-edge displacement; initial MINRES/nonlinear version produced NaN and was replaced by SparseQR DoStaticLinear."},
    }
    graph = {
        "system": {"api": "ChSystemSMC", "solver": "ChSolverSparseQR", "analysis": "DoStaticLinear"},
        "mesh": {"api": "ChMesh", "automatic_gravity": False, "nodes": "26 ChNodeFEAxyzrot", "elements": "12 ChElementShellReissner4", "grid": [12, 1]},
        "material": {"api": "ChMaterialShellReissner", "elasticity": "ChElasticityReissnerIsothropic(E=1.2e6, nu=0, shear=1.0, damping=0.01)", "density": 0},
        "boundary_conditions": {"fixed_edge": "x=0 edge nodes", "loaded_edge": "x=L edge nodes"},
        "load": {"free_edge_total_force": [0, 4, 0], "distributed_as": "equal nodal forces on the two free-edge nodes"},
        "validation": {"equations": ["tip_disp=average(end_nodes(t))-average(end_nodes(0))"], "diagnostics": diagnostics},
    }
    weak = "Can you make a static PyChrono Reissner shell cantilever and print the free-edge displacement without opening the visualizer?"
    precise = "Write a PyChrono Reissner shell cantilever benchmark with a 10 by 1 m strip, thickness 0.10, 12 by 1 ChElementShellReissner4 elements, ChNodeFEAxyzrot nodes with zero nodal mass/inertia, ChElasticityReissnerIsothropic(E=1.2e6, nu=0, shear=1.0, damping=0.01), root edge fixed, total free-edge force (0,4,0) split across the two end nodes, SparseQR, DoStaticLinear, FEA shell/frame visualization, and no-vis diagnostics for fixed/loaded node counts and average free-edge displacement."
    prefix = "pychrono_manual_gold_v2_000056"
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono Reissner-shell graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a static four-node Reissner shell cantilever",
            "Translate ChNodeFEAxyzrot as shell nodes with rotational DOFs",
            "Translate ChElementShellReissner4 and ChMaterialShellReissner as the shell model",
            "Mention fixed root edge and lumped free-edge transverse load",
            "Ask for average free-edge displacement diagnostics",
        ) + "\n\n" + weak, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono Reissner-shell graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve dimensions, 12 by 1 grid, Reissner material constants, zero density, and tip load",
            "Create ChNodeFEAxyzrot nodes and ChElementShellReissner4 elements",
            "Fix the x=0 edge and split the total Y load over the end nodes",
            "Use SparseQR and DoStaticLinear for a finite static response",
            "Validate node/element/fixed/loaded counts and average tip displacement",
        ) + "\n\n" + precise, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a static Reissner shell strip with one edge fixed and the other edge loaded.", think(
            "Use ChSystemSMC and ChMesh",
            "Create ChNodeFEAxyzrot nodes for shell rotations",
            "Create ChElementShellReissner4 elements with a Reissner material layer",
            "Fix the root edge and apply equal nodal loads at the free edge",
            "Use SparseQR and DoStaticLinear",
            "Report average free-edge displacement",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the object graph for a 12x1 Reissner4 shell cantilever with root-edge clamp, total Y tip load 4 N, SparseQR static solve, and average free-edge displacement output.", think(
            "Map the strip to 26 ChNodeFEAxyzrot nodes",
            "Map each cell to ChElementShellReissner4",
            "Map material to ChElasticityReissnerIsothropic plus ChMaterialShellReissner",
            "Map boundary/load sets to fixed start nodes and loaded end nodes",
            "Expose tip displacement vector, norm, load_y, node counts, and static solve type",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak), (6, "precise", precise)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemSMC and a ChMesh with automatic gravity disabled",
            "Create ChNodeFEAxyzrot nodes with zero mass/inertia on the shell grid",
            "Create ChElasticityReissnerIsothropic, ChMaterialShellReissner, and ChElementShellReissner4 layers",
            "Fix the root edge and split the total Y load over the free-edge nodes",
            "Use SparseQR and DoStaticLinear for the static benchmark",
            "Add FEA shell wireframe and node-frame visualization",
            "Print counts, average free-edge position, displacement vector/norm, load, element type, grid, and static solve",
            "Keep exact strip dimensions, material constants, load split, SparseQR, and static solve" if strength == "precise" else "Choose stable defaults that preserve the Reissner shell cantilever benchmark",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe static output uses the average of the loaded edge nodes, which is more robust than tracking only one corner of the strip.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "My Reissner shell benchmark returns NaN displacement in headless mode. What should I change before using it as training data?", think(
        "Keep the Reissner4 shell cantilever",
        "Check solver and analysis type before changing the physical model",
        "Use ChSolverSparseQR for the static shell baseline",
        "Use DoStaticLinear when the benchmark is intended as a linear static check",
        "Validate finite displacement and report fixed/loaded node counts",
    ) + "\n\nTargeted repair:\n- Use `ChSolverSparseQR` with sparsity-pattern learning for the static shell solve.\n- Prefer `DoStaticLinear()` for the linear Reissner cantilever baseline; nonlinear static iterations with an unsuitable solver can produce NaNs.\n- Keep `mesh.SetAutomaticGravity(False)` when the response should come only from the free-edge load.\n- Apply the total free-edge load as equal nodal forces on the end nodes.\n- Reject the record unless `tip_disp_norm` is finite in `--no-vis` output.", metadata))
    return rows


def main() -> int:
    groups = [
        ("fea_ancf_beam_cantilever_records.jsonl", ancf_beam_records()),
        ("fea_ancf_shell_plate_records.jsonl", ancf_shell_records()),
        ("fea_bst_shell_grid_records.jsonl", bst_shell_records()),
        ("fea_reissner_shell_cantilever_records.jsonl", reissner_shell_records()),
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
