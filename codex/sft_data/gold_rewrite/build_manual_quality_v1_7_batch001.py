#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_6/pychrono_sft_final_quality_reasoning_v1_6.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_6/pychrono_reasoning_training_mix_v1_6.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch001.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch001.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch001_pendulum_report.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000001_0{index}_{suffix}"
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
    rows = []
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
    return [sha1(code) for msg in record.get("messages", []) if msg.get("role") == "assistant" for code in PYTHON_RE.findall(msg.get("content", ""))]


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameterized PyChrono object graph. Write the specific user request it represents, keeping the numbers."
        if precise
        else "I have this PyChrono object graph. What natural user request would lead to this simulation?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a concise natural request, not an API summary; precise mode must keep COUNT=10, L=0.8 m, mass=2.5 kg, gravity=9.81, omegaInit=2.0, and step=0.001."
            if strength == "precise"
            else "Write a concise natural request that asks for a row of pendulums and lets the code choose stable defaults."
        )
    elif family == "nl2api":
        action = (
            "Return the JSON graph and a PyChrono sketch with a loop over COUNT=10 anchors, bobs, `ChLinkDistance` constraints, and guide segments."
        )
    elif family == "repair":
        action = "Repair the data by expanding the single-pendulum draft to ten repeated anchors, bobs, distance links, and guide segments."
    else:
        action = "Return complete runnable code using the same build path for viewer and `--no-vis` diagnostics."
    steps = [
        "Model ten independent point-mass pendulums in one `ChSystemNSC`, each with a fixed anchor body, a visible pivot marker, a visible bob, and one `ChLinkDistance`.",
        "Place anchor_i at `(i*L, 0, 0)` and bob_i at `((i+1)*L, 0, 0)` with bob velocity `(0, -L*omegaInit, 0)` so every initial length is exactly L.",
        "Use the constraint equation `|p_bob - p_anchor| = L`; judge correctness with max length error, min/max distance, y range, and first bob position.",
        "Use readable visualization: pale base strip, dark pivot spheres, red bobs, and mutable `ChVisualShapeSegment` guides between each anchor and bob.",
        "Keep verification headless with `--no-vis`, `--duration`, and `--step`; it should print count=10 and distance-error diagnostics, not just finish silently.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

COUNT = 10
LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
OMEGA_INIT = 2.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    objects = {"system": system, "anchors": [], "bobs": [], "links": [], "guides": []}

    base = chrono.ChBodyEasyBox(COUNT * LENGTH + 0.35, 0.035, 0.20, 1000.0, True, False)
    base.SetFixed(True)
    base.SetName("visible_base_strip")
    base.SetPos(vec(0.5 * COUNT * LENGTH, -1.03 * LENGTH, -0.075))
    system.AddBody(base)
    objects["base"] = base

    for i in range(COUNT):
        anchor_pos = vec(i * LENGTH, 0.0, 0.0)
        bob_pos = vec((i + 1) * LENGTH, 0.0, 0.0)

        anchor = chrono.ChBody()
        anchor.SetName(f"anchor_body_{i}")
        anchor.SetFixed(True)
        anchor.SetPos(anchor_pos)
        anchor.EnableCollision(False)
        system.AddBody(anchor)

        marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
        marker.SetName(f"pivot_marker_{i}")
        marker.SetFixed(True)
        marker.SetPos(anchor_pos)
        system.AddBody(marker)

        bob = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
        bob.SetName(f"bob_{i}")
        bob.SetMass(MASS)
        bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
        bob.SetPos(bob_pos)
        bob.SetLinVel(vec(0.0, -LENGTH * OMEGA_INIT, 0.0))
        system.AddBody(bob)

        link = chrono.ChLinkDistance()
        link.SetName(f"distance_constraint_{i}")
        link.Initialize(bob, anchor, False, bob_pos, anchor_pos)
        system.AddLink(link)

        guide_body = chrono.ChBody()
        guide_body.SetName(f"distance_guide_{i}")
        guide_body.SetFixed(True)
        guide_body.EnableCollision(False)
        guide = chrono.ChVisualShapeSegment()
        guide.SetMutable(True)
        guide.SetLineGeometry(chrono.ChLineSegment(anchor_pos, bob_pos))
        guide_body.AddVisualShape(guide)
        system.AddBody(guide_body)

        objects["anchors"].append(anchor)
        objects["bobs"].append(bob)
        objects["links"].append(link)
        objects["guides"].append(guide)
    return system, objects


def distance_stats(objects):
    distances = [
        (bob.GetPos() - anchor.GetPos()).Length()
        for anchor, bob in zip(objects["anchors"], objects["bobs"])
    ]
    errors = [abs(distance - LENGTH) for distance in distances]
    return max(errors), min(distances), max(distances)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
    max_error, min_distance, max_distance = distance_stats(objects)
    print(
        f"api_sketch_only=True no_vis={args.no_vis} count={len(objects['bobs'])} "
        f"max_length_error={max_error:.3e} distance_range=({min_distance:.6f},{max_distance:.6f})"
    )


if __name__ == "__main__":
    main()'''


def graph_from(record: dict[str, Any]) -> str:
    content = record["messages"][1]["content"]
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return match.group(1).strip()


def code_from(record: dict[str, Any]) -> str:
    content = record["messages"][1]["content"]
    match = PYTHON_RE.search(content)
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    rid = after["id"]
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    user = after["messages"][0]["content"]
    assistant = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(user, precise=strength == "precise")
        final = (
            "Please build a PyChrono simulation of 10 identical distance-constrained pendulums. Use length 0.8 m, mass 2.5 kg per bob, gravity 9.81 m/s^2, omegaInit=2.0, and step 0.001. Show every pivot, red bob, and distance guide, and make `--no-vis` print count, max length error, distance range, y range, and the first bob position."
            if strength == "precise"
            else "Can you make a compact PyChrono demo with ten pendulums in a row, each using a real distance constraint from its pivot to a visible red bob? I want the pivots and length guides visible, plus a `--no-vis` check that reports the constraint count and length-error range."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```"
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This script builds the ten-pendulum row from real `ChLinkDistance` constraints. The guide segments are visual aids only; the length constraint is enforced by Chrono and checked by `max_length_error` in `--no-vis`."
            if strength == "weak"
            else "The constants at the top match the requested values. Both viewer and `--no-vis` modes call the same `build_system()`, so the printed length-error diagnostics exercise the actual constrained model."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the single anchor/mass graph with a repeated 10-pendulum graph.\n"
            + "- Preserve `COUNT=10`, `LENGTH=0.8`, `MASS=2.5`, `GRAVITY=9.81`, `OMEGA_INIT=2.0`, and `STEP=0.001`.\n"
            + "- In code, loop over `i in range(COUNT)` and create `anchor_body`, `anchor_marker`, `bob`, and `ChLinkDistance` for each pendulum.\n"
            + "- Add a mutable `ChVisualShapeSegment` guide for every distance link; this is a visual guide, not a spring or a replacement for the constraint.\n"
            + "- Make `--no-vis` print `count`, `max_length_error`, `distance_range`, `y_range`, and `first_bob_position`.\n"
            + "- Re-run compile plus `--no-vis --duration 0.05`; reject the record unless `count=10` appears in the diagnostic output."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {rid}")

    meta["quality_tier"] = "manual_quality_v1_7_batch001"
    meta["manual_quality_v1_7"] = {
        "batch": "batch001_pendulum",
        "reviewer": "codex_self_judge",
        "fixes": [
            "made think blocks shorter and mechanism-specific",
            "replaced generic nl2api usage sketch with a COUNT loop over anchors, bobs, distance links, and segment guides",
            "removed incorrect spring wording from distance-constraint repair",
            "preserved runnable nl2code Python code hashes",
        ],
    }
    report = {
        "id": rid,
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
    family_counts = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    changed_code = [
        report["id"]
        for report in reports
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(family_counts),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "non_nl2api_code_hash_changes": changed_code,
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api"),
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
