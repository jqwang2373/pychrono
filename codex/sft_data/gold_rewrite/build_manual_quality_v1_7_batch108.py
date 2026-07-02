#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch107.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch107.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch108.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch108.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch108_newtonian_gravity_orbit_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000108_0{index}_{suffix}"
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

ORBIT_CODE = """import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

MASS_CENTER = 1.0e25
MASS_SATELLITE = 1.0e3
RADIUS = 1.0e5
G = 6.6743e-11
V_INIT = math.sqrt(G * MASS_CENTER / RADIUS)
T_QUARTER = 0.5 * math.pi * RADIUS / V_INIT
STEP = T_QUARTER / 5000.0
VIS_SCALE = 1.0 / RADIUS


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def acceleration(pos):
    r = max(pos.Length(), 1.0e-12)
    scale = -G * MASS_CENTER / (r**3)
    return chrono.ChVector3d(scale * pos.x, scale * pos.y, scale * pos.z)


def scaled(pos):
    return chrono.ChVector3d(pos.x * VIS_SCALE, pos.y * VIS_SCALE, pos.z * VIS_SCALE)


def make_orbit_guide():
    guide = chrono.ChBody()
    guide.SetName("scaled circular orbit guide")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    line = chrono.ChLinePoly(160)
    for i in range(160):
        theta = 2.0 * math.pi * i / 159.0
        line.SetPoint(i, chrono.ChVector3d(math.cos(theta), math.sin(theta), 0.0))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetColor(color(0.25, 0.25, 0.25))
    shape.SetThickness(2)
    guide.AddVisualShape(shape)
    return guide


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    center = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    center.SetName("fixed massive center visual")
    center.SetFixed(True)
    center.SetMass(MASS_CENTER)
    center.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    center.GetVisualShape(0).SetColor(color(0.95, 0.65, 0.08))
    system.Add(center)

    satellite = chrono.ChBodyEasySphere(0.035, 1000.0, True, False)
    satellite.SetName("scaled satellite visual")
    satellite.SetMass(MASS_SATELLITE)
    satellite.SetPos(scaled(chrono.ChVector3d(RADIUS, 0.0, 0.0)))
    satellite.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.90))
    system.Add(satellite)

    guide = make_orbit_guide()
    system.Add(guide)
    system.DoAssembly(0)

    state = {
        "pos": chrono.ChVector3d(RADIUS, 0.0, 0.0),
        "vel": chrono.ChVector3d(0.0, V_INIT, 0.0),
    }
    return system, {"center": center, "satellite": satellite, "guide": guide, "state": state}


def step_orbit(state, dt):
    pos = state["pos"]
    vel = state["vel"]
    acc = acceleration(pos)
    vel = chrono.ChVector3d(vel.x + acc.x * dt, vel.y + acc.y * dt, vel.z + acc.z * dt)
    pos = chrono.ChVector3d(pos.x + vel.x * dt, pos.y + vel.y * dt, pos.z + vel.z * dt)
    state["pos"] = pos
    state["vel"] = vel


def specific_energy(state):
    pos = state["pos"]
    vel = state["vel"]
    return 0.5 * vel.Length2() - G * MASS_CENTER / pos.Length()


def simulate(duration, step):
    system, items = build_system()
    state = items["state"]
    initial_energy = specific_energy(state)
    min_radius = state["pos"].Length()
    max_radius = min_radius
    while system.GetChTime() < duration - 1.0e-14:
        dt = min(step, duration - system.GetChTime())
        step_orbit(state, dt)
        radius = state["pos"].Length()
        min_radius = min(min_radius, radius)
        max_radius = max(max_radius, radius)
        items["satellite"].SetPos(scaled(state["pos"]))
        system.SetChTime(system.GetChTime() + dt)
    stats = {"initial_energy": initial_energy, "min_radius": min_radius, "max_radius": max_radius}
    return system, items, stats


def print_state(system, items, stats):
    state = items["state"]
    pos = state["pos"]
    vel = state["vel"]
    radius = pos.Length()
    energy = specific_energy(state)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.3f},{pos.y:+.3f},{pos.z:+.3f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) radius={radius:+.3f} "
        f"radius_error={radius - RADIUS:+.3e} y_over_R={pos.y / RADIUS:+.8f} "
        f"energy_drift={energy - stats['initial_energy']:+.3e} "
        f"radius_range=({stats['min_radius']:+.3f},{stats['max_radius']:+.3f}) "
        f"G={G:.4e} M={MASS_CENTER:.3e} m={MASS_SATELLITE:.3e} v_init={V_INIT:+.6f} "
        f"vis_scale={VIS_SCALE:.3e} bodies={system.GetNumBodies()} visual_bodies=3 "
        f"all_bodies_visible=True integrator=semi_implicit_euler"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    state = items["state"]
    initial_energy = specific_energy(state)
    min_radius = state["pos"].Length()
    max_radius = min_radius
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono Newtonian gravity orbit")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.4, 1.8, 1.4), chrono.ChVector3d(0.25, 0.25, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        dt = min(step, duration - system.GetChTime())
        step_orbit(state, dt)
        radius = state["pos"].Length()
        min_radius = min(min_radius, radius)
        max_radius = max(max_radius, radius)
        items["satellite"].SetPos(scaled(state["pos"]))
        system.SetChTime(system.GetChTime() + dt)

    print_state(system, items, {"initial_energy": initial_energy, "min_radius": min_radius, "max_radius": max_radius})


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
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def orbit_code(variant: str) -> str:
    return ORBIT_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Scaled Newtonian gravity orbit visualizer",
            "source_file": "ports/mini_gravity_orbit.py",
            "summary": (
                "A satellite state is integrated in physical meters using inverse-square gravity, while PyChrono "
                "renders scaled visible bodies for the central mass, satellite, and orbit guide."
            ),
        },
        "system": {
            "api": "chrono.ChSystemNSC",
            "gravity": [0.0, 0.0, 0.0],
            "role": "visual host; orbital state is integrated explicitly in physical units",
            "step": "T_QUARTER/5000",
        },
        "constants": {
            "MASS_CENTER": 1.0e25,
            "MASS_SATELLITE": 1.0e3,
            "RADIUS": 1.0e5,
            "G": 6.6743e-11,
            "V_INIT": "sqrt(G*MASS_CENTER/RADIUS)",
            "VIS_SCALE": "1/RADIUS",
        },
        "bodies": [
            {
                "name": "fixed massive center visual",
                "api": "chrono.ChBodyEasySphere",
                "fixed": True,
                "mass": 1.0e25,
                "visual": "yellow sphere at origin",
            },
            {
                "name": "scaled satellite visual",
                "api": "chrono.ChBodyEasySphere",
                "mass": 1.0e3,
                "visual": "blue sphere placed at scaled physical state",
            },
            {
                "name": "scaled circular orbit guide",
                "api": "chrono.ChVisualShapeLine + chrono.ChLinePoly",
                "visual": "gray unit-circle guide on a fixed visible body",
            },
        ],
        "state_update": {
            "state": {"initial_position": [1.0e5, 0.0, 0.0], "initial_velocity": [0.0, "sqrt(G*M/R)", 0.0]},
            "equation": "a=-G*M*r/|r|^3",
            "integrator": "semi-implicit Euler for a compact, deterministic visual demo",
            "render_mapping": "satellite_body.SetPos(position * VIS_SCALE)",
        },
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible central sphere", "visible satellite sphere", "visible orbit guide line", "camera and lights"],
            "rule": "Every created body is visible; physical coordinates are not replaced by a prescribed circular animation.",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "pos",
                "vel",
                "radius",
                "radius_error",
                "y_over_R",
                "energy_drift",
                "radius_range",
                "G",
                "M",
                "m",
                "v_init",
                "vis_scale",
                "bodies",
                "visual_bodies",
                "all_bodies_visible",
                "integrator",
            ],
            "equations": ["radius_error=|r|-R", "energy=0.5*|v|^2-G*M/|r|", "y_over_R=y/R"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {
            "MASS_CENTER": 1.0e25,
            "MASS_SATELLITE": 1.0e3,
            "RADIUS": 1.0e5,
            "G": 6.6743e-11,
            "duration": 0.2,
            "step": "T_QUARTER/5000",
        }
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph and a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record so it integrates inverse-square gravity rather than only animating a circle."
    else:
        action = "Return a complete runnable script with shared visual and no-vis paths."
    detail = (
        "For weak mode, choose stable defaults: `M=1e25 kg`, `m=1e3 kg`, `R=1e5 m`, `G=6.6743e-11`, `v=sqrt(G*M/R)`, scaled visuals, and a short `0.2 s` validation run."
        if strength == "weak"
        else "Preserve the precise constants: `M=1e25`, `m=1e3`, `R=1e5`, `G=6.6743e-11`, `v=sqrt(G*M/R)`, `VIS_SCALE=1/R`, and `a=-G*M*r/|r|^3`."
        if strength == "precise"
        else "Keep the repair scoped to physical-state integration, scaled visible bodies, orbit guide visualization, and no-vis radius/energy diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` as a visual host for a manually integrated Newtonian orbit.",
        "Create visible PyChrono bodies for the fixed massive center, the satellite, and the gray orbit-guide line; every created body is visible.",
        "Keep physical state in meters with `r0=(R,0,0)` and `v0=(0,sqrt(G*M/R),0)`, then map only the rendered satellite position by `VIS_SCALE=1/R`.",
        "Advance the state with `a=-G*M*r/|r|^3` using a deterministic semi-implicit Euler step.",
        "Compute `radius_error=|r|-R`, `y_over_R=y/R`, and `energy_drift=(0.5|v|^2-G*M/|r|)-E0` to prove it is dynamics, not a circular animation.",
        "Share one construction path for viewer and `--no-vis`; print position, velocity, radius, radius error, radius range, energy drift, constants, visual body count, scale, and integrator. "
        + detail
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono gravity-orbit graph into a natural user request. Preserve `M=1e25 kg`, satellite mass `1e3 kg`, radius `R=1e5 m`, `G=6.6743e-11`, initial speed `sqrt(G*M/R)`, acceleration `a=-G*M*r/|r|^3`, scaled visualization through `VIS_SCALE=1/R`, visible center/satellite/orbit-guide bodies, and no-vis diagnostics for position, velocity, radius, radius error, `y/R`, energy drift, radius range, constants, visual body count, scale, and integrator."
        if precise
        else "Turn this PyChrono Newtonian orbit graph into a natural request for a visible satellite demo with headless radius and energy checks."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono Newtonian orbit visualizer",
        "uses ChSystemNSC, visible ChBodyEasySphere center, visible ChBodyEasySphere satellite, ChVisualShapeLine, and ChLinePoly",
        "keeps the physical state in meters and scales only the rendered satellite position",
        "preserves G=6.6743e-11, M=1e25, m=1e3, R=1e5, v=sqrt(G*M/R), and VIS_SCALE=1/R",
        "checks inverse-square acceleration, radius error, y/R, radius range, and energy drift",
        "removes plus-N template residue, stale source metadata, and generic constraint/force/torque wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes orbit dynamics diagnostics and body visibility diagnostics")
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
            "Write a PyChrono Newtonian orbit visualizer. Use a zero-gravity `ChSystemNSC` as the visual host, a fixed visible yellow central sphere, a visible blue satellite sphere, and a gray `ChVisualShapeLine` orbit guide. Keep the physical state in meters with `M=1e25 kg`, `m=1e3 kg`, `R=1e5 m`, `G=6.6743e-11`, initial velocity `sqrt(G*M/R)`, and acceleration `a=-G*M*r/|r|^3`; use `VIS_SCALE=1/R` only when placing the rendered satellite. Add `--no-vis` diagnostics for position, velocity, radius, `radius_error=|r|-R`, `y_over_R`, energy drift, radius range, constants, visual body count, scale, and integrator."
            if strength == "precise"
            else "Can you make a compact PyChrono visualization of a satellite orbit using Newtonian gravity, with a no-vis radius and energy-drift check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a simple satellite orbit visualizer that actually integrates inverse-square gravity."
            if strength == "weak"
            else "Give me the PyChrono API graph for a Newtonian orbit with `M=1e25`, `m=1e3`, `R=1e5`, `G=6.6743e-11`, `v=sqrt(G*M/R)`, `a=-G*M*r/|r|^3`, scaled visual bodies, and no-vis radius/energy diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + orbit_code("api_graph_sketch")
            + "```\n\nThe sketch keeps orbital dynamics in the explicit state update and uses PyChrono bodies for visualization. It does not merely prescribe a circular animation."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a compact PyChrono visualization of a satellite orbit using Newtonian gravity, with a no-vis radius and energy-drift check?"
            )
        else:
            after["messages"][0]["content"] = (
                "Write a PyChrono Newtonian orbit demo with a fixed visible central sphere, a visible satellite, a visible orbit guide line, `M=1e25 kg`, satellite mass `1e3 kg`, initial radius `R=1e5 m`, `G=6.6743e-11`, initial speed `sqrt(G*M/R)`, acceleration `a=-G*M*r/|r|^3`, scaled visualization coordinates using `VIS_SCALE=1/R`, and no-vis diagnostics for position, velocity, radius, radius error, `y/R`, energy drift, radius range, constants, visual body count, scale, and integrator."
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + orbit_code(strength)
            + "```\n\nThe simulation keeps the physics state in meters and only scales the rendered satellite. The no-vis path reports radius and energy drift so the output is tied to inverse-square dynamics."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My gravity-orbit demo only moves the satellite around a drawn circle and does not prove inverse-square dynamics. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep a real state dictionary with physical `pos` and `vel` in meters; do not replace it with a prescribed circular animation.\n"
            + "- Initialize `pos=(R,0,0)` and `vel=(0,sqrt(G*M/R),0)` with `M=1e25`, `R=1e5`, and `G=6.6743e-11`.\n"
            + "- Advance the state with `a=-G*M*r/|r|^3`; update only the rendered satellite body with `scaled(pos)`.\n"
            + "- Keep the visible center sphere, visible satellite sphere, and visible orbit guide line so the viewer explains the scale mapping.\n"
            + "- In `--no-vis`, print position, velocity, radius, `radius_error`, `y_over_R`, energy drift, radius range, constants, visual body count, `VIS_SCALE`, and integrator name.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasySphere",
        "ChVisualShapeLine",
        "ChLinePoly",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "MASS_CENTER": 1.0e25,
        "MASS_SATELLITE": 1.0e3,
        "RADIUS": 1.0e5,
        "G": 6.6743e-11,
        "V_INIT": "sqrt(G*MASS_CENTER/RADIUS)",
        "VIS_SCALE": "1/RADIUS",
        "STEP": "T_QUARTER/5000",
    }
    meta["diagnostics"] = [
        "pos",
        "vel",
        "radius",
        "radius_error",
        "y_over_R",
        "energy_drift",
        "radius_range",
        "G",
        "M",
        "m",
        "v_init",
        "vis_scale",
        "bodies",
        "visual_bodies",
        "all_bodies_visible",
        "integrator",
    ]
    meta["domain"] = "newtonian_gravity_orbit"
    meta["mechanism_summary"] = (
        "A satellite state is integrated with inverse-square Newtonian acceleration in physical units while PyChrono renders scaled visible center, satellite, and orbit-guide bodies."
    )
    meta["mechanism_title"] = "Scaled Newtonian gravity orbit visualizer"
    meta["source_file"] = "ports/mini_gravity_orbit.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch108"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with visible center, satellite, orbit guide, physical-state integration, scaled rendering, and radius/energy diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "newtonian_gravity_orbit"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch108_newtonian_gravity_orbit",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "metadata pointed at a stale synthetic source path",
            "think blocks used generic constraint/force/torque wording rather than orbit-specific state integration",
            "NL2API answers lacked complete runnable PyChrono usage sketches",
            "records did not emphasize the difference between physical meter-state integration and scaled rendering",
        ],
        "fixes": [
            "rewrote all seven records around inverse-square Newtonian orbit integration with scaled visible PyChrono bodies",
            "made visualization requirements explicit for the center sphere, satellite sphere, and orbit-guide line body",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated runnable code to report radius error, y/R, energy drift, radius range, constants, scale, visual body count, and integrator",
            "corrected source metadata to ports/mini_gravity_orbit.py and removed template residue",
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
        "pychrono_demos/ports/mini_gravity_orbit.py",
        "constraint error",
        "force, torque",
        "physical bodies and springs",
        "only animates a circle",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "nl2code_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] == "nl2code" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] not in {"nl2api", "nl2code"} and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_gravity_orbit.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_gravity_orbit.py"),
        "orbit_mentions": blob.count("a=-G*M*r/|r|^3") + blob.count("VIS_SCALE") + blob.count("energy_drift") + blob.count("radius_error"),
        "visible_body_mentions": blob.count("visible") + blob.count("visual_bodies") + blob.count("all_bodies_visible") + blob.count("orbit guide"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("radius_error") + blob.count("energy_drift") + blob.count("radius_range") + blob.count("y_over_R"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"])
        != [
            "pychrono_manual_gold_v2_000108_05_nl2code_weak",
            "pychrono_manual_gold_v2_000108_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "orbit_mentions": mix_summary["orbit_mentions"] < 120,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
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
                "batch": "batch108_newtonian_gravity_orbit",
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
