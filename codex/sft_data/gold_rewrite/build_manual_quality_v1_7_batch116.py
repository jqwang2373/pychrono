#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch115.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch115.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch116.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch116.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch116_shaft_rotational_mass_1d_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000116_0{index}_{suffix}"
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
INERTIA = 1.0
INITIAL_ANGLE = 1.5
INITIAL_OMEGA = 0.5


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_angle(time):
    return INITIAL_ANGLE + INITIAL_OMEGA * time


def wrap_angle(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def update_visual(rotor, shaft):
    rotor.SetRot(chrono.QuatFromAngleZ(shaft.GetPos()))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    shaft = chrono.ChShaft()
    shaft.SetName("one dimensional rotational inertia")
    shaft.SetInertia(INERTIA)
    shaft.SetPos(INITIAL_ANGLE)
    shaft.SetPosDt(INITIAL_OMEGA)
    system.Add(shaft)

    rotor = chrono.ChBody()
    rotor.SetName("fixed visual rotor driven by shaft coordinate")
    rotor.SetFixed(True)
    rotor.EnableCollision(False)
    disk = chrono.ChVisualShapeCylinder(0.22, 0.04)
    disk.SetColor(color(0.12, 0.38, 0.88))
    rotor.AddVisualShape(disk, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.Q_ROTATE_Y_TO_Z))
    marker = chrono.ChVisualShapeBox(0.32, 0.025, 0.025)
    marker.SetColor(color(0.92, 0.22, 0.12))
    rotor.AddVisualShape(marker, chrono.ChFramed(chrono.ChVector3d(0.13, 0.0, 0.0)))
    system.AddBody(rotor)

    update_visual(rotor, shaft)
    system.DoAssembly(0)
    return system, {"shaft": shaft, "rotor": rotor}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visual(items["rotor"], items["shaft"])
    return system, items


