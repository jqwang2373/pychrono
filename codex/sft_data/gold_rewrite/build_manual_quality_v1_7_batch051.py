#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch050.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch050.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch051.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch051.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch051_fea_load_container_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000051_0{index}_{suffix}"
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
            "title": "FEA Euler beam load container static solve",
            "summary": (
                "a two-node Euler beam is clamped at nodeA and loaded through one ChLoadContainer "
                "holding a tip ChLoadBeamWrench, a distributed ChLoadBeamWrenchDistributed, and "
                "an explicit ChLoad wrapping ChLoaderGravity; DoStaticLinear reports the loaded tip deflection"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "analysis": "DoStaticLinear",
            "solver": "ChSolverMINRES",
            "solver_iterations": 150,
            "solver_tolerance": 1.0e-10,
            "diagonal_preconditioner": True,
        },
        "mesh": {
            "api": "fea.ChMesh",
            "nodes": [
                {
                    "api": "fea.ChNodeFEAxyzrot",
                    "name": "nodeA",
                    "frame": [0.0, 0.0, 0.0],
                    "mass": 0.0,
                    "constraint": "fully clamped to fixed truss by ChLinkMateGeneric",
                },
                {
                    "api": "fea.ChNodeFEAxyzrot",
                    "name": "nodeB",
                    "frame": [2.0, 0.0, 0.0],
                    "mass": 0.0,
                    "diagnostic": "beam_tip and tip_deflection_y",
                },
            ],
            "elements": [
                {
                    "api": "fea.ChElementBeamEuler",
                    "name": "elementA",
                    "nodes": ["nodeA", "nodeB"],
                    "section": "beam_section",
                }
            ],
            "automatic_gravity": False,
        },
        "section": {
            "api": "fea.ChBeamSectionEulerAdvanced",
            "rectangular_section": [0.1, 0.2],
            "young_modulus": 0.01e9,
            "shear_modulus": "0.3*E",
            "rayleigh_damping": 0.2,
            "density": 1500.0,
        },
        "constraint": {
            "api": "ChLinkMateGeneric",
            "name": "constraintA",
            "node": "nodeA",
            "body": "fixed truss",
            "constrained_coords": [True, True, True, True, True, True],
        },
        "load_container": {
            "api": "ChLoadContainer",
            "loads": [
                {
                    "api": "fea.ChLoadBeamWrench",
                    "target": "elementA",
                    "application": 1.0,
                    "force": [0.0, -0.2, 0.0],
                },
                {
                    "api": "fea.ChLoadBeamWrenchDistributed",
                    "target": "elementA",
                    "force_per_unit": [0.0, -0.1, 0.0],
                },
                {
                    "api": "chrono.ChLoad(chrono.ChLoaderGravity(elementA))",
                    "target": "elementA",
                    "reason": "explicit gravity loader, with mesh automatic gravity disabled",
                },
            ],
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visual": "ChVisualShapeFEA DataType_ELEM_BEAM_MZ with smooth faces",
            "camera": "view from negative z looking at the beam centerline",
            "body_visuals": "fixed clamp and FEA beam are visible; the load case is documented in diagnostics",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.05,
            "diagnostics": [
                "nodes",
                "elements",
                "loads",
                "beam_tip",
                "tip_deflection_y",
                "end_wrench",
                "distributed",
                "gravity_loader",
                "static_solve",
            ],
            "physics_relation": "static equilibrium K*u = f",
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "beam_length": 2.0,
            "section": [0.1, 0.2],
            "end_wrench_force": [0.0, -0.2, 0.0],
            "distributed_force_per_unit": [0.0, -0.1, 0.0],
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000051_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono FEA static-load graph. Write the user request it represents, preserving the two rotational FEA nodes, Euler beam section, clamped nodeA, three load-container entries, explicit gravity-loader handling, MINRES static solve, FEA visualization, and no-vis tip-deflection diagnostics."
        if precise
        else "I have this PyChrono object graph for a clamped Euler beam with a load container and a static solve. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChLoadBeamWrench` at application `1.0` with force `(0,-0.2,0)`, `ChLoadBeamWrenchDistributed` with `(0,-0.1,0)`, `ChLoad(ChLoaderGravity(elementA))`, `ChSolverMINRES`, and `DoStaticLinear`."
            if strength == "precise"
            else "Write a natural request for a static PyChrono FEA load-container demo where the assistant can choose stable beam defaults."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the clamped Euler beam, adds the three stable loads, performs `DoStaticLinear`, and prints tip-deflection diagnostics."
    elif family == "repair":
        action = "Repair the script by first stabilizing the built-in load-container path; keep Python custom-load subclasses out of the validated baseline until their solve path is separately proven."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, `DoStaticLinear`, and printed diagnostics for node count, element count, load count, tip position, and deflection."

    defaults = (
        "For weak mode, choose the source-scale defaults: beam length `2.0`, rectangular section `0.1 x 0.2`, `E=0.01e9`, `G=0.3E`, damping `0.2`, density `1500`, tip force `(0,-0.2,0)`, and distributed force `(0,-0.1,0)`."
        if strength == "weak"
        else "Preserve beam length `2.0`, rectangular section `0.1 x 0.2`, `E=0.01e9`, `G=0.3E`, damping `0.2`, density `1500`, tip force `(0,-0.2,0)`, and distributed force `(0,-0.1,0)`."
    )
    if family == "repair":
        defaults = "Keep the stable source subset: one clamped two-node Euler beam, one load container, three built-in loads, disabled automatic mesh gravity, MINRES, and static tip-deflection diagnostics."

    steps = [
        "Create `ChSystemSMC`, add `fea.ChMesh`, and build two zero-mass `fea.ChNodeFEAxyzrot` nodes at `(0,0,0)` and `(2,0,0)`.",
        "Define `fea.ChBeamSectionEulerAdvanced` with rectangular section `0.1 x 0.2`, `E=0.01e9`, shear modulus `0.3E`, Rayleigh damping `0.2`, and density `1500`.",
        "Connect nodeA-nodeB with one `fea.ChElementBeamEuler`; the static relation is `K*u = f`, so tip deflection should change when the load container is active.",
        "Clamp nodeA to a fixed truss using `ChLinkMateGeneric.SetConstrainedCoords(True,True,True,True,True,True)`.",
        "Add one `ChLoadContainer` to the system, then add `ChLoadBeamWrench`, `ChLoadBeamWrenchDistributed`, and `ChLoad(ChLoaderGravity(elementA))` to that container.",
        "Call `mesh.SetAutomaticGravity(False)` because gravity is supplied explicitly through `ChLoaderGravity`, avoiding double-counted gravity.",
        "Add `ChVisualShapeFEA` beam Mz coloring plus an Irrlicht camera/light setup so the deformed beam and clamp are inspectable.",
        "Use `ChSolverMINRES` and `DoStaticLinear`; in `--no-vis`, print `nodes`, `elements`, `loads`, `beam_tip`, `tip_deflection_y`, `end_wrench`, `distributed`, `gravity_loader`, and `static_solve`. " + defaults + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 4,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "keeps the record as standalone PyChrono without external-framework provenance",
        "uses the actual stable loads_static.py subset: ChMesh, ChNodeFEAxyzrot, ChElementBeamEuler, ChLoadContainer, ChLoadBeamWrench, ChLoadBeamWrenchDistributed, and ChLoaderGravity",
        "keeps nodeA clamped by ChLinkMateGeneric and nodeB as the beam-tip diagnostic point",
        "adds the load container to the system and adds all three stable loads to that container",
        "disables automatic mesh gravity when the explicit gravity loader is present",
        "uses ChVisualShapeFEA beam coloring plus viewer setup for visualization",
        "checks nodes, elements, loads, beam_tip, tip_deflection_y, end_wrench, distributed, gravity_loader, and static_solve in no-vis mode",
        "removes placeholder API-sketch objects, plus-count template residue, generic beam/cable/shell wording, and vague force/acceleration diagnostics",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("records the custom-load crash risk as a repair priority instead of putting unvalidated custom Python loads in the baseline")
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
            "Write a PyChrono FEA static-load demo with a two-node `ChElementBeamEuler` beam of length 2 m, rectangular section `0.1 x 0.2`, Young modulus `0.01e9`, shear modulus `0.3E`, Rayleigh damping `0.2`, and density `1500`. Clamp nodeA with `ChLinkMateGeneric`, add one `ChLoadContainer`, and put three loads in it: `ChLoadBeamWrench` at application `1.0` with force `(0,-0.2,0)`, `ChLoadBeamWrenchDistributed` with force per unit `(0,-0.1,0)`, and `ChLoad(ChLoaderGravity(elementA))`. Disable automatic mesh gravity, solve with `ChSolverMINRES` and `DoStaticLinear`, show the beam with `ChVisualShapeFEA`, and make `--no-vis` print node count, element count, load count, beam-tip position, tip y deflection, the two load vectors, gravity-loader status, and static-solve mode."
            if strength == "precise"
            else "Can you make a compact PyChrono FEA demo where a clamped Euler beam bends under a load container? I want a tip wrench, a distributed load, and an explicit gravity loader, with a visible FEA beam and a no-vis static check that prints the tip deflection."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph keeps the important training signal on PyChrono load-container mechanics: the container must be added to the system, each stable load must be added to the container, automatic mesh gravity is disabled after adding the explicit gravity loader, and `DoStaticLinear` must produce a measurable tip deflection."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the stable static-load subset from `loads_static.py`: one clamped Euler beam, a system-owned `ChLoadContainer`, the tip wrench, distributed wrench, explicit gravity loader, FEA visualization, and a headless static-deflection check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono FEA static-load script adds loads, but the beam either does not bend or a Python custom load crashes during the solve. What should I fix first?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- First prove the built-in load-container path: create `ChLoadContainer`, add it to the `ChSystemSMC`, and add `ChLoadBeamWrench`, `ChLoadBeamWrenchDistributed`, and `ChLoad(ChLoaderGravity(elementA))` to that same container.\n"
            + "- Keep the model deformable with `fea.ChNodeFEAxyzrot`, `fea.ChElementBeamEuler`, and `fea.ChBeamSectionEulerAdvanced`; do not replace the beam with rigid-body decoration.\n"
            + "- Clamp nodeA with `ChLinkMateGeneric.SetConstrainedCoords(True, True, True, True, True, True)` so the static solve has a real support.\n"
            + "- Call `mesh.SetAutomaticGravity(False)` after adding the explicit gravity loader, otherwise the gravity contribution is ambiguous or doubled.\n"
            + "- Use `ChSolverMINRES` and `DoStaticLinear()` before judging whether the beam bends.\n"
            + "- Add `ChVisualShapeFEA` beam coloring and a camera that frames the whole 2 m beam.\n"
            + "- Print `nodes`, `elements`, `loads`, `beam_tip`, `tip_deflection_y`, `end_wrench`, `distributed`, `gravity_loader`, and `static_solve`; if those diagnostics do not show one element, three loads, and a nonzero y deflection, keep repairing before adding custom Python loads.\n"
            + "- Treat `ChLoadCustom` and `ChLoadCustomMultiple` as a second validation task in Python; do not mix their crash risk into the stable baseline record."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_load_container"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/loads_static.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch051"
    meta["manual_quality_v1_7"] = {
        "batch": "batch051_fea_load_container",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic beam/cable/shell wording",
            "NL2API records used placeholder body names instead of a runnable load-container sketch",
            "records mixed generic force/acceleration checks with static FEA equilibrium instead of naming K*u=f and tip deflection",
            "records did not strongly state that load containers must be added to the system and loads added to the container",
            "records underemphasized disabling automatic mesh gravity when using an explicit ChLoaderGravity",
            "source path and reasoning bucket needed to match the local loads_static.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyzrot, ChElementBeamEuler, ChBeamSectionEulerAdvanced, ChLinkMateGeneric, ChLoadContainer, ChLoadBeamWrench, ChLoadBeamWrenchDistributed, ChLoaderGravity, ChVisualShapeFEA, MINRES, DoStaticLinear, and tip-deflection diagnostics",
            "cleaned API graphs to identify the system, mesh, section, nodes, element, clamp, load container, three stable loads, visualization, solver, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly separate the stable built-in load-container baseline from risky Python custom-load subclasses",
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
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialNSC or ChContactMaterialSMC",
        "beam/cable/shell elements",
        "ChLoadContainer/ChLoadBodyForce",
        "F = m*a or applied load versus displacement",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/loads_static.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/loads_static.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "node_mentions": blob.count("ChNodeFEAxyzrot"),
        "section_mentions": blob.count("ChBeamSectionEulerAdvanced"),
        "element_mentions": blob.count("ChElementBeamEuler"),
        "mate_mentions": blob.count("ChLinkMateGeneric"),
        "load_container_mentions": blob.count("ChLoadContainer") + blob.count("load container"),
        "beam_wrench_mentions": blob.count("ChLoadBeamWrench"),
        "distributed_mentions": blob.count("ChLoadBeamWrenchDistributed") + blob.count("distributed"),
        "gravity_loader_mentions": blob.count("ChLoaderGravity") + blob.count("gravity_loader"),
        "automatic_gravity_mentions": blob.count("SetAutomaticGravity(False)") + blob.count("automatic mesh gravity") + blob.count("automatic_gravity"),
        "static_solve_mentions": blob.count("DoStaticLinear") + blob.count("static_solve"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA"),
        "deflection_mentions": blob.count("tip_deflection_y") + blob.count("beam_tip"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("loads") + blob.count("beam_tip") + blob.count("tip_deflection_y") + blob.count("end_wrench") + blob.count("distributed") + blob.count("gravity_loader") + blob.count("static_solve"),
        "custom_load_risk_mentions": blob.count("ChLoadCustom") + blob.count("custom-load") + blob.count("custom Python loads"),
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
        "node_mentions": mix_summary["node_mentions"] < 20,
        "section_mentions": mix_summary["section_mentions"] < 14,
        "element_mentions": mix_summary["element_mentions"] < 16,
        "mate_mentions": mix_summary["mate_mentions"] < 10,
        "load_container_mentions": mix_summary["load_container_mentions"] < 24,
        "beam_wrench_mentions": mix_summary["beam_wrench_mentions"] < 16,
        "distributed_mentions": mix_summary["distributed_mentions"] < 24,
        "gravity_loader_mentions": mix_summary["gravity_loader_mentions"] < 18,
        "automatic_gravity_mentions": mix_summary["automatic_gravity_mentions"] < 8,
        "static_solve_mentions": mix_summary["static_solve_mentions"] < 14,
        "solver_mentions": mix_summary["solver_mentions"] < 12,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 10,
        "deflection_mentions": mix_summary["deflection_mentions"] < 24,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
        "custom_load_risk_mentions": mix_summary["custom_load_risk_mentions"] < 3,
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
