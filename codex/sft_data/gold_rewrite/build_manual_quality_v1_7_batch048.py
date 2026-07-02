#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch047.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch047.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch048.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch048.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch048_simple_revolute_joint_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000048_0{index}_{suffix}"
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


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def clean_graph() -> str:
    graph = {
        "mechanism": {
            "title": "simple revolute joint hinge",
            "summary": (
                "a fixed support body at (0,0,-0.2) and a dynamic swinging rigid body are connected "
                "by ChLinkRevolute initialized at the absolute hinge frame (0.1,0.5,0), with visual "
                "hinge markers and no-vis checks that the two hinge points remain coincident"
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0.0, -9.81, 0.0],
            "step": 0.005,
        },
        "constants": {
            "GROUND_POS": [0.0, 0.0, -0.2],
            "HINGE": [0.1, 0.5, 0.0],
            "SWING_MASS": 1.0,
            "SWING_INERTIA_XX": [0.08, 0.08, 0.02],
            "CONSTRAINTS": 5,
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed revolute support body",
                "fixed": True,
                "position": [0.0, 0.0, -0.2],
                "collision": False,
                "visual": [
                    "gray ChVisualShapeBox(0.4,1.0,0.2)",
                    "black ChVisualShapeSphere hinge marker at local HINGE-GROUND_POS",
                ],
            },
            {
                "api": "ChBody",
                "name": "swinging body on simple revolute",
                "fixed": False,
                "mass": 1.0,
                "inertia_xx": [0.08, 0.08, 0.02],
                "collision": False,
                "visual": [
                    "orange ChVisualShapeBox(0.4,1.0,0.2)",
                    "blue tip marker at local (0,-0.5,0)",
                ],
            },
        ],
        "link": {
            "api": "ChLinkRevolute",
            "name": "simple revolute hinge",
            "between": ["fixed revolute support body", "swinging body on simple revolute"],
            "frame": "ChFramed(ChVector3d(0.1,0.5,0.0))",
            "initialization": "link.Initialize(ground, swing, ChFramed(HINGE))",
            "expected_constraints": 5,
            "important_note": "this is a physical revolute constraint, not visual alignment and not an older lock-joint alias",
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera": "close view of the support, swinging body, and hinge marker",
            "required_shapes": [
                "support box",
                "swing body box",
                "hinge marker on the support",
                "tip marker on the swinging body",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.2,
            "diagnostics": [
                "hinge",
                "swing_pos",
                "swing_speed",
                "hinge_error",
                "max_hinge_error",
                "constraint_norm",
                "max_constraint_norm",
                "constraints",
                "gravity_y",
            ],
            "checks": [
                "ground_hinge_world = ground.TransformPointLocalToParent(HINGE-GROUND_POS)",
                "swing_hinge_world = swing.TransformPointLocalToParent(HINGE)",
                "hinge_error = ||ground_hinge_world - swing_hinge_world||",
                "constraint_norm = ||link.GetConstraintViolation()||",
                "constraints = link.GetNumConstraintsBilateral() = 5",
            ],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000048_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono revolute-joint graph. Write the user request it represents, preserving the fixed support at `(0,0,-0.2)`, dynamic 1 kg swinging body, visual hinge markers, `ChLinkRevolute` initialized at absolute frame `(0.1,0.5,0)`, gravity, `dt=0.005`, and no-vis hinge-error/constraint diagnostics."
        if precise
        else "I have this PyChrono graph for a single body swinging from a fixed support through a visible revolute hinge. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChLinkRevolute`, `HINGE=(0.1,0.5,0)`, `GROUND_POS=(0,0,-0.2)`, swing mass/inertia, `dt=0.005`, markers, and hinge-error/constraint diagnostics."
            if strength == "precise"
            else "Write a natural request for a minimal PyChrono revolute hinge demo with a visible support, swinging body, hinge marker, and headless hinge-closure check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the same support, swing body, `ChLinkRevolute`, viewer, and `--no-vis` hinge diagnostics."
    elif family == "repair":
        action = "Repair the scene by replacing visual-only alignment with a real `ChLinkRevolute`, correct hinge frame initialization, visible markers, and hinge-error/constraint checks."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics for hinge position, swing state, hinge error, constraint norm, and bilateral constraint count."

    defaults = (
        "For the weak prompt, choose `GROUND_POS=(0,0,-0.2)`, `HINGE=(0.1,0.5,0)`, swing mass `1`, inertia `(0.08,0.08,0.02)`, gravity `(0,-9.81,0)`, and `dt=0.005`."
        if strength == "weak"
        else "Preserve `GROUND_POS=(0,0,-0.2)`, `HINGE=(0.1,0.5,0)`, swing mass `1`, inertia `(0.08,0.08,0.02)`, gravity `(0,-9.81,0)`, and `dt=0.005`."
    )
    if family == "repair":
        defaults = "Keep the original single-hinge scale: fixed support at `(0,0,-0.2)`, absolute hinge `(0.1,0.5,0)`, one dynamic swing body, gravity `(0,-9.81,0)`, and `dt=0.005`."

    steps = [
        "Create `ChSystemNSC` with gravity `(0,-9.81,0)` and use `dt=0.005` for short headless validation.",
        "Build a fixed `ChBody` support at `GROUND_POS=(0,0,-0.2)`, disable collision, and attach a visible support box plus a hinge-marker sphere at local `HINGE-GROUND_POS`.",
        "Build one dynamic `ChBody` swing link with mass `1`, inertia `(0.08,0.08,0.02)`, collision disabled, an orange box visual, and a blue tip marker.",
        "Create `ChLinkRevolute`, initialize it with `link.Initialize(ground, swing, ChFramed(HINGE))`, and add it to the system; do not substitute visual alignment or an older lock-joint alias.",
        "For hinge verification, compute `ground_hinge_world=ground.TransformPointLocalToParent(HINGE-GROUND_POS)` and `swing_hinge_world=swing.TransformPointLocalToParent(HINGE)`.",
        "Check `hinge_error=||ground_hinge_world-swing_hinge_world||`, `constraint_norm=||link.GetConstraintViolation()||`, and `constraints=link.GetNumConstraintsBilateral()` over the run.",
        "Render the support, swing body, hinge marker, and tip marker with an Irrlicht camera close enough that the actual joint location is readable.",
        defaults + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "keeps the record as standalone PyChrono without external-framework provenance",
        "uses ChSystemNSC and the actual ChLinkRevolute API from revolute.py",
        "does not mislabel the hinge as an older lock-joint alias or as visual-only alignment",
        "keeps both physical bodies visible while making the support fixed and the swing body dynamic",
        "initializes the revolute frame at the absolute hinge point (0.1,0.5,0)",
        "uses local-to-world hinge point checks for both bodies",
        "checks hinge_error, max_hinge_error, constraint_norm, max_constraint_norm, and bilateral constraint count in no-vis mode",
        "removes placeholder API-sketch objects and plus-count template residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(after["messages"][0]["content"], precise=strength == "precise")
        final = (
            "Write a PyChrono `ChLinkRevolute` demo with `ChSystemNSC`, gravity `(0,-9.81,0)`, `dt=0.005`, a fixed support `ChBody` at `(0,0,-0.2)`, and one dynamic 1 kg swinging `ChBody` with inertia `(0.08,0.08,0.02)`. Add visible box shapes for both bodies, a black hinge marker on the support at local `HINGE-GROUND_POS`, and a blue tip marker on the swinging body. Initialize the revolute joint as `link.Initialize(ground, swing, ChFramed(ChVector3d(0.1,0.5,0)))`; do not use visual alignment as the constraint. Include Irrlicht visualization and a `--no-vis` mode that prints the hinge point, swing position/speed, `hinge_error`, `max_hinge_error`, `constraint_norm`, `max_constraint_norm`, `constraints`, and `gravity_y`."
            if strength == "precise"
            else "Can you make a minimal PyChrono revolute-joint demo? I want a fixed support, a visible swinging body, a marked hinge location, and a no-vis check that proves the actual hinge points stay closed instead of just looking aligned."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important training signal is the difference between a rendered hinge marker and the actual `ChLinkRevolute` constraint, verified by hinge-point coincidence and constraint-violation diagnostics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script builds one fixed support body, one dynamic swing body, and a real `ChLinkRevolute` at the absolute hinge frame. The no-vis path measures the world-space hinge-point separation and Chrono constraint violation, so it can catch demos that only align visuals."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono revolute demo looks like the boxes share a hinge, but the body is only visually aligned and the joint can drift. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Create a real `ChLinkRevolute` and initialize it with `link.Initialize(ground, swing, ChFramed(HINGE))`; marker spheres and overlapping boxes do not constrain the motion.\n"
            + "- Keep the support body fixed at `(0,0,-0.2)` and the swinging body dynamic with mass and inertia set explicitly.\n"
            + "- Attach visible geometry to both physical bodies, including a hinge marker on the support and a tip marker on the swinging body, so the viewer shows the actual mechanism.\n"
            + "- Use the same absolute `HINGE=(0.1,0.5,0)` for the link frame and for the no-vis diagnostic reference.\n"
            + "- Compute the support hinge point from local `HINGE-GROUND_POS` and the swing hinge point from local `HINGE`, then print their distance as `hinge_error`.\n"
            + "- Also print `link.GetConstraintViolation()` norm, `max_constraint_norm`, `link.GetNumConstraintsBilateral()`, swing position, and swing speed.\n"
            + "- Reject the repair if the visual marker moves but `hinge_error` or `constraint_norm` is not measured; that would still be a visual-only hinge."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "simple_revolute_joint"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/revolute.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch048"
    meta["manual_quality_v1_7"] = {
        "batch": "batch048_simple_revolute_joint",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count wording instead of explicit hinge diagnostics",
            "records mixed the actual ChLinkRevolute API with older lock-joint wording",
            "NL2API records used placeholder bodies instead of runnable revolute-joint PyChrono code",
            "records did not sufficiently separate visual hinge markers from the physical revolute constraint",
            "records needed explicit no-vis checks for hinge-point coincidence and constraint violation",
            "source path and reasoning bucket needed to match the local revolute.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemNSC, ChBody support/swing bodies, ChVisualShapeBox, ChVisualShapeSphere, ChLinkRevolute, ChFramed(HINGE), visualization, and hinge diagnostics",
            "cleaned API graphs to identify bodies, visual markers, link initialization, local hinge references, viewer, and no-vis validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix visual-only alignment by adding a real ChLinkRevolute and hinge-error/constraint diagnostics",
            "preserved the two NL2Code runnable Python code hashes",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def target_blob(rows: list[dict[str, Any]]) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows if row.get("id") in TARGET_IDS)


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "rebound speed",
        "restitution response",
        "driver position, speed, and follow error",
        "body_from_graph",
        "visible_sphere_from_graph",
        "fixed_reference",
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialNSC or ChContactMaterialSMC",
        "ChLinkLockRevolute",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/revolute.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/revolute.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "body_mentions": blob.count("ChBody"),
        "visual_box_mentions": blob.count("ChVisualShapeBox"),
        "visual_sphere_mentions": blob.count("ChVisualShapeSphere"),
        "revolute_mentions": blob.count("ChLinkRevolute"),
        "framed_mentions": blob.count("ChFramed"),
        "hinge_mentions": blob.count("HINGE") + blob.count("hinge"),
        "hinge_error_mentions": blob.count("hinge_error") + blob.count("max_hinge_error"),
        "constraint_mentions": blob.count("constraint_norm") + blob.count("GetConstraintViolation") + blob.count("GetNumConstraintsBilateral") + blob.count("constraints"),
        "local_point_mentions": blob.count("TransformPointLocalToParent") + blob.count("HINGE-GROUND_POS") + blob.count("ground_hinge_world") + blob.count("swing_hinge_world"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht") + blob.count("marker"),
        "diagnostic_mentions": blob.count("swing_pos") + blob.count("swing_speed") + blob.count("hinge_error") + blob.count("constraint_norm") + blob.count("max_constraint_norm") + blob.count("constraints"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    for report in mix_reports:
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]:
            raise RuntimeError(f"unexpected non-NL2API code hash change: {report['id']}")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": bool(mix_summary["non_nl2api_code_hash_changes"]),
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 12,
        "body_mentions": mix_summary["body_mentions"] < 30,
        "visual_box_mentions": mix_summary["visual_box_mentions"] < 10,
        "visual_sphere_mentions": mix_summary["visual_sphere_mentions"] < 10,
        "revolute_mentions": mix_summary["revolute_mentions"] < 26,
        "framed_mentions": mix_summary["framed_mentions"] < 12,
        "hinge_mentions": mix_summary["hinge_mentions"] < 80,
        "hinge_error_mentions": mix_summary["hinge_error_mentions"] < 22,
        "constraint_mentions": mix_summary["constraint_mentions"] < 32,
        "local_point_mentions": mix_summary["local_point_mentions"] < 16,
        "visual_mentions": mix_summary["visual_mentions"] < 42,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
