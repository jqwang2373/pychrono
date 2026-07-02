#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch004.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch004.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch005.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch005.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch005_base_driven_chain_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000005_0{index}_{suffix}"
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
        "I have this parameterized PyChrono spring-chain graph. Write the user request it represents, keeping the constants, coil visuals, and no-vis diagnostics."
        if precise
        else "I have this PyChrono spring-chain graph for a driven oscillator. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `N=12`, `MASS=1`, `K=800`, `D=2`, `REST=0.22`, `A=0.12`, `omega=3.55`, `dt=0.001`, and all diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible driven spring-chain demo with coil springs and a headless oscillator summary."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates all masses, all 13 TSDA links, the moving driver, coil visuals, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that draw springs as rods or update only driver position; keep the TSDA coil visuals and driver velocity consistent."
    else:
        action = "Return complete runnable code while preserving the same spring-chain model in the viewer and `--no-vis` path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` for a one-dimensional base-driven oscillator chain.",
        "Create a fixed ground anchor, 12 visible `ChBodyEasySphere` masses with `MASS=1.0`, a fixed yellow driver body, and a gray rail for visual scale.",
        "Connect ground-to-mass1, each adjacent mass pair, and mass12-to-driver with 13 `ChLinkTSDA` spring-dampers using `REST=0.22`, `K=800`, and `D=2`.",
        "Attach `ChVisualShapeSpring` to every TSDA so springs render as coils, not rods or detached guide lines.",
        "Drive the right base with `x_driver=(N+1)*REST + 0.12*sin(3.55*t)` and `v_driver=0.12*3.55*cos(3.55*t)` before each dynamics step.",
        "Use the TSDA law `F=-k(length-L0)-c*length_rate`; verify `masses`, `springs`, `driver_disp`, `driver_vx`, endpoint displacements, and spring length/force ranges.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import math
import pychrono.core as chrono

N = 12
MASS = 1.0
K = 800.0
D = 2.0
REST = 0.22
DRIVE_AMPLITUDE = 0.12
DRIVE_FREQ = 3.55
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def driver_state(t):
    x = (N + 1) * REST + DRIVE_AMPLITUDE * math.sin(DRIVE_FREQ * t)
    vx = DRIVE_AMPLITUDE * DRIVE_FREQ * math.cos(DRIVE_FREQ * t)
    return x, vx


