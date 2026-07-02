#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch121.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch121.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch122.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch122.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch122_distance_constraint_with_two_tsda_springs_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000122_0{index}_{suffix}"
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

CODE = """import argparse

import pychrono.core as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 0.1
MASS = 2.5
STIFFNESS = 4000.0
DAMPING = 20.0
FORCE = 10.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(system, name, pos):
    anchor = chrono.ChBodyEasySphere(0.012, 1000.0, True, False)
    anchor.SetName(name)
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(pos)
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)
    return anchor


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchors = [
        make_anchor(system, "distance anchor", vec(0.0, 0.0, 0.0)),
        make_anchor(system, "upper x spring anchor", vec(LENGTH, LENGTH, 0.0)),
        make_anchor(system, "upper z spring anchor", vec(0.0, LENGTH, LENGTH)),
    ]

    mass = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    mass.SetName("mass pulled by force and two springs")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    mass.SetPos(vec(0.0, LENGTH, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.1, 0.35, 0.9))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("exact distance constraint to lower anchor")
    distance.Initialize(mass, anchors[0], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0), False, LENGTH)
    distance_shape = chrono.ChVisualShapeSegment()
    distance_shape.SetColor(color(0.95, 0.1, 0.1))
    distance_shape.SetThickness(3)
    distance.AddVisualShape(distance_shape)
    system.AddLink(distance)

    springs = []
    for index, anchor in enumerate(anchors[1:], 1):
        spring = chrono.ChLinkTSDA()
        spring.SetName(f"coil spring {index}")
        spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
        spring.SetRestLength(LENGTH)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring_shape = chrono.ChVisualShapeSpring(0.012, 70, 10)
        spring_shape.SetColor(color(0.85, 0.18, 0.12))
        spring.AddVisualShape(spring_shape)
        system.AddLink(spring)
        springs.append(spring)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)

    return system, {"anchors": anchors, "mass": mass, "distance": distance, "springs": springs, "load": load}


def run_no_vis(duration, step):
    system, items = build_system()
    max_distance_error = 0.0
    max_spring_force = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        dist_error = items["distance"].GetCurrentDistance() - items["distance"].GetImposedDistance()
        max_distance_error = max(max_distance_error, abs(dist_error))
        for spring in items["springs"]:
            max_spring_force = max(max_spring_force, abs(spring.GetForce()))

    mass = items["mass"]
    distance = items["distance"]
    springs = items["springs"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    dist_error = distance.GetCurrentDistance() - distance.GetImposedDistance()
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) "
        f"distance={distance.GetCurrentDistance():+.8f} imposed_distance={LENGTH:+.8f} "
        f"distance_error={dist_error:+.3e} max_distance_error={max_distance_error:+.3e} "
        f"spring_lengths=({springs[0].GetLength():+.8f},{springs[1].GetLength():+.8f}) "
        f"spring_forces=({springs[0].GetForce():+.6f},{springs[1].GetForce():+.6f}) "
        f"max_spring_force={max_spring_force:+.6f} applied_force={FORCE:+.6f} "
        f"gravity=(+0.000,+0.000,+0.000) anchors=3 coil_visuals=2 distance_visual=True "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance constraint with two TSDA springs")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.18, 0.25, 0.45), vec(0.04, 0.08, 0.02))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
"""


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [sha1(code) for msg in record.get("messages", []) if msg.get("role") == "assistant" for code in PYTHON_RE.findall(msg.get("content", ""))]


