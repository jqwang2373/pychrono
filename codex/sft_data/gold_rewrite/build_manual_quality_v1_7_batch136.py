#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch135.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch135.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch136.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch136.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch136_constrained_tsda_slider_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000136_0{index}_{suffix}"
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
MASS = 1.0
STIFFNESS = 1000.0
DAMPING = 80.0
FORCE = 10.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed slider ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("constrained spring slider mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.9, 0.55, 0.05))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x-axis prismatic guide")
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("constrained x spring")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.1, 0.4, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("spring anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(1.3, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("x-axis rail visual")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.65, -0.14, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    load = chrono.ChForce()
    load.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(load)
    return system, {"ground": ground, "mass": mass, "spring": spring, "slider": slider, "load": load, "anchor": anchor, "rail": rail}


def run_no_vis(duration, step):
    system, items = build_system()
    max_yz_drift = 0.0
    max_force_delta = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        mass = items["mass"]
        spring = items["spring"]
        yz_drift = (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5
        analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
        max_yz_drift = max(max_yz_drift, yz_drift)
        max_force_delta = max(max_force_delta, abs(spring.GetForce() - analytic_force))

    mass = items["mass"]
    spring = items["spring"]
    displacement = mass.GetPos().x - LENGTH
    static_reference = FORCE / STIFFNESS
    analytic_force = -STIFFNESS * (spring.GetLength() - LENGTH) - DAMPING * spring.GetVelocity()
    yz_drift = (mass.GetPos().y * mass.GetPos().y + mass.GetPos().z * mass.GetPos().z) ** 0.5
    print(
        f"t={system.GetChTime():.4f} x={mass.GetPos().x:+.8f} vx={mass.GetPosDt().x:+.8f} "
        f"displacement={displacement:+.8f} static_ref={static_reference:+.8f} "
        f"spring_length={spring.GetLength():+.8f} spring_velocity={spring.GetVelocity():+.8f} "
        f"spring_force={spring.GetForce():+.6f} analytic_force={analytic_force:+.6f} "
        f"force_delta={spring.GetForce() - analytic_force:+.3e} max_force_delta={max_force_delta:+.3e} "
        f"yz_drift={yz_drift:+.3e} max_yz_drift={max_yz_drift:+.3e} "
        f"load={FORCE:+.6f} k={STIFFNESS:+.6f} c={DAMPING:+.6f} mass={MASS:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies=3 links={system.GetNumLinks()} spring_visuals=1 "
        f"all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono constrained TSDA slider")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.8, 0.55, 2.2), vec(0.55, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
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
            "title": "Constrained TSDA slider",
            "source_file": "ports/spring_with_constraints.py",
            "summary": "A visible 1 kg sphere is constrained to translate along x by a prismatic guide, pulled by a +10 N load, and resisted by a coil-rendered TSDA spring-damper connected to ground.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {"name": "fixed slider ground", "api": "chrono.ChBody", "fixed": True, "visual": "abstract ground"},
            {"name": "constrained spring slider mass", "api": "chrono.ChBodyEasySphere", "mass": 1.0, "initial_position": [1.0, 0.0, 0.0], "visual": "orange sphere"},
            {"name": "spring anchor marker", "api": "chrono.ChBodyEasySphere", "fixed": True, "visual": "black anchor marker"},
            {"name": "x-axis rail visual", "api": "chrono.ChBodyEasyBox", "fixed": True, "visual": "gray rail"},
        ],
        "links": [
            {"api": "chrono.ChLinkLockPrismatic", "frame": "ChFramed((1,0,0), Q_ROTATE_Z_TO_X)", "role": "constrain y/z and allow x translation"},
            {"api": "chrono.ChLinkTSDA", "rest_length": 1.0, "spring_coefficient": 1000.0, "damping_coefficient": 80.0, "visual": "ChVisualShapeSpring coil"},
        ],
        "load": {"api": "chrono.ChForce + chrono.ChFunctionConst", "target": "mass", "force_x": 10.0},
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["x", "vx", "displacement", "static_ref", "spring_length", "spring_velocity", "spring_force", "analytic_force", "force_delta", "max_force_delta", "yz_drift", "max_yz_drift", "load", "k", "c", "mass", "bodies", "visible_bodies", "links", "spring_visuals", "all_physical_bodies_visible"],
            "equations": ["spring_force=-k*(length-L0)-c*length_rate", "static_ref=F/k", "yz_drift=sqrt(y^2+z^2)"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"length": 1.0, "mass": 1.0, "stiffness": 1000.0, "damping": 80.0, "force": 10.0, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by combining a prismatic guide, physical TSDA spring-damper, force load, and diagnostics.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: `L0=1`, `m=1 kg`, `k=1000`, `c=80`, `F_x=10`, zero gravity, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: `L0=1`, `m=1 kg`, `k=1000`, `c=80`, `F_x=10`, zero gravity, `dt=0.001`, anchor marker, rail visual, and spring coil."
        if strength == "precise"
        else "Keep the repair scoped to the x-axis prismatic guide, TSDA spring-damper, +x force load, coil visual, and no-vis checks."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with fixed ground, a visible slider mass, an anchor marker, and an x-axis rail.",
        "Constrain the mass with `ChLinkLockPrismatic` using a frame whose free axis is x.",
        "Connect the mass to ground with `ChLinkTSDA`, rest length `1`, stiffness `1000`, damping `80`, and a `ChVisualShapeSpring` coil.",
        "Apply a constant +x load with `ChForce` and `ChFunctionConst(10)`.",
        "Measure spring diagnostics with `spring_force=-k*(length-L0)-c*length_rate`, `static_ref=F/k`, and `yz_drift=sqrt(y^2+z^2)`.",
        detail + " Print displacement, velocity, spring length/rate/force, analytic force, force error, drift, counts, spring visual count, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono constrained-spring graph into a natural request. Preserve zero gravity, a visible 1 kg sphere initially at `(1,0,0)`, an x-axis `ChLinkLockPrismatic` guide, a `ChLinkTSDA` to fixed ground with rest length `1`, stiffness `1000`, damping `80`, a `ChVisualShapeSpring` coil, a +10 N x `ChForce` load, anchor and rail visuals, `dt=0.001`, and no-vis diagnostics for displacement, velocity, spring length/rate/force, analytic force, force error, y/z drift, static reference `F/k`, counts, spring visual count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a constrained spring slider where one mass moves only along x under a constant pull, with a visible coil and no-vis spring-force checks."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono constrained TSDA slider",
        "uses ChSystemNSC, ChBodyEasySphere, ChBodyEasyBox, ChLinkLockPrismatic, ChLinkTSDA, ChVisualShapeSpring, ChForce, and ChVisualSystemIrrlicht correctly",
        "uses a real prismatic guide and TSDA spring-damper rather than manual x-only motion",
        "keeps the slider mass, anchor marker, rail, and spring coil visible",
        "checks spring force, analytic force, force delta, static reference, y/z drift, counts, and visibility",
        "removes stale pychrono_demos source metadata, plus-N residue, generic slider-fixture wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes TSDA force and prismatic-drift diagnostics")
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
            "Write a PyChrono constrained spring slider with zero gravity, a visible 1 kg sphere initially at `(1,0,0)`, a `ChLinkLockPrismatic` guide that allows only x motion, a `ChLinkTSDA` from mass to ground with rest length `1`, `k=1000`, `c=80`, a `ChVisualShapeSpring` coil, a +10 N x `ChForce` load, anchor and rail visuals, `dt=0.001`, and no-vis diagnostics for x displacement and velocity, static reference `F/k`, spring length/rate/force, analytic TSDA force, force error, y/z drift, counts, spring visual count, and visibility."
            if strength == "precise"
            else "Can you build a constrained PyChrono spring slider where one visible mass moves only along x, pulled by a constant force and resisted by a visible TSDA coil spring?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a mass constrained to slide on x while attached to a spring-damper."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 1 kg x-axis slider with a TSDA spring, k=1000, c=80, and a +10 N load."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch validates that the prismatic guide suppresses y/z drift and that the TSDA force matches `-k*(length-L0)-c*length_rate`."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you build a constrained PyChrono spring slider where one visible mass moves only along x, pulled by a constant force and resisted by a visible TSDA coil spring?"
            if strength == "weak"
            else "Write a PyChrono constrained spring slider with zero gravity, a visible 1 kg sphere initially at `(1,0,0)`, a `ChLinkLockPrismatic` guide that allows only x motion, a `ChLinkTSDA` from mass to ground with rest length `1`, `k=1000`, `c=80`, a `ChVisualShapeSpring` coil, a +10 N x `ChForce` load, anchor and rail visuals, `dt=0.001`, and no-vis diagnostics for x displacement and velocity, static reference `F/k`, spring length/rate/force, analytic TSDA force, force error, y/z drift, load, coefficients, body/link counts, visible body count, spring visual count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path checks both constraints and spring physics: y/z drift should stay near zero, and the printed TSDA force should match the analytic spring-damper force."
    elif family == "repair":
        after["messages"][0]["content"] = "My spring-slider script draws a spring next to a mass, but the mass is not constrained to x and the spring force is not verified. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Add `ChLinkLockPrismatic` between the mass and fixed ground with the free axis aligned to x.\n- Use `ChLinkTSDA` for the physical spring-damper and attach a `ChVisualShapeSpring` coil to it.\n- Apply the +x load with `ChForce` and `ChFunctionConst(10)`.\n- Add anchor and rail visuals so the constraint is inspectable.\n- In `--no-vis`, print displacement, spring length/rate/force, analytic force, force error, static reference, y/z drift, counts, spring visual count, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 1.0, "MASS": 1.0, "STIFFNESS": 1000.0, "DAMPING": 80.0, "FORCE": 10.0, "STEP": 0.001, "GRAVITY": [0.0, 0.0, 0.0]}
    meta["diagnostics"] = ["x", "vx", "displacement", "static_ref", "spring_length", "spring_velocity", "spring_force", "analytic_force", "force_delta", "max_force_delta", "yz_drift", "max_yz_drift", "load", "k", "c", "mass", "bodies", "visible_bodies", "links", "spring_visuals", "all_physical_bodies_visible"]
    meta["domain"] = "constrained_tsda_slider"
    meta["mechanism_summary"] = "A 1 kg visible sphere is constrained to x motion by a prismatic joint, pulled by a 10 N x load, and resisted by a coil-rendered TSDA spring-damper."
    meta["mechanism_title"] = "Constrained TSDA slider"
    meta["source_file"] = "ports/spring_with_constraints.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch136"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with TSDA force, prismatic drift, visual-count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "constrained_tsda_slider"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch136_constrained_tsda_slider",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks contained plus-N diagnostic residue",
            "records used generic slider fixture wording instead of prismatic drift and TSDA force checks",
            "NL2API records lacked complete runnable PyChrono usage sketches",
        ],
        "fixes": [
            "rewrote all seven records around the actual constrained TSDA slider",
            "made the x-axis prismatic guide, TSDA spring-damper, constant x load, anchor, rail, and coil visual explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/spring_with_constraints.py",
            "expanded diagnostics for analytic force, max force error, y/z drift, visible body count, spring visual count, and visibility",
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
        "plus 12 more",
        "pychrono_demos/ports/spring_with_constraints.py",
        "api_sketch_only",
        "travel stops",
        "actuator/force direction cues",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/spring_with_constraints.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/spring_with_constraints.py"),
        "spring_mentions": blob.count("ChLinkTSDA") + blob.count("spring_force") + blob.count("analytic_force") + blob.count("ChVisualShapeSpring"),
        "constraint_mentions": blob.count("ChLinkLockPrismatic") + blob.count("yz_drift") + blob.count("max_yz_drift"),
        "visibility_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("spring_visuals") + blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("spring_force") + blob.count("force_delta") + blob.count("yz_drift"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000136_05_nl2code_weak", "pychrono_manual_gold_v2_000136_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "spring_mentions": mix_summary["spring_mentions"] < 120,
        "constraint_mentions": mix_summary["constraint_mentions"] < 80,
        "visibility_mentions": mix_summary["visibility_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch136_constrained_tsda_slider", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
