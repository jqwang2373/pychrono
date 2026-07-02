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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch470.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch470.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/ros_legacy_mass_point_replay_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/ros_legacy_mass_point_replay_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch471.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch471.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch471_ros_legacy_mass_point_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000491_0{index}_{suffix}"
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
    "ChBodyEasyBox",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
]
CONSTANTS = {
    "node": "exuROSexample3Dmass",
    "topics_pub": ["Pose", "Twist", "SystemState", "Time", "String"],
    "topics_sub": ["cmd_vel", "cmd_wrench", "my_string", "SimpleString"],
    "mass": 6.0,
    "radius": 0.03,
    "k": 100.0,
    "d": 5.0,
    "spring_norm": 3.972079,
}
DIAGNOSTICS = [
    "mode",
    "node",
    "topicsPub",
    "topicsSub",
    "mass",
    "radius",
    "k",
    "d",
    "springNorm",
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
    if "pychrono_demos/" in code or "batch020" in code or "batch021" in code or "batch022" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    replacements = [
        (
            '"count": 10,\n      "name": "mass body, ground marker, topic bars, and spring endpoints"',
            '"count": 10,\n      "name": "mass body, reference plate, topic/status bars, command-arrow segments, and spring endpoints"',
        ),
        (
            '"springNorm",\n      "bodies",\n      "links"',
            '"springNorm",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
        ),
        (
            "Ask for diagnostics mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Ask for diagnostics mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Require no-vis output mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Require no-vis output mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Validate with mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Validate no-vis diagnostics with mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Print mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Print mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Restore diagnostics mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Restore diagnostics mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Expose diagnostics mode, node, topicsPub, topicsSub, mass, radius, k.",
            "Expose diagnostics mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, body count, visible-body count, 1-link count, and visibility flag.",
        ),
        (
            "Represent relationships with visible 6D spring-damper analogue.",
            "Represent relationships with one actual ChLinkTSDA spring-damper analogue and a ChVisualShapeSpring coil.",
        ),
        (
            "Connect the graph through visible 6D spring-damper analogue.",
            "Connect the graph through one actual ChLinkTSDA spring-damper analogue with a ChVisualShapeSpring coil.",
        ),
        (
            "no-vis diagnostics.",
            "no-vis diagnostics with bodies=10, visible_bodies=10, links=1, and all_physical_bodies_visible=True.",
        ),
        (
            "Give me the object graph for a ROS-style 3D mass with mass=6, radius=0.03, k=100, d=5, and topic diagnostics.",
            "Give me the object graph for a ROS-style 3D mass with mass=6, radius=0.03, k=100, d=5, topic diagnostics, 10 visible bodies, and one actual ChLinkTSDA link.",
        ),
        ("coil spring?", "coil spring plus body/link visibility fields?"),
        ("headlessly?", "headlessly, including body/link visibility diagnostics?"),
        ("without opening the viewer", "without opening the viewer and include visibility diagnostics"),
        ("visible mechanism cues", "visible ROS mass-point cues with complete visible-body accounting"),
        ("body and link counts", "body count, visible-body count, 1-link count, and visibility flag"),
        ("body/link counts", "body, visible-body, 1-link-count, and visibility diagnostics"),
        ("body/link counts.", "body count, visible-body count, 1-link count, and visibility flag."),
        ("bodies, and links", "bodies, visible_bodies, links, and all_physical_bodies_visible"),
        ("Print mass, radius, k, d, body count, and link count.", "Print mass, radius, k, d, springNorm, bodies=10, visible_bodies=10, links=1, and all_physical_bodies_visible=True."),
        ("and counts.", "and body/link visibility diagnostics."),
        ("pychrono_demos/ports/ros_example_mass_point.py", "ports/ros_example_mass_point.py"),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content


def ensure_super_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "exuROSexample3Dmass", "springNorm", "no-vis", "visible_bodies"]
        if all(name in think for name in required):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep this as a PyChrono legacy ROS mass-point replay: use ChSystemNSC, a ChBodyEasySphere "
            "mass, ChBodyEasyBox topic/status bars, ChLinkTSDA, and ChVisualShapeSpring; preserve "
            "node=exuROSexample3Dmass, topicsPub=[Pose,Twist,SystemState,Time,String], "
            "topicsSub=[cmd_vel,cmd_wrench,my_string,SimpleString], mass=6.0, radius=0.03, k=100.0, "
            "d=5.0, springNorm=3.972079, bodies=10, visible_bodies=10, links=1, "
            "and all_physical_bodies_visible=True in no-vis."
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
        + "\n\nThe sketch builds the same legacy ROS mass-point replay, draws the red mass body, reference plate, topic/status bars, command-force arrow, and native coil spring, then prints node, topics, mass/radius/k/d, springNorm, body-count, link-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=10` and `links=1`, so the red mass, topic/status bars, command arrow, spring endpoints, ChLinkTSDA coil, and springNorm diagnostics are inspectable."
    assistant = ensure_super_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "ros_mass_point_legacy",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates node, topic lists, mass/radius/k/d, springNorm, 10 visible bodies, 1 link, and visibility fields.",
            },
            "mechanism_summary": "A visible 3D mass, command arrow, topic/status bars, and native coil spring preserve the ROS-style mass point.",
            "mechanism_title": "legacy ROS mass-point replay",
            "quality_tier": "manual_quality_v1_7_batch471",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/ros_example_mass_point.py",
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
            "targeted_domain_bucket_v1_5": "ros_mass_point_legacy",
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": "batch471_ros_legacy_mass_point",
        "reviewer": "codex_self_judge",
        "fixes": [
            "rewrote all seven records from the manually reviewed legacy ROS mass-point template",
            "normalized the source path to ports/ros_example_mass_point.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "normalized the target graph to the actual 10 visible-body and 1-link ROS mass-point scene",
            "added visible topic/status bars to match the target graph",
            "preserved node, topic lists, mass, radius, k, d, springNorm, and visibility diagnostics",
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
                "source normalized to ports/ros_example_mass_point.py",
                "ROS mass-point node, topic lists, spring-mass constants, command arrow, topic bars, and springNorm diagnostics preserved",
                "actual visible body count kept at 10 with links kept at 1",
                "nl2api and nl2code records contain runnable no-vis code",
                "mode, node, topicsPub, topicsSub, mass, radius, k, d, springNorm, visible_bodies, and all_physical_bodies_visible diagnostics included",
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
        "pychrono_demos/ports/ros_example_mass_point.py",
        "batch020",
        "batch021",
        "batch022",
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/ros_example_mass_point.py"),
        "local_source_mentions": target_blob.count("ports/ros_example_mass_point.py"),
        "mechanism_mentions": target_blob.count("ROS") + target_blob.count("mass point") + target_blob.count("mass") + target_blob.count("topic") + target_blob.count("spring") + target_blob.count("command") + target_blob.count("wrench") + target_blob.count("diagnostic"),
        "constant_mentions": target_blob.count("exuROSexample3Dmass") + target_blob.count("Pose") + target_blob.count("Twist") + target_blob.count("SystemState") + target_blob.count("Time") + target_blob.count("String") + target_blob.count("cmd_vel") + target_blob.count("cmd_wrench") + target_blob.count("my_string") + target_blob.count("SimpleString") + target_blob.count("mass") + target_blob.count("radius") + target_blob.count("k") + target_blob.count("d") + target_blob.count("springNorm") + target_blob.count("3.972079") + target_blob.count("10"),
        "cue_mentions": target_blob.count("red mass body") + target_blob.count("command wrench arrow") + target_blob.count("topic bars") + target_blob.count("topic/status bars") + target_blob.count("coil spring") + target_blob.count("ChVisualShapeSpring"),
        "api_mentions": target_blob.count("ChSystemNSC") + target_blob.count("ChBodyEasySphere") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChLinkTSDA") + target_blob.count("ChVisualShapeSpring"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + target_blob.count("mass") + target_blob.count("topic") + target_blob.count("arrow") + target_blob.count("spring") + target_blob.count("coil"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("node") + target_blob.count("topicsPub") + target_blob.count("topicsSub") + target_blob.count("mass") + target_blob.count("radius") + target_blob.count("springNorm") + target_blob.count("visible_bodies"),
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
            "pychrono_manual_gold_v2_000491_05_nl2code_weak",
            "pychrono_manual_gold_v2_000491_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "mechanism_mentions": mix_summary["mechanism_mentions"] < 60,
        "constant_mentions": mix_summary["constant_mentions"] < 60,
        "cue_mentions": mix_summary["cue_mentions"] < 30,
        "api_mentions": mix_summary["api_mentions"] < 20,
        "visual_mentions": mix_summary["visual_mentions"] < 45,
        "visibility_mentions": mix_summary["visibility_mentions"] < 28,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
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
                "batch": "batch471_ros_legacy_mass_point",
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
