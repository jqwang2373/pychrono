#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch019.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch019.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch020.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch020.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch020_newtonian_satellite_orbit_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000020_0{index}_{suffix}"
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


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph(match.group(1).strip())


def clean_graph(raw: str) -> str:
    graph = json.loads(raw)
    graph["mechanism"] = {
        "title": "Newtonian satellite orbit replay benchmark",
        "summary": (
            "four fixed colored satellite markers orbit a visible central mass; the headless path propagates the same circular-orbit initial states with RK4 under "
            "a=-G*M*r/|r|^3 and compares the outer satellite against the exact circular solution."
        ),
    }
    graph["force_model"] = {
        "equation": "a = -G*M*r/|r|^3",
        "initial_speed": "v0=sqrt(G*M/r)",
        "exact_solution": "r_exact(t)=r*[cos(sqrt(G*M/r^3)*t), sin(sqrt(G*M/r^3)*t), 0]",
        "integrator": "RK4 on position and velocity in the no-vis validation path",
    }
    graph["simulation"]["short_validation_duration"] = 0.2
    graph["visualization"] = {
        "scale": "VIS_SCALE=1e-6",
        "orbit_guides": "ChVisualShapeLine from ChLinePoly(180) circles",
        "markers": "blue central body plus four colored fixed satellite spheres",
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000020_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a Newtonian satellite orbit replay. Write the user request it represents, preserving the RK4 gravity equation, exact circular-orbit comparison, scaled orbit-line visualization, and no-vis diagnostics."
        if precise
        else "I have this PyChrono graph for a satellite orbit replay around a central mass. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `G=6.6743e-11`, `M_STAR=1e20`, radii `[2e5,4e5,8e5,1e6]`, `VIS_SCALE=1e-6`, `dt=100`, and the outer-satellite exact-error/energy diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible four-satellite orbit replay with a headless RK4-vs-exact circular-orbit check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the visible central mass, orbit guide curves, fixed satellite markers, RK4 propagator, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that used Chrono's uniform gravity vector by restoring the explicit central-gravity RK4 propagation and exact circular-orbit validation."
    else:
        action = "Return complete runnable code while preserving the same orbit replay in both viewer and `--no-vis` paths."

    steps = [
        "Build a zero-gravity `ChSystemNSC`; Chrono's global gravity stays `(0,0,0)` because the central acceleration is computed explicitly.",
        "Create a fixed blue `ChBodyEasySphere` central mass, four fixed colored satellite marker spheres, and a fixed body carrying orbit guide curves.",
        "Draw each circular guide with `ChVisualShapeLine` and `ChLinePoly(180)` using `VIS_SCALE=1e-6` so astronomical radii fit in the viewer.",
        "Initialize satellite states at radii `[2e5,4e5,8e5,1e6]` with `v0=sqrt(G*M_STAR/r)`.",
        "Propagate the headless state with RK4 under `a=-G*M_STAR*r/|r|^3`; the exact circular reference uses `omega=sqrt(G*M_STAR/r^3)`.",
        "In the viewer, update marker positions from the exact circular path so the rendered orbit guides and markers stay aligned.",
        "Verify `satellite_count`, integrated outer position, `outer_exact`, `exact_error`, and `energy_range` in `--no-vis` with `--duration` and `--step` controls.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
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
            "Write a PyChrono Newtonian orbit replay with zero Chrono global gravity, `G=6.6743e-11`, central mass `1e20`, four satellite radii `[2e5, 4e5, 8e5, 1e6]`, circular initial speeds `sqrt(G*M/r)`, RK4 propagation at `dt=100 s`, and visual scale `1e-6`. Show a blue central sphere, four colored fixed satellite markers, and `ChVisualShapeLine`/`ChLinePoly` circular orbit guides. Add `--no-vis` diagnostics for satellite_count, the integrated outer position, the exact outer circular position, exact_error, and energy_range."
            if strength == "precise"
            else "Can you make a PyChrono satellite orbit replay with a visible central body, four colored satellite markers, orbit guide curves, and a no-vis check that compares the numerically propagated outer orbit with the exact circular solution?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_text_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThis graph uses PyChrono for the visible bodies, guide curves, viewer, and timing scaffold. The Newtonian acceleration is explicit code, so replacing it with `SetGravitationalAcceleration` would be the wrong model."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This is an orbit replay and validation script, not a uniform-gravity fall demo. The visual scene uses scaled markers and orbit curves, while the no-vis path integrates the Newtonian central-acceleration ODE and reports the outer-orbit error against the exact circular solution."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A satellite orbit demo was changed to use Chrono's uniform gravity vector, so every satellite falls the same way instead of orbiting the central mass. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Set Chrono global gravity to zero and do not use a constant downward acceleration as the orbital model.\n"
            + "- Restore the explicit central acceleration `a=-G*M_STAR*r/|r|^3` with `G=6.6743e-11` and `M_STAR=1e20`.\n"
            + "- Restore circular initial conditions for radii `[2e5,4e5,8e5,1e6]` using `v0=sqrt(G*M_STAR/r)`.\n"
            + "- Restore RK4 propagation of position and velocity for the headless validation path.\n"
            + "- Keep the central sphere, four colored satellite markers, and orbit guide curves visible; the `VIS_SCALE=1e-6` scaling is what makes the scene readable.\n"
            + "- In the viewer, update satellite markers on the exact circular path so the markers stay aligned with the guide curves.\n"
            + "- In `--no-vis`, print `satellite_count`, integrated outer position, `outer_exact`, `exact_error`, and `energy_range`; reject repairs that only show visual animation without the RK4/exact comparison."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "orbital_dynamics"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch020"
    meta["manual_quality_v1_7"] = {
        "batch": "batch020_newtonian_satellite_orbit",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used generic constraint/force/torque diagnostic wording instead of orbit-specific RK4 and exact circular checks",
            "the graph summary blurred the visual replay and no-vis RK4 validation paths",
            "nl2api sketches used placeholder sphere scaffolding instead of the real star, orbit curves, satellite markers, and RK4 propagator",
            "repair guidance needed to explicitly reject Chrono uniform gravity as a central-orbit replacement",
            "reasoning domain bucket needed to be orbital-dynamics specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around zero global gravity, explicit central acceleration, circular initial speeds, RK4 propagation, exact circular reference, scaled orbit curves, and diagnostics",
            "cleaned API graphs to describe the orbit replay benchmark and the split between visual exact markers and headless RK4 validation",
            "replaced nl2api placeholder sketches with runnable PyChrono orbit replay code derived from the validated demo",
            "made the repair record require RK4/exact diagnostics and visible orbit markers/guides",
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
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "constraint error, force, torque, or displacement",
                "state is verified through position, velocity",
                "generic animation",
                "uniform gravity vector and all satellites fell",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"') + blob.count('"targeted_domain_bucket_v1_5": "contact"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "rk4_mentions": blob.count("RK4") + blob.count("rk4"),
        "central_acceleration_mentions": blob.count("a=-G*M") + blob.count("central acceleration") + blob.count("acceleration"),
        "exact_error_mentions": blob.count("exact_error"),
        "energy_range_mentions": blob.count("energy_range"),
        "orbit_guide_mentions": blob.count("orbit guide") + blob.count("ChLinePoly") + blob.count("ChVisualShapeLine"),
        "satellite_count_mentions": blob.count("satellite_count"),
        "global_gravity_zero_mentions": blob.count("zero global gravity") + blob.count("global gravity to zero") + blob.count("SetGravitationalAcceleration"),
        "vis_scale_mentions": blob.count("VIS_SCALE") + blob.count("visual scale"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "rk4_mentions": mix_summary["rk4_mentions"] < 25,
        "central_acceleration_mentions": mix_summary["central_acceleration_mentions"] < 12,
        "exact_error_mentions": mix_summary["exact_error_mentions"] < 10,
        "energy_range_mentions": mix_summary["energy_range_mentions"] < 8,
        "orbit_guide_mentions": mix_summary["orbit_guide_mentions"] < 16,
        "satellite_count_mentions": mix_summary["satellite_count_mentions"] < 8,
        "global_gravity_zero_mentions": mix_summary["global_gravity_zero_mentions"] < 8,
        "vis_scale_mentions": mix_summary["vis_scale_mentions"] < 10,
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
