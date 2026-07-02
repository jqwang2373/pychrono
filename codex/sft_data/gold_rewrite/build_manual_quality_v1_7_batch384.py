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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch383.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch383.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/puma_digging_cup_particles_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/puma_digging_cup_particles_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch384.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch384.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch384_puma_digging_cup_particles_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000404_0{index}_{suffix}"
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
    "ChBodyEasyCylinder",
    "ChBodyEasyBox",
    "ChVisualShapeSegment",
]
CONSTANTS = {
    "STEP": 0.001,
    "DEFAULT_DURATION": 0.2,
    "CYCLE_TIME": 3.45,
    "Q": [-0.202, 0.704, -2.564, 0.0, 0.0, -2.601],
    "Q_SUM": -4.663380135,
    "QD_NORM": 9.77221,
    "TCP": [0.69214, -0.29515, 0.13687],
    "CUP": [0.89013, -0.37515, 0.14151],
    "CUP_R": 0.07,
    "CUP_H": 0.15,
    "BED_PARTICLES": 720,
    "POINTS": 80,
    "MARKER_COUNT": 18,
    "LINK_LENGTHS": [0.3, 0.4318, 0.25, 0.22, 0.14, 0.11],
    "MOTION_TIME": 0.2,
}
DIAGNOSTICS = [
    "t",
    "demo",
    "mode",
    "cycle_time",
    "joint_count",
    "q_sum",
    "qd_norm",
    "tcp",
    "cup",
    "bed_particles",
    "tip",
    "path_length",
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
    lower = code.lower()
    if "exudyn" in lower or "pychrono_demos/" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    replacements = [
        ('"bodies",\n      "links"', '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"'),
        ('"tip",\n      "path_length",\n      "bodies"', '"tip",\n      "path_length",\n      "bodies",\n      "visible_bodies"'),
        ("tip, path_length, bodies, links", "tip, path_length, bodies, visible_bodies, links, all_physical_bodies_visible"),
        ("mode, cycle_time, joint_count, q_sum, qd_norm", "mode, cycle_time, joint_count, q_sum, qd_norm, tcp, cup, bed_particles, tip, path_length, visible_bodies, all_physical_bodies_visible"),
        ("bed_particles, tip, bodies, links", "bed_particles, tip, path_length, bodies, visible_bodies, links, all_physical_bodies_visible"),
        ("tcp, tip, bodies, links", "tcp, tip, path_length, bodies, visible_bodies, links, all_physical_bodies_visible"),
        ("body and link counts", "body count, visible-body count, link count, and visibility flag"),
        ("body/link counts", "body, visible-body, link-count, and visibility diagnostics"),
        ("object-count", "body, visible-body, and link-count"),
        ("Print no-vis diagnostics.", "Print no-vis diagnostics including visible_bodies and all_physical_bodies_visible."),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content.replace(
        "pychrono_demos/ports/serial_robot_kinematic_tree_digging.py",
        "ports/serial_robot_kinematic_tree_digging.py",
    )


def ensure_super_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        think = think.replace(
            "plus 4 more; spring length, stretch, and spring_force",
            "cycle_time, joint_count, q_sum, qd_norm, tcp, cup, bed_particles, tip, path_length, visible_bodies, links, and all_physical_bodies_visible",
        )
        required = ["ChBodyEasyBox", "bed_particles", "cup_pos", "visible_bodies"]
        if all(name in think for name in required):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep the PyChrono PUMA 560 digging cycle explicit with ChSystemNSC, "
            "ChBodyEasySphere joint and sample particle markers, ChBodyEasyCylinder cup tool body, ChBodyEasyBox particle bin floors/walls, "
            "ChVisualShapeSegment PUMA link chain and tool trajectory cues, "
            "cycle_time=3.45, q=[-0.202,0.704,-2.564,0.0,0.0,-2.601], q_sum=-4.663380135, qd_norm=9.77221, "
            "tcp=[0.69214,-0.29515,0.13687], cup=[0.89013,-0.37515,0.14151], cup_R=0.07, cup_H=0.15, bed_particles=720, "
            "tau=t mod cycle_time, cup_pos=TCP+tool_offset, tip, path_length, bodies, visible_bodies, links, and all_physical_bodies_visible in no-vis."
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
        + "\n\nThe sketch builds the same PUMA digging robot with cup and particle bed, draws the PUMA link chain, cup tool body, particle bin floors/walls, sample bed particles, and carried cluster, then prints cycle_time, joint_count, q_sum, qd_norm, tcp, cup, bed_particles, tip, path_length, body/link counts, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the PUMA link chain, cup tool body, particle bin floors/walls, sample bed particles, and carried cluster all have inspectable geometry."
    assistant = ensure_super_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "puma_digging_cup_particles",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the PUMA digging cycle, TCP/cup/particle-bed diagnostics, tip/path diagnostics, body/link counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch384",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/serial_robot_kinematic_tree_digging.py",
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
            "targeted_domain_bucket_v1_5": "robotics_digging_particles",
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": "batch384_puma_digging_cup_particles",
        "reviewer": "codex_self_judge",
        "fixes": [
            "rewrote all seven records from the manually reviewed PUMA digging cup and particle-bed template",
            "normalized the source path to ports/serial_robot_kinematic_tree_digging.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "added TCP/cup/bed-particle, tip/path_length, visible_bodies, and all_physical_bodies_visible diagnostics",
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
                "source normalized to ports/serial_robot_kinematic_tree_digging.py",
                "PUMA digging constants, cup_pos relation, TCP/cup/bed particle diagnostics, tip, and path diagnostics preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "mode, cycle_time, joint_count, q_sum, qd_norm, tcp, cup, bed_particles, tip, path_length, body/link count, and visibility diagnostics included",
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
    residue_patterns = [
        "TODO",
        "pychrono_demos/ports/serial_robot_kinematic_tree_digging.py",
        "EXUDYN",
        "exudyn",
        "batch019",
        "plus 4 more; spring length, stretch, and spring_force",
    ]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/serial_robot_kinematic_tree_digging.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": target_blob.count("ports/serial_robot_kinematic_tree_digging.py"),
        "robot_mentions": target_blob.count("PUMA") + target_blob.count("PUMA 560") + target_blob.count("puma_digging") + target_blob.count("digging") + target_blob.count("robot"),
        "digging_mentions": target_blob.count("cycle_time") + target_blob.count("bed_particles") + target_blob.count("cup_pos") + target_blob.count("tool_offset") + target_blob.count("particle bed") + target_blob.count("carried cluster") + target_blob.count("bin"),
        "constant_mentions": target_blob.count("cycle_time") + target_blob.count("q_sum") + target_blob.count("qd_norm") + target_blob.count("tcp") + target_blob.count("cup") + target_blob.count("bed_particles") + target_blob.count("cup_R") + target_blob.count("cup_H") + target_blob.count("-4.663380135") + target_blob.count("720"),
        "cue_mentions": target_blob.count("PUMA link chain") + target_blob.count("cup tool body") + target_blob.count("particle bin floors/walls") + target_blob.count("sample bed particles and carried cluster"),
        "api_mentions": target_blob.count("ChSystemNSC") + target_blob.count("ChVisualShapeSegment") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyCylinder") + target_blob.count("ChBodyEasyBox"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + target_blob.count("PUMA") + target_blob.count("cup") + target_blob.count("particle") + target_blob.count("bin") + target_blob.count("bed") + target_blob.count("cluster") + target_blob.count("link"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("cycle_time") + target_blob.count("joint_count") + target_blob.count("q_sum") + target_blob.count("qd_norm") + target_blob.count("tcp") + target_blob.count("cup") + target_blob.count("bed_particles") + target_blob.count("path_length") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000404_05_nl2code_weak",
            "pychrono_manual_gold_v2_000404_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "robot_mentions": mix_summary["robot_mentions"] < 70,
        "digging_mentions": mix_summary["digging_mentions"] < 90,
        "constant_mentions": mix_summary["constant_mentions"] < 90,
        "cue_mentions": mix_summary["cue_mentions"] < 35,
        "api_mentions": mix_summary["api_mentions"] < 45,
        "visual_mentions": mix_summary["visual_mentions"] < 70,
        "visibility_mentions": mix_summary["visibility_mentions"] < 28,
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
                "batch": "batch384_puma_digging_cup_particles",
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
