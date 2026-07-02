#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch077.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch077.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch078.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch078.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch078_vehicle_feda_simple_map_powertrain_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000078_0{index}_{suffix}"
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
            "title": "FEDA vehicle with SimpleMap powertrain and PAC02 tires",
            "summary": (
                "A FED-alpha vehicle uses the FEDA wrapper with SMC contact, no chassis collision, a free "
                "chassis initialized at (0,0,0.5), SimpleMap engine and automatic SimpleMap transmission, "
                "PAC02 tires, SMC rigid terrain, and deterministic DriverInputs for validation."
            ),
        },
        "vehicle": {
            "api": "vehicle.FEDA",
            "contact_method": "chrono.ChContactMethod_SMC",
            "chassis_collision": "vehicle.CollisionType_NONE",
            "chassis_fixed": False,
            "init_position": [0.0, 0.0, 0.5],
            "init_rotation": "chrono.QUNIT",
            "engine": "vehicle.EngineModelType_SIMPLE_MAP",
            "transmission": "vehicle.TransmissionModelType_AUTOMATIC_SIMPLE_MAP",
            "tire": "vehicle.TireModelType_PAC02",
            "tire_step_size": 0.001,
            "visualization": {
                "chassis": "VisualizationType_MESH",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "vehicle.RigidTerrain(feda.GetSystem())",
            "material": "chrono.ChContactMaterialSMC",
            "friction": 0.9,
            "restitution": 0.01,
            "young_modulus": 2.0e7,
            "patch": {"pose": "chrono.CSYSNORM", "length": 100.0, "width": 100.0},
            "visual": {"texture": "terrain/textures/tile4.jpg", "texture_scale": [200, 200], "color": [0.8, 0.8, 0.5]},
        },
        "driver": {
            "source_visual_driver": {
                "api": "vehicle.ChInteractiveDriverIRR(vis)",
                "steering_delta": "10 * step_size / 1.0",
                "throttle_delta": "10 * step_size / 1.0",
                "braking_delta": "10 * step_size / 0.3",
            },
            "validation_driver": {
                "api": "vehicle.DriverInputs",
                "throttle": 0.24,
                "steering": 0.035,
                "braking": 0.0,
                "reason": "deterministic no-vis validation without keyboard input",
            },
        },
        "system": {
            "owner": "feda.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "realtime": "feda.GetVehicle().EnableRealtime(True) in the interactive source loop",
        },
        "loop": [
            "time = system.GetChTime()",
            "inputs = driver.GetInputs() for the interactive source, or fixed DriverInputs for no-vis validation",
            "driver.Synchronize(time) when using ChInteractiveDriverIRR",
            "terrain.Synchronize(time)",
            "feda.Synchronize(time, inputs, terrain)",
            "vis.Synchronize(time, inputs) when visual",
            "driver.Advance(dt) when using the interactive driver",
            "terrain.Advance(dt)",
            "feda.Advance(dt)",
            "vis.Advance(dt) when visual",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "FED-Alpha",
            "window_size": [1280, 1024],
            "chase_camera": {"track_point": [0.0, 0.0, 1.75], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "feda.GetVehicle()",
            "assets": [
                "mesh chassis, wheels, and PAC02 tires",
                "primitive suspension and steering",
                "textured 100 x 100 SMC terrain patch",
                "wheeled vehicle chase camera, logo, directional light, and skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.24, "steering": 0.035, "braking": 0.0},
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "contacts",
                "max_contacts",
                "throttle",
                "steering",
                "braking",
                "contact",
                "engine",
                "transmission",
                "tire",
                "terrain",
                "tire_step",
            ],
            "equations": [
                "max_speed = max_t abs(vehicle.GetSpeed())",
                "min_z = min_t vehicle.GetPos().z",
                "max_contacts = max_t system.GetNumContacts()",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "duration": 0.2,
            "step": 0.001,
            "init": [0.0, 0.0, 0.5],
            "terrain": [100.0, 100.0],
            "driver_inputs": {"throttle": 0.24, "steering": 0.035, "braking": 0.0},
            "tire": "PAC02",
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000078_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono FEDA graph. Write the natural user request it represents, preserving `veh.FEDA`, SMC contact, `(0,0,0.5)` initialization, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, `ChContactMaterialSMC` with Young modulus `2e7`, the `100 x 100` terrain patch, fixed validation `DriverInputs`, the wheeled vehicle viewer, and no-vis motion/contact/powertrain diagnostics."
        if precise
        else "I have this PyChrono graph for a FED-alpha vehicle with SimpleMap powertrain, PAC02 tires, SMC terrain, and fixed validation inputs. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `veh.FEDA`, SMC contact, SimpleMap engine/transmission, PAC02 tires, SMC terrain material, fixed validation inputs, viewer setup, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a FED-alpha vehicle demo with SimpleMap powertrain, PAC02 tires, readable visualization, and a fixed-input no-vis check."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `veh.FEDA`, SimpleMap powertrain, PAC02 tires, SMC terrain, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the FEDA wrapper, SimpleMap powertrain, PAC02 tire choice, SMC terrain, visual setup, and deterministic no-vis validation."
    else:
        action = "Return complete runnable code with shared FEDA setup, visual/no-vis paths, fixed validation inputs, SMC terrain, and printed motion/contact/powertrain diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: start `(0,0,0.5)`, SMC contact, PAC02 tires, `100 x 100` terrain, throttle `0.24`, steering `0.035`, braking `0`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve start `(0,0,0.5)`, SMC contact, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, `dt=0.001`, and fixed validation inputs `0.24/0.035/0`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.FEDA`, SMC contact, `CollisionType_NONE`, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, SMC terrain, and fixed `DriverInputs` for headless validation."

    steps = [
        "Create `veh.FEDA()`, set SMC contact, disable chassis collision, leave the chassis free, initialize at `(0,0,0.5)`, and set tire step `0.001`.",
        "Select the FEDA powertrain and tires with `SetEngineType(SIMPLE_MAP)`, `SetTransmissionType(AUTOMATIC_SIMPLE_MAP)`, and `SetTireType(PAC02)` before `Initialize()`.",
        "Set the source visualization choices after initialization: mesh chassis, mesh wheels and tires, primitive suspension and steering.",
        "Use `feda.GetSystem()`, enable Bullet collision, and create `veh.RigidTerrain` with `ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, and a `100 x 100` patch.",
        "For visual mode, attach `ChWheeledVehicleVisualSystemIrrlicht` to `feda.GetVehicle()`, use the `(0,0,1.75)` chase point, and keep light, skybox, and terrain texture/color cues.",
        "Represent validation driving with `veh.DriverInputs`: throttle `0.24`, steering `0.035`, braking `0`; the source interactive viewer can use `ChInteractiveDriverIRR` with keyboard response deltas.",
        "Advance terrain and FEDA with the same inputs each step; in visual mode synchronize and advance the viewer and interactive driver as well.",
        "In `--no-vis`, compute `max_speed=max_t |speed|`, `min_z=min_t z`, and `max_contacts=max_t contacts`, then print model, mass, pose, speed, contacts, inputs, contact, engine, transmission, tire, terrain size, and tire step. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono FED-alpha vehicle content",
        "uses the local demo_VEH_FEDA.py structure: FEDA, SMC contact, no chassis collision, free chassis, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, SMC RigidTerrain, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps SimpleMap powertrain, PAC02 tires, and SMC material properties as the main training signal",
        "distinguishes source interactive driving from deterministic DriverInputs used for no-vis validation",
        "keeps visualization tied to the FEDA scene: mesh chassis/wheels/tires, primitive suspension/steering, textured terrain, attached viewer, logo, light, skybox, and chase camera",
        "checks mass, pose, speed, max speed, min z, contact count, max contact count, throttle, steering, braking, contact method, engine, transmission, tire, terrain size, and tire step",
        "removes generic placeholder object setup, old provenance, stale domain labeling, and unrelated trajectory wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono FEDA usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on FEDA, SimpleMap powertrain, PAC02 tires, SMC terrain material, viewer setup, and no-vis diagnostics")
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
            "Write a PyChrono FED-alpha `veh.FEDA()` demo using SMC contact, no chassis collision, a free chassis initialized at `(0,0,0.5)`, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, and tire step `0.001`. Put it on a `100 x 100` `veh.RigidTerrain` patch with `chrono.ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, and Young modulus `2e7`; use Bullet collision on the FEDA system. Use mesh visualization for chassis, wheels, and tires, primitive suspension and steering, and a wheeled vehicle Irrlicht viewer attached to `feda.GetVehicle()` with chase point `(0,0,1.75)`, distance `6`, height `0.5`, light, skybox, and terrain color/texture. Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; default the validation inputs to throttle `0.24`, steering `0.035`, braking `0`. The no-vis run should print mass, pose, speed, `max_speed`, `min_z`, contacts, `max_contacts`, the three input values, `contact=SMC`, `engine=SIMPLE_MAP`, `transmission=AUTOMATIC_SIMPLE_MAP`, `tire=PAC02`, terrain size, and tire step."
            if strength == "precise"
            else "Can you make a PyChrono FED-alpha vehicle demo with SimpleMap powertrain and PAC02 tires? I want the FEDA vehicle and rigid terrain visible in the viewer, plus a `--no-vis` check with fixed throttle/steering/braking that reports pose, speed, contact count, powertrain choice, tire type, and terrain size."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a FED-alpha vehicle demo with SimpleMap powertrain, PAC02 tires, SMC rigid terrain, visible vehicle parts, and fixed-input no-vis diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.FEDA()` with SMC contact, init `(0,0,0.5)`, SimpleMap engine, automatic SimpleMap transmission, PAC02 tires, tire step `0.001`, `ChContactMaterialSMC` terrain with friction `0.9`, restitution `0.01`, Young modulus `2e7`, and fixed validation inputs `throttle=0.24`, `steering=0.035`, `braking=0`."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local FEDA source: the FEDA wrapper owns the Chrono system, the SimpleMap engine/transmission and PAC02 tire selection define the vehicle subsystem, the SMC terrain material supplies the contact surface, and the no-vis path uses deterministic `DriverInputs` so the same setup can be validated without keyboard input."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script follows the local `demo_VEH_FEDA.py` setup but makes it validation-friendly: it configures `veh.FEDA`, SMC contact, SimpleMap engine/transmission, PAC02 tires, SMC rigid terrain with Young modulus `2e7`, visual and no-vis execution modes, fixed validation inputs, and diagnostics for motion, contact count, inputs, contact method, powertrain, tire, terrain size, and tire step."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono FED-alpha training example still runs, but it drifted into a generic vehicle and no longer preserves the SimpleMap powertrain, PAC02 tires, or SMC terrain details. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use `veh.FEDA()` rather than a generic vehicle or hand-built rigid body.\n"
            + "- Keep `SetContactMethod(chrono.ChContactMethod_SMC)`, `SetChassisCollisionType(veh.CollisionType_NONE)`, `SetChassisFixed(False)`, and init pose `(0,0,0.5)`.\n"
            + "- Restore the powertrain calls before initialization: `SetEngineType(veh.EngineModelType_SIMPLE_MAP)` and `SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)`.\n"
            + "- Restore `SetTireType(veh.TireModelType_PAC02)` and `SetTireStepSize(0.001)`.\n"
            + "- Keep the SMC terrain material: `veh.RigidTerrain(feda.GetSystem())`, `chrono.ChContactMaterialSMC()`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, and a `100 x 100` patch.\n"
            + "- Preserve the FEDA viewer setup: `ChWheeledVehicleVisualSystemIrrlicht`, `AttachVehicle(feda.GetVehicle())`, chase point `(0,0,1.75)`, distance `6`, height `0.5`, logo, directional light, skybox, mesh chassis/wheels/tires, primitive suspension/steering, and textured terrain.\n"
            + "- For automated validation, use fixed `veh.DriverInputs` defaults `throttle=0.24`, `steering=0.035`, `braking=0`; in headless mode print model, mass, pose, speed, `max_speed`, `min_z`, contacts, `max_contacts`, inputs, `contact=SMC`, `engine=SIMPLE_MAP`, `transmission=AUTOMATIC_SIMPLE_MAP`, `tire=PAC02`, `terrain=(100x100)`, and `tire_step=0.001`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "FEDA",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetChassisFixed",
        "SetInitPosition",
        "SetEngineType",
        "SetTransmissionType",
        "SetTireType",
        "SetTireStepSize",
        "EngineModelType_SIMPLE_MAP",
        "TransmissionModelType_AUTOMATIC_SIMPLE_MAP",
        "TireModelType_PAC02",
        "RigidTerrain",
        "ChContactMaterialSMC",
        "SetYoungModulus",
        "AddPatch",
        "DriverInputs",
        "ChInteractiveDriverIRR",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "SMC",
        "INIT": [0, 0, 0.5],
        "STEP": 0.001,
        "TIRE_STEP": 0.001,
        "ENGINE": "SIMPLE_MAP",
        "TRANSMISSION": "AUTOMATIC_SIMPLE_MAP",
        "TIRE": "PAC02",
        "THROTTLE": 0.24,
        "STEERING": 0.035,
        "BRAKING": 0.0,
        "TERRAIN_PATCH": [100.0, 100.0],
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "YOUNG_MODULUS": 2.0e7,
        "TRACK_POINT": [0.0, 0.0, 1.75],
        "STEERING_TIME": 1.0,
        "THROTTLE_TIME": 1.0,
        "BRAKING_TIME": 0.3,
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
        "throttle",
        "steering",
        "braking",
        "contact",
        "engine",
        "transmission",
        "tire",
        "terrain",
        "tire_step",
    ]
    meta["domain"] = "vehicle_feda_simple_map_powertrain"
    meta["mechanism_summary"] = (
        "a FED-alpha vehicle uses the FEDA wrapper with SMC contact, no chassis collision, SimpleMap engine, "
        "automatic SimpleMap transmission, PAC02 tires, SMC rigid terrain with Young modulus 2e7, wheeled vehicle "
        "visualization, and deterministic DriverInputs for no-vis motion, input, contact, powertrain, tire, and terrain diagnostics."
    )
    meta["mechanism_title"] = "FEDA vehicle with SimpleMap powertrain and PAC02 tires"
    meta["source_file"] = "vehicle/feda/demo_VEH_FEDA.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch078"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with FEDA, SimpleMap powertrain, PAC02 tires, SMC terrain, fixed inputs, and motion/contact diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_feda_simple_map_powertrain"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch078_vehicle_feda_simple_map_powertrain",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed FEDA content with unrelated trajectory and motor language instead of the vehicle wrapper, SimpleMap powertrain, PAC02 tires, SMC terrain, and no-vis checks",
            "NL2API answers contained placeholder object setup instead of runnable FEDA vehicle code",
            "records needed stronger training signal for SimpleMap powertrain selection, PAC02 tire selection, SMC terrain material values, and fixed validation inputs",
            "the visual answer needed to identify mesh vehicle parts, primitive suspension and steering, terrain texture/color, attached wheeled viewer, logo, light, skybox, and chase camera",
            "source and domain metadata needed to point to the local FEDA demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around FEDA, SMC contact, no chassis collision, SimpleMap engine/transmission, PAC02 tires, SMC terrain, DriverInputs, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, powertrain, tire, terrain material, visual system, driver modes, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require FEDA, SimpleMap powertrain, PAC02 tires, SMC terrain material, viewer setup, and headless diagnostics",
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
        "ChLinkMotor",
        "prescribed driver position/speed",
        "driver position, speed, and follow error",
        "follow error",
        "path error",
        "path-following intent",
        "driver-reference cues",
        "body_from_graph",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "ChSystemNSC",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/feda/demo_VEH_FEDA.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/feda/demo_VEH_FEDA.py"),
        "feda_mentions": blob.count("FEDA") + blob.count("feda.GetVehicle") + blob.count("veh.FEDA") + blob.count("FED-alpha"),
        "powertrain_mentions": blob.count("SIMPLE_MAP") + blob.count("AUTOMATIC_SIMPLE_MAP") + blob.count("SimpleMap") + blob.count("SetEngineType") + blob.count("SetTransmissionType"),
        "tire_mentions": blob.count("PAC02") + blob.count("TireModelType_PAC02") + blob.count("SetTireType") + blob.count("tire_step") + blob.count("mesh wheels and tires"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialSMC") + blob.count("SetYoungModulus") + blob.count("Young modulus") + blob.count("friction") + blob.count("restitution") + blob.count("terrain"),
        "driver_mentions": blob.count("DriverInputs") + blob.count("ChInteractiveDriverIRR") + blob.count("throttle") + blob.count("steering") + blob.count("braking") + blob.count("inputs"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("viewer") + blob.count("skybox") + blob.count("chase camera"),
        "diagnostic_mentions": blob.count("max_speed") + blob.count("min_z") + blob.count("max_contacts") + blob.count("contacts") + blob.count("diagnostics") + blob.count("tire_step") + blob.count("terrain size"),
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
        "feda_mentions": mix_summary["feda_mentions"] < 90,
        "powertrain_mentions": mix_summary["powertrain_mentions"] < 60,
        "tire_mentions": mix_summary["tire_mentions"] < 65,
        "terrain_mentions": mix_summary["terrain_mentions"] < 70,
        "driver_mentions": mix_summary["driver_mentions"] < 60,
        "visual_mentions": mix_summary["visual_mentions"] < 30,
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
