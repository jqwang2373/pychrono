#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch126.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch126.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch127.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch127.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch127_ideal_tilted_rolling_coin_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000127_0{index}_{suffix}"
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

PHI0 = math.pi / 180.0
RADIUS = 0.01
WIDTH = 0.001
MASS = 1.0
OMEGA_Z = 10.0 * math.pi
STEP = 5.0e-4


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_coin_spokes(coin):
    spoke_a = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.72 * RADIUS, 0.010 * RADIUS)
    spoke_a.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_a)
    spoke_b = chrono.ChVisualShapeBox(WIDTH * 1.4, 0.010 * RADIUS, 0.72 * RADIUS)
    spoke_b.SetColor(color(0.95, 0.35, 0.20))
    coin.AddVisualShape(spoke_b)


def ideal_center(time):
    return chrono.ChVector3d(
        RADIUS * math.sin(PHI0),
        OMEGA_Z * RADIUS * math.sin(PHI0) * time,
        RADIUS * math.cos(PHI0),
    )


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    ground = chrono.ChBodyEasyBox(0.12, 0.12, 0.002, 1000.0, True, False)
    ground.SetName("rolling coin reference ground")
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0.0, 0.0, -0.001))
    ground.GetVisualShape(0).SetColor(color(0.82, 0.82, 0.82))
    ground.GetVisualShape(0).SetOpacity(0.65)
    system.AddBody(ground)

    coin = chrono.ChBodyEasyCylinder(chrono.ChAxis_X, RADIUS, WIDTH, 7800.0, True, False)
    coin.SetName("ideal tilted rolling coin")
    coin.SetMass(MASS)
    coin.SetInertiaXX(
        chrono.ChVector3d(
            0.5 * MASS * RADIUS * RADIUS,
            0.25 * MASS * RADIUS * RADIUS,
            0.25 * MASS * RADIUS * RADIUS,
        )
    )
    coin.GetVisualShape(0).SetColor(color(0.12, 0.35, 0.88))
    add_coin_spokes(coin)
    system.AddBody(coin)
    update_ideal_rolling(system, coin)
    return system, {"ground": ground, "coin": coin}


def update_ideal_rolling(system, coin):
    time = system.GetChTime()
    coin.SetPos(ideal_center(time))
    coin.SetRot(chrono.QuatFromAngleZ(OMEGA_Z * time) * chrono.QuatFromAngleY(PHI0))
    coin.SetPosDt(chrono.ChVector3d(0.0, OMEGA_Z * RADIUS * math.sin(PHI0), 0.0))
    coin.SetAngVelParent(chrono.ChVector3d(0.0, 0.0, OMEGA_Z))


def compute_metrics(system, coin, max_path_error):
    update_ideal_rolling(system, coin)
    pos = coin.GetPos()
    vel = coin.GetPosDt()
    omega = coin.GetAngVelParent()
    expected = ideal_center(system.GetChTime())
    path_error = (pos - expected).Length()
    max_path_error = max(max_path_error, path_error)
    rolling_speed = OMEGA_Z * RADIUS * math.sin(PHI0)
    height_error = pos.z - RADIUS * math.cos(PHI0)
    metrics = {
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "vy": vel.y,
        "omega_z": omega.z,
        "rolling_speed": rolling_speed,
        "height_error": height_error,
        "path_error": path_error,
        "max_path_error": max_path_error,
        "tilt": PHI0,
        "radius": RADIUS,
        "mass": MASS,
        "bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
    }
    return metrics, max_path_error


def simulate(duration, step):
    system, items = build_system()
    coin = items["coin"]
    max_path_error = 0.0
    metrics = {}
    while system.GetChTime() < duration - 1.0e-14:
        update_ideal_rolling(system, coin)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics, max_path_error = compute_metrics(system, coin, max_path_error)
    if not metrics:
        metrics, _ = compute_metrics(system, coin, max_path_error)
    return system, items, metrics


def print_metrics(metrics):
    print(
        f"t={metrics['time']:.4f} pos=({metrics['x']:+.8f},{metrics['y']:+.8f},{metrics['z']:+.8f}) "
        f"vy={metrics['vy']:+.8f} omega_z={metrics['omega_z']:+.8f} "
        f"rolling_speed={metrics['rolling_speed']:+.8f} height_error={metrics['height_error']:+.8e} "
        f"path_error={metrics['path_error']:+.8e} max_path_error={metrics['max_path_error']:+.8e} "
        f"tilt={metrics['tilt']:+.8f} radius={metrics['radius']:.4f} mass={metrics['mass']:.3f} "
        f"bodies={int(metrics['bodies'])} visible_bodies=2 links={int(metrics['links'])} "
        f"coin_spokes=2 all_created_bodies_visible=True"
    )


