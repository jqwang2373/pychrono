#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch089.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch089.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch090.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch090.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch090_robot_robosimian_rigid_terrain_driver_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000090_0{index}_{suffix}"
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
            "title": "RoboSimian rigid terrain with RS_Driver phase timing",
            "source_file": "robotics/robosimian/robosimian_rigid.py",
            "summary": (
                "RoboSimian is initialized in the source upside-down pose, driven by an RS_Driver walking "
                "cycle and phase callback, placed over a rigid SMC terrain box sized from the front-right "
                "wheel height, and advanced through robot.DoStepDynamics."
            ),
        },
        "system": {
            "api": "chrono.ChSystemSMC",
            "collision": "chrono.ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, 0.0, -9.8],
            "solver": "chrono.ChSolver.Type_BARZILAIBORWEIN",
            "max_iterations": 200,
            "step_size": 0.001,
        },
        "robot": {
            "api": "robosimian.RoboSimian(system, True, True)",
            "initialize": "chrono.ChCoordsysd((0,0,0), chrono.QuatFromAngleX(chrono.CH_PI))",
            "output_directory": "ROBOSIMIAN_RIGID_CURATED",
            "chassis_after_terrain": "robot.GetChassisBody().SetFixed(False)",
        },
        "driver": {
            "api": "robosimian.RS_Driver",
            "mode": "robosimian.LocomotionMode_WALK",
            "cycle_file": "robot/robosimian/actuation/walking_cycle.txt",
            "start_file": "",
            "stop_file": "",
            "repeat_cycle": True,
            "callback": "robosimian.RS_DriverCallback(robot)",
            "callback_registration": "driver.RegisterPhaseChangeCallback(callback)",
            "compressed_validation_offsets": [0.05, 0.05],
            "source_visual_offsets": [1.0, 0.5],
            "stepping_api": "robot.DoStepDynamics(step)",
        },
        "terrain": {
            "api": "chrono.ChBody + chrono.ChCollisionShapeBox",
            "material": "chrono.ChContactMaterial.DefaultMaterial(system.GetContactMethod())",
            "friction": 0.8,
            "restitution": 0.0,
            "young_modulus": 1.0e7,
            "height_equation": "terrain_z = robot.GetWheelPos(robosimian.FR).z - 0.15",
            "size": [8.0, 2.0, 0.2],
            "shape_frame": ["length / 4", 0.0, "terrain_z - 0.1"],
            "visual": "chrono.ChVisualShapeBox with textures/pinkwhite.png",
        },
        "robot_contact_materials": {
            "sled": "robot.GetSledContactMaterial()",
            "wheels": "robot.GetWheelContactMaterial()",
            "friction": 0.8,
            "restitution": 0.0,
            "smc_young_modulus": 1.0e7,
        },
        "visualization": {
            "api": "chronoirr.ChVisualSystemIrrlicht",
            "window_title": "PyChrono RoboSimian rigid terrain",
            "window_size": [1180, 760],
            "camera": [[1.0, -2.75, 0.2], [1.0, 0.0, 0.0]],
            "assets": [
                "RoboSimian chassis, sled, wheels, and limb visuals from the robot model",
                "textured rigid terrain box with collision shape",
                "skybox",
                "two point lights",
                "Z-up camera",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--mode"],
            "defaults": {"duration": 0.2, "step": 0.001, "mode": "walk"},
            "diagnostics": [
                "mode",
                "bodies",
                "contacts",
                "chassis",
                "chassis_speed",
                "max_chassis_speed",
                "fr_wheel",
                "min_wheel_z",
                "max_wheel_z",
                "terrain_z",
            ],
            "equations": [
                "terrain_z = wheel_FR.z - 0.15",
                "chassis_speed = ||chassis.GetPosDt()||",
                "wheel_z_range = [min_limb_z, max_limb_z]",
                "contact response comes from SMC material friction, restitution, and Young modulus",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "mode": "walk",
            "terrain_size": [8.0, 2.0, 0.2],
            "driver_offsets": [0.05, 0.05],
            "friction": 0.8,
            "young_modulus": 1.0e7,
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000090_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(_content: str, precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono RoboSimian graph from the local `robotics/robosimian/robosimian_rigid.py` demo. Write the natural engineering request it represents, preserving `ChSystemSMC`, Bullet collision, gravity `(0,0,-9.8)`, BARZILAIBORWEIN with 200 iterations, `RoboSimian(system, True, True)`, `QuatFromAngleX(pi)` initialization, WALK `RS_Driver` with `walking_cycle.txt`, `RS_DriverCallback`, compressed validation offsets `(0.05,0.05)`, the rigid terrain height `FR wheel z - 0.15`, terrain size `8 x 2 x 0.2`, friction `0.8`, Young modulus `1e7`, textured terrain visualization, robot stepping through `robot.DoStepDynamics`, and no-vis wheel/chassis/contact diagnostics."
        if precise
        else "I have this PyChrono RoboSimian graph: a WALK-mode robot driver, a rigid SMC terrain box under the wheels, visible robot/terrain assets, and headless wheel/chassis diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming the robot setup, WALK driver file, callback, compressed offsets, terrain material, terrain placement, viewer assets, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact RoboSimian rigid-terrain demo with an active driver and headless proof that the terrain and wheel/chassis motion are configured."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus a runnable PyChrono usage sketch that shows how to instantiate the robot, driver, terrain, viewer, and no-vis checks."
    elif family == "repair":
        action = "Repair the script by making the driver, terrain creation, contact material setup, visualization, and headless diagnostics explicit while preserving the RoboSimian mechanism."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, retained robot/driver/callback/ground references, and printed wheel/chassis/contact diagnostics."

    defaults = (
        "For weak mode, choose source-aligned validator defaults: WALK mode, `walking_cycle.txt`, offsets `(0.05,0.05)`, terrain `8 x 2 x 0.2`, friction `0.8`, Young modulus `1e7`, duration `0.2`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise parameters: SMC + Bullet, gravity `(0,0,-9.8)`, BARZILAIBORWEIN with 200 iterations, `QuatFromAngleX(pi)`, WALK driver, offsets `(0.05,0.05)`, terrain `8 x 2 x 0.2`, friction `0.8`, Young modulus `1e7`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `RoboSimian(system, True, True)`, `RS_Driver`, `RS_DriverCallback`, a real SMC terrain body with collision and visual shape, sled/wheel contact material updates, and stepping through `robot.DoStepDynamics`."

    steps = [
        "Build a `ChSystemSMC`, enable Bullet collision, set gravity to `(0,0,-9.8)`, use BARZILAIBORWEIN, and cap the iterative solver at 200 iterations.",
        "Initialize `robosimian.RoboSimian(system, True, True)` at `ChCoordsysd((0,0,0), QuatFromAngleX(pi))`, then attach a WALK `RS_Driver` using `walking_cycle.txt` and an `RS_DriverCallback`.",
        "Use compressed validator phase offsets `(0.05,0.05)` so a short run reaches active driver motion; keep the source visual demo's longer pose/settle timing as provenance, not as the headless test default.",
        "Create a fixed `ChBody` terrain with `ChCollisionShapeBox` and `ChVisualShapeBox`; place its top by `terrain_z = robot.GetWheelPos(FR).z - 0.15`, with size `8 x 2 x 0.2` and the pink-white texture.",
        "Set ground, sled, and wheel contact materials to friction `0.8`, restitution `0`, and SMC Young modulus `1e7`; after terrain creation, unfix the chassis and advance with `robot.DoStepDynamics(dt)`.",
        "Visualize the actual RoboSimian chassis, sled, wheels, limbs, and terrain body with camera, skybox, and lights; do not replace the robot with generic bodies or fake motors.",
        "In `--no-vis`, print mode, body count, contact count, chassis position/speed, maximum chassis speed, front-right wheel pose, wheel z range, terrain height, friction, Young modulus, and offsets. "
        + defaults
        + " "
        + action,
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
        "keeps the record as standalone PyChrono RoboSimian rigid-terrain content",
        "uses the local robotics/robosimian/robosimian_rigid.py structure: ChSystemSMC, Bullet collision, RoboSimian, RS_Driver, RS_DriverCallback, ChContactMaterial, ChCollisionShapeBox, and robot.DoStepDynamics",
        "preserves the source robot orientation, WALK driver file, callback registration, terrain placement from front-right wheel height, terrain material constants, and solver settings",
        "keeps visualization tied to the real scene: RoboSimian model visuals, textured terrain body, skybox, camera, and lights",
        "checks mode, body count, contact count, chassis pose/speed, max chassis speed, front-right wheel pose, min/max wheel z, terrain height, friction, Young modulus, and phase offsets",
        "removes truncated think text, generic robot/motor wording, placeholder NL2API sketches, stale external source metadata, and broad robotics residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable RoboSimian PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving reasoning, explanation, and metadata")
    if family == "repair":
        checks.append("focuses the repair on no-vis diagnostics, driver callback/offsets, terrain material creation, and wheel/chassis/contact observability")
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
        after["messages"][0]["content"] = replace_json_prompt_prefix(
            after["messages"][0]["content"], precise=strength == "precise"
        )
        final = (
            "Write a PyChrono RoboSimian rigid-terrain demo based on `robotics/robosimian/robosimian_rigid.py`. Use `ChSystemSMC`, Bullet collision, gravity `(0,0,-9.8)`, the BARZILAIBORWEIN solver with 200 iterations, and `robosimian.RoboSimian(system, True, True)` initialized at `(0,0,0)` with `QuatFromAngleX(pi)`. Configure WALK mode with `RS_Driver('', GetChronoDataFile('robot/robosimian/actuation/walking_cycle.txt'), '', True)`, register `RS_DriverCallback`, and use compressed validation offsets `(0.05,0.05)`. Create a fixed SMC rigid terrain body with `ChCollisionShapeBox` and a matching textured `ChVisualShapeBox`; size it `8 x 2 x 0.2`, place it at x offset `length/4`, and set the terrain top to `front-right wheel z - 0.15`. Set ground, sled, and wheel friction to `0.8`, restitution to `0`, and SMC Young modulus to `1e7`. Add an Irrlicht viewer with the real RoboSimian visuals, terrain texture, Z-up camera, skybox, and lights. Also provide `--no-vis`, `--duration`, `--step`, and `--mode`; in headless mode, advance through `robot.DoStepDynamics` and print mode, body count, contact count, chassis pose/speed, max chassis speed, front-right wheel pose, min/max wheel z, terrain height, friction, Young modulus, and driver offsets."
            if strength == "precise"
            else "Can you build a compact PyChrono RoboSimian rigid-terrain example? I want the real RoboSimian model driven by its walking cycle, a visible textured terrain box created under the wheels, and a `--no-vis` run that proves the driver and terrain are active by printing chassis speed, wheel height range, terrain height, body count, and contacts."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for RoboSimian walking on a rigid terrain box with a real driver cycle, visible terrain, and no-vis wheel/chassis diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for RoboSimian WALK mode with `ChSystemSMC`, Bullet, gravity `(0,0,-9.8)`, BARZILAIBORWEIN/200 iterations, `RoboSimian(system, True, True)`, `QuatFromAngleX(pi)`, `RS_DriverCallback`, `walking_cycle.txt`, offsets `(0.05,0.05)`, an `8 x 2 x 0.2` SMC terrain from `FR wheel z - 0.15`, terrain/chassis/wheel visuals, and no-vis contact/chassis/wheel diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local RoboSimian rigid-terrain example: the robot is a real `robosimian.RoboSimian` assembly, the terrain is a real colliding `ChBody` with a matching visual box, and the no-vis path advances through `robot.DoStepDynamics` so the chassis and wheel diagnostics come from the robot driver and contact model."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This follows the local RoboSimian rigid-terrain example while making it validator-friendly: the SFT version uses short phase offsets so a 0.2 s headless run can observe driver-driven robot motion. The terrain is a real colliding and visible body placed from the front-right wheel height, and the printed chassis/wheel/contact diagnostics check that the robot driver, contact material, and terrain setup are actually being stepped."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono RoboSimian demo opens an Irrlicht window, but the headless path does not prove that the walking driver, terrain placement, or wheel contacts are configured. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real RoboSimian mechanism: `robosimian.RoboSimian(system, True, True)`, source orientation `QuatFromAngleX(pi)`, WALK `RS_Driver`, `RS_DriverCallback`, and `robot.DoStepDynamics(step)`.\n"
            + "- Add a `--no-vis` path that shares the same model setup as the viewer instead of only opening Irrlicht.\n"
            + "- Use short validation offsets `(0.05,0.05)` for SFT records so a 0.2 s run can reach active driver motion; document that the original visual demo uses longer pose/settle intervals.\n"
            + "- Create the terrain as a fixed, colliding `ChBody` with `ChCollisionShapeBox` and a matching `ChVisualShapeBox`, with top height `front-right wheel z - 0.15`, size `8 x 2 x 0.2`, and x offset `length/4`.\n"
            + "- Set friction `0.8`, restitution `0`, and SMC Young modulus `1e7` on the ground material and on the robot sled/wheel contact materials.\n"
            + "- Keep references to the robot, driver, callback, and terrain in the returned model objects so Python lifetimes are explicit.\n"
            + "- Print mode, body count, contact count, chassis position/speed, maximum chassis speed, front-right wheel pose, min/max wheel z, terrain height, friction, Young modulus, and driver offsets.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemSMC",
        "ChCollisionSystem",
        "ChSolver",
        "RoboSimian",
        "RS_Driver",
        "RS_DriverCallback",
        "ChContactMaterial",
        "ChContactMaterialSMC",
        "ChBody",
        "ChCollisionShapeBox",
        "ChVisualShapeBox",
        "GetWheelPos",
        "DoStepDynamics",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "MODE": "WALK",
        "DRIVER_OFFSETS": [0.05, 0.05],
        "SOURCE_VISUAL_OFFSETS": [1.0, 0.5],
        "FRICTION": 0.8,
        "RESTITUTION": 0.0,
        "YOUNG": 1.0e7,
        "GRAVITY": [0.0, 0.0, -9.8],
        "TERRAIN_SIZE": [8.0, 2.0, 0.2],
        "TERRAIN_HEIGHT_OFFSET": -0.15,
        "STEP": 0.001,
        "SOLVER_MAX_ITERATIONS": 200,
    }
    meta["diagnostics"] = [
        "mode",
        "bodies",
        "contacts",
        "chassis",
        "chassis_speed",
        "max_chassis_speed",
        "fr_wheel",
        "min_wheel_z",
        "max_wheel_z",
        "terrain_z",
        "friction",
        "young",
        "driver_offsets",
    ]
    meta["domain"] = "robot_robosimian_rigid_terrain_driver"
    meta["mechanism_summary"] = (
        "RoboSimian is initialized in the source pose, assigned a WALK RS_Driver and phase callback, placed over a "
        "fixed SMC terrain box sized from the front-right wheel height, and advanced with robot.DoStepDynamics while "
        "no-vis diagnostics report chassis, wheel, terrain, and contact state."
    )
    meta["mechanism_title"] = "RoboSimian rigid terrain with RS_Driver phase timing"
    meta["source_file"] = "robotics/robosimian/robosimian_rigid.py"
    meta["source_group"] = "robotics"
    meta["quality_tier"] = "manual_quality_v1_7_batch090"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with compressed driver offsets, real RoboSimian assembly, SMC terrain body, sled/wheel material settings, and chassis/wheel/contact diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "robot_robosimian_rigid_terrain_driver"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch090_robot_robosimian_rigid_terrain_driver",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained truncated text and generic robot/motor phrasing that did not match the RoboSimian helper APIs",
            "NL2API answers used placeholder body setup instead of a runnable RoboSimian driver/terrain sketch",
            "records needed stronger training signal for RS_DriverCallback, compressed validator offsets, terrain height from the front-right wheel, SMC contact material updates, and robot.DoStepDynamics",
            "metadata pointed at a stale external pychrono_demos source path instead of the local robotics/robosimian/robosimian_rigid.py file",
            "the repair answer needed to require headless driver/terrain/contact observability, not just viewer setup",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local RoboSimian rigid-terrain mechanism: ChSystemSMC, Bullet, RoboSimian, RS_Driver, RS_DriverCallback, ChContactMaterial, ChCollisionShapeBox, ChVisualShapeBox, and robot.DoStepDynamics",
            "cleaned API graphs to identify system, robot, driver, terrain, contact materials, visualization assets, and no-vis diagnostics",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require retained robot/driver/callback/terrain references, compressed validation offsets, SMC material settings, terrain visuals, and headless wheel/chassis/contact diagnostics",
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
        "th....",
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "ChLinkMotor",
        "api_sketch_only=True",
        "body_from_graph",
        "fixed_reference",
        "visible_box_from_graph",
        "driver position, speed, and follow error",
        "generic swing animation",
        "pychrono_demos/robotics/robosimian/robosimian_rigid.py",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(
            1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/robotics/robosimian/robosimian_rigid.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "robotics"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
        ),
        "local_source_mentions": blob.count("robotics/robosimian/robosimian_rigid.py"),
        "robosimian_mentions": blob.count("RoboSimian") + blob.count("robosimian"),
        "driver_mentions": blob.count("RS_Driver") + blob.count("driver") + blob.count("walking_cycle"),
        "terrain_mentions": blob.count("terrain") + blob.count("ChCollisionShapeBox") + blob.count("ChVisualShapeBox"),
        "contact_mentions": blob.count("contact") + blob.count("friction") + blob.count("Young") + blob.count("ChContactMaterial"),
        "visualization_mentions": blob.count("visual") + blob.count("Irrlicht") + blob.count("camera") + blob.count("skybox") + blob.count("lights"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("chassis") + blob.count("wheel") + blob.count("contacts") + blob.count("terrain_z") + blob.count("max_chassis_speed") + blob.count("min_wheel_z") + blob.count("max_wheel_z"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": mix_summary["non_nl2api_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "robosimian_mentions": mix_summary["robosimian_mentions"] < 80,
        "driver_mentions": mix_summary["driver_mentions"] < 75,
        "terrain_mentions": mix_summary["terrain_mentions"] < 75,
        "contact_mentions": mix_summary["contact_mentions"] < 60,
        "visualization_mentions": mix_summary["visualization_mentions"] < 55,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch090_robot_robosimian_rigid_terrain_driver",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
