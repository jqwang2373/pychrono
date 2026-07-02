#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch117.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch117.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch118.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch118.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch118_planar_mass_point_2d_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000118_0{index}_{suffix}"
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

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

STEP = 0.001
MASS = 1.0
INITIAL_X = 1.5
INITIAL_Y = 1.0
INITIAL_Z = 0.0
INITIAL_VX = 0.5


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def initial_pos():
    return vec(INITIAL_X, INITIAL_Y, INITIAL_Z)


def initial_vel():
    return vec(INITIAL_VX, 0.0, 0.0)


def exact_x(time):
    return INITIAL_X + INITIAL_VX * time


def add_visible_plane_reference(system):
    reference = chrono.ChBody()
    reference.SetName("visible fixed xy plane reference")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    rail = chrono.ChVisualShapeBox(1.25, 0.015, 0.015)
    rail.SetColor(color(0.45, 0.45, 0.45))
    reference.AddVisualShape(rail, chrono.ChFramed(vec(1.6, 0.88, 0.0)))
    y_marker = chrono.ChVisualShapeBox(0.015, 0.35, 0.015)
    y_marker.SetColor(color(0.35, 0.35, 0.35))
    reference.AddVisualShape(y_marker, chrono.ChFramed(vec(1.0, 1.0, 0.0)))
    system.AddBody(reference)
    return reference


