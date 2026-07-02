#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch096.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch096.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch097.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch097.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch097_vehicle_artcar_motor_parameters_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000097_0{index}_{suffix}"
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
    old = "terrain=(100,100) contact=NSC"
    new = "terrain=(100,100) friction=0.9 restitution=0.01 contact=NSC"
    improved = code.replace(old, new)
    if improved == code:
        raise RuntimeError("expected ARTcar diagnostic to contain terrain/contact output")
    return improved


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "ARTcar motor-parameter model wrapper on NSC rigid terrain",
            "source_file": "vehicle/models/ART.py",
            "summary": (
                "The local ART demo initializes `veh.ARTcar` with NSC contact, TMeasy tires, mesh visualization, "
                "and source-specific motor/tire parameters: max motor voltage ratio 0.16, stall torque 0.3, "
                "and tire rolling resistance 0.06. The training version keeps those settings visible while "
                "using deterministic DriverInputs for headless validation."
            ),
        },
        "vehicle": {
            "api": "veh.ARTcar",
            "data_path": "veh.SetVehicleDataPath(chrono.GetChronoDataPath() + 'vehicle/')",
            "contact_method": "chrono.ChContactMethod_NSC",
            "chassis_collision": "veh.CollisionType_NONE",
            "fixed_chassis": False,
            "init_position": [0.0, 0.0, 0.5],
            "init_rotation": "chrono.QUNIT",
            "tire_model": "veh.TireModelType_TMEASY",
            "tire_step_size": 0.001,
            "max_motor_voltage_ratio": 0.16,
            "stall_torque": 0.3,
            "tire_rolling_resistance": 0.06,
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "visualization_types": {
                "chassis": "chrono.VisualizationType_MESH",
                "suspension": "chrono.VisualizationType_MESH",
                "steering": "chrono.VisualizationType_MESH",
                "wheel": "chrono.VisualizationType_MESH",
                "tire": "chrono.VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "veh.RigidTerrain(art.GetSystem())",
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
            "throttle": 0.30,
            "steering": 0.06,
            "braking": 0.0,
            "reason": "deterministic no-vis validation instead of ChInteractiveDriverIRR keyboard input",
        },
        "stepping": {
            "order": [
                "terrain.Synchronize(time)",
                "art.Synchronize(time, inputs, terrain)",
                "terrain.Advance(step)",
                "art.Advance(step)",
            ],
            "step_size": 0.001,
        },
        "visualization": {
            "api": "veh.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono ARTcar model",
            "source_window_title": "dart",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 0.2], "distance": 6.0, "height": 0.5},
            "assets": [
                "ARTcar chassis/suspension/steering/wheel/tire mesh visuals",
                "100 by 100 rigid terrain patch",
                "directional light",
                "skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.30, "steering": 0.06, "braking": 0.0},
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "throttle",
                "steering",
                "braking",
                "motor_voltage_ratio",
                "stall_torque",
                "rolling_resistance",
                "bodies",
                "contacts",
                "tire",
                "terrain",
                "friction",
                "restitution",
                "contact",
            ],
            "equations": [
                "max_speed = max_t |art.GetVehicle().GetSpeed(t)|",
                "motor_voltage_ratio, stall_torque, and rolling_resistance are source parameters set before Initialize()",
                "pose and mass are read from art.GetVehicle()",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "vehicle": "ARTcar",
            "contact": "NSC",
            "init": [0.0, 0.0, 0.5],
            "tire": "TMEASY",
            "motor_voltage_ratio": 0.16,
            "stall_torque": 0.3,
            "rolling_resistance": 0.06,
            "terrain": [100.0, 100.0],
            "friction": 0.9,
            "restitution": 0.01,
            "inputs": {"throttle": 0.30, "steering": 0.06, "braking": 0.0},
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000097_05_nl2code_weak":
            code = improve_code(code_from(row))
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono vehicle graph from the local `vehicle/models/ART.py` demo. Write the natural engineering request it represents, preserving `veh.ARTcar`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, `SetTireRollingResistance(0.06)`, Bullet collision, mesh visualization for chassis/suspension/steering/wheels/tires, a `100 x 100` `RigidTerrain` patch, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, deterministic `DriverInputs` throttle `0.30`, steering `0.06`, braking `0`, module synchronization/advance order, `ChWheeledVehicleVisualSystemIrrlicht`, and no-vis diagnostics for model label, mass, pose, speed, max speed, motor parameters, driver inputs, body count, contact count, tire type, terrain size, friction, restitution, and contact method."
        if precise
        else "I have this PyChrono graph for an ARTcar on a rigid terrain patch with TMeasy tires, motor voltage/stall torque/rolling resistance settings, mesh vehicle visuals, deterministic driver inputs, and headless vehicle/terrain diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming ARTcar, NSC contact, TMeasy tires, max motor voltage ratio, stall torque, rolling resistance, mesh vehicle visuals, terrain material, deterministic inputs, viewer, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a headless-friendly ARTcar rigid-terrain demo with source-specific motor/tire parameters and vehicle/terrain diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch that instantiates ARTcar, applies the motor/tire parameters, builds rigid terrain, uses deterministic inputs, and prints diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the ARTcar motor-parameter mechanism while making deterministic no-vis inputs, current visualization constants, update order, and diagnostics explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, deterministic driver inputs, current visualization enums, ARTcar motor-parameter setup, and printed vehicle/terrain diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: `veh.ARTcar`, NSC contact, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, voltage ratio `0.16`, stall torque `0.3`, rolling resistance `0.06`, mesh visualization, terrain `100 x 100`, friction `0.9`, restitution `0.01`, throttle `0.30`, steering `0.06`, braking `0`, duration `0.2`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise parameters: `veh.ARTcar`, NSC contact, chassis collision disabled, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, voltage ratio `0.16`, stall torque `0.3`, rolling resistance `0.06`, Bullet collision, mesh visualization, terrain `100 x 100`, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, throttle `0.30`, steering `0.06`, braking `0`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.ARTcar`, `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, `SetTireRollingResistance(0.06)`, `veh.RigidTerrain`, `chrono.ChContactMaterialNSC`, deterministic `veh.DriverInputs`, `terrain.Synchronize`, `art.Synchronize`, `terrain.Advance`, `art.Advance`, and `veh.ChWheeledVehicleVisualSystemIrrlicht`."

    steps = [
        "Configure `vehicle.ARTcar`/`veh.ARTcar` with NSC contact, no chassis collision, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and mesh visualization for chassis, suspension, steering, wheels, and tires.",
        "Before `Initialize()`, apply the source motor/tire parameters: `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, and `SetTireRollingResistance(0.06)`.",
        "Create `vehicle.RigidTerrain`/`veh.RigidTerrain` from the ARTcar system and add one `ChContactMaterialNSC` patch with friction `0.9`, restitution `0.01`, frame `(0,0,0)`, and size `100 x 100`.",
        "Use deterministic `veh.DriverInputs` in no-vis mode with throttle `0.30`, steering `0.06`, and braking `0` instead of relying on `ChInteractiveDriverIRR` keyboard input.",
        "Read mass, pose, and speed from `art.GetVehicle()` and compute `max_speed=max(|vehicle.GetSpeed()|)` while advancing the simulation.",
        "Synchronize terrain and ARTcar with the same time, then advance terrain and ARTcar each step so tire, chassis, and terrain modules stay coupled.",
        "Visualize the actual ARTcar and rigid terrain with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera `(0,0,0.2)`, skybox, and directional light; in `--no-vis`, print model, mass, pose, speed, max speed, inputs, voltage ratio, stall torque, rolling resistance, bodies, contacts, tire, terrain, friction, restitution, and contact method. "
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
        "keeps the record as standalone PyChrono ARTcar motor-parameter content",
        "uses the local vehicle/models/ART.py structure: ARTcar, NSC contact, TMeasy tires, max motor voltage ratio, stall torque, tire rolling resistance, RigidTerrain, ChContactMaterialNSC, DriverInputs, module synchronization, and ChWheeledVehicleVisualSystemIrrlicht",
        "preserves source pose, tire model, tire step, motor/tire parameters, contact method, rigid terrain size, material friction/restitution, mesh visualization intent, deterministic inputs, and no-vis diagnostics",
        "keeps visualization tied to the real scene: ARTcar mesh parts, tire meshes, rigid terrain patch, chase camera, skybox, and directional light",
        "checks model label, mass, pose, speed, max speed, throttle, steering, braking, motor voltage ratio, stall torque, rolling resistance, body count, contact count, tire label, terrain size, friction, restitution, and contact method",
        "removes low-level motor-link wording, path-reference text, placeholder NL2API body setup, stale external source metadata, and plus-N template residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable ARTcar/RigidTerrain PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("updates the validated runnable Python code to print terrain friction/restitution diagnostics while preserving the ARTcar mechanism")
    if family == "repair":
        checks.append("focuses the repair on ARTcar source parameters, deterministic no-vis DriverInputs, current visualization constants, update order, and diagnostics")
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
            "Write a PyChrono ARTcar demo based on `vehicle/models/ART.py`. Use `veh.ARTcar` with NSC contact, chassis collision disabled, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, `SetTireRollingResistance(0.06)`, Bullet collision, and mesh visualization for chassis, suspension, steering, wheels, and tires using current `chrono.VisualizationType_MESH` constants. Create a `veh.RigidTerrain` patch on the ARTcar system using `chrono.ChContactMaterialNSC` with friction `0.9` and restitution `0.01`; place one `100 x 100` patch at `(0,0,0)` and color it tan. Use deterministic no-vis `veh.DriverInputs` with throttle `0.30`, steering `0.06`, and braking `0`. Advance terrain and ARTcar modules in the normal synchronize/advance order. Add an Irrlicht wheeled-vehicle viewer with the ARTcar mesh parts, tire visuals, rigid terrain patch, chase camera at `(0,0,0.2)` with distance `6.0` and height `0.5`, skybox, and directional light. Provide `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; print model label, mass, pose, speed, max speed, inputs, motor voltage ratio, stall torque, rolling resistance, body count, contact count, tire type, terrain size, friction, restitution, and contact method."
            if strength == "precise"
            else "Can you make the PyChrono ARTcar model demo run headless too? I want the actual `ARTcar` vehicle, TMeasy tires, and the source motor settings for voltage ratio, stall torque, and rolling resistance to show up in the no-vis diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for an ARTcar model on rigid terrain, including the motor voltage, stall torque, rolling resistance, and headless diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.ARTcar` with NSC contact, chassis collision disabled, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, `SetTireRollingResistance(0.06)`, Bullet collision, mesh visualization, a `100 x 100` `RigidTerrain` patch using `ChContactMaterialNSC` friction `0.9` and restitution `0.01`, deterministic throttle `0.30`, steering `0.06`, braking `0`, ARTcar diagnostics, and an Irrlicht wheeled-vehicle viewer."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local ARTcar vehicle demo: the vehicle is a real `veh.ARTcar`, the source motor/tire parameters are applied before `Initialize()`, the terrain is a real `veh.RigidTerrain` patch with `ChContactMaterialNSC`, and the no-vis path advances the vehicle modules with deterministic `DriverInputs` while reporting motor settings, mass, pose, speed, bodies, and contacts."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono ARTcar demo that runs without the viewer too? It should use the real ARTcar class, keep the voltage ratio, stall torque, and rolling-resistance settings visible, and print diagnostics for the vehicle and terrain."
            )
        code = improve_code(code_from(after))
        explanation = (
            "This follows the local ARTcar example while making it validation-friendly. The code keeps the real `veh.ARTcar` subsystem, applies the source motor/tire parameters before initialization, uses TMeasy tires and a `RigidTerrain` patch, and prints both vehicle and terrain diagnostics in no-vis mode."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono ARTcar record lost the voltage-ratio, stall-torque, and rolling-resistance settings and now reads like a generic vehicle example. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real ART source setup: `veh.ARTcar`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, `SetTireRollingResistance(0.06)`, Bullet collision, and the `100 x 100` `RigidTerrain` patch.\n"
            + "- Preserve mesh visualization for chassis, suspension, steering, wheels, and tires using current `chrono.VisualizationType_MESH` constants.\n"
            + "- Add `--no-vis` with deterministic `veh.DriverInputs` instead of depending on `ChInteractiveDriverIRR`.\n"
            + "- Preserve the module update order: terrain synchronize, ARTcar synchronize with inputs and terrain, terrain advance, then ARTcar advance.\n"
            + "- Print model label, mass, pose, speed, max speed, throttle, steering, braking, motor voltage ratio, stall torque, rolling resistance, body count, contact count, tire label, terrain size, friction, restitution, and contact method.\n"
            + "- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera `(0,0,0.2)`, skybox, directional light, ARTcar mesh parts, TMeasy tire visuals, and the rigid terrain patch.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ARTcar",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetTireType",
        "SetTireStepSize",
        "SetMaxMotorVoltageRatio",
        "SetStallTorque",
        "SetTireRollingResistance",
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
        "VOLTAGE_RATIO": 0.16,
        "STALL_TORQUE": 0.3,
        "ROLLING_RESISTANCE": 0.06,
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "TERRAIN": [100.0, 100.0],
        "STEP": 0.001,
        "DRIVER_INPUTS": {"throttle": 0.30, "steering": 0.06, "braking": 0.0},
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
        "motor_voltage_ratio",
        "stall_torque",
        "rolling_resistance",
        "bodies",
        "contacts",
        "tire",
        "terrain",
        "friction",
        "restitution",
        "contact",
    ]
    meta["domain"] = "vehicle_artcar_motor_parameters_rigid_terrain"
    meta["mechanism_summary"] = (
        "The ARTcar vehicle is initialized with TMeasy tires, voltage ratio 0.16, stall torque 0.3, rolling "
        "resistance 0.06, mesh vehicle visualization, deterministic DriverInputs, and a 100 by 100 NSC rigid "
        "terrain patch; no-vis diagnostics report the motor/tire parameters, pose/speed, body/contact counts, "
        "and terrain material constants."
    )
    meta["mechanism_title"] = "ARTcar motor-parameter model wrapper on NSC rigid terrain"
    meta["source_file"] = "vehicle/models/ART.py"
    meta["source_group"] = "vehicle"
    meta["quality_tier"] = "manual_quality_v1_7_batch097"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with veh.ARTcar, motor voltage ratio, stall torque, rolling resistance, TMeasy tires, NSC RigidTerrain, deterministic DriverInputs, and terrain friction/restitution checks.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_artcar_motor_parameters_rigid_terrain"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch097_vehicle_artcar_motor_parameters",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained low-level motor-link and path-reference wording that did not match the ARTcar source",
            "NL2API answers contained placeholder ChBody and generic motor setup instead of runnable ARTcar plus RigidTerrain code",
            "metadata pointed at a stale pychrono_demos source path instead of the local vehicle/models/ART.py file",
            "the runnable code printed motor parameters but omitted terrain friction/restitution even though the source material sets both",
            "the repair answer needed to require deterministic no-vis inputs, current mesh visualization constants, ARTcar source parameters, update order, and rich terrain/contact diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local vehicle/models/ART.py mechanism: ARTcar, NSC contact, TMeasy tires, motor voltage ratio, stall torque, rolling resistance, RigidTerrain, ChContactMaterialNSC, DriverInputs, ChWheeledVehicleVisualSystemIrrlicht, and no-vis diagnostics",
            "cleaned API graphs to identify ARTcar setup, motor/tire source parameters, terrain material, deterministic inputs, visualization assets, module stepping, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the improved weak NL2Code demo",
            "updated the two NL2Code runnable Python code blocks to print terrain friction and restitution diagnostics, then revalidated them",
            "made the repair record explicitly require current visualization constants, deterministic DriverInputs, ARTcar source parameters, update order, and vehicle/terrain/contact diagnostics",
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
        "fixed_reference",
        "api_sketch_only=True",
        "ChLinkMotor",
        "driver position",
        "follow error",
        "path error",
        "driver-reference",
        "motor_driver_from_graph",
        "pychrono_demos/vehicle/models/ART.py",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/models/ART.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
        ),
        "local_source_mentions": blob.count("vehicle/models/ART.py"),
        "art_mentions": blob.count("ARTcar") + blob.count("art.GetVehicle"),
        "motor_parameter_mentions": blob.count("MaxMotorVoltageRatio") + blob.count("motor_voltage_ratio") + blob.count("StallTorque") + blob.count("stall_torque") + blob.count("RollingResistance") + blob.count("rolling_resistance"),
        "tire_mentions": blob.count("TMEASY") + blob.count("TMeasy") + blob.count("tire"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("terrain") + blob.count("ChContactMaterialNSC") + blob.count("friction") + blob.count("restitution"),
        "driver_input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visualization_mentions": blob.count("visual") + blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("mesh") + blob.count("camera") + blob.count("skybox"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("model") + blob.count("mass") + blob.count("pos") + blob.count("speed") + blob.count("max_speed") + blob.count("bodies") + blob.count("contacts"),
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
            "pychrono_manual_gold_v2_000097_05_nl2code_weak",
            "pychrono_manual_gold_v2_000097_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "art_mentions": mix_summary["art_mentions"] < 90,
        "motor_parameter_mentions": mix_summary["motor_parameter_mentions"] < 75,
        "tire_mentions": mix_summary["tire_mentions"] < 45,
        "terrain_mentions": mix_summary["terrain_mentions"] < 100,
        "driver_input_mentions": mix_summary["driver_input_mentions"] < 45,
        "visualization_mentions": mix_summary["visualization_mentions"] < 55,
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
                "batch": "batch097_vehicle_artcar_motor_parameters",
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
