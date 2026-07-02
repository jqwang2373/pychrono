#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch017.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch017.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch018.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch018.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch018_nonlinear_user_force_replay_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000018_0{index}_{suffix}"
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
        "I have this parameter-specific PyChrono nonlinear user-force replay graph. Write the user request it represents, preserving the explicit midpoint integration, nonlinear force law, load balance, visible mass/coil/load cues, and diagnostics."
        if precise
        else "I have this PyChrono graph for a one-dimensional mass replay driven by a nonlinear user-defined force. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.5`, `MASS=1.6`, `STIFFNESS=4000`, `LOAD=80`, `q0=-0.08`, `v0=1.0`, `SOURCE_STEP=1e-5`, and display `STEP=0.001`."
            if strength == "precise"
            else "Write a natural request for a 1D nonlinear user-force replay with visible mass, coil analogue, load arrow, and headless force-balance checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the replay mass, visual coil/load cues, midpoint integrator, and no-vis force diagnostics."
    elif family == "repair":
        action = "Repair records that replace the user force with a normal built-in spring by restoring the nonlinear force law and force-balance diagnostics."
    else:
        action = "Return complete runnable code while preserving the same nonlinear user-force replay in both viewer and `--no-vis` paths."

    steps = [
        "Build a zero-gravity `ChSystemNSC` replay with fixed wall/rail/rest-marker geometry, a fixed anchor, and a visible blue mass point at `x=LENGTH+q(t)`.",
        "Advance the scalar state with an explicit midpoint integrator using `SOURCE_STEP=1e-5`, starting from `q0=-0.08` and `v0=1.0`.",
        "Use the nonlinear user force `F_user = 0.5*k*q^2 + 10*sign(v)` with `k=4000`, not a built-in linear force law.",
        "Apply the force balance `a = (LOAD - F_user)/MASS` with `LOAD=80` and `MASS=1.6`.",
        "Render the replay with a coil analogue, rail/rest marker, load arrow, and nonlinear-force indicator; the visual spring cue must not define the physics.",
        "Verify `displacement`, `x`, `velocity`, `user_force`, `load`, `total_force`, and `acceleration` diagnostics in `--no-vis`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math

import pychrono.core as chrono

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
LOAD = 80.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
SOURCE_STEP = 1.0e-5
DEFAULT_STEP = 1.0e-3
DIAGNOSTICS = ["displacement", "x", "velocity", "user_force", "load", "total_force", "acceleration"]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def sign(value):
    if value > 0.0:
        return 1.0
    if value < 0.0:
        return -1.0
    return 0.0


def user_force(displacement, velocity):
    return 0.5 * STIFFNESS * displacement * displacement + 10.0 * sign(velocity)


def acceleration(displacement, velocity):
    return (LOAD - user_force(displacement, velocity)) / MASS


def midpoint_step(displacement, velocity, step):
    accel = acceleration(displacement, velocity)
    mid_displacement = displacement + 0.5 * step * velocity
    mid_velocity = velocity + 0.5 * step * accel
    next_displacement = displacement + step * mid_velocity
    next_velocity = velocity + step * acceleration(mid_displacement, mid_velocity)
    return next_displacement, next_velocity


def helical_line(point_a, point_b, radius, resolution, turns):
    n = max(8, int(resolution))
    line = chrono.ChLinePoly(n)
    axis = point_b - point_a
    length = axis.Length()
    if length < 1.0e-12:
        for idx in range(n):
            line.SetPoint(idx, point_a)
        return line
    axis.Normalize()
    n1 = axis.GetOrthogonalVector()
    n1.Normalize()
    n2 = axis.Cross(n1)
    n2.Normalize()
    for idx in range(n):
        s = idx / (n - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = point_a + axis * (length * s)
        offset = n1 * (radius * taper * math.cos(phase)) + n2 * (radius * taper * math.sin(phase))
        line.SetPoint(idx, center + offset)
    return line


class MutableSegment:
    def __init__(self, system, name, tint, thickness=4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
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


class MutableCoil:
    def __init__(self, system):
        self.body = chrono.ChBody()
        self.body.SetName("coil_analogue_for_user_force")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(0.85, 0.18, 0.12))
        self.shape.SetThickness(2)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(helical_line(point_a, point_b, 0.055, 80, 12))
        self.body.UpdateVisualModel()


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("user_force_replay_ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    wall = chrono.ChVisualShapeBox(0.08, 0.56, 0.22)
    wall.SetColor(color(0.55, 0.56, 0.55))
    ground.AddVisualShape(wall, chrono.ChFramed(vec(0, 0, 0)))
    rail = chrono.ChVisualShapeBox(1.12, 0.020, 0.020)
    rail.SetColor(color(0.42, 0.42, 0.42))
    ground.AddVisualShape(rail, chrono.ChFramed(vec(0.56, -0.15, 0.0)))
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    anchor.SetName("fixed_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.EnableCollision(False)
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.070, 1000.0, True, False)
    mass.SetName("replayed_user_force_mass")
    mass.SetFixed(True)
    mass.EnableCollision(False)
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.14, 0.40, 0.88))
    system.AddBody(mass)

    coil = MutableCoil(system)
    load_arrow = MutableSegment(system, "constant_load_arrow", color(0.94, 0.50, 0.06), 5)
    force_bar = MutableSegment(system, "nonlinear_user_force_indicator", color(0.72, 0.10, 0.10), 5)
    return system, {"anchor": anchor, "mass": mass, "coil": coil, "load_arrow": load_arrow, "force_bar": force_bar, "q": INITIAL_DISPLACEMENT, "v": INITIAL_VELOCITY}


def update_replay(objects, displacement, velocity):
    x = LENGTH + displacement
    mass = objects["mass"]
    mass.SetPos(vec(x, 0.0, 0.0))
    mass.SetPosDt(vec(velocity, 0.0, 0.0))
    mass.UpdateVisualModel()
    anchor_pos = objects["anchor"].GetPos()
    mass_pos = mass.GetPos()
    objects["coil"].update(anchor_pos, mass_pos)
    objects["load_arrow"].update(mass_pos + vec(0.0, 0.18, 0.0), mass_pos + vec(0.28, 0.18, 0.0))
    width = max(-0.34, min(0.34, user_force(displacement, velocity) / 100.0 * 0.26))
    objects["force_bar"].update(mass_pos + vec(0.0, -0.20, 0.0), mass_pos + vec(-width, -0.20, 0.0))
    objects["q"] = displacement
    objects["v"] = velocity


def integrate(duration, display_step):
    system, objects = build_model()
    time = 0.0
    q = INITIAL_DISPLACEMENT
    v = INITIAL_VELOCITY
    update_replay(objects, q, v)
    while time < duration - 1.0e-12:
        dt = min(display_step, duration - time)
        local = 0.0
        while local < dt - 1.0e-12:
            sub = min(SOURCE_STEP, dt - local)
            q, v = midpoint_step(q, v, sub)
            local += sub
        time += dt
        update_replay(objects, q, v)
        system.DoStepDynamics(dt)
    return system, objects


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = integrate(args.duration, args.step)
    q = objects["q"]
    v = objects["v"]
    f_user = user_force(q, v)
    total = LOAD - f_user
    x = objects["mass"].GetPos().x
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"displacement={q:+.9f} x={x:+.9f} velocity={v:+.9f} "
        f"user_force={f_user:+.6f} load={LOAD:+.6f} total_force={total:+.6f} "
        f"acceleration={acceleration(q, v):+.6f}"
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
            "Write a PyChrono Cartesian user-force spring replay with `LENGTH=0.5`, `MASS=1.6`, `k=4000`, `LOAD=80`, `q0=-0.08`, `v0=1.0`, source substep `1e-5`, and display step `0.001`. The scalar state should be advanced with explicit midpoint integration using `F_user=0.5*k*q^2+10*sign(v)` and `a=(LOAD-F_user)/MASS`. Show the fixed wall, anchor, rail/rest marker, blue mass, coil analogue, load arrow, and nonlinear-force indicator, and make `--no-vis` print displacement, x, velocity, user force, load, total force, and acceleration."
            if strength == "precise"
            else "Can you make a PyChrono replay of a 1D mass driven by a nonlinear user-defined spring force, with a visible coil-like cue, load arrow, and a no-vis force-balance printout?"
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
            + "\n```\n\nThe coil is a visual replay cue. The physical scalar force comes from `F_user=0.5*k*q^2+10*sign(v)` and the explicit midpoint state update."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the replay contract explicit: the body position is driven from the scalar midpoint integration, the coil and arrows visualize the state and loads, and the no-vis path reports the nonlinear user force and force balance rather than a built-in linear spring response."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A user-force spring replay was simplified into a normal always-active spring element, so it lost the nonlinear force law and force-balance diagnostics. How should I repair it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Restore the scalar replay state `q, v` and integrate it with explicit midpoint substeps of `SOURCE_STEP=1e-5`.\n"
            + "- Restore `F_user=0.5*k*q^2+10*sign(v)` with `k=4000`; do not replace it with a normal built-in linear force law.\n"
            + "- Restore the force balance `a=(LOAD-F_user)/MASS` with `LOAD=80` and `MASS=1.6`.\n"
            + "- Keep the mass position as `x=LENGTH+q(t)` with `LENGTH=0.5`, `q0=-0.08`, and `v0=1.0`.\n"
            + "- Keep the coil, load arrow, and nonlinear-force indicator as visualization of the replay, not as the source of the scalar force.\n"
            + "- In `--no-vis`, require `displacement`, `x`, `velocity`, `user_force`, `load`, `total_force`, and `acceleration`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch018"
    meta["manual_quality_v1_7"] = {
        "batch": "batch018_nonlinear_user_force_replay",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks described a built-in linear force relation instead of the nonlinear user-force replay",
            "think blocks contained placeholder plus-count wording for constants and diagnostics",
            "nl2api sketches built a placeholder sphere and commented-out spring setup instead of the replay integrator and diagnostics",
            "repair guidance needed to distinguish the visual coil cue from the actual scalar force law",
            "reasoning domain bucket was generic instead of spring-damper specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around the scalar midpoint integration, nonlinear user force, load balance, replay visuals, and force diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the wall, anchor, mass, mutable coil cue, load arrow, force indicator, and no-vis force balance",
            "made the repair record reject normal built-in force replacements and missing nonlinear diagnostics",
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
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 2 more",
                "visible_sphere_from_graph",
                "# spring.Initialize",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
                "F = -k(x-L0) - c*v",
                "graph nodes should correspond",
                "implementation-only scaffolding",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "user_force_mentions": blob.count("user_force") + blob.count("F_user"),
        "midpoint_mentions": blob.count("midpoint"),
        "total_force_mentions": blob.count("total_force"),
        "acceleration_mentions": blob.count("acceleration"),
        "load_mentions": blob.count("LOAD") + blob.count("load"),
        "coil_mentions": blob.count("coil"),
        "load_arrow_mentions": blob.count("load arrow") + blob.count("load_arrow"),
        "source_step_mentions": blob.count("SOURCE_STEP") + blob.count("1e-5"),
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
        "user_force_mentions": mix_summary["user_force_mentions"] < 20,
        "midpoint_mentions": mix_summary["midpoint_mentions"] < 10,
        "total_force_mentions": mix_summary["total_force_mentions"] < 10,
        "acceleration_mentions": mix_summary["acceleration_mentions"] < 10,
        "load_mentions": mix_summary["load_mentions"] < 20,
        "coil_mentions": mix_summary["coil_mentions"] < 10,
        "load_arrow_mentions": mix_summary["load_arrow_mentions"] < 8,
        "source_step_mentions": mix_summary["source_step_mentions"] < 8,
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
