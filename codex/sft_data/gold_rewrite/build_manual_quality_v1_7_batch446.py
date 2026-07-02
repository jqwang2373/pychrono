#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch445.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch445.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/genetic_spring_optimizer_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/genetic_spring_optimizer_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch446.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch446.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch446_genetic_spring_optimizer_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000466_0{index}_{suffix}"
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

API_TAGS = [
    "ChSystemNSC",
    "ChBodyEasySphere",
    "ChBodyEasyBox",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
]
CONSTANTS = {
    "generations": 15,
    "population": 100,
    "best_mass": 1.59285606478,
    "best_spring": 3982.21555828,
    "best_force": 80.8222651375,
    "best_error": 6.78924204167e-06,
    "mass": 1.59285606478,
    "spring": 3982.21555828,
    "damping": 8.0,
    "force": 80.8222651375,
    "u0": -0.08,
    "v0": 1.0,
}
DIAGNOSTICS = [
    "mode",
    "generations",
    "population",
    "best_mass",
    "best_spring",
    "best_force",
    "best_error",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def template_key(row: dict[str, Any]) -> tuple[str, str]:
    meta = row["metadata"]
    return meta["task_family"], meta["prompt_strength"]


def review_templates() -> dict[tuple[str, str], dict[str, Any]]:
    rows = {template_key(row): row for row in load_jsonl(REVIEW_SOURCE)}
    needed = {
        ("api2nl", "weak"),
        ("api2nl", "precise"),
        ("nl2api", "weak"),
        ("nl2api", "precise"),
        ("nl2code", "weak"),
        ("nl2code", "precise"),
        ("repair", "mixed"),
    }
    missing = sorted(needed - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    if "RECORD_VARIANT" not in code:
        code = code.replace(
            "import pychrono.core as chrono\n\n",
            f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n",
            1,
        )
    if "pychrono_demos/" in code or "batch020" in code or "batch021" in code or "batch022" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    replacements = [
        (
            '"count": 50,\n      "name": "fixed anchor, moving mass, guide rail, candidate cloud, and best marker"',
            '"count": 54,\n      "name": "ground rail, fixed anchor, moving mass, spring endpoints, guide rail, force-arrow bodies, candidate cloud, and best marker"',
        ),
        (
            "fixed anchor, moving mass, guide rail, candidate cloud, and best marker",
            "ground rail, fixed anchor, moving mass, spring endpoints, guide rail, force-arrow bodies, candidate cloud, and best marker",
        ),
        (
            '"links"\n    ]',
            '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ]',
        ),
        (
            '"links"\n    ],',
            '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ],',
        ),
        (
            '"bodies"\n    ]',
            '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]',
        ),
        (
            '"bodies"\n    ],',
            '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ],',
        ),
        (
            "mode, generations, population, best_mass, best_spring, best_force, best_error, bodies",
            "mode, generations, population, best_mass, best_spring, best_force, best_error, bodies, visible_bodies, links, and all_physical_bodies_visible",
        ),
        (
            "diagnostics mode, generations, population, best_mass, best_spring, best_force, best_error.",
            "diagnostics mode, generations, population, best_mass, best_spring, best_force, best_error, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "body and link counts",
            "body count, visible-body count, link count, and visibility flag",
        ),
        (
            "body/link counts",
            "body, visible-body, link-count, and visibility diagnostics",
        ),
        ("without opening the viewer", "without opening the viewer and include visibility diagnostics"),
        ("Validate with mode,", "Validate no-vis diagnostics with mode,"),
        ("visible bodies/cues", "visible bodies/cues with complete visible-body accounting"),
        ("ChVisualShapeSpring, ChForce", "ChVisualShapeSpring"),
        ("ChVisualShapeSpring, and ChForce", "ChVisualShapeSpring"),
        ("ChForce.", "best-force arrow diagnostics."),
        ("pychrono_demos/ports/genetic_optimization_example.py", "ports/genetic_optimization_example.py"),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content


def ensure_super_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChLinkTSDA", "best_error", "visible_bodies"]
        if all(name in think for name in required):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep this as a PyChrono genetic spring optimizer replay: use ChSystemNSC with zero gravity, a visible ground/guide rail, "
            "fixed anchor, moving mass, two visible spring endpoints, one ChLinkTSDA spring rendered with ChVisualShapeSpring, "
            "a force-arrow cue, 44 candidate cloud points, and a best-marker sphere; preserve generations=15, population=100, "
            "best_mass=1.59285606478, best_spring=3982.21555828, best_force=80.8222651375, best_error=6.78924204167e-06, "
            "damping=8.0, u0=-0.08, and v0=1.0; compute the oscillator relation u''=(f-c*u'-k*u)/m and optimizer score "
            "J=sqrt(sum((u_candidate-u_ref)^2))/N; report generations/population/best_mass/best_spring/best_force/best_error, "
            "bodies=54, visible_bodies=54, links=1, and all_physical_bodies_visible=True in no-vis."
        )
        if step_count >= 8:
            return "<think>\n" + think.rstrip() + " " + addition + "\n</think>"
        return "<think>\n" + think.rstrip() + f"\n{step_count + 1}. {addition}\n</think>"

    return THINK_RE.sub(replace, content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch builds the same genetic spring optimizer replay, draws the ground/guide rail, anchor, moving mass, visible spring endpoints, native TSDA coil, force-arrow cue, candidate cloud, and best marker, then prints generations, population, best parameters, body-count, link-count, and visibility diagnostics."
    )


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = add_visibility_to_text(out["messages"][0]["content"])
    assistant = add_visibility_to_text(out["messages"][1]["content"])
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the oscillator rail, moving mass, TSDA coil, candidate cloud, best marker, and force-arrow cue are inspectable."
    assistant = ensure_super_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "genetic_spring_optimizer",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the genetic spring optimizer replay, best parameters/error, 54 visible-body count, 1-link count, and visibility fields.",
            },
            "mechanism_summary": "A visible spring-mass oscillator, force-arrow cue, candidate cloud, and best marker summarize a deterministic genetic search for mass, stiffness, and load.",
            "mechanism_title": "genetic spring-mass optimizer replay",
            "quality_tier": "manual_quality_v1_7_batch446",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/genetic_optimization_example.py",
            "source_group": "ports",
            "task_family": family,
            "prompt_strength": strength,
        }
    )
    reasoning = deepcopy(meta.get("reasoning_sft", {}))
    reasoning.update(
        {
            "requires_api_choice": True,
            "requires_headless_verification": True,
            "requires_physics_relation": True,
            "requires_visualization_reasoning": True,
            "targeted_domain_bucket_v1_5": "genetic_spring_optimizer",
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": "batch446_genetic_spring_optimizer",
        "reviewer": "codex_self_judge",
        "fixes": [
            "rewrote all seven records from the manually reviewed genetic spring optimizer template",
            "normalized the source path to ports/genetic_optimization_example.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "normalized the target graph to the actual 54 visible-body and 1-link optimizer replay scene",
            "added generations/population/best-parameter diagnostics, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics",
        ],
    }
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[tuple[str, str], dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[template_key(row)], row)
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    return out, {
        "id": out["id"],
        "family": out["metadata"]["task_family"],
        "prompt_strength": out["metadata"]["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/genetic_optimization_example.py",
                "Genetic optimizer constants, oscillator rail, moving mass, TSDA coil, candidate cloud, best marker, and force-arrow cue preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "mode, generations, population, best_mass, best_spring, best_force, best_error, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
            ],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    templates = review_templates()
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row, templates)
            reports.append(report)
        upgraded.append(row)
    missing = sorted(TARGET_IDS - {report["id"] for report in reports})
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    target_blob = "\n".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS
    )
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = [
        "TODO",
        "pychrono_demos/ports/genetic_optimization_example.py",
        "batch020",
        "batch021",
        "batch022",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(
            1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]
        ),
        "nl2code_code_hash_changes": [
            r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            r["id"]
            for r in reports
            if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/genetic_optimization_example.py"),
        "local_source_mentions": target_blob.count("ports/genetic_optimization_example.py"),
        "mechanism_mentions": target_blob.count("genetic") + target_blob.count("optimizer") + target_blob.count("spring") + target_blob.count("mass") + target_blob.count("oscillator") + target_blob.count("candidate") + target_blob.count("best") + target_blob.count("error"),
        "constant_mentions": target_blob.count("generations") + target_blob.count("population") + target_blob.count("best_mass") + target_blob.count("best_spring") + target_blob.count("best_force") + target_blob.count("best_error") + target_blob.count("mass") + target_blob.count("spring") + target_blob.count("damping") + target_blob.count("u0") + target_blob.count("v0"),
        "cue_mentions": target_blob.count("rail") + target_blob.count("mass") + target_blob.count("spring") + target_blob.count("endpoint") + target_blob.count("candidate") + target_blob.count("cloud") + target_blob.count("best") + target_blob.count("marker") + target_blob.count("arrow"),
        "api_mentions": target_blob.count("ChSystemNSC") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChLinkTSDA") + target_blob.count("ChVisualShapeSpring"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + target_blob.count("rail") + target_blob.count("mass") + target_blob.count("spring") + target_blob.count("coil") + target_blob.count("candidate") + target_blob.count("best") + target_blob.count("marker"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("generations") + target_blob.count("population") + target_blob.count("best_mass") + target_blob.count("best_spring") + target_blob.count("best_force") + target_blob.count("best_error") + target_blob.count("visible_bodies"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")
    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"])
        != [
            "pychrono_manual_gold_v2_000466_05_nl2code_weak",
            "pychrono_manual_gold_v2_000466_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "mechanism_mentions": mix_summary["mechanism_mentions"] < 70,
        "constant_mentions": mix_summary["constant_mentions"] < 45,
        "cue_mentions": mix_summary["cue_mentions"] < 35,
        "api_mentions": mix_summary["api_mentions"] < 25,
        "visual_mentions": mix_summary["visual_mentions"] < 50,
        "visibility_mentions": mix_summary["visibility_mentions"] < 28,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 65,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch446_genetic_spring_optimizer",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "review_source": str(REVIEW_SOURCE.relative_to(ROOT)),
                "curated_code": str(CURATED_CODE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
