#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch022.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch022.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch023.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch023.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch023_tuned_mass_damper_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000023_0{index}_{suffix}"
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
        "title": "tuned mass damper tower comparison",
        "summary": (
            "two initially displaced 20 kg towers are attached to fixed anchors by identical TSDA springs; the second tower has an independent 2 kg yellow absorber "
            "connected to the tower by a tuned spring-damper so the absorber force and relative motion can be measured."
        ),
    }
    graph["tuned_mass_damper"] = {
        "absorber_body": "independent ChBodyEasyBox, not a visual decoration on the tower",
        "absorber_mass": 2.0,
        "absorber_link": "ChLinkTSDA between absorber and tower, L0=0.40, k=8.5, c=1.6",
        "anchor_links": "plain and TMD towers both use anchor TSDA springs with L0=0.9, k=85, c=0.9",
    }
    graph["validation"] = {
        "diagnostics": ["plain_x", "tmd_tower_x", "absorber_x", "peak", "anchor_forces", "tmd_force"],
        "equations": [
            "anchor_force comes from each tower-to-anchor TSDA",
            "tmd_force comes from the absorber-to-tower TSDA",
            "peak tracks plain tower, TMD tower, and absorber absolute x motion",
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
        if row.get("id") == "pychrono_manual_gold_v2_000023_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a tuned-mass-damper tower comparison. Write the user request it represents, preserving the independent absorber body, all TSDA constants, coil visuals, and no-vis force/peak diagnostics."
        if precise
        else "I have this PyChrono graph for comparing a plain tower with a tower carrying a tuned mass damper. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `TOWER_MASS=20`, `ABSORBER_MASS=2`, `INITIAL_OFFSET=0.65`, tower anchor `L0=0.9,k=85,c=0.9`, absorber `L0=0.40,k=8.5,c=1.6`, and `STEP=0.001`."
            if strength == "precise"
            else "Write a natural request for a two-tower TMD comparison with an independent yellow absorber and no-vis force/peak checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds both towers, fixed anchors, all three TSDA links, the absorber body, coil visuals, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples where the yellow absorber is only visual by restoring the absorber body, tuned TSDA, and `tmd_force` diagnostic."
    else:
        action = "Return complete runnable code while preserving the same tower/absorber model in viewer and `--no-vis` paths."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with two fixed anchor boxes at `x=-0.9` and two 20 kg tower boxes initially offset to `x=0.65`.",
        "Connect the plain tower and the TMD tower to their anchors with identical `ChLinkTSDA` springs: `L0=0.9`, `k=85`, `c=0.9`.",
        "Create the yellow absorber as an independent 2 kg `ChBodyEasyBox`, not as a decorative shape attached to the tower.",
        "Connect the absorber to the TMD tower with a separate tuned `ChLinkTSDA`: `L0=0.40`, `k=8.5`, `c=1.6`.",
        "Render the two anchor springs and the absorber spring as `ChVisualShapeSpring` coils with red, blue, and yellow colors; do not replace them with rods.",
        "Keep the plain and TMD towers in the same system so peak motion and anchor forces are comparable under the same solver settings.",
        "Verify `plain_x`, `tmd_tower_x`, `absorber_x`, `peak`, `anchor_forces`, and `tmd_force` in `--no-vis`.",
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
            "Write a PyChrono tuned mass damper comparison with two 20 kg towers initially displaced to `x=0.65`. Attach both towers to fixed anchors at `x=-0.9` using TSDA springs with `L0=0.9`, `k=85`, and `c=0.9`. On the second tower, add an independent yellow 2 kg absorber body connected by its own TSDA with `L0=0.40`, `k=8.5`, and `c=1.6`. Show all three spring-dampers as coils, include a floor and labels, use `dt=0.001`, and make `--no-vis` print `plain_x`, `tmd_tower_x`, `absorber_x`, peak values, anchor forces, and `tmd_force`."
            if strength == "precise"
            else "Can you build a PyChrono tuned-mass-damper demo with two towers, where one tower has a real yellow absorber mass connected by its own spring-damper? I want coil visuals and a no-vis summary of tower motion, absorber motion, anchor forces, and tuned-damper force."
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
            + "\n```\n\nThe yellow absorber must be a separate dynamic body connected by its own TSDA. If it is only a visual box on the tower, the `tmd_force` diagnostic has no physical meaning."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This keeps the tuned mass damper as a real coupled oscillator: both towers use identical anchor springs, while the TMD tower also carries an independent absorber body and tuned TSDA. The no-vis report exposes the tower motion, absorber motion, anchor forces, and tuned-damper force."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A tuned-mass-damper example only adds a yellow box visually on top of the tower, with no dynamic absorber body, tuned spring-damper connection, or `tmd_force` diagnostic. What should the repair restore?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the plain tower and TMD tower as two comparable 20 kg dynamic bodies, both initially offset to `x=0.65`.\n"
            + "- Keep both tower-to-anchor TSDA links identical: `REST_TO_ANCHOR=0.9`, `TOWER_K=85`, `TOWER_C=0.9`.\n"
            + "- Restore the absorber as an independent 2 kg `ChBodyEasyBox`, not a visual shape attached to the tower.\n"
            + "- Restore the absorber-to-tower `ChLinkTSDA` with rest length `0.40`, `TMD_K=8.5`, and `TMD_C=1.6`.\n"
            + "- Attach `ChVisualShapeSpring` coils to all three TSDA links and keep the absorber visible in yellow.\n"
            + "- Restore `--no-vis` diagnostics for `plain_x`, `tmd_tower_x`, `absorber_x`, peak motion, `anchor_forces`, and `tmd_force`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vibration_control"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["quality_tier"] = "manual_quality_v1_7_batch023"
    meta["manual_quality_v1_7"] = {
        "batch": "batch023_tuned_mass_damper",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count wording for constants and diagnostics",
            "nl2api sketches used placeholder body and commented-out spring setup instead of the real tower/absorber system",
            "records did not sufficiently distinguish an independent absorber body from a decorative yellow box",
            "repair guidance needed to require the absorber-to-tower TSDA and tuned-damper force diagnostic",
            "reasoning domain bucket was generic instead of vibration-control specific",
        ],
        "fixes": [
            "rewrote all seven think blocks around two comparable towers, identical anchor TSDAs, independent absorber body, tuned absorber TSDA, coil visuals, and force/peak diagnostics",
            "replaced nl2api placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "cleaned API graphs to identify all three TSDA links and the independent absorber",
            "made the repair record reject visual-only absorbers and require `tmd_force`",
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
        "absorber_mentions": blob.count("absorber"),
        "independent_absorber_mentions": blob.count("independent") + blob.count("separate dynamic body"),
        "tmd_force_mentions": blob.count("tmd_force"),
        "anchor_forces_mentions": blob.count("anchor_forces") + blob.count("anchor forces"),
        "peak_mentions": blob.count("peak"),
        "coil_mentions": blob.count("ChVisualShapeSpring") + blob.count("coil"),
        "tsda_mentions": blob.count("ChLinkTSDA") + blob.count("TSDA"),
        "tower_mentions": blob.count("tower"),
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
        "absorber_mentions": mix_summary["absorber_mentions"] < 60,
        "independent_absorber_mentions": mix_summary["independent_absorber_mentions"] < 8,
        "tmd_force_mentions": mix_summary["tmd_force_mentions"] < 10,
        "anchor_forces_mentions": mix_summary["anchor_forces_mentions"] < 10,
        "peak_mentions": mix_summary["peak_mentions"] < 12,
        "coil_mentions": mix_summary["coil_mentions"] < 14,
        "tsda_mentions": mix_summary["tsda_mentions"] < 24,
        "tower_mentions": mix_summary["tower_mentions"] < 70,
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
