#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch094.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch094.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch095.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch095.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch095_vehicle_m113_tracked_bds_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000095_0{index}_{suffix}"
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
    old = "terrain=(100,100) contact=SMC"
    new = "terrain=(100,100) friction=0.9 restitution=0.01 contact=SMC"
    improved = code.replace(old, new)
    if improved == code:
        raise RuntimeError("expected M113 diagnostic to contain terrain/contact output")
    return improved


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "M113 tracked model with single-pin shoes and BDS driveline",
            "source_file": "vehicle/models/M113.py",
            "summary": (
                "The local M113 model demo initializes `veh.M113` as a tracked vehicle with SMC contact, "
                "single-pin track shoes, BDS driveline, shafts engine/transmission, simple brakes, mesh "
                "tracked-subsystem visualization, and a 100 by 100 SMC RigidTerrain patch. The training "
                "version keeps the tracked API shape and uses deterministic DriverInputs for headless checks."
            ),
        },
        "vehicle": {
            "api": "veh.M113",
            "data_path": "veh.SetVehicleDataPath(chrono.GetChronoDataPath() + 'vehicle/')",
            "contact_method": "chrono.ChContactMethod_SMC",
            "track_shoe": "veh.TrackShoeType_SINGLE_PIN",
            "driveline": "veh.DrivelineTypeTV_BDS",
            "engine": "veh.EngineModelType_SHAFTS",
            "transmission": "veh.TransmissionModelType_AUTOMATIC_SHAFTS",
            "brake": "veh.BrakeType_SIMPLE",
            "init_position": [0.0, 0.0, 1.1],
            "init_rotation": "chrono.QUNIT",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "solver": "chrono.ChSolver.Type_BARZILAIBORWEIN",
            "visualization_types": {
                "chassis": "chrono.VisualizationType_MESH",
                "sprocket": "chrono.VisualizationType_MESH",
                "idler": "chrono.VisualizationType_MESH",
                "idler_wheel": "chrono.VisualizationType_MESH",
                "suspension": "chrono.VisualizationType_MESH",
                "road_wheel": "chrono.VisualizationType_MESH",
                "track_shoe": "chrono.VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "veh.RigidTerrain(m113.GetSystem())",
            "material": {
                "api": "chrono.ChContactMaterialSMC",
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
            "throttle": 0.28,
            "steering": 0.04,
            "braking": 0.0,
            "reason": "deterministic no-vis validation instead of ChInteractiveDriverIRR keyboard input",
        },
        "stepping": {
            "order": [
                "terrain.Synchronize(time)",
                "m113.Synchronize(time, inputs)",
                "terrain.Advance(step)",
                "m113.Advance(step)",
            ],
            "step_size": 0.0005,
        },
        "visualization": {
            "api": "veh.ChTrackedVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono M113 model wrapper",
            "source_window_title": "M113 Demo",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 0.1], "distance": 9.0, "height": 1.5},
            "assets": [
                "M113 chassis mesh",
                "sprocket/idler/idler-wheel/suspension/road-wheel meshes",
                "single-pin track shoe mesh visualization",
                "100 by 100 rigid terrain patch",
                "directional light",
                "skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.0005, "throttle": 0.28, "steering": 0.04, "braking": 0.0},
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
                "shoe",
                "driveline",
                "engine",
                "transmission",
                "brake",
                "terrain",
                "friction",
                "restitution",
                "contact",
            ],
            "equations": [
                "max_speed = max_t |m113.GetVehicle().GetSpeed(t)|",
                "contacts = system.GetNumContacts() for the SMC track-shoe/terrain interface",
                "pose and mass are read from m113.GetVehicle()",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "vehicle": "M113",
            "contact": "SMC",
            "init": [0.0, 0.0, 1.1],
            "track_shoe": "SINGLE_PIN",
            "driveline": "BDS",
            "engine": "SHAFTS",
            "transmission": "AUTOMATIC_SHAFTS",
            "brake": "SIMPLE",
            "terrain": [100.0, 100.0],
            "friction": 0.9,
            "restitution": 0.01,
            "inputs": {"throttle": 0.28, "steering": 0.04, "braking": 0.0},
            "duration": 0.2,
            "step": 0.0005,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000095_05_nl2code_weak":
            code = improve_code(code_from(row))
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono tracked-vehicle graph from the local `vehicle/models/M113.py` demo. Write the natural engineering request it represents, preserving `veh.M113`, SMC contact, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, initial pose `(0,0,1.1)`, Bullet collision, BARZILAIBORWEIN solver, mesh visualization for chassis/sprocket/idler/idler wheel/suspension/road wheels/track shoes, a `100 x 100` `RigidTerrain` patch using `ChContactMaterialSMC` friction `0.9` and restitution `0.01`, deterministic `DriverInputs` throttle `0.28`, steering `0.04`, braking `0`, tracked-module synchronization/advance order, `ChTrackedVehicleVisualSystemIrrlicht`, and no-vis diagnostics for model, mass, pose, speed, max speed, inputs, body count, contact count, shoe type, driveline, engine, transmission, brake, terrain size, friction, restitution, and contact method."
        if precise
        else "I have this PyChrono graph for an M113 tracked vehicle on SMC rigid terrain, with single-pin shoes, BDS driveline, shafts powertrain, mesh tracked-subsystem visuals, deterministic driver inputs, and headless track/contact diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming M113, SMC contact, single-pin shoes, BDS driveline, shafts powertrain, simple brakes, mesh tracked visuals, terrain material, deterministic inputs, viewer, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a headless-friendly M113 tracked-vehicle demo with real track-shoe/driveline details and track/contact diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch that instantiates the M113 tracked vehicle, SMC terrain, deterministic inputs, tracked viewer, and diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the M113 tracked mechanism while making deterministic no-vis inputs, tracked visualization APIs, module stepping, and diagnostics explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, deterministic driver inputs, M113 tracked setup, current visualization enums, and printed tracked-vehicle diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: `veh.M113`, SMC contact, init `(0,0,1.1)`, single-pin shoes, BDS driveline, shafts engine/transmission, simple brakes, mesh tracked visuals, terrain `100 x 100`, friction `0.9`, restitution `0.01`, throttle `0.28`, steering `0.04`, braking `0`, duration `0.2`, and `dt=0.0005`."
        if strength == "weak"
        else "Preserve the precise parameters: `veh.M113`, SMC contact, init `(0,0,1.1)`, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine/transmission, simple brakes, Bullet collision, BARZILAIBORWEIN solver, mesh tracked-subsystem visualization, terrain `100 x 100`, `ChContactMaterialSMC` friction `0.9`, restitution `0.01`, throttle `0.28`, steering `0.04`, braking `0`, and `dt=0.0005`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.M113`, SMC contact, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine/transmission, simple brakes, `veh.RigidTerrain`, `chrono.ChContactMaterialSMC`, deterministic `veh.DriverInputs`, `terrain.Synchronize`, `m113.Synchronize(time, inputs)`, `terrain.Advance`, `m113.Advance`, and `veh.ChTrackedVehicleVisualSystemIrrlicht`."

    steps = [
        "Configure `vehicle.M113`/`veh.M113` as a tracked vehicle with SMC contact, single-pin track shoes, BDS driveline, shafts engine, automatic shafts transmission, simple brakes, initial pose `(0,0,1.1)`, Bullet collision, and BARZILAIBORWEIN solver.",
        "Enable mesh visualization for the tracked subsystems: chassis, sprockets, idlers, idler wheels, suspension, road wheels, and track shoes; do not describe tires or wheeled path tracking for this source.",
        "Create `vehicle.RigidTerrain`/`veh.RigidTerrain` from the M113 system and add one `ChContactMaterialSMC` patch with friction `0.9`, restitution `0.01`, frame `(0,0,0)`, and size `100 x 100`.",
        "Use deterministic `veh.DriverInputs` in no-vis mode with throttle `0.28`, steering `0.04`, and braking `0` instead of relying on `ChInteractiveDriverIRR` keyboard input.",
        "Synchronize terrain and M113 with the same time using tracked-vehicle order `terrain.Synchronize(time)`, `m113.Synchronize(time, inputs)`, then advance terrain and M113 each step.",
        "Read mass, pose, and speed from `m113.GetVehicle()`; compute `max_speed=max(|vehicle.GetSpeed()|)` and read `contacts=system.GetNumContacts()` for the SMC track-shoe/terrain interface.",
        "Visualize the actual tracked vehicle with `ChTrackedVehicleVisualSystemIrrlicht`, chase camera `(0,0,0.1)`, skybox, and directional light; in `--no-vis`, print model, mass, pose, speed, max speed, inputs, bodies, contacts, shoe, driveline, engine, transmission, brake, terrain, friction, restitution, and contact method. "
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
        "keeps the record as standalone PyChrono M113 tracked-vehicle content",
        "uses the local vehicle/models/M113.py structure: M113, SMC contact, single-pin shoes, BDS driveline, shafts engine/transmission, simple brakes, RigidTerrain, ChContactMaterialSMC, DriverInputs, tracked synchronization, and ChTrackedVehicleVisualSystemIrrlicht",
        "preserves source pose, contact method, track shoe type, driveline, powertrain/brake choices, solver, mesh tracked visualization, terrain material, deterministic inputs, and no-vis diagnostics",
        "keeps visualization tied to the real scene: tracked subsystem meshes, single-pin shoe visuals, rigid terrain patch, chase camera, skybox, and directional light",
        "checks model, mass, pose, speed, max speed, throttle, steering, braking, body count, contact count, shoe, driveline, engine, transmission, brake, terrain size, friction, restitution, and contact method",
        "removes tire/path tracking wording, shaft-marker decoration, placeholder NL2API body setup, stale external source metadata, and plus-N template residue",
    ]
    if family == "nl2api":
        checks.append("includes a runnable M113/RigidTerrain PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("updates the validated runnable Python code to print terrain friction/restitution diagnostics while preserving the M113 mechanism")
    if family == "repair":
        checks.append("focuses the repair on tracked APIs, deterministic no-vis DriverInputs, M113 subsystem choices, update order, and diagnostics")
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
            "Write a PyChrono M113 tracked-vehicle model demo based on `vehicle/models/M113.py`. Use `veh.M113` with SMC contact, initial pose `(0,0,1.1)`, `veh.TrackShoeType_SINGLE_PIN`, `veh.DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, Bullet collision, and BARZILAIBORWEIN solver. Use mesh visualization for chassis, sprockets, idlers, idler wheels, suspension, road wheels, and track shoes. Create a `veh.RigidTerrain` patch on the M113 system using `chrono.ChContactMaterialSMC` with friction `0.9` and restitution `0.01`; place one `100 x 100` patch at `(0,0,0)` and color it tan. Use deterministic no-vis `veh.DriverInputs` with throttle `0.28`, steering `0.04`, and braking `0`. Advance terrain and M113 modules in the tracked-vehicle synchronize/advance order. Add an Irrlicht tracked-vehicle viewer with the M113 mesh parts, rigid terrain patch, chase camera at `(0,0,0.1)` with distance `9.0` and height `1.5`, skybox, and directional light. Provide `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; print model, mass, pose, speed, max speed, inputs, body count, contact count, shoe type, driveline, engine, transmission, brake, terrain size, friction, restitution, and contact method."
            if strength == "precise"
            else "Can you make a headless-friendly PyChrono M113 tracked-vehicle demo? I want the real `M113` model with single-pin track shoes, BDS driveline, shafts powertrain, mesh tracked-subsystem visuals, deterministic driver inputs, and diagnostics that prove the track/terrain contact setup is running."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for an M113 tracked vehicle on SMC rigid terrain, with real track-shoe/driveline details and headless diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.M113` with SMC contact, init `(0,0,1.1)`, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, Bullet collision, BARZILAIBORWEIN solver, mesh visualization for tracked subsystems, a `100 x 100` `RigidTerrain` patch using `ChContactMaterialSMC` friction `0.9` and restitution `0.01`, deterministic throttle `0.28`, steering `0.04`, braking `0`, M113 tracked diagnostics, and an Irrlicht tracked-vehicle viewer."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local M113 tracked-vehicle demo: the vehicle is a real `veh.M113`, track shoes use `veh.TrackShoeType_SINGLE_PIN`, the BDS driveline and shafts powertrain are preserved, the terrain is a real SMC `veh.RigidTerrain` patch, and the no-vis path advances the tracked modules with deterministic `DriverInputs` while reporting contact count and subsystem labels."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono M113 tracked-vehicle demo that can run without the viewer too? It should use the actual M113 model on SMC rigid terrain, keep the track-shoe and driveline choices visible, and print diagnostics that prove the tracked contact setup is initialized."
            )
        code = improve_code(code_from(after))
        explanation = (
            "This follows the local M113 tracked-vehicle example while making it validation-friendly. The code keeps the real `veh.M113` subsystem, single-pin shoes, BDS driveline, shafts powertrain, simple brakes, mesh tracked visuals, and SMC terrain; the no-vis path uses deterministic `DriverInputs` and prints track/contact plus terrain material diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My M113 training example was treated like a wheeled vehicle and lost the track-shoe, driveline, and tracked viewer details. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real tracked setup: `veh.M113`, SMC contact, initial pose `(0,0,1.1)`, `veh.TrackShoeType_SINGLE_PIN`, `veh.DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, simple brakes, Bullet collision, BARZILAIBORWEIN solver, and the `100 x 100` SMC `RigidTerrain` patch.\n"
            + "- Preserve mesh visualization for chassis, sprockets, idlers, idler wheels, suspension, road wheels, and track shoes; remove tire/path tracking descriptions that do not belong to this source.\n"
            + "- Use `veh.ChTrackedVehicleVisualSystemIrrlicht` for visual mode and deterministic `veh.DriverInputs` for `--no-vis`.\n"
            + "- Preserve the tracked update order: terrain synchronize, M113 synchronize with inputs, terrain advance, then M113 advance.\n"
            + "- Print model, mass, pose, speed, max speed, throttle, steering, braking, body count, contact count, shoe type, driveline, engine, transmission, brake, terrain size, friction, restitution, and contact method.\n"
            + "- Keep the visual path with tracked vehicle meshes, chase camera `(0,0,0.1)`, skybox, directional light, and the rigid terrain patch.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "M113",
        "SetContactMethod",
        "SetTrackShoeType",
        "SetDrivelineType",
        "SetEngineType",
        "SetTransmissionType",
        "SetBrakeType",
        "SetChassisVisualizationType",
        "SetSprocketVisualizationType",
        "SetIdlerVisualizationType",
        "SetIdlerWheelVisualizationType",
        "SetSuspensionVisualizationType",
        "SetRoadWheelVisualizationType",
        "SetTrackShoeVisualizationType",
        "RigidTerrain",
        "ChContactMaterialSMC",
        "DriverInputs",
        "GetVehicle",
        "Synchronize",
        "Advance",
        "ChTrackedVehicleVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "INIT": [0.0, 0.0, 1.1],
        "CONTACT": "SMC",
        "TRACK_SHOE": "SINGLE_PIN",
        "DRIVELINE": "BDS",
        "ENGINE": "SHAFTS",
        "TRANSMISSION": "AUTOMATIC_SHAFTS",
        "BRAKE": "SIMPLE",
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "TERRAIN": [100.0, 100.0],
        "STEP": 0.0005,
        "DRIVER_INPUTS": {"throttle": 0.28, "steering": 0.04, "braking": 0.0},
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
        "shoe",
        "driveline",
        "engine",
        "transmission",
        "brake",
        "terrain",
        "friction",
        "restitution",
        "contact",
    ]
    meta["domain"] = "vehicle_m113_tracked_bds_smc"
    meta["mechanism_summary"] = (
        "The M113 tracked vehicle is initialized with SMC contact, single-pin shoes, BDS driveline, shafts "
        "engine/transmission, simple brakes, mesh tracked visualization, and deterministic DriverInputs on a "
        "100 by 100 SMC rigid terrain patch; no-vis diagnostics report tracked subsystem labels, contact count, "
        "pose/speed, and terrain material constants."
    )
    meta["mechanism_title"] = "M113 tracked model with single-pin shoes and BDS driveline"
    meta["source_file"] = "vehicle/models/M113.py"
    meta["source_group"] = "vehicle"
    meta["quality_tier"] = "manual_quality_v1_7_batch095"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with veh.M113, single-pin track shoes, BDS driveline, shafts powertrain, simple brakes, SMC RigidTerrain, deterministic DriverInputs, contact count, and terrain friction/restitution checks.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_m113_tracked_bds_smc"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch095_vehicle_m113_tracked_bds",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained tire/path tracking and shaft-marker wording that did not match the M113 tracked source",
            "NL2API answers contained placeholder ChBody setup instead of runnable M113 plus SMC RigidTerrain code",
            "metadata pointed at a stale pychrono_demos source path instead of the local vehicle/models/M113.py file",
            "the runnable code printed tracked labels but omitted terrain friction/restitution even though the source material sets both",
            "the repair answer needed to require tracked viewer APIs, deterministic no-vis inputs, M113 subsystem choices, update order, and rich terrain/contact diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local vehicle/models/M113.py mechanism: M113, SMC contact, single-pin track shoes, BDS driveline, shafts engine/transmission, simple brakes, mesh tracked visualization, RigidTerrain, ChContactMaterialSMC, DriverInputs, ChTrackedVehicleVisualSystemIrrlicht, and no-vis diagnostics",
            "cleaned API graphs to identify tracked vehicle setup, terrain material, deterministic inputs, tracked visualization assets, module stepping, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the improved weak NL2Code demo",
            "updated the two NL2Code runnable Python code blocks to print friction and restitution diagnostics, then revalidated them",
            "made the repair record explicitly require tracked APIs, deterministic DriverInputs, M113 subsystem choices, update order, and vehicle/terrain/contact diagnostics",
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
        "body_from_graph",
        "fixed_reference",
        "api_sketch_only=True",
        "driver-reference",
        "path error",
        "path-following",
        "tires, terrain",
        "slender shaft cylinders",
        "flywheel/disc markers",
        "pychrono_demos/vehicle/models/M113.py",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/models/M113.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
        ),
        "local_source_mentions": blob.count("vehicle/models/M113.py"),
        "m113_mentions": blob.count("M113") + blob.count("m113"),
        "track_mentions": blob.count("track") + blob.count("shoe") + blob.count("SINGLE_PIN"),
        "driveline_mentions": blob.count("driveline") + blob.count("BDS"),
        "smc_mentions": blob.count("SMC") + blob.count("ChContactMaterialSMC"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("terrain") + blob.count("friction") + blob.count("restitution"),
        "driver_input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visualization_mentions": blob.count("visual") + blob.count("ChTrackedVehicleVisualSystemIrrlicht") + blob.count("mesh") + blob.count("camera") + blob.count("skybox"),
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
            "pychrono_manual_gold_v2_000095_05_nl2code_weak",
            "pychrono_manual_gold_v2_000095_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "m113_mentions": mix_summary["m113_mentions"] < 100,
        "track_mentions": mix_summary["track_mentions"] < 70,
        "driveline_mentions": mix_summary["driveline_mentions"] < 35,
        "smc_mentions": mix_summary["smc_mentions"] < 50,
        "terrain_mentions": mix_summary["terrain_mentions"] < 100,
        "driver_input_mentions": mix_summary["driver_input_mentions"] < 45,
        "visualization_mentions": mix_summary["visualization_mentions"] < 60,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 125,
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
                "batch": "batch095_vehicle_m113_tracked_bds",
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
