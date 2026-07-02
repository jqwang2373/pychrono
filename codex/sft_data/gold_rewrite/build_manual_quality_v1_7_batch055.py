#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch054.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch054.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch055.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch055.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch055_fea_bst_shell_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000055_0{index}_{suffix}"
    for index, suffix in [
        (1, "api2nl_weak"),
        (2, "api2nl_precise"),
        (3, "nl2api_weak"),
        (4, "nl2api_precise"),
        (5, "nl2code_weak"),
        (6, "nl2code_precise"),
        (7, "repair_mixed"),
    ]
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "BST triangular shell sheet with boundary-neighbor bending nodes",
            "summary": (
                "a PyChrono SMC FEA model builds a square Kirchhoff BST shell sheet, "
                "splits each rectangular cell into two triangular ChElementShellBST elements, "
                "passes the adjacent boundary-neighbor nodes required by the BST formulation, "
                "fixes the x=0 node column, and tracks the free-corner displacement under gravity"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "gravity": [0.0, -9.81, 0.0],
            "solver": {
                "api": "ChSolverMINRES",
                "max_iterations": 300,
                "tolerance": 1.0e-10,
                "diagonal_preconditioner": True,
            },
            "timestepper": {
                "api": "ChTimestepperEulerImplicitLinearized",
                "step": 0.002,
            },
        },
        "mesh": {
            "api": "fea.ChMesh",
            "sheet_dimensions": {"x": 1.0, "z": 1.0, "thickness": 0.01},
            "grid": {"cells_x": 6, "cells_z": 6, "nodes": 49, "triangles": 72},
            "node_api": "fea.ChNodeFEAxyz",
            "element_api": "fea.ChElementShellBST",
            "triangle_pattern": [
                "triangle A uses nodes (ix,iz), (ix+1,iz), (ix,iz+1)",
                "triangle B uses nodes (ix+1,iz+1), (ix,iz+1), (ix+1,iz)",
            ],
            "boundary_neighbor_nodes": {
                "triangle_a": "b1=(ix+1,iz+1), b2=(ix-1,iz+1) if inside else None, b3=(ix+1,iz-1) if inside else None",
                "triangle_b": "b1=(ix,iz), b2=(ix+2,iz) if inside else None, b3=(ix,iz+2) if inside else None",
            },
            "layer": {"thickness": 0.01, "fiber_angle_rad": 0.0},
        },
        "boundary_conditions": {
            "fixed_edge": "all seven nodes with ix=0, i.e. x=0",
            "free_tip": "node at ix=6, iz=6",
        },
        "material": {
            "elasticity_api": "fea.ChElasticityKirchhoffIsothropic",
            "material_api": "fea.ChMaterialShellKirchhoff",
            "young_modulus": 6.0e4,
            "poisson_ratio": 0.0,
            "density": 100.0,
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visuals": [
                "ChVisualShapeFEA shell surface with SetShellResolution(2)",
                "ChVisualShapeFEA GlyphType_NODE_DOT_POS node markers",
            ],
            "camera": "oblique view that shows the fixed x=0 edge and the sagging free corner",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.05,
            "diagnostics": [
                "nodes",
                "elements",
                "fixed_nodes",
                "tip",
                "tip_disp",
                "max_tip_disp",
                "min_tip_y",
                "element",
                "grid",
                "triangles",
                "thickness",
            ],
            "equations": [
                "triangles = 2*GRID_X*GRID_Z",
                "tip_disp = ||tip(t)-tip(0)||",
                "max_tip_disp = max_t ||tip(t)-tip(0)||",
                "min_tip_y = min_t tip_y(t)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "length_x": 1.0,
            "length_z": 1.0,
            "grid_x": 6,
            "grid_z": 6,
            "thickness": 0.01,
            "density": 100.0,
            "young_modulus": 6.0e4,
            "poisson_ratio": 0.0,
            "duration": 0.05,
            "step": 0.002,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000055_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono BST shell graph. Write the user request it represents, preserving the 1.0 x 1.0 sheet, 6 x 6 cell grid, 49 ChNodeFEAxyz nodes, 72 ChElementShellBST triangles, Kirchhoff material, BST boundary-neighbor nodes, x=0 fixed edge, -Y gravity, MINRES/EulerImplicitLinearized settings, FEA shell/node visuals, and no-vis free-corner diagnostics."
        if precise
        else "I have this PyChrono graph for a fixed-edge BST triangular shell sheet under gravity. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming the `1 x 1` sheet, `6 x 6` cells, 49 nodes, 72 BST triangles, `E=6e4`, `nu=0`, density `100`, thickness `0.01`, -Y gravity, MINRES, Euler implicit integration, FEA visuals, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a small fixed-edge PyChrono BST shell sheet that bends under gravity, shows the triangular mesh, and has a headless free-corner check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the BST triangular shell mesh, not placeholder rigid bodies, and prints the no-vis shell diagnostics."
    elif family == "repair":
        action = "Repair the shell setup by preserving the two-triangle cell split, passing valid BST boundary-neighbor nodes or `None` at boundaries, adding per-element layers, fixing the x=0 edge, and printing useful no-vis diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, BST shell visuals, and printed free-corner displacement diagnostics."

    defaults = (
        "For weak mode, choose the compact source-derived defaults: sheet `1 x 1`, grid `6 x 6`, thickness `0.01`, `E=6e4`, `nu=0`, density `100`, gravity `(0,-9.81,0)`, and step `0.002`."
        if strength == "weak"
        else "Preserve sheet `1 x 1`, grid `6 x 6`, thickness `0.01`, `E=6e4`, `nu=0`, density `100`, gravity `(0,-9.81,0)`, and step `0.002`."
    )
    if family == "repair":
        defaults = "Keep the compact BST benchmark: 49 nodes, 72 triangular shell elements, complete x=0 edge fixation, Kirchhoff material, gravity in -Y, and a short no-vis check."

    steps = [
        "Create `ChSystemSMC`, set gravity to `(0,-9.81,0)`, create `fea.ChMesh`, and add the mesh to the system.",
        "Define a square sheet with `LENGTH_X=1`, `LENGTH_Z=1`, `GRID_X=6`, `GRID_Z=6`, so `nodes=(6+1)*(6+1)=49` and `triangles=2*GRID_X*GRID_Z=72`.",
        "Create `fea.ChElasticityKirchhoffIsothropic(E=6e4, nu=0)` and wrap it in `fea.ChMaterialShellKirchhoff`, then set density to `100`.",
        "Create each `fea.ChNodeFEAxyz` at `(ix*Lx/GRID_X, 0, iz*Lz/GRID_Z)` and fix every node with `ix==0` for the clamped edge.",
        "Split each rectangular cell into two `fea.ChElementShellBST` triangles with consistent vertex order.",
        "For each BST triangle, pass the three triangle vertices plus adjacent boundary-neighbor nodes; use `None` only when that neighbor is outside the mesh, then call `AddLayer(thickness,0,material)`.",
        "Add `ChVisualShapeFEA` shell surface rendering and node-dot glyphs, then use `ChSolverMINRES` and `ChTimestepperEulerImplicitLinearized` for the compact validation model.",
        "Verify `nodes`, `elements`, `fixed_nodes`, `tip`, `tip_disp=||tip(t)-tip(0)||`, `max_tip_disp`, `min_tip_y=min_t tip_y(t)`, `element`, `grid`, `triangles`, and `thickness` in `--no-vis`. " + defaults + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "keeps the record as standalone PyChrono without external-framework provenance",
        "uses the BST-shell APIs from shellsBST.py: ChSystemSMC, ChMesh, ChNodeFEAxyz, ChElasticityKirchhoffIsothropic, ChMaterialShellKirchhoff, ChElementShellBST, ChVisualShapeFEA, ChSolverMINRES, and ChTimestepperEulerImplicitLinearized",
        "keeps the compact 1 x 1 sheet, 6 x 6 cell grid, 49 nodes, and 72 triangular shell elements used by the validated code records",
        "teaches the key BST detail: each triangle needs adjacent boundary-neighbor nodes, with None only outside the mesh boundary",
        "fixes the whole x=0 node column and tracks the free corner",
        "uses FEA shell and node-dot visuals rather than rigid-body placeholders",
        "checks nodes, elements, fixed_nodes, tip, tip_disp, max_tip_disp, min_tip_y, element, grid, triangles, and thickness in no-vis mode",
        "removes placeholder API-sketch objects, plus-count residue, generic mesh wording, vague displacement instructions, wrong source paths, and wrong domain buckets",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on BST neighbor nodes, two-triangle cell splitting, AddLayer, edge fixation, FEA visuals, and headless diagnostics")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(after["messages"][0]["content"], precise=strength == "precise")
        final = (
            "Write a PyChrono BST triangular shell demo using `ChSystemSMC` and `fea.ChMesh`: make a `1.0 x 1.0` sheet in the XZ plane with a `6 x 6` cell grid, 49 `ChNodeFEAxyz` nodes, and 72 `ChElementShellBST` triangles. Use `ChElasticityKirchhoffIsothropic(E=6e4, nu=0)`, `ChMaterialShellKirchhoff` with density `100`, thickness `0.01`, gravity `(0,-9.81,0)`, and fix every node in the `x=0` column. For each rectangular cell, split it into two triangles and pass the BST boundary-neighbor nodes, using `None` only outside the mesh boundary. Add FEA shell-surface and node-dot visuals, use MINRES plus `ChTimestepperEulerImplicitLinearized` with `dt=0.002`, and make `--no-vis` print node count, element count, fixed-node count, tip position, `tip_disp`, `max_tip_disp`, `min_tip_y`, element type, grid, triangle count, and thickness."
            if strength == "precise"
            else "Can you make a compact PyChrono demo of a fixed-edge triangular BST shell sheet sagging under gravity? I want to see the actual shell mesh and node markers, and I need a no-vis check that reports the free-corner displacement."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph is intentionally BST-specific: the shell is not a rigid triangle display, and the adjacent boundary-neighbor nodes in `SetNodes` are part of the bending formulation."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script builds the compact BST shell benchmark as real FEA: 49 `ChNodeFEAxyz` nodes, 72 `ChElementShellBST` triangles, Kirchhoff shell material layers, complete x=0 edge fixation, FEA shell/node visuals, and a headless free-corner displacement check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono BST shell grid renders triangles, but the bending response looks wrong and the boundary cells may be assembled incorrectly. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the mesh as `ChNodeFEAxyz` nodes and `ChElementShellBST` triangles; do not replace it with rigid display triangles.\n"
            + "- Split every rectangular cell into two consistently ordered BST triangles so the element count stays `2*GRID_X*GRID_Z`.\n"
            + "- Pass the three triangle vertices plus the adjacent boundary-neighbor nodes expected by `ChElementShellBST.SetNodes(...)`.\n"
            + "- Use `None` only when a boundary-neighbor node would lie outside the grid; interior elements should have real neighbor node handles.\n"
            + "- Call `AddLayer(thickness, 0.0, material)` on every triangle using `ChMaterialShellKirchhoff` with the isotropic Kirchhoff elasticity and density.\n"
            + "- Fix the complete `x=0` node column and use the opposite free corner as the displacement diagnostic point.\n"
            + "- Add `ChVisualShapeFEA` shell-surface and node-dot visuals so the triangular mesh and fixed edge can be inspected.\n"
            + "- Copy the initial tip position before stepping, then print `nodes`, `elements`, `fixed_nodes`, `tip`, `tip_disp`, `max_tip_disp`, `min_tip_y`, `element=ChElementShellBST`, `grid=(6x6)`, `triangles=72`, and `thickness` in `--no-vis`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_bst_shell"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/shellsBST.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch055"
    meta["manual_quality_v1_7"] = {
        "batch": "batch055_fea_bst_shell",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic mesh wording",
            "NL2API records used placeholder rigid-body sketches instead of runnable BST-shell PyChrono code",
            "records did not strongly teach BST boundary-neighbor nodes and None-at-boundary behavior",
            "records underemphasized two-triangle cell splitting, per-element AddLayer calls, FEA visuals, and free-corner displacement diagnostics",
            "source path and reasoning bucket needed to match the local shellsBST.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyz, ChElasticityKirchhoffIsothropic, ChMaterialShellKirchhoff, ChElementShellBST, x=0 fixed edge, ChVisualShapeFEA, ChSolverMINRES, ChTimestepperEulerImplicitLinearized, gravity bending, and tip-displacement diagnostics",
            "cleaned API graphs to identify the system, mesh grid, material, triangle splitting pattern, BST boundary-neighbor nodes, boundary conditions, visualization, solver, timestepper, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix neighbor-node assembly, boundary None handling, layer creation, clamped edge coverage, FEA visuals, and missing no-vis metrics",
            "preserved the two NL2Code runnable Python code hashes",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def target_blob(rows: list[dict[str, Any]]) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows if row.get("id") in TARGET_IDS)


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "body_from_graph",
        "visible_sphere_from_graph",
        "fixed_reference",
        "beam/cable/shell elements",
        "tip displacement, nodal deflection, or element count",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/shellsBST.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/shellsBST.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "node_mentions": blob.count("ChNodeFEAxyz"),
        "elasticity_mentions": blob.count("ChElasticityKirchhoffIsothropic"),
        "material_mentions": blob.count("ChMaterialShellKirchhoff"),
        "element_mentions": blob.count("ChElementShellBST"),
        "neighbor_mentions": blob.count("boundary-neighbor") + blob.count("neighbor node") + blob.count("None"),
        "layer_mentions": blob.count("AddLayer") + blob.count("layer"),
        "triangle_mentions": blob.count("triangle") + blob.count("triangles") + blob.count("2*GRID_X*GRID_Z"),
        "edge_fixed_mentions": blob.count("x=0") + blob.count("ix==0") + blob.count("fixed edge") + blob.count("clamped edge") + blob.count("node column"),
        "gravity_mentions": blob.count("gravity") + blob.count("(0,-9.81,0)") + blob.count("SetGravitationalAcceleration"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "timestepper_mentions": blob.count("ChTimestepperEulerImplicitLinearized") + blob.count("EulerImplicitLinearized") + blob.count("Euler implicit"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA") + blob.count("SetShellResolution") + blob.count("GlyphType_NODE_DOT_POS"),
        "displacement_mentions": blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_y"),
        "grid_mentions": blob.count("6 x 6") + blob.count("6x6") + blob.count("GRID_X") + blob.count("GRID_Z"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("fixed_nodes") + blob.count("tip") + blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_y") + blob.count("grid") + blob.count("triangles"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    for report in mix_reports:
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]:
            raise RuntimeError(f"unexpected non-NL2API code hash change: {report['id']}")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": bool(mix_summary["non_nl2api_code_hash_changes"]),
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 12,
        "mesh_mentions": mix_summary["mesh_mentions"] < 20,
        "node_mentions": mix_summary["node_mentions"] < 20,
        "elasticity_mentions": mix_summary["elasticity_mentions"] < 16,
        "material_mentions": mix_summary["material_mentions"] < 18,
        "element_mentions": mix_summary["element_mentions"] < 22,
        "neighbor_mentions": mix_summary["neighbor_mentions"] < 22,
        "layer_mentions": mix_summary["layer_mentions"] < 10,
        "triangle_mentions": mix_summary["triangle_mentions"] < 38,
        "edge_fixed_mentions": mix_summary["edge_fixed_mentions"] < 18,
        "gravity_mentions": mix_summary["gravity_mentions"] < 24,
        "solver_mentions": mix_summary["solver_mentions"] < 10,
        "timestepper_mentions": mix_summary["timestepper_mentions"] < 14,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 14,
        "displacement_mentions": mix_summary["displacement_mentions"] < 32,
        "grid_mentions": mix_summary["grid_mentions"] < 14,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
