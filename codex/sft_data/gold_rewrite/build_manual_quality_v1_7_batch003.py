#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch002.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch002.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch003.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch003.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch003_spring_damper_report.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000003_0{index}_{suffix}"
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
    return [sha1(code) for msg in record.get("messages", []) if msg.get("role") == "assistant" for code in PYTHON_RE.findall(msg.get("content", ""))]


def graph_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][1]["content"])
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
        "I have this parameterized PyChrono `ChLinkTSDA` spring-damper graph. Write the user request it represents, keeping the numbers."
        if precise
        else "I have this PyChrono `ChLinkTSDA` spring-damper graph. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request that preserves L0=0.8 m, mass=2.5 kg, k=4000 N/m, c=200 N*s/m, gravity=9.81, and step=0.001."
            if strength == "precise"
            else "Write a natural request for a visible coil spring pendulum with headless spring diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a PyChrono sketch that initializes a real `ChLinkTSDA`, attaches `ChVisualShapeSpring`, and prints spring diagnostics."
    elif family == "repair":
        action = "Repair the data by replacing rod-like visuals and missing headless metrics with a real coil TSDA and spring-force diagnostics."
    else:
        action = "Return complete runnable code using the same TSDA model in viewer and `--no-vis` paths."
    steps = [
        "Model a dynamic 2.5 kg blue bob attached to a fixed ground anchor by a `ChLinkTSDA` in a `ChSystemNSC` with gravity in -Y.",
        "Initialize the bob at `(L0,0,0)`, keep the anchor at the origin, and use `L0=0.8`, `k=4000`, `c=200`, and `step=0.001`.",
        "Use the TSDA law `F=-k(x-L0)-c*v`; judge the model with spring length, stretch, link force, bob position, and speed.",
        "Render the connector as a coil with `ChVisualShapeSpring`; a straight segment can be only a rest-length reference, not the spring visual.",
        "Keep viewer and headless paths on the same model, and make `--no-vis` print length, stretch, `spring_force`, position, and speed.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import pychrono.core as chrono

LENGTH = 0.8
MASS = 2.5
SPRING = 4000.0
DAMPING = 200.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))
    objects = {"system": system}

    ground = chrono.ChBody()
    ground.SetName("ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetName("visible_anchor_marker")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    system.AddBody(anchor_marker)

    bob = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    bob.SetName("spring_bob")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.02, 0.02, 0.02))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    system.AddBody(bob)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coil_tsda_spring_damper")
    spring.Initialize(bob, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(SPRING)
    spring.SetDampingCoefficient(DAMPING)
    spring.AddVisualShape(chrono.ChVisualShapeSpring(0.035, 90, 12))
    system.AddLink(spring)

    reference = chrono.ChBodyEasyBox(1.15 * LENGTH, 0.018, 0.018, 1000.0, True, False)
    reference.SetName("rest_length_reference")
    reference.SetFixed(True)
    reference.SetPos(vec(0.5 * LENGTH, -0.16, 0.0))
    system.AddBody(reference)

    objects.update({"ground": ground, "anchor": anchor_marker, "bob": bob, "spring": spring, "reference": reference})
    return system, objects


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    bob = objects["bob"]
    spring = objects["spring"]
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    length = spring.GetLength()
    stretch = length - LENGTH
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"api_sketch_only=True no_vis={args.no_vis} length={length:.6f} "
        f"stretch={stretch:+.6e} spring_force={spring.GetForce():+.6f} "
        f"pos=({pos.x:+.5f},{pos.y:+.5f},{pos.z:+.5f}) speed={speed:.6f}"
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
            "Please build a PyChrono stiff spring pendulum with a 2.5 kg blue bob starting at [0.8, 0, 0], gravity 9.81 m/s^2, rest length 0.8 m, stiffness 4000 N/m, damping 200 N*s/m, and step 0.001 s. Show the `ChLinkTSDA` as a coil spring and make `--no-vis` print length, stretch, spring force, bob position, and speed."
            if strength == "precise"
            else "Can you make a PyChrono spring pendulum where the bob hangs from a real `ChLinkTSDA` spring-damper? I need the connector drawn as a coil, not a straight bar, and a `--no-vis` check for length, stretch, force, position, and speed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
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
            "The connector is a physical `ChLinkTSDA`, and the coil is only its visual shape. The no-vis output checks the same spring length, stretch, force, position, and speed used by the visual model."
            if strength == "weak"
            else "The constants match the request, the spring is rendered with `ChVisualShapeSpring`, and the headless path reports TSDA length, stretch, force, position, and speed from the same model."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the physics connector as `ChLinkTSDA`; do not replace it with `ChLinkDistance` or a visual-only segment.\n"
            + "- Initialize the link between the bob and fixed ground anchor, then set rest length, spring coefficient, and damping coefficient explicitly.\n"
            + "- Attach `ChVisualShapeSpring(0.035, 90, 12)` or an equivalent coil visual to the TSDA link; use any straight bar only as a separate rest-length reference.\n"
            + "- Keep the bob dynamic under gravity and the anchor/marker/reference bodies fixed and visible.\n"
            + "- In `--no-vis`, print `length`, `stretch`, `spring_force`, bob position, and speed; reject repairs that only add a viewer visual.\n"
            + "- Re-run compile plus `--no-vis --duration 0.05` and inspect that the force/length diagnostics come from `spring.GetLength()` and `spring.GetForce()`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["quality_tier"] = "manual_quality_v1_7_batch003"
    meta["manual_quality_v1_7"] = {
        "batch": "batch003_spring_damper",
        "reviewer": "codex_self_judge",
        "fixes": [
            "made think blocks specific to TSDA spring force and coil visualization",
            "replaced generic nl2api usage sketch with runnable ChLinkTSDA and ChVisualShapeSpring construction",
            "preserved runnable nl2code Python code hashes",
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