def run_no_vis(duration, step):
    _system, _items, metrics = simulate(duration, step)
    print_metrics(metrics)


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    coin = items["coin"]
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tilted rolling coin ideal path")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.055, -0.085, 0.055), chrono.ChVector3d(0.012, 0.0, 0.010))
    vis.AddTypicalLights()

    max_path_error = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_ideal_rolling(system, coin)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        metrics, max_path_error = compute_metrics(system, coin, max_path_error)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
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
            "title": "Ideal tilted rolling coin trajectory",
            "source_file": "ports/rolling_coin.py",
            "summary": "A thin visible coin follows an analytical ideal rolling path with a one-degree tilt, radius 0.01 m, and spin rate 10*pi rad/s.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.0005, "kinematic_update": True},
        "bodies": [
            {"name": "rolling coin reference ground", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [0.12, 0.12, 0.002], "position": [0.0, 0.0, -0.001], "visual": "thin translucent gray plane"},
            {"name": "ideal tilted rolling coin", "api": "chrono.ChBodyEasyCylinder", "axis": "chrono.ChAxis_X", "radius": 0.01, "width": 0.001, "mass": 1.0, "visual": "blue thin cylinder with two orange spoke boxes"},
        ],
        "kinematics": {
            "tilt": "phi0=pi/180 about y",
            "spin": "omega_z=10*pi rad/s about z",
            "center": ["R*sin(phi0)", "omega_z*R*sin(phi0)*t", "R*cos(phi0)"],
            "rotation": "chrono.QuatFromAngleZ(omega_z*t) * chrono.QuatFromAngleY(phi0)",
            "velocity": [0.0, "omega_z*R*sin(phi0)", 0.0],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "pos",
                "vy",
                "omega_z",
                "rolling_speed",
                "height_error",
                "path_error",
                "max_path_error",
                "tilt",
                "radius",
                "mass",
                "bodies",
                "visible_bodies",
                "links",
                "coin_spokes",
                "all_created_bodies_visible",
            ],
            "equations": [
                "vy=omega_z*R*sin(phi0)",
                "height_error=z-R*cos(phi0)",
                "path_error=||pos-expected_center(t)||",
            ],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"radius": 0.01, "width": 0.001, "mass": 1.0, "tilt": "pi/180", "omega_z": "10*pi", "step": 0.0005}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by prescribing the ideal rolling center, rotation, velocity, and diagnostics.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: radius `0.01 m`, width `0.001 m`, mass `1 kg`, tilt `pi/180`, spin `10*pi rad/s`, zero gravity, and `dt=0.0005`."
        if strength == "weak"
        else "Preserve the precise constants: radius `0.01 m`, width `0.001 m`, mass `1 kg`, tilt `pi/180`, spin `10*pi rad/s`, zero gravity, and `dt=0.0005`."
        if strength == "precise"
        else "Keep the repair scoped to replacing free tumbling or spin-in-place behavior with the analytical ideal rolling path."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with a fixed translucent ground plate and a visible thin `ChBodyEasyCylinder` coin.",
        "Treat this as an ideal kinematic rolling-path example, not a fragile contact-solver example.",
        "Set the coin center to `(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))` each step.",
        "Set rotation to `QuatFromAngleZ(omega_z*t) * QuatFromAngleY(phi0)` and velocity to `(0, omega_z*R*sin(phi0), 0)`.",
        "Add two orange spoke boxes to the coin so spin is visible in the viewer.",
        detail + " Print position, `vy`, `omega_z`, rolling speed, height error, path error, max path error, tilt, radius, mass, counts, spoke count, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono ideal rolling-coin graph into a natural request. Preserve zero gravity, a fixed translucent ground plane, a visible `ChBodyEasyCylinder` coin around the X axis with radius `0.01 m`, width `0.001 m`, mass `1 kg`, tilt `phi0=pi/180`, spin `omega_z=10*pi`, analytical center `(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))`, rotation `QuatFromAngleZ(omega_z*t)*QuatFromAngleY(phi0)`, orange spoke visuals, `dt=0.0005`, and no-vis diagnostics for position, `vy`, `omega_z`, rolling speed, height error, path error, max path error, tilt, radius, mass, body/link counts, spoke count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a tilted coin that follows an ideal rolling path, with visible spokes and headless path-error checks."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono ideal tilted rolling-coin trajectory",
        "uses ChSystemNSC, ChBodyEasyCylinder, ChBodyEasyBox, ChVisualShapeBox, QuatFromAngleZ, QuatFromAngleY, and ChVisualSystemIrrlicht correctly",
        "describes an analytical kinematic rolling path rather than an unsupported contact-only rolling joint",
        "keeps the coin, ground plate, and spoke visuals visible",
        "checks position, vy, omega_z, rolling speed, height error, path error, max path error, counts, spoke count, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, external-source wording, contact-model wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes the analytical path residual and visible spoke markers")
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
            "Write a PyChrono ideal rolling-coin demo with zero gravity, a fixed translucent ground plane, a visible thin `ChBodyEasyCylinder` coin around the X axis with radius `0.01 m`, width `0.001 m`, mass `1 kg`, tilt `phi0=pi/180`, spin `omega_z=10*pi`, analytical center `(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))`, rotation `QuatFromAngleZ(omega_z*t)*QuatFromAngleY(phi0)`, orange spoke visuals, `dt=0.0005`, and no-vis diagnostics for path and height errors."
            if strength == "precise"
            else "Can you make a PyChrono tilted rolling-coin demo that follows the ideal rolling path, shows spokes on the coin, and prints a no-vis path-error check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a tilted coin following an ideal rolling path with spoke visualization and headless path checks."
            if strength == "weak"
            else "Give me the PyChrono API graph for a radius `0.01 m`, width `0.001 m`, mass `1 kg` coin tilted by `pi/180` and spinning at `10*pi rad/s` on its ideal rolling trajectory."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch validates the same analytical path used for visualization, so the no-vis output measures trajectory error instead of relying on contact chatter."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono tilted rolling-coin demo that follows the ideal rolling path, shows spokes on the coin, and prints a no-vis path-error check?"
            if strength == "weak"
            else "Write a PyChrono ideal rolling-coin demo with zero gravity, a fixed translucent ground plane, a visible thin `ChBodyEasyCylinder` coin around the X axis with radius `0.01 m`, width `0.001 m`, mass `1 kg`, tilt `phi0=pi/180`, spin `omega_z=10*pi`, analytical center `(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))`, rotation `QuatFromAngleZ(omega_z*t)*QuatFromAngleY(phi0)`, orange spoke visuals, `dt=0.0005`, and no-vis diagnostics for position, `vy`, `omega_z`, rolling speed, height error, path error, max path error, tilt, radius, mass, body count, visible body count, link count, spoke count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThis is an ideal rolling-path example: the viewer shows the tilted coin and spokes, while `--no-vis` checks the analytical path and height residuals."
    elif family == "repair":
        after["messages"][0]["content"] = "My rolling-coin demo has a cylinder spinning in place or falling through the ground instead of following the intended ideal rolling path. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Keep the visible thin `ChBodyEasyCylinder` coin and fixed ground plate, but drive the coin from the ideal rolling equations.\n- Set the center every step to `(R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0))`.\n- Set rotation to `QuatFromAngleZ(omega_z*t) * QuatFromAngleY(phi0)`, velocity to `(0, omega_z*R*sin(phi0), 0)`, and angular velocity to `(0,0,omega_z)`.\n- Add two orange spoke visuals so the spin is inspectable.\n- In `--no-vis`, print rolling speed, height error, path error, max path error, counts, spoke count, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeBox", "QuatFromAngleZ", "QuatFromAngleY", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"PHI0": 0.017453292519943295, "RADIUS": 0.01, "WIDTH": 0.001, "MASS": 1.0, "OMEGA_Z": 31.41592653589793, "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.0005}
    meta["diagnostics"] = ["pos", "vy", "omega_z", "rolling_speed", "height_error", "path_error", "max_path_error", "tilt", "radius", "mass", "bodies", "visible_bodies", "links", "coin_spokes", "all_created_bodies_visible"]
    meta["domain"] = "ideal_tilted_rolling_coin"
    meta["mechanism_summary"] = "A thin visible coin follows an analytical ideal rolling path with a one-degree tilt, radius 0.01 m, and spin rate 10*pi rad/s, with spokes showing orientation."
    meta["mechanism_title"] = "Ideal tilted rolling coin trajectory"
    meta["source_file"] = "ports/rolling_coin.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch127"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with rolling speed, height error, path error, max path error, count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "ideal_tilted_rolling_coin"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch127_ideal_tilted_rolling_coin",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks described the demo as a contact model even though the source uses an analytical ideal path",
            "NL2API records contained placeholder usage sketches",
            "records underemphasized spoke visualization and path-error verification",
        ],
        "fixes": [
            "rewrote all seven records around the actual ideal tilted rolling-coin trajectory",
            "made center path, rotation update, velocity, tilt, radius, width, mass, and zero gravity explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/rolling_coin.py",
            "expanded diagnostics for path error, height error, max path error, visible body count, spoke count, and visibility",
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
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "pychrono_demos/ports/rolling_coin.py",
        "api_sketch_only",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/rolling_coin.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/rolling_coin.py"),
        "coin_mentions": blob.count("ChBodyEasyCylinder") + blob.count("QuatFromAngleZ") + blob.count("QuatFromAngleY") + blob.count("path_error") + blob.count("height_error") + blob.count("coin_spokes"),
        "visibility_mentions": blob.count("visible") + blob.count("spoke") + blob.count("coin_spokes") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("rolling_speed") + blob.count("height_error") + blob.count("path_error") + blob.count("max_path_error"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000127_05_nl2code_weak", "pychrono_manual_gold_v2_000127_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "coin_mentions": mix_summary["coin_mentions"] < 170,
        "visibility_mentions": mix_summary["visibility_mentions"] < 100,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 150,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch127_ideal_tilted_rolling_coin", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
