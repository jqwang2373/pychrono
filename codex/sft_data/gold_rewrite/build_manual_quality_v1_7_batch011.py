#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch010.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch010.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch011.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch011.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch011_coordinate_spring_damper_box_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000011_0{index}_{suffix}"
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
        "I have this parameterized PyChrono coordinate spring-damper slider graph. Write the user request it represents, preserving the box body, constants, coil spring visual, prismatic guide, force, and analytic diagnostics."
        if precise
        else "I have this PyChrono coordinate spring-damper slider graph with a box body and analytic reference check. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.5`, `MASS=1.6`, `STIFFNESS=4000`, damping ratio `0.05`, `FORCE=80`, `u0=-0.08`, `v0=1.0`, `STEP=0.001`, box visuals, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible box slider oscillator with a coil TSDA spring and analytic no-vis check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates the orange box mass, guide, `ChLinkTSDA`, `ChVisualShapeSpring`, constant force, analytic reference, and diagnostics."
    elif family == "repair":
        action = "Repair weak records by replacing rod-like spring visuals with `ChVisualShapeSpring` and adding analytic displacement-error diagnostics."
    else:
        action = "Return complete runnable code while preserving the same physical box-slider oscillator in the viewer and `--no-vis` path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` for a one-dimensional coordinate spring-damper oscillator constrained to the X axis.",
        "Create a 1.6 kg orange `ChBodyEasyBox` at `x=LENGTH+u0=0.42` with initial velocity `v0=1.0`, plus fixed anchor and guide rail visuals.",
        "Use `ChLinkLockPrismatic` with `Q_ROTATE_Z_TO_X` so the box can slide only along X.",
        "Use `ChLinkTSDA` with `L0=0.5`, `k=4000`, and `c=0.05*2*sqrt(m*k)`; attach `ChVisualShapeSpring` so the spring is a coil, not a rod.",
        "Apply a constant `ChForce` in +X with `F=80`, giving the analytic underdamped relation `u(t)=e^(-w0*zeta*t)(c1*cos(w*t)+c2*sin(w*t))+F/k`.",
        "Verify the same model with `body_shape=box`, `displacement`, `exact`, `error`, `velocity`, `spring_length`, and `spring_force` diagnostics.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import pychrono.core as chrono

