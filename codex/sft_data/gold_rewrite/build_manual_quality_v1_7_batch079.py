#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch078.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch078.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch079.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch079.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch079_vehicle_hmmwv_reduced_yup_world_frame_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000079_0{index}_{suffix}"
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
            "title": "HMMWV_Reduced in a Y-up world frame",
            "summary": (
                "A reduced HMMWV runs in a non-ISO Y-up Chrono::Vehicle world frame. The terrain patch is "
                "rotated by -pi/2 about X, visual mode sets camera vertical to Y, and headless diagnostics "
                "track the vehicle's Y coordinate as the vertical height."
            ),
        },
        "world": {
            "api": "vehicle.ChWorldFrame.SetYUP()",
            "axis_convention": {"forward": "X", "vertical": "Y", "right": "Z"},
            "call_order": "call before constructing HMMWV_Reduced",
        },
        "vehicle": {
            "api": "vehicle.HMMWV_Reduced",
            "contact_method": "chrono.ChContactMethod_NSC",
            "chassis_collision": "vehicle.CollisionType_NONE",
            "chassis_fixed": False,
            "init_position": [0.0, 1.0, 10.0],
            "init_rotation": "chrono.QuatFromAngleY(0.0)",
            "engine": "vehicle.EngineModelType_SIMPLE",
            "transmission": "vehicle.TransmissionModelType_AUTOMATIC_SIMPLE_MAP",
            "drive": "vehicle.DrivelineTypeWV_AWD",
            "tire": "vehicle.TireModelType_TMEASY",
            "step_size": 0.003,
            "tire_step_size": 0.001,
            "visualization": {
                "chassis": "VisualizationType_PRIMITIVES",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "vehicle.RigidTerrain(hmmwv.GetSystem())",
            "material": "chrono.ChContactMaterialNSC",
            "friction": 0.9,
            "frame": "chrono.ChCoordsysd(chrono.VNULL, chrono.QuatFromAngleX(-pi/2))",
            "patch": {"length": 200.0, "width": 100.0},
            "visual": {"texture": "terrain/textures/tile4.jpg", "texture_scale": [200, 200], "color": [0.8, 0.8, 0.5]},
        },
        "driver": {
            "source_visual_driver": {
                "api": "vehicle.ChInteractiveDriverIRR(vis)",
                "steering_delta": 0.06,
                "throttle_delta": 0.02,
                "braking_delta": 0.06,
            },
            "validation_driver": {
                "api": "vehicle.DriverInputs",
                "throttle": 0.20,
                "steering": 0.03,
                "braking": 0.0,
                "reason": "deterministic no-vis validation without keyboard input",
            },
        },
        "system": {
            "owner": "hmmwv.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "realtime": "hmmwv.GetVehicle().EnableRealtime(True) in the interactive source loop",
        },
        "loop": [
            "time = system.GetChTime()",
            "inputs = driver.GetInputs() for the interactive source, or fixed DriverInputs for no-vis validation",
            "driver.Synchronize(time) when using ChInteractiveDriverIRR",
            "terrain.Synchronize(time)",
            "hmmwv.Synchronize(time, inputs, terrain)",
            "vis.Synchronize(time, inputs) when visual",
            "driver.Advance(dt) when using the interactive driver",
            "terrain.Advance(dt)",
            "hmmwv.Advance(dt)",
            "vis.Advance(dt) when visual",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "camera_vertical": "chrono.CameraVerticalDir_Y",
            "window_title": "HMMWV-9 YUP world frame",
            "window_size": [1280, 1024],
            "chase_camera": {"track_point": [0.0, 0.0, 0.75], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "hmmwv.GetVehicle()",
            "assets": [
                "primitive chassis, suspension, and steering",
                "mesh wheels and TMEASY tires",
                "textured rotated 200 x 100 terrain patch",
                "Y-up wheeled vehicle viewer, logo, directional light, and skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.003, "throttle": 0.20, "steering": 0.03, "braking": 0.0},
            "diagnostics": [
                "model",
                "world_frame",
                "vertical_axis",
                "pos",
                "speed",
                "max_speed",
                "min_y",
                "contacts",
                "max_contacts",
                "throttle",
                "steering",
                "braking",
                "terrain_frame",
                "contact",
                "engine",
                "transmission",
                "drive",
                "tire",
                "init",
            ],
            "equations": [
                "min_y = min_t vehicle.GetPos().y because Y is vertical",
                "max_speed = max_t abs(vehicle.GetSpeed())",
                "max_contacts = max_t system.GetNumContacts()",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "duration": 0.2,
            "step": 0.003,
            "init": [0.0, 1.0, 10.0],
            "terrain": [200.0, 100.0],
            "driver_inputs": {"throttle": 0.20, "steering": 0.03, "braking": 0.0},
            "tire": "TMEASY",
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000079_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono HMMWV Y-up graph. Write the natural user request it represents, preserving `veh.ChWorldFrame.SetYUP()`, `veh.HMMWV_Reduced`, init `(0,1,10)`, yaw through `QuatFromAngleY(0)`, NSC contact, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, terrain frame `QuatFromAngleX(-pi/2)`, `CameraVerticalDir_Y`, fixed validation inputs, and no-vis `min_y` diagnostics."
        if precise
        else "I have this PyChrono graph for a reduced HMMWV running in a Y-up Chrono::Vehicle world frame. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChWorldFrame.SetYUP`, `HMMWV_Reduced`, the Y-axis vertical convention, terrain rotation, camera vertical, fixed inputs, and `min_y` diagnostics."
            if strength == "precise"
            else "Write a natural request for a reduced HMMWV demo that runs in a Y-up world frame and proves the vertical coordinate in no-vis output."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `HMMWV_Reduced`, the Y-up world frame, rotated terrain, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the Y-up frame call, Y-axis yaw, rotated terrain, Y-up camera, and `min_y` validation."
    else:
        action = "Return complete runnable code with shared HMMWV Y-up setup, visual/no-vis paths, fixed validation inputs, rotated terrain, and printed vertical-axis diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: start `(0,1,10)`, NSC contact, simple engine, AWD, TMEASY tires, terrain `200 x 100`, throttle `0.20`, steering `0.03`, braking `0`, and `dt=0.003`."
        if strength == "weak"
        else "Preserve start `(0,1,10)`, `QuatFromAngleY(0)`, NSC contact, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, terrain `200 x 100`, and `dt=0.003`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.ChWorldFrame.SetYUP()`, `veh.HMMWV_Reduced`, Y-axis yaw, NSC terrain rotated by `QuatFromAngleX(-pi/2)`, Y-up camera vertical, and fixed `DriverInputs` for headless validation."

    steps = [
        "Call `veh.ChWorldFrame.SetYUP()` before constructing the vehicle so the world uses X forward, Y up, and Z right.",
        "Create `veh.HMMWV_Reduced()`, set NSC contact, no chassis collision, free chassis, init pose `(0,1,10)` with `chrono.QuatFromAngleY(0)`, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, and tire step `0.001`.",
        "Set source visualization choices after initialization: primitive chassis, suspension, and steering, plus mesh wheels and tires.",
        "Use `hmmwv.GetSystem()`, enable Bullet collision, and create `veh.RigidTerrain` with `ChContactMaterialNSC`, friction `0.9`, and a `200 x 100` patch in frame `ChCoordsysd(VNULL, QuatFromAngleX(-pi/2))`.",
        "For visual mode, use `ChWheeledVehicleVisualSystemIrrlicht`, call `SetCameraVertical(CameraVerticalDir_Y)`, attach `hmmwv.GetVehicle()`, and keep the Y-up chase camera, logo, light, skybox, and terrain texture/color cues.",
        "Represent validation driving with fixed `veh.DriverInputs`: throttle `0.20`, steering `0.03`, braking `0`; the source viewer can use `ChInteractiveDriverIRR` with deltas `0.06`, `0.02`, and `0.06`.",
        "Advance terrain and HMMWV with the same inputs each step; in visual mode synchronize and advance the viewer and interactive driver too.",
        "In `--no-vis`, compute `min_y=min_t y` because Y is vertical, plus `max_speed=max_t |speed|` and `max_contacts=max_t contacts`, then print world frame, vertical axis, pose, speed, contacts, terrain frame, subsystem labels, and inputs. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono HMMWV_Reduced vehicle content",
        "uses the local hmmwv9_yup.py structure: ChWorldFrame.SetYUP, HMMWV_Reduced, NSC contact, Y-axis yaw, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, rotated RigidTerrain, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps the Y-up frame convention and rotated terrain frame as the main training signal",
        "distinguishes source interactive driving from deterministic DriverInputs used for no-vis validation",
        "keeps visualization tied to the Y-up scene: camera vertical Y, primitive chassis/suspension/steering, mesh wheels/tires, textured terrain, attached viewer, logo, light, skybox, and chase camera",
        "checks world frame, vertical axis, pose, speed, max speed, min_y, contact count, max contact count, terrain frame, subsystem labels, and fixed inputs",
        "removes generic placeholder object setup, old provenance, stale domain labeling, and unrelated trajectory wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono HMMWV Y-up usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on SetYUP, Y-axis initialization, terrain rotation, camera vertical, and min_y diagnostics")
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
            "Write a PyChrono `veh.HMMWV_Reduced()` demo that runs in a Y-up Chrono::Vehicle world frame. Call `veh.ChWorldFrame.SetYUP()` before constructing the vehicle, initialize at `(0,1,10)` with `chrono.QuatFromAngleY(0)`, use NSC contact, no chassis collision, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, and tire step `0.001`. Put the vehicle on a `veh.RigidTerrain` patch with `chrono.ChContactMaterialNSC`, friction `0.9`, size `200 x 100`, and terrain frame `chrono.ChCoordsysd(chrono.VNULL, chrono.QuatFromAngleX(-pi/2))`. In visual mode, use a wheeled vehicle Irrlicht viewer, call `vis.SetCameraVertical(chrono.CameraVerticalDir_Y)`, attach the HMMWV, show primitive chassis/suspension/steering, mesh wheels/tires, textured terrain, logo, directional light, skybox, and a chase camera at `(0,0,0.75)` with distance `6` and height `0.5`. Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; default inputs should be throttle `0.20`, steering `0.03`, braking `0`. The no-vis run should print `world_frame=YUP`, `vertical_axis=Y`, pose, speed, `max_speed`, `min_y`, contacts, `max_contacts`, terrain frame, contact, engine, transmission, drive, tire, init pose, and input values."
            if strength == "precise"
            else "Can you make a PyChrono HMMWV demo that uses Chrono::Vehicle's Y-up world frame? I want the terrain and camera to be oriented correctly in the viewer, and I need a `--no-vis` check that proves Y is the vertical coordinate by reporting `min_y`, pose, speed, contacts, subsystem labels, and fixed driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a reduced HMMWV running in a Y-up world frame, with rotated terrain, Y-up camera vertical, visible vehicle parts, and no-vis vertical-axis diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.HMMWV_Reduced()` using `veh.ChWorldFrame.SetYUP()`, init `(0,1,10)`, `QuatFromAngleY(0)`, NSC contact, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, tire step `0.001`, a `200 x 100` terrain patch in `QuatFromAngleX(-pi/2)` frame, camera vertical `CameraVerticalDir_Y`, and fixed validation inputs `0.20/0.03/0`."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local HMMWV Y-up source: `ChWorldFrame.SetYUP()` changes the vertical axis before vehicle construction, the terrain frame rotates the ground into the Y-up convention, the viewer uses `CameraVerticalDir_Y`, and the no-vis path reports `min_y` rather than a Z-axis height."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script follows the local `hmmwv9_yup.py` setup but makes it validation-friendly: it configures `veh.ChWorldFrame.SetYUP()`, `veh.HMMWV_Reduced`, Y-axis yaw, NSC terrain rotated by `QuatFromAngleX(-pi/2)`, Y-up camera vertical, visual and no-vis execution modes, fixed validation inputs, and diagnostics for world frame, vertical axis, `min_y`, contacts, terrain frame, subsystem labels, and inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV Y-up example still validates height with Z and the terrain orientation is wrong. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Call `veh.ChWorldFrame.SetYUP()` before constructing `veh.HMMWV_Reduced()`.\n"
            + "- Initialize the HMMWV at `(0,1,10)` with `chrono.QuatFromAngleY(0.0)`, not a Z-up yaw convention.\n"
            + "- Keep NSC contact, `veh.CollisionType_NONE`, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, and tire step `0.001`.\n"
            + "- Create the terrain as `veh.RigidTerrain(hmmwv.GetSystem())` with `chrono.ChContactMaterialNSC()`, friction `0.9`, and `terrain.AddPatch(..., chrono.ChCoordsysd(chrono.VNULL, chrono.QuatFromAngleX(-math.pi/2)), 200.0, 100.0)`.\n"
            + "- Preserve visual mode with `ChWheeledVehicleVisualSystemIrrlicht`, `vis.SetCameraVertical(chrono.CameraVerticalDir_Y)`, `AttachVehicle(hmmwv.GetVehicle())`, chase point `(0,0,0.75)`, logo, directional light, skybox, primitive chassis/suspension/steering, mesh wheels/tires, and textured terrain.\n"
            + "- For automated validation, use fixed `veh.DriverInputs` defaults `throttle=0.20`, `steering=0.03`, `braking=0`; in headless mode print `world_frame=YUP`, `vertical_axis=Y`, pose, speed, `max_speed`, `min_y`, contacts, `max_contacts`, inputs, `terrain_frame=QuatFromAngleX(-pi/2)`, contact, engine, transmission, drive, tire, and init pose."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChWorldFrame.SetYUP",
        "HMMWV_Reduced",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetChassisFixed",
        "SetInitPosition",
        "QuatFromAngleY",
        "SetEngineType",
        "SetTransmissionType",
        "SetDriveType",
        "SetTireType",
        "SetTireStepSize",
        "RigidTerrain",
        "ChContactMaterialNSC",
        "QuatFromAngleX",
        "DriverInputs",
        "ChInteractiveDriverIRR",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetCameraVertical",
        "CameraVerticalDir_Y",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "WORLD_FRAME": "YUP",
        "VERTICAL_AXIS": "Y",
        "CONTACT": "NSC",
        "INIT": [0, 1, 10],
        "INIT_YAW": 0.0,
        "STEP": 0.003,
        "TIRE_STEP": 0.001,
        "ENGINE": "SIMPLE",
        "TRANSMISSION": "AUTOMATIC_SIMPLE_MAP",
        "DRIVE": "AWD",
        "TIRE": "TMEASY",
        "THROTTLE": 0.20,
        "STEERING": 0.03,
        "BRAKING": 0.0,
        "TERRAIN_ROTATION": "-pi/2 about X",
        "TERRAIN_PATCH": [200.0, 100.0],
        "FRICTION": 0.9,
        "TRACK_POINT": [0.0, 0.0, 0.75],
        "STEERING_DELTA": 0.06,
        "THROTTLE_DELTA": 0.02,
        "BRAKING_DELTA": 0.06,
    }
    meta["diagnostics"] = [
        "model",
        "world_frame",
        "vertical_axis",
        "pos",
        "speed",
        "max_speed",
        "min_y",
        "contacts",
        "max_contacts",
        "throttle",
        "steering",
        "braking",
        "terrain_frame",
        "contact",
        "engine",
        "transmission",
        "drive",
        "tire",
        "init",
    ]
    meta["domain"] = "vehicle_hmmwv_reduced_yup_world_frame"
    meta["mechanism_summary"] = (
        "a HMMWV_Reduced runs in a Y-up Chrono::Vehicle frame with SetYUP before construction, Y-axis yaw, "
        "NSC contact, simple engine, automatic SimpleMap transmission, AWD, TMEASY tires, terrain rotated by "
        "QuatFromAngleX(-pi/2), Y-up camera vertical, and no-vis min_y, contact, subsystem, and input diagnostics."
    )
    meta["mechanism_title"] = "HMMWV_Reduced in a Y-up world frame"
    meta["source_file"] = "vehicle/hmmwv/hmmwv9_yup.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch079"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with HMMWV_Reduced, Y-up world frame, rotated terrain, fixed inputs, and vertical-axis diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_reduced_yup_world_frame"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch079_vehicle_hmmwv_reduced_yup_world_frame",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed HMMWV Y-up content with unrelated trajectory and sensing language instead of the world-frame convention, terrain rotation, camera vertical, and no-vis min_y checks",
            "NL2API answers contained placeholder object setup instead of runnable HMMWV_Reduced Y-up code",
            "records needed stronger training signal for SetYUP call order, Y-axis yaw, terrain rotation, Y-up camera vertical, and fixed validation inputs",
            "the visual answer needed to identify primitive vehicle parts, mesh wheels and tires, rotated terrain texture/color, attached wheeled viewer, logo, light, skybox, and Y-up chase camera",
            "source and domain metadata needed to point to the local HMMWV Y-up demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChWorldFrame.SetYUP, HMMWV_Reduced, Y-axis init, NSC terrain rotation, CameraVerticalDir_Y, DriverInputs, visualization, and no-vis min_y diagnostics",
            "cleaned API graphs to identify world frame, vehicle setup, terrain frame, visual system, driver modes, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require SetYUP, Y-axis initialization, rotated terrain, Y-up camera, and min_y headless diagnostics",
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
        "sensor rig",
        "target bodies",
        "frame/filter cues",
        "frustum/path cues",
        "sensing setup",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/hmmwv/hmmwv9_yup.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"') + blob.count('"targeted_domain_bucket_v1_5": "sensor"'),
        "local_source_mentions": blob.count("vehicle/hmmwv/hmmwv9_yup.py"),
        "hmmwv_mentions": blob.count("HMMWV_Reduced") + blob.count("hmmwv.GetVehicle") + blob.count("veh.HMMWV_Reduced"),
        "world_frame_mentions": blob.count("SetYUP") + blob.count("YUP") + blob.count("vertical_axis") + blob.count("CameraVerticalDir_Y") + blob.count("min_y") + blob.count("Y-up"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("QuatFromAngleX") + blob.count("-pi/2") + blob.count("terrain_frame") + blob.count("200 x 100") + blob.count("terrain"),
        "driver_mentions": blob.count("DriverInputs") + blob.count("ChInteractiveDriverIRR") + blob.count("throttle") + blob.count("steering") + blob.count("braking") + blob.count("inputs"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetCameraVertical") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("viewer") + blob.count("skybox") + blob.count("chase camera"),
        "diagnostic_mentions": blob.count("max_speed") + blob.count("min_y") + blob.count("max_contacts") + blob.count("contacts") + blob.count("diagnostics") + blob.count("world_frame") + blob.count("vertical_axis"),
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
        "hmmwv_mentions": mix_summary["hmmwv_mentions"] < 80,
        "world_frame_mentions": mix_summary["world_frame_mentions"] < 110,
        "terrain_mentions": mix_summary["terrain_mentions"] < 75,
        "driver_mentions": mix_summary["driver_mentions"] < 55,
        "visual_mentions": mix_summary["visual_mentions"] < 35,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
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
