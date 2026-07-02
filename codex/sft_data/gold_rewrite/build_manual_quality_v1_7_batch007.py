#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch006.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch006.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch007.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch007.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch007_revolute_double_pendulum_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000007_0{index}_{suffix}"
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


def graph_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return match.group(1).strip()


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameterized PyChrono two-bar revolute pendulum graph. Write the user request it represents, keeping the constants, joint visuals, and diagnostics."
        if precise
        else "I have this PyChrono two-bar revolute pendulum graph. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=1.0`, `WIDTH=0.06`, `MASS=1.0`, `GRAVITY=9.81`, `STEP=0.001`, two revolute joints, markers, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible two-bar double pendulum with revolute joints and headless joint-gap diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates both bars, both revolute joints, endpoint markers, gravity, and no-vis gap diagnostics."
    elif family == "repair":
        action = "Repair examples that omit the middle revolute joint by restoring the constrained double-pendulum mechanism and checking no-vis diagnostics for independent falling bars."
    else:
        action = "Return complete runnable code while preserving the same two-revolute-joint mechanism in the viewer and `--no-vis` path."

    steps = [
        "Build a `ChSystemNSC` with gravity `(0,-9.81,0)` for a planar two-bar rigid-body double pendulum.",
        "Create a fixed ground pivot marker plus two dynamic `ChBodyEasyBox` bars: red upper bar and blue lower bar, each `LENGTH=1.0`, `WIDTH=0.06`, `MASS=1.0`.",
        "Attach endpoint marker spheres to both bars so the fixed pivot, middle hinge, and free tip are visually inspectable.",
        "Use `ChLinkLockRevolute` from upper-left endpoint to ground and another `ChLinkLockRevolute` from lower-left endpoint to upper-right endpoint.",
        "Do not let the lower bar fall independently; the middle joint must constrain the transformed local endpoints to coincide.",
        "Verify from the same model with `joint_count=2`, `pivot_gap`, `mid_gap`, `upper_position`, `lower_position`, and `tip_position`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import pychrono.core as chrono

LENGTH = 1.0
WIDTH = 0.06
MASS = 1.0
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    delta = a - b
    return math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)


def add_endpoint_marker(body, local, radius, tint):
    marker = chrono.ChVisualShapeSphere(radius)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_bar(name, position, tint):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 1.0))
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    add_endpoint_marker(body, vec(-0.5 * LENGTH, 0.0, 0.0), 0.035, color(0.05, 0.05, 0.05))
    add_endpoint_marker(body, vec(0.5 * LENGTH, 0.0, 0.0), 0.035, color(0.05, 0.05, 0.05))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_ground_pivot")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    pivot_marker = chrono.ChVisualShapeSphere(0.045)
    pivot_marker.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(pivot_marker, chrono.ChFramed(vec(-0.5 * LENGTH, 0.0, 0.0)))
    system.AddBody(ground)

    upper = make_bar("red_upper_bar", vec(0.0, 0.0, 0.0), color(0.86, 0.18, 0.12))
    lower = make_bar("blue_lower_bar", vec(1.0, 0.0, 0.0), color(0.10, 0.34, 0.85))
    system.AddBody(upper)
    system.AddBody(lower)

    ground_joint = chrono.ChLinkLockRevolute()
    ground_joint.SetName("fixed_pivot_revolute")
    ground_joint.Initialize(upper, ground, chrono.ChFramed(vec(-0.5 * LENGTH, 0.0, 0.0)))
    system.AddLink(ground_joint)

    mid_joint = chrono.ChLinkLockRevolute()
    mid_joint.SetName("middle_bar_revolute")
    mid_joint.Initialize(lower, upper, chrono.ChFramed(vec(0.5 * LENGTH, 0.0, 0.0)))
    system.AddLink(mid_joint)

    return system, {"ground": ground, "upper": upper, "lower": lower, "joints": [ground_joint, mid_joint]}


def diagnostics(objects):
    upper = objects["upper"]
    lower = objects["lower"]
    pivot_world = vec(-0.5 * LENGTH, 0.0, 0.0)
    upper_left = upper.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    upper_right = upper.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    lower_left = lower.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    lower_right = lower.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    return {
        "pivot_gap": distance(upper_left, pivot_world),
        "mid_gap": distance(upper_right, lower_left),
        "tip": lower_right,
        "upper_pos": upper.GetPos(),
        "lower_pos": lower.GetPos(),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    data = diagnostics(objects)
    upper = data["upper_pos"]
    lower = data["lower_pos"]
    tip = data["tip"]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"joint_count={len(objects['joints'])} pivot_gap={data['pivot_gap']:.3e} mid_gap={data['mid_gap']:.3e} "
        f"upper=({upper.x:+.5f},{upper.y:+.5f},{upper.z:+.5f}) "
        f"lower=({lower.x:+.5f},{lower.y:+.5f},{lower.z:+.5f}) "
        f"tip=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f})"
    )


