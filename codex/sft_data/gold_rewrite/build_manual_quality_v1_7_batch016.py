#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch015.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch015.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch016.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch016.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch016_single_distance_pendulum_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000016_0{index}_{suffix}"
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
        "I have this parameter-specific PyChrono distance-constraint pendulum graph. Write the user request it represents, preserving the exact `ChLinkDistance`, length, mass, gravity, visuals, and no-vis diagnostics."
        if precise
        else "I have this PyChrono graph for a single fixed-length pendulum using a distance constraint. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.8`, `MASS=2.5`, gravity `[0,-9.81,0]`, `STEP=0.001`, initial bob position `[0.8,0,0]`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for an exact fixed-length PyChrono pendulum with visible anchor, bob, segment guide, and headless length-error checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates the ground, anchor, bob, `ChLinkDistance`, segment visual, and length-error diagnostics."
    elif family == "repair":
        action = "Repair records that approximate the pendulum with a stiff force element or visual-only rod by restoring the exact `ChLinkDistance` constraint."
    else:
        action = "Return complete runnable code while preserving the same distance-constrained pendulum in both viewer and `--no-vis` paths."

    steps = [
        "Build a `ChSystemNSC` with gravity `[0,-9.81,0]`, a fixed ground body, and a visible fixed anchor at the origin.",
        "Create a red `ChBodyEasySphere` bob with `MASS=2.5` and initial position `(0.8,0,0)`.",
        "Use `ChLinkDistance` between the bob and ground anchor so the hard constraint enforces `|bob-anchor| = LENGTH = 0.8`.",
        "Add a mutable `ChVisualShapeSegment` guide from anchor to bob so the viewer shows the constrained length without pretending it is a physical rod.",
        "Keep the anchor, bob, and guide visually distinct, with a camera that frames the swing under gravity.",
        "Verify the same model with `length`, `link_distance`, `length_error`, `bob_position`, `bob_velocity`, and `speed` diagnostics.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math

import pychrono.core as chrono

LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["length", "link_distance", "length_error", "bob_position", "bob_velocity", "speed"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance_between(a, b):
    delta = a - b
    return math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)


class SegmentVisual:
    def __init__(self, system, tint, thickness=3):
        self.body = chrono.ChBody()
        self.body.SetName("mutable_length_segment_visual")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(chrono.ChLineSegment(point_a, point_b))
        self.body.UpdateVisualModel()


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("distance_pendulum_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("fixed_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(anchor)

    bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    bob.SetName("distance_constrained_bob")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    bob.GetVisualShape(0).SetColor(color(0.92, 0.15, 0.10))
    system.AddBody(bob)

    length_link = chrono.ChLinkDistance()
    length_link.SetName("exact_length_constraint")
    length_link.Initialize(bob, ground, True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
    system.AddLink(length_link)

    guide = SegmentVisual(system, color(0.08, 0.08, 0.08), 4)
    guide.update(anchor.GetPos(), bob.GetPos())
    return system, {"anchor": anchor, "bob": bob, "distance": length_link, "guide": guide}


def update_visuals(objects):
    objects["guide"].update(objects["anchor"].GetPos(), objects["bob"].GetPos())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
        update_visuals(objects)

    bob = objects["bob"]
    anchor = objects["anchor"]
    link = objects["distance"]
    current = distance_between(bob.GetPos(), anchor.GetPos())
    position = bob.GetPos()
    velocity = bob.GetPosDt()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"length={current:.8f} link_distance={link.GetCurrentDistance():.8f} "
        f"length_error={current - LENGTH:+.3e} "
        f"bob_position=({position.x:+.6f},{position.y:+.6f},{position.z:+.6f}) "
        f"bob_velocity=({velocity.x:+.6f},{velocity.y:+.6f},{velocity.z:+.6f}) "
        f"speed={velocity.Length():.6f}"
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
            "Build a PyChrono fixed-length pendulum using `ChLinkDistance`: `LENGTH=0.8`, `MASS=2.5`, gravity `[0,-9.81,0]`, initial bob position `[0.8,0,0]`, and `dt=0.001`. Show a dark anchor marker, a red bob, and a mutable segment guide between them, then make `--no-vis` print current length, `link_distance`, `length_error`, bob position, bob velocity, and speed."
            if strength == "precise"
            else "Can you make a small PyChrono pendulum where the bob is held at an exact fixed distance from a ground anchor? I want the anchor, bob, and length guide visible, plus a no-vis check for length error and bob velocity."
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
            + "\n```\n\nThe physical constraint is the `ChLinkDistance`; the visible segment is only an inspectable length guide that is updated from the anchor and bob positions."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the hard-constraint model explicit: `ChLinkDistance` enforces the pendulum length, the segment visual only explains the current line of action, and `--no-vis` checks both the geometric distance and the link-reported distance."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A pendulum example was implemented with a stiff force approximation and a visual rod, but I actually need an exact fixed-length PyChrono pendulum. How should I repair it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace any stiff force approximation with a real `ChLinkDistance` initialized between the bob and ground anchor.\n"
            + "- Preserve `LENGTH=0.8`, `MASS=2.5`, gravity `[0,-9.81,0]`, initial bob position `[0.8,0,0]`, and `STEP=0.001`.\n"
            + "- Keep a visible anchor sphere and red bob sphere; every physical body should have a readable visual cue.\n"
            + "- Keep the line between anchor and bob as a mutable `ChVisualShapeSegment` guide only, not the physical constraint.\n"
            + "- In `--no-vis`, require `length`, `link_distance`, `length_error`, `bob_position`, `bob_velocity`, and `speed`.\n"
            + "- Reject the repair if the length can drift significantly or if the simulation only animates a visual segment without a constraint."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch016"
    meta["manual_quality_v1_7"] = {
        "batch": "batch016_single_distance_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches created a placeholder sphere and left the distance constraint setup commented out",
            "think blocks repeated distance-link API names and used generic graph wording instead of the actual pendulum construction",
            "repair guidance needed to distinguish the exact distance constraint from visual-only segment guides and stiff force approximations",
            "reasoning domain bucket was generic instead of pendulum-specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around the anchor, bob, `ChLinkDistance`, mutable segment guide, and length-error diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the ground, anchor, bob, distance link, segment visual, and no-vis diagnostics",
            "made the repair reject force approximations, visual-only rods, and missing hard constraints",
            "preserved the two nl2code runnable Python code hashes",
            "corrected the reasoning domain bucket",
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
        "placeholder_sphere_mentions": blob.count("visible_sphere_from_graph"),
        "commented_distance_setup_mentions": blob.count("# distance.Initialize"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "visible_sphere_from_graph",
                "# distance.Initialize",
                "graph nodes should correspond",
                "`ChLinkDistance`; `ChLinkDistance`",
                "implementation-only scaffolding",
                "manual motion",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "distance_link_mentions": blob.count("ChLinkDistance"),
        "segment_visual_mentions": blob.count("ChVisualShapeSegment"),
        "length_error_mentions": blob.count("length_error"),
        "link_distance_mentions": blob.count("link_distance"),
        "bob_velocity_mentions": blob.count("bob_velocity"),
        "speed_mentions": blob.count("speed"),
        "exact_constraint_mentions": blob.count("exact") + blob.count("hard constraint"),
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
        "placeholder_sphere_mentions": mix_summary["placeholder_sphere_mentions"] != 0,
        "commented_distance_setup_mentions": mix_summary["commented_distance_setup_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "distance_link_mentions": mix_summary["distance_link_mentions"] < 20,
        "segment_visual_mentions": mix_summary["segment_visual_mentions"] < 10,
        "length_error_mentions": mix_summary["length_error_mentions"] < 15,
        "link_distance_mentions": mix_summary["link_distance_mentions"] < 10,
        "bob_velocity_mentions": mix_summary["bob_velocity_mentions"] < 10,
        "speed_mentions": mix_summary["speed_mentions"] < 10,
        "exact_constraint_mentions": mix_summary["exact_constraint_mentions"] < 10,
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
