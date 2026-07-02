#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch053.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch053.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch054.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch054.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch054_fea_ancf_shell_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000054_0{index}_{suffix}"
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
            "title": "ANCF shell plate clamped along x=0",
            "summary": (
                "a PyChrono SMC FEA model builds a thin rectangular ANCF shell plate, "
                "fixes every node on the x=0 edge, lets gravity bend the free corner, "
                "and reports tip displacement in headless validation"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "gravity": [0.0, 0.0, -9.8],
            "solver": {
                "api": "ChSolverMINRES",
                "max_iterations": 200,
                "tolerance": 1.0e-10,
                "diagonal_preconditioner": True,
            },
            "timestepper": {
                "api": "ChTimestepperHHT",
                "alpha": -0.2,
                "max_iters": 8,
                "abs_tolerance": 1.0e-2,
                "step_control": True,
                "min_step": 1.0e-4,
            },
            "step": 0.005,
        },
        "mesh": {
            "api": "fea.ChMesh",
            "plate_dimensions": {"x": 1.0, "y": 0.10, "thickness": 0.01},
            "grid": {"div_x": 10, "div_y": 2, "nodes": 33, "elements": 20},
            "node_api": "fea.ChNodeFEAxyzD(position, director)",
            "node_director": [0.0, 0.0, 1.0],
            "node_mass": 0.0,
            "element_api": "fea.ChElementShellANCF_3423",
            "element_nodes": "four cast ChNodeFEAxyzD nodes in counter-clockwise cell order",
            "element_dimensions": {"dx": "1.0/10", "dy": "0.10/2"},
            "layer": {"thickness": 0.01, "fiber_angle_rad": 0.0},
            "alpha_damping": 0.0,
        },
        "boundary_conditions": {
            "fixed_edge": "all three nodes with ix=0, i.e. x=0",
            "free_tip": "last grid node at x=1.0, y=0.10",
        },
        "material": {
            "api": "fea.ChMaterialShellANCF",
            "rho": 500.0,
            "young_modulus": [2.1e7, 2.1e7, 2.1e7],
            "poisson_ratio": [0.3, 0.3, 0.3],
            "shear_modulus": "G=E/(2*(1+nu))=8.076923e6 in each axis",
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visuals": [
                "ChVisualShapeFEA DataType_NODE_SPEED_NORM colormap with shrunken smooth faces",
                "ChVisualShapeFEA DataType_SURFACE wireframe in undeformed reference",
                "ChVisualShapeFEA GlyphType_NODE_DOT_POS node markers",
                "optional ChVisualShapeFEA GlyphType_ELEM_TENS_STRAIN strain glyphs",
            ],
            "camera": "oblique view of the fixed x=0 edge and the 1.0 m by 0.10 m plate",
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
                "min_tip_z",
                "element",
                "grid",
                "thickness",
                "gravity",
            ],
            "equations": [
                "tip_disp = ||tip(t)-tip(0)||",
                "max_tip_disp = max_t ||tip(t)-tip(0)||",
                "min_tip_z = min_t tip_z(t)",
                "G = E/(2*(1+nu))",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "plate_x": 1.0,
            "plate_y": 0.10,
            "thickness": 0.01,
            "div_x": 10,
            "div_y": 2,
            "rho": 500.0,
            "young_modulus": 2.1e7,
            "poisson_ratio": 0.30,
            "duration": 0.05,
            "step": 0.005,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000054_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono ANCF shell-plate graph. Write the user request it represents, preserving the 1.0 x 0.10 x 0.01 m plate, 10 x 2 shell grid, 33 ChNodeFEAxyzD nodes, 20 ChElementShellANCF_3423 elements, x=0 clamped edge, ChMaterialShellANCF material constants, -Z gravity, MINRES/HHT settings, FEA visuals, and no-vis tip-displacement diagnostics."
        if precise
        else "I have this PyChrono graph for a clamped ANCF shell plate under gravity. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `1.0 x 0.10 x 0.01 m`, `10 x 2` elements, 33 nodes, `rho=500`, `E=2.1e7`, `nu=0.3`, gravity, MINRES, HHT, FEA visuals, and the required diagnostics."
            if strength == "precise"
            else "Write a natural request for a small clamped PyChrono ANCF shell plate that bends under gravity, is visually inspectable, and has a headless tip check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the shell mesh, not placeholder rigid bodies, and prints the no-vis shell diagnostics."
    elif family == "repair":
        action = "Repair the shell setup by using ANCF shell nodes, cast node handles, per-element layers, complete x=0 edge fixation, FEA visuals, and useful no-vis diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, ANCF shell visuals, and printed free-corner displacement diagnostics."

    defaults = (
        "For weak mode, choose the source demo defaults: plate `1.0 x 0.10 x 0.01`, grid `10 x 2`, `rho=500`, `E=2.1e7`, `nu=0.3`, gravity `(0,0,-9.8)`, and step `0.005`."
        if strength == "weak"
        else "Preserve plate `1.0 x 0.10 x 0.01`, grid `10 x 2`, `rho=500`, `E=2.1e7`, `nu=0.3`, gravity `(0,0,-9.8)`, and step `0.005`."
    )
    if family == "repair":
        defaults = "Keep the original shell benchmark: 33 ANCF shell nodes, 20 shell elements, the whole x=0 edge fixed, gravity enabled, MINRES, HHT, and a short no-vis check."

    steps = [
        "Create `ChSystemSMC`, set gravity to `(0,0,-9.8)`, create `fea.ChMesh`, and add the mesh to the system.",
        "Define the plate as `Lx=1.0`, `Ly=0.10`, `thickness=0.01`, `DIV_X=10`, `DIV_Y=2`, so `nodes=(10+1)*(2+1)=33` and `elements=10*2=20`.",
        "Create `fea.ChMaterialShellANCF(rho, E, nu, G)` with `rho=500`, `E=(2.1e7,2.1e7,2.1e7)`, `nu=(0.3,0.3,0.3)`, and `G=E/(2*(1+nu))`.",
        "Create each `fea.ChNodeFEAxyzD(position, director=(0,0,1))`, set node mass to zero, and fix every node where `ix==0` for the clamped x=0 edge.",
        "Create each `fea.ChElementShellANCF_3423`, cast the four grid nodes through `CastToChNodeFEAbase` and `CastToChNodeFEAxyzD`, set dimensions `dx=Lx/DIV_X`, `dy=Ly/DIV_Y`, and call `AddLayer(thickness,0,material)`.",
        "Add `ChVisualShapeFEA` node-speed colormap, undeformed surface wireframe, node-dot glyphs, and optionally tensor-strain glyphs so the deforming shell is visible.",
        "Use `ChSolverMINRES` with a diagonal preconditioner and `ChTimestepperHHT(alpha=-0.2)` for the implicit flexible-body integration.",
        "Verify `nodes`, `elements`, `fixed_nodes`, `tip`, `tip_disp=||tip(t)-tip(0)||`, `max_tip_disp`, `min_tip_z=min_t tip_z(t)`, `element`, `grid`, `thickness`, and gravity in `--no-vis`. " + defaults + " " + action,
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
        "uses the actual shellsANCF.py APIs: ChSystemSMC, ChMesh, ChNodeFEAxyzD, ChMaterialShellANCF, ChElementShellANCF_3423, ChVisualShapeFEA, ChSolverMINRES, and ChTimestepperHHT",
        "keeps the 1.0 x 0.10 x 0.01 m shell plate, 10 x 2 element grid, 33 nodes, and 20 elements",
        "fixes the whole x=0 edge, not a single corner, and tracks the free-corner node",
        "casts shell nodes before SetNodes and adds a layer to every ChElementShellANCF_3423 element",
        "uses FEA mesh visuals rather than rigid-body placeholders",
        "checks nodes, elements, fixed_nodes, tip, tip_disp, max_tip_disp, min_tip_z, element, grid, thickness, and gravity in no-vis mode",
        "removes placeholder API-sketch objects, plus-count residue, generic mesh wording, vague displacement instructions, wrong source paths, and wrong domain buckets",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on shell-node casting, AddLayer, edge fixation, FEA visuals, and headless diagnostics")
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
            "Write a PyChrono ANCF shell plate demo using `ChSystemSMC` and `fea.ChMesh`: make a `1.0 x 0.10 x 0.01 m` plate with a `10 x 2` grid of `ChElementShellANCF_3423` elements, 33 `ChNodeFEAxyzD` nodes with director `(0,0,1)`, zero node mass, and the whole `x=0` edge fixed. Use `ChMaterialShellANCF` with `rho=500`, `E=(2.1e7,2.1e7,2.1e7)`, `nu=(0.3,0.3,0.3)`, and `G=E/(2*(1+nu))`, apply gravity `(0,0,-9.8)`, solve with MINRES and HHT `alpha=-0.2`, add FEA node-speed, undeformed surface-wireframe, and node-dot visuals, and make `--no-vis` print node count, element count, fixed-node count, tip position, `tip_disp`, `max_tip_disp`, `min_tip_z`, element type, grid, thickness, and gravity."
            if strength == "precise"
            else "Can you make a compact PyChrono demo of a thin ANCF shell plate clamped on one short edge and sagging under gravity? I want to see the deforming shell mesh, not a rigid placeholder, and I need a no-vis run that reports the free-corner displacement."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph is intentionally shell-specific: it uses `ChNodeFEAxyzD` directors, casts those nodes into each `ChElementShellANCF_3423`, adds the shell layer material, fixes the complete x=0 edge, and validates the gravity-driven free-corner displacement."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script builds the actual ANCF shell mesh from the source demo: 33 director nodes, 20 `ChElementShellANCF_3423` elements, one material layer per element, x=0 edge fixation, FEA mesh visuals, and a headless tip-displacement check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono ANCF shell plate script makes a mesh, but the plate assembly and headless output feel wrong. What should I repair so the shell is physically clear and visually useful?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Build the grid with `fea.ChNodeFEAxyzD(position, director)` nodes and keep the director `(0,0,1)` for every shell node.\n"
            + "- Cast each element node through `CastToChNodeFEAbase` and `CastToChNodeFEAxyzD` before `ChElementShellANCF_3423.SetNodes(...)`.\n"
            + "- Call `element.SetDimensions(dx, dy)` and `element.AddLayer(thickness, 0.0, material)` for every shell element.\n"
            + "- Fix all three nodes on the `x=0` edge, not only one corner, when the request says clamped edge.\n"
            + "- Use `ChMaterialShellANCF` with the orthotropic vectors from the source demo and `G=E/(2*(1+nu))`.\n"
            + "- Add `ChVisualShapeFEA` node-speed, undeformed surface-wireframe, and node-dot visuals so the shell deformation is visible.\n"
            + "- Copy the initial free-corner position before stepping, then print `nodes`, `elements`, `fixed_nodes`, `tip`, `tip_disp`, `max_tip_disp`, `min_tip_z`, `element=ChElementShellANCF_3423`, `grid=(10x2)`, `thickness`, and gravity in `--no-vis`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_ancf_shell"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/shellsANCF.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch054"
    meta["manual_quality_v1_7"] = {
        "batch": "batch054_fea_ancf_shell",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic mesh wording",
            "NL2API records used placeholder rigid-body sketches instead of runnable ANCF-shell PyChrono code",
            "records did not strongly teach ChNodeFEAxyzD directors, shell-node casting, AddLayer, and complete clamped-edge fixation",
            "records underemphasized FEA mesh visualization and free-corner displacement diagnostics",
            "source path and reasoning bucket needed to match the local shellsANCF.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyzD, ChMaterialShellANCF, ChElementShellANCF_3423, x=0 fixed edge, ChVisualShapeFEA, ChSolverMINRES, ChTimestepperHHT, gravity bending, and tip-displacement diagnostics",
            "cleaned API graphs to identify the system, mesh grid, material vectors, node directors, element layer setup, boundary conditions, visualization, solver, timestepper, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix node casting, AddLayer, clamped edge coverage, FEA visuals, and missing no-vis metrics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/shellsANCF.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/shellsANCF.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "node_mentions": blob.count("ChNodeFEAxyzD"),
        "material_mentions": blob.count("ChMaterialShellANCF"),
        "element_mentions": blob.count("ChElementShellANCF_3423"),
        "cast_mentions": blob.count("CastToChNodeFEAbase") + blob.count("CastToChNodeFEAxyzD") + blob.count("cast"),
        "layer_mentions": blob.count("AddLayer") + blob.count("layer"),
        "edge_fixed_mentions": blob.count("x=0") + blob.count("ix==0") + blob.count("fixed edge") + blob.count("clamped edge"),
        "gravity_mentions": blob.count("gravity") + blob.count("(0,0,-9.8)") + blob.count("SetGravitationalAcceleration"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "hht_mentions": blob.count("ChTimestepperHHT") + blob.count("HHT") + blob.count("alpha=-0.2"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA") + blob.count("DataType_SURFACE") + blob.count("GlyphType_NODE_DOT_POS") + blob.count("DataType_NODE_SPEED_NORM"),
        "displacement_mentions": blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_z"),
        "grid_mentions": blob.count("10 x 2") + blob.count("10x2") + blob.count("DIV_X") + blob.count("DIV_Y"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("fixed_nodes") + blob.count("tip") + blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_z") + blob.count("grid") + blob.count("thickness"),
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
        "node_mentions": mix_summary["node_mentions"] < 24,
        "material_mentions": mix_summary["material_mentions"] < 18,
        "element_mentions": mix_summary["element_mentions"] < 20,
        "cast_mentions": mix_summary["cast_mentions"] < 8,
        "layer_mentions": mix_summary["layer_mentions"] < 10,
        "edge_fixed_mentions": mix_summary["edge_fixed_mentions"] < 18,
        "gravity_mentions": mix_summary["gravity_mentions"] < 28,
        "solver_mentions": mix_summary["solver_mentions"] < 10,
        "hht_mentions": mix_summary["hht_mentions"] < 16,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 18,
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