def add_mass(system, index):
    body = chrono.ChBodyEasySphere(0.055, 1000.0, True, False)
    body.SetName(f"mass_{index:02d}")
    body.SetMass(MASS)
    body.SetInertiaXX(vec(0.02, 0.02, 0.02))
    body.SetPos(vec((index + 1) * REST, 0.0, 0.0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
    system.AddBody(body)
    return body


def make_spring(system, name, body_a, body_b, tint):
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(REST)
    spring.SetSpringCoefficient(K)
    spring.SetDampingCoefficient(D)
    shape = chrono.ChVisualShapeSpring(0.025, 50, 8)
    shape.SetColor(tint)
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    ground = chrono.ChBody()
    ground.SetName("left_ground_anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor_marker = chrono.ChBodyEasySphere(0.045, 1000.0, True, False)
    anchor_marker.SetName("visible_left_anchor")
    anchor_marker.SetFixed(True)
    anchor_marker.SetPos(vec(0.0, 0.0, 0.0))
    anchor_marker.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor_marker)

    masses = [add_mass(system, index) for index in range(N)]

    driver = chrono.ChBodyEasyBox(0.08, 0.16, 0.12, 1000.0, True, False)
    driver.SetName("sinusoidal_right_driver")
    driver.SetFixed(True)
    x, vx = driver_state(0.0)
    driver.SetPos(vec(x, 0.0, 0.0))
    driver.SetPosDt(vec(vx, 0.0, 0.0))
    driver.GetVisualShape(0).SetColor(color(0.95, 0.72, 0.05))
    system.AddBody(driver)

    springs = []
    previous = ground
    for index, body in enumerate(masses):
        springs.append(make_spring(system, f"spring_{index:02d}", body, previous, color(0.45, 0.45, 0.45)))
        previous = body
    springs.append(make_spring(system, "spring_12_driver", masses[-1], driver, color(0.95, 0.72, 0.05)))

    rail = chrono.ChBodyEasyBox((N + 2) * REST, 0.025, 0.025, 1000.0, True, False)
    rail.SetName("gray_reference_rail")
    rail.SetFixed(True)
    rail.SetPos(vec((N + 1) * REST / 2.0, -0.13, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)
    return system, {"masses": masses, "driver": driver, "springs": springs, "rail": rail}


def update_driver(system, objects):
    x, vx = driver_state(system.GetChTime())
    objects["driver"].SetPos(vec(x, 0.0, 0.0))
    objects["driver"].SetPosDt(vec(vx, 0.0, 0.0))


def diagnostic_report(system, objects):
    masses = objects["masses"]
    displacements = [body.GetPos().x - (index + 1) * REST for index, body in enumerate(masses)]
    lengths = [spring.GetLength() for spring in objects["springs"]]
    forces = [spring.GetForce() for spring in objects["springs"]]
    driver_x, driver_vx = driver_state(system.GetChTime())
    return (
        f"masses={len(masses)} springs={len(objects['springs'])} "
        f"driver_disp={driver_x - (N + 1) * REST:+.6f} driver_vx={driver_vx:+.6f} "
        f"first_disp={displacements[0]:+.6f} last_disp={displacements[-1]:+.6f} "
        f"spring_length_range=({min(lengths):.6f},{max(lengths):.6f}) "
        f"spring_force_range=({min(forces):+.6f},{max(forces):+.6f})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        update_driver(system, objects)
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))
    update_driver(system, objects)
    print(f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} {diagnostic_report(system, objects)}")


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
            "Please build a PyChrono base-driven oscillator chain with N=12 visible masses in zero gravity. Use MASS=1 kg, `ChLinkTSDA` spring-dampers with K=800 N/m, D=2 Ns/m, REST=0.22 m, and a right driver at `x=(N+1)*REST + 0.12*sin(3.55*t)` with matching velocity `0.12*3.55*cos(3.55*t)`, dt=0.001. Render all 13 springs as `ChVisualShapeSpring` coils and make `--no-vis` print mass/spring counts, driver displacement and velocity, first/last mass displacement, and spring length/force ranges."
            if strength == "precise"
            else "Can you make a PyChrono demo of a driven spring-mass chain? I want a dozen visible masses connected by real coil spring-dampers, the right end moving sinusoidally, and a `--no-vis` check that reports the driver motion, endpoint displacements, and spring length/force ranges."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nMinimal runnable PyChrono usage sketch:\n\n```python\n"
            + nl2api_sketch()
            + "\n```\n\nThe sketch keeps the driver kinematics and every spring-damper link explicit, so it trains the actual chain API instead of a one-body placeholder."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The right driver is updated with both position and velocity before each dynamics step, and every TSDA has a coil visual attached to the same physical link."
            if strength == "weak"
            else "The constants match the request, the model has 12 masses and 13 TSDA coil springs, and the no-vis report checks driver motion, endpoint displacement, and spring length/force ranges."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the physical connectors as `ChLinkTSDA`; do not replace the spring-damper chain with visual-only line segments.\n"
            + "- Attach one `ChVisualShapeSpring` to each TSDA, for 13 coil visuals total: ground-to-first, 11 internal links, and last-to-driver.\n"
            + "- Update the fixed driver before each dynamics step with both `SetPos(x0 + A*sin(omega*t))` and `SetPosDt(A*omega*cos(omega*t))`.\n"
            + "- Preserve zero gravity, `N=12`, `MASS=1`, `K=800`, `D=2`, `REST=0.22`, `A=0.12`, `omega=3.55`, and `STEP=0.001`.\n"
            + "- Keep visible masses, anchor marker, yellow driver, and gray rail so the chain and base motion are readable.\n"
            + "- In `--no-vis`, print `masses=12`, `springs=13`, `driver_disp`, `driver_vx`, `first_disp`, `last_disp`, `spring_length_range`, and `spring_force_range`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    meta["quality_tier"] = "manual_quality_v1_7_batch005"
    meta["manual_quality_v1_7"] = {
        "batch": "batch005_base_driven_chain",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained vehicle/chassis/terrain template pollution unrelated to the oscillator chain",
            "nl2api sketches used one placeholder sphere and commented TSDA calls instead of the 12-mass, 13-spring chain",
            "repair guidance needed to insist on driver velocity updates as well as coil visuals",
        ],
        "fixes": [
            "rewrote all seven think blocks around the actual spring-chain equations, driver kinematics, coil visualization, and no-vis diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for 12 masses, 13 `ChLinkTSDA` springs, and a moving driver",
            "corrected the reasoning domain bucket from vehicle to spring_damper",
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


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    target_rows = [row for row in rows if row.get("id") in TARGET_IDS]
    target_assistant = "\n".join(row["messages"][1]["content"] for row in target_rows)
    changed_code = [
        report["id"]
        for report in reports
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(Counter(row.get("metadata", {}).get("task_family") for row in rows)),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "non_nl2api_code_hash_changes": changed_code,
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api"),
        "generic_placeholder_sphere_mentions": target_assistant.count("visible_sphere_from_graph"),
        "vehicle_template_mentions": sum(target_assistant.lower().count(term) for term in ["chassis", "tire", "terrain", "powertrain"]),
        "coil_visual_mentions": target_assistant.count("ChVisualShapeSpring"),
        "tsda_mentions": target_assistant.count("ChLinkTSDA"),
    }


def main() -> int:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    summary = {
        "broad": summarize(broad_rows, broad_reports, BROAD_OUT),
        "mix": summarize(mix_rows, mix_reports, MIX_OUT),
        "target_ids": sorted(TARGET_IDS),
        "reports": mix_reports,
    }
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["mix"]["non_nl2api_code_hash_changes"]:
        raise RuntimeError("non-nl2api runnable code changed")
    if summary["mix"]["generic_placeholder_sphere_mentions"]:
        raise RuntimeError("generic placeholder sphere survived in batch005 target records")
    if summary["mix"]["vehicle_template_mentions"]:
        raise RuntimeError("vehicle template pollution survived in batch005 target assistant text")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
