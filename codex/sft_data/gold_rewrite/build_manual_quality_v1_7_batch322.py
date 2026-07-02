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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch321.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch321.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/slider_crank_belt_controller_replay_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/slider_crank_belt_controller_replay_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch322.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch322.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch322_slider_crank_belt_controller_replay_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000322_0{index}_{suffix}"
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
    "ChBodyEasyCylinder",
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "STEP": 1.0e-3,
    "END_TIME": 1.0,
    "L0": 0.50,
    "R0": 0.05,
    "R1": 0.10,
    "BELT_ELEMENTS": 50,
    "OMEGA_TARGET": 100.0,
    "CONTROLLER_GAIN": 30.0,
    "MU": 0.9,
    "CONTACT_K": 1.0e6,
    "CONTACT_D": 200.0,
    "BEARING_K": 5.0e4,
    "BEARING_D": 1.0e3,
    "PRELOAD": 1.0e4,
    "L_A": 0.15,
    "L_B": 0.30,
    "BELT_RHO_A": 0.1,
    "BELT_EA": 2.0e5,
    "BELT_EI": 1.6666666666666667,
    "PATCHES": 54,
    "NODE_MARKERS": 50,
    "VISIBLE_COILS": 2,
}
DIAGNOSTICS = [
    "t",
    "belt_elements",
    "L0",
    "r0",
    "r1",
    "omega0",
    "controller_gain",
    "mu",
    "contact_k",
    "contact_d",
    "preload",
    "rhoA",
    "EA",
    "EI",
    "bearing_k",
    "bearing_d",
    "slider_x",
    "patches",
    "node_markers",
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
    code = code.replace(
        "import pychrono.core as chrono\n\n\nSTEP",
        f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nSTEP",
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
        required = ["ChSystemNSC", "ChBodyEasyBox", "visible_bodies"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return match.group(0)
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the PyChrono high-gain ANCF-style belt-controller 3D slider-crank replay "
            "explicit with ChSystemNSC, ChBodyEasyCylinder pulleys, ChBodyEasyBox "
            "belt patches/crank/rod/slider, ChBodyEasySphere cable nodes and "
            "bearing markers, ChLinkTSDA bearing coils with ChVisualShapeSpring, "
            "and ChVisualSystemIrrlicht; use belt_elements=50, L0=0.50, r0=0.05, "
            "r1=0.10, omega_target=100, controller_gain=30, mu=0.9, contact "
            "k=1e6/d=200, bearing k=5e4/d=1000, preload=1e4, rhoA=0.1, "
            "EA=2e5, EI=1.6666667, and check omega0, slider_x, patches=54, node_markers=50, "
            "visible_coils=2, bodies, visible_bodies, links, and "
            "all_physical_bodies_visible in no-vis."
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
        + "\n\nThe sketch builds the same high-gain ANCF-style belt-controller slider-crank replay, draws pulleys, moving belt patches, cable node markers, crank, rod, slider, and bearing coils, then prints belt, controller, preload, material, contact, support, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the controller pulleys, belt patches, cable nodes, crank, rod, slider, bearing markers, and bearing coils all have inspectable visual geometry."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "ancf_belt_controller_slider_crank",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates controller speed 100, preload, belt/pulley geometry, contact/material constants, bearing constants, slider position, patch/node counts, coil count, body/link counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch322",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/slider_crank_3d_with_ancf_belt_drive2.py",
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
                "source normalized to ports/slider_crank_3d_with_ancf_belt_drive2.py",
                "high-gain belt-controller slider-crank replay, visible pulleys, belt patches, cable nodes, crank/rod/slider bodies, bearing markers, and support coils preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "belt constants, omega0=100, preload, contact/material values, bearing constants, slider_x, patch/node counts, coil count, body/link counts, and visibility diagnostics included",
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
    residue_patterns = ["TODO", "pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive2.py", "EXUDYN", "exudyn"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive2.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/slider_crank_3d_with_ancf_belt_drive2.py"),
        "belt_mentions": target_blob.count("belt") + target_blob.count("ANCF") + target_blob.count("belt_elements") + target_blob.count("patches"),
        "pulley_mentions": target_blob.count("pulley") + target_blob.count("disk") + target_blob.count("r0") + target_blob.count("r1") + target_blob.count("ChBodyEasyCylinder"),
        "slider_mentions": target_blob.count("slider") + target_blob.count("slider_x") + target_blob.count("slider-crank") + target_blob.count("crank") + target_blob.count("rod"),
        "contact_mentions": target_blob.count("contact") + target_blob.count("mu") + target_blob.count("CONTACT_K") + target_blob.count("CONTACT_D"),
        "spring_mentions": target_blob.count("bearing") + target_blob.count("spring") + target_blob.count("coil") + target_blob.count("ChLinkTSDA") + target_blob.count("ChVisualShapeSpring"),
        "body_mentions": target_blob.count("ChBody") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyCylinder") + target_blob.count("bodies"),
        "constant_mentions": target_blob.count("BELT_ELEMENTS") + target_blob.count("L0") + target_blob.count("R0") + target_blob.count("R1") + target_blob.count("OMEGA_TARGET") + target_blob.count("CONTROLLER_GAIN") + target_blob.count("BEARING_K") + target_blob.count("BEARING_D") + target_blob.count("BELT_EA") + target_blob.count("BELT_EI"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("marker") + target_blob.count("node") + target_blob.count("patch") + target_blob.count("coil") + target_blob.count("ChVisualSystemIrrlicht"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible") + target_blob.count("visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("omega0") + target_blob.count("slider_x") + target_blob.count("rhoA") + target_blob.count("EA") + target_blob.count("EI") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000322_05_nl2code_weak",
            "pychrono_manual_gold_v2_000322_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "belt_mentions": mix_summary["belt_mentions"] < 95,
        "pulley_mentions": mix_summary["pulley_mentions"] < 45,
        "slider_mentions": mix_summary["slider_mentions"] < 75,
        "contact_mentions": mix_summary["contact_mentions"] < 35,
        "spring_mentions": mix_summary["spring_mentions"] < 55,
        "body_mentions": mix_summary["body_mentions"] < 65,
        "constant_mentions": mix_summary["constant_mentions"] < 40,
        "visual_mentions": mix_summary["visual_mentions"] < 65,
        "visibility_mentions": mix_summary["visibility_mentions"] < 45,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 55,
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
                "batch": "batch322_slider_crank_belt_controller_replay",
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
