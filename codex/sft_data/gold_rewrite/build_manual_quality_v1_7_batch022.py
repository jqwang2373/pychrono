#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch021.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch021.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch022.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch022.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch022_seismic_isolation_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000022_0{index}_{suffix}"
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


def clean_graph(raw: str) -> str:
    graph = json.loads(raw)
    graph["mechanism"] = {
        "title": "seismic isolation base-excitation comparison",
        "summary": (
            "two 10 kg structures ride on identical sinusoidal shaking bases; the red row uses a stiff lightly damped isolator and the blue row uses a softer, more damped isolator, "
            "with drift measured relative to the moving base."
        ),
    }
    graph["base_motion"] = {
        "amplitude": 0.35,
        "frequency": 1.15,
        "omega": "2*pi*1.15",
        "position": "x_base=A*sin(omega*t)",
        "velocity": "v_base=A*omega*cos(omega*t)",
        "implementation": "update each fixed base with SetPos and SetPosDt before every dynamics step",
    }
    graph["validation"] = {
        "diagnostics": ["base", "stiff_drift", "isolated_drift", "peak_drift", "spring_lengths", "spring_forces"],
        "equations": [
            "drift = x_structure - x_base",
            "spring force comes from the TSDA law using the moving base position and velocity",
        ],
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph(match.group(1).strip())


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000022_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a seismic-isolation base-excitation comparison. Write the user request it represents, preserving the moving-base position/velocity update, TSDA parameters, coil visuals, and drift/force diagnostics."
        if precise
        else "I have this PyChrono graph for comparing a stiff structure and an isolated structure on the same shaking base input. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `AMP=0.35`, `FREQ=1.15`, `STRUCTURE_MASS=10`, stiff `k=700,c=7`, isolated `k=75,c=18`, `ANCHOR_LENGTH=0.75`, and `STEP=0.001`."
            if strength == "precise"
            else "Write a natural request for a readable seismic-isolation comparison with drift, peak drift, and spring-force checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds both moving bases, both structures, TSDA coil isolators, synchronized base velocity, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that only animate base position visually by restoring `SetPosDt`, drift diagnostics, and TSDA force checks."
    else:
        action = "Return complete runnable code while preserving the same moving-base physics, viewer, and `--no-vis` validation path."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with two fixed gray base bodies at separate z rows and two visible 10 kg structure boxes.",
        "Drive both fixed bases with the same sinusoidal input `x_base=0.35*sin(2*pi*1.15*t)`.",
        "Update both `base.SetPos(...)` and `base.SetPosDt(...)` before stepping so the TSDA damping term sees the correct support velocity.",
        "Connect the red stiff row with `ChLinkTSDA` `k=700`, `c=7`, `L0=0.75`, and the blue isolated row with `k=75`, `c=18`, `L0=0.75`.",
        "Render foundations, structures, floor, labels, and both isolators as `ChVisualShapeSpring` coils rather than rods.",
        "Measure `stiff_drift=x_stiff-x_base` and `isolated_drift=x_isolated-x_base`; track peak absolute drift for both rows.",
        "Print `base`, `stiff_drift`, `isolated_drift`, `peak_drift`, `spring_lengths`, and `spring_forces` in `--no-vis`.",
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
            "Write a PyChrono seismic isolation demo with two 10 kg structures on identical sinusoidal base excitation `x=0.35*sin(2*pi*1.15*t)`. Use a red stiff isolator with `k=700`, `c=7` and a blue isolated row with `k=75`, `c=18`, both with rest length `0.75`. The fixed bases must update both position and velocity so TSDA damping is correct. Show gray foundations, red/blue structures, coil spring visuals, and labels, and make `--no-vis` print base position/velocity, stiff and isolated drift, peak drift, spring lengths, and spring forces with `dt=0.001`."
            if strength == "precise"
            else "Can you make a PyChrono seismic-isolation comparison with one stiff structure and one softer, more damped isolated structure on the same shaking base input? I want coil isolators, visible moving bases, and a no-vis drift/force summary."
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
            + "\n```\n\nThe key modeling detail is that the base motion is not just a visual animation: `SetPosDt` must track `A*omega*cos(omega*t)` so the TSDA damping force is physically consistent."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the base-excitation physics tied to the TSDA force law: the fixed bases move and carry velocity, the isolators are visible coils, and the no-vis path reports drift and spring forces so the stiff and isolated responses can be compared without opening the viewer."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A seismic-isolation demo only animates the base positions visually and never sets support velocity, so the TSDA damping response and drift checks are wrong. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep two separate fixed base bodies and two 10 kg structure bodies, one stiff row and one isolated row.\n"
            + "- Drive both bases with `x_base=AMP*sin(OMEGA*t)` using `AMP=0.35` and `FREQ=1.15`.\n"
            + "- Restore `base.SetPosDt(vec(AMP*OMEGA*cos(OMEGA*t),0,0))` whenever the base position is updated; otherwise TSDA damping is inconsistent.\n"
            + "- Restore the stiff TSDA as `k=700,c=7,L0=0.75` and the isolated TSDA as `k=75,c=18,L0=0.75`.\n"
            + "- Use `ChVisualShapeSpring` coil visuals for both isolators and keep the foundations, structures, floor, and labels visible.\n"
            + "- Restore `--no-vis` diagnostics for base position/velocity, stiff drift, isolated drift, peak drift, spring lengths, and spring forces."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vibration_isolation"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch022"
    meta["manual_quality_v1_7"] = {
        "batch": "batch022_seismic_isolation",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count wording for constants and diagnostics",
            "nl2api sketches used placeholder body and commented-out spring setup instead of the real two-row seismic model",
            "records did not emphasize that base velocity must be updated for the TSDA damping force",
            "repair guidance needed to reject visual-only base animation without drift checks",
            "reasoning domain bucket was generic instead of vibration-isolation specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around sinusoidal base position and velocity, stiff versus isolated TSDA parameters, coil visuals, drift, peak drift, and spring-force diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "cleaned API graphs to include base velocity and explicit drift/force validation",
            "made the repair record require `SetPosDt`, drift diagnostics, and coil isolator visuals",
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
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "placeholder_body_mentions": blob.count("visible_box_from_graph") + blob.count("tsda_spring_damper_from_graph"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 3 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "# spring.Initialize",
                "visible_box_from_graph",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"') + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "setposdt_mentions": blob.count("SetPosDt") + blob.count("base velocity") + blob.count("v_base"),
        "drift_mentions": blob.count("drift"),
        "peak_drift_mentions": blob.count("peak_drift"),
        "spring_force_mentions": blob.count("spring_forces") + blob.count("spring forces"),
        "coil_mentions": blob.count("ChVisualShapeSpring") + blob.count("coil"),
        "stiff_isolated_mentions": blob.count("stiff") + blob.count("isolated"),
        "base_motion_mentions": blob.count("base motion") + blob.count("base input") + blob.count("x_base"),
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
        "commented_spring_setup_mentions": mix_summary["commented_spring_setup_mentions"] != 0,
        "placeholder_body_mentions": mix_summary["placeholder_body_mentions"] != 0,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "setposdt_mentions": mix_summary["setposdt_mentions"] < 12,
        "drift_mentions": mix_summary["drift_mentions"] < 40,
        "peak_drift_mentions": mix_summary["peak_drift_mentions"] < 10,
        "spring_force_mentions": mix_summary["spring_force_mentions"] < 10,
        "coil_mentions": mix_summary["coil_mentions"] < 16,
        "stiff_isolated_mentions": mix_summary["stiff_isolated_mentions"] < 60,
        "base_motion_mentions": mix_summary["base_motion_mentions"] < 14,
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
