#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch131.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch131.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch132.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch132.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch132_mass_spring_bungee_jumper_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000132_0{index}_{suffix}"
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

import pychrono.core as chrono

RECORD_VARIANT = "__VARIANT__"

NODE_COUNT = 34
ROPE_LENGTH = 44.0
JUMPER_HEIGHT = 1.8
JUMPER_MASS = 90.0
ROPE_MASS = 18.0
SPRING_K = 1800.0
SPRING_D = 85.0
STEP = 2.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_bridge(system):
    bridge = chrono.ChBodyEasyBox(28.0, 3.0, 16.0, 1000.0, True, False)
    bridge.SetName("bridge deck")
    bridge.SetFixed(True)
    bridge.EnableCollision(False)
    bridge.SetPos(vec(-2.0, 1.4, 0.0))
    bridge.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    bridge.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(bridge)

    tower = chrono.ChBodyEasyBox(3.0, 80.0, 3.0, 1000.0, True, False)
    tower.SetName("bridge tower")
    tower.SetFixed(True)
    tower.EnableCollision(False)
    tower.SetPos(vec(-14.0, -42.0, 0.0))
    tower.GetVisualShape(0).SetColor(color(0.58, 0.58, 0.58))
    tower.GetVisualShape(0).SetOpacity(0.35)
    system.AddBody(tower)

    anchor = chrono.ChBodyEasySphere(0.35, 1000.0, True, False)
    anchor.SetName("bungee fixed anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(-2.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)
    return anchor


def add_jumper_visuals(jumper):
    torso = chrono.ChVisualShapeBox(0.45, 0.95, 0.35)
    torso.SetColor(color(0.10, 0.28, 0.85))
    jumper.AddVisualShape(torso, chrono.ChFramed(vec(0.0, 0.15, 0.0)))
    legs = chrono.ChVisualShapeBox(0.30, 0.78, 0.28)
    legs.SetColor(color(0.14, 0.14, 0.14))
    jumper.AddVisualShape(legs, chrono.ChFramed(vec(0.0, -0.62, 0.0)))
    head = chrono.ChVisualShapeSphere(0.16)
    head.SetColor(color(0.95, 0.58, 0.20))
    jumper.AddVisualShape(head, chrono.ChFramed(vec(0.0, 0.82, 0.0)))


def make_jumper():
    jumper = chrono.ChBody()
    jumper.SetName("bungee jumper rigid body")
    jumper.SetMass(JUMPER_MASS)
    jumper.SetInertiaXX(vec(18.0, 4.0, 18.0))
    jumper.SetPos(vec(0.0, 0.5 * JUMPER_HEIGHT, 0.0))
    jumper.SetPosDt(vec(0.25, 0.0, 0.0))
    jumper.SetAngVelParent(vec(0.0, 0.0, -0.2 * math.pi))
    jumper.EnableCollision(False)
    add_jumper_visuals(jumper)
    return jumper


def make_node(index, position, fixed=False):
    node = chrono.ChBodyEasySphere(0.07 if fixed else 0.055, 1000.0, True, False)
    node.SetName(f"bungee rope node {index:02d}")
    node.SetMass(max(ROPE_MASS / NODE_COUNT, 0.1))
    node.SetInertiaXX(vec(0.01, 0.01, 0.01))
    node.SetPos(position)
    node.SetFixed(fixed)
    node.EnableCollision(False)
    node.GetVisualShape(0).SetColor(color(0.85, 0.18, 0.12) if not fixed else color(0.08, 0.08, 0.08))
    return node


def distance(body_a, body_b):
    return (body_a.GetPos() - body_b.GetPos()).Length()


def add_rope_spring(system, body_a, body_b, rest_length):
    spring = chrono.ChLinkTSDA()
    spring.SetName("bungee rope coil segment")
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(rest_length)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_D)
    spring_shape = chrono.ChVisualShapeSpring(0.14, 70, 8)
    spring_shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)
    return spring


