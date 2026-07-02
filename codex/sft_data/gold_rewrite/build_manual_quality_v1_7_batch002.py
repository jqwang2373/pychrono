#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch001.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch001.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch002.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch002.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch002_rigid_body_report.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000002_0{index}_{suffix}"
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


def graph_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source)
    if not match:
        match = JSON_RE.search(record["messages"][1]["content"])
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
        "I have this parameterized PyChrono object graph for a force-driven mass point. Write the user request it represents, keeping the numbers."
        if precise
        else "I have this PyChrono object graph for a simple force-driven mass point. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request that keeps mass=10 kg, force_x=0.001 N, x0=-0.8 m, zero gravity, and step=0.001."
            if strength == "precise"
            else "Write a natural request for a tiny force pushing a visible mass point, with stable defaults left to the assistant."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a PyChrono sketch that creates the dynamic body, `ChLoadContainer`, `ChLoadBodyForce`, rail visual, and analytic check."
    elif family == "repair":
        action = "Repair the data by replacing manual `SetPos` motion with a real body force integrated by Chrono."
    else:
        action = "Return complete runnable code using the same force-driven model in viewer and `--no-vis` paths."
    steps = [
        "Model one dynamic blue sphere in zero gravity inside `ChSystemNSC`, with a fixed gray rail only as a visual x-axis reference.",
        "Attach the physical input as `ChLoadBodyForce` inside a `ChLoadContainer`; do not drive the body by manually setting position.",
        "Use `F=m*a` with `a=FORCE_X/MASS`; expected state is `x=X0+0.5*a*t^2` and `vx=a*t`.",
        "Keep constants aligned: `MASS=10`, `FORCE_X=0.001`, `X0=-0.8`, `STEP=0.001`, and gravity `(0,0,0)`.",
        "Visualize the blue sphere, gray rail, and force direction cue; verification should print acceleration, x/vx, analytic x/vx, and errors.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

FORCE_X = 0.001
MASS = 10.0
X0 = -0.8
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    objects = {"system": system}

    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("mass_point")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(X0, 0.0, 0.0))
    system.AddBody(body)

    rail = chrono.ChBodyEasyBox(2.0, 0.02, 0.02, 1000.0, True, False)
    rail.SetName("axis_marker")
    rail.SetFixed(True)
    rail.SetPos(vec(0.0, -0.12, 0.0))
    system.AddBody(rail)

    loads = chrono.ChLoadContainer()
    force = chrono.ChLoadBodyForce(body, vec(FORCE_X, 0.0, 0.0), False, vec(0.0, 0.0, 0.0), True)
    loads.Add(force)
    system.Add(loads)

    objects.update({"body": body, "rail": rail, "loads": loads, "force": force})
    return system, objects


def analytic_state(t):
    accel = FORCE_X / MASS
    return X0 + 0.5 * accel * t * t, accel * t, accel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-12:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    expected_x, expected_vx, accel = analytic_state(system.GetChTime())
    pos = objects["body"].GetPos()
    vel = objects["body"].GetPosDt()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} accel={accel:.6e} "
        f"x={pos.x:+.9f} vx={vel.x:+.9f} expected_x={expected_x:+.9f} "
        f"expected_vx={expected_vx:+.9f} x_error={pos.x - expected_x:+.3e} "
        f"vx_error={vel.x - expected_vx:+.3e}"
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
            "Please build a PyChrono demo of a 10 kg blue sphere in zero gravity starting at x=-0.8 m, pushed by a constant +X body force of 0.001 N with a 0.001 s step. Show a gray rail/axis marker, and make `--no-vis` print acceleration, x, vx, expected x/vx, x_error, and vx_error from `F=m*a`."
            if strength == "precise"
            else "Can you make a tiny PyChrono demo where a visible free mass point is pushed along the x-axis by a small constant force? I want a simple rail for context and a `--no-vis` check against the analytic `F=m*a` motion."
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
            "The sphere is not kinematically moved; Chrono integrates a real `ChLoadBodyForce`. The no-vis path compares the simulated x/vx values with the analytic constant-acceleration solution."
            if strength == "weak"
            else "The code keeps gravity at zero, applies the requested +X body force through `ChLoadBodyForce`, and reports `x_error`/`vx_error` against `a=F/m` from the same model used by the viewer."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Remove any per-frame `SetPos`, spline replay, or manual x(t) update; that would only animate the mass.\n"
            + "- Keep the sphere dynamic, set gravity to zero, and attach `ChLoadBodyForce(body, [0.001, 0, 0], ...)` through a `ChLoadContainer`.\n"
            + "- Keep the gray rail as visualization only; it should not constrain or drive the body.\n"
            + "- Compute `a=FORCE_X/MASS`, `expected_x=X0+0.5*a*t^2`, and `expected_vx=a*t` in the no-vis path.\n"
            + "- Print `accel`, `x`, `vx`, `expected_x`, `expected_vx`, `x_error`, and `vx_error`; reject repairs that only prove the script ran.\n"
            + "- Re-run compile plus `--no-vis --duration 0.05` and check that the force model, not manual motion, produces the displacement."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["quality_tier"] = "manual_quality_v1_7_batch002"
    meta["manual_quality_v1_7"] = {
        "batch": "batch002_rigid_body",
        "reviewer": "codex_self_judge",
        "fixes": [
            "made think blocks mechanism-specific for force-driven free mass dynamics",
            "replaced generic nl2api usage sketch with ChLoadContainer and ChLoadBodyForce construction",
            "removed incorrect spring wording from the rigid-body repair record",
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
