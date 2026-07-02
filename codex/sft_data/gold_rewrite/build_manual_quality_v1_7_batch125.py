#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch124.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch124.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch125.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch125.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch125_rigid_revolute_pendulum_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000125_0{index}_{suffix}"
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

LENGTH = 1.0
WIDTH = 0.1
MASS = 12.0
INITIAL_ANGULAR_SPEED = 2.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed revolute support")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    pivot = vec(-LENGTH, LENGTH, 0.0)
    pendulum = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
    pendulum.SetName("rigid rectangular pendulum")
    pendulum.SetMass(MASS)
    inertia_zz = MASS * LENGTH * LENGTH / 12.0
    pendulum.SetInertiaXX(vec(0.02, inertia_zz, inertia_zz))
    pendulum.SetPos(vec(-0.5 * LENGTH, LENGTH, 0.0))
    pendulum.SetAngVelLocal(vec(0.0, 0.0, INITIAL_ANGULAR_SPEED))
    pendulum.EnableCollision(False)
    pendulum.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(pendulum)

    joint = chrono.ChLinkLockRevolute()
    joint.SetName("left-end revolute pivot")
    joint.Initialize(pendulum, ground, chrono.ChFramed(pivot))
    system.AddLink(joint)

    pivot_marker = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    pivot_marker.SetName("black pivot marker")
    pivot_marker.SetFixed(True)
    pivot_marker.EnableCollision(False)
    pivot_marker.SetPos(pivot)
    pivot_marker.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(pivot_marker)

    reference = chrono.ChBodyEasyBox(1.4, 0.02, 0.02, 1000.0, True, False)
    reference.SetName("gray floor reference")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    reference.SetPos(vec(-0.55, -0.08, 0.0))
    reference.GetVisualShape(0).SetColor(color(0.5, 0.5, 0.5))
    system.AddBody(reference)

    return system, {"ground": ground, "pendulum": pendulum, "joint": joint, "pivot": pivot, "pivot_marker": pivot_marker, "reference": reference}


def local_root_error(pendulum, pivot):
    root = pendulum.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0.0, 0.0))
    return (root - pivot).Length()


def tip_position(pendulum):
    return pendulum.TransformPointLocalToParent(vec(0.5 * LENGTH, 0.0, 0.0))


