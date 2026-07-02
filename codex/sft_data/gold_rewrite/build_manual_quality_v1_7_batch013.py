#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch012.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch012.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch013.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch013.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch013_constrained_spring_x_load_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000013_0{index}_{suffix}"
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


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def graph_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return match.group(1).strip()


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameterized PyChrono constrained-spring graph. Write the user request it represents, preserving the prismatic guide, TSDA coil spring, constant x-load, constants, and diagnostics."
        if precise
        else "I have this PyChrono graph for a mass constrained to slide along X with a spring-damper and x-load. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=1.0`, `MASS=1.0`, `STIFFNESS=1000`, `DAMPING=80`, `FORCE=10`, `STEP=0.001`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a mass on an X-axis prismatic guide with a visible coil TSDA spring, constant x-load, and no-vis checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates the guide, sphere mass, TSDA coil spring, constant force, rail visuals, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair records that let the body drift in Y/Z or draw a rod by restoring the `ChLinkLockPrismatic` guide and `ChVisualShapeSpring` coil."
    else:
        action = "Return complete runnable code while preserving the same constrained TSDA spring model in the viewer and `--no-vis` path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with a fixed ground body and a 1 kg orange `ChBodyEasySphere` initially at `(1,0,0)`.",
        "Use `ChLinkLockPrismatic` with `Q_ROTATE_Z_TO_X` so the mass can move only along X and transverse Y/Z coordinates stay near zero.",
        "Use `ChLinkTSDA` from the mass to ground with `L0=1.0`, `k=1000`, and `c=80`, following `F=-k(x-L0)-c*v`.",
        "Apply a constant +X `ChForce` with `F=10`; the static displacement reference is `u_static=F/k=0.01`.",
        "Render the mass, anchor, and rail, and attach `ChVisualShapeSpring` to the TSDA so the spring is a coil, not a rod.",
        "Verify the same model with `displacement`, `static_ref`, `spring_length`, `spring_force`, `transverse`, and `vx` diagnostics.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

LENGTH = 1.0
MASS = 1.0
STIFFNESS = 1000.0
DAMPING = 80.0
FORCE = 10.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    mass.SetName("orange_sliding_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.55, 0.05))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("x_axis_prismatic_guide")
    slider.Initialize(mass, ground, chrono.ChFramed(vec(LENGTH, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("coil_tsda_spring_damper")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.05, 80, 15)
    spring_shape.SetColor(color(0.10, 0.40, 0.85))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("dark_anchor_marker")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox(1.3, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("x_axis_guide_rail_visual")
    rail.SetFixed(True)
    rail.SetPos(vec(0.65, -0.14, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(force)
    return system, {"mass": mass, "spring": spring, "slider": slider}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    mass = objects["mass"]
    spring = objects["spring"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    displacement = pos.x - LENGTH
    static_reference = FORCE / STIFFNESS
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"displacement={displacement:+.6f} static_ref={static_reference:+.6f} "
        f"spring_length={spring.GetLength():.6f} spring_force={spring.GetForce():+.6f} "
        f"transverse=({pos.y:+.3e},{pos.z:+.3e}) vx={vel.x:+.6f}"
    )


if __name__ == "__main__":
    main()'''


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    user = after["messages"][0]["content"]
    assistant = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(user, precise=strength == "precise")
        final = (
            "Please build a PyChrono constrained spring demo with a 1 kg sphere initially at `x=1.0`, no gravity, an X-axis `ChLinkLockPrismatic` guide, a `ChLinkTSDA` spring-damper to ground with `L0=1.0`, `k=1000`, `c=80`, and a constant +X force of `10 N`. Use `dt=0.001`, draw the spring as a coil with `ChVisualShapeSpring`, show the anchor and guide rail, and make `--no-vis` print displacement, `static_ref=F/k`, spring length, spring force, transverse coordinates, and x velocity."
            if strength == "precise"
            else "Can you make a PyChrono demo of a mass constrained to slide on the X axis, pulled by a constant force and attached to ground by a visible coil spring-damper? I need `--no-vis` diagnostics for displacement, transverse locking, spring force, and x velocity."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThe rail is only a visual cue. The actual transverse lock is the `ChLinkLockPrismatic`; the physical spring is a `ChLinkTSDA` with a coil visual."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the constraint and force model explicit: the prismatic link locks Y/Z motion, the TSDA is the physical spring-damper, and the no-vis output compares displacement with `F/k` while reporting spring force, transverse coordinates, and x velocity."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add or restore `ChLinkLockPrismatic` between the mass and ground with `chrono.Q_ROTATE_Z_TO_X`; the rail mesh alone must not be treated as the constraint.\n"
            + "- Keep the spring-damper as a real `ChLinkTSDA` with `LENGTH=1.0`, `STIFFNESS=1000`, and `DAMPING=80`.\n"
            + "- Attach `ChVisualShapeSpring` to the TSDA so the connector is rendered as a coil, not as a straight rod.\n"
            + "- Preserve the constant `ChForce` with `Fx=10`, zero gravity, `MASS=1.0`, and `STEP=0.001`.\n"
            + "- In `--no-vis`, print `displacement`, `static_ref=F/k`, `spring_length`, `spring_force`, `transverse=(y,z)`, and `vx`.\n"
            + "- Reject the repair if the sphere can drift in Y/Z or if the spring is only a visual element."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch013"
    meta["manual_quality_v1_7"] = {
        "batch": "batch013_constrained_spring_x_load",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches created a placeholder sphere and left the TSDA setup commented out instead of building the constrained spring model",
            "think blocks used placeholder diagnostic wording and duplicate spring-force wording instead of naming all six diagnostics",
            "repair guidance needed to distinguish the actual `ChLinkLockPrismatic` constraint from the visual guide rail",
            "reasoning domain bucket was generic `other` instead of `spring_damper`",
        ],
        "fixes": [
            "rewrote all seven think blocks around the prismatic guide, TSDA coil spring, constant x-load, static reference, and transverse diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the mass, guide, TSDA spring, force, rail, anchor, and no-vis diagnostics",
            "removed placeholder/commented setup and made the repair reject visual-only springs or rail-only constraints",
            "preserved the two nl2code runnable Python code hashes",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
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
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "placeholder_sphere_mentions": blob.count("visible_sphere_from_graph"),
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic"),
        "tsda_mentions": blob.count("ChLinkTSDA"),
        "coil_visual_mentions": blob.count("ChVisualShapeSpring"),
        "static_ref_mentions": blob.count("static_ref"),
        "transverse_mentions": blob.count("transverse"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "visible_sphere_from_graph",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
                "physical bodies and springs",
            ]
        ),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    for report in mix_reports:
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]:
            raise RuntimeError(f"unexpected non-NL2API code hash change: {report['id']}")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": bool(mix_summary["non_nl2api_code_hash_changes"]),
        "placeholder_sphere_mentions": mix_summary["placeholder_sphere_mentions"] != 0,
        "commented_spring_setup_mentions": mix_summary["commented_spring_setup_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 10,
        "tsda_mentions": mix_summary["tsda_mentions"] < 10,
        "coil_visual_mentions": mix_summary["coil_visual_mentions"] < 10,
        "static_ref_mentions": mix_summary["static_ref_mentions"] < 10,
        "transverse_mentions": mix_summary["transverse_mentions"] < 10,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
