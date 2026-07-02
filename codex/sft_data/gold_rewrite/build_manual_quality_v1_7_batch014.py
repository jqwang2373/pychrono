#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch013.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch013.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch014.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch014.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch014_masspoint_spring_grid_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000014_0{index}_{suffix}"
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
        "I have this parameter-specific PyChrono mass-spring grid graph. Write the user request it represents, preserving the 6x4 topology, fixed side columns, spring-family counts, constants, coil visuals, and no-vis diagnostics."
        if precise
        else "I have this PyChrono graph for a rectangular mass-spring grid with fixed side columns and diagonal bracing. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `NODES_X=6`, `NODES_Y=4`, `REST=1.0`, `MASS=0.5`, `STIFFNESS=1000`, `DAMPING=5`, `STEP=0.001`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a rectangular mass-spring grid with clamped side columns, coil TSDA springs, diagonal bracing, and headless sag checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds all 24 nodes, all 68 TSDA coil springs, and the no-vis count/sag/range diagnostics."
    elif family == "repair":
        action = "Repair records that only build horizontal/vertical links or draw straight rods by restoring both diagonal spring families and `ChVisualShapeSpring` on every TSDA."
    else:
        action = "Return complete runnable code while preserving the same 6 by 4 mass-point grid in both viewer and `--no-vis` paths."

    steps = [
        "Build a `ChSystemNSC` under z-gravity with 24 visible `ChBodyEasySphere` nodes laid out as `(j*REST, i*REST, 0)`.",
        "Clamp the left and right boundary columns with `SetFixed(True)` and leave the 16 interior nodes dynamic with `MASS=0.5`.",
        "Create 20 horizontal and 18 vertical `ChLinkTSDA` connectors with rest length `REST=1.0`.",
        "Create 30 diagonal `ChLinkTSDA` connectors in both directions with rest length `sqrt(2)*REST`.",
        "Use `F=-k(l-L0)-c*dl/dt` with `STIFFNESS=1000` and `DAMPING=5`, and attach `ChVisualShapeSpring` coils to every TSDA.",
        "Verify the same model with `nodes`, `fixed_nodes`, `free_nodes`, `springs`, `center`, `free_z_range`, `spring_length_range`, and `spring_force_range`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math

import pychrono.core as chrono

NODES_X = 6
NODES_Y = 4
REST = 1.0
MASS = 0.5
STIFFNESS = 1000.0
DAMPING = 5.0
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = [
    "nodes",
    "fixed_nodes",
    "free_nodes",
    "springs",
    "center",
    "free_z_range",
    "spring_length_range",
    "spring_force_range",
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def node_index(i, j):
    return i * NODES_X + j


def make_node(i, j):
    fixed = j == 0 or j == NODES_X - 1
    body = chrono.ChBodyEasySphere(0.045 if fixed else 0.055, 1000.0, True, False)
    body.SetName(f"node_{i}_{j}_{'fixed' if fixed else 'free'}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetFixed(fixed)
    body.SetPos(vec(j * REST, i * REST, 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12) if fixed else color(0.10, 0.35, 0.90))
    return body


def add_spring(system, bodies, a, b, rest_length, family):
    spring = chrono.ChLinkTSDA()
    spring.SetName(f"{family}_{a}_{b}")
    spring.Initialize(bodies[a], bodies[b], True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 10)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))
    bodies = []
    for i in range(NODES_Y):
        for j in range(NODES_X):
            body = make_node(i, j)
            system.AddBody(body)
            bodies.append(body)

    springs = []
    for i in range(NODES_Y):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i, j + 1), REST, "horizontal"))
    for i in range(NODES_Y - 1):
        for j in range(NODES_X):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j), REST, "vertical"))
    diagonal_rest = math.sqrt(2.0) * REST
    for i in range(NODES_Y - 1):
        for j in range(NODES_X - 1):
            springs.append(add_spring(system, bodies, node_index(i, j), node_index(i + 1, j + 1), diagonal_rest, "diagonal_down_right"))
            springs.append(add_spring(system, bodies, node_index(i, j + 1), node_index(i + 1, j), diagonal_rest, "diagonal_down_left"))
    return system, {"bodies": bodies, "springs": springs}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    bodies = objects["bodies"]
    springs = objects["springs"]
    center = bodies[node_index(NODES_Y // 2, NODES_X // 2)]
    free_z = [body.GetPos().z for body in bodies if not body.IsFixed()]
    lengths = [spring.GetLength() for spring in springs]
    forces = [spring.GetForce() for spring in springs]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"nodes={len(bodies)} fixed_nodes={sum(1 for b in bodies if b.IsFixed())} "
        f"free_nodes={sum(1 for b in bodies if not b.IsFixed())} springs={len(springs)} "
        f"center=({center.GetPos().x:+.5f},{center.GetPos().y:+.5f},{center.GetPos().z:+.5f}) "
        f"free_z_range=({min(free_z):+.5f},{max(free_z):+.5f}) "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f})"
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
            "Write a PyChrono 6x4 mass-point spring grid with `REST=1.0`, `MASS=0.5`, `STIFFNESS=1000`, `DAMPING=5`, z-gravity `-9.81`, and `dt=0.001`. Fix the left and right columns, connect neighbors with 20 horizontal, 18 vertical, and 30 diagonal `ChLinkTSDA` spring-dampers, render every connector as a `ChVisualShapeSpring` coil, color fixed and free nodes differently, and make `--no-vis` print node counts, center position, free-node z range, spring length range, and spring force range."
            if strength == "precise"
            else "Can you build a PyChrono mass-spring grid with fixed left and right edges, visible point masses, coil springs in the horizontal, vertical, and diagonal directions, and a quick no-vis check for sag and spring ranges?"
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
            + "\n```\n\nThis object graph is a discrete mass-spring lattice: the spheres are the physical nodes, the TSDA links provide the spring-damper forces, and the coil shapes make each connector inspectable."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the topology explicit: 24 visible node bodies, 8 fixed boundary nodes, 16 dynamic nodes, and 68 TSDA coil spring-dampers. The no-vis path checks both structure and behavior through counts, center position, z sag range, spring lengths, and spring forces."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Preserve the 6x4 node layout and keep the left and right columns fixed, giving `fixed_nodes=8` and `free_nodes=16`.\n"
            + "- Keep all horizontal and vertical `ChLinkTSDA` springs, then add both diagonal families: down-right and down-left.\n"
            + "- Use `REST` for horizontal/vertical rest lengths and `sqrt(2)*REST` for diagonal rest lengths.\n"
            + "- Attach `ChVisualShapeSpring` to every TSDA; do not replace the springs with straight rods or visual-only line segments.\n"
            + "- In `--no-vis`, require `nodes=24`, `springs=68`, center position, `free_z_range`, `spring_length_range`, and `spring_force_range`.\n"
            + "- Reject the repair if the diagonal count is not 30 or if any physical node lacks a visible sphere."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "pychrono_demos/ports/spring_damper_masspoint_grid.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch014"
    meta["manual_quality_v1_7"] = {
        "batch": "batch014_masspoint_spring_grid",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count wording and described mesh elements instead of the actual discrete mass-spring lattice",
            "nl2api sketches built a placeholder sphere and left the TSDA setup commented out instead of constructing 24 nodes and 68 springs",
            "repair guidance did not explicitly guard the 30 diagonal springs and coil visual requirement",
            "reasoning domain bucket used a finite-element style label even though this is a discrete TSDA spring-damper grid",
            "source file metadata used the old masspoint/spring-damper order",
        ],
        "fixes": [
            "rewrote all seven think blocks around the 6x4 grid topology, clamped side columns, spring-family counts, coil visuals, and no-vis diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for all nodes, all spring families, and diagnostics",
            "made the repair record reject missing diagonals, rod-like connectors, and invisible physical nodes",
            "preserved the two nl2code runnable Python code hashes",
            "corrected the reasoning domain bucket and source file metadata",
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
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 3 more",
                "visible_sphere_from_graph",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
                "mesh, nodes/elements",
                "companion rigid bodies",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale"),
        "tsda_mentions": blob.count("ChLinkTSDA"),
        "coil_visual_mentions": blob.count("ChVisualShapeSpring"),
        "fixed_nodes_mentions": blob.count("fixed_nodes"),
        "free_z_range_mentions": blob.count("free_z_range"),
        "spring_force_range_mentions": blob.count("spring_force_range"),
        "spring_count_68_mentions": blob.count("68"),
        "diagonal_30_mentions": blob.count("30"),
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
        "commented_spring_setup_mentions": mix_summary["commented_spring_setup_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "tsda_mentions": mix_summary["tsda_mentions"] < 20,
        "coil_visual_mentions": mix_summary["coil_visual_mentions"] < 14,
        "fixed_nodes_mentions": mix_summary["fixed_nodes_mentions"] < 10,
        "free_z_range_mentions": mix_summary["free_z_range_mentions"] < 10,
        "spring_force_range_mentions": mix_summary["spring_force_range_mentions"] < 10,
        "spring_count_68_mentions": mix_summary["spring_count_68_mentions"] < 6,
        "diagonal_30_mentions": mix_summary["diagonal_30_mentions"] < 5,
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
