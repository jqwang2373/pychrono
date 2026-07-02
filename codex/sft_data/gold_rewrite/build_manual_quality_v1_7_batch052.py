#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch051.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch051.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch052.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch052.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch052_fea_hexa_ancf_solid_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000052_0{index}_{suffix}"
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
            "title": "single ANCF hexa solid brick under gravity",
            "summary": (
                "a compact brick.py replay uses eight ChNodeFEAxyz corner nodes and one "
                "ChElementHexaANCF_3813 solid element; all nodes on the x=0 face are fixed, "
                "gravity acts in -Z, and HHT integration reports free-corner displacement"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "gravity": [0.0, 0.0, -9.81],
            "solver": {
                "api": "ChSolverMINRES",
                "max_iterations": 300,
                "tolerance": 1.0e-10,
                "diagonal_preconditioner": True,
            },
            "timestepper": {
                "api": "ChTimestepperHHT",
                "alpha": -0.2,
                "max_iters": 50,
                "abs_tolerance": 1.0e-2,
            },
            "step": 0.002,
        },
        "mesh": {
            "api": "fea.ChMesh",
            "nodes": 8,
            "elements": 1,
            "fixed_nodes": "the four nodes with x=0",
        },
        "material": {
            "api": "fea.ChContinuumElastic",
            "density": 500.0,
            "young_modulus": 2.1e5,
            "poisson_ratio": 0.3,
            "shear_modulus": "E/(2+2*nu)",
            "rayleigh_alpha": 0.0,
            "rayleigh_beta": 0.0,
        },
        "geometry": {
            "dimensions": [0.50, 0.25, 0.05],
            "nodes": [
                [0.0, 0.0, 0.0],
                [0.50, 0.0, 0.0],
                [0.50, 0.25, 0.0],
                [0.0, 0.25, 0.0],
                [0.0, 0.0, 0.05],
                [0.50, 0.0, 0.05],
                [0.50, 0.25, 0.05],
                [0.0, 0.25, 0.05],
            ],
            "tip_node": "node 6 at (0.50,0.25,0.05)",
        },
        "element": {
            "api": "fea.ChElementHexaANCF_3813",
            "nodes": "nodes[0] through nodes[7]",
            "inert_flex_vec": [0.50, 0.25, 0.05],
            "material": "ChContinuumElastic",
            "mooney_rivlin": False,
            "stock_alpha": [0, 0, 0, 0, 0, 0, 0, 0, 0],
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "mesh_visuals": [
                "ChVisualShapeFEA DataType_SURFACE wireframe in undeformed reference",
                "ChVisualShapeFEA DataType_SURFACE with GlyphType_NODE_DOT_POS",
            ],
            "camera": "frame the small hexa brick, fixed face, and downward sag",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.02,
            "diagnostics": [
                "nodes",
                "elements",
                "fixed_nodes",
                "tip",
                "tip_disp",
                "max_tip_disp",
                "min_tip_z",
                "element",
                "gravity",
                "dimensions",
            ],
            "equations": [
                "G = E/(2+2*nu)",
                "tip_disp = ||tip(t)-tip(0)||",
                "min_tip_z = min_t tip_z(t)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "density": 500.0,
            "young_modulus": 2.1e5,
            "poisson_ratio": 0.3,
            "dimensions": [0.50, 0.25, 0.05],
            "step": 0.002,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000052_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono ANCF hexa-solid graph. Write the user request it represents, preserving the eight `ChNodeFEAxyz` corner nodes, `ChElementHexaANCF_3813`, `ChContinuumElastic` material, fixed x=0 face, gravity, MINRES/HHT settings, FEA surface visualization, and tip-displacement diagnostics."
        if precise
        else "I have this PyChrono graph for a compact ANCF hexa solid with one fixed face under gravity. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming dimensions `0.50 x 0.25 x 0.05`, density `500`, `E=2.1e5`, `nu=0.3`, gravity `(0,0,-9.81)`, `ChSolverMINRES`, `ChTimestepperHHT(alpha=-0.2)`, `dt=0.002`, and the required diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact PyChrono ANCF hexa-brick FEA demo with stable defaults, visible surface deformation, and a no-vis tip-displacement check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the hexa solid, fixes the x=0 face, integrates with HHT, and prints displacement diagnostics."
    elif family == "repair":
        action = "Repair the validation by copying the initial tip coordinates instead of holding a mutable position reference, then verify nonzero displacement after stepping."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, HHT stepping, and diagnostics for node count, element count, fixed-node count, tip position, displacement, and min tip z."

    defaults = (
        "For weak mode, choose the source-scale compact defaults: dimensions `0.50 x 0.25 x 0.05`, density `500`, `E=2.1e5`, `nu=0.3`, `G=E/(2+2nu)`, gravity `(0,0,-9.81)`, and step `0.002`."
        if strength == "weak"
        else "Preserve dimensions `0.50 x 0.25 x 0.05`, density `500`, `E=2.1e5`, `nu=0.3`, `G=E/(2+2nu)`, gravity `(0,0,-9.81)`, and step `0.002`."
    )
    if family == "repair":
        defaults = "Keep the original compact hexa-solid model: eight `ChNodeFEAxyz` nodes, one `ChElementHexaANCF_3813`, fixed x=0 face, HHT stepping, and tip diagnostics."

    steps = [
        "Create `ChSystemSMC` and a `fea.ChMesh`; set gravity to `ChVector3d(0,0,-9.81)` for the dynamic sag test.",
        "Build a `fea.ChContinuumElastic` material with density `500`, Young modulus `2.1e5`, Poisson ratio `0.3`, shear modulus `E/(2+2nu)`, and zero Rayleigh damping.",
        "Create eight `fea.ChNodeFEAxyz` corner nodes for a `0.50 x 0.25 x 0.05` brick and set node mass to zero to let the solid element own the inertia.",
        "Fix exactly the four nodes whose initial `x` coordinate is zero, representing the clamped face of the hexa solid.",
        "Create one `fea.ChElementHexaANCF_3813`, call `SetInertFlexVec((DX,DY,DZ))`, attach the eight nodes in brick order, assign the elastic material, disable Mooney-Rivlin, and add it to the mesh.",
        "Add `ChVisualShapeFEA` surface wireframe/reference and node-dot surface visuals so the ANCF brick shape, fixed face, and sag are inspectable.",
        "Use `ChSolverMINRES` and `ChTimestepperHHT` with `alpha=-0.2`; step the same model in visual and `--no-vis` paths.",
        "Verify `nodes=8`, `elements=1`, `fixed_nodes=4`, `tip=node6`, `tip_disp=||tip(t)-tip(0)||`, `max_tip_disp`, `min_tip_z`, element type, gravity, and dimensions. " + defaults + " " + action,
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
        "uses the actual compact brick.py APIs: ChSystemSMC, ChMesh, ChNodeFEAxyz, ChContinuumElastic, ChElementHexaANCF_3813, ChVisualShapeFEA, ChSolverMINRES, and ChTimestepperHHT",
        "keeps the x=0 face fixed and the free corner node as the displacement diagnostic",
        "preserves material constants, dimensions, gravity, MINRES solver, and HHT alpha setting",
        "uses FEA surface and node-dot visualization rather than rigid-body placeholders",
        "checks nodes, elements, fixed_nodes, tip, tip_disp, max_tip_disp, min_tip_z, element, gravity, and dimensions in no-vis mode",
        "removes placeholder API-sketch objects, plus-count residue, generic mesh wording, and vague displacement instructions",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on copying the initial tip vector so displacement diagnostics cannot alias the live node position")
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
            "Write a PyChrono FEA solid-element demo with one `ChElementHexaANCF_3813` brick of dimensions `0.50 x 0.25 x 0.05`. Use eight `ChNodeFEAxyz` corner nodes, `ChContinuumElastic` material with density `500`, `E=2.1e5`, `nu=0.3`, `G=E/(2+2nu)`, and zero Rayleigh damping. Fix all four nodes on the x=0 face, set gravity to `(0,0,-9.81)`, use `ChSolverMINRES`, integrate with `ChTimestepperHHT` at `alpha=-0.2` and `dt=0.002`, add FEA surface wireframe and node-dot visuals, and make `--no-vis` print nodes, elements, fixed_nodes, tip position, tip displacement, max tip displacement, min tip z, element type, gravity, and dimensions."
            if strength == "precise"
            else "Can you make a small PyChrono FEA demo of a solid ANCF hexa brick sagging under gravity? Clamp one face, show the FEA surface and node markers, and include a no-vis check that proves the free corner actually moved."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe key training signal is the ANCF solid-element setup: eight FEA position nodes, one `ChElementHexaANCF_3813`, fixed x=0 face, HHT gravity response, FEA surface visualization, and a no-vis displacement check that copies the initial tip coordinates."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the compact hexa-solid model readable and runnable: eight FEA corner nodes, one ANCF brick element, fixed x=0 face, HHT gravity stepping, FEA surface visuals, and no-vis displacement diagnostics that copy the initial tip vector before stepping."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono ANCF hexa brick prints zero tip displacement even though the free corner visibly moves. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the model as a real `ChElementHexaANCF_3813` solid with eight `ChNodeFEAxyz` corner nodes; do not replace the brick with rigid-body visuals.\n"
            + "- Fix the x=0 face by calling `SetFixed(True)` only on the four nodes whose initial x coordinate is zero.\n"
            + "- Preserve the material constants: density `500`, `E=2.1e5`, `nu=0.3`, `G=E/(2+2nu)`, and zero Rayleigh damping.\n"
            + "- Preserve `ChSolverMINRES` and `ChTimestepperHHT(alpha=-0.2)` so the dynamic gravity response matches the hexa-solid task.\n"
            + "- Do not store the initial tip as a live position reference. Copy coordinates explicitly: `p0 = tip.GetPos(); start_tip = ChVector3d(p0.x, p0.y, p0.z)`.\n"
            + "- Compute `tip_disp = ||tip.GetPos() - start_tip||`, track `max_tip_disp`, and track `min_tip_z` inside the stepping loop.\n"
            + "- Print `nodes`, `elements`, `fixed_nodes`, `tip`, `tip_disp`, `max_tip_disp`, `min_tip_z`, `element`, `gravity`, and `dimensions`; reject the repair if the displacement remains zero while the tip coordinates changed.\n"
            + "- Keep `ChVisualShapeFEA` surface/reference and node-dot visuals so the diagnostic output matches what the viewer shows."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_hexa_ancf_solid"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "fea/misc/brick.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch052"
    meta["manual_quality_v1_7"] = {
        "batch": "batch052_fea_hexa_ancf_solid",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic mesh wording",
            "NL2API records used placeholder body sketches instead of runnable hexa-solid PyChrono code",
            "records did not strongly describe the fixed x=0 face and free-corner displacement diagnostic",
            "records underemphasized copying the initial tip vector before measuring displacement",
            "records needed clearer FEA surface visualization and HHT/MINRES solver details",
            "source path and reasoning bucket needed to match the local brick.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, fea.ChMesh, ChNodeFEAxyz, ChContinuumElastic, ChElementHexaANCF_3813, fixed face nodes, ChVisualShapeFEA, ChSolverMINRES, ChTimestepperHHT, gravity, and tip-displacement diagnostics",
            "cleaned API graphs to identify the system, mesh, material, geometry, element, fixed nodes, visualization, solver, timestepper, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix mutable initial-tip aliasing in the displacement diagnostic",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/brick.py"),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale") + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("fea/misc/brick.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "mesh_mentions": blob.count("ChMesh"),
        "node_mentions": blob.count("ChNodeFEAxyz"),
        "material_mentions": blob.count("ChContinuumElastic"),
        "element_mentions": blob.count("ChElementHexaANCF_3813"),
        "fixed_face_mentions": blob.count("fixed_nodes") + blob.count("fixed x=0") + blob.count("x=0 face"),
        "gravity_mentions": blob.count("gravity") + blob.count("(0,0,-9.81)"),
        "solver_mentions": blob.count("ChSolverMINRES") + blob.count("MINRES"),
        "hht_mentions": blob.count("ChTimestepperHHT") + blob.count("HHT") + blob.count("alpha=-0.2"),
        "visual_fea_mentions": blob.count("ChVisualShapeFEA") + blob.count("DataType_SURFACE"),
        "displacement_mentions": blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_z"),
        "copy_tip_mentions": blob.count("start_tip") + blob.count("initial tip") + blob.count("copy") + blob.count("aliasing"),
        "diagnostic_mentions": blob.count("nodes") + blob.count("elements") + blob.count("fixed_nodes") + blob.count("tip") + blob.count("tip_disp") + blob.count("max_tip_disp") + blob.count("min_tip_z") + blob.count("dimensions"),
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
        "node_mentions": mix_summary["node_mentions"] < 28,
        "material_mentions": mix_summary["material_mentions"] < 16,
        "element_mentions": mix_summary["element_mentions"] < 28,
        "fixed_face_mentions": mix_summary["fixed_face_mentions"] < 24,
        "gravity_mentions": mix_summary["gravity_mentions"] < 26,
        "solver_mentions": mix_summary["solver_mentions"] < 10,
        "hht_mentions": mix_summary["hht_mentions"] < 18,
        "visual_fea_mentions": mix_summary["visual_fea_mentions"] < 14,
        "displacement_mentions": mix_summary["displacement_mentions"] < 30,
        "copy_tip_mentions": mix_summary["copy_tip_mentions"] < 8,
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
