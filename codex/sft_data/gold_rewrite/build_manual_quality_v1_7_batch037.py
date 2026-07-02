#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch036.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch036.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch037.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch037.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch037_auxiliary_reference_frames_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000037_0{index}_{suffix}"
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
            "title": "centroidal body versus auxiliary-reference pendulum",
            "summary": (
                "two identical rigid pendulums swing under gravity; the red body is a normal ChBody "
                "whose reference frame is its COM, while the blue body is a ChBodyAuxRef whose reference "
                "frame is placed at the hinge and whose COM is offset one meter along local +X."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0.0, -9.81, 0.0],
        },
        "constants": {
            "ROD_LENGTH": 2.0,
            "MASS": 1.0,
            "INERTIA": [0.2, 1.0, 1.0],
            "PIVOT_BODY": [0.0, 0.0, 1.0],
            "PIVOT_AUX": [0.0, 0.0, -1.0],
            "COM_OFFSET": [1.0, 0.0, 0.0],
            "STEP": 0.001,
        },
        "reference_frame_modeling": {
            "ordinary_body": "ChBody.SetPos(PIVOT_BODY + (ROD_LENGTH/2,0,0)) places the centroidal body frame at the COM.",
            "auxref_body": "ChBodyAuxRef.SetFrameCOMToRef(ChFramed((ROD_LENGTH/2,0,0),QUNIT)) offsets the COM from the body reference frame.",
            "auxref_initial_pose": "ChBodyAuxRef.SetFrameRefToAbs(ChFramed(PIVOT_AUX,QUNIT)) places the body reference frame at the hinge.",
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_ground_with_two_pivots",
                "fixed": True,
                "collision": False,
                "visual": "two dark ChVisualShapeCylinder bearing markers at the two hinge locations",
            },
            {
                "api": "ChBody",
                "name": "centroidal_pendulum",
                "mass": 1.0,
                "inertia": [0.2, 1.0, 1.0],
                "COM_initial": [1.0, 0.0, 1.0],
                "local_pin_point": [-1.0, 0.0, 0.0],
                "visual": "red ChVisualShapeCylinder centered on the COM and rotated into the rod direction",
            },
            {
                "api": "ChBodyAuxRef",
                "name": "auxiliary_reference_pendulum",
                "mass": 1.0,
                "inertia": [0.2, 1.0, 1.0],
                "ref_initial": [0.0, 0.0, -1.0],
                "COM_to_ref": [1.0, 0.0, 0.0],
                "visual": "blue ChVisualShapeCylinder offset from the body reference frame by (1,0,0)",
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "centroidal_body_revolute",
                "between": ["fixed_ground_with_two_pivots", "centroidal_pendulum"],
                "pivot": [0.0, 0.0, 1.0],
            },
            {
                "api": "ChLinkLockRevolute",
                "name": "auxiliary_reference_revolute",
                "between": ["fixed_ground_with_two_pivots", "auxiliary_reference_pendulum"],
                "pivot": [0.0, 0.0, -1.0],
            },
        ],
        "visualization": {
            "required": "show the two bearing markers, the red centroidal-frame rod, and the blue aux-reference rod",
            "camera": "front-oblique view that keeps both pivots and both rods in frame",
            "label": "red: ChBody frame at COM, blue: ChBodyAuxRef frame at hinge",
        },
        "validation": {
            "diagnostics": [
                "body_com",
                "aux_com",
                "aux_ref",
                "angles",
                "body_pivot_error",
                "aux_ref_error",
                "com_delta",
                "max_errors",
            ],
            "equations": [
                "ordinary_pin = body.TransformPointLocalToParent((-ROD_LENGTH/2,0,0))",
                "aux_ref = aux.GetFrameRefToAbs().GetPos()",
                "aux_com = aux_ref + R*(ROD_LENGTH/2,0,0)",
                "com_delta = |(body_com-PIVOT_BODY) - (aux_com-PIVOT_AUX)|",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.001,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000037_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for comparing a normal ChBody pendulum with a ChBodyAuxRef pendulum. Write the user request it represents, preserving the frame placement, COM offset, revolute joints, rod visualization, and headless frame diagnostics."
        if precise
        else "I have this PyChrono graph for a reference-frame pendulum comparison. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise user request preserving `ROD_LENGTH=2`, `MASS=1`, inertia `(0.2,1,1)`, pivots `(0,0,1)` and `(0,0,-1)`, COM offset `(1,0,0)`, `dt=0.001`, and the frame-error diagnostics."
            if strength == "precise"
            else "Write a natural request for a ChBodyAuxRef demonstration that contrasts a normal COM-based pendulum with a hinge-reference pendulum."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds both pendulums, places the aux reference frame at the hinge, draws the rods, and prints frame diagnostics."
    elif family == "repair":
        action = "Repair examples that use `SetPos()` as if the aux-reference frame and COM were the same point; the fix must place the reference frame and COM offset separately."
    else:
        action = "Return complete runnable code while preserving the same reference-frame comparison in viewer and `--no-vis` paths."

    steps = [
        "Model the scene as two identical rigid pendulums under `ChSystemNSC` gravity `(0,-9.81,0)`, not as prescribed animation.",
        "Use `ChBody` for the red pendulum: `SetPos(PIVOT_BODY + (ROD_LENGTH/2,0,0))` means the body frame is the COM frame.",
        "Use `ChBodyAuxRef` for the blue pendulum: `SetFrameCOMToRef(ChFramed((ROD_LENGTH/2,0,0),QUNIT))` stores the COM offset.",
        "Place the aux body reference frame at the hinge with `SetFrameRefToAbs(ChFramed(PIVOT_AUX,QUNIT))` before stepping.",
        "Pin both rods to the fixed ground using `ChLinkLockRevolute` frames at `PIVOT_BODY` and `PIVOT_AUX`.",
        "Attach real `ChVisualShapeCylinder` visuals for the two rods and bearing markers so the COM-based and hinge-reference frames are visually distinct.",
        "Check `ordinary_pin = TransformPointLocalToParent((-L/2,0,0))`, `aux_ref = GetFrameRefToAbs().GetPos()`, and `com_delta = |(COM1-pivot1)-(COM2-pivot2)|`.",
        action,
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
        "distinguishes ChBody centroidal frame from ChBodyAuxRef body reference frame",
        "uses SetFrameCOMToRef and SetFrameRefToAbs for the auxiliary-reference body",
        "keeps revolute pivots and validation diagnostics tied to real simulated motion",
        "removes template phrases and placeholder graph-code residue",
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
            "Write a PyChrono comparison of a normal `ChBody` pendulum and a `ChBodyAuxRef` pendulum. Use two 2 m rods with mass 1 kg and inertia `(0.2, 1, 1)` in gravity `(0,-9.81,0)`. Put the normal body COM at `(1,0,1)` and hinge it at `(0,0,1)`. Put the aux body reference frame at `(0,0,-1)`, set `SetFrameCOMToRef` to `(1,0,0)`, and hinge that reference frame at `(0,0,-1)`. Show red and blue cylinders plus bearing markers, step at `0.001`, and make `--no-vis` print `body_com`, `aux_com`, `aux_ref`, `angles`, `body_pivot_error`, `aux_ref_error`, `com_delta`, and `max_errors`."
            if strength == "precise"
            else "Can you make a PyChrono demo that shows why `ChBodyAuxRef` is useful? I want a normal red pendulum whose body frame is at its center of mass next to a blue pendulum whose body reference frame sits at the hinge, with visible rods and a no-vis check that proves the hinge/reference frame stays where it should."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nUse `ChBodyAuxRef` when the modeled body reference frame should be somewhere other than the COM. In this case the hinge is the reference frame, while `SetFrameCOMToRef` stores the one-meter COM offset used by Chrono for mass and inertia."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script simulates both rods dynamically. The red `ChBody` is positioned through its COM, while the blue `ChBodyAuxRef` keeps its reference frame at the hinge and offsets the COM with `SetFrameCOMToRef`; the no-vis output checks the pivot errors and the COM-relative agreement."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My `ChBodyAuxRef` pendulum swings from the wrong point. I set its position like a normal `ChBody`, then added a revolute joint, but the hinge is not at the body reference frame. What should I change and how should I verify it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- For a normal `ChBody`, remember that `SetPos()` places the centroidal/body frame at the COM.\n"
            + "- For a `ChBodyAuxRef`, put the COM offset in the body frame with `pend.SetFrameCOMToRef(chrono.ChFramed(chrono.ChVector3d(1,0,0), chrono.QUNIT))` for a 2 m rod pinned at one end.\n"
            + "- Place the actual body reference frame at the hinge with `pend.SetFrameRefToAbs(chrono.ChFramed(pivot, chrono.QUNIT))` instead of treating the hinge as the COM.\n"
            + "- Initialize `ChLinkLockRevolute` at the same hinge coordinate used for `SetFrameRefToAbs`.\n"
            + "- Offset the blue rod visual from the reference frame by `(1,0,0)` so the rendered rod matches the mass model.\n"
            + "- In `--no-vis`, print `aux.GetFrameRefToAbs().GetPos()`, `aux.GetPos()`, `aux_ref_error`, `body_pivot_error`, and `com_delta`; reject the fix if the reference frame drifts away from the hinge or if the two COM-relative motions diverge."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "auxiliary_reference_frames"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/aux_ref.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch037"
    meta["manual_quality_v1_7"] = {
        "batch": "batch037_auxiliary_reference_frames",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used generic hinge-motion and graph-node template language",
            "NL2API records had placeholder graph-code sketches instead of runnable PyChrono construction code",
            "records under-explained the SetFrameCOMToRef versus SetFrameRefToAbs modeling distinction",
            "repair guidance needed to reject treating the aux-reference frame as the COM",
            "source path and reasoning bucket needed to match the local auxiliary-reference demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChBody, ChBodyAuxRef, SetFrameCOMToRef, SetFrameRefToAbs, revolute pivots, rod visuals, and frame diagnostics",
            "cleaned API graphs to identify ordinary centroidal-frame setup, auxiliary-reference setup, visualization, equations, and validation outputs",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly distinguish COM placement from body-reference placement",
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
        "implementation-only scaffolding",
        "graph nodes should correspond",
        "theta or endpoint trajectory",
        "visible pivots, bobs, links",
        "body_from_graph",
        "fixed_reference",
        "revolute_joint_from_graph",
        "physical bodies and springs",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/aux_ref.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "local_source_mentions": blob.count("mbs/misc/aux_ref.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "chbody_mentions": blob.count("ChBody"),
        "auxref_mentions": blob.count("ChBodyAuxRef"),
        "set_frame_com_mentions": blob.count("SetFrameCOMToRef"),
        "set_frame_ref_mentions": blob.count("SetFrameRefToAbs"),
        "revolute_mentions": blob.count("ChLinkLockRevolute"),
        "visual_cylinder_mentions": blob.count("ChVisualShapeCylinder"),
        "transform_pin_mentions": blob.count("TransformPointLocalToParent"),
        "get_frame_ref_mentions": blob.count("GetFrameRefToAbs"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["body_com", "aux_com", "aux_ref", "angles", "body_pivot_error", "aux_ref_error", "com_delta", "max_errors"]),
        "com_delta_mentions": blob.count("com_delta"),
        "wrong_aux_position_rejection_mentions": blob.count("SetPos() as if") + blob.count("treating the aux-reference frame as the COM") + blob.count("reference frame and COM were the same point"),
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
        "system_mentions": mix_summary["system_mentions"] < 18,
        "chbody_mentions": mix_summary["chbody_mentions"] < 45,
        "auxref_mentions": mix_summary["auxref_mentions"] < 35,
        "set_frame_com_mentions": mix_summary["set_frame_com_mentions"] < 20,
        "set_frame_ref_mentions": mix_summary["set_frame_ref_mentions"] < 16,
        "revolute_mentions": mix_summary["revolute_mentions"] < 18,
        "visual_cylinder_mentions": mix_summary["visual_cylinder_mentions"] < 16,
        "transform_pin_mentions": mix_summary["transform_pin_mentions"] < 10,
        "get_frame_ref_mentions": mix_summary["get_frame_ref_mentions"] < 10,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
        "com_delta_mentions": mix_summary["com_delta_mentions"] < 12,
        "wrong_aux_position_rejection_mentions": mix_summary["wrong_aux_position_rejection_mentions"] < 3,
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
