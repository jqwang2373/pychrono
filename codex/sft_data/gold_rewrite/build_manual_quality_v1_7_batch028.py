#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch027.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch027.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch028.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch028.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch028_planar_constraint_tsda_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000028_0{index}_{suffix}"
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


def clean_graph(raw: str) -> str:
    graph = json.loads(raw)
    graph["mechanism"] = {
        "title": "planar-constrained body with TSDA spring",
        "summary": (
            "an orange box is constrained to the xy plane by `ChLinkLockPlanar`, while a real `ChLinkTSDA` spring-damper "
            "pulls it from an elevated anchor on the fixed plate."
        ),
    }
    graph["system"] = {"api": "ChSystemNSC", "gravity": [0, 0, 0]}
    graph["constants"] = {
        "GROUND_ANCHOR": [0, 0, 2],
        "INITIAL_BODY_POS": [-1.25, -0.75, 0.1],
        "INITIAL_OMEGA": [0.1, 0.1, 0.1],
        "REST_LENGTH": 1.9,
        "SPRING_K": 100.0,
        "SPRING_C": 5.0,
        "STEP": 0.005,
    }
    graph["bodies"] = [
        {
            "api": "ChBodyEasyBox",
            "name": "ground_plate",
            "fixed": True,
            "size": [3.0, 2.0, 0.1],
            "visual": "gray xy guide plate plus black elevated anchor marker",
        },
        {
            "api": "ChBodyEasyBox",
            "name": "sliding_body",
            "size": [0.5, 0.5, 0.5],
            "initial_position": [-1.25, -0.75, 0.1],
            "initial_omega": [0.1, 0.1, 0.1],
            "visual": "orange box constrained to the plane",
        },
    ]
    graph["links"] = [
        {
            "api": "ChLinkLockPlanar",
            "name": "xy_plane_constraint",
            "between": ["ground_plate", "sliding_body"],
            "frame": "ChFramed([-1.25,-0.75,0], QUNIT)",
            "plane_normal": "global Z",
            "role": "keeps the body's z offset nearly constant while allowing xy motion and in-plane rotation",
        },
        {
            "api": "ChLinkTSDA",
            "name": "spring_to_anchor",
            "between": ["ground_plate", "sliding_body"],
            "ground_anchor": [0, 0, 2],
            "body_anchor": [0, 0, 0],
            "stiffness": 100.0,
            "damping": 5.0,
            "rest_length": 1.9,
            "visual": "blue `ChVisualShapeSpring` coil attached to the TSDA",
        },
    ]
    graph["validation"] = {
        "diagnostics": ["pos", "xy_speed", "omega", "spring_length", "spring_force", "max_plane_error", "max_spring_force"],
        "equations": [
            "F=-k*(length-L0)-c*length_rate",
            "max_plane_error=max(abs(body.z-initial_z))",
            "max_spring_force=max(abs(spring.GetForce()))",
        ],
    }
    graph["visualization"] = {
        "colors": {"ground": "gray", "body": "orange", "spring": "blue", "anchor": "black"},
        "camera": "oblique view of the xy plate, elevated anchor, orange body, and coil spring",
        "required": "the spring must be a `ChVisualShapeSpring` coil on the real TSDA, not a rod or line-only cue",
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph(match.group(1).strip())


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000028_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a planar constrained body with a real TSDA spring. Write the user request it represents, preserving the constants, planar constraint, coil spring visualization, and no-vis diagnostics."
        if precise
        else "I have this PyChrono graph for a box constrained to a plane and pulled by a spring-damper. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving the 3x2 plate, 0.5 m orange box, initial pose/omega, `ChLinkLockPlanar`, TSDA anchor `(0,0,2)`, `k=100`, `c=5`, `L0=1.9`, `STEP=0.005`, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible planar-body demo with a real TSDA spring and headless spring/plane checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the plate, sliding body, planar joint, real TSDA, coil visual, anchor marker, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair visual-only spring or unconstrained examples by restoring `ChLinkLockPlanar`, real `ChLinkTSDA`, coil visual, and plane/spring diagnostics."
    else:
        action = "Return complete runnable code while preserving the same constrained spring system in viewer and `--no-vis` paths."

    steps = [
        "Use a zero-gravity `ChSystemNSC` with a fixed gray `ChBodyEasyBox` plate sized 3 by 2 and a dynamic orange 0.5 m box.",
        "Initialize the body at `(-1.25,-0.75,0.1)` with local angular velocity `(0.1,0.1,0.1)`.",
        "Add `ChLinkLockPlanar` between plate and body with the plane normal along global Z so the body remains on the xy guide plane.",
        "Add a real `ChLinkTSDA` from the ground anchor `(0,0,2)` to the body center, not just a visual line.",
        "Set the spring law with `k=100`, `c=5`, and `L0=1.9`, i.e. `F=-k*(length-L0)-c*length_rate`.",
        "Attach `ChVisualShapeSpring` to the TSDA and an anchor marker on the plate so the spring is rendered as a coil, not a rod.",
        "Verify `pos`, `xy_speed`, `omega`, `spring_length`, `spring_force`, `max_plane_error`, and `max_spring_force` in `--no-vis`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    user = after["messages"][0]["content"]
    assistant = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(user, precise=strength == "precise")
        final = (
            "Write a PyChrono planar spring demo with zero gravity, a fixed gray `ChBodyEasyBox` guide plate sized `3 x 2 x 0.1`, and a 0.5 m orange box initially at `(-1.25,-0.75,0.1)` with local angular velocity `(0.1,0.1,0.1)`. Add a `ChLinkLockPlanar` constraint with global-Z plane normal, then add a real `ChLinkTSDA` from ground anchor `(0,0,2)` to the body center with `k=100`, `c=5`, and rest length `1.9`. Show the TSDA with a blue `ChVisualShapeSpring` coil and an anchor marker, use `dt=0.005`, and make `--no-vis` print `pos`, `xy_speed`, `omega`, `spring_length`, `spring_force`, `max_plane_error`, and `max_spring_force`."
            if strength == "precise"
            else "Can you make a PyChrono demo where an orange box is constrained to slide on an xy plate while a real spring-damper pulls it from an overhead anchor? I want the spring drawn as a coil and a no-vis report that proves the plane constraint and spring force are active."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_text_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe `ChVisualShapeSpring` should be attached to the same `ChLinkTSDA` that computes force. A separate rod or line can make the picture look right while leaving the physics wrong."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The model uses the planar joint and TSDA as real Chrono constraints/force elements: the body is not hand-projected onto the plane, and the coil visual is attached to the force-producing spring-damper."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A planar sliding-body example draws a spring between the plate and box, but the spring is only a visual line and the box is not actually constrained to the xy plane. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add or restore `ChLinkLockPlanar` between the fixed plate and the orange body using a frame whose normal is global Z.\n"
            + "- Create a real `ChLinkTSDA` from the elevated ground anchor `(0,0,2)` to the body center, then call `SetSpringCoefficient(100)`, `SetDampingCoefficient(5)`, and `SetRestLength(1.9)`.\n"
            + "- Attach `ChVisualShapeSpring(0.05, 80, 15)` to that TSDA; do not replace the spring with a rod, segment, or line-only visual.\n"
            + "- Keep the fixed gray plate, orange body, black anchor marker, and blue coil spring visible.\n"
            + "- In `--no-vis`, print `pos`, `xy_speed`, `omega`, `spring_length`, `spring_force`, `max_plane_error`, and `max_spring_force`; reject the repair if plane error grows or spring force is never reported."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "planar_constraint_spring"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/sliding_body_plannar_constraints/sliding_body_plannar_constraint.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch028"
    meta["manual_quality_v1_7"] = {
        "batch": "batch028_planar_constraint_tsda",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count residue and repeated generic diagnostics",
            "nl2api records used a commented placeholder TSDA sketch instead of the real planar body and spring setup",
            "records did not strongly distinguish the coil visual from the real force-producing `ChLinkTSDA`",
            "repair guidance needed to reject rod or line-only spring visuals and require plane-error diagnostics",
            "reasoning domain bucket was generic instead of planar-constraint-spring specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChLinkLockPlanar`, real `ChLinkTSDA`, spring law, coil visualization, anchor marker, and no-vis diagnostics",
            "cleaned NL2API graphs to identify the plate, sliding body, planar constraint, TSDA constants, visualization, and verification equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require `ChVisualShapeSpring` on the real TSDA and `max_plane_error`/`spring_force` checks",
            "preserved the two NL2Code runnable Python code hashes",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 2 more",
                "plus 1 more",
                "plus 3 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "# spring.Initialize",
                "PARAMETERS.get(\"k\"",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("visible_box_from_graph") + blob.count("tsda_spring_damper_from_graph") + blob.count("fixed_reference"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "planar_mentions": blob.count("ChLinkLockPlanar") + blob.count("planar"),
        "tsda_mentions": blob.count("ChLinkTSDA") + blob.count("TSDA"),
        "spring_visual_mentions": blob.count("ChVisualShapeSpring") + blob.count("coil"),
        "spring_force_mentions": blob.count("spring_force") + blob.count("spring force"),
        "plane_error_mentions": blob.count("max_plane_error") + blob.count("plane error"),
        "anchor_mentions": blob.count("GROUND_ANCHOR") + blob.count("(0,0,2)") + blob.count("(0, 0, 2)") + blob.count("anchor"),
        "rod_line_rejection_mentions": blob.count("rod") + blob.count("line-only"),
        "spring_law_mentions": blob.count("F=-k") + blob.count("length-L0"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "placeholder_sketch_mentions": mix_summary["placeholder_sketch_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "planar_mentions": mix_summary["planar_mentions"] < 40,
        "tsda_mentions": mix_summary["tsda_mentions"] < 35,
        "spring_visual_mentions": mix_summary["spring_visual_mentions"] < 16,
        "spring_force_mentions": mix_summary["spring_force_mentions"] < 20,
        "plane_error_mentions": mix_summary["plane_error_mentions"] < 12,
        "anchor_mentions": mix_summary["anchor_mentions"] < 22,
        "rod_line_rejection_mentions": mix_summary["rod_line_rejection_mentions"] < 8,
        "spring_law_mentions": mix_summary["spring_law_mentions"] < 8,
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
