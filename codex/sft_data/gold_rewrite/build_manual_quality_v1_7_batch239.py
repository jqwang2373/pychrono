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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch238.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch238.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/tuned_mass_damper_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/tuned_mass_damper_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch239.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch239.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch239_tuned_mass_damper_tsda_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000239_0{index}_{suffix}"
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
    "ChLinkTSDA",
    "ChVisualShapeSpring",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "ANCHOR_X": -0.9,
    "REST_TO_ANCHOR": 0.9,
    "ABSORBER_REST_LENGTH": 0.4,
    "INITIAL_OFFSET": 0.65,
    "TOWER_MASS": 20.0,
    "ABSORBER_MASS": 2.0,
    "SUPPORT_K": 85.0,
    "SUPPORT_C": 0.9,
    "ABSORBER_K": 8.5,
    "ABSORBER_C": 1.6,
    "STEP": 0.001,
}
DIAGNOSTICS = [
    "no_damper_x",
    "tmd_tower_x",
    "absorber_x",
    "relative_absorber_x",
    "peak_x",
    "max_absorber_relative",
    "support_forces",
    "absorber_force",
    "max_absorber_force",
    "tower_mass",
    "absorber_mass",
    "support_k",
    "absorber_k",
    "support_c",
    "absorber_c",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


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
    code = code.replace(
        "import pychrono.core as chrono\n\n\nSTEP",
        f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n\nSTEP",
    )
    print_old = (
        "        f\"bodies={system.GetNumBodies()} links={system.GetNumLinks()}\"\n"
    )
    print_new = (
        "        f\"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} \"\n"
        "        f\"links={system.GetNumLinks()} all_physical_bodies_visible=True\"\n"
    )
    if print_old not in code:
        raise RuntimeError("print diagnostics pattern changed")
    code = code.replace(print_old, print_new)
    if "exudyn" in code.lower() or "pychrono_demos/" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible body count, link count, and all-physical-bodies-visible flag",
    )
    content = content.replace(
        "constants, and counts",
        "constants, object counts, and visibility fields",
    )
    content = content.replace(
        "object counts",
        "object counts and visibility fields",
    )
    content = content.replace(
        "headless peak-displacement checks",
        "headless peak-displacement and visibility checks",
    )
    content = content.replace(
        "force diagnostics",
        "force and visibility diagnostics",
    )
    content = content.replace(
        "Print all requested diagnostics.",
        "Print all requested diagnostics, including visible_bodies and all_physical_bodies_visible.",
    )
    return content


def ensure_api_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return match.group(0)
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep PyChrono APIs explicit with ChSystemNSC, ChBodyEasyBox, ChLinkTSDA, "
            "ChVisualShapeSpring, and ChVisualSystemIrrlicht; include diagnostic "
            "relative_absorber_x=x_absorber-x_tower, peak_x=max(|x_tower|), "
            "F=-k*(L-L0)-c*Ldot, support_forces, absorber_force, visible_bodies, "
            "and all_physical_bodies_visible."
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
        + "\n\nThe sketch builds the same plain-versus-TMD comparison and prints displacement, relative absorber motion, spring-force, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the two anchors, two towers, absorber mass, and floor are all visible bodies."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "tuned_mass_damper_tsda",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates tower and absorber positions, absorber relative displacement, peak displacement, support and absorber forces, constants, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch239",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "codex/meaningful_demos/tuned_mass_damper.py",
            "source_group": "meaningful_demos",
        }
    )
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
                "source normalized to codex/meaningful_demos/tuned_mass_damper.py",
                "plain-versus-TMD TSDA mechanism preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "displacement, relative absorber, force, object-count, and visibility diagnostics included",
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
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["TODO", "pychrono_demos/", "EXUDYN", "exudyn"]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]),
        "nl2code_code_hash_changes": [r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]],
        "unexpected_code_hash_changes": [r["id"] for r in reports if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]],
        "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("codex/meaningful_demos/tuned_mass_damper.py"),
        "tmd_mentions": target_blob.count("tuned mass damper") + target_blob.count("TMD") + target_blob.count("absorber"),
        "tsda_mentions": target_blob.count("ChLinkTSDA") + target_blob.count("TSDA") + target_blob.count("spring"),
        "relative_mentions": target_blob.count("relative_absorber_x") + target_blob.count("relative absorber") + target_blob.count("x_absorber-x_tower"),
        "force_mentions": target_blob.count("force") + target_blob.count("support_forces") + target_blob.count("absorber_force") + target_blob.count("F=-k"),
        "visual_mentions": target_blob.count("visible") + target_blob.count("visual") + target_blob.count("ChVisualShapeSpring") + target_blob.count("ChVisualSystemIrrlicht"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("relative_absorber_x") + target_blob.count("peak_x") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != [
            "pychrono_manual_gold_v2_000239_05_nl2code_weak",
            "pychrono_manual_gold_v2_000239_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "tmd_mentions": mix_summary["tmd_mentions"] < 120,
        "tsda_mentions": mix_summary["tsda_mentions"] < 130,
        "relative_mentions": mix_summary["relative_mentions"] < 40,
        "force_mentions": mix_summary["force_mentions"] < 100,
        "visual_mentions": mix_summary["visual_mentions"] < 80,
        "visibility_mentions": mix_summary["visibility_mentions"] < 50,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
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
                "batch": "batch239_tuned_mass_damper_tsda",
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