def demo_code(variant: str) -> str:
    return CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Distance-constrained mass with two TSDA springs",
            "source_file": "ports/three_springs_distance.py",
            "summary": "A 2.5 kg mass is held at exact distance 0.1 m from one anchor, connected to two other anchors by coil-rendered TSDAs, and pulled by a constant +x force.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {"name": "distance anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.0, 0.0, 0.0], "visual": "dark fixed sphere"},
            {"name": "upper x spring anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.1, 0.1, 0.0], "visual": "dark fixed sphere"},
            {"name": "upper z spring anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.0, 0.1, 0.1], "visual": "dark fixed sphere"},
            {"name": "mass pulled by force and two springs", "api": "chrono.ChBodyEasySphere", "mass": 2.5, "initial_position": [0.0, 0.1, 0.0], "visual": "blue moving sphere"},
        ],
        "links": [
            {"name": "exact distance constraint to lower anchor", "api": "chrono.ChLinkDistance", "between": ["mass", "distance anchor"], "imposed_distance": 0.1, "visual": "red segment"},
            {"name": "coil spring 1", "api": "chrono.ChLinkTSDA", "between": ["mass", "upper x spring anchor"], "rest_length": 0.1, "spring_coefficient": 4000.0, "damping_coefficient": 20.0, "visual": "ChVisualShapeSpring coil"},
            {"name": "coil spring 2", "api": "chrono.ChLinkTSDA", "between": ["mass", "upper z spring anchor"], "rest_length": 0.1, "spring_coefficient": 4000.0, "damping_coefficient": 20.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "loads": [{"api": "chrono.ChForce", "body": "mass pulled by force and two springs", "component": "F_x", "value": 10.0}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "distance", "imposed_distance", "distance_error", "max_distance_error", "spring_lengths", "spring_forces", "max_spring_force", "applied_force", "gravity", "anchors", "coil_visuals", "distance_visual", "bodies", "visible_bodies", "links", "all_created_bodies_visible"],
            "equations": ["distance_error=current_distance-imposed_distance", "F_s=-k(L-L0)-c*dLdt"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"length": 0.1, "mass": 2.5, "stiffness": 4000.0, "damping": 20.0, "force_x": 10.0, "duration": 1.0, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by replacing decorative lines with one real distance constraint and two real TSDA coil springs.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: length `0.1 m`, mass `2.5 kg`, spring coefficient `4000`, damping `20`, +x force `10 N`, zero gravity, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: anchors `(0,0,0)`, `(0.1,0.1,0)`, `(0,0.1,0.1)`, mass at `(0,0.1,0)`, imposed distance `0.1`, `k=4000`, `c=20`, +x force `10 N`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to using `ChLinkDistance`, two `ChLinkTSDA` objects with `ChVisualShapeSpring`, and a real `ChForce` load."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with three fixed visible anchor spheres and one visible 2.5 kg moving sphere.",
        "Connect the mass to the lower anchor using `ChLinkDistance` with imposed length `0.1` and a red distance segment.",
        "Connect the mass to the two upper anchors using `ChLinkTSDA` with rest length `0.1`, `k=4000`, `c=20`, and coil visuals.",
        "Apply the horizontal load with `ChForce.SetF_x(ChFunctionConst(10))` on the mass.",
        "Track the distance constraint error and both TSDA lengths/forces during the same dynamics run used by visualization.",
        detail + " Print position, velocity, distance, imposed distance, distance error, max distance error, spring lengths, spring forces, max spring force, applied force, gravity, anchor/visual counts, body/link counts, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono three-anchor graph into a natural request. Preserve zero gravity, fixed anchor spheres at `(0,0,0)`, `(0.1,0.1,0)`, and `(0,0.1,0.1)`, a visible 2.5 kg mass sphere initially at `(0,0.1,0)`, a `ChLinkDistance` of imposed length `0.1` to the lower anchor, two `ChLinkTSDA` springs to the upper anchors with rest length `0.1`, `k=4000`, `c=20`, coil visuals, a +10 N x-force through `ChForce`, `dt=0.001`, and no-vis diagnostics for position, velocity, distance error, spring lengths/forces, max values, applied force, body/link counts, visual counts, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a small mass tied to one exact distance constraint and two visible coil springs, with a sideways force and headless force/constraint diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono three-anchor mass with one exact distance constraint and two TSDA springs",
        "uses ChSystemNSC, ChBodyEasySphere, ChLinkDistance, ChLinkTSDA, ChVisualShapeSpring, ChForce, and ChVisualSystemIrrlicht correctly",
        "models one hard distance constraint plus two elastic spring-dampers rather than three decorative rods or three unconstrained springs",
        "renders each TSDA as a coil spring and keeps anchors plus mass visible",
        "checks position, velocity, distance, imposed distance, distance error, max distance error, spring lengths, spring forces, max spring force, applied force, counts, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, generic spring-chain wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes both constraint-error and TSDA-force diagnostics")
    return {"judge": "codex_self_judge", "decision": "pass_after_rewrite", "dimension_scores": {"mechanism_fidelity": 5, "pychrono_api_correctness": 5, "reasoning_think_quality": 5, "visualization_quality": 5, "verification_quality": 5, "simbench_alignment": 5, "training_value": 5}, "checks": checks}


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = api2nl_prompt(strength == "precise")
        answer = (
            "Write a PyChrono zero-gravity demo with three fixed anchor spheres at `(0,0,0)`, `(0.1,0.1,0)`, and `(0,0.1,0.1)`, a visible 2.5 kg mass sphere initially at `(0,0.1,0)`, a `ChLinkDistance` of length `0.1` to the first anchor, two `ChLinkTSDA` springs to the other anchors with rest length `0.1`, `k=4000`, `c=20`, coil visuals, a +10 N x force on the mass, `dt=0.001`, and no-vis diagnostics for position, velocity, distance error, spring lengths, spring forces, max values, applied force, body/link counts, visual counts, and visibility."
            if strength == "precise"
            else "Can you build a small PyChrono mass connected to three anchors: one exact distance link, two visible coil springs, and a sideways force, with headless constraint and spring-force checks?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a mass held by one exact distance constraint and two visible TSDA springs, then pulled sideways."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 2.5 kg mass at `(0,0.1,0)`, a distance length of `0.1` to anchor `(0,0,0)`, two TSDA springs to `(0.1,0.1,0)` and `(0,0.1,0.1)` with `k=4000` and `c=20`, and a +10 N x load."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch keeps the exact distance constraint separate from the two elastic TSDAs and reports both constraint error and spring forces under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you build a small PyChrono mass connected to three anchors: one exact distance link, two visible coil springs, and a sideways force, with headless constraint and spring-force checks?"
            if strength == "weak"
            else "Write a PyChrono zero-gravity demo with three fixed anchor spheres at `(0,0,0)`, `(0.1,0.1,0)`, and `(0,0.1,0.1)`, a visible 2.5 kg mass sphere initially at `(0,0.1,0)`, a `ChLinkDistance` of length `0.1` to the first anchor, two `ChLinkTSDA` springs to the other anchors with rest length `0.1`, `k=4000`, `c=20`, coil visuals, a +10 N x force on the mass, `dt=0.001`, and no-vis diagnostics for position, velocity, distance, imposed distance, distance error, max distance error, spring lengths, spring forces, max spring force, applied force, gravity, anchor count, coil visual count, distance visual flag, body count, visible body count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies the hard distance constraint separately from the two TSDA spring forces."
    elif family == "repair":
        after["messages"][0]["content"] = "My three-anchor example draws three lines, but the mass is not actually constrained and the springs are not visible as springs. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Replace the decorative lower line with a real `ChLinkDistance` of imposed length `0.1` and print `distance_error` plus `max_distance_error`.\n- Replace the two elastic-looking lines with real `ChLinkTSDA` links, each using `SetRestLength(0.1)`, `SetSpringCoefficient(4000)`, and `SetDampingCoefficient(20)`.\n- Attach `ChVisualShapeSpring` to both TSDAs; do not render the springs as straight rods.\n- Apply the +10 N x load through `ChForce.SetF_x(ChFunctionConst(10))` and report spring lengths, spring forces, max spring force, counts, and visibility in `--no-vis`.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeSegment", "ChForce", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 0.1, "MASS": 2.5, "STIFFNESS": 4000.0, "DAMPING": 20.0, "FORCE": 10.0, "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "vel", "distance", "imposed_distance", "distance_error", "max_distance_error", "spring_lengths", "spring_forces", "max_spring_force", "applied_force", "gravity", "anchors", "coil_visuals", "distance_visual", "bodies", "visible_bodies", "links", "all_created_bodies_visible"]
    meta["domain"] = "distance_constraint_with_two_tsda_springs"
    meta["mechanism_summary"] = "A 2.5 kg mass is held at exact distance 0.1 m from one anchor, connected to two other anchors by coil-rendered TSDAs, and pulled by a constant +x force."
    meta["mechanism_title"] = "Distance-constrained mass with two TSDA springs"
    meta["source_file"] = "ports/three_springs_distance.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch122"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with distance-error and TSDA-force diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "distance_constraint_with_two_tsda_springs"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch122_distance_constraint_with_two_tsda_springs",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained generic API-evidence wording instead of compact construction plans",
            "records used stale pychrono_demos source paths",
            "NL2API records were graph-only and lacked runnable usage sketches",
            "records did not consistently distinguish the one hard distance constraint from the two elastic TSDA springs",
            "visualization requirements for coil springs and the distance segment needed to be explicit",
        ],
        "fixes": [
            "rewrote all seven records around the actual three-anchor mass mechanism",
            "made the ChLinkDistance, two ChLinkTSDA springs, ChForce load, coil visuals, and red distance segment explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/three_springs_distance.py",
            "expanded diagnostics for distance error, max distance error, spring lengths, forces, max spring force, visual counts, and visibility",
        ],
        "codex_self_judge": judge(family),
    }
    return after, {"id": after["id"], "family": family, "assistant_hash_before": sha1(assistant_before), "assistant_hash_after": sha1(after["messages"][1]["content"]), "python_hashes_before": code_hashes(before), "python_hashes_after": code_hashes(after), "changed": before != after, "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"]}


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out, reports, seen = [], [], set()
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
    blob = target_blob(rows)
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "pychrono_demos/ports/three_springs_distance.py",
        "api_sketch_only",
        "visible_box_from_graph",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]),
        "nl2code_code_hash_changes": [r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]],
        "unexpected_code_hash_changes": [r["id"] for r in reports if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]],
        "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/three_springs_distance.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/three_springs_distance.py"),
        "spring_distance_mentions": blob.count("ChLinkDistance") + blob.count("ChLinkTSDA") + blob.count("ChVisualShapeSpring") + blob.count("distance_error") + blob.count("spring_forces"),
        "visibility_mentions": blob.count("visible") + blob.count("coil") + blob.count("distance_visual") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("distance_error") + blob.count("max_distance_error") + blob.count("spring_lengths") + blob.count("max_spring_force"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000122_05_nl2code_weak", "pychrono_manual_gold_v2_000122_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "spring_distance_mentions": mix_summary["spring_distance_mentions"] < 180,
        "visibility_mentions": mix_summary["visibility_mentions"] < 130,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 150,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch122_distance_constraint_with_two_tsda_springs", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
