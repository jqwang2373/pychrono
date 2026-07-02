#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch008.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch008.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch009.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch009.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch009_global_axis_prismatic_chain_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000009_0{index}_{suffix}"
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
        "I have this parameterized PyChrono global-axis prismatic-chain graph. Write the user request it represents, preserving the axes, endpoint visuals, and diagnostics."
        if precise
        else "I have this PyChrono four-link prismatic-chain graph with global slide axes. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.4`, `WIDTH=0.1`, `GRAVITY=9.81`, `STEP=0.001`, the four-axis list, endpoint markers, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible four-link prismatic chain with global slide-axis frames and headless tip diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates four links, four prismatic joints, global-axis `ChFramed` joint frames, endpoint markers, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that create visible boxes but forget the global-axis joint frames by restoring `joint_frame_at(point, axis)` and verifying `joint_count=4`."
    else:
        action = "Return complete runnable code while preserving the same global-axis prismatic-chain model in the viewer and `--no-vis` path."

    steps = [
        "Build a `ChSystemNSC` with gravity `(0,-9.81,0)` for a 3D four-link rigid-body chain.",
        "Create a fixed root body and four colored `ChBodyEasyBox` links with `LENGTH=0.4` and `WIDTH=0.1`, each carrying endpoint marker spheres.",
        "Use one `ChLinkLockPrismatic` per link, so `joint_count=4`, connecting each link to the previous body at the accumulated joint point.",
        "Build each prismatic joint frame with `joint_frame_at(point, axis)`: normalize the global axis and rotate local Z onto that slide direction before creating `ChFramed`.",
        "Preserve `AXES=[(0,0,1),(1,1,1),(1,0,0),(0,0,1)]`; endpoint markers explain the link geometry but do not replace constraints.",
        "Verify from the same model with `joint_type`, `joint_count`, `last_position`, `tip_position`, and `body_y_range` diagnostics.",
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
JOINT_TYPE = "prismatic"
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
    body.SetName(f"global_axis_prismatic_link_{index}")
    body.SetPos(center)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(color(0.82, 0.18 + 0.08 * index, 0.12))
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

        joint = chrono.ChLinkLockPrismatic()
        joint.SetName(f"prismatic_joint_global_axis_{index}")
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
    ys = [body.GetPos().y for body in objects["bodies"]]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"joint_type={JOINT_TYPE} joint_count={len(objects['joints'])} "
        f"last_position=({last.GetPos().x:+.5f},{last.GetPos().y:+.5f},{last.GetPos().z:+.5f}) "
        f"tip_position=({tip.x:+.5f},{tip.y:+.5f},{tip.z:+.5f}) "
        f"body_y_range=({min(ys):+.5f},{max(ys):+.5f})"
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
            "Please build a PyChrono four-link prismatic joint chain with length 0.4 m, width 0.1 m, gravity 9.81 m/s^2, dt=0.001, and global slide axes `[(0,0,1), (1,1,1), (1,0,0), (0,0,1)]`. Use `ChLinkLockPrismatic` for all four joints, construct each joint frame by rotating local Z onto the requested global axis, show endpoint marker spheres on every link, and make `--no-vis` print joint type, joint count, last link position, tip position, and body y range."
            if strength == "precise"
            else "Can you make a PyChrono demo of a four-link prismatic chain where each slider axis comes from a global axis list? I want colored links with endpoint markers and a `--no-vis` summary for joint count, last link position, tip position, and y range."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThis graph uses real `ChLinkLockPrismatic` constraints. The endpoint spheres are visual markers only; the slide directions come from the global-axis `ChFramed` joint frames."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the runnable PyChrono model as a four-link global-axis prismatic chain. The same model supports visualization and `--no-vis`, and the diagnostics report the joint type/count, final link state, tip position, and y-range."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add or restore `joint_frame_at(point, axis)`; normalize the requested global axis and rotate local Z onto that slide direction before constructing `ChFramed`.\n"
            + "- Initialize all four `ChLinkLockPrismatic` joints at the accumulated joint points using the axis list `[(0,0,1), (1,1,1), (1,0,0), (0,0,1)]`.\n"
            + "- Keep the physical motion constrained by the joint APIs; colored boxes and endpoint markers are only visualization aids.\n"
            + "- Preserve `LENGTH=0.4`, `WIDTH=0.1`, `GRAVITY=9.81`, and `STEP=0.001`.\n"
            + "- In `--no-vis`, print `joint_type`, `joint_count`, `last_position`, `tip_position`, and `body_y_range`.\n"
            + "- Reject the repair if `joint_count != 4`, if `ChLinkLockPrismatic` is replaced by visual-only motion, or if the global-axis frame helper is not used for the joints."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "joint_mechanism"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch009"
    meta["manual_quality_v1_7"] = {
        "batch": "batch009_global_axis_prismatic_chain",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches used a placeholder box instead of the four-link prismatic chain",
            "think blocks used generic state/force/torque wording instead of the actual prismatic-frame construction",
            "repair guidance mentioned unrelated springs and did not explicitly reject visual-only slider motion",
            "reasoning domain bucket was generic `other` instead of `joint_mechanism`",
        ],
        "fixes": [
            "rewrote all seven think blocks around four links, four prismatic joints, global-axis `ChFramed` construction, endpoint markers, and diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the four-link global-axis prismatic chain",
            "removed unrelated spring and generic force/torque wording from repair and reasoning text",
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
        "placeholder_box_mentions": blob.count("visible_box_from_graph"),
        "joint_frame_helper_mentions": blob.count("joint_frame_at"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "springs should remain",
                "physical bodies and springs",
                "or length error",
                "constraint error, force, torque",
            ]
        ),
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
        "placeholder_box_mentions": mix_summary["placeholder_box_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "joint_frame_helper_mentions": mix_summary["joint_frame_helper_mentions"] < 10,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 10,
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
