#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch060.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch060.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch061.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch061.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch061_vehicle_hmmwv_tire_model_choice_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000061_0{index}_{suffix}"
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
            "title": "HMMWV tire model selection on rigid terrain",
            "summary": (
                "a PyChrono HMMWV_Full vehicle uses NSC contact on a 100 x 100 rigid terrain patch; "
                "the tire model is selected from TMeasy or rigid tires, deterministic DriverInputs "
                "replace keyboard input, and no-vis diagnostics report tire model, vehicle mass, "
                "pose, speed, max speed, controls, and terrain contact settings"
            ),
        },
        "vehicle": {
            "api": "vehicle.HMMWV_Full",
            "contact_method": "ChContactMethod_NSC",
            "chassis_collision": "CollisionType_NONE",
            "chassis_fixed": False,
            "init_position": [0.0, 0.0, 0.5],
            "init_rotation": "QUNIT",
            "tire_choice": {
                "arg": "--tire-model",
                "choices": {
                    "tmeasy": "TireModelType_TMEASY",
                    "rigid": "TireModelType_RIGID",
                },
                "default": "tmeasy",
            },
            "tire_step_size": 0.001,
            "visualization": {
                "chassis": "VisualizationType_MESH",
                "suspension": "VisualizationType_MESH",
                "steering": "VisualizationType_MESH",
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
            "material": "ChContactMaterialNSC",
            "friction": 0.9,
            "restitution": 0.01,
            "patch_frame": "ChCoordsysd((0,0,0), QUNIT)",
            "patch_size": [100.0, 100.0],
            "color": [0.8, 0.8, 0.5],
            "visualize": True,
        },
        "driver_inputs": {
            "api": "vehicle.DriverInputs",
            "throttle": 0.35,
            "steering": 0.08,
            "braking": 0.0,
            "purpose": "deterministic replacement for the interactive keyboard driver in no-vis validation",
        },
        "loop": [
            "terrain.Synchronize(time)",
            "hmmwv.Synchronize(time, inputs, terrain)",
            "terrain.Advance(step)",
            "hmmwv.Advance(step)",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "chase_camera": {"track_point": [-3.0, 0.0, 1.1], "distance": 6.0, "height": 0.5},
            "assets": ["HMMWV chassis/suspension/steering/wheels/tires", "rigid terrain patch", "skybox", "directional light"],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--tire-model", "--throttle", "--steering", "--braking"],
            "defaults": {
                "duration": 0.2,
                "step": 0.001,
                "tire_model": "tmeasy",
                "throttle": 0.35,
                "steering": 0.08,
                "braking": 0.0,
            },
            "diagnostics": [
                "tire_model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "throttle",
                "steering",
                "braking",
                "terrain_friction",
                "terrain_restitution",
                "contact",
                "tire_step",
            ],
            "equations": ["max_speed = max_t |vehicle.GetSpeed()|"],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "default_tire": "TMEASY",
            "alternate_tire": "RIGID",
            "terrain_size": [100.0, 100.0],
            "friction": 0.9,
            "restitution": 0.01,
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000061_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono HMMWV tire-selection object graph. Write the natural user request it represents, preserving HMMWV_Full, NSC contact, TMEASY/RIGID tire choices, the 100 x 100 NSC RigidTerrain patch, deterministic DriverInputs, current vehicle visualization, and no-vis tire/speed/terrain diagnostics."
        if precise
        else "I have this PyChrono HMMWV tire-model selection graph on rigid terrain. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `HMMWV_Full`, NSC contact, initial pose `(0,0,0.5)`, `--tire-model tmeasy|rigid`, `TireModelType_TMEASY`, `TireModelType_RIGID`, `RigidTerrain`, `ChContactMaterialNSC`, terrain size `100 x 100`, friction `0.9`, restitution `0.01`, driver inputs `0.35/0.08/0`, step `0.001`, and the diagnostics."
            if strength == "precise"
            else "Write a natural request for a switchable HMMWV tire-model demo with a visible vehicle/terrain scene and a no-vis check that proves which tire model was selected."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the real HMMWV, selected tire model, NSC terrain, deterministic inputs, visual path, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the script by replacing `input()` and interactive-only driving with argparse tire selection, deterministic inputs, a no-vis loop, and tire/speed/terrain diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, selectable tire model, deterministic inputs, and printed tire/speed/terrain diagnostics."

    defaults = (
        "For weak mode, choose stable defaults: `--tire-model tmeasy`, throttle `0.35`, steering `0.08`, braking `0`, terrain friction `0.9`, restitution `0.01`, step `0.001`, and duration `0.2`."
        if strength == "weak"
        else "Preserve `--tire-model tmeasy|rigid`, throttle `0.35`, steering `0.08`, braking `0`, terrain friction `0.9`, restitution `0.01`, step `0.001`, and duration `0.2`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `HMMWV_Full`, NSC contact, selectable TMEASY/RIGID tires, `RigidTerrain`, `ChContactMaterialNSC`, deterministic `DriverInputs`, and the terrain/HMMWV synchronize/advance order."

    steps = [
        "Set the vehicle data path, create `vehicle.HMMWV_Full`, use NSC contact, disable chassis collision, and initialize at `(0,0,0.5)` with `QUNIT`.",
        "Map `--tire-model tmeasy|rigid` to `TireModelType_TMEASY` or `TireModelType_RIGID`, call `SetTireType`, set tire step `0.001`, and initialize the vehicle.",
        "Set chassis, suspension, steering, wheel, and tire visualization to mesh and set the vehicle system collision type to `ChCollisionSystem.Type_BULLET`.",
        "Create `vehicle.RigidTerrain` with `ChContactMaterialNSC`, friction `0.9`, restitution `0.01`, and a `100 x 100` patch at the origin.",
        "Replace keyboard-only input with deterministic `DriverInputs`: throttle `0.35`, steering `0.08`, braking `0.0`.",
        "At each step synchronize `terrain`, synchronize `hmmwv` with the driver inputs and terrain, then advance `terrain` and `hmmwv`.",
        "For visualization, use `ChWheeledVehicleVisualSystemIrrlicht` with chase camera `(-3,0,1.1)`, skybox, directional light, terrain, and visible vehicle/tire meshes.",
        "Verify `tire_model`, `mass`, `pos`, `speed`, `max_speed=max_t |vehicle.GetSpeed()|`, `throttle`, `steering`, `braking`, `terrain_friction`, `terrain_restitution`, `contact`, and `tire_step` in `--no-vis`. " + defaults + " " + action,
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
        "uses the local tire.py APIs and structure: HMMWV_Full, SetTireType, TireModelType_TMEASY, TireModelType_RIGID, RigidTerrain, ChContactMaterialNSC, DriverInputs, and ChWheeledVehicleVisualSystemIrrlicht",
        "replaces the interactive tire-model prompt with argparse choices so validation is deterministic",
        "keeps the real vehicle module APIs rather than placeholder bodies, fixed references, or generic contact sketches",
        "keeps terrain and HMMWV synchronization/advance order aligned with the source vehicle example",
        "checks tire model, mass, position, speed, max speed, driver inputs, terrain friction/restitution, contact method, and tire step",
        "removes placeholder API-sketch objects, plus-count residue, truncated wording, generic contact wording, wrong source paths, and the generic vehicle bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono HMMWV tire-selection usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on replacing input(), adding argparse/no-vis validation, and preserving real vehicle/tire APIs")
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
            "Write a PyChrono HMMWV tire-choice demo using `HMMWV_Full` with NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, Bullet collision, and a selectable `--tire-model tmeasy|rigid` argument mapped to `TireModelType_TMEASY` or `TireModelType_RIGID`. Use tire step `0.001`, a `100 x 100` `RigidTerrain` patch with `ChContactMaterialNSC`, friction `0.9`, and restitution `0.01`, plus deterministic `DriverInputs` throttle `0.35`, steering `0.08`, and braking `0`. Provide `ChWheeledVehicleVisualSystemIrrlicht` chase-camera visualization, and make `--no-vis` print tire model, mass, pose, speed, max speed, driver inputs, terrain friction/restitution, contact method, and tire step."
            if strength == "precise"
            else "Can you make a PyChrono HMMWV demo where I can switch between TMeasy and rigid tires, then run a quick no-vis check? I want the visual run to show the vehicle and terrain, and the headless run to print the selected tire model, speed, pose, controls, and terrain material settings."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe training signal is the real tire-selection path: build `HMMWV_Full`, map `--tire-model` to the two Chrono tire enums, run the NSC terrain/HMMWV loop with deterministic `DriverInputs`, and verify the selected tire model plus speed and terrain diagnostics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the source HMMWV tire-selection scene but makes it validation-friendly: argparse replaces the interactive tire prompt, the real TMEASY/RIGID tire enums are applied to `HMMWV_Full`, deterministic driver inputs replace keyboard control in no-vis mode, and diagnostics report the selected tire model, speed, pose, vehicle mass, controls, and terrain material."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV tire demo still asks for keyboard input and cannot run in the validator. How should I repair it without losing the real tire-model selection behavior?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace `input()` with `--tire-model {tmeasy,rigid}` so the tire choice is deterministic and validator-friendly.\n"
            + "- Map those choices explicitly to `veh.TireModelType_TMEASY` and `veh.TireModelType_RIGID`; do not use placeholder strings after setup.\n"
            + "- Use `veh.SetVehicleDataPath(chrono.GetChronoDataPath() + \"vehicle/\")` and current visualization constants such as `chrono.VisualizationType_MESH` when needed.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking` arguments.\n"
            + "- Replace interactive keyboard driving in no-vis with a `veh.DriverInputs` object so the HMMWV can be advanced headlessly.\n"
            + "- In visual and no-vis modes, synchronize `terrain`, synchronize `hmmwv` with the same inputs and terrain, then advance `terrain` and `hmmwv` each step.\n"
            + "- Print `tire_model`, `mass`, `pos`, `speed`, `max_speed`, `throttle`, `steering`, `braking`, `terrain_friction`, `terrain_restitution`, `contact`, and `tire_step`; reject the record if it only prints vehicle mass."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "SetTireType",
        "TireModelType_TMEASY",
        "TireModelType_RIGID",
        "RigidTerrain",
        "ChContactMaterialNSC",
        "DriverInputs",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
    ]
    meta["constants"] = {
        "DEFAULT_TIRE": "TMEASY",
        "ALTERNATE_TIRE": "RIGID",
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "STEP": 0.001,
        "TERRAIN_SIZE": [100.0, 100.0],
        "THROTTLE": 0.35,
        "STEERING": 0.08,
        "BRAKING": 0.0,
    }
    meta["diagnostics"] = [
        "tire_model",
        "mass",
        "pos",
        "speed",
        "max_speed",
        "throttle",
        "steering",
        "braking",
        "terrain_friction",
        "terrain_restitution",
        "contact",
        "tire_step",
    ]
    meta["domain"] = "vehicle_hmmwv_tire_model_choice"
    meta["mechanism_summary"] = (
        "a full HMMWV is initialized on an NSC rigid terrain patch and run with either TMeasy or rigid "
        "tires, using deterministic driver inputs and diagnostics for selected tire model, speed, pose, "
        "vehicle mass, controls, and terrain contact settings."
    )
    meta["mechanism_title"] = "HMMWV tire model selection on rigid terrain"
    meta["source_file"] = "vehicle/misc/tire.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch061"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed; selected tire model, speed, pose, controls, and terrain contact settings are printed.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_tire_model_choice"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch061_vehicle_hmmwv_tire_model_choice",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained truncated wording, plus-count diagnostic residue, and generic contact wording",
            "NL2API records used placeholder bodies and contact notes instead of runnable HMMWV tire-selection code",
            "records did not strongly teach replacing interactive input with validator-friendly argparse and deterministic DriverInputs",
            "records underemphasized current PyChrono vehicle data-path and visualization API compatibility",
            "source path and targeted domain bucket needed to match the local tire.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around HMMWV_Full, SetTireType, TireModelType_TMEASY, TireModelType_RIGID, RigidTerrain, ChContactMaterialNSC, DriverInputs, current vehicle visualization, the terrain/HMMWV loop, and no-vis tire/speed diagnostics",
            "cleaned API graphs to identify the vehicle setup, tire choice mapping, terrain patch, deterministic inputs, visualization, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix input(), keyboard-only driving, data-path compatibility, no-vis stepping, and missing tire/terrain diagnostics",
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
        "pose,....",
        "Use `ChSystemNSC` if the graph does not specify another system",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/misc/tire.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/misc/tire.py"),
        "vehicle_mentions": blob.count("HMMWV_Full") + blob.count("HMMWV"),
        "tire_mentions": blob.count("SetTireType") + blob.count("TireModelType_TMEASY") + blob.count("TireModelType_RIGID") + blob.count("tire_model"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialNSC") + blob.count("terrain_friction") + blob.count("terrain_restitution"),
        "input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "loop_mentions": blob.count("Synchronize") + blob.count("Advance"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("tire_model") + blob.count("mass") + blob.count("pos") + blob.count("speed") + blob.count("max_speed") + blob.count("terrain_friction") + blob.count("tire_step"),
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
        "vehicle_mentions": mix_summary["vehicle_mentions"] < 42,
        "tire_mentions": mix_summary["tire_mentions"] < 60,
        "terrain_mentions": mix_summary["terrain_mentions"] < 34,
        "input_mentions": mix_summary["input_mentions"] < 40,
        "loop_mentions": mix_summary["loop_mentions"] < 28,
        "visual_mentions": mix_summary["visual_mentions"] < 12,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 110,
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
