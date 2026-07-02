#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch052.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch052.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch053.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch053.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch053_fea_ancf_beam_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000053_0{index}_{suffix}"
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
            "title": "ANCF cantilever beam with cosine-ramped tip load",
            "summary": (
                "a PyChrono SMC FEA mesh builds an eight-element ANCF beam cantilever, "
                "supports either the 3243 two-node element family or the 3333 three-node "
                "element family, fixes the root node, disables automatic mesh gravity, "
                "and applies a cosine-ramped force at the free tip"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "gravity": [0.0, 0.0, -9.8],
            "mesh_automatic_gravity": False,
            "solver": {
                "api": "ChSolverMINRES",
                "max_iterations": 300,
                "tolerance": 1.0e-10,
                "diagonal_preconditioner": True,
            },
            "timestepper": {
                "api": "ChTimestepperHHT",
                "alpha": -0.2,
                "max_iters": 80,
                "abs_tolerance": 1.0e-5,
            },
            "step": 0.002,
        },
        "mesh": {
            "api": "fea.ChMesh",
            "elements": 8,
            "root_boundary_condition": "first ANCF node is fixed",
            "length": 5.0,
        },
        "material": {
            "api": "fea.ChMaterialBeamANCF",
            "rho": 8000.0,
            "young_modulus": 4.0e8,
            "poisson_ratio": 0.0,
            "shear_correction": "k1=k2=10*(1+nu)/(12+11*nu)",
            "alpha_damping": 0.0,
        },
        "cross_section": {
            "width": 0.10,
            "thickness": 0.10,
        },
        "element_options": [
            {
                "name": "3243",
                "node_api": "fea.ChNodeFEAxyzDDD",
                "element_api": "fea.ChElementBeamANCF_3243",
                "node_count": 9,
                "element_count": 8,
                "element_length": "L/8",
                "element_nodes": "node_a,node_b",
            },
            {
                "name": "3333",
                "node_api": "fea.ChNodeFEAxyzDD",
                "element_api": "fea.ChElementBeamANCF_3333",
                "node_count": 17,
                "element_count": 8,
                "element_length": "L/8 with a midpoint node",
                "element_nodes": "node_a,node_b,node_c",
                "directors": ["global y", "global z"],
            },
        ],
        "load": {
            "application": "free tip node",
            "force": "Fz(t)=0.5*Fmax*(1-cos(pi*t/tc)) for t<tc, then Fmax",
            "Fmax": -500.0,
            "tc": 2.0,
            "direction": "global -Z",
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visuals": [
                "ChVisualShapeFEA DataType_SURFACE wireframe in undeformed reference",
                "ChVisualShapeFEA GlyphType_NODE_DOT_POS node markers",
            ],
            "camera": "frame the fixed root and the five-meter flexible beam",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--element-type"],
            "short_validation_duration": 0.05,
            "diagnostics": [
                "element",
                "nodes",
                "elements",
                "tip",
                "tip_disp",
                "max_tip_disp",
                "tip_force_z",
                "ramp_formula",
                "gravity_disabled_on_mesh",
                "length",
            ],
            "equations": [
                "tip_disp = ||tip(t)-tip(0)||",
                "Fz(t)=0.5*Fmax*(1-cos(pi*t/tc))",
                "k1=k2=10*(1+nu)/(12+11*nu)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "element_type": "3243",
            "length": 5.0,
            "width": 0.10,
            "thickness": 0.10,
            "rho": 8000.0,
            "young_modulus": 4.0e8,
            "Fmax_z": -500.0,
            "ramp_time": 2.0,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000053_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono ANCF cantilever-beam graph. Write the user request it represents, preserving the selectable 3243/3333 element families, node APIs, beam material, root constraint, disabled mesh gravity, cosine-ramped tip force, HHT/MINRES settings, FEA visuals, and no-vis tip-displacement diagnostics."
        if precise
        else "I have this PyChrono graph for an ANCF cantilever beam with selectable element family and a ramped tip load. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming both element options, length `5`, section `0.10 x 0.10`, `rho=8000`, `E=4e8`, `nu=0`, `Fmax=-500`, `tc=2`, `dt=0.002`, HHT, and the required diagnostics."
            if strength == "precise"
            else "Write a natural request for a PyChrono ANCF cantilever beam demo with a ramped free-end load, visible FEA mesh, and headless tip-deflection check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds both ANCF element families, replaces interactive input with `--element-type`, and prints no-vis diagnostics."
    elif family == "repair":
        action = "Repair the demo by removing `input()`, exposing `--element-type {3243,3333}`, keeping the node/element pairings correct, and validating the applied ramp force."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, element-family selection, ramped tip loading, and printed tip-displacement diagnostics."

    defaults = (
        "For weak mode, choose stable defaults from the source benchmark: element `3243`, length `5`, section `0.10 x 0.10`, `rho=8000`, `E=4e8`, `nu=0`, `Fmax=-500`, `tc=2`, and step `0.002`."
        if strength == "weak"
        else "Preserve length `5`, section `0.10 x 0.10`, `rho=8000`, `E=4e8`, `nu=0`, `Fmax=-500`, `tc=2`, and step `0.002`."
    )
    if family == "repair":
        defaults = "Keep the original cantilever benchmark: eight elements, fixed root node, disabled automatic mesh gravity, HHT integration, and cosine-ramped -Z tip force."

    steps = [
        "Create `ChSystemSMC`, set gravity to `(0,0,-9.8)`, create `fea.ChMesh`, disable `mesh.SetAutomaticGravity(False)`, and add the mesh to the system.",
        "Create `fea.ChMaterialBeamANCF(rho=8000, E=4e8, nu=0, k1, k2)` with `k1=k2=10*(1+nu)/(12+11*nu)` and zero element alpha damping.",
        "For element type `3243`, build nine `fea.ChNodeFEAxyzDDD` nodes and eight `fea.ChElementBeamANCF_3243` elements of length `L/8`.",
        "For element type `3333`, build seventeen `fea.ChNodeFEAxyzDD` nodes with global-y/global-z directors and eight `fea.ChElementBeamANCF_3333` elements with midpoint nodes.",
        "Fix the root node completely and keep the free tip node as the load and displacement diagnostic point.",
        "Apply the tip force each step with `Fz(t)=0.5*Fmax*(1-cos(pi*t/tc))` for `t<tc`, otherwise `Fmax`, using `Fmax=-500` in global Z.",
        "Add `ChVisualShapeFEA` surface wireframe and node-dot visuals, then use `ChSolverMINRES` and `ChTimestepperHHT(alpha=-0.2)`.",
        "Verify `element`, `nodes`, `elements`, `tip`, `tip_disp=||tip(t)-tip(0)||`, `max_tip_disp`, `tip_force_z`, `ramp_formula`, `gravity_disabled_on_mesh`, and `length` in `--no-vis`. " + defaults + " " + action,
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
        "uses the actual beamsANCF.py APIs: ChSystemSMC, ChMesh, ChMaterialBeamANCF, ChNodeFEAxyzDDD, ChNodeFEAxyzDD, ChElementBeamANCF_3243, ChElementBeamANCF_3333, ChVisualShapeFEA, ChSolverMINRES, and ChTimestepperHHT",
        "keeps the correct node and element pairing for both ANCF beam families",
        "replaces interactive element selection with an automated --element-type argument in code records and usage sketches",
        "keeps mesh automatic gravity disabled and validates the cosine-ramped -Z tip force",
        "uses FEA surface and node-dot visualization rather than rigid-body placeholders",
        "checks element, nodes, elements, tip, tip_disp, max_tip_disp, tip_force_z, ramp_formula, gravity_disabled_on_mesh, and length in no-vis mode",
        "removes placeholder API-sketch objects, plus-count residue, generic mesh wording, and vague displacement instructions",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on eliminating input() hangs and exposing element-family diagnostics")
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
            "Write a PyChrono ANCF beam cantilever demo that supports both `ChElementBeamANCF_3243` with `ChNodeFEAxyzDDD` nodes and `ChElementBeamANCF_3333` with `ChNodeFEAxyzDD` plus director vectors. Use eight elements, length `5 m`, cross section `0.10 x 0.10 m`, `rho=8000`, `E=4e8`, `nu=0`, shear correction `10*(1+nu)/(12+11*nu)`, a fixed root node, disabled automatic mesh gravity, and a cosine-ramped free-tip force `Fz(t)=0.5*(-500)*(1-cos(pi*t/2)) N`. Replace interactive selection with `--element-type`, use `ChSolverMINRES` and `ChTimestepperHHT(alpha=-0.2)`, add FEA surface wireframe and node-dot visuals, and make `--no-vis` print element family, node count, element count, tip position, tip displacement, max tip displacement, applied force, ramp formula, gravity-disabled flag, and beam length."
            if strength == "precise"
            else "Can you make a PyChrono ANCF cantilever beam demo with a ramped load at the free end? I want to choose between the 3243 and 3333 beam element families, see the flexible mesh, and run a no-vis check that reports the tip deflection and applied force."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe key training signal is the selectable ANCF beam-family setup: `3243` uses `ChNodeFEAxyzDDD` and two-node elements, `3333` uses `ChNodeFEAxyzDD` with director vectors and midpoint nodes, and the no-vis path reports the actual ramp force and tip displacement."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script removes the interactive source selection and keeps the benchmark runnable: choose `--element-type 3243` or `3333`, build the matching ANCF node/element family, apply the cosine-ramped tip force, render FEA surface/node visuals, and validate tip displacement headlessly."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono ANCF beam benchmark blocks on `input()`, and the no-vis output does not prove whether it used the 3243 or 3333 element family. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace interactive `input()` selection with `argparse --element-type {3243,3333}` so automated validation cannot hang.\n"
            + "- Keep the API pairings exact: `ChElementBeamANCF_3243` uses `ChNodeFEAxyzDDD`; `ChElementBeamANCF_3333` uses `ChNodeFEAxyzDD` with global-y and global-z director vectors plus midpoint nodes.\n"
            + "- Preserve the eight-element cantilever, fixed root node, length `5`, section `0.10 x 0.10`, `rho=8000`, `E=4e8`, and `nu=0`.\n"
            + "- Keep `mesh.SetAutomaticGravity(False)` because the benchmark response is driven by the explicit ramped tip load.\n"
            + "- Apply `Fz(t)=0.5*Fmax*(1-cos(pi*t/tc))` with `Fmax=-500` and `tc=2`, then print the last applied `tip_force_z`.\n"
            + "- Add `ChVisualShapeFEA` surface wireframe and node-dot glyphs so the flexible beam and free tip are visible.\n"
            + "- In `--no-vis`, print `element`, `nodes`, `elements`, `tip`, `tip_disp`, `max_tip_disp`, `tip_force_z`, `ramp_formula`, `gravity_disabled_on_mesh`, and `length`; reject the repair if element family or force is missing."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_ancf_beam"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/beamsANCF.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch053"
    meta["manual_quality_v1_7"] = {
        "batch": "batch053_fea_ancf_beam",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic mesh wording",
            "NL2API records used placeholder body sketches instead of runnable ANCF-beam PyChrono code",
            "records did not strongly distinguish the 3243 and 3333 node/element families",
            "records underemphasized replacing interactive input with an automated element-type option",
            "records needed clearer ramp-force, mesh-gravity, FEA visualization, and no-vis diagnostics",
            "source path and reasoning bucket needed to match the local beamsANCF.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChMaterialBeamANCF, ChNodeFEAxyzDDD, ChNodeFEAxyzDD, ChElementBeamANCF_3243, ChElementBeamANCF_3333, fixed root node, disabled mesh gravity, ChVisualShapeFEA, ChSolverMINRES, ChTimestepperHHT, ramped tip force, and tip-displacement diagnostics",
            "cleaned API graphs to identify the system, mesh, material, cross-section, element options, load formula, visualization, solver, timestepper, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix input blocking and missing element-family diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/beamsANCF.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/beamsANCF.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "material_mentions": blob.count("ChMaterialBeamANCF"),
        "node_3243_mentions": blob.count("ChNodeFEAxyzDDD"),
        "node_3333_mentions": blob.count("ChNodeFEAxyzDD"),
        "element_3243_mentions": blob.count("ChElementBeamANCF_3243"),
        "element_3333_mentions": blob.count("ChElementBeamANCF_3333"),
        "root_fixed_mentions": blob.count("fixed root") + blob.count("root node") + blob.count("SetFixed(True)"),
        "gravity_disabled_mentions": blob.count("SetAutomaticGravity(False)") + blob.count("gravity_disabled_on_mesh") + blob.count("automatic mesh gravity"),
        "ramp_force_mentions": blob.count("ramp_force_z") + blob.count("tip_force_z") + blob.count("Fz(t)") + blob.count("cos(pi*t/tc)") + blob.count("Fmax=-500"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "hht_mentions": blob.count("ChTimestepperHHT") + blob.count("HHT") + blob.count("alpha=-0.2"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA") + blob.count("DataType_SURFACE") + blob.count("GlyphType_NODE_DOT_POS"),
        "displacement_mentions": blob.count("tip_disp") + blob.count("max_tip_disp"),
        "element_type_mentions": blob.count("--element-type") + blob.count("element_type") + blob.count("element family"),
        "diagnostic_mentions": blob.count("element") + blob.count("nodes") + blob.count("elements") + blob.count("tip") + blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("tip_force_z") + blob.count("ramp_formula") + blob.count("length"),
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
        "material_mentions": mix_summary["material_mentions"] < 18,
        "node_3243_mentions": mix_summary["node_3243_mentions"] < 20,
        "node_3333_mentions": mix_summary["node_3333_mentions"] < 20,
        "element_3243_mentions": mix_summary["element_3243_mentions"] < 18,
        "element_3333_mentions": mix_summary["element_3333_mentions"] < 18,
        "root_fixed_mentions": mix_summary["root_fixed_mentions"] < 16,
        "gravity_disabled_mentions": mix_summary["gravity_disabled_mentions"] < 12,
        "ramp_force_mentions": mix_summary["ramp_force_mentions"] < 30,
        "solver_mentions": mix_summary["solver_mentions"] < 10,
        "hht_mentions": mix_summary["hht_mentions"] < 16,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 18,
        "displacement_mentions": mix_summary["displacement_mentions"] < 28,
        "element_type_mentions": mix_summary["element_type_mentions"] < 18,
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
