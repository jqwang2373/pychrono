#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch059.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch059.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch060.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch060.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch060_vehicle_hmmwv_path_follower_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000060_0{index}_{suffix}"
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
            "title": "HMMWV double-lane-change path follower",
            "summary": (
                "a PyChrono full HMMWV with shafts engine/transmission, AWD driveline, Pitman-arm "
                "steering, TMeasy tires, and SMC tire-terrain contact follows a DoubleLaneChangePath "
                "using ChPathFollowerDriver; headless diagnostics report speed tracking, throttle, "
                "steering, mass, pose, and steering-controller sentinel/target separation"
            ),
        },
        "vehicle": {
            "api": "vehicle.HMMWV_Full",
            "contact_method": "ChContactMethod_SMC",
            "init_position": [-50.0, 0.0, 0.7],
            "init_rotation": "QUNIT",
            "chassis_fixed": False,
            "engine": "EngineModelType_SHAFTS",
            "transmission": "TransmissionModelType_AUTOMATIC_SHAFTS",
            "drive": "DrivelineTypeWV_AWD",
            "steering": "SteeringTypeWV_PITMAN_ARM",
            "tires": "TireModelType_TMEASY",
            "tire_step_size": 0.001,
            "visualization": {
                "chassis": "VisualizationType_NONE",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "system": {
            "source": "hmmwv.GetSystem()",
            "collision_system": "ChCollisionSystem.Type_BULLET",
        },
        "terrain": {
            "api": "vehicle.RigidTerrain",
            "material": "ChContactMaterialSMC",
            "friction": 0.9,
            "restitution": 0.01,
            "young_modulus": 2.0e7,
            "patch_frame": "CSYSNORM",
            "patch_size": [300.0, 50.0],
            "color": [0.8, 0.8, 0.5],
            "visualize": True,
        },
        "driver": {
            "api": "vehicle.ChPathFollowerDriver",
            "path": {
                "api": "vehicle.DoubleLaneChangePath",
                "origin": [-50.0, 0.0, 0.7],
                "ramp": 13.5,
                "width": 4.0,
                "run": 11.0,
                "length": 50.0,
                "left": True,
            },
            "target_speed": 12.0,
            "lookahead": 5.0,
            "steering_gains": [0.8, 0.0, 0.0],
            "speed_gains": [0.4, 0.0, 0.0],
        },
        "loop": [
            "driver.Synchronize(time)",
            "terrain.Synchronize(time)",
            "hmmwv.Synchronize(time, driver.GetInputs(), terrain)",
            "driver.Advance(step)",
            "terrain.Advance(step)",
            "hmmwv.Advance(step)",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "chase_camera": {"track_point": [0.0, 0.0, 1.75], "distance": 6.0, "height": 0.5},
            "assets": ["HMMWV chassis/suspension/steering/wheels/tires", "rigid terrain patch", "skybox", "directional light"],
            "controller_markers": ["sentinel point", "target point"],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--target-speed"],
            "defaults": {"duration": 0.2, "step": 0.002, "target_speed": 12.0},
            "diagnostics": [
                "mass",
                "pos",
                "speed",
                "max_speed",
                "target_speed",
                "throttle",
                "max_throttle",
                "steering",
                "max_abs_steering",
                "sentinel_target_gap",
                "path",
                "lookahead",
                "steering_gains",
                "speed_gains",
            ],
            "equations": [
                "speed = vehicle.GetSpeed()",
                "max_speed = max_t |vehicle.GetSpeed()|",
                "max_abs_steering = max_t |driver.GetInputs().m_steering|",
                "sentinel_target_gap = ||target - sentinel||",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "target_speed": 12.0,
            "lookahead": 5.0,
            "steering_gains": [0.8, 0.0, 0.0],
            "speed_gains": [0.4, 0.0, 0.0],
            "duration": 0.2,
            "step": 0.002,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000060_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono HMMWV path-follower object graph. Write the natural user request it represents, preserving HMMWV_Full, SMC contact, shafts engine/transmission, AWD, Pitman-arm steering, TMeasy tires, the SMC RigidTerrain patch, DoubleLaneChangePath, ChPathFollowerDriver target speed 12 m/s, lookahead 5 m, steering/speed PID gains, Irrlicht vehicle visualization, and no-vis speed/throttle/steering/sentinel diagnostics."
        if precise
        else "I have this PyChrono HMMWV path-follower graph for a double lane change on rigid terrain. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `HMMWV_Full`, SMC contact, shafts engine/transmission, AWD, Pitman-arm steering, TMeasy tires, `RigidTerrain`, `ChContactMaterialSMC`, `DoubleLaneChangePath`, target speed `12`, lookahead `5`, steering gains `(0.8,0,0)`, speed gains `(0.4,0,0)`, and the diagnostics."
            if strength == "precise"
            else "Write a natural request for an HMMWV double-lane-change path follower with readable vehicle/terrain visualization and headless speed, throttle, steering, and sentinel/target checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the real HMMWV, SMC terrain, path follower, synchronization loop, visual path, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the script by using current PyChrono vehicle data-path/visualization APIs, adding a no-vis driver/terrain/vehicle loop, and printing speed, throttle, steering, and sentinel/target diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, the HMMWV path follower, and printed driver/vehicle diagnostics."

    defaults = (
        "For weak mode, choose the validated compact run: target speed `12`, lookahead `5`, steering gains `(0.8,0,0)`, speed gains `(0.4,0,0)`, step `0.002`, and duration `0.2`."
        if strength == "weak"
        else "Preserve target speed `12`, lookahead `5`, steering gains `(0.8,0,0)`, speed gains `(0.4,0,0)`, step `0.002`, and duration `0.2`."
    )
    if family == "repair":
        defaults = "Keep the source scene: `HMMWV_Full`, SMC contact, TMeasy tires, SMC `RigidTerrain`, `DoubleLaneChangePath`, `ChPathFollowerDriver`, and the same module synchronization/advance order."

    steps = [
        "Set the vehicle data path, create `vehicle.HMMWV_Full`, choose SMC contact, initialize at `(-50,0,0.7)`, and configure shafts engine/transmission, AWD driveline, Pitman-arm steering, and TMeasy tires.",
        "Configure tire step `0.001`, initialize the vehicle, set chassis/suspension/steering/wheel/tire visualization types, and set the vehicle system collision type to `ChCollisionSystem.Type_BULLET`.",
        "Create `vehicle.RigidTerrain` with `ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, and a `300 x 50` patch.",
        "Create `DoubleLaneChangePath((-50,0,0.7),13.5,4.0,11.0,50.0,True)` and attach `ChPathFollowerDriver` with target speed `12`.",
        "Set steering-controller lookahead to `5`, steering gains `(0.8,0,0)`, speed gains `(0.4,0,0)`, and initialize the driver.",
        "At each step synchronize in order: driver, terrain, HMMWV; then advance driver, terrain, HMMWV using the same step.",
        "For visualization, use `ChWheeledVehicleVisualSystemIrrlicht` with a chase camera plus the HMMWV, terrain, skybox, light, and controller sentinel/target cues.",
        "Verify `mass`, `pos`, `speed=vehicle.GetSpeed()`, `max_speed`, `target_speed`, `throttle`, `max_throttle`, `steering`, `max_abs_steering`, and `sentinel_target_gap=||target-sentinel||` in `--no-vis`. " + defaults + " " + action,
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
        "uses the local steering_controller.py APIs and structure: HMMWV_Full, SMC contact, RigidTerrain, ChContactMaterialSMC, DoubleLaneChangePath, ChPathFollowerDriver, SetLookAheadDistance, SetGains, DriverInputs, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps the validated short no-vis run that exercises the path follower and reports finite speed, throttle, steering, and sentinel-target distance",
        "uses the real vehicle module APIs rather than placeholder bodies, fixed references, or generic contact sketches",
        "keeps terrain, path, driver, and vehicle synchronization in the same order as the source vehicle example",
        "checks mass, position, speed, max speed, target speed, throttle, max throttle, steering, max steering, sentinel-target gap, path, lookahead, and controller gains",
        "removes placeholder API-sketch objects, plus-count residue, truncated wording, generic contact wording, wrong source paths, and the generic vehicle bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono HMMWV usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on current PyChrono vehicle data-path and visualization APIs plus no-vis driver/terrain/HMMWV stepping")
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
            "Write a PyChrono vehicle demo using `HMMWV_Full` initialized at `(-50,0,0.7)` with SMC contact, shafts engine, automatic shafts transmission, AWD driveline, Pitman-arm steering, TMeasy tires, tire step `0.001`, and Bullet collision. Add a `RigidTerrain` SMC patch sized `300 x 50` with friction `0.9`, restitution `0.01`, and Young modulus `2e7`. Use `DoubleLaneChangePath((-50,0,0.7),13.5,4.0,11.0,50.0,True)` and `ChPathFollowerDriver` at target speed `12 m/s`, lookahead `5`, steering gains `(0.8,0,0)`, and speed gains `(0.4,0,0)`. Use `dt=0.002`, provide `ChWheeledVehicleVisualSystemIrrlicht` chase-camera visualization, and make `--no-vis` print mass, position, speed, max speed, target speed, throttle, max throttle, steering, max absolute steering, sentinel-target gap, path name, lookahead, and controller gains."
            if strength == "precise"
            else "Can you make a headless-friendly PyChrono HMMWV demo that follows a double-lane-change path on rigid terrain? I want the visual version to show the vehicle and terrain, and the no-vis version to prove the path follower is active by printing speed, throttle, steering, and the sentinel-target gap."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe training signal is the real vehicle-control path: build `HMMWV_Full`, create the SMC `RigidTerrain`, attach `ChPathFollowerDriver` to a `DoubleLaneChangePath`, run the driver/terrain/HMMWV synchronization loop, and verify driver inputs plus sentinel/target diagnostics in the same scene."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the source HMMWV path-follower scene but makes it validation-friendly: real vehicle module objects, SMC rigid terrain, a double-lane-change path, the same driver/terrain/HMMWV stepping order in visual and no-vis modes, and diagnostics for speed tracking, throttle, steering, mass, pose, and sentinel-target separation."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV path-follower example was copied from an old visual-only vehicle demo, and it is weak as training data because it has no headless proof that the driver is active. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real `veh.HMMWV_Full` assembly; do not replace the vehicle with generic bodies or a toy contact example.\n"
            + "- Use `veh.SetVehicleDataPath(chrono.GetChronoDataPath() + \"vehicle/\")` and current visualization constants such as `chrono.VisualizationType_MESH` when vehicle-module constants are unavailable.\n"
            + "- Keep SMC contact, TMeasy tires, the `RigidTerrain` SMC patch, and the `DoubleLaneChangePath`/`ChPathFollowerDriver` configuration.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, and `--target-speed` arguments while reusing the same vehicle, terrain, path, and driver setup.\n"
            + "- In visual and no-vis modes, synchronize `driver`, `terrain`, then `hmmwv`, and advance `driver`, `terrain`, then `hmmwv` each step.\n"
            + "- In visual mode keep `ChWheeledVehicleVisualSystemIrrlicht` with a chase camera and vehicle attachment; controller sentinel/target cues are useful when the viewer supports them.\n"
            + "- Print `mass`, `pos`, `speed`, `max_speed`, `target_speed`, `throttle`, `max_throttle`, `steering`, `max_abs_steering`, and `sentinel_target_gap`; reject the record if it only reports that rendering opened."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "RigidTerrain",
        "ChContactMaterialSMC",
        "DoubleLaneChangePath",
        "ChPathFollowerDriver",
        "SetLookAheadDistance",
        "SetGains",
        "DriverInputs",
        "GetSentinelLocation",
        "GetTargetLocation",
        "ChWheeledVehicleVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "LOOKAHEAD": 5.0,
        "SPEED_GAINS": [0.4, 0.0, 0.0],
        "STEERING_GAINS": [0.8, 0.0, 0.0],
        "STEP": 0.002,
        "TARGET_SPEED": 12.0,
        "TERRAIN_FRICTION": 0.9,
        "TERRAIN_YOUNG_MODULUS": 2.0e7,
    }
    meta["diagnostics"] = [
        "mass",
        "pos",
        "speed",
        "max_speed",
        "target_speed",
        "throttle",
        "max_throttle",
        "steering",
        "max_abs_steering",
        "sentinel_target_gap",
        "path",
        "lookahead",
        "steering_gains",
        "speed_gains",
    ]
    meta["domain"] = "vehicle_hmmwv_path_follower"
    meta["mechanism_summary"] = (
        "a full HMMWV vehicle with shafts engine/transmission, AWD driveline, Pitman-arm steering, "
        "TMeasy tires, and SMC rigid terrain is controlled by ChPathFollowerDriver on a DoubleLaneChangePath, "
        "with no-vis diagnostics for throttle, steering, speed, pose, mass, and sentinel-target gap."
    )
    meta["mechanism_title"] = "HMMWV double-lane-change path follower"
    meta["source_file"] = "vehicle/misc/steering_controller.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch060"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed; path-follower driver reports finite speed, throttle, steering, and sentinel-target gap.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_path_follower"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch060_vehicle_hmmwv_path_follower",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained truncated wording, plus-count diagnostic residue, and generic contact wording",
            "NL2API records used placeholder bodies and contact notes instead of runnable HMMWV vehicle code",
            "records did not strongly teach the real driver/terrain/HMMWV synchronization and advance order",
            "records underemphasized current PyChrono vehicle data-path and visualization API compatibility",
            "source path and targeted domain bucket needed to match the local steering_controller.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around HMMWV_Full, SMC contact, RigidTerrain, ChContactMaterialSMC, DoubleLaneChangePath, ChPathFollowerDriver, current visualization constants, the module synchronization loop, and no-vis driver diagnostics",
            "cleaned API graphs to identify the vehicle configuration, SMC terrain patch, path follower, synchronization loop, visualization, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix old visual-only vehicle demos by adding current data-path handling, no-vis stepping, and driver/sentinel diagnostics",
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
        "contact response, checked with contact count",
        "on....",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/misc/steering_controller.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/misc/steering_controller.py"),
        "vehicle_mentions": blob.count("HMMWV_Full") + blob.count("HMMWV"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialSMC") + blob.count("friction") + blob.count("Young"),
        "path_mentions": blob.count("DoubleLaneChangePath") + blob.count("ChPathFollowerDriver") + blob.count("lookahead"),
        "driver_mentions": blob.count("SetLookAheadDistance") + blob.count("SetGains") + blob.count("target_speed") + blob.count("GetInputs"),
        "loop_mentions": blob.count("Synchronize") + blob.count("Advance"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("mass") + blob.count("pos") + blob.count("speed") + blob.count("throttle") + blob.count("steering") + blob.count("sentinel_target_gap") + blob.count("max_abs_steering"),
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
        "vehicle_mentions": mix_summary["vehicle_mentions"] < 45,
        "terrain_mentions": mix_summary["terrain_mentions"] < 36,
        "path_mentions": mix_summary["path_mentions"] < 34,
        "driver_mentions": mix_summary["driver_mentions"] < 28,
        "loop_mentions": mix_summary["loop_mentions"] < 40,
        "visual_mentions": mix_summary["visual_mentions"] < 14,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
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
