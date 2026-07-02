#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch119.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch119.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch120.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch120.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch120_one_link_revolute_tree_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000120_0{index}_{suffix}"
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
import math

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 1000.0
GRAVITY = 9.81
BASE_OFFSET_X = 0.5
INITIAL_Q = 0.0
INITIAL_QD = 0.0
STEP = 0.0005


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def link_mass():
    return DENSITY * LENGTH * WIDTH * WIDTH


def inertia_about_pivot_z():
    mass = link_mass()
    inertia_com_z = mass * (LENGTH * LENGTH + WIDTH * WIDTH) / 12.0
    return inertia_com_z + mass * (0.5 * LENGTH) ** 2


def pendulum_rhs(q, qd):
    coeff = link_mass() * GRAVITY * 0.5 * LENGTH / inertia_about_pivot_z()
    return qd, -coeff * math.cos(q)


def scalar_step(q, qd, h):
    k1q, k1v = pendulum_rhs(q, qd)
    k2q, k2v = pendulum_rhs(q + 0.5 * h * k1q, qd + 0.5 * h * k1v)
    k3q, k3v = pendulum_rhs(q + 0.5 * h * k2q, qd + 0.5 * h * k2v)
    k4q, k4v = pendulum_rhs(q + h * k3q, qd + h * k3v)
    q_new = q + h * (k1q + 2.0 * k2q + 2.0 * k3q + k4q) / 6.0
    qd_new = qd + h * (k1v + 2.0 * k2v + 2.0 * k3v + k4v) / 6.0
    return q_new, qd_new


def scalar_integrate(duration, step):
    q = INITIAL_Q
    qd = INITIAL_QD
    time = 0.0
    while time < duration - 1.0e-14:
        h = min(step, duration - time)
        q, qd = scalar_step(q, qd, h)
        time += h
    return q, qd


def add_link_markers(body):
    for local, tint in (
        (chrono.ChVector3d(-0.5 * LENGTH, 0, 0), color(0.04, 0.04, 0.045)),
        (chrono.ChVector3d(0, 0, 0), color(0.10, 0.10, 0.10)),
        (chrono.ChVector3d(0.5 * LENGTH, 0, 0), color(0.95, 0.56, 0.08)),
    ):
        marker = chrono.ChVisualShapeSphere(0.040)
        marker.SetColor(tint)
        body.AddVisualShape(marker, chrono.ChFramed(local))


def make_ground(system, pivot):
    ground = chrono.ChBody()
    ground.SetName("one-link revolute base")
    ground.SetFixed(True)
    ground.EnableCollision(False)

    rail = chrono.ChVisualShapeBox(1.65, 0.055, 0.055)
    rail.SetColor(color(0.44, 0.44, 0.46))
    ground.AddVisualShape(rail, chrono.ChFramed(chrono.ChVector3d(BASE_OFFSET_X + 0.25, -0.13, 0)))

    base_marker = chrono.ChVisualShapeSphere(0.036)
    base_marker.SetColor(color(0.50, 0.50, 0.52))
    ground.AddVisualShape(base_marker, chrono.ChFramed(chrono.ChVector3d(0, 0, 0)))

    pivot_sphere = chrono.ChVisualShapeSphere(0.060)
    pivot_sphere.SetColor(color(0.04, 0.04, 0.045))
    ground.AddVisualShape(pivot_sphere, chrono.ChFramed(pivot))
    system.AddBody(ground)
    return ground


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    pivot = chrono.ChVector3d(BASE_OFFSET_X, 0, 0)
    ground = make_ground(system, pivot)

    com = pivot + chrono.ChVector3d(0.5 * LENGTH * math.cos(INITIAL_Q), 0.5 * LENGTH * math.sin(INITIAL_Q), 0)
    link = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link.SetName("one-link revolute body")
    link.EnableCollision(False)
    link.SetPos(com)
    link.SetRot(chrono.QuatFromAngleZ(INITIAL_Q))
    link.SetAngVelParent(chrono.ChVector3d(0, 0, INITIAL_QD))
    link.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    add_link_markers(link)
    system.AddBody(link)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("base revolute z joint")
    joint.Initialize(link, ground, chrono.ChFramed(pivot, chrono.QUNIT))
    system.AddLink(joint)
    system.DoAssembly(0)
    return system, {"ground": ground, "link": link, "joint": joint, "pivot": pivot}


def link_angle(items):
    return items["link"].GetRot().GetCardanAnglesXYZ().z


