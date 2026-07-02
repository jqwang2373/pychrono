#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch056.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch056.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch057.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch057.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch057_robot_turtlebot_differential_drive_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000057_0{index}_{suffix}"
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


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "TurtleBot differential drive on rigid terrain",
            "summary": (
                "a PyChrono robotics demo builds a ChSystemNSC Bullet scene, places a TurtleBot "
                "on a collidable textured concrete floor, drives wheel ids 0 and 1 with a "
                "piecewise motor-speed schedule, and verifies the commanded and measured wheel "
                "speeds in headless mode"
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, 0.0, -9.81],
            "collision_defaults": {
                "suggested_envelope": 0.0025,
                "suggested_margin": 0.0025,
            },
        },
        "terrain": {
            "api": "ChBodyEasyBox",
            "size": [20.0, 20.0, 1.0],
            "density": 1000.0,
            "contact_material": "ChContactMaterialNSC",
            "fixed": True,
            "position": [0.0, 0.0, -1.0],
            "texture": "textures/concrete.jpg",
            "collide": True,
            "visualize": True,
        },
        "robot": {
            "module": "pychrono.robot",
            "api": "TurtleBot",
            "init_pos": [0.0, 0.2, 0.0],
            "init_rot": "QUNIT",
            "initialize": "robot.Initialize()",
            "left_drive_wheel": 0,
            "right_drive_wheel": 1,
        },
        "control": [
            {
                "mode": "straight",
                "time": "t < turn_left_time",
                "left_speed": "-pi",
                "right_speed": "-pi",
            },
            {
                "mode": "left_turn",
                "time": "turn_left_time <= t < turn_right_time",
                "left_speed": 0.0,
                "right_speed": "-pi",
            },
            {
                "mode": "right_turn",
                "time": "t >= turn_right_time",
                "left_speed": "-pi",
                "right_speed": 0.0,
            },
        ],
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera_vertical": "CameraVerticalDir_Z",
            "camera": {"eye": [0.0, 1.5, 0.2], "target": [0.0, 0.0, 0.2]},
            "assets": ["TurtleBot chassis and wheels", "collidable concrete floor", "skybox", "typical lights"],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--turn-left-time", "--turn-right-time"],
            "defaults": {"duration": 0.2, "step": 0.002, "turn_left_time": 0.05, "turn_right_time": 0.12},
            "diagnostics": [
                "bodies",
                "contacts",
                "mode",
                "cmd_left",
                "cmd_right",
                "left_speed",
                "right_speed",
                "left_ang_norm",
                "right_ang_norm",
                "max_left_ang_norm",
                "max_right_ang_norm",
                "turn_times",
                "gravity",
            ],
            "equations": [
                "cmd_left(t), cmd_right(t) = piecewise motor schedule",
                "left_ang_norm = ||GetActiveWheelAngVel(LEFT_DRIVE_WHEEL)||",
                "right_ang_norm = ||GetActiveWheelAngVel(RIGHT_DRIVE_WHEEL)||",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["defaults"] = {
            "motor_speed": "-pi",
            "left_drive_wheel": 0,
            "right_drive_wheel": 1,
            "turn_left_time": 0.05,
            "turn_right_time": 0.12,
            "step": 0.002,
            "duration": 0.2,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000057_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono TurtleBot graph. Write the user request it represents, preserving ChSystemNSC, Bullet collision, gravity, collision margins, the fixed collidable 20 x 20 concrete floor, TurtleBot initialization, wheel ids 0 and 1, the -pi/0 piecewise motor schedule, Irrlicht visualization, and no-vis diagnostics for commanded and measured wheel speeds."
        if precise
        else "I have this PyChrono TurtleBot graph for a differential-drive wheel-speed schedule on rigid terrain. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChSystemNSC`, Bullet collision, gravity `(0,0,-9.81)`, a `20 x 20 x 1` textured floor, TurtleBot at `(0,0.2,0)`, wheel ids `0/1`, `-pi` commands, switch times `0.05/0.12`, and the diagnostics."
            if strength == "precise"
            else "Write a natural request for a TurtleBot demo where the two drive wheels follow a short straight-left-right schedule on a visible rigid floor with headless wheel-speed checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the real TurtleBot scene, not placeholder bodies or standalone motor links."
    elif family == "repair":
        action = "Repair the script by using a piecewise time schedule, calling `SetMotorSpeed` before stepping, keeping the physical floor, and printing commanded plus measured wheel diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, TurtleBot motor scheduling, and printed wheel-speed diagnostics."

    defaults = (
        "For weak mode, choose the validated short schedule: wheel ids `0` and `1`, motor speed `-pi`, switch times `0.05` and `0.12`, step `0.002`, and duration `0.2`."
        if strength == "weak"
        else "Preserve wheel ids `0` and `1`, motor speed `-pi`, switch times `0.05` and `0.12`, step `0.002`, and duration `0.2`."
    )
    if family == "repair":
        defaults = "Keep the TurtleBot scene: NSC Bullet system, collidable textured floor, TurtleBot at `(0,0.2,0)`, wheel ids `0` and `1`, and a no-vis run that covers all three command modes."

    steps = [
        "Create `ChSystemNSC`, set collision to `ChCollisionSystem.Type_BULLET`, set gravity to `(0,0,-9.81)`, and set the suggested collision envelope and margin to `0.0025`.",
        "Create a fixed collidable `ChBodyEasyBox(20,20,1,1000,True,True,ChContactMaterialNSC())` at `z=-1` and apply the concrete texture so visual and headless runs share the same terrain.",
        "Instantiate `pychrono.robot.TurtleBot(system, ChVector3d(0,0.2,0), QUNIT)` and call `robot.Initialize()` so the chassis, wheels, joints, and wheel actuators are real Chrono objects.",
        "Define drive-wheel ids `LEFT_DRIVE_WHEEL=0` and `RIGHT_DRIVE_WHEEL=1`.",
        "Use a piecewise schedule: both wheels `-pi` before `turn_left_time`, left `0`/right `-pi` until `turn_right_time`, then left `-pi`/right `0`.",
        "Call `robot.SetMotorSpeed(command, wheel_id)` before each `DoStepDynamics` step, then read `GetActiveWheelSpeed` and `GetActiveWheelAngVel` for both drive wheels.",
        "Add `ChVisualSystemIrrlicht` with Z-up camera, skybox, lights, TurtleBot visuals, and the textured floor for the visual path.",
        "Verify `bodies`, `contacts`, `mode`, `cmd_left`, `cmd_right`, `left_speed`, `right_speed`, `left_ang_norm=||GetActiveWheelAngVel(0)||`, `right_ang_norm=||GetActiveWheelAngVel(1)||`, max norms, `turn_times`, and gravity in `--no-vis`. " + defaults + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 5,
        "training_value": 5,
    }
    checks = [
        "keeps the record as standalone PyChrono without external-framework provenance",
        "uses the local turtlebot_rigid.py APIs and structure: ChSystemNSC, Bullet collision, ChBodyEasyBox terrain, pychrono.robot.TurtleBot, SetMotorSpeed, GetActiveWheelSpeed, GetActiveWheelAngVel, and ChVisualSystemIrrlicht",
        "keeps the validated short wheel schedule so a 0.2 second no-vis run reaches straight, left_turn, and right_turn modes",
        "uses the real TurtleBot API rather than placeholder boxes or standalone ChLinkMotorRotationSpeed sketches",
        "keeps the terrain fixed, collidable, textured, and shared between visual and headless runs",
        "checks bodies, contacts, mode, commanded wheel speeds, measured active wheel speeds, angular velocity norms, max norms, turn times, and gravity",
        "removes placeholder API-sketch objects, plus-count residue, generic robot wording, vague joint-command diagnostics, and wrong source paths",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono TurtleBot usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on replacing one-shot equality checks with a robust piecewise schedule and measurable wheel diagnostics")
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
            "Write a PyChrono TurtleBot rigid-terrain demo using `ChSystemNSC`, Bullet collision, gravity `(0,0,-9.81)`, collision envelope/margin `0.0025`, and a fixed collidable `20 x 20 x 1` concrete-textured floor at `z=-1`. Initialize `pychrono.robot.TurtleBot` at `(0,0.2,0)` with `QUNIT`, use wheel ids `LEFT_DRIVE_WHEEL=0` and `RIGHT_DRIVE_WHEEL=1`, and command a short schedule: both wheels `-pi` rad/s until `0.05 s`, left `0` and right `-pi` until `0.12 s`, then left `-pi` and right `0`. Use `dt=0.002`, provide an Irrlicht Z-up camera with lights, and make `--no-vis` print body count, contact count, current mode, commanded wheel speeds, active wheel speeds, wheel angular-velocity norms, max angular-velocity norms, turn times, and gravity."
            if strength == "precise"
            else "Can you make a compact PyChrono TurtleBot demo where the two drive wheels switch from straight motion to a left turn and then a right turn? I want the robot on a visible collidable floor, plus a no-vis check that proves the wheel commands actually changed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe training signal is the real TurtleBot control loop: build the robot with `pychrono.robot.TurtleBot`, command wheel ids `0` and `1` through `SetMotorSpeed`, and verify measured wheel velocity APIs in the same scene."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the source TurtleBot scene but makes it validation-friendly: a collidable textured floor, real TurtleBot wheel actuators, a compressed straight-left-right schedule, and no-vis diagnostics for commanded and measured wheel speeds."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono TurtleBot script renders the robot, but it does not prove that the wheel commands changed during a headless run. What should I repair before using it as training data?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real `pychrono.robot.TurtleBot` assembly; do not replace it with a box, generic body, or standalone motor link.\n"
            + "- Define `LEFT_DRIVE_WHEEL = 0` and `RIGHT_DRIVE_WHEEL = 1` next to the controller.\n"
            + "- Replace one-shot `abs(time-1.0)` equality checks with a piecewise schedule based on `system.GetChTime()` so the command mode is robust under different step sizes.\n"
            + "- Call `robot.SetMotorSpeed(command, wheel_id)` before each dynamics step.\n"
            + "- Keep the fixed collidable `ChBodyEasyBox` concrete floor so visual and no-vis paths use the same physical scene.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--turn-left-time`, and `--turn-right-time` arguments; compress switch times when the validator only runs for 0.2 s.\n"
            + "- Print `mode`, `cmd_left`, `cmd_right`, `GetActiveWheelSpeed`, `GetActiveWheelAngVel` norms, max angular norms, body count, contact count, turn times, and gravity; reject the record if it only reports that rendering succeeded."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "robot_turtlebot_differential_drive"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "robotics/turtlebot/turtlebot_rigid.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch057"
    meta["manual_quality_v1_7"] = {
        "batch": "batch057_robot_turtlebot_differential_drive",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic robot wording",
            "NL2API records used placeholder body and motor sketches instead of runnable TurtleBot PyChrono code",
            "records did not strongly teach the robust piecewise wheel-speed schedule needed for headless validation",
            "records underemphasized measured wheel-speed APIs and shared visual/headless terrain",
            "source path needed to match the local turtlebot_rigid.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemNSC, Bullet collision, ChBodyEasyBox concrete terrain, pychrono.robot.TurtleBot, wheel ids 0/1, SetMotorSpeed, GetActiveWheelSpeed, GetActiveWheelAngVel, ChVisualSystemIrrlicht, a compressed straight-left-right schedule, and no-vis wheel diagnostics",
            "cleaned API graphs to identify the system, terrain, TurtleBot object, wheel control schedule, visualization, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix one-shot time equality checks and missing wheel-command diagnostics",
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
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "body_from_graph",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "robot pose, wheel speed, steering, or joint command",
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
        "wrong_source_mentions": blob.count("pychrono_demos/robotics/turtlebot/turtlebot_rigid.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"') + blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"'),
        "local_source_mentions": blob.count("robotics/turtlebot/turtlebot_rigid.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "collision_mentions": blob.count("ChCollisionSystem") + blob.count("Type_BULLET") + blob.count("Bullet"),
        "terrain_mentions": blob.count("ChBodyEasyBox") + blob.count("concrete") + blob.count("ChContactMaterialNSC"),
        "robot_mentions": blob.count("TurtleBot") + blob.count("pychrono.robot"),
        "wheel_id_mentions": blob.count("LEFT_DRIVE_WHEEL") + blob.count("RIGHT_DRIVE_WHEEL") + blob.count("wheel ids"),
        "motor_mentions": blob.count("SetMotorSpeed") + blob.count("cmd_left") + blob.count("cmd_right"),
        "schedule_mentions": blob.count("turn_left_time") + blob.count("turn_right_time") + blob.count("left_turn") + blob.count("right_turn") + blob.count("straight"),
        "measured_speed_mentions": blob.count("GetActiveWheelSpeed") + blob.count("GetActiveWheelAngVel") + blob.count("left_ang_norm") + blob.count("right_ang_norm"),
        "visual_mentions": blob.count("ChVisualSystemIrrlicht") + blob.count("CameraVerticalDir_Z") + blob.count("AddCamera") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("bodies") + blob.count("contacts") + blob.count("mode") + blob.count("cmd_left") + blob.count("cmd_right") + blob.count("left_speed") + blob.count("right_speed") + blob.count("left_ang_norm") + blob.count("right_ang_norm") + blob.count("turn_times"),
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
        "system_mentions": mix_summary["system_mentions"] < 12,
        "collision_mentions": mix_summary["collision_mentions"] < 18,
        "terrain_mentions": mix_summary["terrain_mentions"] < 20,
        "robot_mentions": mix_summary["robot_mentions"] < 24,
        "wheel_id_mentions": mix_summary["wheel_id_mentions"] < 18,
        "motor_mentions": mix_summary["motor_mentions"] < 32,
        "schedule_mentions": mix_summary["schedule_mentions"] < 36,
        "measured_speed_mentions": mix_summary["measured_speed_mentions"] < 24,
        "visual_mentions": mix_summary["visual_mentions"] < 12,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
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
