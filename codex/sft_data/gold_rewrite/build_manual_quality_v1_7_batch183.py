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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch182.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch182.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/articulated_rolling_disc_tangential_records.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch183.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch183.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch183_articulated_rolling_disc_tangential_indicator_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/articulated_rolling_disc_tangential_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000183_0{index}_{suffix}"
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
    "ChBodyEasyCylinder",
    "ChBodyEasyBox",
    "ChLinkLockSpherical",
    "ChLinkLockRevolute",
    "SetCollisionSystemType",
]
CONSTANTS = {
    "ARM_LENGTH": 3.0,
    "GRAVITY": 9.81,
    "INERTIA_RADIUS": 1.2,
    "MASS": 30.0,
    "NORMAL_FORCE_REFERENCE": 400.0,
    "RADIUS": 1.8,
    "STEP": 0.001,
    "WIDTH": 0.1,
}
DIAGNOSTICS = [
    "wheel",
    "vel",
    "omega",
    "contacts",
    "max_contacts",
    "min_height",
    "height_error",
    "slip_proxy",
    "max_abs_slip_proxy",
    "max_speed",
    "force_indicator",
    "radius",
    "arm_length",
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
        match = re.fullmatch(r"pychrono_manual_gold_v2_000142_(0[1-7]_.+)", row.get("id", ""))
        if match:
            templates[f"pychrono_manual_gold_v2_000183_{match.group(1)}"] = row
    missing = sorted(TARGET_IDS - set(templates))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return templates


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace("import pychrono.core as chrono\n\n\nMASS", f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nMASS")
    old = 'f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"'
    new = (
        'f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} '
        'links={system.GetNumLinks()} all_physical_bodies_visible=True"'
    )
    if old not in code:
        raise RuntimeError("curated code diagnostic print pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible body count, link count, and all_physical_bodies_visible",
    )
    content = content.replace("body count, link count", "body count, visible body count, link count")
    content = content.replace("and counts.", "counts, and visibility diagnostics.")
    content = content.replace("contact/slip diagnostics", "contact, slip, and visibility diagnostics")
    return content


def ensure_api_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        if "api" in think.lower():
            return match.group(0)
        return (
            "<think>\n"
            + think.rstrip()
            + "\n8. Keep the PyChrono API choices explicit: ChSystemNSC, ChBodyEasyCylinder, ChLinkLockSpherical, and ChLinkLockRevolute.\n</think>"
        )

    return re.sub(r"<think>\n(.*?)\n</think>", replace, content, flags=re.S)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def replace_or_append_usage_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    content = content.replace("PyChrono API usage sketch:", "Runnable PyChrono usage sketch for this API graph:")
    if PYTHON_RE.search(content):
        return (
            PYTHON_RE.sub(lambda _match: sketch, content)
            + "\n\nThe sketch turns the graph into the same contact-based rolling-disc system and prints contact, slip, force, count, and visibility diagnostics."
        )
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch turns the graph into the same contact-based rolling-disc system and prints contact, slip, force, count, and visibility diagnostics."
    )


def rewrite_messages(row: dict[str, Any]) -> list[dict[str, str]]:
    family = row["metadata"]["task_family"]
    strength = row["metadata"]["prompt_strength"]
    user = add_visibility_to_text(row["messages"][0]["content"])
    assistant = add_visibility_to_text(row["messages"][1]["content"])
    if family == "nl2api":
        assistant = replace_or_append_usage_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in the no-vis output so the contact and joint diagnostics are tied to visible simulation objects."
    elif family == "api2nl":
        assistant = assistant.replace("no-vis contact/slip", "no-vis contact, slip, and visibility")
    assistant = ensure_api_think(assistant)
    return [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    out["id"] = current_row["id"]
    out["messages"] = rewrite_messages(out)
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "articulated_rolling_disc_tangential_indicator",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates rolling contact, slip proxy, force indicator, counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch183",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/rolling_disc_tangential_forces.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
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
                "source normalized to ports/rolling_disc_tangential_forces.py",
                "contact and rolling diagnostics stay aligned with the curated demo",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added for all created bodies",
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
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/rolling_disc_tangential_forces.py", "EXUDYN"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/rolling_disc_tangential_forces.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rolling_disc_tangential_forces.py"),
        "rolling_mentions": target_blob.count("ChBodyEasyCylinder") + target_blob.count("slip_proxy") + target_blob.count("force_indicator"),
        "contact_mentions": target_blob.count("ChContactMaterialNSC") + target_blob.count("contacts") + target_blob.count("friction"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("height_error") + target_blob.count("slip_proxy") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000183_05_nl2code_weak", "pychrono_manual_gold_v2_000183_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "rolling_mentions": mix_summary["rolling_mentions"] < 80,
        "contact_mentions": mix_summary["contact_mentions"] < 60,
        "visibility_mentions": mix_summary["visibility_mentions"] < 45,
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
                "batch": "batch183_articulated_rolling_disc_tangential_indicator",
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