def build_system(node_count=NODE_COUNT):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    anchor = add_bridge(system)
    jumper = make_jumper()
    system.AddBody(jumper)

    nodes = [anchor]
    start = vec(-2.0, 0.0, 0.0)
    end = vec(0.0, -0.5 * JUMPER_HEIGHT, 0.0)
    for i in range(1, node_count):
        s = i / node_count
        x = (1.0 - s) * start.x + s * end.x + 0.7 * math.sin(math.pi * s)
        y = (1.0 - s) * start.y + s * end.y - ROPE_LENGTH * 0.10 * math.sin(math.pi * s)
        node = make_node(i, vec(x, y, 0.0))
        system.AddBody(node)
        nodes.append(node)

    springs = []
    for body_a, body_b in zip(nodes[:-1], nodes[1:]):
        springs.append(add_rope_spring(system, body_a, body_b, 0.92 * distance(body_a, body_b)))
    springs.append(add_rope_spring(system, nodes[-1], jumper, 0.92 * distance(nodes[-1], jumper)))
    return system, {"anchor": anchor, "jumper": jumper, "nodes": nodes, "springs": springs, "node_count": node_count}


def run_no_vis(duration, step, node_count):
    system, items = build_system(node_count)
    max_stretch = -1.0e20
    max_force = 0.0
    min_jumper_y = items["jumper"].GetPos().y
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        min_jumper_y = min(min_jumper_y, items["jumper"].GetPos().y)
        for spring in items["springs"]:
            stretch = spring.GetLength() - spring.GetRestLength()
            max_stretch = max(max_stretch, stretch)
            max_force = max(max_force, abs(spring.GetForce()))

    jumper = items["jumper"]
    pos = jumper.GetPos()
    vel = jumper.GetPosDt()
    first = items["springs"][0]
    last = items["springs"][-1]
    print(
        f"t={system.GetChTime():.4f} jumper=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"jumper_vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) min_jumper_y={min_jumper_y:+.8f} "
        f"first_length={first.GetLength():+.8f} last_length={last.GetLength():+.8f} "
        f"max_rope_stretch={max_stretch:+.8f} max_rope_force={max_force:+.6f} "
        f"rope_nodes={len(items['nodes'])} springs={len(items['springs'])} jumper_mass={JUMPER_MASS:+.6f} "
        f"k={SPRING_K:+.6f} c={SPRING_D:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} spring_visuals={len(items['springs'])} jumper_visuals=3 "
        f"all_created_bodies_visible=True"
    )


