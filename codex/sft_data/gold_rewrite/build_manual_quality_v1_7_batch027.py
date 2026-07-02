#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch026.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch026.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch027.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch027.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch027_universal_joint_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000027_0{index}_{suffix}"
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
        "title": "bent universal-joint shaft speed transfer",
        "summary": (
            "a red input shaft is driven by `ChLinkMotorRotationAngle` with `ChFunctionRamp(0,1)`, a blue output shaft is supported at a pi/6 bend, "
            "and the two shafts are coupled at the center by a real `ChLinkUniversal`."
        ),
    }
    graph["system"] = {"api": "ChSystemNSC", "gravity": [0, 0, 0]}
    graph["constants"] = {
        "HALF_LENGTH": 2.0,
        "BEND_ANGLE": "pi/6 about global X",
        "INPUT_SPEED": 1.0,
        "STEP": 0.001,
    }
    graph["bodies"] = [
        {
            "api": "ChBody",
            "name": "ground",
            "fixed": True,
            "collision": False,
            "visual": "two gray cylindrical supports, one aligned with each shaft axis",
        },
        {
            "api": "ChBody",
            "name": "input_shaft",
            "mass": 1.0,
            "position": [0, 0, -2.0],
            "orientation": "identity",
            "visual": "red shaft box with orange cross-pin cylinder at the joint end",
        },
        {
            "api": "ChBody",
            "name": "output_shaft",
            "mass": 1.0,
            "position": "rotated by pi/6 about X: [0, -HALF_LENGTH*sin(a), HALF_LENGTH*cos(a)]",
            "orientation": "QuatFromAngleX(BEND_ANGLE)",
            "visual": "blue bent shaft box with blue cross-pin cylinder at the joint end",
        },
    ]
    graph["links"] = [
        {
            "api": "ChLinkMotorRotationAngle",
            "name": "input_angle_motor",
            "between": ["ground", "input_shaft"],
            "frame": "ChFramed([0,0,-HALF_LENGTH], QUNIT)",
            "angle_function": "ChFunctionRamp(0, INPUT_SPEED)",
        },
        {
            "api": "ChLinkLockCylindrical",
            "name": "output_cylindrical_support",
            "between": ["ground", "output_shaft"],
            "frame": "ChFramed([0,-HALF_LENGTH*sin(a),HALF_LENGTH*cos(a)], QuatFromAngleX(a))",
        },
        {
            "api": "ChLinkUniversal",
            "name": "central_universal_joint",
            "between": ["input_shaft", "output_shaft"],
            "frame": "ChFramed([0,0,0], QuatFromAngleX(a))",
        },
    ]
    graph["validation"] = {
        "diagnostics": ["input_angle", "bend_angle", "omega1_z", "omega2_z", "ratio", "expected_ratio", "ratio_error"],
        "equations": [
            "theta=INPUT_SPEED*t",
            "expected_ratio=(1-sin(a)^2*cos(theta)^2)/cos(a)",
            "ratio=omega2_z/omega1_z",
            "ratio_error=ratio-expected_ratio",
        ],
    }
    graph["visualization"] = {
        "colors": {"input": "red/orange", "output": "blue", "supports": "gray"},
        "camera": "oblique view of both shaft axes and the central cross",
        "labels": ["input shaft", "bent output shaft"],
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph(match.group(1).strip())


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000027_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a bent universal-joint shaft coupling. Write the user request it represents, preserving the motor, support, universal joint, shaft visuals, constants, and no-vis speed-ratio diagnostics."
        if precise
        else "I have this PyChrono graph for a driven universal-joint shaft pair. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `HALF_LENGTH=2`, `BEND_ANGLE=pi/6`, `INPUT_SPEED=1`, `STEP=0.001`, `ChLinkMotorRotationAngle`, `ChLinkLockCylindrical`, `ChLinkUniversal`, and ratio diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible universal-joint demo with a driven input shaft, bent output shaft, and headless speed-ratio check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the two shaft bodies, angle motor, cylindrical output support, universal joint, visuals, and ratio diagnostics."
    elif family == "repair":
        action = "Repair visual-only shaft demos by restoring the angle motor, output cylindrical support, real `ChLinkUniversal`, and no-vis speed-ratio check."
    else:
        action = "Return complete runnable code while preserving the same universal-joint model in viewer and `--no-vis` paths."

    steps = [
        "Use a zero-gravity `ChSystemNSC` with a fixed ground body carrying two gray cylindrical shaft supports.",
        "Create a red input `ChBody` shaft at `z=-HALF_LENGTH` and a blue output `ChBody` shaft rotated by `BEND_ANGLE=pi/6` about global X.",
        "Drive the input shaft with `ChLinkMotorRotationAngle` and `ChFunctionRamp(0, INPUT_SPEED)` so the input angle is `theta=t` for speed 1 rad/s.",
        "Constrain the bent output shaft to its support with `ChLinkLockCylindrical` at the rotated support frame.",
        "Couple the two shafts at the origin with a real `ChLinkUniversal`; do not replace it with visual-only cross pins.",
        "Render slender shaft boxes, colored cross-pin cylinders, supports, camera, lights, and labels so the joint orientation is readable.",
        "Verify `input_angle`, `bend_angle`, `omega1_z`, `omega2_z`, `ratio`, `expected_ratio`, and `ratio_error`, where `expected_ratio=(1-sin(a)^2*cos(theta)^2)/cos(a)`.",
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
            "Write a PyChrono universal-joint shaft demo with two half-length-2 shafts, zero gravity, bend angle `pi/6` about global X, and `dt=0.001`. Drive the red input shaft using `ChLinkMotorRotationAngle` with `ChFunctionRamp(0,1)` so the input rotates at 1 rad/s. Hold the blue bent output shaft with a `ChLinkLockCylindrical` support, connect the shafts at the origin with `ChLinkUniversal`, render red/blue shaft bodies with cross-pin cylinders and gray supports, and make `--no-vis` print `input_angle`, `bend_angle`, `omega1_z`, `omega2_z`, `ratio`, `expected_ratio`, and `ratio_error`."
            if strength == "precise"
            else "Can you make a PyChrono universal-joint demo where a driven red input shaft turns a blue output shaft at an angle? I want the shaft bodies and cross pins visible, and I need a no-vis check that compares the measured output/input speed ratio with the universal-joint formula."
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
            + "\n```\n\nThe important distinction is that the cross pins are only visual cues; the actual coupling must be a `ChLinkUniversal` between the two shaft bodies."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The program uses real Chrono constraints: an angle motor drives the input shaft, a cylindrical support holds the bent output shaft, and `ChLinkUniversal` transfers rotation at the center while the no-vis report checks the universal-joint speed ratio."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A universal-joint demo shows two angled shaft bodies and cross pins, but the pins are only visual and there is no real `ChLinkUniversal` or output-speed check. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the red input shaft and blue bent output shaft as visible dynamic `ChBody` objects, with cross-pin visuals only as visual orientation cues.\n"
            + "- Add `ChLinkMotorRotationAngle` between ground and the input shaft at `[0,0,-HALF_LENGTH]`, and drive it with `ChFunctionRamp(0, INPUT_SPEED)`.\n"
            + "- Add `ChLinkLockCylindrical` between ground and the output shaft at the rotated support frame for `BEND_ANGLE=pi/6`.\n"
            + "- Add `ChLinkUniversal` between the two shafts at the origin using the same rotated coupling frame; this is the physical joint, not the drawn cross pins.\n"
            + "- Preserve gray supports, red/blue shaft bodies, cross-pin visuals, labels, and camera framing so the bend and coupling are inspectable.\n"
            + "- In `--no-vis`, print `input_angle`, `bend_angle`, `omega1_z`, `omega2_z`, `ratio`, `expected_ratio`, and `ratio_error`; reject the repair if the output shaft has no measurable angular velocity."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "shaft_coupling"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/universal_joint/universal_joint_simulation.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch027"
    meta["manual_quality_v1_7"] = {
        "batch": "batch027_universal_joint",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count residue and generic shaft-dynamics template language",
            "nl2api records used a generic body placeholder sketch and wrong motor class instead of the universal-joint model",
            "records blurred visual cross pins with the real `ChLinkUniversal` coupling",
            "repair guidance included unrelated visual language and did not require output-speed diagnostics strongly enough",
            "reasoning domain bucket was generic and source metadata used a non-local generated path",
        ],
        "fixes": [
            "rewrote all seven think blocks around the input angle motor, bent output shaft, cylindrical support, central `ChLinkUniversal`, shaft/cross-pin visuals, and ratio diagnostics",
            "cleaned NL2API graphs to identify bodies, link frames, constants, visuals, and the universal-joint speed-ratio equation",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record reject visual-only cross pins and require `omega2_z`/`ratio_error` checks",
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
                "I*alpha = tau",
                "ChShaft",
                "shaft angle, angular speed, and torque",
                "driver position, speed, and follow error",
                "physical bodies and springs should remain visible",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference") + blob.count("motor_driver_from_graph") + blob.count("ChLinkMotorRotationSpeed"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/universal_joint/universal_joint_simulation.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "universal_mentions": blob.count("ChLinkUniversal") + blob.count("universal"),
        "motor_angle_mentions": blob.count("ChLinkMotorRotationAngle"),
        "cylindrical_mentions": blob.count("ChLinkLockCylindrical") + blob.count("cylindrical"),
        "ratio_mentions": blob.count("ratio"),
        "expected_ratio_mentions": blob.count("expected_ratio"),
        "omega2_mentions": blob.count("omega2_z"),
        "cross_pin_mentions": blob.count("cross-pin") + blob.count("cross pins"),
        "bend_mentions": blob.count("BEND_ANGLE") + blob.count("pi/6") + blob.count("bend"),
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
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "universal_mentions": mix_summary["universal_mentions"] < 35,
        "motor_angle_mentions": mix_summary["motor_angle_mentions"] < 14,
        "cylindrical_mentions": mix_summary["cylindrical_mentions"] < 16,
        "ratio_mentions": mix_summary["ratio_mentions"] < 60,
        "expected_ratio_mentions": mix_summary["expected_ratio_mentions"] < 16,
        "omega2_mentions": mix_summary["omega2_mentions"] < 16,
        "cross_pin_mentions": mix_summary["cross_pin_mentions"] < 10,
        "bend_mentions": mix_summary["bend_mentions"] < 35,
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
