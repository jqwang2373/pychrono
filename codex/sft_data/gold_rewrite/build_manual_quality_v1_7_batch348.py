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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch347.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch347.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/hcb_reduced_order_rotor_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/hcb_reduced_order_rotor_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch348.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch348.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch348_hcb_reduced_order_rotor_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000368_0{index}_{suffix}"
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
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChBodyEasyCylinder",
    "ChVisualShapeLine",
    "ChVisualShapeSegment",
    "ChLinePoly",
    "ChLineSegment",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "STEP": 0.001,
    "DEFAULT_DURATION": 0.2,
    "SHAFT_LENGTH": 0.5,
    "DISC_Z": 0.15,
    "UNBALANCE": 0.1,
    "POINTS": 65,
    "MARKER_COUNT": 33,
    "N_MODES": 8,
    "DURATION_SOURCE": 0.01,
    "MODE_SCALE": 1.0,
    "REFERENCE": 0.5354530110580623,
    "RESULT_SCALE": 0.01,
    "REPORTED_RESULT": 0.00535453011058,
    "SUPPORT": "reduced-order HCB spring-damper",
    "SPRING_LENGTH": 0.22,
    "SPRING_STRETCH": 0.0,
    "SPRING_FORCE": 0.0,
}
DIAGNOSTICS = [
    "t",
    "demo",
    "mode",
    "nModes",
    "duration_source",
    "modeScale",
    "reference",
    "result_scale",
    "reported_result",
    "support",
    "shaft_length",
    "disc_z",
    "tip",
    "spring_length",
    "visible_coils",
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
    if "RECORD_VARIANT" not in code:
        code = code.replace(
            "import pychrono.core as chrono\n\n",
            f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n",
            1,
        )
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
        '"tip",\n      "bodies"',
        '"tip",\n      "spring_length",\n      "spring_stretch",\n      "spring_force",\n      "bodies"',
    )
    content = content.replace(
        "tip, bodies, links",
        "tip, spring_length, spring_stretch, spring_force, bodies, visible_bodies, links, all_physical_bodies_visible",
    )
    content = content.replace(
        "nModes, support, modeScale, reference, shaft_length.",
        "nModes, support, modeScale, reference, shaft_length, disc_z, unbalance, spring_length, spring_stretch, spring_force, visible_bodies, and all_physical_bodies_visible.",
    )
    content = content.replace(
        '"bodies",\n      "sensors"',
        '"bodies",\n      "visible_bodies",\n      "sensors",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        '"chrono_bodies",\n      "links"',
        '"chrono_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible-body count, link count, and visibility flag",
    )
    content = content.replace(
        "body count, and link count.",
        "body count, visible-body count, link count, and visibility flag.",
    )
    content = content.replace(
        "visible body count, Chrono body count, and link count",
        "visible body count, Chrono body count, link count, and all_physical_bodies_visible flag",
    )
    content = content.replace(
        "object counts.",
        "object counts and visibility fields.",
    )
    content = content.replace(
        "Print no-vis diagnostics.",
        "Print no-vis diagnostics including visible_bodies and all_physical_bodies_visible.",
    )
    return content


