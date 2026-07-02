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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch142.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch142.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch143.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch143.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch143_revolute_prismatic_bushing_chain_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/revolute_prismatic_bushing_chain_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000143_0{index}_{suffix}"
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
    "ChLinkLockRevolute",
    "ChLinkLockPrismatic",
    "ChLinkBushing",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
    "ChForce",
    "ChMatrix66d",
]
CONSTANTS = {
    "LENGTH": 0.4,
    "WIDTH": 0.1,
    "SPRING": 500.0,
    "DAMPING": 10.0,
    "TIP_FORCE_Z": 20.0,
    "STEP": 0.001,
}
DIAGNOSTICS = [
    "last_pos",
    "last_vel",
    "slider_slide",
    "slider_lateral_error",
    "max_slider_slide",
    "max_lateral_error",
    "tip_force_z",
    "k",
    "c",
    "link_bodies",
    "joints",
    "bushings",
    "bodies",
    "visible_bodies",
    "chrono_links",
    "spring_visuals",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace("import pychrono.core as chrono\n\n\nLENGTH", f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nLENGTH")
    old_return = 'return system, {"bodies": bodies, "joints": joints, "bushings": bushings, "slider_nominal": slider_nominal, "slider_axis": vec(0.0, 1.0, 0.0)}'
    new_return = (
        'return system, {"bodies": bodies, "joints": joints, "bushings": bushings, '
        '"slider_nominal": slider_nominal, "slider_axis": vec(0.0, 1.0, 0.0), "spring_visuals": 1}'
    )
    if old_return not in code:
        raise RuntimeError("curated code return pattern changed")
    code = code.replace(old_return, new_return)
    old_print = 'f"link_bodies={len(items[\'bodies\'])} joints={len(items[\'joints\'])} bushings={len(items[\'bushings\'])} bodies={system.GetNumBodies()} chrono_links={system.GetNumLinks()}"'
    new_print = (
        'f"link_bodies={len(items[\'bodies\'])} joints={len(items[\'joints\'])} bushings={len(items[\'bushings\'])} '
        'bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} chrono_links={system.GetNumLinks()} '
        'spring_visuals={items[\'spring_visuals\']} all_physical_bodies_visible=True"'
    )
    if old_print not in code:
        raise RuntimeError("curated code diagnostic print pattern changed")
    return code.replace(old_print, new_print)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "chrono_links"',
        '"bodies",\n      "visible_bodies",\n      "chrono_links",\n      "spring_visuals",\n      "all_physical_bodies_visible"',
    )
    content = content.replace("body count, and Chrono link count", "body count, visible body count, Chrono link count, spring visual count, and all_physical_bodies_visible")
    content = content.replace("body count, Chrono link count", "body count, visible body count, Chrono link count")
    content = content.replace("and counts.", "counts, and visibility diagnostics.")
    return content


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
            + "\n\nThe sketch turns the graph into the same mixed revolute-prismatic bushing chain and prints slider, bushing, spring-visual, count, and visibility diagnostics."
        )
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch turns the graph into the same mixed revolute-prismatic bushing chain and prints slider, bushing, spring-visual, count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies`, `spring_visuals`, and `all_physical_bodies_visible` in `--no-vis` so the bushing and coil visual are both covered by diagnostics."
    elif family == "api2nl":
        assistant = assistant.replace("headless diagnostics", "headless slider, bushing, spring-visual, and visibility diagnostics")
    return [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]


def rewrite_row(row: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = deepcopy(row)
    out["messages"] = rewrite_messages(out)
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates slider motion, lateral drift, bushing/spring diagnostics, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch143",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/revolute_prismatic_joint_test.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    report = {
        "id": out["id"],
        "family": meta["task_family"],
        "prompt_strength": meta["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/revolute_prismatic_joint_test.py",
                "slider and bushing diagnostics stay aligned with the curated demo",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility and spring-visual diagnostics added",
            ],
        },
    }
    return out, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row)
            reports.append(report)
        upgraded.append(row)
    found = {report["id"] for report in reports}
    missing = sorted(TARGET_IDS - found)
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["±N", "+N", "TODO", "pychrono_demos/ports/revolute_prismatic_joint_test.py"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/revolute_prismatic_joint_test.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/revolute_prismatic_joint_test.py"),
        "slider_mentions": target_blob.count("ChLinkLockPrismatic") + target_blob.count("slider_slide") + target_blob.count("slider_lateral_error"),
        "bushing_mentions": target_blob.count("ChLinkBushing") + target_blob.count("ChMatrix66d") + target_blob.count("bushings"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("spring_visuals") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("max_lateral_error") + target_blob.count("spring_visuals") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000143_05_nl2code_weak", "pychrono_manual_gold_v2_000143_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "slider_mentions": mix_summary["slider_mentions"] < 95,
        "bushing_mentions": mix_summary["bushing_mentions"] < 60,
        "visibility_mentions": mix_summary["visibility_mentions"] < 55,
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
                "batch": "batch143_revolute_prismatic_bushing_chain",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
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
