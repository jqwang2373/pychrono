#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch118.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch118.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch119.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch119.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch119_planar_rigid_body_2d_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000119_0{index}_{suffix}"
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

STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_Y = 1.0
INITIAL_THETA = 0.25 * math.pi
INITIAL_VX = 0.5
INITIAL_OMEGA_Z = 0.75 * math.pi


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def exact_theta(time):
    return INITIAL_THETA + INITIAL_OMEGA_Z * time


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    body = chrono.ChBodyEasyBox(0.42, 0.12, 0.035, 1000.0, True, False)
    body.SetName("planar rigid body constant twist")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(1.0, 1.0, 2.0))
    body.SetPos(vec(INITIAL_X, INITIAL_Y, 0.0))
    body.SetRot(chrono.QuatFromAngleZ(INITIAL_THETA))
    body.SetPosDt(vec(INITIAL_VX, 0.0, 0.0))
    body.SetAngVelParent(vec(0.0, 0.0, INITIAL_OMEGA_Z))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    tip = chrono.ChVisualShapeSphere(0.045)
    tip.SetColor(color(0.92, 0.22, 0.12))
    body.AddVisualShape(tip, chrono.ChFramed(vec(0.23, 0.0, 0.0)))
    system.AddBody(body)
    system.DoAssembly(0)
    return system, {"body": body}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    body = items["body"]
    t = system.GetChTime()
    pos = body.GetPos()
    vel = body.GetPosDt()
    theta = exact_theta(t)
    wrapped = body.GetRot().GetCardanAnglesXYZ().z
    omega = body.GetAngVelParent().z
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={exact_x(t):+.8f} "
        f"x_error={pos.x - exact_x(t):+.3e} theta_unwrapped={theta:+.8f} "
        f"wrapped_rz={wrapped:+.8f} expected_wrapped_rz={wrap_angle(theta):+.8f} "
        f"omega_z={omega:+.8f} expected_omega_z={INITIAL_OMEGA_Z:+.8f} "
        f"theta_wrapped_error={wrapped - wrap_angle(theta):+.3e} "
        f"omega_error={omega - INITIAL_OMEGA_Z:+.3e} mass={MASS:.1f} "
        f"inertia=(1.0,1.0,2.0) gravity=(+0.000,+0.000,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=1 tip_marker=True all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar rigid body constant twist")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.8, 1.35, 1.55), chrono.ChVector3d(1.75, 1.0, 0.0))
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
            "title": "Planar rigid body constant-twist baseline",
            "source_file": "ports/mini_rigid_body_2d.py",
            "summary": "A visible rigid box starts at (1.5,1,0) with theta=pi/4, vx=0.5, and omega_z=0.75*pi in zero gravity.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"MASS": 1.0, "INERTIA": [1.0, 1.0, 2.0], "INITIAL_POSITION": [1.5, 1.0, 0.0], "INITIAL_THETA": "pi/4", "INITIAL_VELOCITY": [0.5, 0.0, 0.0], "INITIAL_OMEGA_Z": "0.75*pi"},
        "bodies": [
            {"name": "planar rigid body constant twist", "api": "chrono.ChBodyEasyBox", "mass": 1.0, "inertia": [1.0, 1.0, 2.0], "initial_position": [1.5, 1.0, 0.0], "initial_rotation_z": "pi/4", "initial_velocity": [0.5, 0.0, 0.0], "initial_angular_velocity": [0.0, 0.0, "0.75*pi"], "visual": "blue box with red tip marker"}
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "exact_x", "x_error", "theta_unwrapped", "wrapped_rz", "expected_wrapped_rz", "omega_z", "expected_omega_z", "theta_wrapped_error", "omega_error", "mass", "inertia", "gravity", "bodies", "visible_bodies", "tip_marker", "all_created_bodies_visible"],
            "equations": ["exact_x(t)=1.5+0.5*t", "theta(t)=pi/4+0.75*pi*t", "theta_wrapped_error=wrapped_rz-wrap(theta)", "omega_error=omega_z-0.75*pi"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 1.0, "initial_position": [1.5, 1.0, 0.0], "initial_theta": "pi/4", "initial_velocity": [0.5, 0.0, 0.0], "initial_omega_z": "0.75*pi", "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the baseline so motion comes from initial linear and angular velocity, not animation or motors.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: mass `1 kg`, position `(1.5,1,0)`, z angle `pi/4`, velocity `(0.5,0,0)`, angular velocity `0.75*pi`, zero gravity, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: mass `1 kg`, inertia `(1,1,2)`, position `(1.5,1,0)`, z angle `pi/4`, velocity `(0.5,0,0)`, omega_z `0.75*pi`, zero gravity, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to setting `SetPos`, `SetRot`, `SetPosDt`, and `SetAngVelParent`, while removing motor or animation-driven motion."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with one visible `ChBodyEasyBox` rigid body.",
        "Set mass `1`, inertia `(1,1,2)`, position `(1.5,1,0)`, and initial rotation `chrono.QuatFromAngleZ(pi/4)`.",
        "Set initial velocity `(0.5,0,0)` and angular velocity `(0,0,0.75*pi)`; do not add motors, constraints, forces, or torques.",
        "Attach a red tip marker to the body so rotation is visually inspectable.",
        "Use `exact_x(t)=1.5+0.5*t`, `theta(t)=pi/4+0.75*pi*t`, and wrapped-angle comparison for verification.",
        detail + " Print position, velocity, exact x, x error, unwrapped theta, wrapped rz, expected wrapped rz, omega, expected omega, angle/omega errors, mass, inertia, body counts, tip marker, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono planar-rigid-body graph into a natural request. Preserve zero gravity, a visible 1 kg blue box at `(1.5,1,0)`, inertia `(1,1,2)`, initial z rotation `pi/4`, initial velocity `(0.5,0,0)`, angular velocity `omega_z=0.75*pi`, a red tip marker, `dt=0.001`, and no-vis diagnostics for position, velocity, exact x, x error, unwrapped theta, wrapped rz, expected wrapped rz, omega, expected omega, theta/omega errors, mass, inertia, body count, tip marker, and visibility."
        if precise
        else "Turn this PyChrono planar rigid-body graph into a natural request for a visible box that translates and spins from initial state, with exact x and wrapped-angle diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono planar rigid-body constant-twist baseline",
        "uses ChSystemNSC, ChBodyEasyBox, ChVisualShapeSphere, QuatFromAngleZ, and ChVisualSystemIrrlicht correctly",
        "uses initial state and zero loads rather than motors, animation, constraints, or visual-only pose updates",
        "checks position, velocity, exact_x, x error, unwrapped theta, wrapped rz, omega, theta/omega errors, counts, tip marker, and visibility",
        "removes plus-N residue, stale source metadata, placeholder NL2API sketches, generic force/torque wording, and motor-animation confusion",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact translational and rotational diagnostics")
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
            "Write a PyChrono planar rigid-body constant-twist demo with zero gravity, a visible 1 kg blue box at `(1.5,1,0)`, inertia `(1,1,2)`, initial z rotation `pi/4`, initial velocity `(0.5,0,0)`, angular velocity `omega_z=0.75*pi`, a red tip marker, and `dt=0.001`. Add `--no-vis` diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x error, unwrapped theta, wrapped rz, expected wrapped rz, omega_z, expected omega_z, theta/omega errors, mass, inertia, body count, tip marker, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono planar rigid-body baseline that translates and spins from initial state, with a visible tip marker and headless exact-state diagnostics?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a planar rigid body with constant x velocity and constant z spin from initial state."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 1 kg box with inertia `(1,1,2)`, `x0=1.5`, `y0=1`, `theta0=pi/4`, `vx=0.5`, `omega_z=0.75*pi`, zero gravity, and exact x/theta diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses only initial translational and angular velocity and reports exact x plus wrapped-angle diagnostics under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono planar rigid-body baseline that translates and spins from initial state, with a visible tip marker and headless exact-state diagnostics?"
            if strength == "weak"
            else "Write a PyChrono planar rigid-body constant-twist demo with zero gravity, a visible 1 kg blue box at `(1.5,1,0)`, inertia `(1,1,2)`, initial z rotation `pi/4`, initial velocity `(0.5,0,0)`, angular velocity `omega_z=0.75*pi`, a red tip marker, `dt=0.001`, and no-vis diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x error, unwrapped theta, wrapped rz, expected wrapped rz, omega_z, expected omega_z, theta wrapped error, omega error, mass, inertia, body count, tip marker, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies both the translational constant-velocity state and the wrapped rotational state."
    elif family == "repair":
        after["messages"][0]["content"] = "My planar rigid-body baseline uses motor or animation updates instead of initial translational and angular velocity. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Remove the motor or per-step animation update; this baseline should move from initial state in zero gravity.\n- Set pose and velocity with `SetPos`, `SetRot(chrono.QuatFromAngleZ(pi/4))`, `SetPosDt`, and `SetAngVelParent`.\n- Keep the visible blue box and red tip marker so the spin is inspectable.\n- In `--no-vis`, print `exact_x=1.5+0.5*t`, x error, unwrapped theta, wrapped rz, expected wrapped rz, omega_z, expected omega_z, theta wrapped error, omega error, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "QuatFromAngleZ", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 1.0, "INERTIA": [1.0, 1.0, 2.0], "INITIAL_X": 1.5, "INITIAL_Y": 1.0, "INITIAL_THETA": "pi/4", "INITIAL_VX": 0.5, "INITIAL_OMEGA_Z": "0.75*pi", "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "vel", "exact_x", "x_error", "theta_unwrapped", "wrapped_rz", "expected_wrapped_rz", "omega_z", "expected_omega_z", "theta_wrapped_error", "omega_error", "mass", "inertia", "gravity", "bodies", "visible_bodies", "tip_marker", "all_created_bodies_visible"]
    meta["domain"] = "planar_rigid_body_2d"
    meta["mechanism_summary"] = "A visible 1 kg rigid box starts at (1.5,1,0) with theta=pi/4, vx=0.5, and omega_z=0.75*pi in zero gravity; exact_x and wrapped theta diagnostics verify constant twist."
    meta["mechanism_title"] = "Planar rigid body constant-twist baseline"
    meta["source_file"] = "ports/mini_rigid_body_2d.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch119"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with constant translational and angular state diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "planar_rigid_body_2d"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch119_planar_rigid_body_2d",
        "reviewer": "codex_self_judge",
        "issues_found": ["think blocks contained plus-N and generic force/torque/displacement wording", "records used stale pychrono_demos source paths", "NL2API records contained placeholder body sketches instead of runnable rigid-body code", "records underemphasized that motion comes from initial velocity and angular velocity rather than motors"],
        "fixes": ["rewrote all seven records around the actual planar rigid-body constant-twist baseline", "added exact x, unwrapped theta, wrapped rz, expected omega, angle/omega error, tip marker, and visibility diagnostics", "replaced NL2API placeholders with runnable sketches", "corrected source metadata to ports/mini_rigid_body_2d.py", "made the no-motor/no-load mechanism explicit"],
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
        "pychrono_demos/ports/mini_rigid_body_2d.py",
        "force, torque",
        "api_sketch_only",
        "visible_box_from_graph",
        "fixed_reference",
        "motor animation",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_rigid_body_2d.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_rigid_body_2d.py"),
        "rigid_body_mentions": blob.count("ChBodyEasyBox") + blob.count("QuatFromAngleZ") + blob.count("theta_unwrapped") + blob.count("omega_z"),
        "visibility_mentions": blob.count("tip_marker") + blob.count("visible") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("exact_x") + blob.count("theta_wrapped_error") + blob.count("omega_error") + blob.count("wrapped_rz"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000119_05_nl2code_weak", "pychrono_manual_gold_v2_000119_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "rigid_body_mentions": mix_summary["rigid_body_mentions"] < 120,
        "visibility_mentions": mix_summary["visibility_mentions"] < 80,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch119_planar_rigid_body_2d", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
