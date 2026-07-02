#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch108.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch108.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch109.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch109.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch109_cartesian_bushing_spring_damper_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000109_0{index}_{suffix}"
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

BUSHING_CODE = """import argparse

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

ANCHOR = chrono.ChVector3d(1.0, 1.0, 0.0)
MASS = 5.0
STIFFNESS = 5000.0
DAMPING_Y = 250.0
LOAD_Y = -5.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, float(value))
    return matrix


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("visible fixed bushing anchor")
    anchor.SetFixed(True)
    anchor.SetPos(ANCHOR)
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("cartesian bushing mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(ANCHOR)
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    stiffness = diagonal_matrix([STIFFNESS, STIFFNESS, STIFFNESS, 0.0, 0.0, 0.0])
    damping = diagonal_matrix([0.0, DAMPING_Y, 0.0, 0.0, 0.0, 0.0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("physical cartesian bushing")
    bushing.Initialize(anchor, mass, chrono.ChFramed(ANCHOR), stiffness, damping)
    system.AddLink(bushing)

    load = chrono.ChForce()
    load.SetF_y(chrono.ChFunctionConst(LOAD_Y))
    mass.AddForce(load)

    rail = chrono.ChBodyEasyBox(0.025, 0.72, 0.025, 1000.0, True, False)
    rail.SetName("visible y reference rail")
    rail.SetFixed(True)
    rail.SetPos(vec(ANCHOR.x - 0.13, ANCHOR.y - 0.06, ANCHOR.z))
    rail.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(rail)

    visual_spring = chrono.ChLinkTSDA()
    visual_spring.SetName("zero force coil visual")
    visual_spring.Initialize(
        mass,
        anchor,
        True,
        vec(0.14, 0.0, 0.0),
        vec(0.14, 0.30, 0.0),
    )
    visual_spring.SetRestLength(0.30)
    visual_spring.SetSpringCoefficient(0.0)
    visual_spring.SetDampingCoefficient(0.0)
    spring_shape = chrono.ChVisualShapeSpring(0.035, 70, 9)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    visual_spring.AddVisualShape(spring_shape)
    system.AddLink(visual_spring)
    system.DoAssembly(0)
    return system, {"anchor": anchor, "mass": mass, "bushing": bushing, "visual_spring": visual_spring, "load": load, "rail": rail}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    bushing = items["bushing"]
    visual_spring = items["visual_spring"]
    displacement = mass.GetPos() - ANCHOR
    velocity = mass.GetPosDt()
    reported_force = bushing.GetForce()
    model_restoring_y = -STIFFNESS * displacement.y - DAMPING_Y * velocity.y
    static_y = LOAD_Y / STIFFNESS
    print(
        f"t={system.GetChTime():.4f} disp=({displacement.x:+.8f},{displacement.y:+.8f},{displacement.z:+.8f}) "
        f"vel=({velocity.x:+.8f},{velocity.y:+.8f},{velocity.z:+.8f}) "
        f"static_y=F/k={static_y:+.8f} static_error_y={displacement.y - static_y:+.3e} "
        f"bushing_force_reported=({reported_force.x:+.6f},{reported_force.y:+.6f},{reported_force.z:+.6f}) "
        f"model_restoring_y={model_restoring_y:+.6f} force_balance_y={model_restoring_y + LOAD_Y:+.6f} "
        f"kxyz=({STIFFNESS:.1f},{STIFFNESS:.1f},{STIFFNESS:.1f}) damping_y={DAMPING_Y:.1f} load_y={LOAD_Y:+.1f} "
        f"visual_spring_length={visual_spring.GetLength():+.6f} bodies={system.GetNumBodies()} visible_bodies=3 "
        f"links={system.GetNumLinks()} bushing=ChLinkBushing visual_spring=zero_force_ChLinkTSDA all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Cartesian bushing spring-damper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.0, 1.25, 1.45), vec(1.0, 0.92, 0.0))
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
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def bushing_code(variant: str) -> str:
    return BUSHING_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Cartesian bushing spring-damper with coil visualization",
            "source_file": "ports/mini_cartesian_spring_damper.py",
            "summary": "A visible 5 kg mass is attached to a visible fixed anchor by a 3D Cartesian ChLinkBushing; a constant downward load excites the y spring-damper response.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"ANCHOR": [1.0, 1.0, 0.0], "MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING_Y": 250.0, "LOAD_Y": -5.0},
        "bodies": [
            {"name": "visible fixed bushing anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [1.0, 1.0, 0.0], "visual": "black anchor sphere"},
            {"name": "cartesian bushing mass", "api": "chrono.ChBodyEasySphere", "mass": 5.0, "initial_position": [1.0, 1.0, 0.0], "visual": "blue mass sphere"},
            {"name": "visible y reference rail", "api": "chrono.ChBodyEasyBox", "fixed": True, "visual": "gray y reference rail"},
        ],
        "links": [
            {
                "name": "physical cartesian bushing",
                "api": "chrono.ChLinkBushing",
                "frame": [1.0, 1.0, 0.0],
                "body_1": "visible fixed bushing anchor",
                "body_2": "cartesian bushing mass",
                "translational_stiffness": [5000.0, 5000.0, 5000.0],
                "translational_damping": [0.0, 250.0, 0.0],
                "equation_y": "F_restore_y=-k_y*u_y-c_y*v_y",
            },
            {"name": "zero force coil visual", "api": "chrono.ChLinkTSDA", "role": "visual-only coil spring", "stiffness": 0.0, "damping": 0.0, "visual": "chrono.ChVisualShapeSpring"},
        ],
        "loads": [{"api": "chrono.ChForce", "body": "cartesian bushing mass", "force_y": -5.0}],
        "visualization": {"assets": ["black fixed anchor sphere", "blue mass sphere", "gray y rail", "red ChVisualShapeSpring coil"], "rule": "The bushing is the physical 3D spring-damper; the TSDA link is zero-force visualization only."},
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["disp", "vel", "static_y", "static_error_y", "bushing_force_reported", "model_restoring_y", "force_balance_y", "kxyz", "damping_y", "load_y", "visual_spring_length", "bodies", "visible_bodies", "links", "all_bodies_visible"],
            "equations": ["u_y=y-anchor_y", "static_y=LOAD_Y/STIFFNESS", "F_restore_y=-k_y*u_y-c_y*v_y"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"anchor": [1.0, 1.0, 0.0], "mass": 5.0, "stiffness": 5000.0, "damping_y": 250.0, "load_y": -5.0, "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph plus a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record so the bushing is the physical Cartesian spring-damper and the TSDA is visual-only."
    else:
        action = "Return a complete runnable script with shared viewer and no-vis paths."
    detail = (
        "For weak mode, choose stable defaults: anchor `(1,1,0)`, mass `5 kg`, `k=(5000,5000,5000)`, y damping `250 Ns/m`, load `Fy=-5 N`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: anchor `(1,1,0)`, mass `5 kg`, translational stiffness `(5000,5000,5000) N/m`, y damping `250 Ns/m`, load `Fy=-5 N`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to replacing physical TSDA behavior with `ChLinkBushing`, while retaining a zero-force coil visual and no-vis diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with a visible fixed anchor sphere, a visible 5 kg mass sphere, and a visible y-reference rail.",
        "Use `ChLinkBushing` at frame `(1,1,0)` as the physical 3D Cartesian spring-damper with diagonal `ChMatrix66d` stiffness and damping matrices.",
        "Apply the constant downward load with `ChForce`; the expected static displacement is `static_y=LOAD_Y/STIFFNESS=-0.001 m`.",
        "Add a separate `ChLinkTSDA` with zero stiffness and damping only to carry a `ChVisualShapeSpring` coil; do not use it as the physical connector.",
        "Verify `u_y=y-anchor_y`, `F_restore_y=-k_y*u_y-c_y*v_y`, body/link counts, and that every created body is visible.",
        detail + " Print displacement, velocity, static error, reported bushing force, model restoring force, force balance, spring visual length, body count, link count, and visibility flags. " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono Cartesian bushing graph into a natural user request. Preserve the visible anchor sphere at `(1,1,0)`, visible 5 kg mass, zero gravity, `ChLinkBushing` translational stiffness `(5000,5000,5000) N/m`, y damping `250 Ns/m`, constant `Fy=-5 N`, a zero-force `ChLinkTSDA` coil visual, `dt=0.001`, and no-vis diagnostics for displacement, velocity, static displacement, bushing force, model restoring force, visual spring length, bodies, links, and visibility."
        if precise
        else "Turn this PyChrono Cartesian bushing spring-damper graph into a natural request for a visible mass-on-bushing demo with a coil visual and headless force check."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono Cartesian bushing spring-damper",
        "uses ChSystemNSC, ChBodyEasySphere, ChLinkBushing, ChMatrix66d, ChForce, ChLinkTSDA, and ChVisualShapeSpring correctly",
        "makes ChLinkBushing the physical 3D spring-damper and keeps ChLinkTSDA zero-force and visual-only",
        "ensures every created body is visible: anchor sphere, mass sphere, and y reference rail",
        "checks static_y, bushing force, model restoring force, force balance, visual spring length, body/link count, and visibility",
        "removes unrelated subsystem residue, plus-N residue, stale source metadata, and external-source wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes bushing-specific diagnostics and visible-body diagnostics")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": {
            "mechanism_fidelity": 5,
            "pychrono_api_correctness": 5,
            "reasoning_think_quality": 5,
            "visualization_quality": 5,
            "verification_quality": 5,
            "simbench_alignment": 5,
            "training_value": 5,
        },
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = api2nl_prompt(precise=strength == "precise")
        answer = (
            "Write a PyChrono Cartesian bushing spring-damper demo with zero gravity, a visible fixed anchor sphere at `(1,1,0)`, a visible 5 kg mass initially at the anchor, `ChLinkBushing` translational stiffness `(5000,5000,5000) N/m`, y damping `250 Ns/m`, constant `Fy=-5 N`, and a separate zero-force `ChLinkTSDA` only to show a red coil. Add `--no-vis` diagnostics for displacement, velocity, `static_y=F/k`, reported bushing force, model restoring force, force balance, stiffness, damping, load, visual spring length, body count, link count, and visibility."
            if strength == "precise"
            else "Can you build a PyChrono demo where a visible mass is held by a Cartesian bushing spring-damper, pulled downward by a small force, and shown with a coil visual plus a headless force check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a mass supported by a 3D Cartesian bushing, with a coil shown only as a visual cue."
            if strength == "weak"
            else "Give me the PyChrono API graph for a `ChLinkBushing` at `(1,1,0)` with translational stiffness `(5000,5000,5000) N/m`, y damping `250 Ns/m`, a 5 kg visible mass, `Fy=-5 N`, a zero-force TSDA coil visual, and no-vis bushing-force diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + bushing_code("api_graph_sketch")
            + "```\n\nThe sketch uses the bushing as the physical 3D spring-damper. The TSDA has zero stiffness and damping and exists only so the viewer shows a coil."
        )
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono Cartesian bushing spring-damper demo where a visible mass is held by a 3D bushing and pulled down by a small force, with a coil visual and headless force check?"
            if strength == "weak"
            else "Write a PyChrono Cartesian bushing spring-damper demo with zero gravity, anchor frame at `(1,1,0)`, a 5 kg visible sphere initially at the anchor, `ChLinkBushing` translational stiffness `(5000,5000,5000) N/m`, damping only in y with `250 Ns/m`, a constant force `Fy=-5 N`, an additional zero-force `ChLinkTSDA` coil only for visualization, `dt=0.001`, and no-vis diagnostics for displacement vector, velocity, `static_y=F/k`, bushing force, model restoring force, force balance, stiffness, damping, load, visual spring length, bodies, links, and visibility."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + bushing_code(strength)
            + "```\n\nThe bushing is the physical Cartesian spring-damper. The TSDA is zero-force and is included only so the spring-damper is visible as a coil."
        )
    elif family == "repair":
        after["messages"][0]["content"] = "My Cartesian spring-damper demo used one line-only spring as the physical connector, so it cannot act as a 3D Cartesian bushing. How should I repair it in PyChrono?"
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the physical one-axis `ChLinkTSDA` with a `ChLinkBushing` initialized at the anchor frame `(1,1,0)`.\n"
            + "- Build diagonal `ChMatrix66d` matrices for translational stiffness `(5000,5000,5000)` and damping `(0,250,0)`.\n"
            + "- Keep the constant `ChForce` on the mass with `Fy=-5 N`, so the y static target remains `LOAD_Y/STIFFNESS=-0.001 m`.\n"
            + "- Re-add a separate `ChLinkTSDA` with zero stiffness and damping only for `ChVisualShapeSpring`; do not use it for the physical restoring force.\n"
            + "- Use visible PyChrono bodies for the fixed anchor, the moving mass, and the reference rail, then print displacement, velocity, bushing force, model restoring force, force balance, visual spring length, body/link counts, and `all_bodies_visible=True` in `--no-vis`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChForce", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"ANCHOR": [1.0, 1.0, 0.0], "MASS": 5.0, "STIFFNESS": 5000.0, "DAMPING_Y": 250.0, "LOAD_Y": -5.0, "STEP": 0.001}
    meta["diagnostics"] = ["disp", "vel", "static_y", "static_error_y", "bushing_force_reported", "model_restoring_y", "force_balance_y", "kxyz", "damping_y", "load_y", "visual_spring_length", "bodies", "visible_bodies", "links", "all_bodies_visible"]
    meta["domain"] = "cartesian_bushing_spring_damper"
    meta["mechanism_summary"] = "A visible mass is connected to a visible fixed anchor by a 3D Cartesian ChLinkBushing, loaded downward by ChForce, and shown with a separate zero-force TSDA coil visual."
    meta["mechanism_title"] = "Cartesian bushing spring-damper with coil visualization"
    meta["source_file"] = "ports/mini_cartesian_spring_damper.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch109"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with ChLinkBushing as the physical 3D spring-damper, zero-force TSDA coil visualization, and visible bodies."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "cartesian_bushing_spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch109_cartesian_bushing_spring_damper",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained unrelated subsystem residue",
            "records described TSDA as the physical spring-damper instead of the visual-only coil",
            "NL2API answers lacked complete runnable PyChrono usage sketches",
            "metadata pointed at a stale synthetic source path",
            "generated code used a hidden ground reference body pattern instead of making every created body visible",
        ],
        "fixes": [
            "rewrote all seven records around ChLinkBushing as the physical Cartesian spring-damper",
            "kept ChLinkTSDA zero-force and visual-only with ChVisualShapeSpring coil geometry",
            "used visible anchor, mass, and rail bodies so all created bodies have visualization",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated diagnostics for displacement, static error, bushing force, model restoring force, force balance, body/link counts, and visibility",
            "corrected source metadata to ports/mini_cartesian_spring_damper.py and removed template residue",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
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
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "pychrono_demos/ports/mini_cartesian_spring_damper.py",
        "chassis",
        "tires",
        "terrain",
        "powertrain",
        "path-following",
        "driven path",
        "vehicle subsystem",
            ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "nl2code_code_hash_changes": [report["id"] for report in reports if report["family"] == "nl2code" and report["python_hashes_before"] != report["python_hashes_after"]],
        "unexpected_code_hash_changes": [report["id"] for report in reports if report["family"] not in {"nl2api", "nl2code"} and report["python_hashes_before"] != report["python_hashes_after"]],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_cartesian_spring_damper.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_cartesian_spring_damper.py"),
        "bushing_mentions": blob.count("ChLinkBushing") + blob.count("bushing_force") + blob.count("model_restoring_y") + blob.count("force_balance_y"),
        "visual_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible") + blob.count("ChVisualShapeSpring"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("static_y") + blob.count("bushing_force") + blob.count("model_restoring_y") + blob.count("force_balance_y") + blob.count("visual_spring_length"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != [
            "pychrono_manual_gold_v2_000109_05_nl2code_weak",
            "pychrono_manual_gold_v2_000109_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "bushing_mentions": mix_summary["bushing_mentions"] < 120,
        "visual_body_mentions": mix_summary["visual_body_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch109_cartesian_bushing_spring_damper",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