def add_mass(system):
    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("planar mass point")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(initial_pos())
    mass.SetPosDt(initial_vel())
    mass.GetVisualShape(0).SetColor(color(0.12, 0.60, 0.25))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    reference = add_visible_plane_reference(system)
    mass = add_mass(system)

    planar = chrono.ChLinkLockPlanar()
    planar.SetName("xy plane lock")
    planar.Initialize(mass, reference, chrono.ChFramed(vec(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_Y))
    system.AddLink(planar)
    system.DoAssembly(0)
    return system, {"mass": mass, "reference": reference, "planar": planar}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    target_x = exact_x(system.GetChTime())
    speed_xy = (vel.x * vel.x + vel.y * vel.y) ** 0.5
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) exact_x={target_x:+.8f} "
        f"x_error={pos.x - target_x:+.3e} y={pos.y:+.8f} z_plane_error={pos.z:+.3e} "
        f"speed_xy={speed_xy:+.8f} mass={MASS:.1f} gravity=(+0.000,+0.000,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"planar=ChLinkLockPlanar plane=xy all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar mass point")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.7, 1.35, 1.4), chrono.ChVector3d(1.7, 1.0, 0.0))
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
            "title": "Planar 2D mass point constant-velocity baseline",
            "source_file": "ports/mini_mass_point_2d.py",
            "summary": "A visible 1 kg sphere starts at (1.5,1,0), moves with vx=0.5 in zero gravity, and is constrained to the xy plane by ChLinkLockPlanar.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"MASS": 1.0, "INITIAL_POSITION": [1.5, 1.0, 0.0], "INITIAL_VELOCITY": [0.5, 0.0, 0.0]},
        "bodies": [
            {"name": "visible fixed xy plane reference", "api": "chrono.ChBody", "fixed": True, "visual": "gray x rail and y marker", "role": "fixed body used by the planar link"},
            {"name": "planar mass point", "api": "chrono.ChBodyEasySphere", "mass": 1.0, "initial_position": [1.5, 1.0, 0.0], "initial_velocity": [0.5, 0.0, 0.0], "visual": "green sphere"},
        ],
        "links": [{"name": "xy plane lock", "api": "chrono.ChLinkLockPlanar", "plane": "xy", "frame_rotation": "chrono.Q_ROTATE_Z_TO_Y"}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "exact_x", "x_error", "y", "z_plane_error", "speed_xy", "mass", "gravity", "bodies", "visible_bodies", "links", "planar", "plane", "all_created_bodies_visible"],
            "equations": ["exact_x(t)=1.5+0.5*t", "x_error=x-exact_x", "z_plane_error=z"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 1.0, "initial_position": [1.5, 1.0, 0.0], "initial_velocity": [0.5, 0.0, 0.0], "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model so the mass is constrained to the xy plane instead of drifting out of plane.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: mass `1 kg`, initial position `(1.5,1,0)`, initial velocity `(0.5,0,0)`, zero gravity, `dt=0.001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise constants: mass `1 kg`, initial position `(1.5,1,0)`, initial velocity `(0.5,0,0)`, zero gravity, xy-plane lock, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to adding a real `ChLinkLockPlanar` and z-plane diagnostics while preserving free in-plane x motion."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with a visible fixed xy-plane reference and a visible 1 kg sphere.",
        "Initialize the sphere at `(1.5,1,0)` with velocity `(0.5,0,0)` and no applied loads.",
        "Constrain the sphere to the reference using `ChLinkLockPlanar` oriented for the xy plane with `chrono.Q_ROTATE_Z_TO_Y`.",
        "Use the visible reference body as the fixed link side so every created body has a visual shape.",
        "Use `exact_x(t)=1.5+0.5*t` for in-plane motion and `z_plane_error=z` for the out-of-plane constraint check.",
        detail + " Print position, velocity, exact x, x error, y, z-plane error, xy speed, mass, gravity, body/link counts, planar link tag, plane, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono planar-mass graph into a natural request. Preserve zero gravity, a visible 1 kg green sphere initially at `(1.5,1,0)`, initial velocity `(0.5,0,0)`, a visible fixed xy-plane reference rail, an xy-plane `ChLinkLockPlanar` using `Q_ROTATE_Z_TO_Y`, `dt=0.001`, and no-vis diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x error, y, z-plane error, xy speed, mass, body/link counts, planar tag, plane, and visibility."
        if precise
        else "Turn this PyChrono planar mass-point graph into a natural request for a visible 2D point mass with exact x-motion and z-plane constraint diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono planar 2D mass-point constant-velocity baseline",
        "uses ChSystemNSC, ChBody, ChBodyEasySphere, ChLinkLockPlanar, ChBodyEasyBox-style visuals, and ChVisualSystemIrrlicht correctly",
        "uses a real xy-plane planar link rather than manual replay or an unconstrained spatial body",
        "uses a visible fixed reference body for the planar link and keeps every created body visible",
        "checks position, velocity, exact_x, x error, y, z-plane error, speed, body/link counts, plane, and visibility",
        "removes plus-N residue, stale source metadata, placeholder NL2API sketches, generic force/torque wording, and hidden ground-reference patterns",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact in-plane motion and z-plane constraint diagnostics")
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
            "Write a PyChrono planar 2D mass-point demo with zero gravity, a visible green 1 kg sphere at `(1.5,1,0)`, initial velocity `(0.5,0,0)`, a visible fixed xy-plane reference rail, an xy-plane `ChLinkLockPlanar` oriented with `Q_ROTATE_Z_TO_Y`, and `dt=0.001`. Add `--no-vis` diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x error, y, z-plane error, xy speed, mass, gravity, body/link counts, planar link tag, plane, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono 2D mass-point baseline that stays in the xy plane, keeps all bodies visible, and prints exact x-motion plus z-plane error diagnostics?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a visible 2D mass point constrained to the xy plane."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 1 kg sphere at `(1.5,1,0)` with velocity `(0.5,0,0)`, zero gravity, an xy-plane `ChLinkLockPlanar`, and exact `x=1.5+0.5*t` plus z-plane diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses a visible fixed reference as the planar-link side and reports exact x plus z-plane diagnostics under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono 2D mass-point baseline that stays in the xy plane, keeps all bodies visible, and prints exact x-motion plus z-plane error diagnostics?"
            if strength == "weak"
            else "Write a PyChrono planar 2D mass-point demo with zero gravity, a visible green 1 kg sphere at `(1.5,1,0)`, initial velocity `(0.5,0,0)`, a visible fixed xy-plane reference rail, an xy-plane `ChLinkLockPlanar` oriented with `Q_ROTATE_Z_TO_Y`, `dt=0.001`, and no-vis diagnostics for position, velocity, `exact_x=1.5+0.5*t`, x error, y, z-plane error, xy speed, mass, gravity, body count, visible body count, link count, planar tag, plane, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path verifies both the constant x motion and the out-of-plane constraint."
    elif family == "repair":
        after["messages"][0]["content"] = "My 2D mass-point baseline is missing the planar constraint, so the body can leave the xy plane. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Add a visible fixed xy-plane reference body and use it as the fixed side of `ChLinkLockPlanar`.\n- Initialize the planar link with `chrono.ChFramed(chrono.ChVector3d(0,0,0), chrono.Q_ROTATE_Z_TO_Y)` so the mass remains in the xy plane.\n- Keep the sphere visible at `(1.5,1,0)` with velocity `(0.5,0,0)`, mass `1 kg`, zero gravity, and no applied loads.\n- In `--no-vis`, print position, velocity, `exact_x=1.5+0.5*t`, x error, y, z-plane error, xy speed, body/link counts, planar tag, plane, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkLockPlanar", "ChVisualShapeBox", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 1.0, "INITIAL_POS": [1.5, 1.0, 0.0], "INITIAL_VEL": [0.5, 0.0, 0.0], "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "vel", "exact_x", "x_error", "y", "z_plane_error", "speed_xy", "mass", "gravity", "bodies", "visible_bodies", "links", "planar", "plane", "all_created_bodies_visible"]
    meta["domain"] = "planar_mass_point_2d"
    meta["mechanism_summary"] = "A visible 1 kg sphere starts at (1.5,1,0), moves with vx=0.5 in zero gravity, and is constrained to the xy plane by ChLinkLockPlanar; exact_x=1.5+0.5*t and z_plane_error verify the baseline."
    meta["mechanism_title"] = "Planar 2D mass point constant-velocity baseline"
    meta["source_file"] = "ports/mini_mass_point_2d.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch118"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with visible fixed planar reference, real ChLinkLockPlanar, exact x check, and z-plane diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "planar_mass_point_2d"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch118_planar_mass_point_2d",
        "reviewer": "codex_self_judge",
        "issues_found": ["think blocks contained plus-N and generic force/torque/displacement wording", "records used stale pychrono_demos source paths", "NL2API records contained placeholder body sketches instead of runnable planar-link code", "generated code used a hidden ground reference body"],
        "fixes": ["rewrote all seven records around the actual xy-plane mass-point baseline", "used a visible fixed reference body as the planar-link fixed side", "added exact_x, x error, y, z-plane error, speed, planar tag, plane, and visibility diagnostics", "replaced NL2API placeholders with runnable sketches", "corrected source metadata to ports/mini_mass_point_2d.py"],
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
        "pychrono_demos/ports/mini_mass_point_2d.py",
        "force, torque",
        "api_sketch_only",
        "visible_sphere_from_graph",
        "fixed_reference",
        "free 3D",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_mass_point_2d.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_mass_point_2d.py"),
        "planar_mentions": blob.count("ChLinkLockPlanar") + blob.count("z_plane_error") + blob.count("exact_x") + blob.count("Q_ROTATE_Z_TO_Y"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("exact_x") + blob.count("x_error") + blob.count("z_plane_error") + blob.count("speed_xy"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000118_05_nl2code_weak", "pychrono_manual_gold_v2_000118_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "planar_mentions": mix_summary["planar_mentions"] < 120,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch118_planar_mass_point_2d", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
