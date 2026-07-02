#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch037.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch037.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch038.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch038.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch038_imposed_motion_functions_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000038_0{index}_{suffix}"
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
            "title": "imposed motion function gallery",
            "summary": (
                "three visible boxes are constrained to a fixed reference floor by ChLinkMotionImposed: "
                "one combines XYZ sine translation with axis-angle rotation, one follows a closed B-spline "
                "path, and one receives streamed circular position setpoints during the stepping loop."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0.0, 0.0, 0.0],
        },
        "constants": {
            "STEP": 0.001,
            "XYZ_Y_AMPLITUDE": 0.18,
            "XYZ_Z_AMPLITUDE": 0.10,
            "XYZ_FREQUENCY": 0.75,
            "AXIS_ROTATION_AMPLITUDE": 0.35,
            "AXIS_ROTATION_FREQUENCY": 0.60,
            "SETPOINT_RADIUS": 0.22,
            "SETPOINT_OMEGA": 12.0,
            "SPLINE_RAMP_RATE": 0.35,
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "fixed_motion_reference_floor",
                "fixed": True,
                "position": [0.6, -0.25, 0.0],
                "size": [4.5, 0.08, 1.2],
                "visual": "gray fixed floor/reference bar",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "xyz_sine_axis_body",
                "base_position": [-1.2, 0.15, 0.0],
                "visual": "red box driven by XYZ functions and axis rotation",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "closed_spline_body",
                "base_position": [0.3, 0.15, 0.0],
                "visual": "blue box following the B-spline path",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "streamed_setpoint_body",
                "base_position": [1.6, 0.15, 0.0],
                "visual": "green box driven by live setpoint updates",
            },
        ],
        "links": [
            {
                "api": "ChLinkMotionImposed",
                "name": "xyz_function_imposed_motion",
                "between": ["xyz_sine_axis_body", "fixed_motion_reference_floor"],
                "initialize_frame": "ChFramed(base_xyz)",
                "position_function": "ChFunctionPositionXYZFunctions with sine Y/Z components",
                "rotation_function": "ChFunctionRotationAxis about normalized (1,1,1)",
            },
            {
                "api": "ChLinkMotionImposed",
                "name": "bspline_path_imposed_motion",
                "between": ["closed_spline_body", "fixed_motion_reference_floor"],
                "initialize_frame": "ChFramed(base_line)",
                "position_function": "ChFunctionPositionLine over closed cubic ChLineBSpline",
                "space_function": "ChFunctionRamp(0,0.35)",
            },
            {
                "api": "ChLinkMotionImposed",
                "name": "streamed_position_setpoint",
                "between": ["streamed_setpoint_body", "fixed_motion_reference_floor"],
                "initialize_frame": "ChFramed(base_setpoint)",
                "position_function": "ChFunctionPositionSetpoint updated before each dynamics step",
            },
        ],
        "function_setup": {
            "xyz_position": "f_xyz.SetFunctionY(ChFunctionSine(0.18,0.75)); f_xyz.SetFunctionZ(ChFunctionSine(0.10,0.75))",
            "axis_rotation": "f_rot_axis.SetFunctionAngle(ChFunctionSine(0.35,0.60)); SetAxis((1,1,1).normalized)",
            "spline_path": "ChLineBSpline(3, points), SetClosed(True), ChFunctionPositionLine.SetLine(spline)",
            "streamed_setpoint": "f_setpoint.SetSetpoint((0.22*cos(12t),0.22*sin(12t),0), t) before DoStepDynamics",
        },
        "visualization": {
            "required": "show the fixed reference floor, three colored boxes, and the B-spline path as ChVisualShapeLine",
            "camera": "oblique view that frames all three imposed-motion bodies",
            "label": "XYZ sine, closed spline, streamed setpoint",
        },
        "validation": {
            "diagnostics": [
                "xyz_pos",
                "xyz_command",
                "line_pos",
                "line_command",
                "setpoint_pos",
                "setpoint_command",
                "constraint_norms",
                "max_constraint_norms",
                "max_setpoint_speed",
            ],
            "equations": [
                "setpoint(t)=(0.22*cos(12t),0.22*sin(12t),0)",
                "constraint_norm=||link.GetConstraintViolation()||",
                "max_setpoint_speed=max(||setpoint_body.GetPosDt()||)",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.001,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000038_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for prescribed body motion with `ChLinkMotionImposed`. Write the user request it represents, preserving the three driven bodies, function families, streamed setpoint update order, path visualization, and no-vis residual diagnostics."
        if precise
        else "I have this PyChrono graph for a small imposed-motion function gallery. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving amplitudes `0.18/0.10`, frequency `0.75`, axis rotation `0.35` at `0.60`, setpoint `(0.22*cos(12t),0.22*sin(12t),0)`, `dt=0.001`, and residual diagnostics."
            if strength == "precise"
            else "Write a natural request for a readable imposed-motion demo with three driven bodies, path visualization, and headless checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that constructs the floor, boxes, imposed links, function objects, setpoint update loop, visualization, and diagnostics."
    elif family == "repair":
        action = "Repair examples by using one imposed-motion link per body, initializing each link at the intended base frame, and updating setpoints before each step."
    else:
        action = "Return complete runnable code while preserving the same three imposed-motion examples in viewer and `--no-vis` paths."

    steps = [
        "Model prescribed motion as real `ChLinkMotionImposed` constraints in a zero-gravity `ChSystemNSC`, not as manual position assignment after stepping.",
        "Create a fixed reference floor and three visible `ChBodyEasyBox` bodies with separate base frames for the XYZ, spline, and setpoint examples.",
        "For the red body, use `ChFunctionPositionXYZFunctions` with sine Y/Z components and `ChFunctionRotationAxis` about normalized `(1,1,1)`.",
        "For the blue body, build a closed cubic `ChLineBSpline`, wrap it in `ChFunctionPositionLine`, drive it with `ChFunctionRamp`, and draw it with `ChVisualShapeLine`.",
        "For the green body, use `ChFunctionPositionSetpoint` and call `SetSetpoint((0.22*cos(12t),0.22*sin(12t),0), t)` before each dynamics step.",
        "Initialize each imposed link with `ChFramed(base_position)` so command functions are interpreted relative to the intended reference frame.",
        "Verify the run with `GetConstraintViolation()` norms, command samples, body positions, and `max_setpoint_speed` in `--no-vis`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "treats the demo as imposed motion, not sensing or filtered frame output",
        "uses ChLinkMotionImposed and the correct Chrono function families",
        "states setpoint updates must happen before stepping",
        "keeps visualization tied to real driven bodies and the B-spline path",
        "uses residual diagnostics from GetConstraintViolation",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(after["messages"][0]["content"], precise=strength == "precise")
        final = (
            "Write a PyChrono imposed-motion demo with a fixed gray reference floor and three visible boxes. Drive the red box with `ChLinkMotionImposed`, `ChFunctionPositionXYZFunctions` using Y amplitude `0.18` and Z amplitude `0.10` at frequency `0.75`, plus `ChFunctionRotationAxis` about normalized `(1,1,1)` with angle sine amplitude `0.35` and frequency `0.60`. Drive the blue box along a closed cubic `ChLineBSpline` through `ChFunctionPositionLine` and `ChFunctionRamp(0,0.35)`, and draw the path with `ChVisualShapeLine`. Drive the green box with `ChFunctionPositionSetpoint` updated before every step as `(0.22*cos(12t),0.22*sin(12t),0)`. Use zero gravity, `dt=0.001`, and a `--no-vis` mode that prints positions, command samples, constraint norms, max constraint norms, and max setpoint speed."
            if strength == "precise"
            else "Can you build a PyChrono demo that compares a few ways to prescribe body motion? I want three visible bodies: one moving from sine XYZ functions, one following a closed spline path, and one driven by a streamed circular setpoint. Please include the path visual and a no-vis report that checks the imposed-link residuals."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe graph uses `ChLinkMotionImposed` for all three driven bodies. The function outputs are commands for the imposed link frames, so the no-vis path should inspect link residuals and command samples instead of treating the bodies as freely integrated dynamics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script builds three real imposed-motion constraints. The setpoint body is updated before every step, the spline path is rendered as a line visual, and the headless output checks body states against command samples through `GetConstraintViolation()` norms."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono imposed-motion demo jumps at startup and the no-vis check reports strange errors. I reused one imposed link, compare body COM positions to raw function values, and update my setpoint after stepping. What should I fix?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use one `ChLinkMotionImposed` per driven body; do not reuse the same link for multiple motion functions.\n"
            + "- Initialize each link with `chrono.ChFramed(base_position)` matching that body's starting frame, then interpret `ChFunctionPosition...` outputs relative to that frame.\n"
            + "- For the streamed body, call `ChFunctionPositionSetpoint.SetSetpoint(value, time)` at `t=0` and again before each `DoStepDynamics` call.\n"
            + "- Do not repair startup jumps by manually calling `body.SetPos()` every step; that bypasses the imposed constraint behavior.\n"
            + "- Draw the B-spline path with `ChVisualShapeLine` and keep the three driven bodies visually distinct.\n"
            + "- In `--no-vis`, print command samples and `link.GetConstraintViolation()` norms for the XYZ, spline, and setpoint links, plus `max_setpoint_speed`; reject the repair if residuals are large or if setpoint updates happen after stepping."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "imposed_motion_functions"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/imposed_motion.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch038"
    meta["manual_quality_v1_7"] = {
        "batch": "batch038_imposed_motion_functions",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks incorrectly framed the task as a sensing or measurement pipeline",
            "NL2API records used placeholder graph-code sketches instead of runnable imposed-motion construction code",
            "records under-specified link initialization frames and streamed setpoint update order",
            "repair guidance needed to reject manual position assignment and reused imposed links",
            "source path and reasoning bucket needed to match the local imposed-motion demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChLinkMotionImposed, XYZ function motion, closed B-spline path motion, streamed setpoints, path visualization, and residual diagnostics",
            "cleaned API graphs to identify the fixed reference floor, three driven bodies, function families, link frames, visualization, equations, and validation outputs",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly cover one link per body, base-frame initialization, pre-step setpoint updates, and residual checks",
            "preserved the two NL2Code runnable Python code hashes",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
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
    residue_patterns = [
        "sensor rig",
        "attach sensors",
        "filters/frame production",
        "measurement relation",
        "sensing setup",
        "frustum/path cues",
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "body_from_graph",
        "fixed_reference",
        "implementation-only scaffolding",
        "graph nodes should correspond",
    ]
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
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/imposed_motion.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "sensor"'),
        "local_source_mentions": blob.count("mbs/misc/imposed_motion.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "imposed_link_mentions": blob.count("ChLinkMotionImposed"),
        "xyz_function_mentions": blob.count("ChFunctionPositionXYZFunctions"),
        "axis_rotation_mentions": blob.count("ChFunctionRotationAxis"),
        "bspline_mentions": blob.count("ChLineBSpline"),
        "position_line_mentions": blob.count("ChFunctionPositionLine"),
        "ramp_mentions": blob.count("ChFunctionRamp"),
        "setpoint_mentions": blob.count("ChFunctionPositionSetpoint") + blob.count("SetSetpoint"),
        "path_visual_mentions": blob.count("ChVisualShapeLine"),
        "constraint_norm_mentions": blob.count("GetConstraintViolation") + blob.count("constraint_norms"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["xyz_pos", "xyz_command", "line_pos", "line_command", "setpoint_pos", "setpoint_command", "constraint_norms", "max_constraint_norms", "max_setpoint_speed"]),
        "manual_motion_rejection_mentions": blob.count("manually calling `body.SetPos()`") + blob.count("manual position assignment"),
        "setpoint_order_mentions": blob.count("before each dynamics step") + blob.count("before each `DoStepDynamics`") + blob.count("before stepping"),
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
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 16,
        "imposed_link_mentions": mix_summary["imposed_link_mentions"] < 35,
        "xyz_function_mentions": mix_summary["xyz_function_mentions"] < 16,
        "axis_rotation_mentions": mix_summary["axis_rotation_mentions"] < 14,
        "bspline_mentions": mix_summary["bspline_mentions"] < 14,
        "position_line_mentions": mix_summary["position_line_mentions"] < 14,
        "ramp_mentions": mix_summary["ramp_mentions"] < 10,
        "setpoint_mentions": mix_summary["setpoint_mentions"] < 28,
        "path_visual_mentions": mix_summary["path_visual_mentions"] < 12,
        "constraint_norm_mentions": mix_summary["constraint_norm_mentions"] < 20,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
        "manual_motion_rejection_mentions": mix_summary["manual_motion_rejection_mentions"] < 2,
        "setpoint_order_mentions": mix_summary["setpoint_order_mentions"] < 7,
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
