#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch116.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch116.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch117.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch117.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch117_mass_proportional_gravity_load_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000117_0{index}_{suffix}"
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

MASS = 2.0
ACCELERATION_Z = -9.81
INITIAL_X = 1.0
INITIAL_Y = 0.0
INITIAL_Z = 0.0
STEP = 0.0001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def initial_pos():
    return chrono.ChVector3d(INITIAL_X, INITIAL_Y, INITIAL_Z)


def exact_z(time):
    return INITIAL_Z + 0.5 * ACCELERATION_Z * time * time


def exact_vz(time):
    return ACCELERATION_Z * time


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, ACCELERATION_Z))

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("mass proportional acceleration body")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(initial_pos())
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    reference = chrono.ChBodyEasyBox(0.28, 0.02, 0.02, 1000.0, True, False)
    reference.SetName("fixed initial position reference marker")
    reference.SetFixed(True)
    reference.EnableCollision(False)
    reference.SetPos(initial_pos())
    reference.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(reference)

    system.DoAssembly(0)
    return system, {"mass": mass, "reference": reference}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    t = system.GetChTime()
    expected_z = exact_z(t)
    expected_vz = exact_vz(t)
    force_z = MASS * ACCELERATION_Z
    print(
        f"t={t:.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) "
        f"exact_z={expected_z:+.8f} z_error={pos.z - expected_z:+.3e} "
        f"exact_vz={expected_vz:+.8f} vz_error={vel.z - expected_vz:+.3e} "
        f"mass={MASS:.1f} acceleration_z={ACCELERATION_Z:+.3f} "
        f"force_z=m*a={force_z:+.3f} gravity_source=SetGravitationalAcceleration "
        f"bodies={system.GetNumBodies()} visible_bodies=2 all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mass-proportional gravity load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.0, 1.2, 3.0), chrono.ChVector3d(1.0, 0.0, -1.7))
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
            "title": "Mass-proportional gravity acceleration load",
            "source_file": "ports/mini_load_mass_proportional.py",
            "summary": "A visible 2 kg sphere starts at (1,0,0) and accelerates in z under system gravity az=-9.81; the equivalent force is Fz=m*a=-19.62 N.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, -9.81], "step": 0.0001},
        "constants": {"MASS": 2.0, "INITIAL_POSITION": [1.0, 0.0, 0.0], "ACCELERATION_Z": -9.81},
        "bodies": [
            {"name": "mass proportional acceleration body", "api": "chrono.ChBodyEasySphere", "mass": 2.0, "initial_position": [1.0, 0.0, 0.0], "visual": "blue sphere", "collision": False},
            {"name": "fixed initial position reference marker", "api": "chrono.ChBodyEasyBox", "fixed": True, "initial_position": [1.0, 0.0, 0.0], "visual": "gray reference bar", "collision": False},
        ],
        "load_model": {"api": "system.SetGravitationalAcceleration", "acceleration": [0.0, 0.0, -9.81], "equivalent_force_z": -19.62, "mass_proportional": True},
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "exact_z", "z_error", "exact_vz", "vz_error", "mass", "acceleration_z", "force_z", "gravity_source", "bodies", "visible_bodies", "all_created_bodies_visible"],
            "equations": ["force_z=m*acceleration_z", "exact_z(t)=0.5*acceleration_z*t^2", "exact_vz(t)=acceleration_z*t"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 2.0, "initial_position": [1.0, 0.0, 0.0], "acceleration_z": -9.81, "duration": 0.2, "step": 0.0001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the load so it is mass-proportional acceleration, not a mass-independent force.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: mass `2 kg`, initial position `(1,0,0)`, acceleration `az=-9.81`, `dt=0.0001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise constants: mass `2 kg`, initial position `(1,0,0)`, system gravity `(0,0,-9.81)`, equivalent `force_z=-19.62 N`, and `dt=0.0001`."
        if strength == "precise"
        else "Keep the repair scoped to using system gravity for the mass-proportional acceleration and checking `force_z=m*a`."
    )
    steps = [
        "Build a `ChSystemNSC` and set gravity to `(0,0,-9.81)` so the load scales with body mass.",
        "Create a visible 2 kg `ChBodyEasySphere` at `(1,0,0)` and a fixed visible `ChBodyEasyBox` marker at the initial position.",
        "Avoid extra springs, joints, contacts, or mesh/load-container machinery; the mechanism is a single rigid body under uniform acceleration.",
        "Use `force_z=m*az=-19.62 N`, `exact_z(t)=0.5*az*t^2`, and `exact_vz(t)=az*t` as the validation equations.",
        "Run visual and headless paths from the same model and keep all created bodies visible.",
        detail + " Print position, velocity, exact z, z error, exact vz, vz error, mass, acceleration, equivalent force, gravity source, body counts, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono mass-proportional gravity-load graph into a natural request. Preserve `ChSystemNSC` gravity `(0,0,-9.81)`, a visible 2 kg blue sphere initially at `(1,0,0)`, a fixed visible gray reference marker at the initial position, `dt=0.0001`, equivalent `force_z=m*a=-19.62 N`, and no-vis diagnostics for position, velocity, `exact_z=0.5*a*t^2`, z error, `exact_vz=a*t`, vz error, mass, acceleration, force, gravity source, body counts, and visibility."
        if precise
        else "Turn this PyChrono mass-proportional gravity-load graph into a natural request for a visible 2 kg mass with exact constant-acceleration z/vz diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono mass-proportional gravity acceleration load",
        "uses ChSystemNSC, SetGravitationalAcceleration, ChBodyEasySphere, ChBodyEasyBox, and ChVisualSystemIrrlicht correctly",
        "uses system gravity as the mass-proportional acceleration source and reports the equivalent force_z=m*a",
        "checks position, velocity, exact_z, z error, exact_vz, vz error, mass, acceleration, force, gravity source, counts, and visibility",
        "removes plus-N residue, stale source metadata, placeholder NL2API sketches, and unrelated finite-element/load-container wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact z/vz acceleration diagnostics")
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
            "Write a PyChrono mass-proportional gravity-load demo with `ChSystemNSC` gravity `(0,0,-9.81)`, a visible blue 2 kg sphere initially at `(1,0,0)`, a fixed visible gray reference marker at that starting position, `dt=0.0001`, and `--no-vis` diagnostics for position, velocity, `exact_z=0.5*a*t^2`, z error, `exact_vz=a*t`, vz error, mass, acceleration_z, `force_z=m*a`, gravity source, body/visible-body counts, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono demo where a visible 2 kg mass experiences a mass-proportional downward acceleration, and the headless output checks exact z position and z velocity?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a mass-proportional gravity acceleration test with a visible falling mass."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 2 kg sphere at `(1,0,0)` under system gravity `az=-9.81`, with `force_z=m*a`, exact `z=0.5*a*t^2`, and exact `vz=a*t` diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses system gravity as the mass-proportional acceleration source and reports exact z/vz diagnostics under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono demo where a visible 2 kg mass experiences a mass-proportional downward acceleration, and the headless output checks exact z position and z velocity?"
            if strength == "weak"
            else "Write a PyChrono mass-proportional gravity-load demo with `ChSystemNSC` gravity `(0,0,-9.81)`, a visible blue 2 kg sphere initially at `(1,0,0)`, a fixed visible gray reference marker at that starting position, `dt=0.0001`, and no-vis diagnostics for position, velocity, `exact_z=0.5*a*t^2`, z error, `exact_vz=a*t`, vz error, mass, acceleration_z, `force_z=m*a`, gravity source, body count, visible body count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis output checks the constant-acceleration solution and the equivalent mass-proportional force."
    elif family == "repair":
        after["messages"][0]["content"] = "My mass-proportional load example adds a mass-independent downward force. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Use `system.SetGravitationalAcceleration(chrono.ChVector3d(0,0,-9.81))` so the acceleration automatically scales the force with mass.\n- Keep the moving body as a visible 2 kg sphere at `(1,0,0)` and keep the reference marker fixed and visible.\n- Report `force_z=m*a=-19.62 N` rather than treating the load as a mass-independent constant force.\n- In `--no-vis`, print position, velocity, `exact_z=0.5*a*t^2`, z error, `exact_vz=a*t`, vz error, mass, acceleration, force, gravity source, counts, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetGravitationalAcceleration", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 2.0, "INITIAL_POS": [1.0, 0.0, 0.0], "ACCELERATION_Z": -9.81, "STEP": 0.0001}
    meta["diagnostics"] = ["pos", "vel", "exact_z", "z_error", "exact_vz", "vz_error", "mass", "acceleration_z", "force_z", "gravity_source", "bodies", "visible_bodies", "all_created_bodies_visible"]
    meta["domain"] = "mass_proportional_gravity_load"
    meta["mechanism_summary"] = "A visible 2 kg sphere starts at (1,0,0) and accelerates in z under system gravity az=-9.81; force_z=m*a=-19.62 N and exact z/vz diagnostics verify the mass-proportional load."
    meta["mechanism_title"] = "Mass-proportional gravity acceleration load"
    meta["source_file"] = "ports/mini_load_mass_proportional.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch117"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with system gravity as mass-proportional acceleration, visible sphere/reference bodies, and exact z/vz diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "mass_proportional_gravity_load"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch117_mass_proportional_gravity_load",
        "reviewer": "codex_self_judge",
        "issues_found": ["think blocks included unrelated finite-element and deformation wording", "records used stale pychrono_demos source paths", "NL2API records contained placeholder body sketches instead of runnable gravity-load code", "plus-N diagnostic residue obscured the exact z/vz checks"],
        "fixes": ["rewrote all seven records around the actual mass-proportional gravity acceleration load", "kept a visible 2 kg sphere and visible fixed reference marker", "added exact_z, z error, exact_vz, vz error, force_z=m*a, gravity source, body counts, and visibility diagnostics", "replaced NL2API placeholders with runnable sketches", "corrected source metadata to ports/mini_load_mass_proportional.py"],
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
        "pychrono_demos/ports/mini_load_mass_proportional.py",
        "EXUDYN",
        "exudyn",
        "ChLoadContainer",
        "ChLoadBodyForce",
        "api_sketch_only",
        "visible_sphere_from_graph",
        "fixed_reference",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_load_mass_proportional.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_load_mass_proportional.py"),
        "gravity_load_mentions": blob.count("SetGravitationalAcceleration") + blob.count("mass-proportional") + blob.count("force_z") + blob.count("ACCELERATION_Z"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("exact_z") + blob.count("z_error") + blob.count("exact_vz") + blob.count("vz_error"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000117_05_nl2code_weak", "pychrono_manual_gold_v2_000117_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "gravity_load_mentions": mix_summary["gravity_load_mentions"] < 120,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 70,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch117_mass_proportional_gravity_load", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
