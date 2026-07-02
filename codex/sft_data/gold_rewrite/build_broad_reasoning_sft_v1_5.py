#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
from collections import Counter
from pathlib import Path
from typing import Any

import build_broad_reasoning_sft_v1_4 as base


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_4/pychrono_sft_final_quality_reasoning_v1_4.jsonl"
ORIGINAL_SOURCE = ROOT / "codex/sft_data/pychrono_sft_final_quality.jsonl"
OUT_DIR = ROOT / "codex/sft_data/reasoning_upgrade_v1_5"
OUT_JSONL = OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_5.jsonl"
SUMMARY = OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_5_summary.json"


def metadata_text(meta: dict[str, Any]) -> str:
    values: list[str] = []
    for key in ["domain", "mechanism_title", "mechanism_summary", "source_group"]:
        values.append(str(meta.get(key, "")))
    values.extend(str(tag) for tag in meta.get("api_tags", []))
    values.extend(str(diag) for diag in meta.get("diagnostics", []))
    return " ".join(values).lower()


def has_any(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def high_value_bucket(meta: dict[str, Any]) -> str:
    text = metadata_text(meta)
    tags = [str(tag).lower() for tag in meta.get("api_tags", [])]

    if has_any(text, ["sensor", "camera", "lidar", "imu", "gps"]) or any(tag.startswith("sensor.") for tag in tags):
        return "sensor"
    if has_any(text, ["fea", "ancf", "ale", "cable", "beam", "shell", "mesh", "node", "element"]) or any(
        tag.startswith("fea.") or tag == "chmesh" for tag in tags
    ):
        return "fea_ancf_ale"
    if has_any(text, ["robot", "turtlebot", "robosimian", "viper", "curiosity", "rover", "ur5", "puma", "spot"]):
        return "robotics"
    if has_any(text, ["vehicle", "hmmwv", "sedan", "bus", "chassis", "tire", "powertrain", "driver", "terrain"]):
        return "vehicle"
    if has_any(
        text,
        [
            "imposed_motion",
            "imposed motion",
            "chlinkmotionimposed",
            "chfunctionposition",
            "chfunctionrotation",
            "setpoint",
            "bspline",
        ],
    ):
        return "motion_functions"
    if has_any(text, ["contact", "collision", "friction", "restitution", "rolling", "bounce"]) or any(
        "contactmaterial" in tag for tag in tags
    ):
        return "contact"
    return "other"


def answer_step(family: str, checks: str) -> str:
    if family == "api2nl":
        return (
            "Write the final natural-language request in a human voice, asking for the same PyChrono mechanism, "
            f"readable visualization, and headless diagnostics such as {checks}."
        )
    if family == "nl2api":
        return (
            "Return a concise object graph with bodies, links/modules, visualization assets, and a verification node "
            f"for {checks}; include code snippets only where they clarify API use."
        )
    if family == "repair":
        return (
            "Repair the record without changing the mechanism: preserve runnable code when present, restore visuals, "
            f"and verify the fix with {checks}."
        )
    return (
        "Return complete runnable code with `argparse`, shared viewer/headless model setup, `--no-vis`, "
        f"and printed diagnostics for {checks}."
    )


def targeted_steps(record: dict[str, Any]) -> list[str]:
    meta = record.get("metadata", {})
    family = str(meta.get("task_family", "unknown"))
    strength = str(meta.get("prompt_strength", "mixed"))
    domain = str(meta.get("domain", "PyChrono")).replace("_", " ")
    title = base.clean_sentence(meta.get("mechanism_title") or domain)
    summary = base.clean_sentence(meta.get("mechanism_summary") or f"a {domain} PyChrono simulation")
    constants = base.compact_constants(meta.get("constants", {}))
    profile_text = " ".join(
        [
            title,
            summary,
            domain,
            base.compact_list(meta.get("diagnostics", []), ""),
            " ".join(str(tag) for tag in meta.get("api_tags", [])),
        ]
    )
    apis, relation, checks, visual = base.api_profile(meta, profile_text)
    bucket = high_value_bucket(meta)
    parameter_phrase = (
        f"Preserve the precise parameters: {constants}."
        if strength == "precise"
        else f"Make stable weak-prompt defaults explicit: {constants}."
        if strength == "weak"
        else f"Keep parameters aligned with the mixed task context: {constants}."
    )

    if bucket == "fea_ancf_ale":
        return [
            f"Treat the task as {title}: {summary}; this is a deformable PyChrono model, not rigid-body decoration.",
            f"Use {apis}; create the mesh, nodes/elements, constraints, loads, and companion rigid bodies that the graph requires.",
            f"Keep the structural check explicit: {relation}; score it through {checks}.",
            parameter_phrase,
            f"Visualize deformation with {visual}, plus fixed supports, load-direction cues, and a camera that shows the mesh shape.",
            answer_step(family, checks),
        ]
    if bucket == "contact":
        return [
            f"Treat the task as {title}: {summary}; identify each colliding body, material, and fixed boundary.",
            f"Build the Chrono contact model with {apis}, real collision shapes, and system settings that match NSC/SMC behavior.",
            f"Use the contact physics check {relation}; evaluate it with {checks} rather than only watching motion.",
            parameter_phrase,
            f"Render contact clearly with {visual}, including ground/obstacle scale and color-separated colliders.",
            answer_step(family, checks),
        ]
    if bucket == "vehicle":
        return [
            f"Treat the task as {title}: {summary}; separate chassis, tires, terrain, powertrain/driver, and path-following intent.",
            f"Use {apis}; keep the vehicle subsystem choices explicit instead of replacing them with hand-driven rigid bodies.",
            f"Check the vehicle dynamics relation {relation}; report {checks} for no-viewer scoring.",
            parameter_phrase,
            f"Visualize the run with {visual}, including the driven path or terrain reference when it exists.",
            answer_step(family, checks),
        ]
    if bucket == "robotics":
        return [
            f"Treat the task as {title}: {summary}; identify the robot body, wheels/links, actuators, terrain, and command source.",
            f"Use {apis}; model joints, motors, steering, and body visuals as physical Chrono entities.",
            f"Check the control/physics relation {relation}; validate it with {checks}.",
            parameter_phrase,
            f"Render robot state with {visual}, visible joint or steering axes, and a ground/path reference.",
            answer_step(family, checks),
        ]
    if bucket == "sensor":
        return [
            f"Treat the task as {title}: {summary}; identify the sensor rig, target bodies, timing, and output stream.",
            f"Use {apis}; attach sensors to physical bodies and keep filters/frame production tied to simulation time.",
            f"Check the measurement relation {relation}; validate it with {checks}.",
            parameter_phrase,
            f"Visualize the sensing setup with {visual}, frustum/path cues, and readable target geometry.",
            answer_step(family, checks),
        ]
    if bucket == "motion_functions":
        return [
            f"Treat the task as {title}: {summary}; identify each driven body and the position/rotation law it should follow.",
            f"Use {apis}; attach one `ChLinkMotionImposed` per driven body so the API function family remains explicit.",
            f"Check the imposed-kinematics relation {relation}; validate it with {checks}.",
            parameter_phrase,
            "Visualize colored driven boxes, the fixed reference floor, spline/path traces, setpoint orbit cues, and rotation-axis markers.",
            answer_step(family, checks),
        ]
    return base.build_steps(record, "")


def replace_think(record: dict[str, Any]) -> dict[str, Any]:
    upgraded = json.loads(json.dumps(record, ensure_ascii=False))
    meta = upgraded.setdefault("metadata", {})
    bucket = high_value_bucket(meta)
    replaced = False

    if bucket != "other":
        for msg in upgraded.get("messages", []):
            if msg.get("role") != "assistant":
                continue
            content = msg.get("content", "")
            matches = base.THINK_RE.findall(content)
            if len(matches) != 1:
                raise RuntimeError(f"{record.get('id')} expected one think block, found {len(matches)}")
            steps = targeted_steps(upgraded)
            think = "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"
            if not base.reasoning_ok(think):
                raise RuntimeError(f"{record.get('id')} generated weak v1.5 reasoning: {think}")
            msg["content"] = base.THINK_RE.sub(think, content, count=1)
            replaced = True

    meta["quality_tier"] = "manual_gold_v2_reasoning_v1_5"
    reasoning_sft = meta.setdefault("reasoning_sft", {})
    reasoning_sft.update(
        {
            "think_style": "compact_simulation_construction_reasoning",
            "requires_api_choice": True,
            "requires_physics_relation": True,
            "requires_visualization_reasoning": True,
            "requires_headless_verification": True,
            "targeted_domain_bucket_v1_5": bucket,
            "targeted_rewrite_v1_5": replaced,
        }
    )

    text = json.dumps(upgraded, ensure_ascii=False, sort_keys=True).lower()
    if base.PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record.get('id')}")
    return upgraded


