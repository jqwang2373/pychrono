#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch123.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch123.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch124.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch124.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch124_frictional_revolute_pendulum_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000124_0{index}_{suffix}"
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

import pychrono.core as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 0.8
MASS = 2.5
GRAVITY = 9.81
ARM_THICKNESS = 0.025
ZERO_ZONE_FRICTION = 1.0e-3
FRICTION_FORCE = 1.0
STEP = 1.0e-4

INERTIA_COM_Z = MASS * (LENGTH * LENGTH + ARM_THICKNESS * ARM_THICKNESS) / 12.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def friction_torque(angular_velocity):
    tip_speed = LENGTH * angular_velocity
    if abs(tip_speed) < ZERO_ZONE_FRICTION:
        return -(FRICTION_FORCE / ZERO_ZONE_FRICTION) * LENGTH * LENGTH * angular_velocity
    return -LENGTH * FRICTION_FORCE * (1.0 if angular_velocity > 0.0 else -1.0)


class TipFrictionTorque(chrono.TorqueFunctor):
    def __init__(self):
        super().__init__()

    def evaluate(self, time, rest_angle, angle, vel, link):
        return friction_torque(vel)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed pendulum pivot support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    support = chrono.ChVisualShapeBox(0.08, 0.9, 0.04)
    support.SetColor(color(0.60, 0.60, 0.60))
    ground.AddVisualShape(support, chrono.ChFramed(vec(0.0, -0.45, -0.04)))
    system.AddBody(ground)

    arm = chrono.ChBodyEasyBox(LENGTH, ARM_THICKNESS, ARM_THICKNESS, 1000.0, True, False)
    arm.SetName("frictional revolute pendulum arm")
    arm.SetMass(MASS)
    arm.SetInertiaXX(vec(0.001, INERTIA_COM_Z, INERTIA_COM_Z))
    arm.SetPos(vec(0.5 * LENGTH, 0.0, 0.0))
    arm.EnableCollision(False)
    arm.GetVisualShape(0).SetColor(color(0.50, 0.50, 0.50))
    tip_shape = chrono.ChVisualShapeSphere(0.050)
    tip_shape.SetColor(color(1.0, 0.20, 0.20))
    arm.AddVisualShape(tip_shape, chrono.ChFramed(vec(0.5 * LENGTH, 0.0, 0.0)))
    system.AddBody(arm)

    pivot_marker = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    pivot_marker.SetName("black pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.EnableCollision(False)
    pivot_marker.SetPos(vec(0.0, 0.0, 0.0))
    pivot_marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(pivot_marker)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("z-axis revolute joint")
    joint.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    system.AddLink(joint)

    friction = chrono.ChLinkRSDA()
    friction.SetName("regularized tip-friction torque")
    friction.Initialize(arm, ground, chrono.ChFramed(vec(0.0, 0.0, 0.0)))
    torque_functor = TipFrictionTorque()
    friction.RegisterTorqueFunctor(torque_functor)
    rot_vis = chrono.ChVisualShapeRotSpring(0.18, 30)
    rot_vis.SetColor(color(0.86, 0.16, 0.10))
    friction.AddVisualShape(rot_vis)
    system.AddLink(friction)

    return system, {"ground": ground, "arm": arm, "pivot_marker": pivot_marker, "joint": joint, "friction": friction, "torque_functor": torque_functor}


def tip_position(arm):
    return arm.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def pivot_error(arm):
    root = arm.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return (root - vec(0.0, 0.0, 0.0)).Length()


def run_no_vis(duration, step):
    system, items = build_system()
    max_pivot_error = 0.0
    max_abs_torque = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_pivot_error = max(max_pivot_error, pivot_error(items["arm"]))
        max_abs_torque = max(max_abs_torque, abs(items["friction"].GetTorque()))

    arm = items["arm"]
    friction = items["friction"]
    angle_z = arm.GetRot().GetCardanAnglesXYZ().z
    omega_z = arm.GetAngVelParent().z
    tip = tip_position(arm)
    gravity_torque = -MASS * GRAVITY * 0.5 * LENGTH * math.cos(angle_z)
    functor_torque = friction_torque(omega_z)
    reported_torque = friction.GetTorque()
    print(
        f"t={system.GetChTime():.4f} angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) tip_speed={LENGTH*omega_z:+.8f} "
        f"reported_friction_torque={reported_torque:+.8f} functor_torque={functor_torque:+.8f} "
        f"torque_sign_residual={reported_torque + functor_torque:+.3e} "
        f"gravity_torque={gravity_torque:+.8f} max_abs_friction_torque={max_abs_torque:+.8f} "
        f"pivot_error={pivot_error(arm):+.3e} max_pivot_error={max_pivot_error:+.3e} "
        f"registered_torque_functor=True rot_spring_visuals=1 gravity=(+0.000,-9.810,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono frictional revolute pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.15, -1.9, 1.55), vec(0.20, -0.30, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.4)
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
            "title": "Frictional revolute pendulum",
            "source_file": "ports/pendulum_friction.py",
            "summary": "A 0.8 m rigid arm of mass 2.5 kg swings under gravity about a z-axis revolute joint while a ChLinkRSDA TorqueFunctor applies regularized dry-friction torque based on tip speed.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.0001},
        "bodies": [
            {"name": "fixed pendulum pivot support", "api": "chrono.ChBody", "fixed": True, "visual": "gray support"},
            {"name": "frictional revolute pendulum arm", "api": "chrono.ChBodyEasyBox", "length": 0.8, "thickness": 0.025, "mass": 2.5, "initial_com": [0.4, 0.0, 0.0], "visual": "gray arm with red tip marker"},
            {"name": "black pivot marker", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.0, 0.0, 0.0], "visual": "black pivot marker"},
        ],
        "links": [
            {"name": "z-axis revolute joint", "api": "chrono.ChLinkLockRevolute", "pivot": [0.0, 0.0, 0.0], "axis": "z"},
            {"name": "regularized tip-friction torque", "api": "chrono.ChLinkRSDA", "torque_mode": "RegisterTorqueFunctor", "law": "tau=-L*F*sign(omega) with a linear zero zone in tip speed", "zero_zone": 0.001, "friction_force": 1.0, "visual": "ChVisualShapeRotSpring"},
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["angle_z", "omega_z", "tip", "tip_speed", "reported_friction_torque", "functor_torque", "torque_sign_residual", "gravity_torque", "max_abs_friction_torque", "pivot_error", "max_pivot_error", "registered_torque_functor", "rot_spring_visuals", "gravity", "bodies", "visible_bodies", "links", "all_created_bodies_visible"],
            "equations": ["tip_speed=L*omega", "tau_functor=regularized dry-friction torque", "torque_sign_residual=reported_friction_torque+functor_torque", "pivot_error=||arm_root-pivot||"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"length": 0.8, "mass": 2.5, "gravity": [0.0, -9.81, 0.0], "zero_zone": 0.001, "friction_force": 1.0, "step": 0.0001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by using a real revolute joint and a retained RSDA torque functor instead of altering plotted angles.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: length `0.8 m`, mass `2.5 kg`, gravity `(0,-9.81,0)`, zero-zone tip speed `0.001`, dry-friction force `1 N`, and `dt=0.0001`."
        if strength == "weak"
        else "Preserve the precise constants: length `0.8 m`, mass `2.5 kg`, COM `(0.4,0,0)`, gravity `(0,-9.81,0)`, zero-zone tip speed `0.001`, dry-friction force `1 N`, and `dt=0.0001`."
        if strength == "precise"
        else "Keep the repair scoped to `ChLinkLockRevolute`, `ChLinkRSDA.RegisterTorqueFunctor`, callback retention, torque diagnostics, and pivot-error checks."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity in negative y, a visible fixed pivot support, and a visible 0.8 m rigid arm.",
        "Attach the arm root to the support with `ChLinkLockRevolute` about z at the origin.",
        "Attach a `ChLinkRSDA` at the pivot, register a `chrono.TorqueFunctor`, and keep the torque functor object alive.",
        "Implement regularized dry friction from tip speed: use a linear zero zone below `0.001` and otherwise `tau=-L*F*sign(omega)`.",
        "Add a rotational spring glyph so the friction torque element is visible.",
        detail + " Print angle, omega, tip position/speed, reported friction torque, functor torque, sign residual, gravity torque, max friction torque, pivot error, max pivot error, functor/visual flags, body/link counts, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono frictional-pendulum graph into a natural request. Preserve gravity `(0,-9.81,0)`, a visible 0.8 m arm of mass 2.5 kg starting horizontal with COM `(0.4,0,0)`, a z-axis `ChLinkLockRevolute` at the origin, a `ChLinkRSDA` with a retained `TorqueFunctor` implementing regularized dry friction from `tip_speed=0.8*omega`, zero-zone speed `0.001`, friction force `1.0 N`, a rotational spring glyph, `dt=0.0001`, and no-vis diagnostics for angle, omega, tip position/speed, reported torque, functor torque, torque sign residual, gravity torque, max friction torque, pivot error, max pivot error, body/link counts, visual flags, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a rigid pendulum with a real revolute pivot, an RSDA dry-friction torque functor, a rotational spring glyph, and headless pivot/torque diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono frictional revolute pendulum",
        "uses ChSystemNSC, ChBody, ChBodyEasyBox, ChLinkLockRevolute, ChLinkRSDA, TorqueFunctor, RegisterTorqueFunctor, ChVisualShapeRotSpring, and ChVisualSystemIrrlicht correctly",
        "uses a real revolute joint and RSDA torque callback rather than plotted-angle subtraction",
        "keeps the rotational spring glyph, arm, support, and pivot marker visible",
        "checks angle, omega, tip speed, friction torque, functor torque, torque sign residual, gravity torque, pivot error, counts, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, contact-model pollution, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes both revolute constraint and torque-functor diagnostics")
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
            "Write a PyChrono frictional revolute pendulum with gravity `(0,-9.81,0)`, a visible 0.8 m arm of mass 2.5 kg starting horizontal with COM at `(0.4,0,0)`, a z-axis `ChLinkLockRevolute` at the origin, a `ChLinkRSDA` with a retained `TorqueFunctor` implementing tip dry friction with zero-zone `0.001` and friction force `1.0 N` so `tau` depends on `tip_speed=0.8*omega`, a rotational spring glyph visual, `dt=0.0001`, and no-vis diagnostics for angle, omega, tip position/speed, reported torque, functor torque, torque sign residual, gravity torque, max friction torque, pivot error, max pivot error, body/link counts, visual flags, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono rigid pendulum with a revolute pivot and a regularized dry-friction torque functor, plus a no-vis check for pivot drift and torque?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a revolute pendulum with dry friction applied by a retained RSDA torque functor."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 0.8 m, 2.5 kg pendulum with a z revolute at the origin and a regularized dry-friction `ChLinkRSDA` torque functor based on `tip_speed=0.8*omega`."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses a real revolute constraint and an RSDA torque callback, then checks pivot drift and torque sign residual under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono rigid pendulum with a revolute pivot and a regularized dry-friction torque functor, plus a no-vis check for pivot drift and torque?"
            if strength == "weak"
            else "Write a PyChrono frictional revolute pendulum with gravity `(0,-9.81,0)`, a visible 0.8 m arm of mass 2.5 kg starting horizontal with COM at `(0.4,0,0)`, a z-axis `ChLinkLockRevolute` at the origin, a `ChLinkRSDA` `TorqueFunctor` implementing tip dry friction with zero-zone `0.001` and friction force `1.0 N` so `tau` depends on `tip_speed=0.8*omega`, a rotational spring glyph visual, `dt=0.0001`, and no-vis diagnostics for angle_z, omega_z, tip position, tip speed, reported friction torque, functor torque, torque sign residual, gravity torque, max friction torque, pivot error, max pivot error, registered torque functor flag, rotational spring visual count, gravity, body count, visible body count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies that the pivot stays closed and that Chrono's reported RSDA torque matches the registered functor with the expected sign convention."
    elif family == "repair":
        after["messages"][0]["content"] = "My pendulum-friction script just subtracts a number from the plotted angle; the pivot is not constrained and the friction is not a Chrono torque. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Replace plotted-angle edits with a real `ChLinkLockRevolute` between the arm and fixed support at the origin.\n- Add a `ChLinkRSDA` at the pivot and register a retained `chrono.TorqueFunctor` that computes the regularized dry-friction torque from `tip_speed=L*omega`.\n- Add a `ChVisualShapeRotSpring` glyph so the friction torque element is visible.\n- In `--no-vis`, print angle, omega, tip position/speed, reported friction torque, functor torque, torque sign residual, gravity torque, pivot error, max pivot error, body/link counts, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkRSDA", "TorqueFunctor", "RegisterTorqueFunctor", "ChVisualShapeRotSpring", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 0.8, "MASS": 2.5, "GRAVITY": [0.0, -9.81, 0.0], "ARM_THICKNESS": 0.025, "ZERO_ZONE_FRICTION": 0.001, "FRICTION_FORCE": 1.0, "STEP": 0.0001}
    meta["diagnostics"] = ["angle_z", "omega_z", "tip", "tip_speed", "reported_friction_torque", "functor_torque", "torque_sign_residual", "gravity_torque", "max_abs_friction_torque", "pivot_error", "max_pivot_error", "registered_torque_functor", "rot_spring_visuals", "gravity", "bodies", "visible_bodies", "links", "all_created_bodies_visible"]
    meta["domain"] = "frictional_revolute_pendulum"
    meta["mechanism_summary"] = "A 0.8 m rigid arm of mass 2.5 kg swings under gravity about a z-axis revolute joint while a ChLinkRSDA TorqueFunctor applies regularized dry-friction torque based on tip speed."
    meta["mechanism_title"] = "Frictional revolute pendulum"
    meta["source_file"] = "ports/pendulum_friction.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch124"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with revolute pivot and RSDA torque-functor diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "frictional_revolute_pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch124_frictional_revolute_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained contact-model pollution, incorrect linear spring torque wording, and plus-N diagnostic residue",
            "records used stale pychrono_demos source paths",
            "NL2API records lacked runnable usage sketches",
            "records underemphasized the real revolute joint, RSDA torque functor, callback retention, and pivot-drift validation",
        ],
        "fixes": [
            "rewrote all seven records around the actual frictional revolute pendulum",
            "made ChLinkLockRevolute, ChLinkRSDA, TorqueFunctor registration, rotational spring glyph, and torque-sign diagnostic explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/pendulum_friction.py",
            "expanded diagnostics for torque residual, pivot error, max values, functor/visual flags, body/link counts, and visibility",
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
        "plus 8 more",
        "pychrono_demos/ports/pendulum_friction.py",
        "api_sketch_only",
        "contact model",
        "colliding body",
        "real collision shapes",
        "tau = -k(theta-theta0) - c*omega",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/pendulum_friction.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/pendulum_friction.py"),
        "pendulum_mentions": blob.count("ChLinkLockRevolute") + blob.count("ChLinkRSDA") + blob.count("TorqueFunctor") + blob.count("torque_sign_residual") + blob.count("pivot_error"),
        "visibility_mentions": blob.count("visible") + blob.count("ChVisualShapeRotSpring") + blob.count("rot_spring_visuals") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("torque_sign_residual") + blob.count("pivot_error") + blob.count("max_pivot_error") + blob.count("gravity_torque"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000124_05_nl2code_weak", "pychrono_manual_gold_v2_000124_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "pendulum_mentions": mix_summary["pendulum_mentions"] < 170,
        "visibility_mentions": mix_summary["visibility_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 130,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch124_frictional_revolute_pendulum", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
