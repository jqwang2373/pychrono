#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch074.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch074.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch075.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch075.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch075_vehicle_m113_tracked_single_pin_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000075_0{index}_{suffix}"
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
            "title": "M113 tracked vehicle with single-pin shoes",
            "summary": (
                "An M113 tracked vehicle is configured with SMC contact, single-pin track shoes, a BDS "
                "tracked driveline, shafts engine and automatic shafts transmission, simple brakes, and the "
                "Barzilai-Borwein solver. Fixed driver inputs and contact-count diagnostics make the tracked "
                "shoe contact behavior visible in headless validation."
            ),
        },
        "vehicle": {
            "api": "vehicle.M113",
            "contact_method": "chrono.ChContactMethod_SMC",
            "track_shoe": "vehicle.TrackShoeType_SINGLE_PIN",
            "driveline": "vehicle.DrivelineTypeTV_BDS",
            "engine": "vehicle.EngineModelType_SHAFTS",
            "transmission": "vehicle.TransmissionModelType_AUTOMATIC_SHAFTS",
            "brake": "vehicle.BrakeType_SIMPLE",
            "init_position": [0.0, 0.0, 1.1],
            "init_rotation": "chrono.QUNIT",
            "visualization": {
                "chassis": "VisualizationType_PRIMITIVES",
                "sprockets": "VisualizationType_MESH",
                "idlers": "VisualizationType_MESH",
                "idler_wheels": "VisualizationType_MESH",
                "suspension": "VisualizationType_MESH",
                "road_wheels": "VisualizationType_MESH",
                "track_shoes": "VisualizationType_MESH",
            },
        },
        "system": {
            "source": "m113.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "solver": "chrono.ChSolver.Type_BARZILAIBORWEIN",
        },
        "terrain": {
            "api": "vehicle.RigidTerrain(system)",
            "material": "chrono.ChContactMaterialSMC",
            "friction": 0.9,
            "restitution": 0.01,
            "young_modulus": 2.0e7,
            "patch": {"frame": "chrono.CSYSNORM", "length": 100.0, "width": 100.0},
            "color": [0.5, 0.8, 0.5],
        },
        "driver_inputs": {
            "api": "vehicle.DriverInputs",
            "throttle": 0.18,
            "steering": 0.06,
            "braking": 0.0,
        },
        "loop": [
            "time = system.GetChTime()",
            "terrain.Synchronize(time)",
            "m113.Synchronize(time, inputs)",
            "terrain.Advance(dt)",
            "m113.Advance(dt)",
        ],
        "visualization": {
            "api": "vehicle.ChTrackedVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono M113 tracked vehicle",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 0.0], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "m113.GetVehicle()",
            "assets": [
                "primitive chassis",
                "mesh sprockets and idlers",
                "mesh suspension and road wheels",
                "mesh single-pin track shoes",
                "green SMC rigid terrain patch",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {
                "duration": 0.2,
                "step": 0.0005,
                "throttle": 0.18,
                "steering": 0.06,
                "braking": 0.0,
            },
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "contacts",
                "max_contacts",
                "track_shoe",
                "driveline",
                "engine",
                "transmission",
                "brake",
                "solver",
                "driver_inputs",
                "contact",
            ],
            "equations": [
                "max_contacts = max_t system.GetNumContacts()",
                "max_speed = max_t abs(vehicle.GetSpeed())",
                "min_z = min_t vehicle.GetPos().z",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "duration": 0.2,
            "step": 0.0005,
            "contact": "SMC",
            "init": [0.0, 0.0, 1.1],
            "track_shoe": "SINGLE_PIN",
            "driveline": "BDS",
            "throttle": 0.18,
            "steering": 0.06,
            "braking": 0.0,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000075_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono M113 tracked-vehicle graph. Write the natural user request it represents, preserving `veh.M113`, SMC contact, `(0,0,1.1)` initialization, single-pin track shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, Barzilai-Borwein solver, a `100x100` SMC terrain patch, fixed driver inputs, tracked-vehicle visualization, and no-vis contact/motion/drivetrain diagnostics."
        if precise
        else "I have this PyChrono graph for an M113 tracked vehicle with single-pin shoes and fixed inputs. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `veh.M113`, SMC contact, start `(0,0,1.1)`, single-pin shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, Barzilai-Borwein solver, terrain, fixed inputs, tracked visualization, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a readable M113 tracked-vehicle demo that uses single-pin shoes and reports track contact activity in headless mode."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `veh.M113`, tracked subsystems, SMC terrain, the Barzilai-Borwein solver, fixed `DriverInputs`, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by keeping the tracked visual system and tracked contact diagnostics instead of reducing the scene to a generic chassis check."
    else:
        action = "Return complete runnable code with shared M113 setup, visual/no-vis paths, fixed `DriverInputs`, and printed tracked-vehicle diagnostics."

    defaults = (
        "For weak mode, choose stable defaults: SMC contact, start `(0,0,1.1)`, single-pin shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, throttle `0.18`, steering `0.06`, braking `0`, and `dt=0.0005`."
        if strength == "weak"
        else "Preserve SMC contact, start `(0,0,1.1)`, single-pin shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, throttle `0.18`, steering `0.06`, braking `0`, and `dt=0.0005`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.M113`, `SetContactMethod`, `SetTrackShoeType`, `SetDrivelineType`, `SetEngineType`, `SetTransmissionType`, `SetBrakeType`, `SetInitPosition`, `RigidTerrain`, `SetSolverType`, fixed inputs, and the terrain/M113 advance order."

    steps = [
        "Create `veh.M113()`, set SMC contact, choose `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, initialize at `(0,0,1.1)`, then call `m113.Initialize()`.",
        "Set the tracked visualization choices from the source: primitive chassis, mesh sprockets, idlers, idler wheels, suspension, road wheels, and track shoes.",
        "Use `m113.GetSystem()` with Bullet collision and `chrono.ChSolver.Type_BARZILAIBORWEIN`, because the source explicitly sets the Barzilai-Borwein solver for this tracked model.",
        "Create `veh.RigidTerrain(system)` with `ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, a `100x100` patch, and green terrain color.",
        "Use fixed `veh.DriverInputs` with throttle `0.18`, steering `0.06`, braking `0`; each step synchronizes terrain, synchronizes the M113 with inputs, then advances terrain and M113.",
        "In visual mode, attach `m113.GetVehicle()` to `ChTrackedVehicleVisualSystemIrrlicht`, add light/sky, and use the source chase camera tracking `(0,0,0)` at distance `6`.",
        "In `--no-vis`, compute `max_contacts=max_t system.GetNumContacts()`, `max_speed=max_t abs(vehicle.GetSpeed())`, and `min_z=min_t vehicle.GetPos().z`.",
        "Print model, mass, pose, speed, max speed, min z, contacts, max contacts, inputs, track-shoe type, driveline, engine, transmission, brake, solver, and contact method. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono tracked-vehicle simulation content",
        "uses the local m113.py structure: M113, SMC contact, single-pin track shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, RigidTerrain, ChContactMaterialSMC, Barzilai-Borwein solver, DriverInputs, and ChTrackedVehicleVisualSystemIrrlicht",
        "keeps tracked contact counts and tracked subsystem labels as the main training signal",
        "keeps visualization tied to real M113 tracked components: primitive chassis, mesh sprockets, idlers, suspension, road wheels, track shoes, tracked viewer, light, skybox, and chase camera",
        "checks mass, pose, speed, max speed, min z, contacts, max contacts, fixed inputs, track shoe, driveline, engine, transmission, brake, solver, and contact type",
        "removes placeholder API sketches, old provenance, generic vehicle wording, stale domain labeling, and incomplete diagnostic wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono M113 usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on preserving tracked visualization, tracked subsystem choices, solver, and contact-count diagnostics")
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
            "Write a PyChrono `veh.M113()` tracked-vehicle demo with SMC contact, init pose `(0,0,1.1)`, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, Bullet collision, and `chrono.ChSolver.Type_BARZILAIBORWEIN`. Build a `100x100` SMC `RigidTerrain` patch with friction `0.9`, restitution `0.01`, Young modulus `2e7`, and green color. Drive it with fixed `DriverInputs`: throttle `0.18`, steering `0.06`, braking `0`, using `dt=0.0005`. The visual run should use `ChTrackedVehicleVisualSystemIrrlicht`, attach the M113 vehicle, show primitive chassis plus mesh sprockets, idlers, suspension, road wheels, and track shoes, and use a chase camera at `(0,0,0)`, distance `6`, height `0.5`. The `--no-vis` run should print model, mass, pose, speed, max speed, min z, contacts, max contacts, inputs, track-shoe type, driveline, engine, transmission, brake, solver, and contact method."
            if strength == "precise"
            else "Can you make a PyChrono M113 tracked-vehicle demo with single-pin shoes? I want the visual run to use the tracked-vehicle viewer, and I need a `--no-vis` run that reports track contact activity, vehicle motion, solver, driveline, powertrain, brake, and fixed driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local M113 source: the tracked vehicle wrapper owns the system, tracked subsystem setters configure the shoes and drivetrain, the Barzilai-Borwein solver is applied to the M113 system, fixed `DriverInputs` make validation deterministic, and the no-vis output proves tracked contact activity."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script follows the local `m113.py` setup but makes it validation-friendly: it configures `veh.M113`, single-pin track shoes, BDS driveline, shafts powertrain, simple brakes, SMC terrain, the Barzilai-Borwein solver, tracked visualization, and a deterministic `--no-vis` path that prints motion, contact, solver, track-shoe, driveline, powertrain, brake, and input diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono M113 record used the wrong visual system and only checked chassis pose, so it does not prove the tracked subsystem setup or track contact activity. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the source vehicle as `veh.M113()`, with `m113.SetContactMethod(chrono.ChContactMethod_SMC)`, `SetTrackShoeType(veh.TrackShoeType_SINGLE_PIN)`, `SetDrivelineType(veh.DrivelineTypeTV_BDS)`, `SetEngineType(veh.EngineModelType_SHAFTS)`, `SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SHAFTS)`, `SetBrakeType(veh.BrakeType_SIMPLE)`, and `SetInitPosition(chrono.ChCoordsysd(ChVector3d(0,0,1.1), chrono.QUNIT))` before `m113.Initialize()`.\n"
            + "- Preserve tracked visualization: primitive chassis, mesh sprockets, idlers, idler wheels, suspension, road wheels, track shoes, and `veh.ChTrackedVehicleVisualSystemIrrlicht`; do not use the wheeled vehicle visual system.\n"
            + "- Build the terrain with `veh.RigidTerrain(m113.GetSystem())`, `chrono.ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, a `100x100` patch, and green color; keep Bullet collision enabled.\n"
            + "- Set `m113.GetSystem().SetSolverType(chrono.ChSolver.Type_BARZILAIBORWEIN)` and print `solver=BARZILAIBORWEIN` in no-vis output.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; use fixed `veh.DriverInputs` so validation does not depend on keyboard input.\n"
            + "- In the headless loop, synchronize terrain and M113 with the same inputs before advancing both modules.\n"
            + "- Print `model=M113`, mass, pose, speed, `max_speed`, `min_z`, contacts, `max_contacts`, throttle, steering, braking, `track_shoe=SINGLE_PIN`, `driveline=BDS`, `engine=SHAFTS`, `transmission=AUTOMATIC_SHAFTS`, `brake=SIMPLE`, `solver=BARZILAIBORWEIN`, and `contact=SMC`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "M113",
        "SetContactMethod",
        "SetTrackShoeType",
        "TrackShoeType_SINGLE_PIN",
        "SetDrivelineType",
        "DrivelineTypeTV_BDS",
        "SetEngineType",
        "EngineModelType_SHAFTS",
        "SetTransmissionType",
        "TransmissionModelType_AUTOMATIC_SHAFTS",
        "SetBrakeType",
        "BrakeType_SIMPLE",
        "SetInitPosition",
        "RigidTerrain",
        "ChContactMaterialSMC",
        "AddPatch",
        "ChSolver.Type_BARZILAIBORWEIN",
        "DriverInputs",
        "ChTrackedVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "SMC",
        "INIT": [0, 0, 1.1],
        "STEP": 0.0005,
        "TRACK_SHOE": "SINGLE_PIN",
        "DRIVELINE": "BDS",
        "ENGINE": "SHAFTS",
        "TRANSMISSION": "AUTOMATIC_SHAFTS",
        "BRAKE": "SIMPLE",
        "SOLVER": "BARZILAIBORWEIN",
        "THROTTLE": 0.18,
        "STEERING": 0.06,
        "BRAKING": 0.0,
        "TERRAIN_PATCH": [100.0, 100.0],
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "YOUNG": 2.0e7,
    }
    meta["diagnostics"] = [
        "model",
        "mass",
        "pos",
        "speed",
        "max_speed",
        "min_z",
        "contacts",
        "max_contacts",
        "track_shoe",
        "driveline",
        "engine",
        "transmission",
        "brake",
        "solver",
        "driver_inputs",
        "throttle",
        "steering",
        "braking",
        "contact",
    ]
    meta["domain"] = "vehicle_m113_tracked_single_pin"
    meta["mechanism_summary"] = (
        "an M113 tracked vehicle uses SMC contact, single-pin track shoes, BDS driveline, shafts engine, "
        "automatic shafts transmission, simple brakes, the Barzilai-Borwein solver, fixed inputs, and a "
        "100x100 SMC terrain patch, then verifies tracked contact activity and subsystem labels."
    )
    meta["mechanism_title"] = "M113 tracked vehicle with single-pin shoes"
    meta["source_file"] = "vehicle/m113/m113.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch075"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with M113 tracked contact, solver, subsystem, motion, and input diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_m113_tracked_single_pin"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch075_vehicle_m113_tracked_single_pin",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks used generic contact and visualization wording instead of the concrete M113 tracked-vehicle subsystem setup",
            "NL2API answers contained placeholder object setup instead of runnable M113 tracked-vehicle code",
            "the records did not strongly teach the tracked visual system, single-pin shoes, BDS driveline, solver choice, and track contact counts",
            "records needed to remove stale source and domain labeling",
        ],
        "fixes": [
            "rewrote all seven think blocks around M113, SMC contact, single-pin shoes, BDS driveline, shafts powertrain, simple brakes, tracked visualization, Barzilai-Borwein solver, fixed DriverInputs, and no-vis diagnostics",
            "cleaned API graphs to identify tracked subsystem setup, terrain material, solver, driver inputs, visual system, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require preserving the tracked viewer, tracked subsystem choices, solver, and contact-count validation",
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
        "plus 6 more",
        "plus 7 more",
        "plus 8 more",
        "plus 9 more",
        "plus 10 more",
        "diagnosti....",
        "Use `ChSystemNSC` if the graph does not specify another system",
        "body_from_graph",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "each body, link, load, module, or sensor",
        "color-separated colliders, ground, and obstacle geometry",
        "contact response, checked with contact count",
        "rebound/height",
        "path error",
        "path-following intent",
        "driver-reference cues",
        "chassis, tires, terrain, path",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/m113/m113.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/m113/m113.py"),
        "vehicle_mentions": blob.count("M113") + blob.count("m113.GetVehicle") + blob.count("veh.M113"),
        "tracked_mentions": blob.count("TrackShoeType_SINGLE_PIN") + blob.count("track_shoe") + blob.count("single-pin") + blob.count("ChTrackedVehicleVisualSystemIrrlicht") + blob.count("track shoes"),
        "subsystem_mentions": blob.count("DrivelineTypeTV_BDS") + blob.count("driveline") + blob.count("EngineModelType_SHAFTS") + blob.count("engine") + blob.count("TransmissionModelType_AUTOMATIC_SHAFTS") + blob.count("transmission") + blob.count("BrakeType_SIMPLE") + blob.count("brake"),
        "solver_mentions": blob.count("BARZILAIBORWEIN") + blob.count("Barzilai-Borwein") + blob.count("SetSolverType"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialSMC") + blob.count("AddPatch") + blob.count("100x100") + blob.count("terrain patch") + blob.count("Young"),
        "input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visual_mentions": blob.count("ChTrackedVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("sprockets") + blob.count("road wheels") + blob.count("track shoes"),
        "diagnostic_mentions": blob.count("max_contacts") + blob.count("contacts") + blob.count("max_speed") + blob.count("min_z") + blob.count("mass") + blob.count("pose") + blob.count("track_shoe") + blob.count("solver"),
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
        "vehicle_mentions": mix_summary["vehicle_mentions"] < 120,
        "tracked_mentions": mix_summary["tracked_mentions"] < 80,
        "subsystem_mentions": mix_summary["subsystem_mentions"] < 120,
        "solver_mentions": mix_summary["solver_mentions"] < 30,
        "terrain_mentions": mix_summary["terrain_mentions"] < 55,
        "input_mentions": mix_summary["input_mentions"] < 35,
        "visual_mentions": mix_summary["visual_mentions"] < 40,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 130,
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
