#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch029.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch029.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch030.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch030.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch030_revolute_limits_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000030_0{index}_{suffix}"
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
            "title": "revolute pendulum with Rz angle limits",
            "summary": (
                "a 1 kg pendulum is attached to ground by ChLinkLockRevolute, and the joint's Rz limit is active "
                "from 0 to 0.75*pi so gravity can swing the pendulum only inside the stop range."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0, -9.81, 0],
        },
        "constants": {
            "GRAVITY": [0, -9.81, 0],
            "MAX_ANGLE": "0.75*pi",
            "MIN_ANGLE": 0.0,
            "PENDULUM_LENGTH": 1.5,
            "STEP": 0.001,
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_revolute_limit_support",
                "fixed": True,
                "collision": False,
                "visual": "dark bearing cylinder at the origin",
            },
            {
                "api": "ChBody",
                "name": "limited_red_pendulum",
                "mass": 1.0,
                "inertia_xx": [0.2, 1.0, 1.0],
                "initial_position": [1.5, 0.0, 0.0],
                "collision": False,
                "visual": "red cylinder body centered at x=1.5 and rotated so its long axis is along X",
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "revolute_joint_with_rz_limits",
                "between": ["fixed_revolute_limit_support", "limited_red_pendulum"],
                "frame": "ChFramed(VNULL, QUNIT)",
                "limit_api": {
                    "api": "ChLinkLimit",
                    "path": "revolute.LimitRz()",
                    "active": True,
                    "min": 0.0,
                    "max": "0.75*pi",
                },
                "note": "use ChLinkLockRevolute because the Rz limit API is not available on ChLinkRevolute",
            },
        ],
        "visualization": {
            "required": "show the bearing, red pendulum body, and two stop rays for the min and max angles",
            "camera": "oblique front view of the xy motion plane and stop sector",
            "warning": "the stop rays are visual reference cues only; the physical stops come from LimitRz",
        },
        "validation": {
            "diagnostics": ["angle", "omega_z", "limits", "margins", "range_seen", "pos", "limit_violation"],
            "equations": [
                "angle=atan2(-pendulum.y, pendulum.x)",
                "low_margin=angle-MIN_ANGLE",
                "high_margin=MAX_ANGLE-angle",
                "limit_violation=max(0, MIN_ANGLE-min_seen, max_seen-MAX_ANGLE)",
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
        if row.get("id") == "pychrono_manual_gold_v2_000030_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a revolute pendulum with active Rz limits. Write the user request it represents, preserving the limit values, stop-ray visualization, and no-vis margin diagnostics."
        if precise
        else "I have this PyChrono graph for a gravity pendulum stopped by revolute joint limits. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving gravity `(0,-9.81,0)`, a 1 kg pendulum at x=1.5, `ChLinkLockRevolute`, active `LimitRz`, min 0, max `0.75*pi`, stop rays, `dt=0.001`, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible gravity pendulum whose real hinge limit prevents motion past the stop rays."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the support, pendulum body, locked revolute joint limits, stop-ray visualization, and no-vis limit checks."
    elif family == "repair":
        action = "Repair visual-only stop examples by restoring active `LimitRz` settings on `ChLinkLockRevolute` and by verifying the observed angle range."
    else:
        action = "Return complete runnable code while preserving the same limited-hinge model in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with gravity `(0,-9.81,0)` so the pendulum motion is driven by dynamics, not manual animation.",
        "Create a fixed ground/support body with a visible bearing cylinder at the origin.",
        "Create a 1 kg dynamic pendulum body at `(1.5,0,0)` with inertia `(0.2,1,1)` and a red cylinder visual aligned along X.",
        "Use `ChLinkLockRevolute` at `ChFramed(VNULL,QUNIT)`; the Rz limit API belongs to this lock-style revolute joint.",
        "Activate `revolute.LimitRz()` and set `min=0` and `max=0.75*pi`; the drawn rays are references, not constraints.",
        "Draw two stop rays at the min and max angles so the viewer shows the permitted sector and the red pendulum's motion against it.",
        "In `--no-vis`, compute `angle=atan2(-y,x)`, margins to both limits, observed `range_seen`, `omega_z`, `pos`, and `limit_violation`.",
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
            "Write a PyChrono revolute-limit pendulum demo with gravity `(0,-9.81,0)`. Use a fixed support at the origin, a 1 kg red pendulum body centered initially at `(1.5,0,0)`, and connect them with `ChLinkLockRevolute` at `ChFramed(VNULL,QUNIT)`. Activate `LimitRz`, set the lower angle to `0` and the upper angle to `0.75*pi`, draw stop rays at both limits, use `dt=0.001`, and make `--no-vis` print `angle`, `omega_z`, `limits`, limit margins, observed `range_seen`, `pos`, and `limit_violation`."
            if strength == "precise"
            else "Can you make a PyChrono pendulum that swings under gravity but is stopped by real revolute-joint angle limits? I want the stop rays visible in the viewer and a headless check showing the angle range and any limit violation."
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
            + "\n```\n\nThe key modeling choice is `ChLinkLockRevolute`: the stop rays only make the limits visible, while `LimitRz().SetActive(True)` with min and max values supplies the actual constraint behavior."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The no-vis path tracks the minimum and maximum inferred pendulum angle over the run. If the hinge is accidentally unlimited or the rays are treated as visual-only stops, `limit_violation` exposes that immediately."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A revolute-limit pendulum demo draws two stop rays, but the pendulum still swings through them because the hinge is unlimited. What should I repair in the PyChrono model?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use `ChLinkLockRevolute` for the hinge; do not switch to `ChLinkRevolute` when the model needs the built-in Rz limit API.\n"
            + "- Before or during setup, call `revolute.LimitRz().SetActive(True)`, `SetMin(0.0)`, and `SetMax(0.75*math.pi)` on the same hinge that connects the pendulum to ground.\n"
            + "- Keep the bearing cylinder, red pendulum body, and two stop rays, but treat the rays as visualization only.\n"
            + "- Add a `--no-vis` diagnostic that computes `angle=atan2(-y,x)`, margins to both limits, `range_seen`, `omega_z`, `pos`, and `limit_violation`.\n"
            + "- Reject the repair if the observed range crosses below 0 or above `0.75*pi`, or if the demo relies on clamping position by hand instead of the Chrono joint limit."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "joint_limits"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/rev_limits.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch030"
    meta["manual_quality_v1_7"] = {
        "batch": "batch030_revolute_limits",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained count-residue and generic endpoint-check wording",
            "NL2API records used placeholder graph code instead of a runnable limited-hinge setup",
            "records did not consistently distinguish visible stop rays from the real joint limit",
            "repair guidance needed to require `ChLinkLockRevolute` specifically for the Rz limit API",
            "source path and reasoning bucket needed to match the local revolute-limit demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChSystemNSC`, gravity, `ChLinkLockRevolute`, `LimitRz`, stop-ray visualization, and no-vis angle-range checks",
            "cleaned NL2API graphs to identify the support, pendulum body, hinge limit API, constants, visualization, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject unlimited hinges, visual-only stops, and hand-clamped motion",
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
                "generic animation",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference") + blob.count("revolute_joint_from_graph"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/rev_limits.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "lock_revolute_mentions": blob.count("ChLinkLockRevolute"),
        "limit_rz_mentions": blob.count("LimitRz"),
        "link_limit_mentions": blob.count("ChLinkLimit"),
        "set_active_mentions": blob.count("SetActive"),
        "set_min_mentions": blob.count("SetMin"),
        "set_max_mentions": blob.count("SetMax"),
        "limit_violation_mentions": blob.count("limit_violation"),
        "margins_mentions": blob.count("margins") + blob.count("margin"),
        "range_seen_mentions": blob.count("range_seen"),
        "stop_ray_mentions": blob.count("stop ray") + blob.count("stop rays"),
        "visual_only_mentions": blob.count("visualization only") + blob.count("visual-only"),
        "hand_clamp_mentions": blob.count("hand-clamped") + blob.count("manual animation"),
        "angle_equation_mentions": blob.count("atan2(-"),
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
        "lock_revolute_mentions": mix_summary["lock_revolute_mentions"] < 45,
        "limit_rz_mentions": mix_summary["limit_rz_mentions"] < 35,
        "link_limit_mentions": mix_summary["link_limit_mentions"] < 8,
        "set_active_mentions": mix_summary["set_active_mentions"] < 7,
        "set_min_mentions": mix_summary["set_min_mentions"] < 5,
        "set_max_mentions": mix_summary["set_max_mentions"] < 5,
        "limit_violation_mentions": mix_summary["limit_violation_mentions"] < 25,
        "margins_mentions": mix_summary["margins_mentions"] < 18,
        "range_seen_mentions": mix_summary["range_seen_mentions"] < 18,
        "stop_ray_mentions": mix_summary["stop_ray_mentions"] < 18,
        "visual_only_mentions": mix_summary["visual_only_mentions"] < 5,
        "hand_clamp_mentions": mix_summary["hand_clamp_mentions"] < 3,
        "angle_equation_mentions": mix_summary["angle_equation_mentions"] < 8,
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
