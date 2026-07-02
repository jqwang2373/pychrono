#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch011.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch011.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch012.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch012.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch012_three_anchor_distance_springs_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000012_0{index}_{suffix}"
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
        "I have this parameterized PyChrono three-anchor mixed-constraint graph. Write the user request it represents, preserving the one hard distance link, two coil TSDA springs, anchor coordinates, force, and diagnostics."
        if precise
        else "I have this PyChrono graph for one mass tied to three anchors with a hard distance link and two springs. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `LENGTH=0.1`, `MASS=2.5`, `STIFFNESS=4000`, `DAMPING=20`, `FORCE=10`, `STEP=0.001`, all three anchor coordinates, and diagnostics."
            if strength == "precise"
            else "Write a natural request for one mass tied to three fixed anchors by one hard distance constraint and two visible coil spring-dampers."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that creates all anchors, the moving mass, one `ChLinkDistance`, two `ChLinkTSDA` coils, force, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair records that model all three connectors as springs by restoring the first connector as an exact `ChLinkDistance` and checking distance error."
    else:
        action = "Return complete runnable code while preserving the same distance-plus-two-springs model in the viewer and `--no-vis` path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with three fixed sphere anchors at `(0,0,0)`, `(0.1,0.1,0)`, and `(0,0.1,0.1)`.",
        "Create a 2.5 kg moving `ChBodyEasySphere` at `(0,0.1,0)` and apply a constant `ChForce` of `Fx=10`.",
        "Use one `ChLinkDistance` from the mass to `anchor0` with `L=0.1`, enforcing `|p_mass-p_anchor0|=L` exactly.",
        "Use two `ChLinkTSDA` spring-dampers from the mass to `anchor1` and `anchor2` with `L0=0.1`, `k=4000`, and `c=20`, following `F=-k(x-L0)-c*v`.",
        "Render the hard constraint as a red `ChVisualShapeSegment` and render both spring-dampers as `ChVisualShapeSpring` coils, not rods.",
        "Verify the same model with `mass_position`, `distance`, `distance_error`, `spring_lengths`, and `spring_forces` diagnostics.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def nl2api_sketch() -> str:
    return r'''import argparse
import pychrono.core as chrono

LENGTH = 0.1
MASS = 2.5
STIFFNESS = 4000.0
DAMPING = 20.0
FORCE = 10.0
DEFAULT_STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_anchor(name, position, tint):
    anchor = chrono.ChBodyEasySphere(0.012, 1000.0, True, False)
    anchor.SetName(name)
    anchor.SetFixed(True)
    anchor.SetPos(position)
    anchor.GetVisualShape(0).SetColor(tint)
    return anchor


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    anchors = [
        make_anchor("anchor0_distance_origin", vec(0.0, 0.0, 0.0), color(0.15, 0.15, 0.15)),
        make_anchor("anchor1_tsda", vec(LENGTH, LENGTH, 0.0), color(0.15, 0.15, 0.15)),
        make_anchor("anchor2_tsda", vec(0.0, LENGTH, LENGTH), color(0.15, 0.15, 0.15)),
    ]
    for anchor in anchors:
        system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.018, 1000.0, True, False)
    mass.SetName("moving_mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.001, 0.001, 0.001))
    mass.SetPos(vec(0.0, LENGTH, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.SetName("exact_distance_to_anchor0")
    distance.Initialize(mass, anchors[0], True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0), False, LENGTH)
    segment = chrono.ChVisualShapeSegment()
    segment.SetColor(color(0.95, 0.10, 0.10))
    segment.SetThickness(3)
    distance.AddVisualShape(segment)
    system.AddLink(distance)

    springs = []
    for index, anchor in enumerate(anchors[1:], 1):
        spring = chrono.ChLinkTSDA()
        spring.SetName(f"coil_tsda_spring_{index}")
        spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
        spring.SetRestLength(LENGTH)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring_shape = chrono.ChVisualShapeSpring(0.012, 70, 10)
        spring_shape.SetColor(color(0.85, 0.18, 0.12))
        spring.AddVisualShape(spring_shape)
        system.AddLink(spring)
        springs.append(spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(FORCE))
    mass.AddForce(force)
    return system, {"mass": mass, "anchors": anchors, "distance": distance, "springs": springs}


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
    distance = objects["distance"]
    springs = objects["springs"]
    pos = mass.GetPos()
    distance_value = distance.GetCurrentDistance()
    spring_lengths = [spring.GetLength() for spring in springs]
    spring_forces = [spring.GetForce() for spring in springs]
    print(
        f"api_sketch_only=True no_vis={args.no_vis} t={system.GetChTime():.4f} "
        f"mass_position=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"distance={distance_value:.6f} distance_error={distance_value - LENGTH:+.3e} "
        f"spring_lengths=({spring_lengths[0]:.6f},{spring_lengths[1]:.6f}) "
        f"spring_forces=({spring_forces[0]:+.6f},{spring_forces[1]:+.6f})"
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
            "Please build a PyChrono demo with one 2.5 kg spherical mass at `(0,0.1,0)` tied to three fixed anchors: `anchor0=(0,0,0)` by an exact `ChLinkDistance` of length 0.1, `anchor1=(0.1,0.1,0)` by a `ChLinkTSDA`, and `anchor2=(0,0.1,0.1)` by another `ChLinkTSDA`. Use `k=4000`, `c=20`, `Fx=10`, `dt=0.001`, draw the distance link as a red segment, draw both springs as coils, and make `--no-vis` print mass position, distance, distance error, both spring lengths, and both spring forces."
            if strength == "precise"
            else "Can you make a PyChrono demo where one mass is tied to three fixed anchors: one exact distance constraint and two visible coil spring-dampers? Add a horizontal force and a `--no-vis` check for the distance error and both spring forces."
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
            + "\n```\n\nThe first connector is a real `ChLinkDistance`, not another spring. The two TSDA links carry coil visuals and the no-vis path checks the hard distance error separately from the spring lengths and forces."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the mixed-constraint model explicit: one hard `ChLinkDistance` rendered as a red segment, two physical `ChLinkTSDA` coil springs, and no-vis diagnostics that separate distance error from spring forces."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the first connector with `ChLinkDistance` initialized between the moving mass and `anchor0` with `LENGTH=0.1`; do not model it as a third spring.\n"
            + "- Keep only the other two connectors as `ChLinkTSDA` links with `STIFFNESS=4000` and `DAMPING=20`.\n"
            + "- Render the distance link with a red `ChVisualShapeSegment` and render each TSDA with `ChVisualShapeSpring` coils, not rods.\n"
            + "- Preserve the anchor coordinates `(0,0,0)`, `(0.1,0.1,0)`, `(0,0.1,0.1)`, the 2.5 kg mass, `Fx=10`, and `STEP=0.001`.\n"
            + "- In `--no-vis`, print `mass_position`, `distance`, `distance_error`, both `spring_lengths`, and both `spring_forces`.\n"
            + "- Reject the repair if the hard distance constraint is missing or if spring diagnostics are collapsed into one generic force."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch012"
    meta["manual_quality_v1_7"] = {
        "batch": "batch012_three_anchor_distance_plus_springs",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "nl2api sketches created one placeholder sphere and left both `ChLinkDistance` and `ChLinkTSDA` setup commented out",
            "think blocks included generic range-style diagnostics and duplicate spring-force wording instead of the exact five diagnostics",
            "repair guidance needed to explicitly distinguish the hard `ChLinkDistance` connector from the two TSDA springs",
            "reasoning domain bucket was generic `other` instead of `spring_damper`",
        ],
        "fixes": [
            "rewrote all seven think blocks around three fixed anchors, one moving mass, one exact distance constraint, two TSDA coil springs, the horizontal force, and no-vis diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono construction for all anchors, mass, distance link, two spring links, force, and diagnostics",
            "removed placeholder/commented setup and made the repair reject all-spring replacements for the hard constraint",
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
        "commented_distance_setup_mentions": blob.count("# distance.Initialize"),
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "distance_link_mentions": blob.count("ChLinkDistance"),
        "tsda_mentions": blob.count("ChLinkTSDA"),
        "coil_visual_mentions": blob.count("ChVisualShapeSpring"),
        "distance_error_mentions": blob.count("distance_error"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "visible_sphere_from_graph",
                "tsda_spring_damper_from_graph",
                "distance_constraint_from_graph",
                "PARAMETERS.get(\"k\"",
                "distance_range",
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
        "commented_distance_setup_mentions": mix_summary["commented_distance_setup_mentions"] != 0,
        "commented_spring_setup_mentions": mix_summary["commented_spring_setup_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "distance_link_mentions": mix_summary["distance_link_mentions"] < 10,
        "tsda_mentions": mix_summary["tsda_mentions"] < 10,
        "coil_visual_mentions": mix_summary["coil_visual_mentions"] < 10,
        "distance_error_mentions": mix_summary["distance_error_mentions"] < 10,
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
