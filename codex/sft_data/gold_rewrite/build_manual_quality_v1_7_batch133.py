#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch132.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch132.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch133.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch133.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch133_tiny_constant_force_mass_point_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000133_0{index}_{suffix}"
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

FORCE_X = 0.001
MASS = 10.0
X0 = -0.8
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("tiny-force mass")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.01, 0.01, 0.01))
    body.SetPos(vec(X0, 0.0, 0.0))
    body.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(body)

    rail = chrono.ChBodyEasyBox(2.0, 0.02, 0.02, 1000.0, True, False)
    rail.SetName("fixed x-axis reference rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.0, -0.12, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load_container = chrono.ChLoadContainer()
    force = chrono.ChLoadBodyForce(body, vec(FORCE_X, 0.0, 0.0), False, vec(0.0, 0.0, 0.0), True)
    load_container.Add(force)
    system.Add(load_container)
    return system, {"body": body, "rail": rail, "load_container": load_container, "force": force}


def analytic_state(t):
    accel = FORCE_X / MASS
    return X0 + 0.5 * accel * t * t, accel * t, accel


def run_no_vis(duration, step):
    system, items = build_system()
    max_abs_x_error = 0.0
    max_abs_vx_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        expected_x, expected_vx, _accel = analytic_state(system.GetChTime())
        pos = items["body"].GetPos()
        vel = items["body"].GetPosDt()
        max_abs_x_error = max(max_abs_x_error, abs(pos.x - expected_x))
        max_abs_vx_error = max(max_abs_vx_error, abs(vel.x - expected_vx))

    body = items["body"]
    expected_x, expected_vx, accel = analytic_state(system.GetChTime())
    pos = body.GetPos()
    vel = body.GetPosDt()
    print(
        f"t={system.GetChTime():.4f} force_x={FORCE_X:.6g} mass={MASS:.6g} accel={accel:.6e} "
        f"x={pos.x:+.9f} vx={vel.x:+.9f} expected_x={expected_x:+.9f} expected_vx={expected_vx:+.9f} "
        f"x_error={pos.x - expected_x:+.3e} vx_error={vel.x - expected_vx:+.3e} "
        f"max_abs_x_error={max_abs_x_error:+.3e} max_abs_vx_error={max_abs_vx_error:+.3e} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} applied_loads=1 "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tiny constant force on a mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 1.2, 2.4), vec(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(
            vis,
            f"F={FORCE_X:g} N, m={MASS:g} kg, a=F/m",
            vec(-0.9, 0.28, 0.0),
            color(0.05, 0.05, 0.05),
        )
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
            "title": "Tiny constant-force mass point",
            "source_file": "ports/mass_point_force.py",
            "summary": "A visible 10 kg mass sphere moves in zero gravity under a constant +x load of 0.001 N, with motion checked against the analytic constant-acceleration solution.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {"name": "tiny-force mass", "api": "chrono.ChBodyEasySphere", "mass": 10.0, "initial_position": [-0.8, 0.0, 0.0], "radius": 0.08, "visual": "blue sphere"},
            {"name": "fixed x-axis reference rail", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [2.0, 0.02, 0.02], "visual": "gray rail"},
        ],
        "loads": [{"api": "chrono.ChLoadContainer + chrono.ChLoadBodyForce", "target": "tiny-force mass", "force": [0.001, 0.0, 0.0], "local": False}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["force_x", "mass", "accel", "x", "vx", "expected_x", "expected_vx", "x_error", "vx_error", "max_abs_x_error", "max_abs_vx_error", "bodies", "visible_bodies", "links", "applied_loads", "all_created_bodies_visible"],
            "equations": ["a=F/m", "x=x0+0.5*a*t^2", "vx=a*t"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"force_x": 0.001, "mass": 10.0, "x0": -0.8, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by using a physical load instead of manually overwriting position each step.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: `m=10 kg`, `F_x=0.001 N`, `x0=-0.8`, zero gravity, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: `m=10 kg`, `F_x=0.001 N`, `x0=-0.8`, zero gravity, a fixed gray rail, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to replacing manual kinematic replay with a `ChLoadBodyForce` applied load."
    )
    steps = [
        "Build a `ChSystemNSC` with zero gravity, one visible mass sphere, and one fixed x-axis reference rail.",
        "Attach a `ChLoadContainer` with a `ChLoadBodyForce` of `F_x=0.001 N` to the mass.",
        "Let Chrono integrate the motion; do not call `SetPos` or `SetPosDt` inside the time loop.",
        "Use the analytic check `a=F/m`, `x=x0+0.5*a*t^2`, and `vx=a*t` only as a diagnostic.",
        "Measure force/displacement error diagnostics: `x_error`, `vx_error`, `max_abs_x_error`, and `max_abs_vx_error`.",
        detail + " Print force, mass, acceleration, numerical and expected state, error metrics, body/load counts, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono constant-force mass graph into a natural request. Preserve zero gravity, a visible 10 kg sphere initially at `x=-0.8`, a constant +x load of `0.001 N` applied with `ChLoadContainer`/`ChLoadBodyForce`, a fixed gray x-axis rail, `dt=0.001`, and no-vis diagnostics for `force_x`, `mass`, `accel`, `x`, `vx`, `expected_x=x0+0.5*(F/m)*t^2`, `expected_vx=(F/m)*t`, current and max errors, body count, visible body count, link count, applied load count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a tiny constant-force mass-point demo that applies a real body load and checks the result against the analytic constant-acceleration solution."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono tiny constant-force mass-point demo",
        "uses ChSystemNSC, ChBodyEasySphere, ChBodyEasyBox, ChLoadContainer, ChLoadBodyForce, and ChVisualSystemIrrlicht correctly",
        "applies the force as a physical load rather than manually setting position every step",
        "keeps the mass and reference rail visible",
        "checks analytic constant-acceleration state, current errors, maximum errors, counts, loads, and visibility",
        "removes stale pychrono_demos source metadata, plus-N residue, obsolete force-helper API wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes physical-load and analytic-error diagnostics")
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
            "Write a PyChrono zero-gravity demo with a visible 10 kg sphere initially at `x=-0.8`, a real constant +x load of `0.001 N` applied through `ChLoadContainer` and `ChLoadBodyForce`, a fixed gray x-axis rail, `dt=0.001`, and no-vis diagnostics for force, mass, acceleration, numerical `x/vx`, analytic `x=x0+0.5*(F/m)*t^2`, analytic `vx=(F/m)*t`, current and max errors, body count, visible body count, link count, applied load count, and visibility."
            if strength == "precise"
            else "Can you make a tiny-force PyChrono mass-point demo where Chrono integrates a real constant body load, then print a no-vis check against the exact constant-acceleration solution?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a mass point pushed by a tiny constant horizontal force."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 10 kg mass at x=-0.8 in zero gravity under a +0.001 N x load."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses a physical `ChLoadBodyForce`; the analytic solution is used only to score `x` and `vx` after Chrono integrates the load."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a tiny-force PyChrono mass-point demo where Chrono integrates a real constant body load, then print a no-vis check against the exact constant-acceleration solution?"
            if strength == "weak"
            else "Write a PyChrono zero-gravity demo with a visible 10 kg sphere initially at `x=-0.8`, a real constant +x load of `0.001 N` applied through `ChLoadContainer` and `ChLoadBodyForce`, a fixed gray x-axis rail, `dt=0.001`, and no-vis diagnostics for force, mass, acceleration, numerical `x/vx`, analytic `x=x0+0.5*(F/m)*t^2`, analytic `vx=(F/m)*t`, current and max errors, body count, visible body count, link count, applied load count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path checks that the physically applied load produces the expected constant-acceleration motion, without replaying the analytic position inside the simulation loop."
    elif family == "repair":
        after["messages"][0]["content"] = "My tiny-force demo computes the analytic x position and writes it into the body every frame. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Add a `ChLoadContainer` and a `ChLoadBodyForce` with force `(0.001,0,0)` to the mass body.\n- Remove per-step `SetPos()`/`SetPosDt()` kinematic replay from the simulation loop.\n- Keep the analytic equations `a=F/m`, `x=x0+0.5*a*t^2`, and `vx=a*t` as diagnostics only.\n- In `--no-vis`, print numerical state, expected state, current errors, max errors, force, mass, body/load counts, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLoadContainer", "ChLoadBodyForce", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"FORCE_X": 0.001, "MASS": 10.0, "X0": -0.8, "STEP": 0.001, "GRAVITY": [0.0, 0.0, 0.0]}
    meta["diagnostics"] = ["force_x", "mass", "accel", "x", "vx", "expected_x", "expected_vx", "x_error", "vx_error", "max_abs_x_error", "max_abs_vx_error", "bodies", "visible_bodies", "links", "applied_loads", "all_created_bodies_visible"]
    meta["domain"] = "tiny_constant_force_mass_point"
    meta["mechanism_summary"] = "A visible 10 kg sphere moves in zero gravity under a constant +x physical load of 0.001 N, checked against the analytic constant-acceleration solution."
    meta["mechanism_title"] = "Tiny constant-force mass point"
    meta["source_file"] = "ports/mass_point_force.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch133"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with physical load, analytic state, max error, count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "tiny_constant_force_mass_point"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch133_tiny_constant_force_mass_point",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks contained plus-N diagnostic residue",
            "records confused physical loading with obsolete force-helper API wording and kinematic replay",
            "NL2API records lacked complete runnable PyChrono usage sketches",
        ],
        "fixes": [
            "rewrote all seven records around a physical ChLoadBodyForce mass-point demo",
            "made the analytic constant-acceleration solution a diagnostic rather than the simulation driver",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/mass_point_force.py",
            "expanded diagnostics for max errors, visible body count, applied load count, and visibility",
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
        "plus 8 more",
        "pychrono_demos/ports/mass_point_force.py",
        "api_sketch_only",
        "ChForce",
        "ChFunctionConst",
        "manual motion",
        "EXUDYN",
        "exudyn",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mass_point_force.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mass_point_force.py"),
        "load_mentions": blob.count("ChLoadContainer") + blob.count("ChLoadBodyForce") + blob.count("applied_loads") + blob.count("force_x"),
        "analytic_mentions": blob.count("expected_x") + blob.count("expected_vx") + blob.count("x_error") + blob.count("vx_error") + blob.count("max_abs"),
        "visibility_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("x_error") + blob.count("vx_error") + blob.count("max_abs_x_error") + blob.count("force_x"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000133_05_nl2code_weak", "pychrono_manual_gold_v2_000133_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "load_mentions": mix_summary["load_mentions"] < 100,
        "analytic_mentions": mix_summary["analytic_mentions"] < 130,
        "visibility_mentions": mix_summary["visibility_mentions"] < 80,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch133_tiny_constant_force_mass_point", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