def assistant_contents(record: dict[str, Any]) -> list[str]:
    return [msg.get("content", "") for msg in record.get("messages", []) if msg.get("role") == "assistant"]


def summarize(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in after)
    strengths = Counter(row.get("metadata", {}).get("prompt_strength") for row in after)
    domains = Counter(row.get("metadata", {}).get("domain") for row in after)
    buckets = Counter(row.get("metadata", {}).get("reasoning_sft", {}).get("targeted_domain_bucket_v1_5") for row in after)
    targeted_by_family = Counter(
        row.get("metadata", {}).get("task_family")
        for row in after
        if row.get("metadata", {}).get("reasoning_sft", {}).get("targeted_rewrite_v1_5")
    )
    before_hashes = [hash_value for row in before for hash_value in base.code_hashes(row)]
    after_hashes = [hash_value for row in after for hash_value in base.code_hashes(row)]
    original_hashes = [hash_value for row in base.load_jsonl(ORIGINAL_SOURCE) for hash_value in base.code_hashes(row)]
    think_blocks = []
    reasoning_ok_count = 0
    for row in after:
        for content in assistant_contents(row):
            matches = base.THINK_RE.findall(content)
            think_blocks.extend(matches)
            if len(matches) == 1 and base.reasoning_ok(matches[0]):
                reasoning_ok_count += 1
    users = [msg.get("content", "") for row in after for msg in row.get("messages", []) if msg.get("role") == "user"]
    assistants = [content for row in after for content in assistant_contents(row)]
    return {
        "input": str(SOURCE.relative_to(ROOT)),
        "output": str(OUT_JSONL.relative_to(ROOT)),
        "input_records": len(before),
        "output_records": len(after),
        "families": dict(families),
        "strengths": dict(strengths),
        "domains": len(domains),
        "assistant_turns": len(assistants),
        "reasoning_ok": reasoning_ok_count,
        "think_blocks": len(think_blocks),
        "avg_think_chars": round(sum(len(think) for think in think_blocks) / len(think_blocks), 1),
        "bucket_counts": dict(buckets),
        "targeted_records": sum(1 for row in after if row.get("metadata", {}).get("reasoning_sft", {}).get("targeted_rewrite_v1_5")),
        "targeted_by_family": dict(targeted_by_family),
        "code_blocks_before": len(before_hashes),
        "code_blocks_after": len(after_hashes),
        "python_code_hashes_preserved_from_v1_4": before_hashes == after_hashes,
        "python_code_hashes_preserved_from_original": original_hashes == after_hashes,
        "unique_code_blocks_after": len(set(after_hashes)),
        "unique_think_blocks_after": len(set(hashlib.sha1(think.encode("utf-8")).hexdigest() for think in think_blocks)),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistant_messages": len(assistants) - len(set(assistants)),
    }


def main() -> int:
    before = base.load_jsonl(SOURCE)
    after = [replace_think(row) for row in before]
    base.write_jsonl(OUT_JSONL, after)
    summary = summarize(before, after)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["reasoning_ok"] != summary["assistant_turns"]:
        raise RuntimeError("not all assistant turns pass reasoning check")
    if not summary["python_code_hashes_preserved_from_v1_4"]:
        raise RuntimeError("Python code changed during v1.5 reasoning upgrade")
    if not summary["python_code_hashes_preserved_from_original"]:
        raise RuntimeError("Python code no longer matches original broad dataset")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
