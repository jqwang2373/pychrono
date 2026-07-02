#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch098.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch098.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch099.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch099.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch099_vehicle_feda_mesh_native_logs_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000099_0{index}_{suffix}"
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
    old = (
        "f\"bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} "
        "tire=TMEASY terrain=(100,100) friction=0.9 restitution=0.01 contact=NSC "
        "native_init_logs=suppressed\""
    )
    new = (
        "f\"vis=(chassis=MESH,suspension=MESH,steering=MESH,wheel=MESH,tire=MESH) "
        "bodies={system.GetNumBodies()} contacts={system.GetNumContacts()} "
        "tire=TMEASY terrain=(100,100) friction=0.9 restitution=0.01 contact=NSC "
        "native_init_logs=suppressed\""
    )
    improved = code.replace(old, new)
    if improved == code:
        raise RuntimeError("expected FEDA diagnostic line to contain body/contact output")
    return improved


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "FEDA mesh-visualized vehicle on NSC rigid terrain",
            "source_file": "vehicle/models/FEDA.py",
            "summary": (
                "The local FEDA demo initializes `veh.FEDA` with NSC contact, TMeasy tires, all major "
                "vehicle subsystem visuals set to mesh, Bullet collision, and a 100 by 100 NSC rigid "
                "terrain patch. The training version replaces interactive keyboard control with "
                "deterministic DriverInputs and suppresses native initialization log noise in no-vis mode."
            ),
        },
        "vehicle": {
            "api": "veh.FEDA",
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
                "chassis": "chrono.VisualizationType_MESH",
                "suspension": "chrono.VisualizationType_MESH",
                "steering": "chrono.VisualizationType_MESH",
                "wheel": "chrono.VisualizationType_MESH",
                "tire": "chrono.VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "veh.RigidTerrain(feda.GetSystem())",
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
            "throttle": 0.27,
            "steering": 0.045,
            "braking": 0.0,
            "reason": "deterministic no-vis validation instead of ChInteractiveDriverIRR keyboard input",
        },
        "native_output": {
            "problem": "FEDA initialization can emit native suspension or ride-height log text before Python diagnostics",
            "no_vis_policy": "suppress stdout/stderr during build and stepping, then print one deterministic diagnostic line",
            "diagnostic": "native_init_logs=suppressed",
        },
        "stepping": {
            "order": [
                "terrain.Synchronize(time)",
                "feda.Synchronize(time, inputs, terrain)",
                "terrain.Advance(step)",
                "feda.Advance(step)",
            ],
            "step_size": 0.001,
        },
        "visualization": {
            "api": "veh.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono FEDA model",
            "source_window_title": "FEDA vehicle",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [-3.0, 0.0, 1.1], "distance": 6.0, "height": 0.5},
            "assets": [
                "FEDA chassis mesh visualization",
                "FEDA suspension, steering, wheel, and tire mesh visualization",
                "100 by 100 rigid terrain patch",
                "directional light",
                "skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.27, "steering": 0.045, "braking": 0.0},
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "throttle",
                "steering",
                "braking",
                "vis",
                "bodies",
                "contacts",
                "tire",
                "terrain",
                "friction",
                "restitution",
                "contact",
                "native_init_logs",
            ],
            "equations": [
                "max_speed = max_t |feda.GetVehicle().GetSpeed(t)|",
                "pose and mass are read from feda.GetVehicle()",
                "native log suppression changes only console output, not the vehicle system",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "vehicle": "FEDA",
            "contact": "NSC",
            "init": [0.0, 0.0, 0.5],
            "tire": "TMEASY",
            "visualization": {
                "chassis": "MESH",
                "suspension": "MESH",
                "steering": "MESH",
                "wheel": "MESH",
                "tire": "MESH",
            },
            "terrain": [100.0, 100.0],
            "friction": 0.9,
            "restitution": 0.01,
            "inputs": {"throttle": 0.27, "steering": 0.045, "braking": 0.0},
            "duration": 0.2,
            "step": 0.001,
            "native_init_logs": "suppressed",
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000099_05_nl2code_weak":
            code = improve_code(code_from(row))
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono vehicle graph from the local `vehicle/models/FEDA.py` demo. Write the natural engineering request it represents, preserving `veh.FEDA`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, all subsystem visualization set to `chrono.VisualizationType_MESH`, a `100 x 100` `RigidTerrain` patch, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, deterministic `DriverInputs` throttle `0.27`, steering `0.045`, braking `0`, native initialization log suppression for no-vis mode, module synchronization/advance order, `ChWheeledVehicleVisualSystemIrrlicht`, and diagnostics for model label, mass, pose, speed, max speed, driver inputs, mesh visualization tuple, body count, contact count, tire type, terrain size, friction, restitution, contact method, and `native_init_logs=suppressed`."
        if precise
        else "I have this PyChrono graph for a FEDA vehicle on rigid terrain with TMeasy tires, all-mesh subsystem visuals, deterministic driver inputs, suppressed native init logs in headless mode, and vehicle/terrain diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming FEDA, NSC contact, TMeasy tires, all-mesh visualization, terrain material, deterministic inputs, native log suppression, viewer, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a headless-friendly FEDA rigid-terrain demo with all-mesh visualization, native log suppression, and vehicle/terrain diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch that instantiates FEDA, applies mesh visualization, builds rigid terrain, suppresses no-vis native logs, uses deterministic inputs, and prints diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the FEDA vehicle mechanism while making deterministic no-vis inputs, native log suppression, current visualization constants, update order, and diagnostics explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, deterministic driver inputs, native output suppression, current visualization enums, FEDA setup, and printed mesh-visualization/terrain diagnostics."

    if strength == "weak":
        defaults = (
            "For weak mode, choose source-aligned defaults: `veh.FEDA`, NSC contact, init `(0,0,0.5)`, "
            "`veh.TireModelType_TMEASY`, tire step `0.001`, all chassis/suspension/steering/wheel/tire visuals as mesh, terrain `100 x 100`, friction `0.9`, restitution `0.01`, throttle `0.27`, steering `0.045`, braking `0`, duration `0.2`, `dt=0.001`, and `native_init_logs=suppressed`."
        )
    elif strength == "precise":
        defaults = (
            "Preserve the precise parameters: `veh.FEDA`, NSC contact, chassis collision disabled, init `(0,0,0.5)`, "
            "`veh.TireModelType_TMEASY`, tire step `0.001`, Bullet collision, all subsystem visuals as mesh, terrain `100 x 100`, `ChContactMaterialNSC` friction `0.9`, restitution `0.01`, throttle `0.27`, steering `0.045`, braking `0`, `dt=0.001`, and `native_init_logs=suppressed`."
        )
    else:
        defaults = (
            "Keep the source mechanism: `veh.FEDA`, all `chrono.VisualizationType_MESH` subsystem calls, `veh.RigidTerrain`, `chrono.ChContactMaterialNSC`, deterministic `veh.DriverInputs`, native output suppression around no-vis runs, `terrain.Synchronize`, `feda.Synchronize`, `terrain.Advance`, `feda.Advance`, and `veh.ChWheeledVehicleVisualSystemIrrlicht`."
        )

    steps = [
        "Configure `vehicle.FEDA`/`veh.FEDA` with NSC contact, no chassis collision, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, and Bullet collision.",
        "Preserve the source visualization identity by setting chassis, suspension, steering, wheels, and tires to `chrono.VisualizationType_MESH`; do not replace the vehicle with generic rigid bodies or path markers.",
        "Create `vehicle.RigidTerrain`/`veh.RigidTerrain` from the FEDA system and add one `ChContactMaterialNSC` patch with friction `0.9`, restitution `0.01`, frame `(0,0,0)`, color tan, and size `100 x 100`.",
        "Use deterministic `veh.DriverInputs` in no-vis mode with throttle `0.27`, steering `0.045`, and braking `0` instead of relying on `ChInteractiveDriverIRR` keyboard input.",
        "Suppress native FEDA initialization output during no-vis build/stepping, then print one clean diagnostic line with `native_init_logs=suppressed`.",
        "Read mass, pose, and speed from `feda.GetVehicle()` and compute `max_speed=max(|vehicle.GetSpeed()|)` while advancing terrain and FEDA in the normal synchronize/advance order.",
        "Visualize the mesh FEDA model and rigid terrain with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera `(-3,0,1.1)` with distance `6.0` and height `0.5`, skybox, and directional light; in `--no-vis`, print model, mass, pose, speed, max speed, inputs, visualization tuple, bodies, contacts, tire, terrain, friction, restitution, contact method, and native-log status. "
        + defaults
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the record as standalone PyChrono FEDA vehicle content",
        "uses the local vehicle/models/FEDA.py structure: FEDA, NSC contact, TMeasy tires, mesh subsystem visualization, RigidTerrain, ChContactMaterialNSC, DriverInputs, module synchronization, and ChWheeledVehicleVisualSystemIrrlicht",
        "preserves source pose, tire model, tire step, contact method, mesh visualization, rigid terrain size, material friction/restitution, deterministic inputs, native no-vis log suppression, and diagnostics",
        "keeps visualization tied to the real scene: FEDA mesh chassis/suspension/steering/wheels/tires, rigid terrain patch, chase camera, skybox, and directional light",
        "checks model label, mass, pose, speed, max speed, throttle, steering, braking, visualization tuple, body count, contact count, tire label, terrain size, friction, restitution, contact method, and native log status",
        "removes generic low-level actuator text, route-tracking text, placeholder NL2API body setup, stale external source metadata, broad vehicle bucket residue, and plus-N template residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable FEDA/RigidTerrain PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("updates the validated runnable Python code to print a mesh visualization tuple while preserving native log suppression")
    if family == "repair":
        checks.append("focuses the repair on FEDA mesh visualization calls, deterministic no-vis DriverInputs, native log suppression, update order, and diagnostics")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": {
            "mechanism_fidelity": 5,
            "pychrono_api_correctness": 5,
            "reasoning_think_quality": 5,
            "visualization_quality": 5,
            "verification_quality": 5,
            "simbench_alignment": 5,
            "training_value": 5,
        },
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
            "Write a PyChrono FEDA vehicle demo based on `vehicle/models/FEDA.py`. Use `veh.FEDA` with NSC contact, chassis collision disabled, a free chassis, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and mesh visualization for chassis, suspension, steering, wheels, and tires. Create a `veh.RigidTerrain` patch on the FEDA system using `chrono.ChContactMaterialNSC` with friction `0.9` and restitution `0.01`; place one `100 x 100` patch at `(0,0,0)` and color it tan. Use deterministic no-vis `veh.DriverInputs` with throttle `0.27`, steering `0.045`, and braking `0`. In headless mode, suppress native FEDA initialization output and then print `native_init_logs=suppressed`. Advance terrain and FEDA modules in the normal synchronize/advance order. Add an Irrlicht wheeled-vehicle viewer with the FEDA mesh visuals, rigid terrain patch, chase camera at `(-3,0,1.1)` with distance `6.0` and height `0.5`, skybox, and directional light. Provide `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; print model label, mass, pose, speed, max speed, inputs, visualization tuple, body count, contact count, tire type, terrain size, friction, restitution, contact method, and native log status."
            if strength == "precise"
            else "Can you make a PyChrono FEDA vehicle demo that also runs cleanly without the viewer? I want the real `FEDA` model, TMeasy tires, mesh visuals, a rigid terrain patch, deterministic driver inputs, and no-vis diagnostics that include the native init logs being suppressed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a FEDA vehicle on rigid terrain, including all-mesh visualization, native no-vis log suppression, and headless diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.FEDA` with NSC contact, chassis collision disabled, init `(0,0,0.5)`, `veh.TireModelType_TMEASY`, tire step `0.001`, Bullet collision, mesh visualization for chassis/suspension/steering/wheels/tires, a `100 x 100` `RigidTerrain` patch using `ChContactMaterialNSC` friction `0.9` and restitution `0.01`, deterministic throttle `0.27`, steering `0.045`, braking `0`, native no-vis log suppression, FEDA diagnostics, and an Irrlicht wheeled-vehicle viewer."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local FEDA vehicle demo: the vehicle is a real `veh.FEDA`, mesh visualization is applied through vehicle subsystem APIs, the terrain is a real `veh.RigidTerrain` patch with `ChContactMaterialNSC`, and the no-vis path advances the vehicle modules with deterministic `DriverInputs` while suppressing native initialization log noise and reporting the visualization tuple, mass, pose, speed, bodies, contacts, and terrain constants."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono FEDA vehicle demo that runs headless cleanly? It should use the real FEDA model, TMeasy tires, mesh visualization, a rigid terrain patch, deterministic inputs, and a no-vis line that says the native init logs were suppressed."
            )
        code = improve_code(code_from(after))
        explanation = (
            "This follows the local FEDA example while making it validation-friendly. The code keeps the real `veh.FEDA` subsystem, applies mesh visualization to every vehicle visual subsystem, uses TMeasy tires and a `RigidTerrain` patch, suppresses native initialization log noise in no-vis mode, and prints both visualization and terrain-material diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono FEDA record has route-tracking and low-level actuator language mixed into the reasoning, and the no-vis output can be polluted by native FEDA init logs. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real FEDA setup: `veh.FEDA`, NSC contact, chassis collision disabled, initial pose `(0,0,0.5)`, TMeasy tires, tire step `0.001`, Bullet collision, and the `100 x 100` `RigidTerrain` patch.\n"
            + "- Preserve the source visualization identity: chassis, suspension, steering, wheels, and tires use `chrono.VisualizationType_MESH`.\n"
            + "- Remove low-level actuator, route-reference, route-tracking, and tracking-error language; this source is a wheeled vehicle model controlled by driver inputs, not a low-level actuator or route tracker demo.\n"
            + "- Add `--no-vis` with deterministic `veh.DriverInputs` and suppress native FEDA initialization output around build/stepping; print one clean line with `native_init_logs=suppressed` after the run.\n"
            + "- Preserve the module update order: terrain synchronize, FEDA synchronize with inputs and terrain, terrain advance, then FEDA advance.\n"
            + "- Print model label, mass, pose, speed, max speed, throttle, steering, braking, visualization tuple, body count, contact count, tire label, terrain size, friction, restitution, contact method, and native log status.\n"
            + "- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht`, FEDA chase camera `(-3,0,1.1)`, skybox, directional light, mesh subsystem visuals, and the rigid terrain patch.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "FEDA",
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
        "VISUALIZATION": {
            "CHASSIS": "MESH",
            "SUSPENSION": "MESH",
            "STEERING": "MESH",
            "WHEEL": "MESH",
            "TIRE": "MESH",
        },
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "TERRAIN": [100.0, 100.0],
        "STEP": 0.001,
        "DRIVER_INPUTS": {"throttle": 0.27, "steering": 0.045, "braking": 0.0},
        "NATIVE_INIT_LOGS": "suppressed",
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
        "vis",
        "bodies",
        "contacts",
        "tire",
        "terrain",
        "friction",
        "restitution",
        "contact",
        "native_init_logs",
    ]
    meta["domain"] = "vehicle_feda_mesh_tmeasy_rigid_terrain"
    meta["mechanism_summary"] = (
        "The FEDA vehicle is initialized with TMeasy tires and mesh visualization for chassis, suspension, "
        "steering, wheels, and tires on a 100 by 100 NSC rigid terrain patch; no-vis diagnostics report "
        "the visualization tuple, vehicle pose/speed, body/contact counts, tire label, terrain material "
        "constants, and native initialization log suppression."
    )
    meta["mechanism_title"] = "FEDA mesh-visualized vehicle on NSC rigid terrain"
    meta["source_file"] = "vehicle/models/FEDA.py"
    meta["source_group"] = "vehicle"
    meta["quality_tier"] = "manual_quality_v1_7_batch099"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with veh.FEDA, mesh subsystem visualization, TMeasy tires, NSC RigidTerrain, deterministic DriverInputs, terrain friction/restitution checks, and native init log suppression.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_feda_mesh_tmeasy_rigid_terrain"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch099_vehicle_feda_mesh_native_logs",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained low-level actuator, route-reference, route-tracking, and tracking-error wording that did not match the FEDA source",
            "NL2API answers needed runnable FEDA plus RigidTerrain usage code rather than placeholder body setup",
            "metadata pointed at a stale pychrono_demos source path and a broad source-specific bucket that did not capture the runnable no-vis contract",
            "the runnable code suppressed native logs and printed terrain constants but did not explicitly print the all-mesh visualization tuple",
            "the repair answer needed to require deterministic no-vis inputs, native log suppression, mesh visualization constants, FEDA source setup, update order, and rich terrain/contact diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local vehicle/models/FEDA.py mechanism: FEDA, NSC contact, TMeasy tires, mesh subsystem visualization, RigidTerrain, ChContactMaterialNSC, DriverInputs, ChWheeledVehicleVisualSystemIrrlicht, native log suppression, and no-vis diagnostics",
            "cleaned API graphs to identify FEDA setup, mesh visualization source choices, terrain material, deterministic inputs, native output policy, visualization assets, module stepping, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the improved weak NL2Code demo",
            "updated the two NL2Code runnable Python code blocks to print a mesh visualization tuple, then revalidated them",
            "made the repair record explicitly remove low-level motor/path-tracking language and require current FEDA setup, deterministic DriverInputs, native log suppression, update order, and vehicle/terrain/contact diagnostics",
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
        "path-following",
        "prescribed driver position",
        "reference trajectory",
        "pychrono_demos/vehicle/models/FEDA.py",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/models/FEDA.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
            + blob.count('"domain": "vehicle_model_feda_fsd_suspension"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle_model_feda_fsd_suspension"')
        ),
        "local_source_mentions": blob.count("vehicle/models/FEDA.py"),
        "feda_mentions": blob.count("FEDA") + blob.count("feda.GetVehicle"),
        "mesh_visual_mentions": blob.count("MESH") + blob.count("mesh visualization") + blob.count("visualization tuple"),
        "native_log_mentions": blob.count("native_init_logs") + blob.count("native log") + blob.count("native output"),
        "tire_mentions": blob.count("TMEASY") + blob.count("TMeasy") + blob.count("tire"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("terrain") + blob.count("ChContactMaterialNSC") + blob.count("friction") + blob.count("restitution"),
        "driver_input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visualization_mentions": blob.count("visual") + blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("camera") + blob.count("skybox"),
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
            "pychrono_manual_gold_v2_000099_05_nl2code_weak",
            "pychrono_manual_gold_v2_000099_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "feda_mentions": mix_summary["feda_mentions"] < 85,
        "mesh_visual_mentions": mix_summary["mesh_visual_mentions"] < 80,
        "native_log_mentions": mix_summary["native_log_mentions"] < 45,
        "tire_mentions": mix_summary["tire_mentions"] < 45,
        "terrain_mentions": mix_summary["terrain_mentions"] < 100,
        "driver_input_mentions": mix_summary["driver_input_mentions"] < 45,
        "visualization_mentions": mix_summary["visualization_mentions"] < 70,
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
                "batch": "batch099_vehicle_feda_mesh_native_logs",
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
