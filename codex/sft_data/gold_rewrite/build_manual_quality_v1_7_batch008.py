#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch007.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch007.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch008.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch008.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch008_global_axis_revolute_chain_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000008_0{index}_{suffix}"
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
        "I have this parameterized PyChrono global-axis revolute-chain graph. Write the user request it represents, keeping the axes, visuals, and diagnostics."
        if precise
        else "I have this PyChrono four-link revolute-chain graph with global joint axes. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.4`, `WIDTH=0.1`, `GRAVITY=9.81`, `STEP=0.001`, the four-axis list, endpoint markers, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible four-link revolute chain with global-axis joint frames and headless tip diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates four links, four revolute joints, global-axis `ChFramed` joint frames, endpoint markers, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that ignore the global axes by restoring `joint_frame_at(point, axis)` and checking no-vis diagnostics for the final link."
    else:
        action = "Return complete runnable code while preserving the same global-axis revolute-chain model in the viewer and `--no-vis` path."

    steps = [
        "Build a `ChSystemNSC` with gravity `(0,-9.81,0)` for a 3D four-link rigid-body chain.",
        "Create a fixed ground root and four colored `ChBodyEasyBox` links with `LENGTH=0.4` and `WIDTH=0.1`, each carrying endpoint marker spheres.",
        "Use one `ChLinkLockRevolute` per link, so `joint_count=4`, connecting each link to the previous body at the accumulated joint point.",
        "Build each joint frame with `joint_frame_at(point, axis)`: normalize the global axis and rotate local Z onto that axis before creating `ChFramed`.",
        "Preserve `AXES=[(0,0,1),(1,1,1),(1,0,0),(0,0,1)]`; endpoint markers are visual aids, not replacements for constraints.",
        "Verify from the same model with `joint_type`, `joint_count`, `last_position`, `tip_position`, `first_angle_z`, and `last_angle_z` diagnostics.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import pychrono.core as chrono

LENGTH = 0.4
WIDTH = 0.1
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3
JOINT_TYPE = "revolute"
AXES = [(0, 0, 1), (1, 1, 1), (1, 0, 0), (0, 0, 1)]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add(a, b):
    return chrono.ChVector3d(a.x + b.x, a.y + b.y, a.z + b.z)


def scale(a, factor):
    return chrono.ChVector3d(a.x * factor, a.y * factor, a.z * factor)


def joint_frame_at(point, axis):
    axis_v = vec(axis[0], axis[1], axis[2])
    axis_v.Normalize()
    z_axis = vec(0.0, 0.0, 1.0)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        rot = chrono.QUNIT if dot > 0.0 else chrono.QuatFromAngleX(math.pi)
    else:
        cross.Normalize()
        rot = chrono.QuatFromAngleAxis(math.acos(dot), cross)
    return chrono.ChFramed(point, rot)


def add_endpoint_marker(body, local, tint):
    marker = chrono.ChVisualShapeSphere(0.028)
    marker.SetColor(tint)
    body.AddVisualShape(marker, chrono.ChFramed(local))


def make_link(index, center, rotation):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    body.SetName(f"global_axis_revolute_link_{index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(color(0.10, 0.38 + 0.10 * index, 0.75))
    add_endpoint_marker(body, vec(-0.5 * LENGTH, 0.0, 0.0), color(0.03, 0.03, 0.03))
    add_endpoint_marker(body, vec(0.5 * LENGTH, 0.0, 0.0), color(0.03, 0.03, 0.03))
    return body


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_root_body")
    ground.SetFixed(True)
    ground.SetPos(vec(-0.5 * LENGTH, 0.0, 0.0))
    ground.EnableCollision(False)
    system.AddBody(ground)

    rotations = [
        chrono.QUNIT,
        chrono.QuatFromAngleY(0.5 * math.pi),
        chrono.QuatFromAngleZ(0.5 * math.pi),
        chrono.QuatFromAngleX(-0.5 * math.pi),
    ]
    directions = [vec(1, 0, 0), vec(0, 0, -1), vec(0, 1, 0), vec(1, 0, 0)]

    bodies = []
    joints = []
    previous = ground
    joint_point = vec(-0.5 * LENGTH, 0.0, 0.0)
    for index, (rotation, direction, axis) in enumerate(zip(rotations, directions, AXES)):
        center = add(joint_point, scale(direction, 0.5 * LENGTH))
        body = make_link(index, center, rotation)
        system.AddBody(body)

        joint = chrono.ChLinkLockRevolute()
        joint.SetName(f"revolute_joint_global_axis_{index}")
        joint.Initialize(body, previous, joint_frame_at(joint_point, axis))
        system.AddLink(joint)

        bodies.append(body)
        joints.append(joint)
        previous = body
        joint_point = add(joint_point, scale(direction, LENGTH))
    return system, {"bodies": bodies, "joints": joints, "axes": AXES}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    last = objects["bodies"][-1]
    tip = last.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))
    angles = [body.GetRot().GetCardanAnglesXYZ() for body in objects["bodies"]]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"joint_type={JOINT_TYPE} joint_count={len(objects['joints'])} "
        f"last_position=({last.GetPos().x:+.5f},{last.GetPos().y:+.5f},{last.GetPos().z:+.5f}) "
        f"tip_position=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f}) "
        f"first_angle_z={angles[0].z:+.5f} last_angle_z={angles[-1].z:+.5f}"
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
            "Please build a PyChrono four-link 3D revolute joint chain with length 0.4 m, width 0.1 m, gravity 9.81 m/s^2, dt=0.001, and global joint axes `[(0,0,1), (1,1,1), (1,0,0), (0,0,1)]`. Use `ChLinkLockRevolute` for all four joints, construct each joint frame by rotating local Z onto the requested global axis, show endpoint marker spheres on every link, and make `--no-vis` print joint type, joint count, last link position, tip position, first z-angle, and last z-angle."
            if strength == "precise"
            else "Can you make a PyChrono demo of a four-link revolute chain where each hinge axis comes from a global axis list? I want colored links with endpoint markers and a `--no-vis` summary for joint count, last link position, tip position, and z angles."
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
            + "\n```\n\nThe important API signal is `joint_frame_at(point, axis)`: the global axis must define the `ChFramed` rotation used by each `ChLinkLockRevolute`."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The endpoint markers only make the chain readable; the four `ChLinkLockRevolute` constraints and their global-axis frames define the actual motion."
            if strength == "weak"
            else "The constants and axes match the request, all four joints are `ChLinkLockRevolute`, and the no-vis diagnostics expose joint type, joint count, last link position, tip position, and z angles."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add or restore `joint_frame_at(point, axis)`; normalize the global axis and rotate local Z onto that axis before constructing `ChFramed`.\n"
            + "- Initialize all four `ChLinkLockRevolute` joints at the accumulated joint points using the axis list `[(0,0,1), (1,1,1), (1,0,0), (0,0,1)]`.\n"
            + "- Keep the actual motion constrained by the joint APIs; endpoint markers and colored boxes are only visualization aids.\n"
            + "- Preserve `LENGTH=0.4`, `WIDTH=0.1`, `GRAVITY=9.81`, and `STEP=0.001`.\n"
            + "- In `--no-vis`, print `joint_type`, `joint_count`, `last_position`, `tip_position`, `first_angle_z`, and `last_angle_z`.\n"
            + "- Reject the repair if `joint_count != 4` or if the code never uses the global-axis frame helper for the joints."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "joint_mechanism"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch008"
    meta["manual_quality_v1_7"] = {
        "batch": "batch008_global_axis_revolute_chain",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches used a placeholder box and one uninitialized revolute joint instead of the four-link chain",
            "think blocks contained template diagnostics such as plus-one-more and generic length-error text",
            "repair guidance mentioned unrelated springs and needed to emphasize global-axis joint frame construction",
            "reasoning domain bucket was generic `other` instead of `joint_mechanism`",
        ],
        "fixes": [
            "rewrote all seven think blocks around four links, four revolute joints, global-axis `ChFramed` construction, endpoint markers, and diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the four-link global-axis revolute chain",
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
        "joint_frame_helper_mentions": target_assistant.count("joint_frame_at"),
        "revolute_mentions": target_assistant.count("ChLinkLockRevolute"),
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
        raise RuntimeError("generic placeholder box survived in batch008 target records")
    if summary["mix"]["template_residue_mentions"]:
        raise RuntimeError("template residue survived in batch008 target assistant text")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
