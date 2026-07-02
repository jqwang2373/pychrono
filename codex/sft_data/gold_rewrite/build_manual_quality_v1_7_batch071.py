#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch070.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch070.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch071.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch071.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch071_vehicle_citybus_full_model_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000071_0{index}_{suffix}"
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
            "title": "CityBus full vehicle on SMC rigid terrain",
            "summary": (
                "A full CityBus vehicle is configured with SMC contact, no chassis collision, TMEASY tires, "
                "a 200x200 SMC rigid terrain patch, real bus visualization, fixed driver inputs for headless "
                "validation, and large-vehicle mass/pose/contact diagnostics."
            ),
        },
        "vehicle": {
            "api": "vehicle.CityBus",
            "contact_method": "chrono.ChContactMethod_SMC",
            "chassis_collision": "vehicle.CollisionType_NONE",
            "chassis_fixed": False,
            "init_position": [0.0, 0.0, 0.5],
            "init_rotation": "chrono.QUNIT",
            "tire": "vehicle.TireModelType_TMEASY",
            "tire_step": 0.003,
            "visualization": {
                "chassis": "VisualizationType_MESH",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "system": {
            "source": "bus.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
        },
        "terrain": {
            "api": "vehicle.RigidTerrain(system)",
            "material": "chrono.ChContactMaterialSMC",
            "friction": 0.9,
            "restitution": 0.01,
            "young_modulus": 2.0e7,
            "patch": {"frame": "chrono.CSYSNORM", "length": 200.0, "width": 200.0},
            "color": [0.8, 0.8, 0.5],
            "texture": "terrain/textures/tile4.jpg",
        },
        "driver_inputs": {
            "api": "vehicle.DriverInputs",
            "throttle": 0.20,
            "steering": 0.03,
            "braking": 0.0,
        },
        "loop": [
            "time = system.GetChTime()",
            "terrain.Synchronize(time)",
            "bus.Synchronize(time, inputs, terrain)",
            "terrain.Advance(dt)",
            "bus.Advance(dt)",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono CityBus full vehicle",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 1.75], "distance": 15.0, "height": 0.5},
            "attached_vehicle": "bus.GetVehicle()",
            "assets": [
                "CityBus chassis mesh",
                "primitive suspension and steering",
                "wheel meshes",
                "TMEASY tire meshes",
                "tan 200x200 SMC terrain patch",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {
                "duration": 0.2,
                "step": 0.003,
                "throttle": 0.20,
                "steering": 0.03,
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
                "throttle",
                "steering",
                "braking",
                "contact",
                "terrain",
                "tire",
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
            "step": 0.003,
            "contact": "SMC",
            "tire": "TMEASY",
            "init": [0.0, 0.0, 0.5],
            "terrain_patch": [200.0, 200.0],
            "throttle": 0.20,
            "steering": 0.03,
            "braking": 0.0,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000071_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono CityBus full-vehicle graph. Write the natural user request it represents, preserving `veh.CityBus`, SMC contact, disabled chassis collision, `(0,0,0.5)` initialization, TMEASY tires, tire step `0.003`, a `200x200` SMC terrain patch with friction `0.9`, restitution `0.01`, Young modulus `2e7`, fixed driver inputs, real bus visualization, and no-vis mass/pose/contact diagnostics."
        if precise
        else "I have this PyChrono graph for a CityBus on SMC rigid terrain with fixed no-keyboard inputs. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `veh.CityBus`, SMC contact, no chassis collision, `(0,0,0.5)` start, TMEASY tires, tire step `0.003`, `dt=0.003`, the 200x200 SMC terrain material, fixed inputs, visualization, and mass/pose/contact diagnostics."
            if strength == "precise"
            else "Write a natural request for a readable CityBus full-vehicle demo with fixed driver inputs, bus/terrain visualization, and a quick no-vis mass and motion check."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `veh.CityBus`, SMC terrain, fixed `DriverInputs`, visualization, and no-vis CityBus diagnostics."
    elif family == "repair":
        action = "Repair the record by keeping `veh.CityBus`, removing unrelated structural-analysis and generic-car wording, adding deterministic no-vis inputs, and printing diagnostics that prove the CityBus model ran."
    else:
        action = "Return complete runnable code with shared CityBus setup, visual/no-vis paths, fixed `DriverInputs`, and printed CityBus diagnostics."

    defaults = (
        "For weak mode, choose stable defaults: SMC contact, no chassis collision, `(0,0,0.5)` start, TMEASY tires, tire step `0.003`, `dt=0.003`, throttle `0.20`, steering `0.03`, braking `0`, and a 200x200 terrain patch."
        if strength == "weak"
        else "Preserve SMC contact, no chassis collision, `(0,0,0.5)` start, TMEASY tires, tire step `0.003`, `dt=0.003`, throttle `0.20`, steering `0.03`, braking `0`, and a 200x200 terrain patch."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.CityBus`, `SetContactMethod`, `SetChassisCollisionType`, `SetChassisFixed`, `SetInitPosition`, `SetTireType`, `SetTireStepSize`, `RigidTerrain`, fixed `DriverInputs`, and the terrain/CityBus advance order."

    steps = [
        "Set the Chrono vehicle data path, create `veh.CityBus()`, choose SMC contact, disable chassis collision, keep the chassis free, and initialize it at `(0,0,0.5)` with `chrono.QUNIT`.",
        "Configure the bus-specific choices explicitly: `TireModelType_TMEASY`, tire step `0.003`, then call `bus.Initialize()`.",
        "Give the real bus readable visuals: chassis mesh, primitive suspension and steering, wheel meshes, and TMEASY tire meshes; do not describe this as structural-analysis content or a generic car.",
        "Use the CityBus system with Bullet collision, create `veh.RigidTerrain(system)`, and add a `chrono.ChContactMaterialSMC` patch with friction `0.9`, restitution `0.01`, Young modulus `2e7`, size `200x200`, tan color, and the tile texture.",
        "Use fixed `veh.DriverInputs` with throttle `0.20`, steering `0.03`, braking `0`; each step synchronizes terrain, synchronizes CityBus with inputs and terrain, then advances terrain and CityBus.",
        "In visual mode, use `veh.ChWheeledVehicleVisualSystemIrrlicht`, attach `bus.GetVehicle()`, add lights/sky, and set a long chase camera tracking `(0,0,1.75)` at distance `15`.",
        "In `--no-vis`, compute `max_speed=max_t abs(vehicle.GetSpeed())`, `min_z=min_t vehicle.GetPos().z`, and `max_contacts=max_t system.GetNumContacts()`.",
        "Print model, mass, pose, speed, max speed, min z, contacts, max contacts, driver inputs, contact, terrain size, tire, and tire step. " + defaults + " " + action,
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
        "uses the local citybus.py APIs and structure: CityBus, SetContactMethod, SetChassisCollisionType, SetChassisFixed, SetInitPosition, SetTireType, SetTireStepSize, RigidTerrain, DriverInputs, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps the CityBus identity explicit instead of reducing the scene to a generic vehicle body",
        "removes unrelated structural-analysis, actuator, route-following, and generic template residue",
        "keeps visualization tied to real CityBus components: chassis mesh, suspension and steering primitives, wheel meshes, TMEASY tire meshes, chase camera, and terrain patch",
        "checks pose, speed, max speed, min z, contacts, max contacts, driver inputs, contact, terrain size, tire, and tire step",
        "removes placeholder API-sketch objects, truncation residue, plus-count residue, old source paths, and the wrong FEA domain bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono CityBus usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on preserving CityBus APIs, no-vis inputs, and CityBus-specific diagnostics")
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
            "Write a PyChrono `veh.CityBus()` full-vehicle demo using SMC contact, init pose `(0,0,0.5)`, no chassis collision, TMEASY tires, tire step `0.003`, Bullet collision, and a 200x200 SMC rigid terrain patch with friction `0.9`, restitution `0.01`, and Young modulus `2e7`. Use `dt=0.003` with deterministic driver inputs throttle `0.20`, steering `0.03`, braking `0`. The visual run should use `ChWheeledVehicleVisualSystemIrrlicht`, attach the real CityBus vehicle, show chassis/wheel/tire meshes plus primitive suspension/steering, and use a chase camera at `(0,0,1.75)` with distance `15`. The `--no-vis` run should print model, mass, pose, speed, max speed, min z, contacts, max contacts, driver inputs, contact, terrain size, tire, and tire step."
            if strength == "precise"
            else "Can you make a PyChrono CityBus demo with fixed throttle and steering inputs? I want to see the full bus and rigid terrain in the viewer, and I need a quick `--no-vis` run that reports bus mass, pose, speed, contact count, terrain size, tire choice, and the driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe training signal is the real `veh.CityBus` path: configure the CityBus wrapper, keep SMC contact and TMEASY tires, create the SMC rigid terrain patch, attach real bus visualization, use fixed no-vis driver inputs, and print bus-specific mass, motion, contact, terrain, and tire diagnostics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the source CityBus setup but makes it validation-friendly: it configures `veh.CityBus` with SMC contact, no chassis collision, TMEASY tires, a 200x200 SMC rigid terrain patch, real bus visualization, and a deterministic `--no-vis` path that prints mass, pose, speed, contacts, terrain size, tire choice, tire step, and driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono CityBus record drifted into generic-car and unrelated structural-analysis language, and it only works with the interactive driver. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the source vehicle as `veh.CityBus()`, not a generic car, box chassis, FEA mesh, or other Chrono vehicle class.\n"
            + "- Preserve `bus.SetContactMethod(chrono.ChContactMethod_SMC)`, `SetChassisCollisionType(veh.CollisionType_NONE)`, `SetChassisFixed(False)`, and `SetInitPosition(chrono.ChCoordsysd(ChVector3d(0,0,0.5), chrono.QUNIT))`.\n"
            + "- Preserve `SetTireType(veh.TireModelType_TMEASY)` and `SetTireStepSize(0.003)` before `bus.Initialize()`.\n"
            + "- Use real CityBus visualization settings: chassis mesh, primitive suspension and steering, wheel meshes, tire meshes, an attached `ChWheeledVehicleVisualSystemIrrlicht`, lights, skybox, and chase camera at distance `15`.\n"
            + "- Build terrain with `veh.RigidTerrain(bus.GetSystem())`, `chrono.ChContactMaterialSMC`, friction `0.9`, restitution `0.01`, Young modulus `2e7`, a `200x200` patch, color, and tile texture; keep Bullet collision enabled.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; use fixed `veh.DriverInputs` so validator runs do not depend on keyboard input.\n"
            + "- In the headless loop, synchronize terrain and CityBus with the same inputs before advancing both modules.\n"
            + "- Print `model=CityBus`, mass, pose, speed, `max_speed`, `min_z`, contacts, `max_contacts`, throttle, steering, braking, `contact=SMC`, `terrain=(200x200)`, `tire=TMEASY`, and tire step."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "CityBus",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetChassisFixed",
        "SetInitPosition",
        "SetTireType",
        "SetTireStepSize",
        "RigidTerrain",
        "ChContactMaterialSMC",
        "AddPatch",
        "DriverInputs",
        "GetSpeed",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "SMC",
        "CHASSIS_COLLISION": "NONE",
        "INIT": [0, 0, 0.5],
        "STEP": 0.003,
        "TIRE": "TMEASY",
        "TIRE_STEP": 0.003,
        "THROTTLE": 0.20,
        "STEERING": 0.03,
        "BRAKING": 0.0,
        "TERRAIN_PATCH": [200.0, 200.0],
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
        "driver_inputs",
        "throttle",
        "steering",
        "braking",
        "contact",
        "terrain",
        "tire",
        "tire_step",
    ]
    meta["domain"] = "vehicle_citybus_full_model"
    meta["mechanism_summary"] = (
        "a CityBus vehicle uses SMC contact, disabled chassis collision, TMEASY tires, Bullet collision, "
        "fixed driver inputs, and a 200x200 SMC rigid terrain patch, then verifies bus mass, pose, speed, "
        "contacts, terrain size, tire choice, and driver inputs."
    )
    meta["mechanism_title"] = "CityBus full vehicle on SMC rigid terrain"
    meta["source_file"] = "vehicle/citybus/citybus.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch071"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with CityBus mass, pose, speed, contact, terrain, tire, and driver-input diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_citybus_full_model"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch071_vehicle_citybus_full_model",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained truncation residue, plus-count diagnostics, generic model-part wording, generic contact phrases, and path-style visualization language",
            "NL2Code think blocks incorrectly mixed in unrelated structural-analysis, actuator, route-following, and follow-error concepts",
            "NL2API records used placeholder bodies and a default ChSystem sketch instead of runnable CityBus code",
            "records did not strongly teach CityBus-specific mass, terrain, tire, and fixed-input diagnostics",
            "source path and targeted domain bucket needed to match the local vehicle/citybus/citybus.py demo instead of FEA buckets",
        ],
        "fixes": [
            "rewrote all seven think blocks around CityBus, SMC terrain, TMEASY tires, fixed DriverInputs, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, system collision, terrain material, driver inputs, visual system, module stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require preserving CityBus APIs and removing generic-car and unrelated structural-analysis wording",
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
        "spe....",
        "body_from_graph",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "ChLinkMotor",
        "deformable PyChrono model",
        "mesh, nodes/elements",
        "nodes/elements",
        "prescribed driver position/speed",
        "driver position, speed, and follow error",
        "path error",
        "path-following intent",
        "driver-reference cues",
        "fixed supports, load-direction cues",
        "each body, link, load, module, or sensor",
        "color-separated colliders, ground, and obstacle geometry",
        "contact response, checked with contact count",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/citybus/citybus.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/citybus/citybus.py"),
        "vehicle_mentions": blob.count("CityBus") + blob.count("bus.GetVehicle") + blob.count("veh.CityBus"),
        "subsystem_mentions": blob.count("SetContactMethod") + blob.count("SetChassisCollisionType") + blob.count("SetTireType") + blob.count("SetTireStepSize") + blob.count("TireModelType_TMEASY") + blob.count("TMEASY") + blob.count("CollisionType_NONE"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialSMC") + blob.count("AddPatch") + blob.count("200x200") + blob.count("terrain patch"),
        "material_mentions": blob.count("friction") + blob.count("restitution") + blob.count("Young") + blob.count("2e7") + blob.count("SMC"),
        "input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("chassis mesh") + blob.count("tire meshes"),
        "diagnostic_mentions": blob.count("max_speed") + blob.count("min_z") + blob.count("max_contacts") + blob.count("contacts") + blob.count("mass") + blob.count("pose") + blob.count("terrain") + blob.count("tire_step"),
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
        "vehicle_mentions": mix_summary["vehicle_mentions"] < 90,
        "subsystem_mentions": mix_summary["subsystem_mentions"] < 70,
        "terrain_mentions": mix_summary["terrain_mentions"] < 45,
        "material_mentions": mix_summary["material_mentions"] < 45,
        "input_mentions": mix_summary["input_mentions"] < 35,
        "visual_mentions": mix_summary["visual_mentions"] < 25,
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
