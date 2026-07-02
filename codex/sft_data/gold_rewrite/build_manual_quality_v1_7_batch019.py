#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch018.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch018.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch019.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch019.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch019_coordinate_friction_limit_gears_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000019_0{index}_{suffix}"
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


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000019_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono object graph for coordinate-force sliders and a gear-ratio check. Write the user request it represents, preserving the three row equations, zero-coefficient coil visuals, motor speeds, and no-vis diagnostics."
        if precise
        else "I have this PyChrono object graph for a coordinate-slider demo with friction variants, limit stops, coil cues, and a gear-ratio check. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + match.group(1).strip() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise user request preserving `MASS=0.5`, `STIFFNESS=100`, `C=2*0.10*sqrt(K/M)`, `v0=10`, `LIMIT=0.95`, `STEP=0.0005`, and gear speeds `2*pi` and `-2*pi/3`."
            if strength == "precise"
            else "Write a natural request for a three-row coordinate-slider comparison with readable visuals and a headless force/gear-ratio report."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono usage sketch that builds the three sliders, row loads, zero-coefficient coil cues, stop blocks, gears, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples that collapsed the demo into one physical TSDA by restoring three explicit coordinate-force rows and the gear-ratio validation."
    else:
        action = "Return complete runnable code while preserving the explicit coordinate loads, visualization cues, and `--no-vis` force/gear diagnostics."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with fixed ground, three visible `ChBodyEasyBox` slider masses, and `ChLinkLockPrismatic` guides along x.",
        "Apply row physics through `ChLoadContainer` and `ChLoadBodyForce`; the TSDA links are zero-stiffness, zero-damping coil visuals only.",
        "Use `fx=-K*x-C*v+F_reg(v)` for the regularized-friction row, with tanh dynamic/static friction terms.",
        "Use `zdot=v-25*abs(v)*z` and `fx=-K*x-C*v-120*z+F_bristle(v)` for the bristle row.",
        "Use symmetric limit stops at `x=+/-0.95` with `LIMIT_STIFFNESS=800` and `LIMIT_DAMPING=80`, clamping explicit row forces to `+/-300`.",
        "Render rails, anchor markers, coil springs, stop blocks, gear cylinders, and spokes; every physical body has a visible shape.",
        "Drive the gear pair with `ChLinkMotorRotationSpeed`, check `ratio_error = w1 - GEAR_RATIO*w0`, and print `row_count`, `x`, `v`, `fx`, `bristle`, `gear_w`, and `ratio_error` in `--no-vis`.",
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
            "Write a PyChrono coordinate-force slider demo with three 0.5 kg x-prismatic box masses starting at `vx=10`, zero gravity, `K=100`, `C=2*0.10*sqrt(K/M)`, tanh regularized friction on the first row, bristle friction on the second row using `zdot=v-25*abs(v)*z` and `-120*z`, and symmetric `+/-0.95` limit stops on the third row with stop stiffness 800 and damping 80. Use `ChLoadBodyForce` for the row forces, show zero-coefficient TSDA coil cues, rails, anchors, stop blocks, two visible gear disks driven at `2*pi` and `-2*pi/3`, run with `dt=0.0005`, and make `--no-vis` print row_count, x, v, fx, bristle, gear_w, and ratio_error."
            if strength == "precise"
            else "Can you make a PyChrono demo where three x-guided slider masses compare regularized friction, bristle friction, and a limit stop? I also want visible coil cues and a small two-gear speed-ratio check, with a no-vis printout of row forces, bristle state, gear speeds, and ratio error."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```json\n"
            + graph
            + "\n```\n\nPyChrono API usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe important split is that `ChLoadBodyForce` carries the coordinate-force laws, while the `ChLinkTSDA` elements have zero coefficients and only draw coil cues."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the model as three explicit coordinate-force rows rather than a single physical spring. The coil TSDA links are visual guides, the x-forces are applied through `ChLoadBodyForce`, and the no-vis path reports both row physics and the motorized gear ratio check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A coordinate-slider demo got simplified into one physical TSDA spring, so the friction variants, bristle state, limit stops, and gear-ratio check disappeared. What exactly should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Restore three separate x-prismatic `ChBodyEasyBox` slider rows, not one shared spring-mass replacement.\n"
            + "- Restore `ChLoadContainer` and one `ChLoadBodyForce` per row; compute and set each x force every step.\n"
            + "- Row 1 should use `fx=-K*x-C*v+F_reg(v)` with the tanh regularized friction terms.\n"
            + "- Row 2 should integrate `z += dt*(v-25*abs(v)*z)` and use `fx=-K*x-C*v-120*z+F_bristle(v)`.\n"
            + "- Row 3 should use symmetric limit-stop forces outside `+/-0.95` with stiffness 800 and damping 80.\n"
            + "- Keep `ChLinkTSDA` plus `ChVisualShapeSpring` as zero-coefficient coil visualization only; do not let it replace the explicit row forces.\n"
            + "- Restore the two `ChLinkMotorRotationSpeed` gear disks at `2*pi` and `-2*pi/3` and verify `ratio_error=w1-GEAR_RATIO*w0`.\n"
            + "- In `--no-vis`, require `row_count`, x/v/fx triples, `bristle`, `gear_w`, and `ratio_error` so the repair proves all three rows and the gear check survived."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "coordinate_forces"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch019"
    meta["manual_quality_v1_7"] = {
        "batch": "batch019_coordinate_friction_limit_gears",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks described a generic physical TSDA spring relation instead of explicit coordinate-force rows",
            "think blocks contained placeholder plus-count wording for APIs, constants, and diagnostics",
            "nl2api sketches used a placeholder sphere and commented-out spring setup instead of real sliders, loads, and gears",
            "repair guidance needed to distinguish zero-coefficient coil visualization from the actual row force laws",
            "reasoning domain bucket was generic contact-like wording instead of coordinate-force specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around three prismatic rows, explicit force equations, bristle state, limit stops, zero-coefficient coil visuals, and gear-ratio diagnostics",
            "replaced nl2api placeholder sketches with a runnable PyChrono usage sketch derived from the validated demo code",
            "made the repair record reject one-spring simplifications and require row_count, force, bristle, and gear-ratio diagnostics",
            "preserved the two nl2code runnable Python code hashes",
            "corrected the reasoning domain bucket",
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
        "commented_spring_setup_mentions": blob.count("# spring.Initialize"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 2 more",
                "plus 5 more",
                "plus 6 more",
                "visible_sphere_from_graph",
                "# spring.Initialize",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
                "F = -k(x-L0) - c*v",
                "spring length/force diagnostics",
                "graph nodes should correspond",
                "implementation-only scaffolding",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"') + blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "regularized_mentions": blob.count("regularized") + blob.count("F_reg"),
        "bristle_mentions": blob.count("bristle") + blob.count("F_bristle") + blob.count("zdot"),
        "limit_stop_mentions": blob.count("limit stop") + blob.count("limit-stop") + blob.count("LIMIT"),
        "gear_ratio_mentions": blob.count("gear ratio") + blob.count("gear-ratio") + blob.count("GEAR_RATIO"),
        "ratio_error_mentions": blob.count("ratio_error"),
        "chload_mentions": blob.count("ChLoadBodyForce") + blob.count("ChLoadContainer"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic") + blob.count("prismatic"),
        "tsda_mentions": blob.count("ChLinkTSDA") + blob.count("TSDA"),
        "zero_coefficient_mentions": blob.count("zero-coefficient") + blob.count("zero coefficients") + blob.count("zero-stiffness"),
        "row_force_mentions": blob.count("row_force") + blob.count("row forces") + blob.count("row force"),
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
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "regularized_mentions": mix_summary["regularized_mentions"] < 20,
        "bristle_mentions": mix_summary["bristle_mentions"] < 25,
        "limit_stop_mentions": mix_summary["limit_stop_mentions"] < 20,
        "gear_ratio_mentions": mix_summary["gear_ratio_mentions"] < 12,
        "ratio_error_mentions": mix_summary["ratio_error_mentions"] < 10,
        "chload_mentions": mix_summary["chload_mentions"] < 10,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 12,
        "tsda_mentions": mix_summary["tsda_mentions"] < 12,
        "zero_coefficient_mentions": mix_summary["zero_coefficient_mentions"] < 10,
        "row_force_mentions": mix_summary["row_force_mentions"] < 8,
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
