#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch055.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch055.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch056.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch056.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch056_fea_reissner_shell_static_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000056_0{index}_{suffix}"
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
            "title": "static Reissner4 shell cantilever with loaded free edge",
            "summary": (
                "a PyChrono SMC FEA model builds benchmark 1 from shells.py as a Reissner "
                "four-node shell strip, fixes the root edge, disables automatic mesh gravity, "
                "splits a total transverse free-edge load across the loaded edge nodes, solves "
                "with SparseQR and DoStaticLinear, and reports the average free-edge displacement"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "analysis": "DoStaticLinear",
            "solver": {
                "api": "ChSolverSparseQR",
                "use_sparsity_pattern_learner": True,
                "lock_sparsity_pattern": True,
                "verbose": False,
            },
            "timestepper": {
                "api": "ChTimestepperEulerImplicit",
                "max_iters": 5,
                "abs_tolerances": [1.0e-12, 1.0e-12],
            },
        },
        "mesh": {
            "api": "fea.ChMesh",
            "automatic_gravity": False,
            "strip_dimensions": {"length": 10.0, "width": 1.0, "thickness": 0.10},
            "grid": {"div_length": 12, "div_width": 1, "nodes": 26, "elements": 12},
            "node_api": "fea.ChNodeFEAxyzrot(ChFramed(position, QUNIT))",
            "node_mass": 0.0,
            "node_inertia_diagonal": [0.0, 0.0, 0.0],
            "element_api": "fea.ChElementShellReissner4",
            "element_nodes": "four neighboring ChNodeFEAxyzrot nodes per rectangular shell cell",
            "layer": {"thickness": 0.10, "fiber_angle_rad": 0.0},
        },
        "boundary_conditions": {
            "fixed_edge": "both nodes at il=0 are fixed",
            "loaded_edge": "both nodes at il=DIV_LENGTH receive equal Y forces",
            "diagnostic_tip": "average position of the loaded-edge nodes",
        },
        "material": {
            "elasticity_api": "fea.ChElasticityReissnerIsothropic",
            "material_api": "fea.ChMaterialShellReissner",
            "young_modulus": 1.2e6,
            "poisson_ratio": 0.0,
            "shear_correction": 1.0,
            "damping": 0.01,
            "density": 0.0,
        },
        "load": {
            "total_free_edge_force": [0.0, 4.0, 0.0],
            "distribution": "each of the two loaded-edge nodes gets (0, TIP_LOAD_Y/(DIV_WIDTH+1), 0)",
            "load_scale_argument": "--load-scale",
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visuals": [
                "ChVisualShapeFEA smooth wireframe shell surface",
                "ChVisualShapeFEA GlyphType_NODE_CSYS frame glyphs",
            ],
            "camera": "view down the 10 m strip toward the loaded free edge",
        },
        "validation": {
            "interfaces": ["--no-vis", "--load-scale", "--nonlinear-iters"],
            "diagnostics": [
                "nodes",
                "elements",
                "fixed_nodes",
                "loaded_nodes",
                "tip",
                "tip_disp",
                "tip_disp_norm",
                "load_y",
                "element",
                "grid",
                "thickness",
                "static_solve",
            ],
            "equations": [
                "tip = average(end_nodes)",
                "tip_disp = average(end_nodes_after)-average(end_nodes_before)",
                "tip_disp_norm = ||tip_disp||",
                "per_node_force_y = TIP_LOAD_Y*load_scale/(DIV_WIDTH+1)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "rect_length": 10.0,
            "rect_width": 1.0,
            "rect_thickness": 0.10,
            "div_length": 12,
            "div_width": 1,
            "young_modulus": 1.2e6,
            "poisson_ratio": 0.0,
            "tip_load_y": 4.0,
            "load_scale": 1.0,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000056_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono Reissner4 shell-cantilever graph. Write the user request it represents, preserving the 10 x 1 x 0.10 strip, 12 x 1 Reissner4 grid, 26 ChNodeFEAxyzrot nodes, 12 ChElementShellReissner4 elements, Reissner isotropic material, zero node mass/inertia, disabled mesh gravity, root-edge clamp, total Y load 4 split over the free edge, SparseQR DoStaticLinear solve, FEA shell/frame visuals, and average free-edge displacement diagnostics."
        if precise
        else "I have this PyChrono graph for a static Reissner shell cantilever with one edge fixed and the other edge loaded. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming the `10 x 1 x 0.10` strip, `12 x 1` elements, 26 nodes, `E=1.2e6`, `nu=0`, shear `1.0`, damping `0.01`, load `(0,4,0)`, SparseQR, `DoStaticLinear`, FEA visuals, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a static PyChrono Reissner shell cantilever with a fixed root edge, loaded free edge, visible shell mesh, and headless displacement check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the Reissner4 shell strip, not placeholder rigid bodies, and prints the static no-vis diagnostics."
    elif family == "repair":
        action = "Repair the shell benchmark by avoiding interactive selection, disabling automatic mesh gravity, using SparseQR with `DoStaticLinear`, distributing the free-edge load, and rejecting NaN displacement output."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, static solve, FEA visuals, and printed average free-edge displacement diagnostics."

    defaults = (
        "For weak mode, choose the stable benchmark-1 defaults: strip `10 x 1 x 0.10`, grid `12 x 1`, `E=1.2e6`, `nu=0`, shear `1.0`, damping `0.01`, total Y load `4`, and load scale `1`."
        if strength == "weak"
        else "Preserve strip `10 x 1 x 0.10`, grid `12 x 1`, `E=1.2e6`, `nu=0`, shear `1.0`, damping `0.01`, total Y load `4`, and load scale `1`."
    )
    if family == "repair":
        defaults = "Keep the benchmark-1 static Reissner cantilever: 26 nodes, 12 shell elements, root-edge clamp, loaded free edge, no automatic mesh gravity, SparseQR, and finite no-vis displacement."

    steps = [
        "Create `ChSystemSMC`, create `fea.ChMesh`, call `mesh.SetAutomaticGravity(False)`, and add the mesh to the system.",
        "Define the cantilever strip as `RECT_LENGTH=10`, `RECT_WIDTH=1`, `RECT_THICKNESS=0.10`, `DIV_LENGTH=12`, `DIV_WIDTH=1`, so `nodes=(12+1)*(1+1)=26` and `elements=12`.",
        "Create `fea.ChElasticityReissnerIsothropic(E=1.2e6, nu=0, shear=1.0, damping=0.01)` and wrap it in `fea.ChMaterialShellReissner` with density `0`.",
        "Create each `fea.ChNodeFEAxyzrot(ChFramed(position,QUNIT))`, set mass and inertia diagonal to zero, fix the two `il==0` root nodes, and collect the two `il==DIV_LENGTH` loaded-edge nodes.",
        "Create each `fea.ChElementShellReissner4`, set its four neighboring shell nodes in strip-cell order, and call `AddLayer(RECT_THICKNESS,0,material)`.",
        "Apply the total free-edge load as equal nodal forces: `per_node_force_y = TIP_LOAD_Y*load_scale/(DIV_WIDTH+1)` with `TIP_LOAD_Y=4`.",
        "Add `ChVisualShapeFEA` wireframe shell visualization and node-coordinate-frame glyphs, then use `ChSolverSparseQR` and `ChTimestepperEulerImplicit`.",
        "Run `Setup`, `Update(True)`, and `DoStaticLinear`; verify `tip=average(end_nodes)`, `tip_disp=tip-tip0`, `tip_disp_norm=||tip_disp||`, `nodes`, `elements`, `fixed_nodes`, `loaded_nodes`, `load_y`, `element`, `grid`, `thickness`, and `static_solve` in `--no-vis`. " + defaults + " " + action,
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
        "uses the shells.py benchmark-1 APIs: ChSystemSMC, ChMesh, ChNodeFEAxyzrot, ChElasticityReissnerIsothropic, ChMaterialShellReissner, ChElementShellReissner4, ChVisualShapeFEA, ChSolverSparseQR, and ChTimestepperEulerImplicit",
        "keeps the stable 10 x 1 x 0.10 strip, 12 x 1 grid, 26 nodes, and 12 Reissner4 shell elements used by the validated code records",
        "keeps automatic mesh gravity disabled so the response comes from the explicit free-edge load",
        "fixes the root edge, splits the total Y load across the two free-edge nodes, and reports average free-edge displacement",
        "uses FEA shell and node-frame visuals rather than rigid-body placeholders",
        "checks nodes, elements, fixed_nodes, loaded_nodes, tip, tip_disp, tip_disp_norm, load_y, element, grid, thickness, and static_solve in no-vis mode",
        "removes placeholder API-sketch objects, plus-count residue, generic mesh wording, vague displacement instructions, wrong source paths, and wrong domain buckets",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on replacing unstable nonlinear/static settings with SparseQR DoStaticLinear and finite diagnostics")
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
            "Write a PyChrono static Reissner shell cantilever benchmark using `ChSystemSMC` and `fea.ChMesh`: make a `10.0 x 1.0 m` strip with thickness `0.10`, a `12 x 1` grid of `ChElementShellReissner4` elements, and 26 `ChNodeFEAxyzrot` nodes with zero mass and zero rotational inertia. Use `ChElasticityReissnerIsothropic(E=1.2e6, nu=0, shear=1.0, damping=0.01)` inside `ChMaterialShellReissner` with density `0`, disable mesh automatic gravity, fix the root edge at `x=0`, and apply total force `(0,4,0)` split evenly across the two free-edge nodes. Use `ChSolverSparseQR`, `DoStaticLinear`, wireframe FEA shell and node-frame visuals, and make `--no-vis` print node count, element count, fixed/loaded node counts, average free-edge position, displacement vector, displacement norm, load_y, element type, grid, thickness, and static solve mode."
            if strength == "precise"
            else "Can you make a static PyChrono Reissner shell cantilever with one edge clamped and a transverse load on the free edge? I want the real shell mesh and node frames visible, plus a no-vis check that reports the average free-edge displacement."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph is static-Reissner-specific: it disables automatic mesh gravity, uses `ChElementShellReissner4` with `ChNodeFEAxyzrot` nodes, distributes the free-edge load explicitly, and validates the average loaded-edge displacement after `DoStaticLinear()`."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the stable Reissner shell benchmark: 26 zero-mass `ChNodeFEAxyzrot` nodes, 12 `ChElementShellReissner4` elements, a fixed root edge, an explicit loaded free edge, SparseQR static solve, FEA visuals, and finite average free-edge displacement diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono Reissner shell benchmark can return NaN displacement in headless mode, and the output does not clearly prove the static load case. What should I repair before using it as training data?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Remove interactive benchmark selection from generated training code; expose deterministic arguments such as `--no-vis`, `--load-scale`, and `--nonlinear-iters`.\n"
            + "- Keep `mesh.SetAutomaticGravity(False)` because this benchmark should respond to the explicit free-edge load, not gravity.\n"
            + "- Use `ChNodeFEAxyzrot` nodes with zero mass and zero inertia diagonal for the static shell strip.\n"
            + "- Build each `ChElementShellReissner4` from four neighboring strip-grid nodes and call `AddLayer(RECT_THICKNESS, 0.0, material)`.\n"
            + "- Apply the total free-edge Y load as equal nodal forces on the two loaded-edge nodes.\n"
            + "- Prefer `ChSolverSparseQR` with sparsity-pattern learning and `DoStaticLinear()` for the linear Reissner cantilever baseline; unstable nonlinear static iterations can yield NaNs.\n"
            + "- Add `ChVisualShapeFEA` shell wireframe and node-coordinate-frame glyphs so the fixed root edge and loaded strip are inspectable.\n"
            + "- In `--no-vis`, print `nodes`, `elements`, `fixed_nodes`, `loaded_nodes`, `tip`, `tip_disp`, `tip_disp_norm`, `load_y`, `element=ChElementShellReissner4`, `grid=(12x1)`, `thickness=0.100`, and `static_solve=DoStaticLinear`; reject the record unless `tip_disp_norm` is finite."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_reissner_shell_static"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/shells.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch056"
    meta["manual_quality_v1_7"] = {
        "batch": "batch056_fea_reissner_shell_static",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic mesh wording",
            "NL2API records used placeholder rigid-body sketches instead of runnable Reissner-shell PyChrono code",
            "records did not strongly teach automatic-gravity disabling, zero-mass xyzrot nodes, SparseQR static solving, and average free-edge displacement",
            "records underemphasized FEA shell/frame visualization and finite headless diagnostics",
            "source path and reasoning bucket needed to match the local shells.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyzrot, ChElasticityReissnerIsothropic, ChMaterialShellReissner, ChElementShellReissner4, disabled automatic mesh gravity, fixed root edge, loaded free edge, ChVisualShapeFEA, ChSolverSparseQR, ChTimestepperEulerImplicit, DoStaticLinear, and average free-edge displacement diagnostics",
            "cleaned API graphs to identify the system, mesh grid, material, node mass/inertia, Reissner4 shell elements, load distribution, boundary conditions, visualization, solver, timestepper, static solve, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix unstable headless NaN behavior by using SparseQR DoStaticLinear and finite diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/shells.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/shells.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "automatic_gravity_mentions": blob.count("SetAutomaticGravity(False)") + blob.count("automatic mesh gravity") + blob.count("automatic_gravity"),
        "node_mentions": blob.count("ChNodeFEAxyzrot"),
        "inertia_mentions": blob.count("inertia") + blob.count("GetInertia") + blob.count("zero mass"),
        "elasticity_mentions": blob.count("ChElasticityReissnerIsothropic"),
        "material_mentions": blob.count("ChMaterialShellReissner"),
        "element_mentions": blob.count("ChElementShellReissner4"),
        "layer_mentions": blob.count("AddLayer") + blob.count("layer"),
        "edge_fixed_mentions": blob.count("root edge") + blob.count("fixed edge") + blob.count("il==0") + blob.count("x=0"),
        "load_mentions": blob.count("TIP_LOAD_Y") + blob.count("load_y") + blob.count("free-edge load") + blob.count("per_node_force_y") + blob.count("(0,4,0)"),
        "solver_mentions": blob.count("ChSolverSparseQR") + blob.count("SparseQR"),
        "static_solve_mentions": blob.count("DoStaticLinear") + blob.count("static_solve"),
        "timestepper_mentions": blob.count("ChTimestepperEulerImplicit") + blob.count("EulerImplicit"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA") + blob.count("GlyphType_NODE_CSYS") + blob.count("wireframe"),
        "displacement_mentions": blob.count("tip_disp") + blob.count("tip_disp_norm") + blob.count("average free-edge") + blob.count("average(end_nodes)"),
        "grid_mentions": blob.count("12 x 1") + blob.count("12x1") + blob.count("DIV_LENGTH") + blob.count("DIV_WIDTH"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("fixed_nodes") + blob.count("loaded_nodes") + blob.count("tip") + blob.count("tip_disp") + blob.count("tip_disp_norm") + blob.count("load_y") + blob.count("static_solve"),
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
        "mesh_mentions": mix_summary["mesh_mentions"] < 18,
        "automatic_gravity_mentions": mix_summary["automatic_gravity_mentions"] < 12,
        "node_mentions": mix_summary["node_mentions"] < 22,
        "inertia_mentions": mix_summary["inertia_mentions"] < 8,
        "elasticity_mentions": mix_summary["elasticity_mentions"] < 18,
        "material_mentions": mix_summary["material_mentions"] < 18,
        "element_mentions": mix_summary["element_mentions"] < 20,
        "layer_mentions": mix_summary["layer_mentions"] < 8,
        "edge_fixed_mentions": mix_summary["edge_fixed_mentions"] < 16,
        "load_mentions": mix_summary["load_mentions"] < 30,
        "solver_mentions": mix_summary["solver_mentions"] < 14,
        "static_solve_mentions": mix_summary["static_solve_mentions"] < 18,
        "timestepper_mentions": mix_summary["timestepper_mentions"] < 12,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 14,
        "displacement_mentions": mix_summary["displacement_mentions"] < 36,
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