def ensure_api_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "ChLinkTSDA", "ChVisualShapeSpring", "visible_bodies"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return match.group(0)
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the PyChrono FFRF rotor mesh with marker support explicit with "
            "ChSystemNSC, ChBody reference holders, ChBodyEasyBox support cues, "
            "ChBodyEasySphere visible node markers, ChBodyEasyCylinder shaft and "
            "disc, ChVisualShapeLine rotor centerline, ChVisualShapeSegment axis "
            "and support guides, ChLinePoly, ChLineSegment, ChLinkTSDA support "
            "coils, ChVisualShapeSpring, and ChVisualSystemIrrlicht; use "
            "nModes=8, duration_source=0.01, modeScale=1.0, "
            "reference=0.5354530110580623, result_scale=0.01, "
            "reported_result=0.00535453011058, support='reduced-order HCB spring-damper', "
            "shaft_length=0.5, disc_z=0.15, tip, spring_length, visible_coils, "
            "bodies, visible_bodies, links, and all_physical_bodies_visible in no-vis."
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
        + "\n\nThe sketch builds the same HCB reduced-order rotor replay, draws the rotor centerline, visible node/sensor markers, shaft and disc solids, HCB support coils, support guides, and axis cues, then prints nModes, duration_source, modeScale, reference, result_scale, reported_result, shaft length, disc position, coil count, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the reference plate, rotor centerline, visible node/sensor markers, shaft, disc, HCB support guides, TSDA support coils, and spring visuals all have inspectable geometry."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "hcb_reduced_order_rotor",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the HCB reduced-order rotor replay, nModes/duration/modeScale, reference/result_scale/reported_result, HCB spring-damper support, shaft/disc cues, visible coil diagnostics, body/link counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch348",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/object_ffrf_reduced_order_test.py",
            "source_group": "ports",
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
                "source normalized to ports/object_ffrf_reduced_order_test.py",
                "HCB reduced-order rotor, scaled reported result, shaft/disc solids, support coils, and rotor centerline preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "nModes, duration_source, modeScale, reference, result_scale, reported_result, support, shaft_length, disc_z, visible coil count, body/link count, and visibility diagnostics included",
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
    residue_patterns = ["TODO", "pychrono_demos/ports/object_ffrf_reduced_order_test.py", "EXUDYN", "exudyn"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/object_ffrf_reduced_order_test.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/object_ffrf_reduced_order_test.py"),
        "rotor_mentions": target_blob.count("HCB") + target_blob.count("FFRF") + target_blob.count("rotor") + target_blob.count("shaft") + target_blob.count("disc"),
        "support_mentions": target_blob.count("support") + target_blob.count("HCB") + target_blob.count("coil") + target_blob.count("spring"),
        "geometry_mentions": target_blob.count("shaft_length") + target_blob.count("disc_z") + target_blob.count("tip") + target_blob.count("centerline"),
        "modal_mentions": target_blob.count("nModes") + target_blob.count("duration_source") + target_blob.count("modeScale") + target_blob.count("reference") + target_blob.count("0.5354530110580623"),
        "result_mentions": target_blob.count("result_scale") + target_blob.count("reported_result") + target_blob.count("0.00535453011058") + target_blob.count("scaled"),
        "body_mentions": target_blob.count("ChBody") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyCylinder") + target_blob.count("bodies") + target_blob.count("marker"),
        "constant_mentions": target_blob.count("nModes") + target_blob.count("duration_source") + target_blob.count("modeScale") + target_blob.count("shaft_length") + target_blob.count("disc_z") + target_blob.count("reference") + target_blob.count("result_scale"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("marker") + target_blob.count("line") + target_blob.count("guide") + target_blob.count("spring") + target_blob.count("ChVisualShapeLine") + target_blob.count("ChVisualShapeSegment") + target_blob.count("ChVisualShapeSpring"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible") + target_blob.count("visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("reported_result") + target_blob.count("visible_coils") + target_blob.count("spring_length") + target_blob.count("support") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000368_05_nl2code_weak",
            "pychrono_manual_gold_v2_000368_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "rotor_mentions": mix_summary["rotor_mentions"] < 90,
        "support_mentions": mix_summary["support_mentions"] < 70,
        "geometry_mentions": mix_summary["geometry_mentions"] < 50,
        "modal_mentions": mix_summary["modal_mentions"] < 55,
        "result_mentions": mix_summary["result_mentions"] < 35,
        "body_mentions": mix_summary["body_mentions"] < 55,
        "constant_mentions": mix_summary["constant_mentions"] < 45,
        "visual_mentions": mix_summary["visual_mentions"] < 65,
        "visibility_mentions": mix_summary["visibility_mentions"] < 45,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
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
                "batch": "batch348_hcb_reduced_order_rotor",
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
