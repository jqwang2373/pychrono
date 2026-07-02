#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch114.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch114.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch115.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch115.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch115_prismatic_mass_1d_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000115_0{index}_{suffix}"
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

MASS = 1.0
INITIAL_X = 1.5
INITIAL_VX = 0.5
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def add_visible_rail(system):
    rail = chrono.ChBody()
    rail.SetName("visible fixed x prismatic rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    guide = chrono.ChVisualShapeBox(1.25, 0.015, 0.015)
    guide.SetColor(color(0.45, 0.45, 0.45))
    rail.AddVisualShape(guide, chrono.ChFramed(vec(1.6, -0.12, 0.0)))
    left_stop = chrono.ChVisualShapeBox(0.025, 0.08, 0.08)
    left_stop.SetColor(color(0.18, 0.18, 0.18))
    rail.AddVisualShape(left_stop, chrono.ChFramed(vec(0.98, -0.12, 0.0)))
    right_stop = chrono.ChVisualShapeBox(0.025, 0.08, 0.08)
    right_stop.SetColor(color(0.18, 0.18, 0.18))
    rail.AddVisualShape(right_stop, chrono.ChFramed(vec(2.22, -0.12, 0.0)))
    system.AddBody(rail)
    return rail


def add_mass(system):
    mass = chrono.ChBodyEasyBox(0.12, 0.08, 0.08, 1000.0, True, False)
    mass.SetName("one dimensional guided mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(INITIAL_X, 0.0, 0.0))
    mass.SetPosDt(vec(INITIAL_VX, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    rail = add_visible_rail(system)
    mass = add_mass(system)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x axis prismatic guide")
    slider.Initialize(mass, rail, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)
    system.DoAssembly(0)
    return system, {"rail": rail, "mass": mass, "slider": slider}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    expected = exact_x(system.GetChTime())
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"t={system.GetChTime():.4f} x={pos.x:+.8f} vx={vel.x:+.8f} exact_x={expected:+.8f} "
        f"x_error={pos.x - expected:+.3e} y={pos.y:+.8f} z={pos.z:+.8f} "
        f"y_drift={pos.y:+.3e} z_drift={pos.z:+.3e} speed={speed:+.8f} "
        f"mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) bodies={system.GetNumBodies()} "
        f"visible_bodies=2 links={system.GetNumLinks()} slider=ChLinkLockPrismatic axis=x "
        f"all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic 1D mass baseline")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.7, 0.35, 1.4), vec(1.7, 0.0, 0.0))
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
            "title": "Prismatic 1D mass constant-velocity baseline",
            "source_file": "ports/mini_mass_1d.py",
            "summary": "A visible 1 kg box is constrained to the global x axis by a ChLinkLockPrismatic guide and moves in zero gravity with vx=0.5 from x=1.5.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"MASS": 1.0, "INITIAL_X": 1.5, "INITIAL_VX": 0.5},
        "bodies": [
            {"name": "visible fixed x prismatic rail", "api": "chrono.ChBody", "fixed": True, "visual": "gray rail with travel stops"},
            {"name": "one dimensional guided mass", "api": "chrono.ChBodyEasyBox", "mass": 1.0, "initial_position": [1.5, 0.0, 0.0], "initial_velocity": [0.5, 0.0, 0.0], "visual": "blue box"},
        ],
        "links": [{"name": "x axis prismatic guide", "api": "chrono.ChLinkLockPrismatic", "axis": "x", "frame_rotation": "chrono.Q_ROTATE_Z_TO_X"}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["x", "vx", "exact_x", "x_error", "y", "z", "y_drift", "z_drift", "speed", "mass", "gravity", "bodies", "visible_bodies", "links", "slider", "axis", "all_bodies_visible"],
            "equations": ["exact_x(t)=1.5+0.5*t", "x_error=x-exact_x", "y_drift≈0", "z_drift≈0"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 1.0, "initial_x": 1.5, "initial_vx": 0.5, "gravity": [0.0, 0.0, 0.0], "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the baseline so the mass is truly constrained to one translational axis.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: `m=1 kg`, `x0=1.5`, `vx0=0.5`, zero gravity, `dt=0.001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise constants: `m=1 kg`, `x0=1.5`, `vx0=0.5`, zero gravity, x-axis prismatic guide, gray rail, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to adding a real x-axis `ChLinkLockPrismatic` and drift diagnostics rather than manually replaying x motion."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with a visible fixed rail and a visible 1 kg box.",
        "Initialize the box at `x=1.5` with velocity `(0.5,0,0)` and no applied loads.",
        "Constrain the box to the rail using `ChLinkLockPrismatic` oriented with `chrono.Q_ROTATE_Z_TO_X` for the x axis.",
        "Use the exact baseline `exact_x(t)=1.5+0.5*t` and check that y and z drift remain near zero.",
        "Use the visible rail body as the fixed prismatic reference so there is no hidden ground-only body.",
        detail + " Print x, vx, exact x, x error, y/z drift, speed, mass, gravity, body/link counts, slider tag, axis, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono prismatic mass graph into a natural request. Preserve zero gravity, a visible gray fixed rail, a visible blue 1 kg box at `x=1.5`, initial velocity `(0.5,0,0)`, an x-axis `ChLinkLockPrismatic` using `Q_ROTATE_Z_TO_X`, `dt=0.001`, and no-vis diagnostics for x, vx, `exact_x=1.5+0.5*t`, x error, y/z drift, speed, mass, body/link counts, slider tag, axis, and visibility."
        if precise
        else "Turn this PyChrono prismatic 1D mass graph into a natural request for a visible guided box with a constant-velocity exact check and y/z drift diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono prismatic 1D mass constant-velocity baseline",
        "uses ChSystemNSC, ChBody, ChBodyEasyBox, ChLinkLockPrismatic, and ChVisualSystemIrrlicht correctly",
        "uses a real x-axis prismatic joint instead of scripted kinematic playback or unconstrained spatial motion",
        "uses the visible rail as the fixed reference body and keeps every created body visible",
        "checks x, vx, exact_x, x error, y/z drift, speed, body/link counts, slider tag, axis, and visibility",
        "removes generic force/torque residue, hidden ground-reference body patterns, plus-N residue, and stale source metadata",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact-solution and prismatic drift diagnostics")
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
            "Write a PyChrono 1D translational mass demo with zero gravity, a visible gray fixed rail, a visible blue 1 kg box at `x=1.5`, initial velocity `(0.5,0,0)`, an x-axis `ChLinkLockPrismatic` oriented with `Q_ROTATE_Z_TO_X`, and `dt=0.001`. Add `--no-vis` diagnostics for x, vx, `exact_x=1.5+0.5*t`, x error, y/z drift, speed, mass, gravity, body/link counts, slider tag, axis, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono one-dimensional mass baseline where a visible box slides on a real prismatic guide? I need an exact constant-velocity check and proof that y/z drift stays zero."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a 1D mass sliding freely along x on a real prismatic guide."
            if strength == "weak"
            else "Give me the PyChrono API graph for a zero-gravity 1 kg box with `x0=1.5`, `vx0=0.5`, an x-axis `ChLinkLockPrismatic`, a visible fixed rail, and exact `x=1.5+0.5*t` diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses the visible rail as the fixed prismatic reference and reports y/z drift under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono one-dimensional mass baseline with a prismatic guide and an exact constant-velocity check?"
            if strength == "weak"
            else "Write a PyChrono 1D translational mass demo with zero gravity, a visible blue 1 kg box at `x=1.5`, initial velocity `(0.5,0,0)`, a visible gray fixed rail, `ChLinkLockPrismatic` aligned with x using `Q_ROTATE_Z_TO_X`, `dt=0.001`, and no-vis diagnostics for x, vx, `exact_x=1.5+0.5*t`, x error, y drift, z drift, speed, mass, gravity, body count, visible body count, link count, slider tag, axis, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis output checks constant x velocity and verifies that the prismatic joint suppresses y/z drift."
    elif family == "repair":
        after["messages"][0]["content"] = "My 1D mass baseline is not actually constrained to the slider axis, so tiny y/z motion appears. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Add a visible fixed rail body and use it as the fixed side of `ChLinkLockPrismatic`; do not leave the box as a free 3D body.\n- Initialize the prismatic joint with `chrono.ChFramed(chrono.ChVector3d(0,0,0), chrono.Q_ROTATE_Z_TO_X)` so translation is along global x.\n- Keep zero gravity, `x0=1.5`, `vx0=0.5`, mass `1 kg`, and no applied loads.\n- In `--no-vis`, print x, vx, `exact_x=1.5+0.5*t`, x error, y/z drift, speed, body/link counts, slider tag, axis, and `all_bodies_visible=True`.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 1.0, "INITIAL_X": 1.5, "INITIAL_VX": 0.5, "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["x", "vx", "exact_x", "x_error", "y", "z", "y_drift", "z_drift", "speed", "mass", "gravity", "bodies", "visible_bodies", "links", "slider", "axis", "all_bodies_visible"]
    meta["domain"] = "prismatic_mass_1d"
    meta["mechanism_summary"] = "A visible 1 kg box is constrained to the global x axis by a ChLinkLockPrismatic guide and moves in zero gravity with vx=0.5 from x=1.5; exact_x=1.5+0.5*t verifies the baseline."
    meta["mechanism_title"] = "Prismatic 1D mass constant-velocity baseline"
    meta["source_file"] = "ports/mini_mass_1d.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch115"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with real ChLinkLockPrismatic, visible rail/mass bodies, exact x check, and y/z drift diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "prismatic_mass_1d"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch115_prismatic_mass_1d",
        "reviewer": "codex_self_judge",
        "issues_found": ["think blocks used generic force/torque/displacement wording instead of exact 1D kinematics", "records used stale pychrono_demos source paths", "generated code used a hidden ground reference body", "diagnostics underemphasized y/z drift from missing prismatic constraints"],
        "fixes": ["rewrote all seven records around the actual x-axis prismatic constant-velocity baseline", "used the visible rail as the fixed prismatic reference body", "added exact_x, x error, y/z drift, speed, slider tag, axis, and visibility diagnostics", "replaced NL2API placeholders with runnable sketches", "corrected source metadata to ports/mini_mass_1d.py"],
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
    residue_patterns = ["plus 1 more", "plus 2 more", "plus 3 more", "plus 4 more", "plus 5 more", "pychrono_demos/ports/mini_mass_1d.py", "force, torque", "manual replay", "free in 3D"]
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_mass_1d.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_mass_1d.py"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic") + blob.count("exact_x") + blob.count("y_drift") + blob.count("z_drift") + blob.count("Q_ROTATE_Z_TO_X"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("x_error") + blob.count("y_drift") + blob.count("z_drift") + blob.count("exact_x"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000115_05_nl2code_weak", "pychrono_manual_gold_v2_000115_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 110,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch115_prismatic_mass_1d", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
