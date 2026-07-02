#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch024.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch024.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch025.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch025.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch025_prismatic_force_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000025_0{index}_{suffix}"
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
        "title": "prismatic slider force-actuation comparison",
        "summary": (
            "two 1 kg sliders are constrained to parallel global-X rails; the red slider is driven by the prismatic joint's `ForceZ()` actuator "
            "and the blue slider is driven by an equivalent body `ChForce`, both using `F(t)=4*sin(2*pi*t)`."
        ),
    }
    graph["system"] = {"api": "ChSystemNSC", "gravity": [0, 0, 0]}
    graph["bodies"] = [
        {
            "api": "ChBody",
            "name": "ground",
            "fixed": True,
            "collision": False,
            "visual": "two gray `ChVisualShapeBox` rails at z=-1 and z=+1",
        },
        {
            "api": "ChBody",
            "name": "link_force_slider",
            "mass": 1.0,
            "initial_position": [-4.0, 0, -1.0],
            "collision": False,
            "visual": "red `ChVisualShapeCylinder` aligned with the rail",
        },
        {
            "api": "ChBody",
            "name": "body_force_slider",
            "mass": 1.0,
            "initial_position": [-4.0, 0, 1.0],
            "collision": False,
            "visual": "blue `ChVisualShapeCylinder` aligned with the rail",
        },
    ]
    graph["joints"] = [
        {
            "api": "ChLinkLockPrismatic",
            "name": "red_prismatic",
            "bodies": ["link_force_slider", "ground"],
            "axis": "global X via `QuatFromAngleY(pi/2)`",
            "actuation": "`ForceZ().SetActive(True)`, unit actuator scale, sine modulation",
        },
        {
            "api": "ChLinkLockPrismatic",
            "name": "blue_prismatic",
            "bodies": ["body_force_slider", "ground"],
            "axis": "global X via `QuatFromAngleY(pi/2)`",
            "actuation": "no joint actuator; body receives equivalent `ChForce.SetF_x`",
        },
    ]
    graph["forcing"] = {
        "function_api": "ChFunctionSine",
        "amplitude": 4.0,
        "frequency_hz": 1.0,
        "formula": "F(t)=4*sin(2*pi*1*t)",
        "link_path": "red_prismatic.ForceZ().SetActuatorModulation(modulation)",
        "body_path": "body_force_slider.AddForce(ChForce with SetF_x(modulation))",
    }
    graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05, "default_duration": 2.0}
    graph["validation"] = {
        "diagnostics": [
            "force",
            "link_x",
            "body_x",
            "x_delta",
            "link_vx",
            "body_vx",
            "vx_delta",
            "analytic_x",
            "analytic_vx",
            "analytic_error",
        ],
        "equations": [
            "omega=2*pi*FREQ",
            "v(t)=A/(m*omega)*(1-cos(omega*t))",
            "x(t)=x0+A/(m*omega)*(t-sin(omega*t)/omega)",
            "equivalent actuation should keep x_delta and vx_delta near zero",
        ],
    }
    graph["visualization"] = {
        "camera": "front/oblique view of both rails",
        "cues": ["red ForceZ slider", "blue body-force slider", "two gray rails", "drawn link frames", "labels for both actuation paths"],
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    match = JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph(match.group(1).strip())


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000025_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph comparing a prismatic-joint actuator with an equivalent body force. Write the user request it represents, preserving the constants, rail orientation, visualization, and analytic diagnostics."
        if precise
        else "I have this PyChrono graph for comparing two ways to push constrained prismatic sliders. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(match.group(1).strip()) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving `MASS=1`, `START_X=-4`, rails at `z=-1,+1`, `F(t)=4*sin(2*pi*t)`, `STEP=0.001`, the red `ForceZ()` path, and the blue `ChForce.SetF_x` path."
            if strength == "precise"
            else "Write a natural request for comparing joint-force and body-force actuation on two visible prismatic sliders."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds both sliders, both prismatic joints, the two force paths, rail visuals, and analytic no-vis checks."
    elif family == "repair":
        action = "Repair inactive-actuator versions by activating `ForceZ()`, using the same sine modulation for `ChForce.SetF_x`, and proving the two sliders match."
    else:
        action = "Return complete runnable code while preserving the same two-slider model in viewer and `--no-vis` paths."

    steps = [
        "Use a zero-gravity `ChSystemNSC` with a fixed ground body carrying two gray rail visuals at `z=-1` and `z=+1`.",
        "Create two 1 kg dynamic `ChBody` sliders at `x=-4`: a red cylinder on the lower rail and a blue cylinder on the upper rail.",
        "Constrain each slider to global-X motion with `ChLinkLockPrismatic` initialized using `QuatFromAngleY(pi/2)`.",
        "Drive the red slider through the prismatic joint's `ForceZ()` actuator: activate it, set unit force scale, and attach `ChFunctionSine(4, 1)`.",
        "Drive the blue slider with an equivalent body `ChForce` along X using the same sine modulation, not manual position updates.",
        "Use the analytic relation `v=A/(m*omega)*(1-cos(omega*t))` and `x=x0+A/(m*omega)*(t-sin(omega*t)/omega)` as the no-vis reference.",
        "Verify `force`, `link_x`, `body_x`, `x_delta`, `link_vx`, `body_vx`, `vx_delta`, `analytic_x`, `analytic_vx`, and `analytic_error`.",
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
            "Write a PyChrono comparison of two 1 kg prismatic sliders starting at `x=-4` on parallel rails at `z=-1` and `z=+1`. Use zero gravity and constrain both sliders along global X with `ChLinkLockPrismatic` frames rotated by `QuatFromAngleY(pi/2)`. Drive the red slider through the joint's `ForceZ()` actuator and the blue slider through a body `ChForce.SetF_x`, using the same `ChFunctionSine` force `F(t)=4*sin(2*pi*t)`. Render gray rails, red/blue cylinder sliders, link frames, and labels; use `dt=0.001`; and make `--no-vis` print `force`, `link_x`, `body_x`, `x_delta`, `link_vx`, `body_vx`, `vx_delta`, `analytic_x`, `analytic_vx`, and `analytic_error`."
            if strength == "precise"
            else "Can you build a PyChrono demo that compares two equivalent ways to push a prismatic slider: a force applied through the joint on one rail and a body force on a second rail? I want the red and blue sliders visible, the same sine force used in both paths, and a no-vis check showing their positions and velocities stay matched."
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
            + "\n```\n\nThe two force paths should use the same `ChFunctionSine` object. If the red joint actuator is not active, the comparison degenerates into a body-force-only demo."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script compares actuation paths rather than hand-coded motion: the red slider receives force through the prismatic joint, the blue slider receives the same sine force through `ChForce`, and the headless report checks both against the analytic x/v response."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A prismatic-force comparison has two rails and two sliders, but the red joint actuator is inactive and the no-vis output does not prove the joint-force slider matches the body-force slider. What repair should I make?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep two 1 kg dynamic `ChBody` sliders at `x=-4`, one on `z=-1` and one on `z=+1`, with red and blue cylinder visuals.\n"
            + "- Initialize both rails with `ChLinkLockPrismatic` using `chrono.ChFramed(..., chrono.QuatFromAngleY(chrono.CH_PI_2))` so both sliders translate along global X.\n"
            + "- For the red slider, call `prismatic.ForceZ().SetActive(True)`, set the actuator force scale to `1.0`, and attach `ChFunctionSine(4.0, 1.0)` with `SetActuatorModulation`.\n"
            + "- For the blue slider, add a `ChForce` and call `SetF_x` with the same sine function; do not replace either slider with scripted position updates.\n"
            + "- Preserve gray rail visuals, link-frame drawing, and labels that distinguish the joint-actuated slider from the body-force slider.\n"
            + "- In `--no-vis`, print `force`, `link_x`, `body_x`, `x_delta`, `link_vx`, `body_vx`, `vx_delta`, `analytic_x`, `analytic_vx`, and `analytic_error`; reject the repair if the deltas do not stay near zero for a short run."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "actuated_prismatic_joint"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/prismatic_force.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch025"
    meta["manual_quality_v1_7"] = {
        "batch": "batch025_prismatic_force",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count residue and generic diagnostic language",
            "nl2api records used a generic one-body placeholder sketch instead of the two-slider actuator comparison",
            "repair guidance referenced unrelated visual elements and did not require an analytic equivalence check",
            "reasoning domain bucket was generic instead of prismatic-actuation specific",
            "source metadata pointed at a non-local generated path instead of the real demo file",
        ],
        "fixes": [
            "rewrote all seven think blocks around the two rails, two dynamic sliders, prismatic constraints, joint `ForceZ()` actuator, body `ChForce`, sine law, and analytic diagnostics",
            "cleaned NL2API graphs to identify the two force paths, global-X prismatic axis, rail/cylinder visuals, and x/v equivalence checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record require active `ForceZ()`, shared sine modulation, and `x_delta`/`vx_delta`/analytic-error checks",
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
                "plus 5 more",
                "plus 1 more",
                "plus 2 more",
                "plus 3 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/prismatic_force.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "spring_mentions": blob.count("springs should remain visible"),
        "forcez_mentions": blob.count("ForceZ"),
        "chforce_mentions": blob.count("ChForce"),
        "sine_mentions": blob.count("ChFunctionSine") + blob.count("sin(2*pi*t)") + blob.count("sine"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic") + blob.count("prismatic"),
        "analytic_error_mentions": blob.count("analytic_error"),
        "x_delta_mentions": blob.count("x_delta"),
        "vx_delta_mentions": blob.count("vx_delta"),
        "rail_mentions": blob.count("rail"),
        "cylinder_mentions": blob.count("cylinder") + blob.count("ChVisualShapeCylinder"),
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
        "spring_mentions": mix_summary["spring_mentions"] != 0,
        "forcez_mentions": mix_summary["forcez_mentions"] < 18,
        "chforce_mentions": mix_summary["chforce_mentions"] < 18,
        "sine_mentions": mix_summary["sine_mentions"] < 18,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 45,
        "analytic_error_mentions": mix_summary["analytic_error_mentions"] < 14,
        "x_delta_mentions": mix_summary["x_delta_mentions"] < 14,
        "vx_delta_mentions": mix_summary["vx_delta_mentions"] < 14,
        "rail_mentions": mix_summary["rail_mentions"] < 20,
        "cylinder_mentions": mix_summary["cylinder_mentions"] < 14,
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