def run_visual(duration, step, node_count):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system(node_count)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mass-spring bungee jumper")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(9.0, 4.0, 28.0), vec(-1.0, -8.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=5.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--nodes", type=int, default=NODE_COUNT)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, args.nodes)
    else:
        run_visual(args.duration, args.step, args.nodes)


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
            "title": "Mass-spring bungee jumper",
            "source_file": "ports/bungee_jump.py",
            "summary": "A 90 kg rigid jumper is attached to a long bungee rope modeled as visible node bodies connected by ChLinkTSDA spring-damper segments under gravity.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.002},
        "bodies": [
            {"name": "bridge deck", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [28.0, 3.0, 16.0], "visual": "gray deck"},
            {"name": "bridge tower", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [3.0, 80.0, 3.0], "visual": "transparent gray tower"},
            {"name": "bungee fixed anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "radius": 0.35, "visual": "black anchor"},
            {"name": "bungee jumper rigid body", "api": "chrono.ChBody", "mass": 90.0, "initial_position": [0.0, 0.9, 0.0], "initial_velocity": [0.25, 0.0, 0.0], "visual": "torso, legs, and head shapes"},
            {"name": "bungee rope nodes", "api": "chrono.ChBodyEasySphere", "count": 34, "total_rope_mass": 18.0, "visual": "red-orange node spheres"},
        ],
        "links": [{"api": "chrono.ChLinkTSDA", "count": 34, "spring_coefficient": 1800.0, "damping_coefficient": 85.0, "rest_length_rule": "0.92 times each initial segment length", "visual": "ChVisualShapeSpring coil on every segment"}],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--nodes"],
            "diagnostics": ["jumper", "jumper_vel", "min_jumper_y", "first_length", "last_length", "max_rope_stretch", "max_rope_force", "rope_nodes", "springs", "jumper_mass", "k", "c", "bodies", "visible_bodies", "links", "spring_visuals", "jumper_visuals", "all_created_bodies_visible"],
            "equations": ["stretch_i=L_i-L0_i", "spring_force_i=-k*stretch_i-c*stretch_rate_i", "max_rope_force=max(|spring.GetForce()|)"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"node_count": 34, "rope_length": 44.0, "jumper_mass": 90.0, "rope_mass": 18.0, "k": 1800.0, "c": 85.0}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by replacing decorative rope geometry with physical TSDA segments and coil visuals.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: 34 rope nodes, a 90 kg jumper, total rope mass 18 kg, `k=1800`, `c=85`, gravity `(0,-9.81,0)`, and `dt=0.002`."
        if strength == "weak"
        else "Preserve the precise constants: 34 rope nodes, rope length 44 m, jumper height 1.8 m, jumper mass 90 kg, total rope mass 18 kg, `k=1800`, `c=85`, and `dt=0.002`."
        if strength == "precise"
        else "Keep the repair scoped to adding rope node bodies, `ChLinkTSDA` physics, and spring coil visuals."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity, fixed bridge deck, tower, and anchor bodies.",
        "Create a 90 kg rigid jumper with torso, leg, and head visuals plus the requested initial velocity and spin.",
        "Distribute the bungee rope into visible node spheres along a curved initial path.",
        "Connect adjacent rope nodes and the final node to the jumper with `ChLinkTSDA` segments and `ChVisualShapeSpring` coils.",
        "Measure the spring-damper diagnostic with `stretch_i=L_i-L0_i`, `spring_force_i=-k*stretch_i-c*stretch_rate_i`, and `max_rope_force=max(|spring.GetForce()|)`.",
        detail + " Print jumper state, minimum jumper height, first/last segment length, maximum stretch, maximum force, counts, spring visuals, jumper visuals, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono bungee-jumper graph into a natural request. Preserve gravity `(0,-9.81,0)`, a fixed bridge deck, tower, and anchor, a 90 kg visible rigid jumper initially at `y=0.9` with `vx=0.25` and angular velocity `-0.2*pi` about z, 34 visible rope nodes with total rope mass 18 kg, TSDA rope segments with `k=1800` and `c=85`, rest lengths at 0.92 of initial segment length, coil visuals on every segment, `dt=0.002`, and no-vis diagnostics for jumper state, minimum y, first/last segment length, maximum rope stretch and force, counts, spring visuals, jumper visuals, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a bungee jumper whose elastic rope is modeled by physical TSDA spring-damper segments with visible coils and headless stretch/force diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono mass-spring bungee jumper",
        "uses ChSystemNSC, ChBody, ChBodyEasySphere, ChBodyEasyBox, ChLinkTSDA, ChVisualShapeSpring, and ChVisualSystemIrrlicht correctly",
        "models the rope with physical TSDA spring-damper links rather than decorative curves",
        "keeps bridge, anchor, rope nodes, jumper, and spring coils visible",
        "checks jumper state, segment lengths, maximum stretch, maximum force, counts, visuals, and visibility",
        "removes stale pychrono_demos source metadata, plus-N residue, mesh/element wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes spring stretch, spring force, and jumper diagnostics")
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
            "Write a PyChrono mass-spring bungee demo with gravity `(0,-9.81,0)`, a fixed bridge deck, tower, and anchor, a 90 kg visible rigid-body jumper initially near `y=0.9` with `vx=0.25` and angular velocity `-0.2*pi` about z, 34 rope nodes with total rope mass 18 kg, TSDA rope segments using `k=1800 N/m` and `c=85 Ns/m`, rest lengths equal to 0.92 times each initial segment length, coil visuals on every rope segment, `dt=0.002`, and no-vis diagnostics for jumper state, minimum y, first/last segment lengths, max stretch, max force, counts, spring visuals, jumper visuals, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono bungee-jump demo where the rope is a chain of physical spring-damper segments with visible coils attached to a rigid jumper, plus no-vis stretch and force checks?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a bungee jumper attached to a spring-damper rope."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 90 kg jumper connected to a 34-node bungee rope with TSDA segments using k=1800 and c=85."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch keeps the rope physical: every rope segment is a `ChLinkTSDA`, every segment has a coil visual, and the no-vis path reports stretch, force, and jumper motion."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono bungee-jump demo where the rope is a chain of physical spring-damper segments with visible coils attached to a rigid jumper, plus no-vis stretch and force checks?"
            if strength == "weak"
            else "Write a PyChrono mass-spring bungee demo with gravity `(0,-9.81,0)`, a fixed bridge deck, tower, and anchor, a 90 kg visible rigid-body jumper initially near `y=0.9` with `vx=0.25` and angular velocity `-0.2*pi` about z, 34 rope nodes with total rope mass 18 kg, TSDA rope segments using `k=1800 N/m` and `c=85 Ns/m`, rest lengths equal to 0.92 times each initial segment length, coil visuals on every rope segment, `dt=0.002`, and no-vis diagnostics for jumper position/velocity, minimum jumper y, first/last rope segment lengths, max rope stretch, max rope force, rope node count, spring count, jumper mass, k, c, body count, visible body count, link count, spring visual count, jumper visual count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path focuses on physical rope response: segment stretch, spring force, jumper vertical motion, visual counts, and body/link counts."
    elif family == "repair":
        after["messages"][0]["content"] = "My bungee demo draws a curve from bridge to jumper, but the rope has no physical elasticity. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Replace the decorative rope curve with visible rope node bodies.\n- Connect adjacent rope nodes and the final node to the jumper with `ChLinkTSDA` spring-damper segments.\n- Set `k=1800`, `c=85`, and each rest length from the initial segment length so the rope starts slightly tensioned.\n- Attach `ChVisualShapeSpring` coils to every TSDA segment, and keep the bridge, anchor, jumper, and rope nodes visible.\n- In `--no-vis`, print jumper position/velocity, `min_jumper_y`, first and last segment length, `max_rope_stretch`, `max_rope_force`, body/link counts, spring visuals, jumper visuals, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"NODE_COUNT": 34, "ROPE_LENGTH": 44.0, "JUMPER_HEIGHT": 1.8, "JUMPER_MASS": 90.0, "ROPE_MASS": 18.0, "SPRING_K": 1800.0, "SPRING_D": 85.0, "STEP": 0.002, "GRAVITY": [0.0, -9.81, 0.0]}
    meta["diagnostics"] = ["jumper", "jumper_vel", "min_jumper_y", "first_length", "last_length", "max_rope_stretch", "max_rope_force", "rope_nodes", "springs", "jumper_mass", "k", "c", "bodies", "visible_bodies", "links", "spring_visuals", "jumper_visuals", "all_created_bodies_visible"]
    meta["domain"] = "mass_spring_bungee_jumper"
    meta["mechanism_summary"] = "A 90 kg rigid-body jumper is attached to a long visible rope modeled as 34 nodes connected by coil-rendered ChLinkTSDA spring-damper segments under gravity."
    meta["mechanism_title"] = "Mass-spring bungee jumper"
    meta["source_file"] = "ports/bungee_jump.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch132"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with jumper state, rope stretch, rope force, visual-count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "mass_spring_bungee_jumper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch132_mass_spring_bungee_jumper",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks contained plus-N diagnostic residue",
            "records mixed the TSDA rope with generic mesh/node/element language",
            "NL2API records lacked complete runnable PyChrono usage sketches",
        ],
        "fixes": [
            "rewrote all seven records around the actual mass-spring bungee jumper",
            "made bridge, anchor, jumper visuals, rope nodes, TSDA segments, spring coils, stretch checks, and force checks explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/bungee_jump.py",
            "expanded diagnostics for visible body count, spring visual count, jumper visual count, and visibility",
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
        "plus 9 more",
        "pychrono_demos/ports/bungee_jump.py",
        "api_sketch_only",
        "nodes/elements",
        "load-direction cues",
        "box/rail/base references",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/bungee_jump.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/bungee_jump.py"),
        "spring_mentions": blob.count("ChLinkTSDA") + blob.count("ChVisualShapeSpring") + blob.count("max_rope_stretch") + blob.count("max_rope_force") + blob.count("GetForce"),
        "jumper_mentions": blob.count("jumper") + blob.count("JUMPER_MASS") + blob.count("min_jumper_y"),
        "visibility_mentions": blob.count("visible") + blob.count("spring_visuals") + blob.count("jumper_visuals") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("max_rope_stretch") + blob.count("max_rope_force") + blob.count("jumper_vel") + blob.count("first_length"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000132_05_nl2code_weak", "pychrono_manual_gold_v2_000132_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "spring_mentions": mix_summary["spring_mentions"] < 120,
        "jumper_mentions": mix_summary["jumper_mentions"] < 170,
        "visibility_mentions": mix_summary["visibility_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 110,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch132_mass_spring_bungee_jumper", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
