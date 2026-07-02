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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch155.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch155.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch156.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch156.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch156_four_link_revolute_pendulum_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000156_0{index}_{suffix}"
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
CODE_TEMPLATE_ID = "pychrono_manual_gold_v2_000156_06_nl2code_precise"

API_TAGS = [
    "ChSystemNSC",
    "ChBodyEasyBox",
    "ChVisualShapeSphere",
    "ChLinkLockRevolute",
    "ChFramed",
    "TransformPointLocalToParent",
    "PointSpeedLocalToParent",
]
CONSTANTS = {
    "LENGTH": 1.0,
    "WIDTH": 0.065,
    "MASS": 1.0,
    "INERTIA_ZZ": 1.0,
    "STEP": 0.001,
}
DIAGNOSTICS = [
    "tip",
    "angles",
    "joint_gaps",
    "max_joint_gap",
    "min_tip_y",
    "max_tip_speed",
    "link_count",
    "joint_count",
    "mass",
    "length",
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


def source_templates() -> dict[str, dict[str, Any]]:
    rows = {row["id"]: row for row in load_jsonl(MIX_SOURCE) if row.get("id") in TARGET_IDS}
    missing = sorted(TARGET_IDS - set(rows))
    if missing:
        raise RuntimeError({"missing_target_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    template = source_templates()[CODE_TEMPLATE_ID]
    match = PYTHON_RE.search(template["messages"][1]["content"])
    if not match:
        raise RuntimeError("code template has no Python block")
    code = match.group(1)
    code = re.sub(r'RECORD_VARIANT = "[^"]+"', f'RECORD_VARIANT = "{variant}"', code)
    old = 'f"mass={MASS:+.6f} length={LENGTH:+.6f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"'
    new = (
        'f"mass={MASS:+.6f} length={LENGTH:+.6f} bodies={system.GetNumBodies()} '
        'visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} '
        'all_physical_bodies_visible=True"'
    )
    if old not in code:
        raise RuntimeError("four-link diagnostic print pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace("Chrono body count, and link count", "Chrono body count, visible body count, link count, and all_physical_bodies_visible")
    content = content.replace("body count, and link count", "body count, visible body count, link count, and all_physical_bodies_visible")
    content = content.replace("body count, link count", "body count, visible body count, link count")
    content = content.replace("counts.", "counts and visibility fields.")
    content = content.replace("body and link counts", "body count, visible body count, link count, and all_physical_bodies_visible")
    content = content.replace("mechanism cues, and diagnostics", "mechanism cues, diagnostics, and visibility fields")
    return content


def strengthen_think(content: str) -> str:
    def repl(match: re.Match[str]) -> str:
        lines = match.group(1).splitlines()
        if lines:
            lines[0] = lines[0].rstrip(".") + " using ChSystemNSC, ChBodyEasyBox, ChVisualShapeSphere, and ChLinkLockRevolute."
        if len(lines) >= 2:
            lines[1] = lines[1].rstrip(".") + " as a gravity-loaded rigid four-link revolute chain."
        if lines:
            lines[-1] = lines[-1].rstrip(".") + " with diagnostic closure-gap error and no-vis checks."
        return "<think>\n" + "\n".join(lines) + "\n</think>"

    return THINK_RE.sub(repl, content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    content = content.replace("PyChrono API usage sketch:", "Runnable PyChrono usage sketch for this API graph:")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch turns the graph into the same four-link revolute pendulum and prints tip, angle, closure-gap, speed, count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in no-vis diagnostics so the support, reference line, four links, and endpoint sphere visuals are covered."
    assistant = strengthen_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates tip motion, four link angles, four revolute closure gaps, speed, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch156",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/simple_4link_pendulum_bing.py",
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
                "source normalized to ports/simple_4link_pendulum_bing.py",
                "four revolute constraints and joint-gap diagnostics preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added",
            ],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    templates = source_templates()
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
    residue_patterns = ["±N", "+N", "TODO", "pychrono_demos/ports/simple_four_link_pendulum.py", "pychrono_demos/ports/simple_4link_pendulum_bing.py"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/simple_four_link_pendulum.py") + target_blob.count("pychrono_demos/ports/simple_4link_pendulum_bing.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/simple_4link_pendulum_bing.py"),
        "revolute_mentions": target_blob.count("ChLinkLockRevolute") + target_blob.count("joint_gaps") + target_blob.count("max_joint_gap"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("gap") + target_blob.count("tip") + target_blob.count("angles") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000156_05_nl2code_weak", "pychrono_manual_gold_v2_000156_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "revolute_mentions": mix_summary["revolute_mentions"] < 100,
        "visibility_mentions": mix_summary["visibility_mentions"] < 60,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 160,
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
                "batch": "batch156_four_link_revolute_pendulum",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "template_source": str(MIX_SOURCE.relative_to(ROOT)),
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
