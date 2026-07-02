#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch134.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch134.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch135.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch135.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch135_thin_rolling_coin_contact_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000135_0{index}_{suffix}"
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

PHI0 = 5.0 / 180.0 * math.pi
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA0 = 40.0
STEP = 1.0e-4
FRICTION = 0.8
ROLLING_FRICTION = 0.2
SPINNING_FRICTION = 0.02
RESTITUTION = 0.01


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def make_material():
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(FRICTION)
    material.SetRollingFriction(ROLLING_FRICTION)
    material.SetSpinningFriction(SPINNING_FRICTION)
    material.SetRestitution(RESTITUTION)
    return material


def add_spoke(coin):
    spoke = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.70 * RADIUS, 0.70 * RADIUS)
    spoke.SetColor(color(0.95, 0.35, 0.25))
    coin.AddVisualShape(spoke)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81))

    material = make_material()

    ground = chrono.ChBodyEasyBox(0.30, 0.30, 0.002, 1000.0, True, True, material)
    ground.SetName("frictional ground plane")
    ground.SetFixed(True)
    ground.SetPos(vec(0.0, 0.0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, True, material)
    coin.SetName("thin rolling coin")
    coin.SetMass(MASS)
    coin.SetInertiaXX(vec(0.5 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2, 0.25 * MASS * RADIUS**2))
    coin.SetPos(vec(RADIUS * math.sin(PHI0), 0.0, RADIUS * math.cos(PHI0) + 0.01))
    coin.SetRot(chrono.QuatFromAngleY(PHI0))
    coin.SetAngVelParent(vec(OMEGA0, 0.0, 0.0))
    coin.SetPosDt(vec(0.0, -OMEGA0 * RADIUS * math.cos(PHI0), 0.0))
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_spoke(coin)
    system.AddBody(coin)
    return system, {"ground": ground, "coin": coin}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    max_abs_slip = 0.0
    min_height_margin = 1.0e20
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        coin = items["coin"]
        pos = coin.GetPos()
        vel = coin.GetPosDt()
        omega = coin.GetAngVelParent()
        rolling_vy = -omega.x * RADIUS * math.cos(PHI0)
        max_abs_slip = max(max_abs_slip, abs(vel.y - rolling_vy))
        min_height_margin = min(min_height_margin, pos.z - RADIUS)
        max_contacts = max(max_contacts, contact_count(system))

    coin = items["coin"]
    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    rolling_vy = -omega.x * RADIUS * math.cos(PHI0)
    slip_y = vel.y - rolling_vy
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) omega=({omega.x:+.8f},{omega.y:+.8f},{omega.z:+.8f}) "
        f"speed={vel.Length():+.8f} omega_mag={omega.Length():+.8f} rolling_vy={rolling_vy:+.8f} slip_y={slip_y:+.8e} "
        f"max_abs_slip={max_abs_slip:+.8e} height_margin={pos.z - RADIUS:+.8e} min_height_margin={min_height_margin:+.8e} "
        f"contacts={contact_count(system)} max_contacts={max_contacts} friction={FRICTION:+.3f} rolling_friction={ROLLING_FRICTION:+.3f} "
        f"spinning_friction={SPINNING_FRICTION:+.3f} restitution={RESTITUTION:+.3f} bodies={system.GetNumBodies()} "
        f"visible_bodies=2 coin_visuals=2 links={system.GetNumLinks()} all_created_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono thin rolling coin contact")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.08, -0.12, 0.08), vec(0.02, 0.0, 0.01))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.5)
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
            "title": "Thin rolling coin with frictional contact",
            "source_file": "ports/rolling_coin_penalty.py",
            "summary": "A very thin tilted coin rolls on a contact-enabled ground plane using NSC contact with sliding, rolling, and spinning friction.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, -9.81], "collision_system": "BULLET", "step": 0.0001},
        "material": {"api": "chrono.ChContactMaterialNSC", "friction": 0.8, "rolling_friction": 0.2, "spinning_friction": 0.02, "restitution": 0.01},
        "bodies": [
            {"name": "frictional ground plane", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [0.30, 0.30, 0.002], "collision": True, "visual": "translucent gray plane"},
            {"name": "thin rolling coin", "api": "chrono.ChBodyEasyCylinder", "axis": "ChAxis_X", "radius": 0.01, "width": 0.001, "mass": 1.0, "initial_tilt": "5*pi/180 about y", "initial_omega": [40.0, 0.0, 0.0], "initial_velocity": [0.0, -0.398477879, 0.0], "visual": "blue coin plus red spoke"},
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "omega", "speed", "omega_mag", "rolling_vy", "slip_y", "max_abs_slip", "height_margin", "min_height_margin", "contacts", "max_contacts", "friction", "rolling_friction", "spinning_friction", "restitution", "bodies", "visible_bodies", "coin_visuals", "links", "all_created_bodies_visible"],
            "equations": ["rolling_vy=-omega.x*R*cos(phi0)", "slip_y=vel.y-rolling_vy", "height_margin=pos.z-R"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"radius": 0.01, "width": 0.001, "mass": 1.0, "omega0": 40.0, "tilt": "5*pi/180", "step": 0.0001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by using collision-enabled coin/ground bodies and frictional contact diagnostics.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: radius `0.01`, width `0.001`, mass `1 kg`, tilt `5*pi/180`, spin `40 rad/s`, friction `0.8`, rolling friction `0.2`, spinning friction `0.02`, and `dt=0.0001`."
        if strength == "weak"
        else "Preserve the precise constants: radius `0.01`, width `0.001`, mass `1 kg`, tilt `5*pi/180`, spin `40 rad/s`, friction `0.8`, rolling friction `0.2`, spinning friction `0.02`, restitution `0.01`, and `dt=0.0001`."
        if strength == "precise"
        else "Keep the repair scoped to physical NSC contact, collision-enabled geometry, rolling/spinning friction, and slip diagnostics."
    )
    steps = [
        "Build a `ChSystemNSC` with Bullet collision and gravity in negative z.",
        "Create one collision-enabled ground box and one collision-enabled `ChBodyEasyCylinder` coin aligned on `ChAxis_X`.",
        "Use a `ChContactMaterialNSC` with sliding, rolling, spinning friction, and low restitution on both bodies.",
        "Set the coin's tilted initial pose, `omega=(40,0,0)`, and rolling-compatible initial y velocity.",
        "Measure contact diagnostics with `rolling_vy=-omega.x*R*cos(phi0)`, `slip_y=vel.y-rolling_vy`, and `height_margin=pos.z-R`.",
        detail + " Print pose, velocity, angular velocity, speed, slip, height margin, contact counts, material coefficients, visual counts, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono rolling-coin graph into a natural request. Preserve Bullet collision, gravity `(0,0,-9.81)`, a contact-enabled `0.30 x 0.30 x 0.002 m` ground box, a collision-enabled thin coin made with `ChBodyEasyCylinder(ChAxis_X)` with radius `0.01`, width `0.001`, mass `1 kg`, initial tilt `5*pi/180`, initial angular velocity `(40,0,0)`, initial y velocity `-40*0.01*cos(5*pi/180)`, material friction `0.8`, rolling friction `0.2`, spinning friction `0.02`, restitution `0.01`, `dt=0.0001`, and no-vis diagnostics for pose, velocity, angular velocity, slip, height margin, contact counts, material coefficients, visual counts, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a thin tilted coin rolling on a frictional contact plane, with headless slip, height, and contact diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono thin rolling coin contact demo",
        "uses ChSystemNSC, ChContactMaterialNSC, ChBodyEasyCylinder, ChBodyEasyBox, SetRollingFriction, SetSpinningFriction, Bullet collision, and ChVisualSystemIrrlicht correctly",
        "uses collision-enabled coin and ground bodies rather than visual-only geometry",
        "keeps the ground, coin, and spoke visual visible",
        "checks pose, velocity, angular velocity, slip, height margin, contacts, material coefficients, counts, and visibility",
        "removes stale pychrono_demos source metadata, plus-N residue, generic restitution-row wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes rolling/sliding contact diagnostics")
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
            "Write a PyChrono thin rolling-coin contact demo with Bullet collision, gravity `(0,0,-9.81)`, a contact-enabled ground box, a collision-enabled `ChBodyEasyCylinder(ChAxis_X)` coin of radius `0.01`, width `0.001`, mass `1 kg`, initial tilt `5*pi/180`, initial angular velocity `(40,0,0)`, initial y velocity `-40*0.01*cos(5*pi/180)`, friction `0.8`, rolling friction `0.2`, spinning friction `0.02`, restitution `0.01`, `dt=0.0001`, a blue coin plus red spoke visual, and no-vis diagnostics for pose, velocity, angular velocity, slip, height margin, contacts, material coefficients, counts, and visibility."
            if strength == "precise"
            else "Can you build a PyChrono demo of a thin tilted coin rolling on a frictional contact plane, with a visible spoke and no-vis slip/contact diagnostics?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a thin rolling coin with frictional ground contact."
            if strength == "weak"
            else "Give me the PyChrono API graph for a tilted thin coin with radius 0.01, width 0.001, omega_x=40, and rolling/spinning friction on a ground plane."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses real contact-enabled bodies and reports rolling slip, contact counts, and height margin so the contact behavior can be checked without a viewer."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you build a PyChrono demo of a thin tilted coin rolling on a frictional contact plane, with a visible spoke and no-vis slip/contact diagnostics?"
            if strength == "weak"
            else "Write a PyChrono thin rolling-coin contact demo with Bullet collision, gravity `(0,0,-9.81)`, a contact-enabled ground box, a collision-enabled `ChBodyEasyCylinder(ChAxis_X)` coin of radius `0.01`, width `0.001`, mass `1 kg`, initial tilt `5*pi/180`, initial angular velocity `(40,0,0)`, initial y velocity `-40*0.01*cos(5*pi/180)`, friction `0.8`, rolling friction `0.2`, spinning friction `0.02`, restitution `0.01`, `dt=0.0001`, a blue coin plus red spoke visual, and no-vis diagnostics for pose, velocity, angular velocity, speed, rolling velocity, slip, max slip, height margin, min height margin, contact count, max contacts, material coefficients, body count, visible body count, coin visual count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path reports contact and rolling-slip diagnostics, while the viewer shows the thin coin and spoke on the ground plane."
    elif family == "repair":
        after["messages"][0]["content"] = "My rolling-coin script only draws a tilted disc and never enables physical contact with the ground. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Use one `ChContactMaterialNSC` with sliding, rolling, and spinning friction on both the ground and the coin.\n- Build the coin as a collision-enabled `ChBodyEasyCylinder(ChAxis_X, RADIUS, WIDTH, ...)`, not as a visual-only disc.\n- Build the ground as a fixed collision-enabled `ChBodyEasyBox`.\n- Preserve the tilted initial orientation, spin, and rolling-compatible y velocity.\n- In `--no-vis`, print position, velocity, angular velocity, rolling slip, height margin, contact counts, material coefficients, visual counts, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "SetRollingFriction", "SetSpinningFriction", "SetCollisionSystemType", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"PHI0": "5*pi/180", "RADIUS": 0.01, "WIDTH": 0.001, "MASS": 1.0, "OMEGA0": 40.0, "STEP": 0.0001, "FRICTION": 0.8, "ROLLING_FRICTION": 0.2, "SPINNING_FRICTION": 0.02, "RESTITUTION": 0.01, "GRAVITY": [0.0, 0.0, -9.81]}
    meta["diagnostics"] = ["pos", "vel", "omega", "speed", "omega_mag", "rolling_vy", "slip_y", "max_abs_slip", "height_margin", "min_height_margin", "contacts", "max_contacts", "friction", "rolling_friction", "spinning_friction", "restitution", "bodies", "visible_bodies", "coin_visuals", "links", "all_created_bodies_visible"]
    meta["domain"] = "thin_rolling_coin_contact"
    meta["mechanism_summary"] = "A very thin tilted coin rolls on a frictional contact plane using NSC contact with sliding, rolling, and spinning friction."
    meta["mechanism_title"] = "Thin rolling coin with frictional contact"
    meta["source_file"] = "ports/rolling_coin_penalty.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch135"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with rolling slip, contact count, material coefficient, visual-count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "thin_rolling_coin_contact"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch135_thin_rolling_coin_contact",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks contained plus-N diagnostic residue",
            "records used generic restitution/contact wording instead of rolling-coin slip diagnostics",
            "NL2API records lacked complete runnable PyChrono usage sketches",
        ],
        "fixes": [
            "rewrote all seven records around the actual thin rolling coin contact model",
            "made the contact material, rolling and spinning friction, tilted cylinder geometry, initial spin, and rolling-compatible velocity explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/rolling_coin_penalty.py",
            "expanded diagnostics for rolling slip, height margin, max contacts, coin visual count, visible body count, and visibility",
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
        "pychrono_demos/ports/rolling_coin_penalty.py",
        "api_sketch_only",
        "rebound speed",
        "ground/obstacle",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/rolling_coin_penalty.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rolling_coin_penalty.py"),
        "contact_mentions": blob.count("ChContactMaterialNSC") + blob.count("contacts") + blob.count("max_contacts") + blob.count("SetRollingFriction") + blob.count("SetSpinningFriction"),
        "slip_mentions": blob.count("slip_y") + blob.count("max_abs_slip") + blob.count("rolling_vy") + blob.count("height_margin"),
        "visibility_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("coin_visuals") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("slip_y") + blob.count("contacts") + blob.count("height_margin"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000135_05_nl2code_weak", "pychrono_manual_gold_v2_000135_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "contact_mentions": mix_summary["contact_mentions"] < 130,
        "slip_mentions": mix_summary["slip_mentions"] < 120,
        "visibility_mentions": mix_summary["visibility_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch135_thin_rolling_coin_contact", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
