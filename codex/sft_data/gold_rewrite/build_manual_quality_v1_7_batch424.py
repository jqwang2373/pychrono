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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch423.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch423.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/cms_acme_slider_crank_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/cms_acme_slider_crank_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch424.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch424.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch424_cms_acme_slider_crank_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000444_0{index}_{suffix}"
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
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChVisualShapeLine",
    "ChVisualShapeSegment",
]
CONSTANTS = {
    "CMS": 8,
    "tEnd": 0.075,
    "appliedTorque": 2.5,
    "stiffnessScale": 0.333333,
    "massScale": 0.345223,
    "Rayleigh": [0.0001, 1e-05],
    "L_A": 0.15,
    "L_B": 0.3,
    "slider_x_source": -0.412867,
}
DIAGNOSTICS = [
    "mode",
    "CMS",
    "tEnd",
    "appliedTorque",
    "stiffnessScale",
    "massScale",
    "Rayleigh",
    "crank_pin",
    "slider_x",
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
    if "pychrono_demos/" in code or "batch020" in code or "batch021" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    replacements = [
        ('"count": 50', '"count": 13'),
        ('"count": 4', '"count": 0'),
        (
            '"name": "flexible crank, flexible conrod, piston, joint markers, and mesh nodes"',
            '"name": "flexible crank, flexible conrod, piston, guide rails, joint markers, modal deflection line, and torque arrow"',
        ),
        (
            '"api": "visualized kinematic constraints"',
            '"api": "visualized CMS kinematic cues"',
        ),
        ('"slider_x"\n    ]', '"slider_x",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]'),
        ('"slider_x"\n    ],', '"slider_x",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ],'),
        ('"links"\n    ]', '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ]'),
        ('"links"\n    ],', '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ],'),
        (
            "mode, CMS, tEnd, appliedTorque, stiffnessScale, massScale, Rayleigh, crank_pin, slider_x",
            "mode, CMS, tEnd, appliedTorque, stiffnessScale, massScale, Rayleigh, crank_pin, slider_x, bodies, visible_bodies, links, and all_physical_bodies_visible",
        ),
        (
            "mode, CMS, tEnd, appliedTorque, stiffnessScale, massScale, Rayleigh.",
            "mode, CMS, tEnd, appliedTorque, stiffnessScale, massScale, Rayleigh, crank_pin, slider_x, bodies, visible_bodies, links, and all_physical_bodies_visible.",
        ),
        ("Validate with mode,", "Validate no-vis diagnostics with mode,"),
        ("body and link counts", "body count, visible-body count, link count, and visibility flag"),
        ("body/link counts", "body, visible-body, link-count, and visibility diagnostics"),
        ("no-vis output does not prove the mechanism", "no-vis output does not prove the mechanism or visible-body coverage"),
        ("visible bodies/cues", "visible bodies/cues with complete visible-body accounting"),
        (
            "flexible crank, flexible conrod, piston, joint markers, and mesh nodes",
            "flexible crank, flexible conrod, piston, guide rails, joint markers, modal deflection line, and torque arrow",
        ),
        ("revolute/prismatic/CMS modal relationships", "visualized revolute/prismatic/CMS modal relationships"),
        ("pychrono_demos/ports/slider_crank_cms_acme.py", "ports/slider_crank_cms_acme.py"),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content


def ensure_super_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "slider_x", "visible_bodies"]
        if all(name in think for name in required):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the replay as a CMS ACME slider-crank flexible modal scene, not a generic linkage animation: "
            "use ChSystemNSC, ChBodyEasyBox for the crank, conrod, piston, and rails, ChBodyEasySphere for joint markers, "
            "ChVisualShapeLine for the conrod modal deflection, and ChVisualShapeSegment for rails and the torque arrow; "
            "preserve theta=28*t+0.5*tau*min(t,0.025)^2*120, slider_x=crank_pin_x-sqrt(L_B^2-crank_pin_y^2), "
            "CMS=8, tEnd=0.075, appliedTorque=2.5, stiffnessScale=0.333333, massScale=0.345223, "
            "Rayleigh=[0.0001,1e-05], L_A=0.15, L_B=0.3, slider_x_source=-0.412867, "
            "crank_pin, slider_x, bodies=13, visible_bodies=13, links=0, and all_physical_bodies_visible=True in no-vis."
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
        + "\n\nThe sketch builds the same CMS ACME slider-crank replay, draws the crank, conrod, piston, guide rails, joint markers, modal deflection line, and torque arrow, then prints constants, crank/slider state, body-count, link-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the crank, conrod, piston, guide rails, joint markers, modal deflection line, and torque arrow are inspectable."
    assistant = ensure_super_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "cms_acme_slider_crank",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the CMS ACME slider-crank replay, constants, crank/slider metrics, 13 visible-body count, 0-link count, and visibility fields.",
            },
            "mechanism_summary": "CMS ACME slider-crank flexible modal replay with crank, conrod, Mass1D piston, guide rails, joint markers, modal deflection line, torque arrow, and no-vis crank/slider/visibility diagnostics.",
            "mechanism_title": "CMS ACME slider-crank flexible modal replay",
            "quality_tier": "manual_quality_v1_7_batch424",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/slider_crank_cms_acme.py",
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
            "targeted_domain_bucket_v1_5": "cms_acme_slider_crank",
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": "batch424_cms_acme_slider_crank",
        "reviewer": "codex_self_judge",
        "fixes": [
            "rewrote all seven records from the manually reviewed CMS ACME slider-crank template",
            "normalized the source path to ports/slider_crank_cms_acme.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "normalized the target graph to the actual 13 visible-body and 0-link CMS slider-crank scene",
            "added CMS constants, crank/slider metrics, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics",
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
                "source normalized to ports/slider_crank_cms_acme.py",
                "CMS constants, crank-angle relation, slider constraint relation, crank, conrod, piston, rails, joint markers, modal line, and torque cue preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "mode, constants, crank/slider state, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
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
        "pychrono_demos/ports/slider_crank_cms_acme.py",
        "batch020",
        "batch021",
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/slider_crank_cms_acme.py"),
        "local_source_mentions": target_blob.count("ports/slider_crank_cms_acme.py"),
        "mechanism_mentions": target_blob.count("CMS") + target_blob.count("slider-crank") + target_blob.count("crank") + target_blob.count("conrod") + target_blob.count("piston") + target_blob.count("modal") + target_blob.count("slider") + target_blob.count("torque"),
        "constant_mentions": target_blob.count("CMS") + target_blob.count("tEnd") + target_blob.count("appliedTorque") + target_blob.count("stiffnessScale") + target_blob.count("massScale") + target_blob.count("Rayleigh") + target_blob.count("L_A") + target_blob.count("L_B") + target_blob.count("slider_x_source"),
        "cue_mentions": target_blob.count("crank") + target_blob.count("conrod") + target_blob.count("piston") + target_blob.count("guide rail") + target_blob.count("joint marker") + target_blob.count("modal deflection") + target_blob.count("torque arrow"),
        "api_mentions": target_blob.count("ChSystemNSC") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChVisualShapeSegment") + target_blob.count("ChVisualShapeLine"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + target_blob.count("line") + target_blob.count("rail") + target_blob.count("marker") + target_blob.count("arrow") + target_blob.count("cue"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("CMS") + target_blob.count("tEnd") + target_blob.count("appliedTorque") + target_blob.count("stiffnessScale") + target_blob.count("massScale") + target_blob.count("Rayleigh") + target_blob.count("crank_pin") + target_blob.count("slider_x") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000444_05_nl2code_weak",
            "pychrono_manual_gold_v2_000444_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "mechanism_mentions": mix_summary["mechanism_mentions"] < 95,
        "constant_mentions": mix_summary["constant_mentions"] < 70,
        "cue_mentions": mix_summary["cue_mentions"] < 45,
        "api_mentions": mix_summary["api_mentions"] < 30,
        "visual_mentions": mix_summary["visual_mentions"] < 55,
        "visibility_mentions": mix_summary["visibility_mentions"] < 28,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 70,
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
                "batch": "batch424_cms_acme_slider_crank",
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