LENGTH = 0.5
MASS = 1.6
STIFFNESS = 4000.0
DAMPING_RATIO = 0.05
DAMPING = DAMPING_RATIO * 2.0 * math.sqrt(MASS * STIFFNESS)
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
FORCE = 80.0
DEFAULT_STEP = 1.0e-3
BODY_SHAPE = "box"


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def exact_displacement(t):
    omega0 = math.sqrt(STIFFNESS / MASS)
    zeta = DAMPING / (2.0 * math.sqrt(STIFFNESS * MASS))
    omega = omega0 * math.sqrt(1.0 - zeta * zeta)
    static = FORCE / STIFFNESS
    c1 = INITIAL_DISPLACEMENT - static
    c2 = (INITIAL_VELOCITY + omega0 * zeta * c1) / omega
    return math.exp(-omega0 * zeta * t) * (c1 * math.cos(omega * t) + c2 * math.sin(omega * t)) + static


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasyBox(0.11, 0.11, 0.11, 1000.0, True, False)
    mass.SetName("orange_slider_box_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0.0, 0.0))
    mass.SetPosDt(vec(INITIAL_VELOCITY, 0.0, 0.0))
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

    anchor_marker = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor_marker.SetName("dark_spring_anchor_marker")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor_marker)

    rail = chrono.ChBodyEasyBox(1.2, 0.015, 0.015, 1000.0, True, False)
    rail.SetName("thin_gray_guide_rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.55, -0.14, 0.0))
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
    displacement = mass.GetPos().x - LENGTH
    exact = exact_displacement(system.GetChTime())
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"body_shape={BODY_SHAPE} displacement={displacement:+.8f} exact={exact:+.8f} "
        f"error={displacement - exact:+.3e} velocity={mass.GetPosDt().x:+.8f} "
        f"spring_length={spring.GetLength():.6f} spring_force={spring.GetForce():+.6f}"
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
            "Please build a PyChrono coordinate spring-damper slider oscillator with an orange box body, `LENGTH=0.5`, `MASS=1.6`, `STIFFNESS=4000`, damping ratio `0.05`, initial displacement `-0.08`, initial velocity `1.0`, constant +X force `80 N`, and `dt=0.001`. Use an X-axis prismatic guide, a fixed anchor and guide rail, a coil `ChVisualShapeSpring` on the `ChLinkTSDA`, and a `--no-vis` analytic check printing `body_shape=box`, displacement, exact displacement, error, velocity, spring length, and spring force."
            if strength == "precise"
            else "Can you make a PyChrono coordinate spring-damper oscillator where an orange box slides on a prismatic guide? I want the spring shown as a coil and a `--no-vis` comparison against the analytic damped-oscillator displacement."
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
            + "\n```\n\nThe sketch builds the real guided TSDA box oscillator: the mass is a `ChBodyEasyBox`, the spring is a `ChLinkTSDA` with a coil visual, and the no-vis diagnostics compare simulated displacement to the closed-form reference."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This code uses the same physical box-slider oscillator for visualization and `--no-vis`: an orange box constrained by a prismatic guide, a `ChLinkTSDA` coil spring, a constant +X force, and an analytic displacement check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the spring-damper as a real `ChLinkTSDA`; do not replace it with a plain visual rod or manual `SetPos` animation.\n"
            + "- Use an orange `ChBodyEasyBox` as the moving mass and keep `ChLinkLockPrismatic` with the joint frame rotated so local Z becomes the X slide direction.\n"
            + "- Attach `ChVisualShapeSpring` to the TSDA so the spring appears as a coil; keep the rail and anchor as separate fixed visual references.\n"
            + "- Preserve `LENGTH=0.5`, `MASS=1.6`, `STIFFNESS=4000`, damping ratio `0.05`, `FORCE=80`, `u0=-0.08`, `v0=1.0`, and `STEP=0.001`.\n"
            + "- Implement the underdamped analytic displacement reference `u(t)=e^(-w0*zeta*t)(c1*cos(w*t)+c2*sin(w*t))+F/k`.\n"
            + "- In `--no-vis`, print `body_shape=box`, `displacement`, `exact`, `error`, `velocity`, `spring_length`, and `spring_force`; reject the repair if it only prints position."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch011"
    meta["manual_quality_v1_7"] = {
        "batch": "batch011_coordinate_spring_damper_box",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used `plus N more` placeholders instead of naming all constants and diagnostics",
            "nl2api sketches created a placeholder sphere even though the target mechanism uses a box slider",
            "nl2api sketches had commented-out TSDA setup instead of a runnable guided oscillator",
            "repair guidance needed to explicitly preserve the box body, coil `ChVisualShapeSpring`, and analytic error diagnostics",
            "reasoning domain bucket was generic `other` instead of `spring_damper`",
        ],
        "fixes": [
            "rewrote all seven think blocks around the actual guided coordinate spring-damper box oscillator, force law, analytic solution, coil visualization, and diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for the box mass, prismatic guide, TSDA spring, constant force, rail, anchor, and no-vis analytic check",
            "removed placeholder wording and made the repair reject visual-only rods and position-only diagnostics",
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
        "commented_spring_setup_mentions": blob.count("# spring.Initialize(body, ground"),
        "box_body_mentions": blob.count("ChBodyEasyBox"),
        "coil_visual_mentions": blob.count("ChVisualShapeSpring"),
        "analytic_reference_mentions": blob.count("exact_displacement") + blob.count("exact displacement") + blob.count("analytic"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 3 more",
                "plus 2 more",
                "visible_sphere_from_graph",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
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
        "box_body_mentions": mix_summary["box_body_mentions"] < 10,
        "coil_visual_mentions": mix_summary["coil_visual_mentions"] < 10,
        "analytic_reference_mentions": mix_summary["analytic_reference_mentions"] < 10,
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
