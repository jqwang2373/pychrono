#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch014.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch014.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch015.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch015.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch015_symbolic_spring_force_lattice_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000015_0{index}_{suffix}"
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
        "I have this parameter-specific PyChrono symbolic lattice replay graph. Write the user request it represents, preserving the 25x4x4 node lattice, fixed first x-slice, gated symbolic connector force, constants, visible coil replay, and diagnostics."
        if precise
        else "I have this PyChrono graph for a tapered mass lattice with a symbolic spring-force gate. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `NX=25`, `NY=4`, `NZ=4`, `k=200`, `d=0.1`, `gravity_y=-9.81`, `seed=20231128`, `STEP_SIZE=0.0005`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a tapered symbolic spring-force lattice replay with visible nodes, coil-like connector replay, and headless force-gate diagnostics."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates the lattice replay, deterministic connectors, helix-line coil visuals, and no-vis force/family diagnostics."
    elif family == "repair":
        action = "Repair records that replace the symbolic gate with ordinary dynamic links or lose connector-family counts by restoring the analytic force gate and deterministic topology."
    else:
        action = "Return complete runnable code while preserving the same symbolic lattice replay in both viewer and `--no-vis` paths."

    steps = [
        "Build a `ChSystemNSC` replay of a tapered `25x4x4` lattice with 400 visible `ChBodyEasySphere` nodes.",
        "Treat the first x-slice as the fixed boundary (`fixed_nodes=16`) and the remaining 384 nodes as mass nodes in the diagnostics.",
        "Generate all 2544 deterministic connector pairs with seed `20231128` and family labels such as `x`, `x-y`, `y`, `x-z`, `z`, and `y+z`.",
        "Compute connector force analytically as `(d*delta_l_t + k*delta_l)` only when `delta_l < 0.005`; otherwise the gate returns zero.",
        "Replay the deformed shape with `ChVisualShapeLine` plus `ChLinePoly` helixes for 420 visible coil-like connector cues, not straight rods.",
        "Verify `nodes`, `fixed_nodes`, `mass_nodes`, `visible_coils`, `connectors`, `active`, `delta_range`, `max_force`, `sum_force`, `tip_mean_y`, and `families`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import random

import pychrono.core as chrono

LX = 2.0
LY = 0.2
LZ = 0.2
A_FACT = 2.0
NX = 25
NY = 4
NZ = 4
GRAVITY_Y = -9.81
MASS = 1.0 / (NX * NY * NZ)
STIFFNESS = 200.0
DAMPING = 0.5e-3 * STIFFNESS
STEP_SIZE = 5.0e-4
SAG_FINAL = 0.32
RANDOM_SEED = 20231128
VISIBLE_COIL_LIMIT = 420
DIAGNOSTICS = [
    "nodes",
    "fixed_nodes",
    "mass_nodes",
    "visible_coils",
    "connectors",
    "active",
    "delta_range",
    "max_force",
    "sum_force",
    "tip_mean_y",
    "families",
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def source_position(i, j, k):
    x_norm = i / NX
    fact = 3.0 * A_FACT ** (-x_norm * 6.0) + 1.0
    width_y = LY * fact
    return (
        LX * x_norm,
        -0.5 * width_y + width_y * j / (NY - 1),
        -0.5 * LZ + LZ * k / (NZ - 1),
    )


def replay_position(i, j, k):
    x, y, z = source_position(i, j, k)
    x_frac = i / (NX - 1)
    y_frac = j / (NY - 1) - 0.5
    z_frac = k / (NZ - 1) - 0.5
    sag = SAG_FINAL * (x_frac**1.55) * (0.86 + 0.10 * abs(y_frac) + 0.04 * abs(z_frac))
    shear = 0.035 * math.sin(math.pi * x_frac) * y_frac
    twist = 0.018 * math.sin(2.0 * math.pi * x_frac) * z_frac
    return (x + 0.018 * (x_frac**2), y - sag + shear, z + twist)


def symbolic_spring_force(delta_l, delta_l_t, stiffness, damping):
    return (damping * delta_l_t + stiffness * delta_l) if delta_l < 0.005 else 0.0


def node_index(i, j, k):
    return (i * NY + j) * NZ + k


def build_nodes(position_fn):
    return [position_fn(i, j, k) for i in range(NX) for j in range(NY) for k in range(NZ)]


def connector_pairs():
    rng = random.Random(RANDOM_SEED)
    pairs = []
    for i in range(1, NX):
        for j in range(NY):
            for k in range(NZ):
                rr = 1.0 - rng.random() * 0.05
                this = node_index(i, j, k)
                pairs.append((this, node_index(i - 1, j, k), rr, "x"))
                if j > 0:
                    pairs.append((this, node_index(i - 1, j - 1, k), rr, "x-y"))
                    pairs.append((this, node_index(i, j - 1, k), rr, "y"))
                    if k > 0:
                        pairs.append((this, node_index(i, j - 1, k - 1), rr, "y-z"))
                if j < NY - 1:
                    pairs.append((this, node_index(i - 1, j + 1, k), rr, "x+y"))
                if k > 0:
                    pairs.append((this, node_index(i - 1, j, k - 1), rr, "x-z"))
                    pairs.append((this, node_index(i, j, k - 1), rr, "z"))
                if k < NZ - 1:
                    pairs.append((this, node_index(i - 1, j, k + 1), rr, "x+z"))
                    if j > 0:
                        pairs.append((this, node_index(i, j - 1, k + 1), rr, "y+z"))
    return pairs


SOURCE_NODES = build_nodes(source_position)
REPLAY_NODES = build_nodes(replay_position)
CONNECTORS = connector_pairs()


def distance(a, b):
    return math.sqrt(sum((a[index] - b[index]) ** 2 for index in range(3)))


def connector_stats():
    active = 0
    max_force = 0.0
    sum_force = 0.0
    min_delta = 1.0e9
    max_delta = -1.0e9
    families = {}
    for a, b, rr, family in CONNECTORS:
        rest = distance(SOURCE_NODES[a], SOURCE_NODES[b])
        length = distance(REPLAY_NODES[a], REPLAY_NODES[b])
        delta = length - rest
        force = symbolic_spring_force(delta, 0.0, STIFFNESS * rr, DAMPING)
        if delta < 0.005:
            active += 1
        max_force = max(max_force, abs(force))
        sum_force += force
        min_delta = min(min_delta, delta)
        max_delta = max(max_delta, delta)
        families[family] = families.get(family, 0) + 1
    return {"active": active, "max_force": max_force, "sum_force": sum_force, "min_delta": min_delta, "max_delta": max_delta, "families": families}


def helical_line(point_a, point_b, radius, resolution, turns):
    line = chrono.ChLinePoly(max(8, int(resolution)))
    axis = point_b - point_a
    length = axis.Length()
    if length < 1.0e-12:
        for idx in range(line.GetNumPoints()):
            line.SetPoint(idx, point_a)
        return line
    axis.Normalize()
    normal1 = axis.GetOrthogonalVector()
    normal1.Normalize()
    normal2 = axis.Cross(normal1)
    normal2.Normalize()
    for idx in range(line.GetNumPoints()):
        s = idx / (line.GetNumPoints() - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = point_a + axis * (length * s)
        offset = normal1 * (radius * taper * math.cos(phase)) + normal2 * (radius * taper * math.sin(phase))
        line.SetPoint(idx, center + offset)
    return line


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, GRAVITY_Y, 0.0))
    nodes = []
    for i in range(NX):
        for j in range(NY):
            for k in range(NZ):
                idx = node_index(i, j, k)
                fixed_boundary = i == 0
                body = chrono.ChBodyEasySphere(0.022 if fixed_boundary else 0.018, 1000.0, True, False)
                body.SetName(f"node_{i}_{j}_{k}_{'fixed' if fixed_boundary else 'mass'}")
                body.SetFixed(True)
                body.EnableCollision(False)
                body.SetMass(MASS)
                body.SetPos(vec(*REPLAY_NODES[idx]))
                body.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09) if fixed_boundary else color(0.10, 0.34, 0.92))
                system.AddBody(body)
                nodes.append(body)

    coils = []
    for a, b, _rr, family in CONNECTORS[:VISIBLE_COIL_LIMIT]:
        body = chrono.ChBody()
        body.SetName(f"visible_symbolic_connector_{family}_{len(coils)}")
        body.SetFixed(True)
        body.EnableCollision(False)
        shape = chrono.ChVisualShapeLine()
        radius = 0.009 if family == "x" else 0.0075
        turns = 4.0 if family == "x" else 3.0
        shape.SetLineGeometry(helical_line(vec(*REPLAY_NODES[a]), vec(*REPLAY_NODES[b]), radius, 12, turns))
        shape.SetColor(color(0.88, 0.16, 0.08))
        shape.SetThickness(1.2)
        body.AddVisualShape(shape)
        system.AddBody(body)
        coils.append(body)
    return system, {"nodes": nodes, "coils": coils, "stats": connector_stats()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP_SIZE)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    stats = objects["stats"]
    tip_indices = [node_index(NX - 1, j, k) for j in range(NY) for k in range(NZ)]
    tip_mean_y = sum(REPLAY_NODES[idx][1] for idx in tip_indices) / len(tip_indices)
    family_text = ",".join(f"{key}:{stats['families'][key]}" for key in sorted(stats["families"]))
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"nodes={len(objects['nodes'])} fixed_nodes={NY*NZ} mass_nodes={len(objects['nodes'])-NY*NZ} "
        f"visible_coils={len(objects['coils'])} connectors={len(CONNECTORS)} active={stats['active']} "
        f"delta_range=({stats['min_delta']:+.6f},{stats['max_delta']:+.6f}) "
        f"max_force={stats['max_force']:+.6f} sum_force={stats['sum_force']:+.6f} "
        f"tip_mean_y={tip_mean_y:+.6f} families={family_text}"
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
            "Write a PyChrono symbolic spring-force lattice replay for a tapered `25x4x4` node grid. Use `k=200`, `d=0.1`, `gravity_y=-9.81`, `seed=20231128`, `STEP_SIZE=0.0005`, and `MASS=1/(NX*NY*NZ)`. Keep the first x-slice fixed, generate all 2544 deterministic connector pairs, apply `(d*delta_l_t+k*delta_l)` only when `delta_l<0.005`, replay 420 connectors as coil-like `ChVisualShapeLine` helixes, and make `--no-vis` print nodes, fixed/mass-node counts, visible coils, active gates, delta/force ranges, sum force, tip mean y, and family counts."
            if strength == "precise"
            else "Can you make a PyChrono replay of a tapered mass lattice with a symbolic spring-force gate? I want visible node spheres, coil-like connector cues instead of rods, and a no-vis report for connector counts, active gates, force ranges, family counts, and tip sag."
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
            + "\n```\n\nThe connectors are analytic symbolic-force entries, not ordinary dynamic spring links. The viewer gets coil-like helix line visuals for inspection, while `--no-vis` verifies the full connector topology and force gate."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This preserves the replay semantics: the node bodies visualize a deterministic tapered lattice, the connector force is computed analytically with the `delta_l < 0.005` gate, and the coil-like line visuals are an inspectable subset of the 2544 symbolic connectors. The no-vis path reports topology, force-gate, force-range, tip-sag, and family-count diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A symbolic lattice training example replaced the gated connector force with ordinary always-active spring links and lost the connector family counts. How should I repair it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Preserve the tapered `25x4x4` lattice and fixed first x-slice; no-vis should still report `nodes=400`, `fixed_nodes=16`, and `mass_nodes=384`.\n"
            + "- Restore deterministic connector generation with `RANDOM_SEED=20231128` and all 2544 connector entries.\n"
            + "- Keep the symbolic force law gated by `delta_l < 0.005`; do not replace it with always-active ordinary spring behavior.\n"
            + "- Preserve family labels and print the sorted family-count string in `--no-vis`.\n"
            + "- Render connector cues as coil-like `ChVisualShapeLine`/`ChLinePoly` helixes, with `visible_coils=420`, instead of straight rods.\n"
            + "- Verify `active`, `delta_range`, `max_force`, `sum_force`, `tip_mean_y`, and `families` after the repair."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch015"
    meta["manual_quality_v1_7"] = {
        "batch": "batch015_symbolic_spring_force_lattice",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used generic deformable-mesh wording instead of the actual symbolic replay topology",
            "nl2api sketches built a single placeholder sphere instead of the tapered lattice and connector diagnostics",
            "answers blurred the analytic force gate with ordinary always-active spring behavior",
            "repair guidance did not explicitly protect deterministic connector-family counts and the visible helix replay",
            "reasoning domain bucket used an unrelated deformable-mesh label",
        ],
        "fixes": [
            "rewrote all seven think blocks around the 25x4x4 lattice, fixed x-slice, 2544 connector pairs, force gate, helix-line visuals, and diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the replay nodes, connector families, visible coil cues, and no-vis force statistics",
            "made the repair record reject missing connector families, always-active spring replacements, straight rods, and missing force-gate diagnostics",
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 6 more",
                "plus 7 more",
                "visible_sphere_from_graph",
                "mesh, nodes/elements",
                "companion rigid bodies",
                "ordinary TSDA",
                "ChLinkTSDA",
                "ChVisualShapeSpring",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count("fea_ancf_ale"),
        "gate_mentions": blob.count("delta_l < 0.005") + blob.count("delta_l<0.005"),
        "connector_count_mentions": blob.count("2544"),
        "visible_coils_mentions": blob.count("visible_coils"),
        "ch_line_poly_mentions": blob.count("ChLinePoly"),
        "ch_visual_shape_line_mentions": blob.count("ChVisualShapeLine"),
        "family_mentions": blob.count("families"),
        "tip_mean_y_mentions": blob.count("tip_mean_y"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "gate_mentions": mix_summary["gate_mentions"] < 10,
        "connector_count_mentions": mix_summary["connector_count_mentions"] < 10,
        "visible_coils_mentions": mix_summary["visible_coils_mentions"] < 10,
        "ch_line_poly_mentions": mix_summary["ch_line_poly_mentions"] < 8,
        "ch_visual_shape_line_mentions": mix_summary["ch_visual_shape_line_mentions"] < 8,
        "family_mentions": mix_summary["family_mentions"] < 20,
        "tip_mean_y_mentions": mix_summary["tip_mean_y_mentions"] < 10,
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
