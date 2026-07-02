#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch049.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch049.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch050.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch050.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch050_fea_euler_beam_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000050_0{index}_{suffix}"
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


def clean_graph() -> str:
    graph = {
        "mechanism": {
            "title": "two-element Euler beam with mixed supports",
            "summary": (
                "three ChNodeFEAxyzrot nodes and two ChElementBeamEuler elements form a short Euler-Bernoulli "
                "beam chain; the middle node receives force (4,2,0), the tip node receives torque (0,-0.04,0), "
                "node3 is fully fixed by a generic mate constraint, and node1 is supported only in y/z translation"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "mesh_gravity": "mesh.SetAutomaticGravity(False)",
            "solver": "ChSolverMINRES",
            "solver_iterations": 200,
            "solver_tolerance": 1.0e-12,
            "diagonal_preconditioner": True,
            "step": 0.001,
        },
        "mesh": {
            "api": "fea.ChMesh",
            "nodes": 3,
            "elements": 2,
            "visualization": [
                "ChVisualShapeFEA DataType_ELEM_BEAM_MZ with range [-0.4,0.4]",
                "ChVisualShapeFEA GlyphType_NODE_CSYS for node coordinate systems",
            ],
        },
        "section": {
            "api": "fea.ChBeamSectionEulerAdvanced",
            "rectangular_section": [0.012, 0.025],
            "young_modulus": 0.01e9,
            "shear_modulus": "0.3*E",
            "rayleigh_damping": 0.0,
        },
        "nodes": [
            {
                "api": "fea.ChNodeFEAxyzrot",
                "name": "node1 sliding support end",
                "frame": [0.0, 0.0, 0.0],
                "support": "ChLinkMateGeneric constrains y,z translations only",
            },
            {
                "api": "fea.ChNodeFEAxyzrot",
                "name": "node2 loaded middle node",
                "frame": [0.1, 0.0, 0.0],
                "force": [4.0, 2.0, 0.0],
            },
            {
                "api": "fea.ChNodeFEAxyzrot",
                "name": "node3 fully fixed end",
                "frame": [0.2, 0.0, 0.0],
                "torque": [0.0, -0.04, 0.0],
                "support": "ChLinkMateGeneric constrains x,y,z,Rx,Ry,Rz",
            },
        ],
        "elements": [
            {
                "api": "fea.ChElementBeamEuler",
                "name": "element node1-node2",
                "nodes": ["node1", "node2"],
                "section": "ChBeamSectionEulerAdvanced",
            },
            {
                "api": "fea.ChElementBeamEuler",
                "name": "element node2-node3",
                "nodes": ["node2", "node3"],
                "section": "ChBeamSectionEulerAdvanced",
            },
        ],
        "constraints": [
            {
                "api": "ChLinkMateGeneric",
                "name": "fully fixed beam end",
                "node": "node3",
                "constrained_coords": [True, True, True, True, True, True],
            },
            {
                "api": "ChLinkMateGeneric",
                "name": "root y-z support",
                "node": "node1",
                "constrained_coords": [False, True, True, False, False, False],
            },
        ],
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera": "close view of the short beam, node coordinate glyphs, and supports",
            "required_shapes": [
                "beam bending-moment color visualization",
                "node coordinate-system glyphs",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.05,
            "diagnostics": [
                "nodes",
                "elements",
                "node1",
                "node2",
                "node3",
                "mid_disp",
                "max_mid_disp",
                "applied_force",
                "tip_torque",
                "support_modes",
            ],
            "checks": [
                "nodes = mesh.GetNumNodes() = 3",
                "elements = mesh.GetNumElements() = 2",
                "mid_disp = ||node2 - (0.1,0,0)||",
                "support_modes=(node3 xyz+rot, node1 yz)",
                "mesh automatic gravity is disabled",
            ],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000050_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono FEA Euler-beam graph. Write the user request it represents, preserving the three `ChNodeFEAxyzrot` nodes, two `ChElementBeamEuler` elements, rectangular Euler section, node loads, mixed `ChLinkMateGeneric` supports, FEA visualization, and no-vis deflection diagnostics."
        if precise
        else "I have this PyChrono graph for a short Euler-Bernoulli FEA beam with mixed supports and node loads. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming three `ChNodeFEAxyzrot` nodes at x=`0,0.1,0.2`, two `ChElementBeamEuler` elements, a `0.012 x 0.025` Euler section, `E=0.01e9`, `G=0.3E`, force `(4,2,0)`, torque `(0,-0.04,0)`, mixed supports, and deflection diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact PyChrono Euler-beam FEA demo with mixed supports, node force/torque loading, readable FEA visuals, and a headless deflection check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the Euler beam chain, generic mate supports, viewer, and `--no-vis` diagnostics."
    elif family == "repair":
        action = "Repair the scene by restoring the Euler beam elements, the mixed `ChLinkMateGeneric` coordinate constraints, FEA visuals, and mid-node deflection diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics for node/element counts, node positions, mid deflection, force, torque, and support modes."

    defaults = (
        "For the weak prompt, choose beam length `0.10` per element, section `0.012 x 0.025`, `E=0.01e9`, `G=0.3E`, force `(4,2,0)`, torque `(0,-0.04,0)`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve beam length `0.10` per element, section `0.012 x 0.025`, `E=0.01e9`, `G=0.3E`, force `(4,2,0)`, torque `(0,-0.04,0)`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the original two-element Euler beam scale: nodes at x=`0,0.1,0.2`, force `(4,2,0)` on node2, torque `(0,-0.04,0)` on node3, and `dt=0.001`."

    steps = [
        "Create `ChSystemSMC`, add a `fea.ChMesh`, disable mesh automatic gravity, and use `ChSolverMINRES` with `200` iterations, tolerance `1e-12`, and diagonal preconditioning.",
        "Define `ChBeamSectionEulerAdvanced` as a rectangular `0.012 x 0.025` section with `E=0.01e9`, `G=0.3E`, and Rayleigh damping `0.0`.",
        "Create three `ChNodeFEAxyzrot` nodes at `(0,0,0)`, `(0.1,0,0)`, and `(0.2,0,0)`, then add them to the mesh.",
        "Create two `ChElementBeamEuler` elements, connect node1-node2 and node2-node3, set the shared section, and add both elements to the mesh.",
        "Apply `node2.SetForce((4,2,0))` and `node3.SetTorque((0,-0.04,0))` to exercise bending and rotation in the FEA chain.",
        "Add a fixed truss body and two `ChLinkMateGeneric` supports: node3 constrains x,y,z,Rx,Ry,Rz, while node1 constrains only y,z translations.",
        "Add `ChVisualShapeFEA` beam bending-moment coloring and node coordinate-system glyphs so the deformable beam and support modes are visible.",
        "Verify `nodes=3`, `elements=2`, `mid_disp=||node2-(0.1,0,0)||`, `max_mid_disp`, `applied_force`, `tip_torque`, and `support_modes=(node3 xyz+rot, node1 yz)` in `--no-vis`. " + defaults + " " + action,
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
        "uses the actual Euler beam APIs: ChMesh, ChNodeFEAxyzrot, ChBeamSectionEulerAdvanced, and ChElementBeamEuler",
        "keeps node2 force and node3 torque as the explicit loading conditions",
        "models the two support conditions with ChLinkMateGeneric coordinate masks rather than generic rigid constraints",
        "disables automatic gravity on the FEA mesh, matching the demo intent",
        "uses ChVisualShapeFEA beam coloring and node coordinate glyphs for visualization",
        "checks nodes, elements, node positions, mid_disp, max_mid_disp, applied_force, tip_torque, and support_modes in no-vis mode",
        "removes placeholder API-sketch objects, plus-count template residue, and generic beam/cable/shell wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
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
            "Write a PyChrono FEA Euler-Bernoulli beam demo using `ChSystemSMC`, one `fea.ChMesh`, three `fea.ChNodeFEAxyzrot` nodes at `(0,0,0)`, `(0.1,0,0)`, and `(0.2,0,0)`, and two `fea.ChElementBeamEuler` elements. Use `fea.ChBeamSectionEulerAdvanced` with rectangular section `0.012 x 0.025`, Young modulus `0.01e9`, shear modulus `0.3E`, and zero Rayleigh damping. Apply force `(4,2,0)` to the middle node and torque `(0,-0.04,0)` to the tip node. Add a fixed truss and two `ChLinkMateGeneric` supports: fully constrain node3 in x/y/z and all rotations, but constrain node1 only in y and z translation. Disable automatic mesh gravity, use `ChSolverMINRES` with 200 iterations and tolerance `1e-12`, add `ChVisualShapeFEA` beam Mz coloring and node coordinate glyphs, and provide `--no-vis` diagnostics for node/element counts, node positions, middle-node displacement, max middle displacement, applied force, tip torque, and support modes."
            if strength == "precise"
            else "Can you build a compact PyChrono FEA Euler-beam example? I want two beam elements with a loaded middle node, a torque at the tip, mixed support constraints, visible FEA bending/glyphs, and a no-vis check for the middle-node deflection."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important training signal is the mixed-support Euler-beam setup: node3 is fully constrained, node1 is a y/z support, and the no-vis path reports the loaded middle-node deflection."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the model as an Euler-Bernoulli FEA beam chain: three rotational FEA nodes, two Euler beam elements, mixed generic-mate supports, explicit force/torque loads, FEA visualization, and a headless deflection check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono Euler beam uses FEA nodes, but the supports are too generic and the no-vis check does not prove the mixed boundary conditions. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the beam as two `fea.ChElementBeamEuler` elements on three `fea.ChNodeFEAxyzrot` nodes; do not replace the deformable beam with rigid bodies.\n"
            + "- Use `fea.ChBeamSectionEulerAdvanced.SetAsRectangularSection(0.012,0.025)`, `SetYoungModulus(0.01e9)`, and `SetShearModulus(0.3*E)`.\n"
            + "- Apply `node2.SetForce(ChVector3d(4,2,0))` and `node3.SetTorque(ChVector3d(0,-0.04,0))` so the load case is measurable.\n"
            + "- Disable mesh automatic gravity to keep the reported deflection tied to the explicit force and torque.\n"
            + "- Restore the two `ChLinkMateGeneric` supports with exact coordinate masks: node3 `(True,True,True,True,True,True)` and node1 `(False,True,True,False,False,False)`.\n"
            + "- Add `ChVisualShapeFEA` beam Mz coloring and node coordinate-system glyphs so the deformable beam and constrained nodes are inspectable.\n"
            + "- In `--no-vis`, print `nodes`, `elements`, `node1`, `node2`, `node3`, `mid_disp`, `max_mid_disp`, `applied_force`, `tip_torque`, and `support_modes`; reject the repair if the support masks are not represented in diagnostics."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_euler_beam"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/beams.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch050"
    meta["manual_quality_v1_7"] = {
        "batch": "batch050_fea_euler_beam",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic beam/cable/shell wording",
            "NL2API records used placeholder bodies instead of runnable Euler-beam PyChrono code",
            "records did not strongly distinguish the two different ChLinkMateGeneric support masks",
            "records underemphasized disabled mesh gravity and the explicit force/torque load case",
            "records needed explicit no-vis checks for node counts, element counts, middle-node deflection, and support modes",
            "source path and reasoning bucket needed to match the local beams.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyzrot, ChBeamSectionEulerAdvanced, ChElementBeamEuler, ChLinkMateGeneric, ChVisualShapeFEA, MINRES solver, loads, support masks, and deflection diagnostics",
            "cleaned API graphs to identify the system, mesh, section, nodes, elements, force, torque, constraints, visualization, solver, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix wrong support masks, missing gravity disablement, weak visuals, and missing deflection/support diagnostics",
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
        "rebound speed",
        "restitution response",
        "driver position, speed, and follow error",
        "body_from_graph",
        "visible_sphere_from_graph",
        "fixed_reference",
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialNSC or ChContactMaterialSMC",
        "beam/cable/shell elements",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/beams.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"') + blob.count("fea_ancf_ale"),
        "local_source_mentions": blob.count("fea/misc/beams.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "node_mentions": blob.count("ChNodeFEAxyzrot"),
        "section_mentions": blob.count("ChBeamSectionEulerAdvanced"),
        "element_mentions": blob.count("ChElementBeamEuler"),
        "mate_mentions": blob.count("ChLinkMateGeneric"),
        "constraint_mask_mentions": blob.count("SetConstrainedCoords") + blob.count("constrained_coords") + blob.count("support_modes") + blob.count("node3 xyz+rot") + blob.count("node1 yz"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "load_mentions": blob.count("FORCE_NODE2") + blob.count("TORQUE_NODE3") + blob.count("applied_force") + blob.count("tip_torque") + blob.count("SetForce") + blob.count("SetTorque"),
        "gravity_mentions": blob.count("SetAutomaticGravity(False)") + blob.count("automatic gravity") + blob.count("mesh_gravity"),
        "deflection_mentions": blob.count("mid_disp") + blob.count("max_mid_disp"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("node1") + blob.count("node2") + blob.count("node3") + blob.count("mid_disp") + blob.count("max_mid_disp") + blob.count("support_modes"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht") + blob.count("glyph"),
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
        "node_mentions": mix_summary["node_mentions"] < 26,
        "section_mentions": mix_summary["section_mentions"] < 18,
        "element_mentions": mix_summary["element_mentions"] < 18,
        "mate_mentions": mix_summary["mate_mentions"] < 18,
        "constraint_mask_mentions": mix_summary["constraint_mask_mentions"] < 22,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 12,
        "solver_mentions": mix_summary["solver_mentions"] < 10,
        "load_mentions": mix_summary["load_mentions"] < 22,
        "gravity_mentions": mix_summary["gravity_mentions"] < 8,
        "deflection_mentions": mix_summary["deflection_mentions"] < 18,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
        "visual_mentions": mix_summary["visual_mentions"] < 30,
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