if __name__ == "__main__":
    main()'''


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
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
            "Please build a PyChrono planar double pendulum from two rigid bars, not point masses. Use two 1.0 m, 1 kg `ChBodyEasyBox` bars with width 0.06 m, gravity 9.81 m/s^2, and dt=0.001. Add `ChLinkLockRevolute` at the fixed pivot and at the middle joint between the bars, show endpoint marker spheres on both bars, and make `--no-vis` print joint count, pivot gap, middle-joint gap, upper/lower bar positions, and free-tip position."
            if strength == "precise"
            else "Can you make a PyChrono double-pendulum demo with two rigid bars connected by revolute joints? I want the fixed pivot, middle joint, and free tip visibly marked, and a `--no-vis` check that reports joint gaps and the tip position."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nMinimal runnable PyChrono usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThe important API signal is the second `ChLinkLockRevolute`: without the middle joint, the lower bar is just an independent falling body."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "Both rigid bars are real dynamic bodies, and the transformed endpoint gaps verify that the revolute constraints are doing the work."
            if strength == "weak"
            else "The constants match the request, the two revolute joints enforce the fixed and middle hinges, and the no-vis diagnostics report pivot gap, mid gap, body positions, and tip position."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add the missing `ChLinkLockRevolute` between the lower bar and upper bar at the shared middle endpoint.\n"
            + "- Keep the fixed-pivot `ChLinkLockRevolute` between the upper bar and ground; the final model must have exactly two revolute joints.\n"
            + "- Do not fake the middle joint with matching visuals or manual `SetPos`; the lower bar must be constrained by Chrono.\n"
            + "- Add endpoint marker spheres on both bars plus a ground pivot marker so the fixed pivot, middle hinge, and free tip are visible.\n"
            + "- In `--no-vis`, compute `pivot_gap` and `mid_gap` from `TransformPointLocalToParent` endpoint positions and print the free `tip_position`.\n"
            + "- Reject the repair if `joint_count != 2` or if either gap grows beyond a small tolerance in a short run."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch007"
    meta["manual_quality_v1_7"] = {
        "batch": "batch007_revolute_double_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches used a placeholder box and one uninitialized revolute joint instead of the two-bar mechanism",
            "think blocks contained template diagnostics such as plus-one-more text",
            "repair guidance mentioned unrelated springs and needed to emphasize the missing middle revolute joint",
            "reasoning domain bucket was generic `other` instead of `pendulum`",
        ],
        "fixes": [
            "rewrote all seven think blocks around two rigid bars, two revolute joints, gravity, endpoint markers, and gap diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the two-bar double pendulum",
            "removed unrelated spring and generic endpoint/error wording from the repair and reasoning text",
            "preserved the two nl2code runnable Python code hashes",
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
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    target_rows = [row for row in rows if row.get("id") in TARGET_IDS]
    target_assistant = "\n".join(row["messages"][1]["content"] for row in target_rows)
    changed_code = [
        report["id"]
        for report in reports
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(Counter(row.get("metadata", {}).get("task_family") for row in rows)),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "non_nl2api_code_hash_changes": changed_code,
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api"),
        "generic_placeholder_box_mentions": target_assistant.count("visible_box_from_graph"),
        "template_residue_mentions": sum(target_assistant.count(term) for term in ["plus 1 more", "springs should remain", "or length error"]),
        "revolute_mentions": target_assistant.count("ChLinkLockRevolute"),
        "mid_gap_mentions": target_assistant.count("mid_gap"),
    }


def main() -> int:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    summary = {
        "broad": summarize(broad_rows, broad_reports, BROAD_OUT),
        "mix": summarize(mix_rows, mix_reports, MIX_OUT),
        "target_ids": sorted(TARGET_IDS),
        "reports": mix_reports,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["mix"]["non_nl2api_code_hash_changes"]:
        raise RuntimeError("non-nl2api runnable code changed")
    if summary["mix"]["generic_placeholder_box_mentions"]:
        raise RuntimeError("generic placeholder box survived in batch007 target records")
    if summary["mix"]["template_residue_mentions"]:
        raise RuntimeError("template residue survived in batch007 target assistant text")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
