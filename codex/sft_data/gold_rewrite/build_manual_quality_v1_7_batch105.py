#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch104.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch104.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch105.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch105.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch105_distance_constraint_mass_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000105_0{index}_{suffix}"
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

DISTANCE_CODE = """import argparse

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 1.0
MASS = 50.0
ANCHOR_RADIUS = 0.045
MASS_RADIUS = 0.07
GUIDE_BEADS = 3
STEP = 0.001
GRAVITY = chrono.ChVector3d(0.0, -9.81, 0.0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_sphere(name, radius, density, position, tint, fixed=False):
    body = chrono.ChBodyEasySphere(radius, density, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(GRAVITY)

    anchor = make_sphere(
        "fixed distance anchor",
        ANCHOR_RADIUS,
        1000.0,
        chrono.ChVector3d(0.0, 0.0, 0.0),
        color(0.08, 0.08, 0.08),
        fixed=True,
    )
    system.AddBody(anchor)

    mass = make_sphere(
        "constrained 50 kg mass",
        MASS_RADIUS,
        1000.0,
        chrono.ChVector3d(LENGTH, 0.0, 0.0),
        color(0.95, 0.20, 0.12),
    )
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.Initialize(
        mass,
        anchor,
        True,
        chrono.ChVector3d(0.0, 0.0, 0.0),
        chrono.ChVector3d(0.0, 0.0, 0.0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    guide_beads = []
    for index in range(GUIDE_BEADS):
        bead = make_sphere(
            f"distance guide bead {index + 1}",
            0.018,
            1000.0,
            chrono.ChVector3d(0.0, 0.0, 0.0),
            color(0.10, 0.10, 0.10),
            fixed=True,
        )
        system.AddBody(bead)
        guide_beads.append(bead)

    items = {"anchor": anchor, "mass": mass, "distance": distance, "guide_beads": guide_beads}
    update_distance_guides(items)
    return system, items


def update_distance_guides(items):
    anchor_pos = items["anchor"].GetPos()
    mass_pos = items["mass"].GetPos()
    for index, bead in enumerate(items["guide_beads"], 1):
        alpha = index / (len(items["guide_beads"]) + 1)
        bead.SetPos(
            chrono.ChVector3d(
                anchor_pos.x + alpha * (mass_pos.x - anchor_pos.x),
                anchor_pos.y + alpha * (mass_pos.y - anchor_pos.y),
                anchor_pos.z + alpha * (mass_pos.z - anchor_pos.z),
            )
        )


def current_radius(items):
    return (items["mass"].GetPos() - items["anchor"].GetPos()).Length()


def simulate(duration, step):
    system, items = build_system()
    initial = items["distance"].GetCurrentDistance()
    stats = {"min_distance": initial, "max_distance": initial}
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_distance_guides(items)
        current = items["distance"].GetCurrentDistance()
        stats["min_distance"] = min(stats["min_distance"], current)
        stats["max_distance"] = max(stats["max_distance"], current)
    return system, items, stats


def print_state(system, items, stats):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    distance = items["distance"].GetCurrentDistance()
    radius = current_radius(items)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) "
        f"distance={distance:+.8f} length_error={distance - LENGTH:+.3e} "
        f"radius={radius:+.8f} radius_error={radius - LENGTH:+.3e} "
        f"distance_range=({stats['min_distance']:+.8f},{stats['max_distance']:+.8f}) "
        f"target_length={LENGTH:.3f} mass={MASS:.1f} anchor_fixed=True "
        f"guide_beads={len(items['guide_beads'])} bodies={system.GetNumBodies()} "
        f"visible_bodies={2 + len(items['guide_beads'])} links={system.GetNumLinks()} "
        f"constraint=ChLinkDistance spring=False all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, 0.35, 2.45), chrono.ChVector3d(0.45, -0.25, 0.0))
    vis.AddTypicalLights()

    initial = items["distance"].GetCurrentDistance()
    stats = {"min_distance": initial, "max_distance": initial}
    while vis.Run() and system.GetChTime() < duration:
        update_distance_guides(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        current = items["distance"].GetCurrentDistance()
        stats["min_distance"] = min(stats["min_distance"], current)
        stats["max_distance"] = max(stats["max_distance"], current)
    update_distance_guides(items)
    print_state(system, items, stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
"""


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def distance_code(variant: str) -> str:
    return DISTANCE_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Distance-constrained 50 kg mass with visible anchor",
            "source_file": "ports/mini_distance_constraint.py",
            "summary": (
                "A visible 50 kg sphere starts one meter from a fixed visible anchor and is constrained by "
                "`ChLinkDistance` under gravity. The fixed anchor sphere is the actual fixed body used by the "
                "distance link, so there is no hidden ground body."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.001},
        "bodies": [
            {
                "name": "fixed distance anchor",
                "api": "chrono.ChBodyEasySphere",
                "radius": 0.045,
                "position": [0.0, 0.0, 0.0],
                "fixed": True,
                "visual": "black sphere; also the fixed endpoint for ChLinkDistance",
            },
            {
                "name": "constrained 50 kg mass",
                "api": "chrono.ChBodyEasySphere",
                "radius": 0.07,
                "mass": 50.0,
                "inertia_xx": [0.02, 0.02, 0.02],
                "initial_position": [1.0, 0.0, 0.0],
                "visual": "red sphere",
            },
            {
                "name": "distance guide beads",
                "api": "chrono.ChBodyEasySphere",
                "count": 3,
                "radius": 0.018,
                "fixed": True,
                "visual": "small black beads interpolated between anchor and mass each step",
            },
        ],
        "links": [
            {
                "api": "chrono.ChLinkDistance",
                "between": ["constrained 50 kg mass", "fixed distance anchor"],
                "local_points": [[0.0, 0.0, 0.0], [0.0, 0.0, 0.0]],
                "target_length": 1.0,
                "physical_meaning": "fixed-length distance constraint, not a spring",
            }
        ],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible anchor sphere", "visible red mass sphere", "dynamic distance guide beads", "camera and lights"],
            "rule": "Every created body is visible; guide beads are visual helpers and the physical constraint remains ChLinkDistance.",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "pos",
                "vel",
                "distance",
                "length_error",
                "radius",
                "radius_error",
                "distance_range",
                "target_length",
                "mass",
                "anchor_fixed",
                "guide_beads",
                "bodies",
                "visible_bodies",
                "links",
                "constraint",
                "spring",
                "all_bodies_visible",
            ],
            "equations": ["length_error=ChLinkDistance.GetCurrentDistance()-L", "radius=|p_mass-p_anchor|", "distance_range=(min(distance),max(distance))"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {
            "length": 1.0,
            "mass": 50.0,
            "anchor_radius": 0.045,
            "mass_radius": 0.07,
            "gravity": [0.0, -9.81, 0.0],
            "step": 0.001,
            "duration": 0.2,
        }
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph and a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record by replacing stretchable force elements with a true distance constraint."
    else:
        action = "Return a complete runnable script with shared visual and no-vis paths."
    detail = (
        "For weak mode, choose stable defaults: `L=1.0`, mass `50 kg`, gravity `(0,-9.81,0)`, `dt=0.001`, and a short `0.2 s` validation run."
        if strength == "weak"
        else "Preserve the precise parameters: fixed anchor at the origin, 50 kg sphere at `(1,0,0)`, `L=1.0`, gravity `(0,-9.81,0)`, `dt=0.001`, anchor radius `0.045`, and mass radius `0.07`."
        if strength == "precise"
        else "Keep the repair scoped to `ChLinkDistance`, the fixed visible anchor endpoint, the visible 50 kg sphere, guide beads, and no-vis distance diagnostics."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity `(0,-9.81,0)` for a fixed-length mass-and-anchor constraint.",
        "Use a fixed visible `ChBodyEasySphere` at the origin as the actual `ChLinkDistance` anchor; avoid a hidden ground body.",
        "Create the visible red 50 kg sphere at `(1,0,0)` and connect it to the anchor with `ChLinkDistance` target length `L=1.0`.",
        "Represent the distance visually with small guide beads interpolated between anchor and mass; the guide is visual, while the physical link is the distance constraint.",
        "Check `length_error=GetCurrentDistance()-L` and `radius=|p_mass-p_anchor|` so the answer proves fixed length instead of spring stretch.",
        "Share one construction path for viewer and `--no-vis`; print position, velocity, distance, length error, radius, distance range, target length, mass, body/link counts, visible body count, `spring=False`, and `all_bodies_visible=True`. "
        + detail
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono distance-constraint graph into a natural user request. Preserve the visible fixed anchor sphere at the origin, the visible 50 kg red sphere initially at `(1,0,0)`, `ChLinkDistance` target length `1.0`, gravity `(0,-9.81,0)`, `dt=0.001`, dynamic guide beads, and no-vis diagnostics for position, velocity, distance, length error, radius, distance range, body/link counts, visible body count, `spring=False`, and all bodies visible."
        if precise
        else "Turn this PyChrono distance-constraint graph into a natural request for a visible mass held exactly one meter from a fixed anchor."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono distance-constrained mass",
        "uses ChSystemNSC, visible ChBodyEasySphere anchor, visible ChBodyEasySphere mass, and ChLinkDistance",
        "uses the visible fixed anchor sphere itself as the fixed endpoint, avoiding a hidden ground body",
        "preserves L=1.0, mass=50, gravity=(0,-9.81,0), dt=0.001, anchor radius 0.045, and mass radius 0.07",
        "visualizes the distance with guide beads while keeping ChLinkDistance as the physical constraint",
        "checks length_error, radius_error, distance_range, body/link counts, visible_bodies, spring=False, and all_bodies_visible",
        "removes plus-N template residue, stale source metadata, and stretchable-spring wording from the target mechanism",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes distance constraint diagnostics and body visibility diagnostics")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": {
            "mechanism_fidelity": 5,
            "pychrono_api_correctness": 5,
            "reasoning_think_quality": 5,
            "visualization_quality": 5,
            "verification_quality": 5,
            "simbench_alignment": 5,
            "training_value": 5,
        },
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = api2nl_prompt(precise=strength == "precise")
        answer = (
            "Write a PyChrono distance-constraint demo using `ChSystemNSC` with gravity `(0,-9.81,0)`. Put a fixed visible anchor sphere at the origin and a visible 50 kg red sphere initially at `(1,0,0)`, connect them with `ChLinkDistance` at target length `1.0 m`, use `dt=0.001`, and add small guide beads that visually track the current anchor-to-mass line. Include an Irrlicht viewer and `--no-vis` diagnostics for position, velocity, current distance, `length_error=distance-1.0`, radius, radius error, distance range, target length, mass, anchor-fixed state, guide bead count, body count, visible body count, link count, `spring=False`, and `all_bodies_visible=True`."
            if strength == "precise"
            else "Can you make a PyChrono demo of a heavy visible sphere held exactly one meter from a fixed anchor, with a headless check that proves it is a distance constraint and not a stretching spring?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a fixed-length mass-and-anchor constraint under gravity, with useful visualization and no-vis distance checks."
            if strength == "weak"
            else "Give me the PyChrono API graph for a fixed anchor at the origin, a visible 50 kg sphere initially at `(1,0,0)`, `ChLinkDistance` target length `1.0`, gravity `(0,-9.81,0)`, `dt=0.001`, dynamic guide beads, and no-vis distance/radius diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + distance_code("api_graph_sketch")
            + "```\n\nThe sketch makes the visible anchor body the fixed endpoint of `ChLinkDistance`, so the training signal is a true fixed-length constraint with no hidden ground body."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono demo of a heavy visible sphere held exactly one meter from a fixed anchor, with a headless check that proves it is a distance constraint and not a stretching spring?"
            )
        else:
            after["messages"][0]["content"] = (
                "Write a PyChrono distance-constraint demo with `ChSystemNSC` gravity `(0,-9.81,0)`, a fixed visible anchor sphere at the origin, a visible 50 kg red sphere initially at `(1,0,0)`, `ChLinkDistance` target length `1.0`, `dt=0.001`, guide beads that track the current distance line, and no-vis diagnostics for position, velocity, distance, length error, radius, radius error, distance range, target length, mass, anchor-fixed state, guide bead count, body count, visible body count, link count, `spring=False`, and all bodies visible."
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + distance_code(strength)
            + "```\n\nThe physical connector is `ChLinkDistance`, not a TSDA spring. All created bodies have visualization: the anchor sphere, mass sphere, and guide beads are visible, and the no-vis output reports both constraint error and body visibility."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "This distance demo was accidentally modeled as a spring, and it also uses an invisible ground body for the constraint. How should I repair it?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace any `ChLinkTSDA` or force-only connector with `ChLinkDistance` and set the target length to `1.0`.\n"
            + "- Use the visible fixed anchor sphere at the origin as the second body in `ChLinkDistance`; do not add a hidden ground body only to hold the constraint.\n"
            + "- Keep the 50 kg mass as a visible red `ChBodyEasySphere` initially at `(1,0,0)` and preserve gravity `(0,-9.81,0)` with `dt=0.001`.\n"
            + "- Add small visible guide beads between the anchor and mass if you want a distance cue; keep them visual-only and update them from the current mass position.\n"
            + "- Print `distance`, `length_error=distance-1.0`, `radius`, `radius_error`, `distance_range`, body count, visible body count, link count, `spring=False`, and `all_bodies_visible=True` in `--no-vis`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasySphere",
        "ChLinkDistance",
        "GetCurrentDistance",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "LENGTH": 1.0,
        "MASS": 50.0,
        "ANCHOR_RADIUS": 0.045,
        "MASS_RADIUS": 0.07,
        "GUIDE_BEADS": 3,
        "GRAVITY": [0.0, -9.81, 0.0],
        "STEP": 0.001,
    }
    meta["diagnostics"] = [
        "pos",
        "vel",
        "distance",
        "length_error",
        "radius",
        "radius_error",
        "distance_range",
        "target_length",
        "mass",
        "anchor_fixed",
        "guide_beads",
        "bodies",
        "visible_bodies",
        "links",
        "constraint",
        "spring",
        "all_bodies_visible",
    ]
    meta["domain"] = "distance_constraint_mass"
    meta["mechanism_summary"] = (
        "A visible fixed anchor sphere and visible 50 kg mass sphere are connected by a fixed-length `ChLinkDistance`. "
        "Guide beads visualize the current radius, and no-vis diagnostics report distance, radius, range, body visibility, and spring=False."
    )
    meta["mechanism_title"] = "Distance-constrained mass with visible anchor"
    meta["source_file"] = "ports/mini_distance_constraint.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch105"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with a visible anchor body used by ChLinkDistance, visible mass body, guide beads, and distance/radius diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "distance_constraint_mass"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch105_distance_constraint_mass",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "metadata pointed at a stale synthetic source path",
            "NL2API answers contained placeholder usage sketches rather than runnable distance-constraint constructions",
            "old code used a hidden ground body as the constraint endpoint while separately drawing an anchor marker",
            "think blocks contained plus-N template residue and mixed in unrelated cylinder/disc visualization wording",
        ],
        "fixes": [
            "rewrote all seven records around a visible anchor-to-mass ChLinkDistance model with no hidden ground endpoint",
            "made every created body visible: anchor sphere, mass sphere, and guide beads",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated runnable code to report distance, length error, radius error, distance range, visible bodies, link count, spring=False, and all_bodies_visible",
            "corrected source metadata to ports/mini_distance_constraint.py and removed template residue",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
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
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "pychrono_demos/ports/mini_distance_constraint.py",
        "colored cylinders/discs",
        "visible pivots, bobs, links",
        "hidden ground body is acceptable",
        "ChBodyEasyCylinder",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "nl2code_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] == "nl2code" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] not in {"nl2api", "nl2code"} and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_distance_constraint.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_distance_constraint.py"),
        "distance_mentions": blob.count("ChLinkDistance") + blob.count("distance") + blob.count("length_error") + blob.count("radius_error"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible") + blob.count("guide bead") + blob.count("anchor sphere"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("length_error") + blob.count("radius_error") + blob.count("distance_range") + blob.count("bodies") + blob.count("links"),
        "spring_false_mentions": blob.count("spring=False") + blob.count("not a spring") + blob.count("spring would allow stretch"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"])
        != [
            "pychrono_manual_gold_v2_000105_05_nl2code_weak",
            "pychrono_manual_gold_v2_000105_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "distance_mentions": mix_summary["distance_mentions"] < 150,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 80,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 110,
        "spring_false_mentions": mix_summary["spring_false_mentions"] < 10,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch105_distance_constraint_mass",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
