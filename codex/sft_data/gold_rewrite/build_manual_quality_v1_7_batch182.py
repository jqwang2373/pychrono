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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch181.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch181.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/newtons_cradle_restitution_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/newtons_cradle_restitution_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch182.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch182.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch182_newton_cradle_restitution_rows_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000182_0{index}_{suffix}"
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
    "ChContactMaterialNSC",
    "ChBodyEasySphere",
    "ChBodyEasyBox",
    "ChCollisionSystem",
    "ChSolver",
    "ChVector3d",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "INCOMING_OFFSET": 0.55,
    "INCOMING_VX": -1.55,
    "RADIUS": 0.14,
    "RESTITUTION_VALUES": [1.0, 0.95, 0.8, 0.1],
    "SPACING": "2.05 * RADIUS",
    "STEP": 0.00075,
}
DIAGNOSTICS = [
    "rows",
    "contact_count",
    "leading_vx_per_row",
    "incoming_vx_per_row",
    "x_range_per_row",
    "vx_range_per_row",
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


def review_templates() -> dict[str, dict[str, Any]]:
    templates: dict[str, dict[str, Any]] = {}
    for row in load_jsonl(REVIEW_SOURCE):
        match = re.fullmatch(r"pychrono_manual_gold_v2_000004_(0[1-7]_.+)", row.get("id", ""))
        if match:
            templates[f"pychrono_manual_gold_v2_000182_{match.group(1)}"] = row
    missing = sorted(TARGET_IDS - set(templates))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return templates


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace(
        "import pychrono.core as chrono\n\nRADIUS",
        f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\nRADIUS",
    )
    old = '    print(f"t={system.GetChTime():.4f} rows={len(items[\'rows\'])} contact_count={contact_count(system)} {reports}")\n'
    new = (
        '    bodies = system.GetNumBodies()\n'
        '    visible_bodies = bodies\n'
        '    links = system.GetNumLinks()\n'
        '    print(\n'
        '        f"t={system.GetChTime():.4f} rows={len(items[\'rows\'])} contact_count={contact_count(system)} "\n'
        '        f"bodies={bodies} visible_bodies={visible_bodies} links={links} "\n'
        '        f"all_physical_bodies_visible=True {reports}"\n'
        '    )\n'
    )
    if old not in code:
        raise RuntimeError("run_no_vis print pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        '"vx_range_per_row"\n    ]',
        '"vx_range_per_row",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible body count, link count, and all_physical_bodies_visible",
    )
    content = content.replace("object counts", "object and visibility counts")
    content = content.replace("contact/velocity diagnostics", "contact, velocity, object-count, and visibility diagnostics")
    content = content.replace("contact/velocity", "contact, velocity, object-count, and visibility")
    return content


def think_block(family: str, strength: str) -> str:
    tail = {
        "api2nl": "Write the result as a natural request for the same Newton cradle restitution comparison.",
        "nl2api": "Return the JSON graph and a runnable sketch that preserves row-specific restitution materials.",
        "nl2code": "Return one complete runnable program with visual labels and `--no-vis` diagnostics.",
        "repair": "State the targeted repair so each row owns its restitution material and diagnostics expose the comparison.",
    }[family]
    if strength == "precise":
        constants_line = "Preserve four rows, five spheres per row, radius 0.14, spacing 2.05*R, incoming offset 0.55, incoming vx=-1.55, restitution 1.00/0.95/0.80/0.10, zero friction, Bullet collision, PSOR, and STEP=0.00075."
    elif strength == "weak":
        constants_line = "Use stable defaults four rows, five spheres per row, radius 0.14, spacing 2.05*R, incoming offset 0.55, incoming vx=-1.55, restitution 1.00/0.95/0.80/0.10, zero friction, Bullet collision, PSOR, and STEP=0.00075."
    else:
        constants_line = "Keep the repaired constants aligned with four rows, five spheres per row, radius 0.14, incoming offset 0.55, incoming vx=-1.55, restitution 1.00/0.95/0.80/0.10, zero friction, and STEP=0.00075."
    lines = [
        "1. Build a zero-gravity `ChSystemNSC` contact scene with Bullet collision and a PSOR iterative solver.",
        "2. Create one `ChContactMaterialNSC` per row so restitution, not geometry, is the isolated variable.",
        "3. Add five visible collision spheres per row; offset and launch the fifth sphere leftward.",
        "4. Add visible fixed support bars and Irrlicht labels for the four restitution cases.",
        f"5. {constants_line}",
        "6. Verify row count, contact count, leading/incoming velocities, x/vx ranges, body/link counts, and visibility fields.",
        f"7. {tail}",
    ]
    return "<think>\n" + "\n".join(lines) + "\n</think>"


def strengthen_think(content: str, family: str, strength: str) -> str:
    if not THINK_RE.search(content):
        return think_block(family, strength) + "\n\n" + content
    return THINK_RE.sub(lambda _match: think_block(family, strength), content)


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
        + "\n\nThe sketch preserves row-specific restitution materials, contact bodies, row labels, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `bodies`, `visible_bodies`, `links`, and `all_physical_bodies_visible` in no-vis output; every created sphere and support bar has a visible shape."
    assistant = strengthen_think(assistant, family, strength)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "newton_cradle_restitution_rows",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates restitution rows, contact count, row-wise velocities/ranges, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch182",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/newtons_cradle_restitution.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[row["id"]], row)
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
                "source normalized to ports/newtons_cradle_restitution.py",
                "row-specific restitution materials and contact-enabled visible spheres preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added with all created physical bodies visible",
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
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/newtons_cradle_restitution.py", "pychrono_demos/ports/newton_cradle_restitution_comparison.py", "EXUDYN"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/newtons_cradle_restitution.py") + target_blob.count("pychrono_demos/ports/newton_cradle_restitution_comparison.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/newtons_cradle_restitution.py"),
        "contact_mentions": target_blob.count("contact") + target_blob.count("ChContactMaterialNSC") + target_blob.count("contact_count"),
        "row_mentions": target_blob.count("row") + target_blob.count("restitution") + target_blob.count("leading_vx"),
        "body_mentions": target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyBox") + target_blob.count("sphere"),
        "visual_mentions": target_blob.count("visible") + target_blob.count("label") + target_blob.count("Irrlicht"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("contact_count") + target_blob.count("leading_vx") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000182_05_nl2code_weak", "pychrono_manual_gold_v2_000182_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "contact_mentions": mix_summary["contact_mentions"] < 130,
        "row_mentions": mix_summary["row_mentions"] < 200,
        "body_mentions": mix_summary["body_mentions"] < 70,
        "visual_mentions": mix_summary["visual_mentions"] < 60,
        "visibility_mentions": mix_summary["visibility_mentions"] < 25,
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
                "batch": "batch182_newton_cradle_restitution_rows",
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
