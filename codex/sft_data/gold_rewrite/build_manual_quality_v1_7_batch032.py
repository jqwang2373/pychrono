#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch031.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch031.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch032.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch032.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch032_double_revolute_pendulum_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000032_0{index}_{suffix}"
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


def clean_graph() -> str:
    graph = {
        "mechanism": {
            "title": "two-link double revolute pendulum",
            "summary": (
                "two horizontal rigid ChBody rods fall under gravity; the red upper rod is pinned to fixed ground "
                "at (0,0,1), and the blue lower rod is pinned to the red rod tip at (2,0,1)."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0, -9.81, 0],
        },
        "constants": {
            "GRAVITY": [0, -9.81, 0],
            "GROUND_PIVOT": [0.0, 0.0, 1.0],
            "LOWER_INITIAL_COM": [3.0, 0.0, 1.0],
            "MASS_EACH": 1.0,
            "ROD_LENGTH": 2.0,
            "ROD_RADIUS": 0.2,
            "SECOND_JOINT_START": [2.0, 0.0, 1.0],
            "STEP": 0.001,
            "UPPER_INITIAL_COM": [1.0, 0.0, 1.0],
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_double_pendulum_support",
                "fixed": True,
                "collision": False,
                "visual": "gray bearing cylinder at the ground pivot",
            },
            {
                "api": "ChBody",
                "name": "red_upper_pendulum_rod",
                "mass": 1.0,
                "inertia_xx": [0.2, 1.0, 1.0],
                "initial_position": [1.0, 0.0, 1.0],
                "collision": False,
                "visual": "red ChVisualShapeCylinder length 2 aligned with local X",
                "local_root": [-1.0, 0.0, 0.0],
                "local_tip": [1.0, 0.0, 0.0],
            },
            {
                "api": "ChBody",
                "name": "blue_lower_pendulum_rod",
                "mass": 1.0,
                "inertia_xx": [0.2, 1.0, 1.0],
                "initial_position": [3.0, 0.0, 1.0],
                "collision": False,
                "visual": "blue ChVisualShapeCylinder length 2 aligned with local X",
                "local_root": [-1.0, 0.0, 0.0],
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "ground_to_upper_revolute",
                "between": ["fixed_double_pendulum_support", "red_upper_pendulum_rod"],
                "frame": "ChFramed(GROUND_PIVOT, QUNIT)",
                "check": "upper.local(-ROD_LENGTH/2,0,0) stays at GROUND_PIVOT",
            },
            {
                "api": "ChLinkLockRevolute",
                "name": "upper_to_lower_revolute",
                "between": ["red_upper_pendulum_rod", "blue_lower_pendulum_rod"],
                "frame": "ChFramed(SECOND_JOINT_START, QUNIT)",
                "check": "upper.local(+ROD_LENGTH/2,0,0) stays coincident with lower.local(-ROD_LENGTH/2,0,0)",
            },
        ],
        "visualization": {
            "required": "show the gray bearing, red upper rod, blue lower rod, and both joint frames",
            "camera": "front/oblique view of the xy swing plane with both full rods visible",
            "helpers": ["drawAllLinkframes", "labels for ground and inter-rod joints"],
        },
        "validation": {
            "diagnostics": [
                "angle1",
                "angle2",
                "upper_pos",
                "lower_pos",
                "omega",
                "joint_errors",
                "max_joint_errors",
                "min_lower_y",
                "energy_proxy",
                "energy_drift",
            ],
            "equations": [
                "ground_error=norm(upper.TransformPointLocalToParent((-L/2,0,0))-GROUND_PIVOT)",
                "inter_error=norm(upper.TransformPointLocalToParent((+L/2,0,0))-lower.TransformPointLocalToParent((-L/2,0,0)))",
                "energy_proxy=sum(0.5*MASS*|COM_velocity|^2+MASS*9.81*COM.y)",
            ],
        },
        "simulation": {
            "step": 0.001,
            "short_validation_duration": 0.2,
            "interfaces": ["--no-vis", "--duration", "--step"],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    if not (JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])):
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph()


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000032_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a two-link rigid double pendulum. Write the user request it represents, preserving both pivots, rod visuals, and joint endpoint diagnostics."
        if precise
        else "I have this PyChrono graph for a two-link rigid double pendulum. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving gravity `(0,-9.81,0)`, two 1 kg rods, COMs `(1,0,1)` and `(3,0,1)`, pivots `(0,0,1)` and `(2,0,1)`, length 2 visuals, `dt=0.001`, and endpoint diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible double pendulum whose two hinge endpoint errors are checked headlessly."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds both rods, both revolute joints, body-attached visuals, and no-vis joint-error diagnostics."
    elif family == "repair":
        action = "Repair weak examples by restoring the upper-to-lower revolute and checking both transformed endpoint pairs."
    else:
        action = "Return complete runnable code while preserving the same two-link pendulum in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with gravity `(0,-9.81,0)` so both rods move by dynamics.",
        "Create a fixed support with a bearing at `GROUND_PIVOT=(0,0,1)`.",
        "Create red upper and blue lower 1 kg `ChBody` rods at COMs `(1,0,1)` and `(3,0,1)`, each with length 2 cylinder visuals attached to the body.",
        "Initialize a `ChLinkLockRevolute` from ground to upper at `GROUND_PIVOT`.",
        "Initialize a second `ChLinkLockRevolute` from upper to lower at `SECOND_JOINT_START=(2,0,1)`.",
        "Use transformed local endpoints: upper root for the ground joint, and upper tip against lower root for the inter-rod joint.",
        "In `--no-vis`, print `angle1`, `angle2`, `upper_pos`, `lower_pos`, `omega`, `joint_errors`, `max_joint_errors`, `min_lower_y`, `energy_proxy`, and `energy_drift`.",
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
            "Write a PyChrono double-pendulum demo with gravity `(0,-9.81,0)`, two 1 kg rigid rod bodies of visual length 2, upper COM `(1,0,1)`, lower COM `(3,0,1)`, a ground-to-upper `ChLinkLockRevolute` at `(0,0,1)`, and an upper-to-lower `ChLinkLockRevolute` at `(2,0,1)`. Use red and blue body-attached cylinder visuals, `dt=0.001`, and make `--no-vis` report `angle1`, `angle2`, `upper_pos`, `lower_pos`, `omega`, `joint_errors`, `max_joint_errors`, `min_lower_y`, `energy_proxy`, and `energy_drift`."
            if strength == "precise"
            else "Can you make a PyChrono double pendulum with two visible rigid rods and real revolute joints? I need a headless check that proves both the ground pivot and the joint between the rods stay closed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_text_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe important validation is the pair of endpoint checks: upper root to the ground pivot, and upper tip to lower root. A lower rod placed at the right initial COM is not enough unless the second revolute link keeps those endpoints coincident."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The two printed `joint_errors` are the core no-vis proof: one tests the ground hinge and one tests the hinge between rods by comparing transformed body-local endpoints. This catches detached or free lower-link implementations."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A double-pendulum script shows two rods, but the lower rod is only placed near the upper rod and is not actually constrained by a second hinge. What should I repair and verify?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep two dynamic `ChBody` rods with red and blue cylinder visuals attached to the physical bodies.\n"
            + "- Add the ground-to-upper `ChLinkLockRevolute` at `(0,0,1)` and the upper-to-lower `ChLinkLockRevolute` at `(2,0,1)`.\n"
            + "- Compute `ground_error` from `upper.TransformPointLocalToParent((-ROD_LENGTH/2,0,0))` to `GROUND_PIVOT`.\n"
            + "- Compute `inter_error` from `upper.TransformPointLocalToParent((ROD_LENGTH/2,0,0))` to `lower.TransformPointLocalToParent((-ROD_LENGTH/2,0,0))`.\n"
            + "- Add `--no-vis` output for `angle1`, `angle2`, positions, angular speeds, `joint_errors`, `max_joint_errors`, and `energy_drift`.\n"
            + "- Reject the repair if the lower rod is detached, manually driven, or only visually aligned with the upper rod."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "multi_link_pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/double_pendulum/double-pendulum.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch032"
    meta["manual_quality_v1_7"] = {
        "batch": "batch032_double_revolute_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained count-residue and generic endpoint wording",
            "NL2API records used placeholder graph code instead of a runnable two-link pendulum setup",
            "records did not sufficiently distinguish a real second revolute joint from an initially aligned lower rod",
            "repair guidance needed two endpoint-error formulas, not only COM or angle diagnostics",
            "source path and reasoning bucket needed to match the local double-pendulum demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around two `ChBody` rods, two `ChLinkLockRevolute` joints, body-attached visuals, transformed endpoints, and no-vis joint errors",
            "cleaned NL2API graphs to identify both bodies, both joint frames, local endpoint pairs, visualization, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject detached, manually driven, or visual-only lower-link setups",
            "preserved the two NL2Code runnable Python code hashes",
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 2 more",
                "plus 1 more",
                "plus 3 more",
                "plus 4 more",
                "plus 5 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "endpoint trajectory",
                "length error",
                "physical bodies and springs",
                "bobs",
                "generic animation",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference") + blob.count("revolute_joint_from_graph"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/double_pendulum/double_pendulum.py")
        + blob.count("mbs/double_pendulum/double_pendulum.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "revolute_mentions": blob.count("ChLinkLockRevolute") + blob.count("revolute"),
        "body_mentions": blob.count("ChBody"),
        "cylinder_mentions": blob.count("ChVisualShapeCylinder") + blob.count("cylinder"),
        "joint_errors_mentions": blob.count("joint_errors"),
        "max_joint_errors_mentions": blob.count("max_joint_errors"),
        "ground_error_mentions": blob.count("ground_error"),
        "inter_error_mentions": blob.count("inter_error"),
        "transform_mentions": blob.count("TransformPointLocalToParent"),
        "local_endpoint_mentions": blob.count("upper root") + blob.count("upper tip") + blob.count("lower root") + blob.count("local endpoints"),
        "energy_mentions": blob.count("energy_proxy") + blob.count("energy_drift"),
        "min_lower_y_mentions": blob.count("min_lower_y"),
        "detached_mentions": blob.count("detached") + blob.count("free lower-link"),
        "manual_mentions": blob.count("manually driven") + blob.count("manual"),
        "source_path_mentions": blob.count("mbs/double_pendulum/double-pendulum.py"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "placeholder_sketch_mentions": mix_summary["placeholder_sketch_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "revolute_mentions": mix_summary["revolute_mentions"] < 65,
        "body_mentions": mix_summary["body_mentions"] < 35,
        "cylinder_mentions": mix_summary["cylinder_mentions"] < 24,
        "joint_errors_mentions": mix_summary["joint_errors_mentions"] < 35,
        "max_joint_errors_mentions": mix_summary["max_joint_errors_mentions"] < 18,
        "ground_error_mentions": mix_summary["ground_error_mentions"] < 12,
        "inter_error_mentions": mix_summary["inter_error_mentions"] < 12,
        "transform_mentions": mix_summary["transform_mentions"] < 8,
        "local_endpoint_mentions": mix_summary["local_endpoint_mentions"] < 12,
        "energy_mentions": mix_summary["energy_mentions"] < 22,
        "min_lower_y_mentions": mix_summary["min_lower_y_mentions"] < 16,
        "detached_mentions": mix_summary["detached_mentions"] < 6,
        "manual_mentions": mix_summary["manual_mentions"] < 3,
        "source_path_mentions": mix_summary["source_path_mentions"] < 7,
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
