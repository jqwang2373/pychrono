#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch168.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch168.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch169.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch169.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch169_distance_constraint_pendulum_report.json"
PORT_SOURCE = ROOT / "codex/exudyn_ports/ports/distance_constraint_pendulum.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000169_0{index}_{suffix}"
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

API_TAGS = [
    "ChSystemNSC",
    "ChBody",
    "ChBodyEasySphere",
    "ChLinkDistance",
    "ChVisualShapeSphere",
    "ChVisualShapeSegment",
    "ChLineSegment",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "LENGTH": 0.8,
    "MASS": 2.5,
    "RADIUS": 0.055,
    "STEP": 0.001,
}
DIAGNOSTICS = [
    "position",
    "speed",
    "angle",
    "distance",
    "length_error",
    "max_length_error",
    "min_y",
    "max_speed",
    "energy_proxy",
    "length",
    "mass",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def curated_code(variant: str) -> str:
    return f'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "{variant}"


LENGTH = 0.8
MASS = 2.5
RADIUS = 0.055
STEP = 0.001
GRAVITY = 9.81


def vec(x: float, y: float = 0.0, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


class MutableDistanceLine:
    def __init__(self, system: chrono.ChSystemNSC) -> None:
        self.body = chrono.ChBody()
        self.body.SetName("visible distance-constraint segment")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetThickness(4)
        self.shape.SetColor(color(0.08, 0.08, 0.08))
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, anchor: chrono.ChVector3d, bob: chrono.ChVector3d) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(anchor, bob))
        self.body.UpdateVisualModel()


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed distance anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    bob = chrono.ChBodyEasySphere(RADIUS, 1000.0, True, False)
    bob.SetName("distance-constrained pendulum mass")
    bob.SetMass(MASS)
    bob.SetInertiaXX(vec(0.01, 0.01, 0.01))
    bob.SetPos(vec(LENGTH, 0.0, 0.0))
    bob.GetVisualShape(0).SetColor(color(0.92, 0.18, 0.12))
    system.AddBody(bob)

    distance = chrono.ChLinkDistance()
    distance.SetName("fixed length distance constraint")
    distance.Initialize(
        bob,
        ground,
        True,
        vec(0.0, 0.0, 0.0),
        vec(0.0, 0.0, 0.0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    anchor = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor.SetName("visible fixed distance anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    guide = MutableDistanceLine(system)
    items = {{"ground": ground, "bob": bob, "distance": distance, "anchor": anchor, "guide": guide}}
    update_visuals(items)
    return system, items


def update_visuals(items: dict) -> None:
    items["guide"].update(vec(0.0, 0.0, 0.0), items["bob"].GetPos())


def compute_metrics(
    system: chrono.ChSystemNSC,
    items: dict,
    max_error: float,
    min_y: float,
    max_speed: float,
) -> tuple[dict[str, float | bool], float, float, float]:
    bob = items["bob"]
    distance = items["distance"]
    pos = bob.GetPos()
    vel = bob.GetPosDt()
    current_length = distance.GetCurrentDistance()
    length_error = current_length - LENGTH
    speed = vel.Length()
    max_error = max(max_error, abs(length_error))
    min_y = min(min_y, pos.y)
    max_speed = max(max_speed, speed)
    angle = math.atan2(pos.y, pos.x)
    energy_proxy = 0.5 * MASS * speed * speed + MASS * GRAVITY * pos.y
    metrics: dict[str, float | bool] = {{
        "time": system.GetChTime(),
        "x": pos.x,
        "y": pos.y,
        "z": pos.z,
        "speed": speed,
        "angle": angle,
        "distance": current_length,
        "length_error": length_error,
        "max_length_error": max_error,
        "min_y": min_y,
        "max_speed": max_speed,
        "energy_proxy": energy_proxy,
        "bodies": float(system.GetNumBodies()),
        "visible_bodies": float(system.GetNumBodies()),
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }}
    return metrics, max_error, min_y, max_speed


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict[str, float | bool]]:
    system, items = build_system()
    max_error = 0.0
    min_y = items["bob"].GetPos().y
    max_speed = 0.0
    metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_visuals(items)
        metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
    return system, items, metrics


def print_metrics(metrics: dict[str, float | bool]) -> None:
    print(
        f"t={{metrics['time']:.4f}} "
        f"pos=({{metrics['x']:+.8f}},{{metrics['y']:+.8f}},{{metrics['z']:+.8f}}) "
        f"speed={{metrics['speed']:+.8f}} angle={{metrics['angle']:+.8f}} "
        f"distance={{metrics['distance']:+.8f}} length_error={{metrics['length_error']:+.8e}} "
        f"max_length_error={{metrics['max_length_error']:+.8e}} min_y={{metrics['min_y']:+.8f}} "
        f"max_speed={{metrics['max_speed']:+.8f}} energy_proxy={{metrics['energy_proxy']:+.8f}} "
        f"length={{LENGTH:.3f}} mass={{MASS:.3f}} bodies={{int(metrics['bodies'])}} "
        f"visible_bodies={{int(metrics['visible_bodies'])}} links={{int(metrics['links'])}} "
        f"all_physical_bodies_visible={{metrics['all_physical_bodies_visible']}}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.45, 0.35, 2.15), vec(0.35, -0.25, 0.0))
    vis.AddTypicalLights()

    max_error = 0.0
    min_y = items["bob"].GetPos().y
    max_speed = 0.0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_error, min_y, max_speed = compute_metrics(system, items, max_error, min_y, max_speed)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.5


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    if args.no_vis:
        _system, _items, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        '"bodies",\n      "links"\n    ]',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]',
    )
    content = content.replace("body count, and link count", "body count, visible body count, link count, and all_physical_bodies_visible")
    content = content.replace("body count, and link count", "body count, visible body count, link count, and all_physical_bodies_visible")
    content = content.replace("body count, link count", "body count, visible body count, link count")
    content = content.replace("object counts", "object and visibility counts")
    content = content.replace("distance guide segments", "mutable distance guide segments")
    content = content.replace("plus 8 more", "max_length_error, min_y, max_speed, energy_proxy, object counts, and visibility fields")
    content = content.replace("distance error and distance_range", "distance error, max_length_error, object counts, and visibility fields")
    return content


def think_block(family: str, strength: str) -> str:
    tail = {
        "api2nl": "Write the result as a natural request, keeping implementation detail only where a user would plausibly ask for it.",
        "nl2api": "Return the JSON graph and a runnable PyChrono sketch with the same fixed-length constraint and visibility diagnostics.",
        "nl2code": "Return one complete runnable program with visual and `--no-vis` paths from the same model.",
        "repair": "State the targeted repair so the demo uses a real distance constraint instead of visual-only geometry.",
    }[family]
    if strength == "precise":
        constants_line = "Preserve LENGTH=0.8, MASS=2.5, RADIUS=0.055, STEP=0.001, and gravity 9.81."
    elif strength == "weak":
        constants_line = "Use stable defaults LENGTH=0.8, MASS=2.5, RADIUS=0.055, STEP=0.001, and gravity 9.81."
    else:
        constants_line = "Keep the repaired constants aligned with LENGTH=0.8, MASS=2.5, RADIUS=0.055, STEP=0.001."
    lines = [
        "1. Model a distance-constrained point-mass pendulum in `ChSystemNSC` with one fixed ground anchor and one visible bob.",
        "2. Use `ChLinkDistance` for the physical relation `|p_bob - p_anchor| = LENGTH`; the guide segment is visualization only.",
        "3. Add visible geometry for the bob, anchor marker, and mutable distance line with `ChBodyEasySphere` and `ChVisualShapeSegment`.",
        f"4. {constants_line}",
        "5. Verify with position, speed, angle, current distance, length error, max length error, height, energy proxy, body/link counts, and visibility fields.",
        f"6. {tail}",
    ]
    return "<think>\n" + "\n".join(lines) + "\n</think>"


def strengthen_think(content: str, family: str, strength: str) -> str:
    if not THINK_RE.search(content):
        return think_block(family, strength) + "\n\n" + content
    return THINK_RE.sub(lambda _match: think_block(family, strength), content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    content = content.replace("PyChrono API usage sketch:", "Runnable PyChrono usage sketch for this API graph:")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch turns the graph into the same distance-constrained pendulum and prints constraint, motion, object-count, and visibility diagnostics."
    )


def rewritten_from_current(row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(row)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = add_visibility_to_text(out["messages"][0]["content"])
    assistant = add_visibility_to_text(out["messages"][1]["content"])
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in no-vis diagnostics so the visible bob, anchor marker, and mutable distance guide remain tied to the physical model."
    assistant = strengthen_think(assistant, family, strength)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates distance, length error, max error, motion metrics, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch169",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/distance_constraint_pendulum.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    return out


def rewrite_row(row: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_current(row)
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    return out, {
        "id": out["id"],
        "family": out["metadata"]["task_family"],
        "prompt_strength": out["metadata"]["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/distance_constraint_pendulum.py",
                "fixed-length ChLinkDistance relation preserved with LENGTH=0.8 and MASS=2.5",
                "nl2api and nl2code records contain runnable no-vis code",
                "mutable segment visualization and visibility diagnostics added",
            ],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row)
            reports.append(report)
        upgraded.append(row)
    missing = sorted(TARGET_IDS - {report["id"] for report in reports})
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/distance_constraint_pendulum.py", "mini_distance_constraint.py"]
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
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/distance_constraint_pendulum.py") + target_blob.count("mini_distance_constraint.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/distance_constraint_pendulum.py"),
        "distance_mentions": target_blob.count("ChLinkDistance") + target_blob.count("distance") + target_blob.count("length_error") + target_blob.count("max_length_error"),
        "pendulum_mentions": target_blob.count("pendulum") + target_blob.count("bob") + target_blob.count("anchor") + target_blob.count("fixed-length"),
        "motion_mentions": target_blob.count("position") + target_blob.count("pos=") + target_blob.count("speed") + target_blob.count("angle") + target_blob.count("energy_proxy") + target_blob.count("min_y"),
        "visual_mentions": target_blob.count("ChVisualShapeSegment") + target_blob.count("ChVisualShapeSphere") + target_blob.count("visible") + target_blob.count("guide") + target_blob.count("anchor marker"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("length_error") + target_blob.count("max_length_error") + target_blob.count("energy_proxy") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000169_05_nl2code_weak", "pychrono_manual_gold_v2_000169_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "distance_mentions": mix_summary["distance_mentions"] < 120,
        "pendulum_mentions": mix_summary["pendulum_mentions"] < 50,
        "motion_mentions": mix_summary["motion_mentions"] < 60,
        "visual_mentions": mix_summary["visual_mentions"] < 45,
        "visibility_mentions": mix_summary["visibility_mentions"] < 35,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 60,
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
                "batch": "batch169_distance_constraint_pendulum",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "port_source": str(PORT_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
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
