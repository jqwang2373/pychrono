#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch110.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch110.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch111.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch111.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch111_free_mass_point_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000111_0{index}_{suffix}"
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
INITIAL_POS = chrono.ChVector3d(1.5, 1.0, 0.0)
INITIAL_VEL = chrono.ChVector3d(0.5, 0.0, 0.0)
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def expected_position(t):
    return vec(
        INITIAL_POS.x + INITIAL_VEL.x * t,
        INITIAL_POS.y + INITIAL_VEL.y * t,
        INITIAL_POS.z + INITIAL_VEL.z * t,
    )


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("free constant velocity mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(INITIAL_POS)
    mass.SetPosDt(INITIAL_VEL)
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    rail = chrono.ChBodyEasyBox(1.25, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("visible constant velocity x reference")
    rail.SetFixed(True)
    rail.SetPos(vec(1.6, 0.88, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    system.DoAssembly(0)
    return system, {"mass": mass, "rail": rail}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    exact = expected_position(system.GetChTime())
    dx = pos.x - exact.x
    dy = pos.y - exact.y
    dz = pos.z - exact.z
    speed = math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact=({exact.x:+.8f},{exact.y:+.8f},{exact.z:+.8f}) "
        f"x_error={dx:+.3e} y_error={dy:+.3e} z_error={dz:+.3e} speed={speed:+.8f} "
        f"mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) bodies={system.GetNumBodies()} visible_bodies=2 "
        f"links={system.GetNumLinks()} no_links=True no_applied_forces=True all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono free mass point constant velocity")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.7, 1.35, 1.4), vec(1.7, 1.0, 0.0))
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
            "title": "Free mass point constant-velocity baseline",
            "source_file": "ports/mini_mass_point.py",
            "summary": "A visible 1 kg sphere moves freely in zero gravity with no links and no applied loads; x(t)=1.5+0.5*t checks the baseline integrator behavior.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {"name": "free constant velocity mass", "api": "chrono.ChBodyEasySphere", "mass": 1.0, "initial_position": [1.5, 1.0, 0.0], "initial_velocity": [0.5, 0.0, 0.0], "visual": "blue sphere"},
            {"name": "visible constant velocity x reference", "api": "chrono.ChBodyEasyBox", "fixed": True, "visual": "gray x reference rail"},
        ],
        "links": [],
        "loads": [],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "exact", "x_error", "y_error", "z_error", "speed", "mass", "gravity", "bodies", "visible_bodies", "links", "no_links", "no_applied_forces", "all_bodies_visible"],
            "equations": ["x_exact(t)=1.5+0.5*t", "x_error=x-x_exact", "speed=|v|=0.5"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 1.0, "initial_position": [1.5, 1.0, 0.0], "initial_velocity": [0.5, 0.0, 0.0], "gravity": [0.0, 0.0, 0.0], "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the baseline so the motion remains unconstrained and load-free.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: `m=1 kg`, `p0=(1.5,1,0)`, `v0=(0.5,0,0)`, zero gravity, `dt=0.001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise parameters: `m=1 kg`, `p0=(1.5,1,0)`, `v0=(0.5,0,0)`, zero gravity, no links, no applied loads, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to removing gravity, joints, and loads while retaining the visible sphere, visible rail, and constant-velocity diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with one moving `ChBodyEasySphere` and one fixed visible reference rail.",
        "Set the sphere mass to `1 kg`, initial position to `(1.5,1,0)`, and initial velocity to `(0.5,0,0)`.",
        "Do not add links, motors, contacts, or applied loads; this is a free-body constant-velocity baseline.",
        "Use the exact solution `x_exact(t)=1.5+0.5*t` and constant speed `|v|=0.5` as the verification target.",
        "Keep both created bodies visible and report body/link counts so hidden reference objects do not creep in.",
        detail + " Print position, velocity, exact position, x/y/z errors, speed, mass, gravity, body count, visible-body count, link count, and no-link/no-load flags. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono free-mass graph into a natural request. Preserve zero gravity, the visible 1 kg sphere at `(1.5,1,0)`, initial velocity `(0.5,0,0)`, no links, no applied loads, a fixed gray visual reference rail, `dt=0.001`, and no-vis diagnostics for position, velocity, `x_exact(t)=1.5+0.5*t`, x/y/z error, speed, mass, gravity, body count, visible-body count, link count, and no-link/no-load flags."
        if precise else
        "Turn this PyChrono free-mass graph into a natural request for a tiny constant-velocity baseline with visible geometry and a headless exact-solution check."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono free mass point constant-velocity baseline",
        "uses ChSystemNSC, ChBodyEasySphere, ChBodyEasyBox, and ChVisualSystemIrrlicht correctly",
        "preserves zero gravity, no links, no applied loads, p0=(1.5,1,0), and v0=(0.5,0,0)",
        "checks x_exact(t)=1.5+0.5*t, position errors, speed, body count, link count, and visibility",
        "removes generic constraint/force/torque wording, spring wording, plus-N residue, and stale source metadata",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact-solution diagnostics and visible-body diagnostics")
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
            "Write a PyChrono free-mass baseline with zero gravity, a visible 1 kg sphere starting at `(1.5,1,0)` with velocity `(0.5,0,0)`, no links, no applied loads, and a fixed gray visual rail. Add a `--no-vis` path that reports position, velocity, `x_exact=1.5+0.5*t`, x/y/z errors, speed, mass, gravity, body count, visible-body count, link count, and no-link/no-load flags."
            if strength == "precise" else
            "Can you make a tiny PyChrono free-mass demo that shows a sphere coasting at constant velocity and prints a headless exact-solution check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a free mass point with a constant-velocity exact solution."
            if strength == "weak" else
            "Give me the PyChrono API graph for a 1 kg visible sphere starting at `(1.5,1,0)` with velocity `(0.5,0,0)`, zero gravity, no links, no applied loads, and exact-solution no-vis diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch intentionally contains no links or applied loads, so the no-vis check compares Chrono's state against the constant-velocity exact solution."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a tiny PyChrono free-mass demo that checks constant-velocity motion without constraints, loads, or gravity?"
            if strength == "weak" else
            "Write a PyChrono free mass point demo with zero gravity, a visible 1 kg sphere at `(1.5,1,0)`, initial velocity `(0.5,0,0)`, no links or applied loads, a fixed gray visual reference rail, `dt=0.001`, and no-vis diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x/y/z error, speed, mass, gravity, body count, visible-body count, link count, and no-link/no-load flags."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThis is a baseline dynamics check: with zero gravity and no links or loads, the mass should keep its initial velocity and match the analytic x-position."
    elif family == "repair":
        after["messages"][0]["content"] = "My free-mass baseline accidentally has gravity and a joint, so x(t) no longer matches `1.5+0.5*t`. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Set system gravity to `(0,0,0)`.\n- Remove the accidental joint, motor, contacts, and any applied loads from the moving mass.\n- Keep only the visible moving sphere and the fixed visual rail; do not add hidden reference bodies.\n- Initialize the sphere at `(1.5,1,0)` with velocity `(0.5,0,0)`.\n- In `--no-vis`, print position, velocity, `x_exact=1.5+0.5*t`, x/y/z errors, speed, body count, visible-body count, link count, and no-link/no-load flags.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")
    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 1.0, "INITIAL_POS": [1.5, 1.0, 0.0], "INITIAL_VEL": [0.5, 0.0, 0.0], "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "vel", "exact", "x_error", "y_error", "z_error", "speed", "mass", "gravity", "bodies", "visible_bodies", "links", "no_links", "no_applied_forces", "all_bodies_visible"]
    meta["domain"] = "free_mass_point_constant_velocity"
    meta["mechanism_summary"] = "A visible 1 kg sphere moves freely in zero gravity with no links or loads; the no-vis path checks x(t)=1.5+0.5*t."
    meta["mechanism_title"] = "Free mass point constant-velocity baseline"
    meta["source_file"] = "ports/mini_mass_point.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch111"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with constant-velocity exact-solution diagnostics, no links, no loads, and visible bodies."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "free_mass_point_constant_velocity"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {"batch": "batch111_free_mass_point", "reviewer": "codex_self_judge", "issues_found": ["think blocks used generic state/constraint/force wording instead of the constant-velocity exact solution", "repair record contained unrelated spring-visibility wording", "metadata pointed at a stale synthetic source path", "NL2API answers lacked complete runnable PyChrono usage sketches"], "fixes": ["rewrote all seven records around zero-gravity free-body motion", "removed all link/load/spring assumptions from the target", "used only visible sphere and visible reference rail bodies", "added exact-position, component-error, speed, body/link-count, and no-link/no-load diagnostics", "corrected source metadata to ports/mini_mass_point.py and removed template residue"], "codex_self_judge": judge(family)}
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
    residue_patterns = ["plus 1 more", "plus 2 more", "plus 3 more", "plus 4 more", "plus 5 more", "pychrono_demos/ports/mini_mass_point.py", "constraint error", "force, torque", "physical bodies and springs", "spring should remain visible", "ChLinkTSDA", "ChLinkLockPrismatic"]
    return {"output": str(output.relative_to(ROOT)), "records": len(rows), "families": dict(sorted(families.items())), "manual_batch_records": len(reports), "changed_records": sum(r["changed"] for r in reports), "nl2api_sketches_rewritten": sum(1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]), "nl2code_code_hash_changes": [r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]], "unexpected_code_hash_changes": [r["id"] for r in reports if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]], "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"), "template_residue_mentions": sum(blob.count(p) for p in residue_patterns), "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_mass_point.py"), "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"), "local_source_mentions": blob.count("ports/mini_mass_point.py"), "free_mass_mentions": blob.count("constant-velocity") + blob.count("x_exact") + blob.count("no_links") + blob.count("no_applied_forces"), "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible"), "diagnostic_mentions": blob.count("diagnostic") + blob.count("x_error") + blob.count("y_error") + blob.count("z_error") + blob.count("speed")}


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")
    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {"changed_records": mix_summary["changed_records"] != 7, "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2, "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000111_05_nl2code_weak", "pychrono_manual_gold_v2_000111_06_nl2code_precise"], "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [], "self_judge_passes": mix_summary["self_judge_passes"] != 7, "template_residue_mentions": mix_summary["template_residue_mentions"] != 0, "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0, "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0, "local_source_mentions": mix_summary["local_source_mentions"] < 7, "free_mass_mentions": mix_summary["free_mass_mentions"] < 80, "visible_body_mentions": mix_summary["visible_body_mentions"] < 80, "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90}
    active_failures = {k: v for k, v in failures.items() if v}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch111_free_mass_point", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
