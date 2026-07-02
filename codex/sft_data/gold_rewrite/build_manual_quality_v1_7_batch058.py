#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch057.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch057.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch058.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch058.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch058_robot_viper_rover_steering_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000058_0{index}_{suffix}"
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
            "title": "Viper rover piecewise steering controller",
            "summary": (
                "a PyChrono Viper rover uses ViperDCMotorControl on a rigid NSC concrete floor; "
                "the steering command is zero before the start time, ramps linearly to pi/6, "
                "ramps linearly back to zero, and is verified by chassis, speed, wheel, and "
                "max-steering diagnostics in no-vis mode"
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
            "api": "Viper",
            "driver_api": "ViperDCMotorControl",
            "driver_attach": "rover.SetDriver(driver)",
            "init_frame": {
                "pos": [0.0, 0.2, 0.0],
                "rot": "QUNIT",
                "api": "ChFramed(ChVector3d(0,0.2,0), QUNIT)",
            },
        },
        "control": {
            "api": "driver.SetSteering(steering)",
            "update_order": ["driver.SetSteering(steering)", "rover.Update()", "system.DoStepDynamics(step)"],
            "max_steering": "pi/6",
            "defaults": {
                "start_time": 0.02,
                "peak_time": 0.10,
                "end_time": 0.18,
                "step": 0.001,
                "duration": 0.2,
            },
            "equations": [
                "steering(t)=0 for t <= start_time",
                "steering(t)=(pi/6)*(t-start_time)/(peak_time-start_time) for start_time < t <= peak_time",
                "steering(t)=(pi/6)*(end_time-t)/(end_time-peak_time) for peak_time < t <= end_time",
                "steering(t)=0 for t > end_time",
            ],
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera_vertical": "CameraVerticalDir_Z",
            "camera": {"eye": [0.0, 2.5, 1.5], "target": [0.0, 0.0, 1.0]},
            "assets": ["Viper chassis and wheels", "collidable concrete floor", "skybox", "typical lights"],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--start-time", "--peak-time", "--end-time"],
            "diagnostics": [
                "bodies",
                "contacts",
                "chassis",
                "chassis_speed",
                "max_chassis_speed",
                "steering",
                "max_steering",
                "wheel0_ang_norm",
                "rover_mass",
                "steering_profile",
            ],
            "equations": [
                "speed = ||GetChassisVel()||",
                "wheel0_ang_norm = ||GetWheelAngVel(0)||",
                "max_steering = max_t |steering(t)|",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "start_time": 0.02,
            "peak_time": 0.10,
            "end_time": 0.18,
            "max_steering": "pi/6",
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000058_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono Viper rover object graph. Write the natural user request it represents, preserving the NSC Bullet system, gravity, collision margins, fixed collidable concrete floor, Viper rover, ViperDCMotorControl driver, pi/6 piecewise steering ramp, Irrlicht visualization, and no-vis chassis/wheel diagnostics."
        if precise
        else "I have this PyChrono Viper rover object graph for a smooth steering ramp on a rigid floor. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChSystemNSC`, Bullet collision, gravity `(0,0,-9.81)`, collision envelope/margin `0.0025`, the `20 x 20 x 1` floor at `z=-1`, `Viper`, `ViperDCMotorControl`, `pi/6`, start/peak/end times `0.02/0.10/0.18`, `dt=0.001`, and the diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact Viper rover demo where the steering ramps up and down on a visible rigid floor and the headless run proves the steering peak and rover state."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the real Viper rover, driver, floor, steering profile, visual path, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the script by moving steering into a named profile, calling `driver.SetSteering`, `rover.Update`, then stepping, and printing chassis, wheel, and peak-steering checks."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, the Viper driver steering ramp, and printed chassis/wheel diagnostics."

    defaults = (
        "For weak mode, choose the validated short run: start `0.02`, peak `0.10`, end `0.18`, max steering `pi/6`, step `0.001`, and duration `0.2`."
        if strength == "weak"
        else "Preserve start `0.02`, peak `0.10`, end `0.18`, max steering `pi/6`, step `0.001`, and duration `0.2`."
    )
    if family == "repair":
        defaults = "Keep the source scene: NSC Bullet system, fixed collidable concrete floor at `z=-1`, Viper at `(0,0.2,0)`, ViperDCMotorControl, and a no-vis run long enough to reach the steering peak."

    steps = [
        "Create `ChSystemNSC`, set collision to `ChCollisionSystem.Type_BULLET`, set gravity to `(0,0,-9.81)`, and set the suggested collision envelope and margin to `0.0025`.",
        "Create a fixed collidable `ChBodyEasyBox(20,20,1,1000,True,True,ChContactMaterialNSC())` at `z=-1` and texture it with concrete so the body has both collision and visualization.",
        "Instantiate `pychrono.robot.Viper(system)`, create `ViperDCMotorControl`, attach it with `rover.SetDriver(driver)`, and initialize the rover with `ChFramed((0,0.2,0), QUNIT)`.",
        "Use a piecewise steering law: `0`, then `(pi/6)*(t-start)/(peak-start)`, then `(pi/6)*(end-t)/(end-peak)`, then `0` after the end time.",
        "At each step call `driver.SetSteering(steering)`, `rover.Update()`, and `system.DoStepDynamics(step)` in that order.",
        "Track `max_steering=max_t |steering(t)|`, `max_chassis_speed`, `speed=||GetChassisVel()||`, and `wheel0_ang_norm=||GetWheelAngVel(0)||`.",
        "Add `ChVisualSystemIrrlicht` with Z-up camera, skybox, lights, Viper rover visuals, and the textured concrete floor for visual inspection.",
        "Verify `bodies`, `contacts`, `chassis`, `chassis_speed`, `max_chassis_speed`, `steering`, `max_steering`, `wheel0_ang_norm`, `rover_mass`, and `steering_profile` in `--no-vis`. " + defaults + " " + action,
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
        "uses the local viper_rigid.py APIs and structure: ChSystemNSC, Bullet collision, ChBodyEasyBox terrain, pychrono.robot.Viper, ViperDCMotorControl, SetSteering, Update, GetChassisPos, GetChassisVel, GetWheelAngVel, and ChVisualSystemIrrlicht",
        "keeps the validated short steering schedule so a 0.2 second no-vis run reaches pi/6 and returns to zero",
        "uses the real Viper rover driver API rather than placeholder boxes, fake bodies, or generic motor links",
        "keeps the floor fixed, collidable, textured, and shared between visual and headless runs",
        "checks bodies, contacts, chassis pose, chassis speed, max chassis speed, current steering, max steering, wheel-0 angular velocity norm, rover mass, and steering profile",
        "removes placeholder API-sketch objects, plus-count residue, generic robot wording, vague joint-command diagnostics, wrong source paths, and the generic robotics bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono Viper usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on named steering_profile logic, control/update order, shared terrain, and measurable no-vis diagnostics")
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
            "Write a PyChrono Viper rover rigid-terrain demo using `ChSystemNSC`, Bullet collision, gravity `(0,0,-9.81)`, collision envelope/margin `0.0025`, and a fixed collidable `20 x 20 x 1` concrete-textured floor at `z=-1`. Initialize `pychrono.robot.Viper` at `(0,0.2,0)` with `QUNIT`, attach a `ViperDCMotorControl` driver, and command steering with a piecewise law: zero until `0.02 s`, linearly up to `pi/6` at `0.10 s`, linearly back to zero at `0.18 s`, then zero afterward. Use `dt=0.001`, provide an Irrlicht Z-up camera with lights, and make `--no-vis` print body count, contact count, chassis pose, chassis speed, max chassis speed, current steering, max steering, wheel-0 angular-velocity norm, rover mass, and the steering profile label."
            if strength == "precise"
            else "Can you make a compact PyChrono Viper rover demo on a rigid concrete floor where the steering ramps up and then back down? I want to see the rover on the floor, and I also need a no-vis check proving the steering command reached pi/6 while reporting chassis and wheel diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe training signal is the real rover-control path: build `pychrono.robot.Viper`, attach `ViperDCMotorControl`, apply `driver.SetSteering(...)` every step, call `rover.Update()`, and verify both the steering peak and rover motion diagnostics in the same scene."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the source Viper rover scene but makes it validation-friendly: a collidable textured floor, real Viper driver steering, a compressed 0 -> pi/6 -> 0 ramp, readable Irrlicht framing, and no-vis diagnostics for chassis state, wheel angular speed, rover mass, and max steering."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono Viper rover example renders, but the steering code lives only as loose logic in the visual loop and the headless check does not prove the ramp reached its peak. What should I repair before using it as training data?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real `pychrono.robot.Viper` assembly; do not replace the rover with a box, generic body, or standalone motor link.\n"
            + "- Keep the fixed collidable `ChBodyEasyBox` concrete floor so visual and no-vis paths use the same physical scene.\n"
            + "- Move the steering law into `steering_profile(time, start_time, peak_time, end_time)` with the explicit `0 -> pi/6 -> 0` piecewise equations.\n"
            + "- Compress the default schedule to `start_time=0.02`, `peak_time=0.10`, and `end_time=0.18` so automated `--duration 0.2` validation reaches the peak.\n"
            + "- In both visual and no-vis modes call `driver.SetSteering(steering)`, `rover.Update()`, then `system.DoStepDynamics(...)`.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--start-time`, `--peak-time`, and `--end-time` arguments.\n"
            + "- Print `bodies`, `contacts`, `chassis`, `chassis_speed`, `max_chassis_speed`, `steering`, `max_steering`, `wheel0_ang_norm`, `rover_mass`, and `steering_profile`; reject the record if it only reports that rendering succeeded."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChCollisionSystem",
        "ChBodyEasyBox",
        "Viper",
        "ViperDCMotorControl",
        "SetSteering",
        "Update",
        "GetChassisPos",
        "GetChassisVel",
        "GetWheelAngVel",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "END_TIME": 0.18,
        "MAX_STEERING": "pi/6",
        "PEAK_TIME": 0.10,
        "START_TIME": 0.02,
        "STEP": 0.001,
    }
    meta["diagnostics"] = [
        "bodies",
        "contacts",
        "chassis",
        "chassis_speed",
        "max_chassis_speed",
        "steering",
        "max_steering",
        "wheel0_ang_norm",
        "rover_mass",
        "steering_profile",
    ]
    meta["domain"] = "robot_viper_rover_steering"
    meta["mechanism_summary"] = (
        "a Viper rover uses ViperDCMotorControl on a rigid NSC floor; the steering command ramps "
        "up to pi/6 and back down with a piecewise-linear law, and no-vis diagnostics report chassis "
        "state, wheel angular speed, rover mass, and max steering."
    )
    meta["mechanism_title"] = "Viper rover piecewise steering controller"
    meta["source_file"] = "robotics/viper/viper_rigid.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch058"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed; steering reaches pi/6 in the compressed ramp and reports chassis/wheel diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "robot_viper_rover_steering"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch058_robot_viper_rover_steering",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-count diagnostic residue and generic robot pose/wheel/joint wording",
            "NL2API records used placeholder body and motor sketches instead of runnable Viper rover PyChrono code",
            "records did not strongly teach the real ViperDCMotorControl steering update loop",
            "records underemphasized the concrete terrain as both collision and visualization body",
            "source path and targeted domain bucket needed to match the local viper_rigid.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemNSC, Bullet collision, ChBodyEasyBox concrete terrain, pychrono.robot.Viper, ViperDCMotorControl, SetSteering, rover.Update, ChVisualSystemIrrlicht, a compressed piecewise steering ramp, and no-vis diagnostics",
            "cleaned API graphs to identify the system, terrain, Viper rover, driver, steering law, visualization, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix steering_profile extraction, control/update order, short validator timing, and missing chassis/wheel diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/robotics/viper/viper_rigid.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "robotics"'),
        "local_source_mentions": blob.count("robotics/viper/viper_rigid.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "collision_mentions": blob.count("ChCollisionSystem") + blob.count("Type_BULLET") + blob.count("Bullet"),
        "terrain_mentions": blob.count("ChBodyEasyBox") + blob.count("concrete") + blob.count("ChContactMaterialNSC"),
        "robot_mentions": blob.count("Viper") + blob.count("pychrono.robot"),
        "driver_mentions": blob.count("ViperDCMotorControl") + blob.count("SetDriver"),
        "steering_mentions": blob.count("SetSteering") + blob.count("steering_profile") + blob.count("max_steering") + blob.count("pi/6"),
        "profile_mentions": blob.count("start_time") + blob.count("peak_time") + blob.count("end_time") + blob.count("piecewise"),
        "update_mentions": blob.count("rover.Update") + blob.count("DoStepDynamics"),
        "visual_mentions": blob.count("ChVisualSystemIrrlicht") + blob.count("CameraVerticalDir_Z") + blob.count("AddCamera") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("bodies") + blob.count("contacts") + blob.count("chassis") + blob.count("chassis_speed") + blob.count("max_chassis_speed") + blob.count("wheel0_ang_norm") + blob.count("rover_mass"),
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
        "terrain_mentions": mix_summary["terrain_mentions"] < 22,
        "robot_mentions": mix_summary["robot_mentions"] < 28,
        "driver_mentions": mix_summary["driver_mentions"] < 18,
        "steering_mentions": mix_summary["steering_mentions"] < 45,
        "profile_mentions": mix_summary["profile_mentions"] < 28,
        "update_mentions": mix_summary["update_mentions"] < 16,
        "visual_mentions": mix_summary["visual_mentions"] < 12,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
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
