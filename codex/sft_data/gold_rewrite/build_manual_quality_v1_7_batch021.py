#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch020.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch020.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch021.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch021.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch021_tsda_builtin_vs_functor_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000021_0{index}_{suffix}"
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
        "title": "paired TSDA built-in versus ForceFunctor equivalence check",
        "summary": (
            "two side-by-side zero-gravity bodies hang from fixed anchor markers; the left TSDA uses built-in linear coefficients and the right TSDA uses a custom "
            "ForceFunctor implementing the same force law, so force_delta should remain near zero."
        ),
    }
    graph["links"][0]["force_law"] = "built-in ChLinkTSDA: SetRestLength(L0), SetSpringCoefficient(k), SetDampingCoefficient(c)"
    graph["links"][1]["force_law"] = "ForceFunctor.evaluate(time, rest_length, length, velocity, link) returns -k*(length-L0)-c*velocity"
    graph["validation"] = {
        "diagnostics": ["lengths", "velocities", "forces", "force_delta", "body_y", "body_vy"],
        "equation": "force_builtin - force_functor should be approximately zero when both use F=-k*(length-L0)-c*velocity",
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000021_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph comparing a built-in TSDA with an equivalent ForceFunctor TSDA. Write the user request it represents, preserving the constants, coil visuals, and force_delta verification."
        if precise
        else "I have this PyChrono graph for comparing a normal TSDA spring-damper with a custom ForceFunctor implementation. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `MASS=1`, `REST_LENGTH=1.5`, `SPRING_COEF=50`, `DAMPING_COEF=1`, anchor x positions `-1/+1`, initial body y `-3`, and `STEP=0.001`."
            if strength == "precise"
            else "Write a natural request for a side-by-side TSDA equivalence demo with readable coils and no-vis force matching."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds both bodies, both TSDA links, the custom ForceFunctor, coil visuals, and the force_delta diagnostic."
    elif family == "repair":
        action = "Repair examples where the ForceFunctor law or coil visualization diverged from the built-in TSDA comparison."
    else:
        action = "Return complete runnable code while preserving both equivalent TSDA implementations and the same viewer/no-vis model."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with one fixed ground body carrying black anchor-sphere visuals at `x=-1` and `x=+1`.",
        "Create two visible `ChBody` box masses at `(-1,-3,0)` and `(1,-3,0)`, both with `MASS=1` and collision disabled.",
        "Attach the left body with a `ChLinkTSDA` using `SetRestLength(1.5)`, `SetSpringCoefficient(50)`, and `SetDampingCoefficient(1)`.",
        "Attach the right body with another `ChLinkTSDA` using `RegisterForceFunctor(LinearTsdaFunctor)` where `F=-k*(length-L0)-c*velocity`.",
        "Render both springs as `ChVisualShapeSpring` coils, red for built-in coefficients and blue for the custom ForceFunctor; do not draw either spring as a rod.",
        "Step both links in the same system so any mismatch is due to the force implementation, not different solver setup or body state.",
        "Verify `lengths`, `velocities`, `forces`, `force_delta`, body y positions, and body y velocities in `--no-vis` with `--duration` and `--step` controls.",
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
            "Write a PyChrono comparison with two zero-gravity TSDA systems in one scene: fixed anchor markers at x=-1 and x=+1, two 1 kg box bodies initially at y=-3, rest length 1.5, stiffness 50, damping 1, and time step 0.001. The left spring should use the built-in `ChLinkTSDA` coefficients, the right spring should register a `ForceFunctor` implementing `F=-k*(length-L0)-c*velocity`, both should be shown with coil `ChVisualShapeSpring` visuals, and `--no-vis` should print lengths, velocities, forces, `force_delta`, body y, and body vy."
            if strength == "precise"
            else "Can you make a PyChrono demo that compares a built-in linear TSDA spring-damper against the same law implemented with a custom ForceFunctor? I want the two springs shown as coils and a no-vis check that prints the two forces and their difference."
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
            + "\n```\n\nThe comparison only has training value if both links use the same `F=-k*(length-L0)-c*velocity` law and both are visualized with coil springs, so `force_delta` should be near zero."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the two implementations in the same Chrono system with the same mass, anchors, rest length, stiffness, damping, and starting pose. The no-vis report compares the measured link forces directly, while the viewer shows distinct red and blue coil springs for the built-in and functor paths."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A TSDA comparison record claims the ForceFunctor matches the built-in spring, but one link uses a different formula and one spring is drawn as a straight connector. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep two side-by-side bodies in the same zero-gravity `ChSystemNSC`, with anchors at `x=-1` and `x=+1` and initial body positions at `y=-3`.\n"
            + "- Keep the built-in TSDA using `REST_LENGTH=1.5`, `SPRING_COEF=50`, and `DAMPING_COEF=1`.\n"
            + "- Make the custom `ForceFunctor.evaluate` return exactly `-SPRING_COEF*(length-rest_length)-DAMPING_COEF*velocity`.\n"
            + "- Do not use a different sign convention, a missing damping term, or a hard-coded rest length in only one implementation.\n"
            + "- Attach `ChVisualShapeSpring` coils to both links, with distinct colors; replace any straight rod or segment connector used as a spring visual.\n"
            + "- Preserve `--no-vis` diagnostics for lengths, velocities, forces, `force_delta`, body y, and body vy; reject repairs that cannot show the force difference."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch021"
    meta["manual_quality_v1_7"] = {
        "batch": "batch021_tsda_builtin_vs_functor",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count diagnostic wording",
            "nl2api sketches used generic body and commented-out spring setup instead of the real two-link comparison",
            "graph wording did not make the built-in coefficient path versus ForceFunctor path explicit enough",
            "repair guidance needed to reject formula/sign mismatches and rod-like spring visuals",
            "reasoning domain bucket was generic instead of spring-damper specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around the two anchored bodies, built-in TSDA, custom ForceFunctor, identical linear force law, coil visuals, and force_delta diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "cleaned API graphs to describe both TSDA implementations and the expected near-zero force difference",
            "made the repair record require the exact ForceFunctor law and coil visuals on both links",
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
        "placeholder_body_mentions": blob.count("body_from_graph") + blob.count("tsda_spring_damper_from_graph"),
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "# spring.Initialize",
                "body_from_graph",
                "tsda_spring_damper_from_graph",
                "PARAMETERS.get(\"k\"",
            ]
        ),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"') + blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "force_functor_mentions": blob.count("ForceFunctor") + blob.count("RegisterForceFunctor"),
        "built_in_mentions": blob.count("built-in") + blob.count("built_in"),
        "force_delta_mentions": blob.count("force_delta"),
        "coil_mentions": blob.count("ChVisualShapeSpring") + blob.count("coil"),
        "law_mentions": blob.count("F=-k*(length-L0)-c*velocity") + blob.count("length-rest_length"),
        "diagnostic_mentions": blob.count("lengths") + blob.count("velocities") + blob.count("forces") + blob.count("body vy") + blob.count("body_vy"),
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
        "force_functor_mentions": mix_summary["force_functor_mentions"] < 24,
        "built_in_mentions": mix_summary["built_in_mentions"] < 22,
        "force_delta_mentions": mix_summary["force_delta_mentions"] < 10,
        "coil_mentions": mix_summary["coil_mentions"] < 16,
        "law_mentions": mix_summary["law_mentions"] < 8,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 30,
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
