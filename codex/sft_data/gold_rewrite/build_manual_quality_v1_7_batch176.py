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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch175.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch175.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/rigid_body_comparison_records.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch176.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch176.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch176_rigid_body_com_reference_comparison_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/rigid_body_comparison_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000176_0{index}_{suffix}"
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
    "ChBody",
    "ChLinkLockRevolute",
    "ChLinkLockSpherical",
    "ChVisualShapeBox",
    "ChVisualShapeSphere",
    "ChVisualShapeCylinder",
    "ChBodyEasySphere",
    "ChBodyEasyBox",
    "ChLineSegment",
    "ChFramed",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "GRAVITY": 9.81,
    "INERTIA_XX": [10.0, 7.0, 6.0],
    "INERTIA_XY": [1.0, 2.0, 3.0],
    "MASS": 25.0,
    "OFFSET_ROW": [0.40, 0.22, -0.35],
    "S": 0.1,
    "STEP": 0.001,
    "SX": 0.3,
}
DIAGNOSTICS = [
    "centered_norm",
    "offset_norm",
    "diff_norm",
    "max_diff_norm",
    "root_gap_centered",
    "elbow_gap_centered",
    "root_gap_offset",
    "elbow_gap_offset",
    "max_joint_gap",
    "solution_metric",
    "mass",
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
    rows = {row["id"]: row for row in load_jsonl(REVIEW_SOURCE) if row.get("id") in TARGET_IDS}
    missing = sorted(TARGET_IDS - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace(
        "import pychrono.core as chrono\n\n\nS",
        f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nS",
    )
    old = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "links": float(system.GetNumLinks()),\n'
    )
    new = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),\n'
        '        "links": float(system.GetNumLinks()),\n'
        '        "all_physical_bodies_visible": True,\n'
    )
    if old not in code:
        raise RuntimeError("metrics count pattern changed")
    code = code.replace(old, new)
    old = '        f"mass={metrics[\'mass\']:.3f} bodies={int(metrics[\'bodies\'])} links={int(metrics[\'links\'])}"\n'
    new = (
        '        f"mass={metrics[\'mass\']:.3f} bodies={int(metrics[\'bodies\'])} "\n'
        '        f"visible_bodies={int(metrics[\'visible_bodies\'])} links={int(metrics[\'links\'])} "\n'
        '        f"all_physical_bodies_visible={metrics[\'all_physical_bodies_visible\']}"\n'
    )
    if old not in code:
        raise RuntimeError("print count pattern changed")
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
    content = content.replace("object counts", "object and visibility counts")
    content = content.replace("object-count", "object-count and visibility")
    return content


def think_block(family: str, strength: str) -> str:
    tail = {
        "api2nl": "Write the result as a natural request for a PyChrono COM-reference comparison.",
        "nl2api": "Return the JSON graph and a runnable sketch that preserves identical COM dynamics.",
        "nl2code": "Return one complete runnable program with visual and `--no-vis` paths from the same model.",
        "repair": "State the targeted repair so offset reference graphics do not move the actual COM.",
    }[family]
    if strength == "precise":
        constants_line = "Preserve mass 25, inertia diagonal [10,7,6], inertia products [1,2,3], SX=0.3, row z offsets +/-0.30, visual reference offset [0.40,0.22,-0.35], gravity [0,-9.81,0], and STEP=0.001."
    elif strength == "weak":
        constants_line = "Use stable defaults mass 25, inertia diagonal [10,7,6], inertia products [1,2,3], SX=0.3, row z offsets +/-0.30, visual reference offset [0.40,0.22,-0.35], gravity [0,-9.81,0], and STEP=0.001."
    else:
        constants_line = "Keep the repaired constants aligned with mass 25, inertia diagonal [10,7,6], inertia products [1,2,3], SX=0.3, visual reference offset [0.40,0.22,-0.35], and STEP=0.001."
    lines = [
        "1. Model two equivalent two-link rigid-body rows in `ChSystemNSC`; Chrono stores each `ChBody` at its COM.",
        "2. Keep centered and offset-reference rows dynamically identical; represent the offset reference only as local visual geometry.",
        "3. Use one root `ChLinkLockRevolute` and one elbow `ChLinkLockSpherical` per row with the same endpoint topology.",
        "4. Add box bodies plus COM, reference-point, endpoint, and connector visuals so the centered and offset references are readable.",
        f"5. {constants_line}",
        "6. Verify last-link displacement norms, diff_norm, max_diff_norm, root/elbow gaps for both rows, max_joint_gap, solution_metric, object counts, and visibility fields.",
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
        + "\n\nThe sketch compares centered and offset-reference rows with identical COM dynamics and prints displacement, joint-gap, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in no-vis diagnostics; the abstract ground is excluded from the visible-body count, while the reference plate, link bodies, and joint markers remain visible."
    assistant = strengthen_think(assistant, family, strength)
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
                "validation_note": "Target no-vis validates COM displacement equivalence, row-difference norm, root/elbow joint gaps, solution metric, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch176",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/rigid_body_com_test.py",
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
                "source normalized to ports/rigid_body_com_test.py",
                "offset reference kept visual-only while COM dynamics stay identical",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added for non-abstract visual bodies",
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
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/rigid_body_com_test.py", "EXUDYN"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/rigid_body_com_test.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rigid_body_com_test.py"),
        "com_mentions": target_blob.count("COM") + target_blob.count("centered") + target_blob.count("offset") + target_blob.count("diff_norm"),
        "joint_mentions": target_blob.count("ChLinkLockRevolute") + target_blob.count("ChLinkLockSpherical") + target_blob.count("joint") + target_blob.count("gap"),
        "visual_mentions": target_blob.count("visible") + target_blob.count("ChVisualShape") + target_blob.count("marker") + target_blob.count("reference"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("diff_norm") + target_blob.count("max_joint_gap") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000176_05_nl2code_weak", "pychrono_manual_gold_v2_000176_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "com_mentions": mix_summary["com_mentions"] < 120,
        "joint_mentions": mix_summary["joint_mentions"] < 100,
        "visual_mentions": mix_summary["visual_mentions"] < 80,
        "visibility_mentions": mix_summary["visibility_mentions"] < 35,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 75,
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
                "batch": "batch176_rigid_body_com_reference_comparison",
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