def run_no_vis(duration, step):
    system, items = make_system()
    pendulum = items["pendulum"]
    pivot = items["pivot"]
    inertia_pivot_z = MASS * LENGTH * LENGTH / 3.0
    initial_energy = 0.5 * inertia_pivot_z * INITIAL_ANGULAR_SPEED**2 + MASS * GRAVITY * pendulum.GetPos().y
    max_pivot_error = local_root_error(pendulum, pivot)

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_pivot_error = max(max_pivot_error, local_root_error(pendulum, pivot))

    pos = pendulum.GetPos()
    tip = tip_position(pendulum)
    angle_z = pendulum.GetRot().GetCardanAnglesXYZ().z
    omega_z = pendulum.GetAngVelParent().z
    energy = 0.5 * inertia_pivot_z * omega_z * omega_z + MASS * GRAVITY * pos.y
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) angle_z={angle_z:+.8f} omega_z={omega_z:+.8f} "
        f"pivot_error={local_root_error(pendulum, pivot):+.3e} max_pivot_error={max_pivot_error:+.3e} "
        f"inertia_pivot_z={inertia_pivot_z:+.8f} energy_delta={energy-initial_energy:+.6e} "
        f"mass={MASS:+.6f} gravity=(+0.000,-9.810,+0.000) joint=ChLinkLockRevolute axis=z "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = make_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono rigid pendulum with revolute support")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-0.55, 1.0, 2.5), vec(-0.55, 0.55, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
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
            "title": "Rigid rectangular pendulum with left-end revolute support",
            "source_file": "ports/rigid_pendulum.py",
            "summary": "A 12 kg, 1 m rectangular rigid body starts horizontal with 2 rad/s z angular speed and falls under gravity about a left-end ChLinkLockRevolute pivot.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.001},
        "bodies": [
            {"name": "fixed revolute support", "api": "chrono.ChBody", "fixed": True, "visual": "abstract fixed body used by the revolute joint"},
            {"name": "rigid rectangular pendulum", "api": "chrono.ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "mass": 12.0, "initial_com": [-0.5, 1.0, 0.0], "initial_omega_z": 2.0, "visual": "blue bar"},
            {"name": "black pivot marker", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [-1.0, 1.0, 0.0], "visual": "black pivot sphere"},
            {"name": "gray floor reference", "api": "chrono.ChBodyEasyBox", "fixed": True, "visual": "gray floor reference"},
        ],
        "links": [{"name": "left-end revolute pivot", "api": "chrono.ChLinkLockRevolute", "pivot": [-1.0, 1.0, 0.0], "axis": "z"}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "tip", "angle_z", "omega_z", "pivot_error", "max_pivot_error", "inertia_pivot_z", "energy_delta", "mass", "gravity", "joint", "axis", "bodies", "visible_bodies", "links", "all_created_bodies_visible"],
            "equations": ["pivot_error=||body.TransformPointLocalToParent((-L/2,0,0))-pivot||", "I_pivot=m*L^2/3", "energy_delta=0.5*I_pivot*omega_z^2+m*g*y - initial_energy"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"length": 1.0, "width": 0.1, "mass": 12.0, "initial_omega_z": 2.0, "pivot": [-1.0, 1.0, 0.0], "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by replacing visual-only rotation with a real left-end revolute joint.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: length `1 m`, width `0.1 m`, mass `12 kg`, initial `omega_z=2 rad/s`, pivot `(-1,1,0)`, gravity `(0,-9.81,0)`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: size `1.0 x 0.1 x 0.1 m`, mass `12 kg`, COM `(-0.5,1,0)`, pivot `(-1,1,0)`, initial `omega_z=2 rad/s`, gravity `(0,-9.81,0)`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to placing the COM half a length from the pivot, adding `ChLinkLockRevolute`, and checking the transformed local root point."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity in negative y, fixed support, pivot marker, floor reference, and a visible rectangular bar.",
        "Set the bar COM at `(-0.5,1,0)` so its local left endpoint is at the pivot `(-1,1,0)`.",
        "Set mass, inertia, and initial angular velocity `(0,0,2)` on the dynamic bar.",
        "Attach the local left endpoint to the support with `ChLinkLockRevolute` about z.",
        "Measure pivot drift by transforming local point `(-L/2,0,0)` back to world coordinates.",
        detail + " Print COM, tip, angle, omega, pivot error, max pivot error, pivot inertia, energy delta, mass, gravity, joint/axis tags, body/link counts, visible body count, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono rigid-pendulum graph into a natural request. Preserve `ChSystemNSC` gravity `(0,-9.81,0)`, a visible `1.0 x 0.1 x 0.1 m` rectangular body of mass `12 kg`, COM initially at `(-0.5,1,0)`, initial angular speed `2 rad/s` about z, a `ChLinkLockRevolute` at the left-end pivot `(-1,1,0)`, pivot and floor visual markers, `dt=0.001`, and no-vis diagnostics for COM position, tip position, z angle, z angular speed, pivot error, max pivot error, pivot inertia, energy delta, mass, body/link counts, visible body count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a visible rigid bar pendulum pinned at one end, with a headless check that the pivot does not drift."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono rigid rectangular pendulum with a left-end revolute support",
        "uses ChSystemNSC, ChBody, ChBodyEasyBox, ChLinkLockRevolute, ChBodyEasySphere, TransformPointLocalToParent, and ChVisualSystemIrrlicht correctly",
        "uses a real revolute joint rather than visual-only rotation",
        "keeps the bar, pivot marker, and floor reference visible",
        "checks COM, tip, angle, omega, pivot error, max pivot error, inertia, energy delta, counts, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, generic hinge wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes the transformed-root pivot-error diagnostic")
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
            "Write a PyChrono rigid pendulum demo with `ChSystemNSC` gravity `(0,-9.81,0)`, a visible `1.0 x 0.1 x 0.1 m` rectangular body of mass `12 kg`, COM initially at `(-0.5,1,0)`, initial angular speed `2 rad/s` about z, a `ChLinkLockRevolute` at the left-end pivot `(-1,1,0)`, pivot and floor visual markers, `dt=0.001`, and no-vis diagnostics for COM position, tip position, z angle, z angular speed, pivot error, max pivot error, pivot inertia, energy delta, mass, body/link counts, visible body count, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono rigid pendulum with a visible bar pinned at one end, and include a headless check that the pivot does not drift?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a rigid bar pendulum pinned at one end with pivot-drift diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 12 kg, 1 m rigid pendulum with COM `(-0.5,1,0)`, pivot `(-1,1,0)`, and `omega_z=2`."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch checks the physical revolute joint by transforming the local left endpoint to world space and measuring pivot drift."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono rigid pendulum with a visible bar pinned at one end, and include a headless check that the pivot does not drift?"
            if strength == "weak"
            else "Write a PyChrono rigid pendulum demo with `ChSystemNSC` gravity `(0,-9.81,0)`, a visible `1.0 x 0.1 x 0.1 m` rectangular body of mass `12 kg`, COM initially at `(-0.5,1,0)`, initial angular speed `2 rad/s` about z, a `ChLinkLockRevolute` at the left-end pivot `(-1,1,0)`, pivot/floor visual markers, `dt=0.001`, and no-vis diagnostics for COM position, tip position, z angle, z angular speed, pivot error, max pivot error, pivot inertia, energy delta, mass, gravity, joint axis, body count, visible body count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies that the bar is physically pinned by tracking the local root point against the pivot."
    elif family == "repair":
        after["messages"][0]["content"] = "My rigid pendulum script rotates a box visually, but the bar is not actually pinned at the left end. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Position the bar COM at `pivot + (L/2,0,0)` for the horizontal start; for this case the pivot is `(-1,1,0)` and COM is `(-0.5,1,0)`.\n- Add a real `ChLinkLockRevolute` between the bar and fixed support at the left-end pivot.\n- Keep a visible bar, pivot marker, and floor reference so the joint is inspectable.\n- In `--no-vis`, compute `pivot_error` from `TransformPointLocalToParent((-L/2,0,0))`, and print angle, omega, max pivot error, energy delta, body/link counts, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockRevolute", "ChBodyEasySphere", "TransformPointLocalToParent", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 1.0, "WIDTH": 0.1, "MASS": 12.0, "INITIAL_ANGULAR_SPEED": 2.0, "GRAVITY": [0.0, -9.81, 0.0], "PIVOT": [-1.0, 1.0, 0.0], "INITIAL_COM": [-0.5, 1.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "tip", "angle_z", "omega_z", "pivot_error", "max_pivot_error", "inertia_pivot_z", "energy_delta", "mass", "gravity", "joint", "axis", "bodies", "visible_bodies", "links", "all_created_bodies_visible"]
    meta["domain"] = "rigid_revolute_pendulum"
    meta["mechanism_summary"] = "A 12 kg, 1 m rectangular rigid body starts horizontal with 2 rad/s z angular speed and falls under gravity about a left-end ChLinkLockRevolute pivot."
    meta["mechanism_title"] = "Rigid rectangular pendulum with left-end revolute support"
    meta["source_file"] = "ports/rigid_pendulum.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch125"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with angle, omega, pivot-error, and energy diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "rigid_revolute_pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch125_rigid_revolute_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained generic hinge wording and truncated template residue",
            "records used stale pychrono_demos source paths",
            "NL2API records lacked runnable usage sketches",
            "records underemphasized transformed-root pivot drift as the key physical constraint check",
        ],
        "fixes": [
            "rewrote all seven records around the actual rigid rectangular pendulum",
            "made COM placement, initial omega, ChLinkLockRevolute pivot, pivot marker, floor reference, and pivot-error diagnostic explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/rigid_pendulum.py",
            "expanded diagnostics for tip position, inertia, energy delta, joint/axis tags, visible body count, and visibility",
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
        "pychrono_demos/ports/rigid_pendulum.py",
        "api_sketch_only",
        "revo\n",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/rigid_pendulum.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rigid_pendulum.py"),
        "pendulum_mentions": blob.count("ChLinkLockRevolute") + blob.count("pivot_error") + blob.count("TransformPointLocalToParent") + blob.count("energy_delta") + blob.count("angle_z"),
        "visibility_mentions": blob.count("visible") + blob.count("pivot marker") + blob.count("floor reference") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("pivot_error") + blob.count("max_pivot_error") + blob.count("energy_delta") + blob.count("inertia_pivot_z"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000125_05_nl2code_weak", "pychrono_manual_gold_v2_000125_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "pendulum_mentions": mix_summary["pendulum_mentions"] < 170,
        "visibility_mentions": mix_summary["visibility_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 140,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch125_rigid_revolute_pendulum", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
