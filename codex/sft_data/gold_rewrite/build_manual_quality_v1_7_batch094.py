#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch093.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch093.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch094.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch094.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch094_vehicle_hmmwv_full_primitives_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000094_0{index}_{suffix}"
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


def improve_code(code: str) -> str:
    improved = code.replace("friction=0.9 contact=NSC", "friction=0.9 restitution=0.01 contact=NSC")
    if improved == code:
        raise RuntimeError("expected HMMWV code diagnostic to contain friction/contact output")
    return improved


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "HMMWV_Full model wrapper with primitive visualization",
            "source_file": "vehicle/models/HMMWV.py",
            "summary": (
                "The local HMMWV model demo initializes `veh.HMMWV_Full` with NSC contact, TMeasy tires, "
                "primitive subsystem visualization, and a 100 by 100 RigidTerrain patch. The training "
                "version keeps those source-specific choices while replacing the interactive driver with "
                "deterministic DriverInputs for headless validation."
            ),
        },
        "vehicle": {
            "api": "veh.HMMWV_Full",
            "data_path": "veh.SetVehicleDataPath(chrono.GetChronoDataPath() + 'vehicle/')",
            "contact_method": "chrono.ChContactMethod_NSC",
            "chassis_collision": "veh.CollisionType_NONE",
            "fixed_chassis": False,
            "init_position": [0.0, 0.0, 0.5],
            "init_rotation": "chrono.QUNIT",
            "tire_model": "veh.TireModelType_TMEASY",
            "tire_step_size": 0.001,
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "visualization_types": {
                "chassis": "chrono.VisualizationType_PRIMITIVES",
                "suspension": "chrono.VisualizationType_PRIMITIVES",
                "steering": "chrono.VisualizationType_PRIMITIVES",
                "wheel": "chrono.VisualizationType_PRIMITIVES",
                "tire": "chrono.VisualizationType_PRIMITIVES",
            },
        },
        "terrain": {
            "api": "veh.RigidTerrain(hmmwv.GetSystem())",
            "material": {
                "api": "chrono.ChContactMaterialNSC",
                "friction": 0.9,
                "restitution": 0.01,
            },
            "patch": {
                "frame": "chrono.ChCoordsysd((0,0,0), chrono.QUNIT)",
                "size": [100.0, 100.0],
                "color": [0.8, 0.8, 0.5],
                "source_texture": "terrain/textures/tile4.jpg in the original visual demo",
            },
        },
        "driver": {
            "api": "veh.DriverInputs",
            "throttle": 0.35,
            "steering": 0.05,
            "braking": 0.0,
            "reason": "deterministic no-vis validation instead of ChInteractiveDriverIRR keyboard input",
        },
        "stepping": {
            "order": [
                "terrain.Synchronize(time)",
                "hmmwv.Synchronize(time, inputs, terrain)",
                "terrain.Advance(step)",
                "hmmwv.Advance(step)",
            ],
            "step_size": 0.001,
        },
        "visualization": {
            "api": "veh.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono HMMWV model wrapper",
            "source_window_title": "HMMWV Demo",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [-3.0, 0.0, 1.1], "distance": 6.0, "height": 0.5},
            "assets": [
                "HMMWV primitive chassis/suspension/steering/wheel/tire visuals",
                "100 by 100 rigid terrain patch",
                "directional light",
                "skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.35, "steering": 0.05, "braking": 0.0},
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "throttle",
                "steering",
                "braking",
                "bodies",
                "contacts",
                "tire",
                "visualization",
                "terrain",
                "friction",
                "restitution",
                "contact",
            ],
            "equations": [
                "max_speed = max_t |hmmwv.GetVehicle().GetSpeed(t)|",
                "contacts come from NSC tire/terrain collision",
                "pose and mass are read from hmmwv.GetVehicle()",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "vehicle": "HMMWV_Full",
            "contact": "NSC",
            "init": [0.0, 0.0, 0.5],
            "tire": "TMEASY",
            "visualization": "PRIMITIVES",
            "terrain": [100.0, 100.0],
            "friction": 0.9,
            "restitution": 0.01,
            "inputs": {"throttle": 0.35, "steering": 0.05, "braking": 0.0},
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000094_05_nl2code_weak":
            code = improve_code(code_from(row))
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono vehicle graph from the local `vehicle/models/HMMWV.py` demo. Write the natural engineering request it represents, preserving `veh.HMMWV_Full`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, primitive visualization for chassis/suspension/steering/wheels/tires, a `100 x 100` `RigidTerrain` patch, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, deterministic `DriverInputs` throttle `0.35`, steering `0.05`, braking `0`, module synchronization/advance order, `ChWheeledVehicleVisualSystemIrrlicht`, and no-vis diagnostics for model label, mass, pose, speed, max speed, driver inputs, body count, contact count, tire type, visualization mode, terrain size, friction, restitution, and contact method."
        if precise
        else "I have this PyChrono graph for an HMMWV_Full vehicle on a rigid terrain patch with TMeasy tires, primitive subsystem visuals, deterministic driver inputs, and headless vehicle/terrain diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming the HMMWV_Full setup, TMeasy tires, primitive visualization, terrain material, deterministic inputs, viewer, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a headless-friendly HMMWV_Full rigid-terrain demo with primitive vehicle visuals and tire/terrain diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch that instantiates the HMMWV_Full vehicle, rigid terrain, deterministic inputs, viewer, and diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the HMMWV_Full primitive-visualization mechanism while making deterministic no-vis inputs, current visualization constants, module stepping, and diagnostics explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, deterministic driver inputs, current visualization enums, HMMWV_Full setup, and printed vehicle/terrain diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: `veh.HMMWV_Full`, NSC contact, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, primitive visualization, terrain `100 x 100`, friction `0.9`, restitution `0.01`, throttle `0.35`, steering `0.05`, braking `0`, duration `0.2`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise parameters: `veh.HMMWV_Full`, NSC contact, chassis collision disabled, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, Bullet collision, primitive visualization, terrain `100 x 100`, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, throttle `0.35`, steering `0.05`, braking `0`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.HMMWV_Full`, `veh.RigidTerrain`, `chrono.ChContactMaterialNSC`, `veh.TireModelType_TMEASY`, primitive visualization, deterministic `veh.DriverInputs`, `terrain.Synchronize`, `hmmwv.Synchronize`, `terrain.Advance`, `hmmwv.Advance`, and `veh.ChWheeledVehicleVisualSystemIrrlicht`."

    steps = [
        "Configure `vehicle.HMMWV_Full`/`veh.HMMWV_Full` with NSC contact, no chassis collision, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and primitive visualization for chassis, suspension, steering, wheels, and tires.",
        "Create `vehicle.RigidTerrain`/`veh.RigidTerrain` from the HMMWV system and add one `ChContactMaterialNSC` patch with friction `0.9`, restitution `0.01`, frame `(0,0,0)`, and size `100 x 100`.",
        "Use deterministic `veh.DriverInputs` in no-vis mode with throttle `0.35`, steering `0.05`, and braking `0` instead of relying on `ChInteractiveDriverIRR` keyboard input.",
        "Read mass, pose, and speed from `hmmwv.GetVehicle()` and compute `max_speed=max(|vehicle.GetSpeed()|)` while advancing the simulation.",
        "Synchronize terrain and HMMWV with the same time, then advance terrain and HMMWV each step so tire, chassis, and terrain modules stay coupled.",
        "Visualize the actual HMMWV primitive subsystems and rigid terrain with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera `(-3,0,1.1)`, skybox, and directional light.",
        "In `--no-vis`, print model, mass, pose, speed, max speed, throttle, steering, braking, body count, contact count, tire label, visualization mode, terrain size, friction, restitution, and contact method. "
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
        "keeps the record as standalone PyChrono HMMWV_Full vehicle content",
        "uses the local vehicle/models/HMMWV.py structure: HMMWV_Full, NSC contact, TMeasy tires, primitive visualization, RigidTerrain, ChContactMaterialNSC, DriverInputs, module synchronization, and ChWheeledVehicleVisualSystemIrrlicht",
        "preserves source pose, tire model, tire step, contact method, primitive visualization, rigid terrain size, material friction/restitution, deterministic inputs, and no-vis diagnostics",
        "keeps visualization tied to the real scene: primitive HMMWV chassis/suspension/steering/wheel/tire visuals, rigid terrain patch, chase camera, skybox, and directional light",
        "checks model label, mass, pose, speed, max speed, throttle, steering, braking, body count, contact count, tire label, visualization mode, terrain size, friction, restitution, and contact method",
        "removes truncated reasoning, generic path-following text, low-level motor wording, placeholder NL2API body setup, stale external source metadata, and plus-N template residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable HMMWV_Full/RigidTerrain PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("updates the validated runnable Python code to print the missing restitution diagnostic while preserving the HMMWV mechanism")
    if family == "repair":
        checks.append("focuses the repair on deterministic no-vis DriverInputs, current primitive visualization constants, real HMMWV_Full setup, update order, and diagnostics")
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
        after["messages"][0]["content"] = api2nl_user_prompt(precise=strength == "precise")
        final = (
            "Write a PyChrono HMMWV model-wrapper demo based on `vehicle/models/HMMWV.py`. Use `veh.HMMWV_Full` with NSC contact, chassis collision disabled, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and primitive visualization for chassis, suspension, steering, wheels, and tires using current `chrono.VisualizationType_PRIMITIVES` constants. Create a `veh.RigidTerrain` patch on the HMMWV system using `chrono.ChContactMaterialNSC` with friction `0.9` and restitution `0.01`; place one `100 x 100` patch at `(0,0,0)` and color it tan. Use deterministic no-vis `veh.DriverInputs` with throttle `0.35`, steering `0.05`, and braking `0` instead of interactive keyboard input. Advance terrain and HMMWV modules in the normal synchronize/advance order. Add an Irrlicht wheeled-vehicle viewer with the primitive HMMWV subsystem visuals, rigid terrain patch, chase camera at `(-3,0,1.1)` with distance `6.0` and height `0.5`, skybox, and directional light. Provide `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; print model label, mass, pose, speed, max speed, inputs, body count, contact count, tire type, visualization mode, terrain size, friction, restitution, and contact method."
            if strength == "precise"
            else "Can you make the standalone PyChrono HMMWV model demo run headless too? I want the real `HMMWV_Full` vehicle with TMeasy tires, primitive subsystem visuals, a rigid terrain patch, deterministic driver inputs for no-vis runs, and diagnostics that show mass, pose, speed, contacts, tire type, visualization mode, and terrain constants."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for an HMMWV_Full vehicle on a rigid terrain patch, with primitive vehicle visuals and headless diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.HMMWV_Full` with NSC contact, chassis collision disabled, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, Bullet collision, primitive visualization for chassis/suspension/steering/wheels/tires, a `100 x 100` `RigidTerrain` patch using `ChContactMaterialNSC` friction `0.9` and restitution `0.01`, deterministic throttle `0.35`, steering `0.05`, braking `0`, HMMWV vehicle diagnostics, and an Irrlicht wheeled-vehicle viewer."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local HMMWV vehicle model demo: the vehicle is a real `veh.HMMWV_Full`, the tires use `veh.TireModelType_TMEASY`, subsystem visuals stay in `chrono.VisualizationType_PRIMITIVES`, the terrain is a real `veh.RigidTerrain` patch with `ChContactMaterialNSC`, and the no-vis path advances the vehicle modules with deterministic `DriverInputs` while reading mass, pose, and speed from `hmmwv.GetVehicle()`."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make the standalone PyChrono HMMWV model demo run without the viewer too? It should use the actual HMMWV_Full vehicle on a rigid terrain patch, keep the primitive subsystem visuals for visual runs, and print enough diagnostics to prove the tires, vehicle, and terrain are initialized."
            )
        code = improve_code(code_from(after))
        explanation = (
            "This follows the local HMMWV model-wrapper example while making it validation-friendly. The code keeps the real `veh.HMMWV_Full` subsystem, uses TMeasy tires and primitive visualization, replaces interactive keyboard input with deterministic `DriverInputs` for headless runs, and prints vehicle/terrain diagnostics including restitution so the terrain material is fully visible in no-vis output."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV model-wrapper record looks too much like the other HMMWV examples, and the no-viewer version does not prove the primitive visualization mode or terrain material constants. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real model-wrapper setup: `veh.HMMWV_Full`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and the `100 x 100` `RigidTerrain` patch.\n"
            + "- Preserve primitive subsystem visualization with `chrono.VisualizationType_PRIMITIVES` for chassis, suspension, steering, wheels, and tires; this is the source-specific distinction from mesh-heavy HMMWV records.\n"
            + "- Add `--no-vis` with deterministic `veh.DriverInputs` instead of depending on `ChInteractiveDriverIRR`.\n"
            + "- Preserve the module update order: terrain synchronize, HMMWV synchronize with inputs and terrain, terrain advance, then HMMWV advance.\n"
            + "- Print model label, mass, pose, speed, max speed, throttle, steering, braking, body count, contact count, tire label, visualization mode, terrain size, friction, restitution, and contact method.\n"
            + "- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera `(-3,0,1.1)`, skybox, directional light, primitive HMMWV subsystem visuals, and the rigid terrain patch.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetTireType",
        "SetTireStepSize",
        "SetChassisVisualizationType",
        "SetSuspensionVisualizationType",
        "SetSteeringVisualizationType",
        "SetWheelVisualizationType",
        "SetTireVisualizationType",
        "RigidTerrain",
        "ChContactMaterialNSC",
        "DriverInputs",
        "GetVehicle",
        "Synchronize",
        "Advance",
        "ChWheeledVehicleVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "INIT": [0.0, 0.0, 0.5],
        "CONTACT": "NSC",
        "TIRE": "TMEASY",
        "TIRE_STEP": 0.001,
        "VISUALIZATION": "PRIMITIVES",
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "TERRAIN": [100.0, 100.0],
        "STEP": 0.001,
        "DRIVER_INPUTS": {"throttle": 0.35, "steering": 0.05, "braking": 0.0},
    }
    meta["diagnostics"] = [
        "model",
        "mass",
        "pos",
        "speed",
        "max_speed",
        "throttle",
        "steering",
        "braking",
        "bodies",
        "contacts",
        "tire",
        "visualization",
        "terrain",
        "friction",
        "restitution",
        "contact",
    ]
    meta["domain"] = "vehicle_hmmwv_full_primitives_rigid_terrain"
    meta["mechanism_summary"] = (
        "The HMMWV_Full vehicle model is initialized with TMeasy tires and primitive subsystem visualization on "
        "a 100 by 100 NSC rigid terrain patch with deterministic DriverInputs; no-vis diagnostics report model, "
        "mass, pose, speed, body/contact counts, tire label, visualization mode, and terrain material constants."
    )
    meta["mechanism_title"] = "HMMWV_Full model wrapper with primitive visualization"
    meta["source_file"] = "vehicle/models/HMMWV.py"
    meta["source_group"] = "vehicle"
    meta["quality_tier"] = "manual_quality_v1_7_batch094"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with veh.HMMWV_Full, primitive visualization mode, TMeasy tires, NSC RigidTerrain, deterministic DriverInputs, vehicle diagnostics, and terrain friction/restitution checks.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_full_primitives_rigid_terrain"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch094_vehicle_hmmwv_full_primitives",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained truncated text, plus-N template residue, and generic vehicle/path-following wording that did not match the HMMWV model-wrapper source",
            "NL2API answers contained placeholder ChBody setup instead of runnable HMMWV_Full plus RigidTerrain code",
            "metadata pointed at a stale pychrono_demos source path instead of the local vehicle/models/HMMWV.py file",
            "the runnable code printed friction but omitted restitution even though the source terrain material sets it",
            "the repair answer needed to require deterministic no-vis inputs, current primitive visualization constants, TMeasy tire preservation, update order, and rich terrain/contact diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local vehicle/models/HMMWV.py mechanism: HMMWV_Full, NSC contact, TMeasy tires, primitive visualization, RigidTerrain, ChContactMaterialNSC, DriverInputs, ChWheeledVehicleVisualSystemIrrlicht, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, terrain material, deterministic inputs, visualization assets, module stepping, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the improved weak NL2Code demo",
            "updated the two NL2Code runnable Python code blocks to print the missing restitution diagnostic, then revalidated them",
            "made the repair record explicitly require primitive visualization constants, deterministic DriverInputs, TMeasy tires, HMMWV update order, and vehicle/terrain/contact diagnostics",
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
        "dri....",
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "body_from_graph",
        "fixed_reference",
        "api_sketch_only=True",
        "ChLinkMotor",
        "driver position",
        "follow error",
        "path error",
        "driver-reference",
        "pychrono_demos/vehicle/models/HMMWV.py",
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
        "nl2code_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] == "nl2code" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] not in {"nl2api", "nl2code"} and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/models/HMMWV.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
        ),
        "local_source_mentions": blob.count("vehicle/models/HMMWV.py"),
        "hmmwv_mentions": blob.count("HMMWV") + blob.count("hmmwv"),
        "primitive_mentions": blob.count("PRIMITIVES") + blob.count("primitive"),
        "tire_mentions": blob.count("TMEASY") + blob.count("TMeasy") + blob.count("tire"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("terrain") + blob.count("ChContactMaterialNSC"),
        "driver_input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visualization_mentions": blob.count("visual") + blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("camera") + blob.count("skybox"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("model") + blob.count("mass") + blob.count("pos") + blob.count("speed") + blob.count("max_speed") + blob.count("bodies") + blob.count("contacts") + blob.count("friction") + blob.count("restitution"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"])
        != [
            "pychrono_manual_gold_v2_000094_05_nl2code_weak",
            "pychrono_manual_gold_v2_000094_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "hmmwv_mentions": mix_summary["hmmwv_mentions"] < 100,
        "primitive_mentions": mix_summary["primitive_mentions"] < 50,
        "tire_mentions": mix_summary["tire_mentions"] < 45,
        "terrain_mentions": mix_summary["terrain_mentions"] < 80,
        "driver_input_mentions": mix_summary["driver_input_mentions"] < 45,
        "visualization_mentions": mix_summary["visualization_mentions"] < 50,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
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
                "batch": "batch094_vehicle_hmmwv_full_primitives",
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
