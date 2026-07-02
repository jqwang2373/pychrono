#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch028.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch028.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch029.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch029.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch029_rotational_spring_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000029_0{index}_{suffix}"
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
            "title": "tilted-axis rotational spring damper",
            "summary": (
                "a 1 kg body rotates about a revolute joint whose frame is tilted by pi/6 about X, "
                "while a real ChLinkRSDA applies a custom linear torque law through a Python TorqueFunctor."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0, 0, 0],
        },
        "constants": {
            "DAMPING_C": 2.0,
            "INITIAL_OMEGA": 5.0,
            "JOINT_ANGLE_X": "pi/6",
            "JOINT_POS": [1.0, 0.0, 0.0],
            "OFFSET": [1.5, 0.0, 0.0],
            "REST_ANGLE": "pi/6",
            "SPRING_K": 40.0,
            "STEP": 0.001,
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_tilted_revolute_support",
                "fixed": True,
                "collision": False,
                "visual": "short dark cylinder marking the tilted revolute axis",
            },
            {
                "api": "ChBody",
                "name": "rotational_spring_pendulum_body",
                "mass": 1.0,
                "inertia_xx": [1.0, 1.0, 1.0],
                "position": "JOINT_POS + OFFSET",
                "initial_angular_velocity": "axis_from_QuatFromAngleX(pi/6) * 5.0",
                "initial_linear_velocity": "initial_angular_velocity cross OFFSET",
                "collision": False,
                "visual": "orange hub sphere plus cyan arm cylinder so rotation is readable",
            },
        ],
        "links": [
            {
                "api": "ChLinkLockRevolute",
                "name": "tilted_revolute_joint",
                "between": ["rotational_spring_pendulum_body", "fixed_tilted_revolute_support"],
                "frame": "ChFramed(JOINT_POS, QuatFromAngleX(pi/6))",
                "axis": "joint frame Z axis",
                "role": "constrains the body to one rotational degree of freedom about the tilted axis",
            },
            {
                "api": "ChLinkRSDA",
                "name": "rotational_spring_damper",
                "between": ["rotational_spring_pendulum_body", "fixed_tilted_revolute_support"],
                "frame": "same ChFramed(JOINT_POS, QuatFromAngleX(pi/6)) as the revolute joint",
                "torque_functor": {
                    "api": "TorqueFunctor",
                    "signature": "evaluate(time, rest_angle, angle, vel, link)",
                    "law": "tau=-40.0*(angle-pi/6)-2.0*vel",
                    "lifetime": "keep the Python functor object referenced with the returned model objects",
                },
                "visual": "black ChVisualShapeRotSpring attached to the RSDA link",
            },
        ],
        "visualization": {
            "required": "use ChVisualShapeRotSpring for the torsional spring; the spring is not a translational coil or a rod",
            "camera": "oblique view of the tilted bearing, orange hub, cyan arm, and black rotational spring",
            "helpers": ["drawAllCOGs", "drawAllLinkframes", "optional RSDA label"],
        },
        "validation": {
            "diagnostics": [
                "angle",
                "rest_angle",
                "axis_speed",
                "torque",
                "expected_torque",
                "torque_error",
                "peak_angle",
                "peak_torque",
                "body_pos",
            ],
            "equations": ["tau=-40.0*(angle-pi/6)-2.0*axis_speed", "torque_error=torque-expected_torque"],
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
        if row.get("id") == "pychrono_manual_gold_v2_000029_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a tilted-axis RSDA. Write the user request it represents, preserving the joint frame, torque law, rotational spring visual, and no-vis torque diagnostics."
        if precise
        else "I have this PyChrono graph for a body on a tilted revolute joint with a real rotational spring-damper. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving zero gravity, joint position `(1,0,0)`, `QuatFromAngleX(pi/6)`, 1 kg mass, 1.5 m offset, 5 rad/s initial axis speed, `k=40`, `c=2`, rest angle `pi/6`, and `dt=0.001`."
            if strength == "precise"
            else "Write a natural request for a visible tilted-axis rotational spring demo with a real RSDA torque law and headless torque residual checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph plus a runnable PyChrono sketch that builds the body, tilted revolute joint, RSDA, torque functor, rotational spring visual, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair broken examples by restoring the real RSDA, the correct torque functor callback, the retained functor object, and torque residual diagnostics."
    else:
        action = "Return complete runnable code while preserving the same RSDA model in viewer and `--no-vis` paths."

    steps = [
        "Use a zero-gravity `ChSystemNSC` with a fixed support body that visibly marks the tilted bearing axis.",
        "Define the joint frame at `JOINT_POS=(1,0,0)` with `QuatFromAngleX(pi/6)` and use that frame's Z axis as the rotation axis.",
        "Create a 1 kg dynamic body at `JOINT_POS + (1.5,0,0)` with initial angular velocity `axis*5` and matching linear velocity `omega cross offset`.",
        "Constrain the body with `ChLinkLockRevolute` initialized at the tilted joint frame.",
        "Add a real `ChLinkRSDA` on the same frame and register a `TorqueFunctor` with `tau=-40*(angle-pi/6)-2*angle_rate`; keep the functor object alive.",
        "Attach `ChVisualShapeRotSpring` to the RSDA and add hub, arm, and bearing visuals so this is a torsional spring, not a translational spring or rod.",
        "Verify `angle`, `rest_angle`, `axis_speed`, `torque`, `expected_torque`, `torque_error`, `peak_angle`, `peak_torque`, and `body_pos` in `--no-vis`.",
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
            "Write a PyChrono `ChLinkRSDA` demo in zero gravity. Put the revolute joint at `(1,0,0)` with frame `QuatFromAngleX(pi/6)`, create a 1 kg body whose center starts 1.5 m from that joint, and give it 5 rad/s initial angular velocity about the tilted joint axis with consistent linear velocity. Add a real `ChLinkRSDA` on the same frame with a Python `TorqueFunctor` law `tau=-40*(angle-pi/6)-2*angle_rate`, keep the functor alive, show the torsional spring with `ChVisualShapeRotSpring`, use `dt=0.001`, and make `--no-vis` print `angle`, `rest_angle`, `axis_speed`, `torque`, `expected_torque`, `torque_error`, `peak_angle`, `peak_torque`, and `body_pos`."
            if strength == "precise"
            else "Can you build a PyChrono demo of a body rotating on a tilted revolute joint with a real rotational spring-damper? I want the torque to come from a custom functor, the torsional spring to be visible, and a headless check that compares the reported RSDA torque with the expected torque law."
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
            + "\n```\n\nThe important modeling boundary is that the RSDA is a real Chrono link with a registered torque functor. The black rotational spring visual is attached to that same link; it is not a separate decorative replacement for the physics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The `torque_error` line is the main no-vis check: it compares Chrono's `ChLinkRSDA.GetTorque()` result with the same functor law used by the link. The returned object dictionary keeps the Python torque functor referenced so the callback remains valid during stepping."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A rotational spring example has a revolute joint and something drawn near the hinge, but the real RSDA torque is missing and the Python torque callback sometimes dies while stepping. What should I fix?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Add or restore a `ChLinkRSDA` initialized with the same `ChFramed(JOINT_POS, QuatFromAngleX(pi/6))` used by the revolute joint.\n"
            + "- Implement a `chrono.TorqueFunctor` whose `evaluate(time, rest_angle, angle, vel, link)` returns `-40*(angle-pi/6)-2*vel`.\n"
            + "- Store the functor object in the model data returned by `build_system`; otherwise Python can release it while Chrono still needs the callback.\n"
            + "- Attach `ChVisualShapeRotSpring(0.50, 40)` to the RSDA and keep the orange hub, cyan arm, and tilted bearing marker visible.\n"
            + "- In `--no-vis`, compute `expected_torque` from the same law and print `torque_error`; reject the repair if the callback crashes, torque stays unavailable, or the residual is not near zero."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "rotational_spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/rot_spring.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch029"
    meta["manual_quality_v1_7"] = {
        "batch": "batch029_rotational_spring",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained count-residue and mixed in the wrong spring family vocabulary",
            "NL2API records used placeholder graph code instead of a runnable RSDA setup",
            "records did not consistently distinguish a real torsional link from visual-only geometry",
            "repair guidance needed the TorqueFunctor callback signature, object lifetime, and torque residual check",
            "source path and reasoning bucket needed to match the local rotational spring demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChLinkLockRevolute`, `ChLinkRSDA`, the torque functor law, rotational spring visualization, and no-vis torque diagnostics",
            "cleaned NL2API graphs to identify the support, dynamic body, tilted joint frame, RSDA torque functor, visuals, and verification equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require retained functor lifetime and `torque_error` validation",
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
                "ChLinkTSDA",
                "spring length",
                "spring_force",
                "F = -k(x-L0) - c*v",
                "F=-k(x-L0)",
                "ChVisualShapeSpring",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference") + blob.count("rsda_rotational_spring_from_graph"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/rot_spring.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "other"'),
        "rsda_mentions": blob.count("ChLinkRSDA") + blob.count("RSDA"),
        "torque_functor_mentions": blob.count("TorqueFunctor") + blob.count("torque functor"),
        "rot_spring_visual_mentions": blob.count("ChVisualShapeRotSpring") + blob.count("rotational spring visual"),
        "torque_error_mentions": blob.count("torque_error"),
        "expected_torque_mentions": blob.count("expected_torque"),
        "rest_angle_mentions": blob.count("REST_ANGLE") + blob.count("rest_angle"),
        "axis_speed_mentions": blob.count("axis_speed") + blob.count("5 rad/s"),
        "tilted_revolute_mentions": blob.count("tilted") + blob.count("revolute"),
        "functor_lifetime_mentions": blob.count("keep the functor") + blob.count("functor object") + blob.count("callback remains valid"),
        "rod_rejection_mentions": blob.count("rod"),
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
        "rsda_mentions": mix_summary["rsda_mentions"] < 55,
        "torque_functor_mentions": mix_summary["torque_functor_mentions"] < 18,
        "rot_spring_visual_mentions": mix_summary["rot_spring_visual_mentions"] < 15,
        "torque_error_mentions": mix_summary["torque_error_mentions"] < 18,
        "expected_torque_mentions": mix_summary["expected_torque_mentions"] < 12,
        "rest_angle_mentions": mix_summary["rest_angle_mentions"] < 12,
        "axis_speed_mentions": mix_summary["axis_speed_mentions"] < 10,
        "tilted_revolute_mentions": mix_summary["tilted_revolute_mentions"] < 45,
        "functor_lifetime_mentions": mix_summary["functor_lifetime_mentions"] < 8,
        "rod_rejection_mentions": mix_summary["rod_rejection_mentions"] < 4,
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