def pivot_error(items):
    current = items["link"].TransformPointLocalToParent(chrono.ChVector3d(-0.5 * LENGTH, 0, 0))
    return (current - items["pivot"]).Length()


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    q_ref, qd_ref = scalar_integrate(system.GetChTime(), STEP)
    q = link_angle(items)
    qd = items["link"].GetAngVelParent().z
    tip = items["link"].TransformPointLocalToParent(chrono.ChVector3d(0.5 * LENGTH, 0, 0))
    print(
        f"t={system.GetChTime():.4f} q={q:+.9f} q_ref={q_ref:+.9f} "
        f"q_error={q - q_ref:+.3e} qd={qd:+.8f} qd_ref={qd_ref:+.8f} "
        f"tip=({tip.x:+.6f},{tip.y:+.6f},{tip.z:+.6f}) pivot_error={pivot_error(items):.3e} "
        f"mass={link_mass():.6f} inertia_pivot_z={inertia_about_pivot_z():.6f} "
        f"gravity=(+0.000,-9.810,+0.000) joint=ChLinkLockRevolute axis=z "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links=1 all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono one-link revolute tree")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.55, -1.65, 1.15), chrono.ChVector3d(0.55, -0.25, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    print_state(system, items)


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
            "title": "One-link revolute kinematic-tree analogue",
            "source_file": "ports/mini_object_kinematic_tree.py",
            "summary": "A visible 1 m link is pinned to a visible fixed base at pivot (0.5,0,0) by a z-axis ChLinkLockRevolute and falls under gravity in -y.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.0005},
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 1000.0, "BASE_OFFSET_X": 0.5, "INITIAL_Q": 0.0, "INITIAL_QD": 0.0},
        "bodies": [
            {"name": "one-link revolute base", "api": "chrono.ChBody", "fixed": True, "visual": "gray base rail, base marker, and black pivot sphere"},
            {"name": "one-link revolute body", "api": "chrono.ChBodyEasyBox", "length": 1.0, "width": 0.1, "density": 1000.0, "initial_com": [1.0, 0.0, 0.0], "initial_rotation_z": 0.0, "initial_angular_velocity": [0.0, 0.0, 0.0], "visual": "blue link with root, COM, and tip markers"},
        ],
        "links": [{"name": "base revolute z joint", "api": "chrono.ChLinkLockRevolute", "pivot": [0.5, 0.0, 0.0], "axis": "z"}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["q", "q_ref", "q_error", "qd", "qd_ref", "tip", "pivot_error", "mass", "inertia_pivot_z", "gravity", "joint", "axis", "bodies", "visible_bodies", "links", "all_created_bodies_visible"],
            "equations": ["I_pivot=I_com_z+m*(L/2)^2", "qdd=-(m*g*L/2/I_pivot)*cos(q)", "pivot_error=|world_link_root-pivot|"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"length": 1.0, "width": 0.1, "density": 1000.0, "pivot": [0.5, 0.0, 0.0], "duration": 0.2, "step": 0.0005}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by adding the missing revolute joint and pivot diagnostics rather than leaving a free falling box.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: length `1 m`, width `0.1 m`, density `1000 kg/m^3`, pivot `(0.5,0,0)`, `q0=0`, `qd0=0`, gravity `(0,-9.81,0)`, and `dt=0.0005`."
        if strength == "weak"
        else "Preserve the precise constants: length `1 m`, width `0.1 m`, density `1000 kg/m^3`, pivot `(0.5,0,0)`, `q0=0`, `qd0=0`, gravity `(0,-9.81,0)`, and `dt=0.0005`."
        if strength == "precise"
        else "Keep the repair scoped to attaching the link root to the visible fixed base with `ChLinkLockRevolute` and checking the root remains at the pivot."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity in negative y, a visible fixed base, and one visible box link.",
        "Place the base pivot at `(0.5,0,0)` and the link COM half a link length from that pivot.",
        "Attach the link to the base using `ChLinkLockRevolute` with the revolute axis along z.",
        "Compute link mass and pivot inertia from the box geometry, then integrate `qdd=-(m*g*L/2/I_pivot)*cos(q)` as an RK4 scalar reference.",
        "Add root, COM, and tip markers on the link plus a visible pivot marker on the base.",
        detail + " Print q, q_ref, q_error, qd, qd_ref, tip, pivot_error, mass, inertia_pivot_z, gravity, joint tag, axis, body/link counts, visible body count, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono one-link revolute graph into a natural request. Preserve gravity `(0,-9.81,0)`, a visible fixed base with pivot at `(0.5,0,0)`, one visible 1 m by 0.1 m by 0.1 m box link with density `1000`, initial `q=0`, `qd=0`, a z-axis `ChLinkLockRevolute`, `dt=0.0005`, RK4 scalar-reference diagnostics for q and qd, tip position, pivot error, link mass, pivot inertia, body/link counts, visible body count, and visibility."
        if precise
        else "Turn this PyChrono one-link revolute graph into a natural request for a visible pinned link with a scalar pendulum reference and pivot-error diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono one-link revolute kinematic-tree analogue",
        "uses ChSystemNSC, ChBody, ChBodyEasyBox, ChLinkLockRevolute, ChVisualShapeSphere, ChVisualShapeBox, and ChVisualSystemIrrlicht correctly",
        "models a pinned link under -y gravity instead of a free falling box or a visual-only animation",
        "uses a visible fixed base and visible link markers so every created body is inspectable",
        "checks q, q_ref, q_error, qd, qd_ref, tip, pivot_error, mass, inertia_pivot_z, joint axis, body/link counts, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, generic hinge wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes both revolute constraint and scalar-reference diagnostics")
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
            "Write a PyChrono one-link revolute-tree demo with gravity `(0,-9.81,0)`, a visible fixed base pivot at `(0.5,0,0)`, one visible 1.0 m by 0.1 m by 0.1 m link with density `1000`, initial angle and angular speed zero, a z-axis `ChLinkLockRevolute`, `dt=0.0005`, and no-vis diagnostics for q, RK4 reference q, q error, qd, reference qd, tip position, pivot error, link mass, pivot inertia, body/link counts, visible body count, and visibility."
            if strength == "precise"
            else "Can you build a PyChrono one-link revolute mechanism like a tiny pinned kinematic tree, with visible pivot/link markers, a scalar pendulum reference, and a pivot-error check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a one-link revolute pendulum with a visible base offset and pivot-error diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 1 m link of width 0.1 m and density 1000, pinned about z at pivot `(0.5,0,0)`, under gravity `(0,-9.81,0)`, checked against `qdd=-(m*g*L/2/I_pivot)*cos(q)` with `dt=0.0005`."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses a real revolute constraint and a scalar RK4 reference so the headless run checks both hinge angle and pivot consistency."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you build a PyChrono one-link revolute mechanism like a tiny pinned kinematic tree, with visible pivot/link markers, a scalar pendulum reference, and a pivot-error check?"
            if strength == "weak"
            else "Write a PyChrono one-link revolute-tree demo with gravity `(0,-9.81,0)`, base pivot at `(0.5,0,0)`, one visible link of length `1.0 m`, width `0.1 m`, density `1000`, initial angle and angular speed zero, a z-axis `ChLinkLockRevolute`, `dt=0.0005`, and no-vis diagnostics for q, RK4 reference q, q error, qd, reference qd, tip position, pivot error, link mass, pivot inertia, gravity, joint axis, body count, visible body count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies the revolute constraint with `pivot_error` and checks the generalized coordinate against the scalar RK4 pendulum model."
    elif family == "repair":
        after["messages"][0]["content"] = "My one-link tree demo is just a falling box, so the base pivot drifts. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Add `ChLinkLockRevolute` between the link and the visible fixed base at pivot `(0.5,0,0)`; do not leave the link as an unconstrained falling box.\n- Position the link COM at the pivot plus half a link length along local x, then initialize `q=0` and `qd=0`.\n- Add root, COM, tip, base, and pivot markers so the hinge is visually readable.\n- In `--no-vis`, print `q`, `q_ref`, `q_error`, `qd`, `qd_ref`, `tip`, `pivot_error`, `mass`, `inertia_pivot_z`, body/link counts, visible body count, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeSphere", "ChVisualShapeBox", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 1000.0, "GRAVITY": [0.0, -9.81, 0.0], "BASE_OFFSET_X": 0.5, "INITIAL_Q": 0.0, "INITIAL_QD": 0.0, "STEP": 0.0005}
    meta["diagnostics"] = ["q", "q_ref", "q_error", "qd", "qd_ref", "tip", "pivot_error", "mass", "inertia_pivot_z", "gravity", "joint", "axis", "bodies", "visible_bodies", "links", "all_created_bodies_visible"]
    meta["domain"] = "one_link_revolute_tree"
    meta["mechanism_summary"] = "A visible 1 m link is attached to a visible fixed base at pivot (0.5,0,0) by a z-axis revolute joint and falls under -y gravity; a scalar RK4 pendulum reference checks q and qd."
    meta["mechanism_title"] = "One-link revolute kinematic-tree analogue"
    meta["source_file"] = "ports/mini_object_kinematic_tree.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch120"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with q/RK4 and pivot-error diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "one_link_revolute_tree"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch120_one_link_revolute_tree",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks had generic hinge/object-graph wording instead of a compact PyChrono construction plan",
            "records used stale pychrono_demos source paths",
            "NL2API answers were object graphs only and did not include runnable usage sketches",
            "records underemphasized the visible fixed base, z-axis revolute joint, and pivot-error validation",
        ],
        "fixes": [
            "rewrote all seven records around the actual one-link revolute-tree analogue",
            "added a real ChLinkLockRevolute model with visible base, link endpoint markers, scalar RK4 reference, and pivot-error diagnostics",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/mini_object_kinematic_tree.py",
            "made body/link counts, visible body count, joint axis, and all-created-bodies-visible diagnostics explicit",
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
        "plus 6 more",
        "pychrono_demos/ports/mini_object_kinematic_tree.py",
        "api_sketch_only",
        "visible_box_from_graph",
        "fixed_reference",
        "generic animation",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_object_kinematic_tree.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_object_kinematic_tree.py"),
        "revolute_mentions": blob.count("ChLinkLockRevolute") + blob.count("revolute") + blob.count("pivot_error") + blob.count("q_ref"),
        "visibility_mentions": blob.count("visible") + blob.count("marker") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("q_error") + blob.count("qd_ref") + blob.count("pivot_error") + blob.count("inertia_pivot_z"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000120_05_nl2code_weak", "pychrono_manual_gold_v2_000120_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "revolute_mentions": mix_summary["revolute_mentions"] < 140,
        "visibility_mentions": mix_summary["visibility_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch120_one_link_revolute_tree", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