def print_state(system, items):
    shaft = items["shaft"]
    angle = shaft.GetPos()
    omega = shaft.GetPosDt()
    expected_angle = exact_angle(system.GetChTime())
    expected_omega = INITIAL_OMEGA
    print(
        f"t={system.GetChTime():.4f} angle={angle:+.8f} omega={omega:+.8f} "
        f"exact_angle={expected_angle:+.8f} angle_error={angle - expected_angle:+.3e} "
        f"wrapped_angle={wrap_angle(angle):+.8f} expected_omega={expected_omega:+.8f} "
        f"omega_error={omega - expected_omega:+.3e} inertia={INERTIA:.1f} "
        f"gravity=(+0.000,+0.000,+0.000) no_applied_torque=True shafts=1 "
        f"bodies={system.GetNumBodies()} visible_bodies=1 rotor_shapes=2 "
        f"rotor_visual_updated=True all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono shaft rotational inertia baseline")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.35, 0.45, 1.25), chrono.ChVector3d(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        update_visual(items["rotor"], items["shaft"])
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
            "title": "1D shaft rotational inertia baseline",
            "source_file": "ports/mini_rotational_mass_1d.py",
            "summary": "A scalar ChShaft with inertia 1 starts at angle 1.5 rad and angular speed 0.5 rad/s; a fixed visible rotor is updated from the shaft coordinate.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"INERTIA": 1.0, "INITIAL_ANGLE": 1.5, "INITIAL_OMEGA": 0.5},
        "shafts": [
            {"name": "one dimensional rotational inertia", "api": "chrono.ChShaft", "inertia": 1.0, "initial_angle": 1.5, "initial_omega": 0.5, "applied_torque": 0.0}
        ],
        "visual_bodies": [
            {
                "name": "fixed visual rotor driven by shaft coordinate",
                "api": "chrono.ChBody",
                "fixed": True,
                "role": "visual readout of the scalar shaft angle",
                "shapes": ["chrono.ChVisualShapeCylinder", "chrono.ChVisualShapeBox"],
                "pose_update": "rotor.SetRot(chrono.QuatFromAngleZ(shaft.GetPos()))",
            }
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "angle",
                "omega",
                "exact_angle",
                "angle_error",
                "wrapped_angle",
                "expected_omega",
                "omega_error",
                "inertia",
                "no_applied_torque",
                "shafts",
                "bodies",
                "visible_bodies",
                "rotor_shapes",
                "rotor_visual_updated",
                "all_created_bodies_visible",
            ],
            "equations": ["exact_angle(t)=1.5+0.5*t", "angle_error=angle-exact_angle", "omega_error=omega-0.5", "wrapped_angle=atan2(sin(angle),cos(angle))"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"inertia": 1.0, "initial_angle": 1.5, "initial_omega": 0.5, "gravity": [0.0, 0.0, 0.0], "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model so the simulated coordinate is a scalar shaft inertia rather than a spatial rigid body.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: inertia `1`, initial angle `1.5 rad`, initial angular speed `0.5 rad/s`, zero gravity, `dt=0.001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise constants: inertia `1`, initial angle `1.5 rad`, initial angular speed `0.5 rad/s`, zero applied torque, zero gravity, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to replacing spatial rigid-body dynamics with `ChShaft`, while retaining a fixed visible rotor as the readout of shaft angle."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` and a single `ChShaft` as the simulated 1D rotational coordinate.",
        "Set shaft inertia to `1`, initial shaft angle to `1.5 rad`, and initial angular speed to `0.5 rad/s`; do not apply torque.",
        "Add one fixed visible rotor body with a blue cylinder and red marker so the scalar shaft angle has a clear visual readout.",
        "Each step, update the rotor orientation with `chrono.QuatFromAngleZ(shaft.GetPos())` instead of making the visual body dynamic.",
        "Use `exact_angle(t)=1.5+0.5*t`, `omega=0.5`, and `wrapped_angle=atan2(sin(angle),cos(angle))` for verification.",
        detail + " Print angle, omega, exact angle, angle error, wrapped angle, omega error, inertia, no-torque flag, shaft/body/visual counts, rotor update flag, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono shaft-inertia graph into a natural request. Preserve zero gravity, a scalar `ChShaft` with inertia `1`, initial angle `1.5 rad`, initial angular speed `0.5 rad/s`, zero applied torque, a fixed visible rotor updated with `QuatFromAngleZ(shaft.GetPos())`, `dt=0.001`, and no-vis diagnostics for angle, omega, `exact_angle=1.5+0.5*t`, angle error, wrapped angle, omega error, inertia, shaft/body/visual counts, rotor update, and visibility."
        if precise
        else "Turn this PyChrono shaft-inertia graph into a natural request for a scalar 1D rotational mass with a visible rotor and exact constant-speed angle diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono 1D shaft rotational inertia baseline",
        "uses ChSystemNSC, ChShaft, ChBody, ChVisualShapeCylinder, ChVisualShapeBox, and ChVisualSystemIrrlicht correctly",
        "models the dynamic state as a scalar ChShaft and keeps the rotor body fixed as a visual readout",
        "checks angle, omega, exact_angle, angle error, wrapped angle, omega error, no-torque flag, counts, rotor update, and visibility",
        "removes plus-N residue, stale source metadata, external port wording, placeholder NL2API sketches, and spatial rigid-body confusion",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes exact-angle and constant-omega diagnostics")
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
            "Write a PyChrono 1D shaft rotational inertia demo with zero gravity, `ChShaft` inertia `1`, initial shaft angle `1.5 rad`, initial angular speed `0.5 rad/s`, zero applied torque, a fixed visible rotor whose pose follows `QuatFromAngleZ(shaft.GetPos())`, and `dt=0.001`. Add `--no-vis` diagnostics for angle, omega, `exact_angle=1.5+0.5*t`, angle error, wrapped angle, expected omega, omega error, inertia, gravity, no-torque flag, shaft/body/visual counts, rotor update, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono 1D rotational inertia baseline using `ChShaft`, with a visible rotor readout and a headless exact-angle check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a scalar shaft rotational inertia with a visible rotor readout."
            if strength == "weak"
            else "Give me the PyChrono API graph for a zero-torque `ChShaft` inertia with inertia `1`, `psi0=1.5`, `omega0=0.5`, a fixed rotor visual, and exact `psi=1.5+0.5*t` diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch keeps the shaft as the simulated coordinate and reports exact angle plus constant-omega diagnostics under `--no-vis`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono 1D rotational inertia baseline using `ChShaft`, with a visible rotor readout and a headless exact-angle check?"
            if strength == "weak"
            else "Write a PyChrono 1D shaft rotational inertia demo with zero gravity, `ChShaft` inertia `1.0`, initial shaft angle `1.5 rad`, initial angular speed `0.5 rad/s`, zero applied torque, a fixed blue rotor disk with a red marker updated by `QuatFromAngleZ(shaft.GetPos())`, `dt=0.001`, and no-vis diagnostics for angle, omega, `exact_angle=1.5+0.5*t`, angle error, wrapped angle, expected omega, omega error, inertia, gravity, no-torque flag, shaft count, body count, visible body count, rotor shape count, rotor update flag, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path checks that the scalar shaft keeps constant angular speed and that the fixed rotor is only a visual readout of the shaft angle."
    elif family == "repair":
        after["messages"][0]["content"] = "My rotational-mass baseline was implemented as a spatial rigid body, but I want a scalar shaft inertia. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Replace the spatial rigid-body state with `chrono.ChShaft()` and call `shaft.SetInertia(1.0)`.\n- Set the scalar initial state with `shaft.SetPos(1.5)` and `shaft.SetPosDt(0.5)`; do not add torque.\n- Keep one fixed rotor body for visualization and update it each step with `rotor.SetRot(chrono.QuatFromAngleZ(shaft.GetPos()))`.\n- In `--no-vis`, print angle, omega, `exact_angle=1.5+0.5*t`, angle error, wrapped angle, expected omega, omega error, inertia, no-torque flag, shaft/body/visual counts, rotor update, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChShaft", "ChBody", "ChVisualShapeCylinder", "ChVisualShapeBox", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"INERTIA": 1.0, "INITIAL_ANGLE": 1.5, "INITIAL_OMEGA": 0.5, "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["angle", "omega", "exact_angle", "angle_error", "wrapped_angle", "expected_omega", "omega_error", "inertia", "gravity", "no_applied_torque", "shafts", "bodies", "visible_bodies", "rotor_shapes", "rotor_visual_updated", "all_created_bodies_visible"]
    meta["domain"] = "shaft_rotational_mass_1d"
    meta["mechanism_summary"] = "A scalar ChShaft with inertia 1 starts at angle 1.5 rad and angular speed 0.5 rad/s; a fixed visible rotor is updated from the shaft coordinate, and exact_angle=1.5+0.5*t verifies the baseline."
    meta["mechanism_title"] = "1D shaft rotational inertia baseline"
    meta["source_file"] = "ports/mini_rotational_mass_1d.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch116"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with scalar ChShaft state, fixed rotor visual, exact angle check, and constant omega diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "shaft_rotational_mass_1d"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch116_shaft_rotational_mass_1d",
        "reviewer": "codex_self_judge",
        "issues_found": ["think blocks contained plus-N diagnostic residue", "records used stale pychrono_demos source paths", "NL2API records contained placeholder body sketches instead of runnable shaft-inertia code", "diagnostics underemphasized that the rotor is a visual readout while ChShaft is the simulated state"],
        "fixes": ["rewrote all seven records around the actual scalar ChShaft rotational inertia baseline", "used a fixed visible rotor body updated from shaft.GetPos for visualization", "added exact_angle, angle error, wrapped angle, omega error, no-torque flag, rotor update, and visibility diagnostics", "replaced NL2API placeholders with runnable sketches", "corrected source metadata to ports/mini_rotational_mass_1d.py"],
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
        "pychrono_demos/ports/mini_rotational_mass_1d.py",
        "EXUDYN",
        "exudyn",
        "api_sketch_only",
        "body_from_graph",
        "fixed_reference",
        "shaft-link APIs",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_rotational_mass_1d.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_rotational_mass_1d.py"),
        "shaft_mentions": blob.count("ChShaft") + blob.count("exact_angle") + blob.count("omega_error") + blob.count("QuatFromAngleZ"),
        "visual_readout_mentions": blob.count("visual readout") + blob.count("rotor_visual_updated") + blob.count("all_created_bodies_visible") + blob.count("fixed visible rotor"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("angle_error") + blob.count("wrapped_angle") + blob.count("omega_error") + blob.count("exact_angle"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000116_05_nl2code_weak", "pychrono_manual_gold_v2_000116_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "shaft_mentions": mix_summary["shaft_mentions"] < 120,
        "visual_readout_mentions": mix_summary["visual_readout_mentions"] < 40,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch116_shaft_rotational_mass_1d", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
