#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch030.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch030.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch031.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch031.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch031_single_revolute_pendulum_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000031_0{index}_{suffix}"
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
            "title": "single rigid-body revolute pendulum",
            "summary": (
                "a red cylindrical ChBody rod starts horizontal with its center of mass at (1,0,1), "
                "is pinned to fixed ground by a ChLinkLockRevolute at (0,0,1), and falls under gravity."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0, -9.81, 0],
        },
        "constants": {
            "GRAVITY": [0, -9.81, 0],
            "INITIAL_COM": [1.0, 0.0, 1.0],
            "MASS": 1.0,
            "PIVOT": [0.0, 0.0, 1.0],
            "ROD_LENGTH": 2.0,
            "ROD_RADIUS": 0.2,
            "STEP": 0.001,
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_single_pendulum_support",
                "fixed": True,
                "collision": False,
                "visual": "gray bearing cylinder centered at the pivot point",
            },
            {
                "api": "ChBody",
                "name": "red_single_pendulum_rod",
                "mass": 1.0,
                "inertia_xx": [0.2, 1.0, 1.0],
                "initial_position": [1.0, 0.0, 1.0],
                "collision": False,
                "visual": "red ChVisualShapeCylinder length 2 aligned with local X by QuatFromAngleY(pi/2)",
                "hinge_local_point": [-1.0, 0.0, 0.0],
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "ground_pivot_revolute",
                "between": ["fixed_single_pendulum_support", "red_single_pendulum_rod"],
                "frame": "ChFramed(PIVOT, QUNIT)",
                "role": "keeps the rod's local (-ROD_LENGTH/2,0,0) endpoint fixed at the pivot while allowing rotation about Z",
            },
        ],
        "visualization": {
            "required": "show the gray bearing and the red physical rod body; the rod visual must be attached to the ChBody",
            "camera": "front/oblique view of the xy swing plane with the pivot and full rod visible",
            "helpers": ["drawAllLinkframes", "optional pivot label"],
        },
        "validation": {
            "diagnostics": [
                "angle",
                "omega_z",
                "pos",
                "vel",
                "pivot_error",
                "max_pivot_error",
                "y_range",
                "energy_proxy",
                "energy_drift",
            ],
            "equations": [
                "angle=atan2(-(COM.y-PIVOT.y), COM.x-PIVOT.x)",
                "pivot_error=norm(TransformPointLocalToParent((-ROD_LENGTH/2,0,0))-PIVOT)",
                "energy_proxy=0.5*MASS*|COM_velocity|^2+MASS*9.81*COM.y",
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
        if row.get("id") == "pychrono_manual_gold_v2_000031_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a single rigid-body revolute pendulum. Write the user request it represents, preserving the pivot, rod geometry, visualization, and pivot-error diagnostics."
        if precise
        else "I have this PyChrono graph for a visible rigid-body pendulum pinned to ground. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving gravity `(0,-9.81,0)`, mass 1 kg, COM `(1,0,1)`, pivot `(0,0,1)`, rod length 2, `ChLinkLockRevolute`, red cylinder visual, `dt=0.001`, and pivot-error diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible rigid-body pendulum with a headless check proving the pivot endpoint remains fixed."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the support, rod body, revolute pivot, body-attached visualization, and no-vis pivot diagnostics."
    elif family == "repair":
        action = "Repair weak examples by restoring the real revolute link, attaching the cylinder visual to the physical body, and checking the transformed local hinge point."
    else:
        action = "Return complete runnable code while preserving the same rigid-body pendulum in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with gravity `(0,-9.81,0)` so the rod falls by dynamics.",
        "Create a fixed support body and attach a gray bearing cylinder at `PIVOT=(0,0,1)`.",
        "Create a dynamic 1 kg `ChBody` with inertia `(0.2,1,1)` and initial COM `(1,0,1)`.",
        "Attach a red `ChVisualShapeCylinder` of length 2 to the pendulum body, rotated with `QuatFromAngleY(pi/2)` so it lies along local X.",
        "Initialize `ChLinkLockRevolute` between ground and pendulum at `ChFramed(PIVOT,QUNIT)`.",
        "Treat the local rod root `(-ROD_LENGTH/2,0,0)` as the hinge endpoint that should remain at the pivot.",
        "In `--no-vis`, print `angle`, `omega_z`, `pos`, `vel`, `pivot_error`, `max_pivot_error`, `y_range`, `energy_proxy`, and `energy_drift`.",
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
            "Write a PyChrono single-pendulum demo with gravity `(0,-9.81,0)`, a fixed support at pivot `(0,0,1)`, and a 1 kg rigid rod body whose center of mass starts at `(1,0,1)`. Give the rod inertia `(0.2,1,1)`, attach a red cylinder visual of length 2 to the same `ChBody`, connect it to ground with `ChLinkLockRevolute` at `ChFramed(PIVOT,QUNIT)`, use `dt=0.001`, and make `--no-vis` report `angle`, `omega_z`, `pos`, `vel`, `pivot_error`, `max_pivot_error`, `y_range`, `energy_proxy`, and `energy_drift`."
            if strength == "precise"
            else "Can you make a simple PyChrono rigid-body pendulum with a visible red rod pinned to a fixed support? I need the viewer to show the actual body and a headless check that the rod endpoint stays on the pivot."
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
            + "\n```\n\nThe important check is endpoint based: transform the pendulum body's local `(-ROD_LENGTH/2,0,0)` point into world space and compare it with `PIVOT`. A COM-only trace can look plausible even when the hinge is wrong."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The body-attached red cylinder is the simulated pendulum body, and `pivot_error` checks the actual constrained endpoint by transforming the local rod root to world coordinates. That is stronger than only reporting the center-of-mass trajectory."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A single-pendulum script shows a red rod moving, but I cannot tell whether it is a real body pinned by a revolute joint or just a plausible animation. What should I repair and verify?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep a real `ChLinkLockRevolute` between the fixed support and the pendulum body at `PIVOT=(0,0,1)`.\n"
            + "- Attach the red `ChVisualShapeCylinder` to the physical `ChBody`; do not draw a detached rod that is separate from the simulated body.\n"
            + "- Compute `rod_root = pendulum.TransformPointLocalToParent((-ROD_LENGTH/2,0,0))` and compare it with `PIVOT`.\n"
            + "- Add `--no-vis` diagnostics for `angle`, `omega_z`, `pos`, `vel`, `pivot_error`, `max_pivot_error`, `y_range`, and `energy_drift`.\n"
            + "- Reject the repair if `max_pivot_error` is large, if the rod visual is detached from the body, or if the pendulum motion is hand-keyed instead of produced by Chrono dynamics."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "pendulum_revolute"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/single_pendulum/SinglePendulum.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch031"
    meta["manual_quality_v1_7"] = {
        "batch": "batch031_single_revolute_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained count-residue and generic endpoint wording",
            "NL2API records used placeholder graph code instead of a runnable single-pendulum setup",
            "records did not emphasize that the cylinder visual must be attached to the simulated body",
            "repair guidance needed endpoint-based pivot validation instead of only COM diagnostics",
            "source path and reasoning bucket needed to match the local single-pendulum demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChSystemNSC`, `ChBody`, red rod visualization, `ChLinkLockRevolute`, pivot location, and no-vis pivot diagnostics",
            "cleaned NL2API graphs to identify the support, pendulum body, local hinge point, revolute frame, visualization, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject detached visuals and hand-keyed motion",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/single_pendulum/single_pendulum.py")
        + blob.count("mbs/single_pendulum/single_pendulum.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "revolute_mentions": blob.count("ChLinkLockRevolute") + blob.count("revolute"),
        "body_mentions": blob.count("ChBody"),
        "cylinder_mentions": blob.count("ChVisualShapeCylinder") + blob.count("red cylinder"),
        "pivot_error_mentions": blob.count("pivot_error"),
        "max_pivot_error_mentions": blob.count("max_pivot_error"),
        "transform_mentions": blob.count("TransformPointLocalToParent"),
        "local_hinge_mentions": blob.count("ROD_LENGTH/2") + blob.count("local rod root") + blob.count("hinge endpoint"),
        "energy_mentions": blob.count("energy_proxy") + blob.count("energy_drift"),
        "y_range_mentions": blob.count("y_range"),
        "detached_visual_mentions": blob.count("detached") + blob.count("separate from the simulated body"),
        "hand_keyed_mentions": blob.count("hand-keyed") + blob.count("manual animation"),
        "source_path_mentions": blob.count("mbs/single_pendulum/SinglePendulum.py"),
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
        "revolute_mentions": mix_summary["revolute_mentions"] < 45,
        "body_mentions": mix_summary["body_mentions"] < 25,
        "cylinder_mentions": mix_summary["cylinder_mentions"] < 22,
        "pivot_error_mentions": mix_summary["pivot_error_mentions"] < 35,
        "max_pivot_error_mentions": mix_summary["max_pivot_error_mentions"] < 18,
        "transform_mentions": mix_summary["transform_mentions"] < 6,
        "local_hinge_mentions": mix_summary["local_hinge_mentions"] < 10,
        "energy_mentions": mix_summary["energy_mentions"] < 22,
        "y_range_mentions": mix_summary["y_range_mentions"] < 16,
        "detached_visual_mentions": mix_summary["detached_visual_mentions"] < 6,
        "hand_keyed_mentions": mix_summary["hand_keyed_mentions"] < 3,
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
