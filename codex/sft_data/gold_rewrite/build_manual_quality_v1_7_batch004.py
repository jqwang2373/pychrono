#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch003.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch003.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch004.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch004.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch004_contact_restitution_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000004_0{index}_{suffix}"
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
        "I have this parameterized PyChrono contact graph for a Newton-cradle comparison. Write the user request it represents, keeping the constants and diagnostics."
        if precise
        else "I have this PyChrono contact graph for a Newton-cradle-style restitution comparison. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise user request that preserves radius, spacing, launch speed, restitution values, zero gravity, zero friction, Bullet, PSOR, and row diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible restitution comparison with readable row labels and headless velocity/contact diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono API sketch that builds the four rows, materials, launch velocities, and no-vis report."
    elif family == "repair":
        action = "Repair examples that accidentally use one global contact material, because that erases the row-by-row restitution comparison."
    else:
        action = "Return complete runnable code while preserving the same physical model in the viewer and `--no-vis` path."

    steps = [
        "Use one `ChSystemNSC` with zero gravity, Bullet collision, and a PSOR iterative solver for sphere-sphere contacts.",
        "Create four z-separated rows; each row has five collision-enabled `ChBodyEasySphere` bodies with `RADIUS=0.14` and `SPACING=2.05*RADIUS`, plus a fixed visual support bar.",
        "Allocate a fresh `ChContactMaterialNSC` per row, set friction to 0, and set restitution to one of `[1.0, 0.95, 0.8, 0.1]`; do not share one global material.",
        "Initialize spheres 0-3 stationary and sphere 4 at `x=4*SPACING+0.55` with `v_x=-1.55`; the normal rebound trend follows `v_n_plus ~ -e*v_n_minus`.",
        "Render stationary spheres and incoming spheres in contrasting colors and draw row labels `e=1.00`, `e=0.95`, `e=0.80`, and `e=0.10`.",
        "Verify from the same model with `rows`, `contact_count`, `leading_vx_per_row`, `incoming_vx_per_row`, `x_range_per_row`, and `vx_range_per_row`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

RADIUS = 0.14
SPACING = 2.05 * RADIUS
DEFAULT_STEP = 7.5e-4
INCOMING_OFFSET = 0.55
INCOMING_VX = -1.55
ROWS = [
    ("e=1.00", 1.00, 0.75),
    ("e=0.95", 0.95, 0.25),
    ("e=0.80", 0.80, -0.25),
    ("e=0.10", 0.10, -0.75),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def make_contact_material(restitution):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(float(restitution))
    return material


def make_row(system, label, restitution, z):
    material = make_contact_material(restitution)
    spheres = []
    for index in range(5):
        x = index * SPACING
        vx = 0.0
        sphere_color = color(0.15, 0.38, 0.85)
        if index == 4:
            x += INCOMING_OFFSET
            vx = INCOMING_VX
            sphere_color = color(0.95, 0.72, 0.05)

        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetName(f"sphere_{label}_{index}")
        body.SetPos(vec(x, 0.5, z))
        body.SetPosDt(vec(vx, 0.0, 0.0))
        body.GetVisualShape(0).SetColor(sphere_color)
        system.AddBody(body)
        spheres.append(body)

    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetName(f"support_{label}")
    support.SetFixed(True)
    support.SetPos(vec(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "z": z, "spheres": spheres, "support": support}


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, label, restitution, z) for label, restitution, z in ROWS]
    return system, {"rows": rows}


def row_report(row):
    spheres = row["spheres"]
    leading = spheres[0]
    incoming = spheres[-1]
    xs = [sphere.GetPos().x for sphere in spheres]
    vxs = [sphere.GetPosDt().x for sphere in spheres]
    return (
        f"{row['label']} rest={row['restitution']:.2f} "
        f"leading_vx={leading.GetPosDt().x:+.4f} incoming_vx={incoming.GetPosDt().x:+.4f} "
        f"x_range=({min(xs):+.4f},{max(xs):+.4f}) "
        f"vx_range=({min(vxs):+.4f},{max(vxs):+.4f})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    reports = " | ".join(row_report(row) for row in objects["rows"])
    print(f"api_sketch_only=True no_vis={args.no_vis} rows={len(objects['rows'])} contact_count={contact_count(system)} {reports}")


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
            "Please build a PyChrono Newton-cradle restitution comparison with four parallel rows of five contact spheres. Use radius 0.14 m, spacing 2.05R, zero gravity, Bullet collision, PSOR solver, friction 0, and row restitution values 1.00, 0.95, 0.80, and 0.10. In every row, launch the fifth sphere from x=4*spacing+0.55 at vx=-1.55 m/s. Show labels for the restitution rows and make `--no-vis` print contact count, leading and incoming sphere velocities, and x/vx ranges per row."
            if strength == "precise"
            else "Can you make a PyChrono Newton-cradle-style demo that compares bouncy and less-bouncy contacts? I want four labeled rows of visible spheres, one incoming sphere per row, and a `--no-vis` summary that reports contacts and row-wise velocities so I can see how restitution changes the transfer."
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
            + "\n```\n\nThe important API choice is that each restitution row owns its own `ChContactMaterialNSC`; otherwise all rows collapse to the same contact response."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The model uses independent NSC contact materials per row, so the no-vis velocity report is tied directly to the restitution setting instead of a shared material."
            if strength == "weak"
            else "The constants match the request, the rows are visually labeled, and the headless report compares contact count plus leading/incoming sphere velocities and x/vx ranges for each restitution case."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the single shared material with `make_contact_material(e)` inside the row-construction path.\n"
            + "- For each row, call `material.SetFriction(0.0)` and `material.SetRestitution(e)` before creating that row's five `ChBodyEasySphere` bodies.\n"
            + "- Keep spheres 0-3 stationary and launch sphere 4 from `x=4*SPACING+0.55` with `vx=-1.55`; do not change the initial conditions while fixing materials.\n"
            + "- Preserve zero gravity, Bullet collision, PSOR solver settings, visible row separation, and labels `e=1.00`, `e=0.95`, `e=0.80`, `e=0.10`.\n"
            + "- In `--no-vis`, print `contact_count`, `leading_vx`, `incoming_vx`, `x_range`, and `vx_range` for every row so the repair proves the rows behave differently.\n"
            + "- Re-run the extracted Python with `--no-vis --duration 0.2`; reject a repair if all four row velocity summaries remain identical after contact."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["quality_tier"] = "manual_quality_v1_7_batch004"
    meta["manual_quality_v1_7"] = {
        "batch": "batch004_contact_restitution",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "template think blocks contained generic contact language instead of a concrete row/material construction plan",
            "nl2api sketches used one placeholder sphere and did not construct the four restitution rows",
            "repair guidance needed to explicitly prevent one global contact material",
        ],
        "fixes": [
            "rewrote all seven think blocks around NSC contact rows, row-specific materials, launch state, visuals, and no-vis diagnostics",
            "replaced nl2api placeholder sketches with runnable four-row `ChContactMaterialNSC`/`ChBodyEasySphere` construction",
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
    target_assistant = "\n".join(
        row["messages"][1]["content"]
        for row in rows
        if row.get("id") in TARGET_IDS
    )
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
        "generic_placeholder_sphere_mentions": target_assistant.count("visible_sphere_from_graph"),
        "row_specific_material_mentions": target_assistant.count("ChContactMaterialNSC"),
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
    if summary["mix"]["generic_placeholder_sphere_mentions"]:
        raise RuntimeError("generic placeholder sphere survived in batch004 target records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
