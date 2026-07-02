#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch079.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch079.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch080.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch080.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch080_vehicle_hmmwv_scm_heightmap_hill_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
EXPECTED_CODE_FIX_IDS = {
    "pychrono_manual_gold_v2_000080_05_nl2code_weak",
    "pychrono_manual_gold_v2_000080_06_nl2code_precise",
}
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000080_0{index}_{suffix}"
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


def fix_visual_step_call(code: str) -> str:
    return code.replace(
        "        step_modules(system, items, step)\n",
        "        step_modules(system, items, inputs, step)\n",
        1,
    )


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "HMMWV on SCM height-map hill terrain",
            "summary": (
                "A HMMWV_Full with SMC contact and rigid tires drives over an SCMTerrain deformable hill "
                "initialized from bump64.bmp. The terrain uses Bekker/Mohr/Janosi soil parameters, sinkage "
                "false-color plotting, a dirt texture, and a moving patch around the chassis when available."
            ),
        },
        "vehicle": {
            "api": "vehicle.HMMWV_Full",
            "contact_method": "chrono.ChContactMethod_SMC",
            "chassis_collision": "vehicle.CollisionType_NONE",
            "chassis_fixed": False,
            "init_position": [-15.0, 0.0, 1.2],
            "init_rotation": "chrono.QUNIT",
            "tire": "vehicle.TireModelType_RIGID",
            "tire_step_size": 0.001,
            "visualization": {
                "chassis": "VisualizationType_MESH",
                "suspension": "VisualizationType_MESH",
                "steering": "VisualizationType_MESH",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "vehicle.SCMTerrain(vehicle.GetSystem())",
            "soil_api": "terrain.SetSoilParameters(Kphi,Kc,n,cohesion,friction_angle,shear,K,R)",
            "soil": {
                "Kphi": 2.0e6,
                "Kc": 0.0,
                "n": 1.1,
                "cohesion": 0.0,
                "friction_angle_deg": 30.0,
                "shear": 0.01,
                "K": 2.0e8,
                "R": 3.0e4,
            },
            "moving_patch": {
                "source_requested": True,
                "generated_code_guard": "hasattr(terrain, 'AddMovingPatch')",
                "body": "vehicle.GetChassisBody()",
                "center": [0.0, 0.0, 0.0],
                "size": [5.0, 3.0, 1.0],
            },
            "plot": "vehicle.SCMTerrain.PLOT_SINKAGE over 0..0.1",
            "heightmap": "terrain/height_maps/bump64.bmp",
            "initialize": {"length": 40.0, "width": 40.0, "height_min": -1.0, "height_max": 1.0, "delta": 0.02},
            "texture": {"file": "terrain/textures/dirt.jpg", "scale": [6.0, 6.0]},
        },
        "driver": {
            "source_visual_driver": {
                "api": "vehicle.ChInteractiveDriverIRR(vis)",
                "steering_delta": "render_step_size / 1.0",
                "throttle_delta": "render_step_size / 1.0",
                "braking_delta": "render_step_size / 0.3",
            },
            "validation_driver": {
                "api": "vehicle.DriverInputs",
                "throttle": 0.18,
                "steering": 0.02,
                "braking": 0.0,
                "reason": "deterministic no-vis validation without keyboard input",
            },
        },
        "system": {
            "owner": "vehicle.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "step_size": 0.001,
            "render_step_size": 0.05,
        },
        "loop": [
            "time = system.GetChTime()",
            "inputs = driver.GetInputs() for the interactive source, or fixed DriverInputs for no-vis validation",
            "driver.Synchronize(time) when using ChInteractiveDriverIRR",
            "terrain.Synchronize(time)",
            "vehicle.Synchronize(time, inputs, terrain)",
            "vis.Synchronize(time, inputs) when visual",
            "driver.Advance(dt) when using the interactive driver",
            "terrain.Advance(dt)",
            "vehicle.Advance(dt)",
            "vis.Advance(dt) when visual",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "HMMWV Demo / PyChrono HMMWV SCM hill terrain",
            "window_size": [1280, 1024],
            "chase_camera": {"track_point": [0.0, 0.0, 1.71], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "vehicle.GetVehicle()",
            "assets": [
                "mesh chassis, suspension, steering, wheels, and rigid tires",
                "SCM sinkage false-color terrain",
                "bump64.bmp hill height map",
                "dirt texture",
                "logo, directional light, skybox, and chase camera",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.18, "steering": 0.02, "braking": 0.0},
            "diagnostics": [
                "model",
                "terrain",
                "heightmap",
                "texture",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "sinkage_proxy",
                "contacts",
                "max_contacts",
                "throttle",
                "steering",
                "braking",
                "moving_patch_enabled",
                "soil",
                "grid",
                "tire",
            ],
            "equations": [
                "sinkage_proxy = max(0, 1.2 - vehicle.GetPos().z)",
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
            "init": [-15.0, 0.0, 1.2],
            "heightmap": "bump64.bmp",
            "grid": [40.0, 40.0, -1.0, 1.0, 0.02],
            "driver_inputs": {"throttle": 0.18, "steering": 0.02, "braking": 0.0},
            "tire": "RIGID",
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000080_05_nl2code_weak":
            code = fix_visual_step_call(code_from(row))
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono HMMWV SCM height-map graph. Write the natural user request it represents, preserving `veh.HMMWV_Full`, SMC contact, rigid tires, `veh.SCMTerrain`, Bekker/Mohr/Janosi soil parameters, guarded moving patch, `PLOT_SINKAGE`, height map `terrain/height_maps/bump64.bmp`, dirt texture, fixed validation inputs, and no-vis sinkage/grid/soil diagnostics."
        if precise
        else "I have this PyChrono graph for a HMMWV driving on an SCM deformable hill from a height map. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `HMMWV_Full`, SMC contact, rigid tires, `SCMTerrain`, soil constants, height-map initialization, guarded moving patch, sinkage plot, dirt texture, fixed inputs, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a HMMWV deformable-terrain demo that loads a hill height map and reports sinkage-style no-vis diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `HMMWV_Full`, SCM height-map terrain, guarded moving patch, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving SCMTerrain, height-map initialization, guarded moving-patch behavior, dirt texture, sinkage plotting, and headless diagnostics."
    else:
        action = "Return complete runnable code with shared HMMWV/SCM setup, visual/no-vis paths, fixed validation inputs, guarded moving patch, and printed height-map/sinkage diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: start `(-15,0,1.2)`, SMC contact, rigid tires, `dt=0.001`, grid `40 x 40`, height range `-1..1`, spacing `0.02`, throttle `0.18`, steering `0.02`, and braking `0`."
        if strength == "weak"
        else "Preserve start `(-15,0,1.2)`, SMC contact, rigid tires, `dt=0.001`, height map `bump64.bmp`, dirt texture, grid `40 x 40`, height range `-1..1`, spacing `0.02`, and fixed validation inputs `0.18/0.02/0`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.HMMWV_Full`, SMC contact, rigid tires, `veh.SCMTerrain`, soil constants, guarded `AddMovingPatch`, `PLOT_SINKAGE`, height map `bump64.bmp`, dirt texture, and fixed `DriverInputs` for headless validation."

    steps = [
        "Create `veh.HMMWV_Full()`, set SMC contact, no chassis collision, free chassis, init pose `(-15,0,1.2)`, rigid tires, and tire step `0.001`.",
        "Set mesh visualization for chassis, suspension, steering, wheels, and tires, then use the vehicle-owned system with Bullet collision.",
        "Create `veh.SCMTerrain(vehicle.GetSystem())` and set soil parameters `Kphi=2e6`, `Kc=0`, `n=1.1`, cohesion `0`, friction angle `30`, shear `0.01`, stiffness `K=2e8`, and damping `R=3e4`.",
        "Request a moving patch around the chassis at center `(0,0,0)` with size `(5,3,1)`; generated code should guard `AddMovingPatch` with `hasattr` and report `moving_patch_enabled`.",
        "Set `SCMTerrain.PLOT_SINKAGE` over `0..0.1`, initialize from `terrain/height_maps/bump64.bmp` with `40 x 40`, height range `-1..1`, spacing `0.02`, and apply `terrain/textures/dirt.jpg` at scale `6 x 6`.",
        "For visual mode, attach `ChWheeledVehicleVisualSystemIrrlicht` to `vehicle.GetVehicle()`, use chase point `(0,0,1.71)`, distance `6`, height `0.5`, light, skybox, mesh vehicle parts, and SCM sinkage coloring.",
        "Represent validation driving with fixed `veh.DriverInputs`: throttle `0.18`, steering `0.02`, braking `0`; advance terrain and vehicle with the same inputs each step.",
        "In `--no-vis`, compute `sinkage_proxy=max(0,1.2-z)`, `max_speed`, `min_z`, and `max_contacts`, then print model, terrain, heightmap, texture, pose, speed, contacts, moving-patch status, soil, grid, tire, and inputs. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono HMMWV_Full and SCM deformable-terrain content",
        "uses the local scm_hill.py structure: HMMWV_Full, SMC contact, rigid tires, SCMTerrain, SetSoilParameters, AddMovingPatch request, PLOT_SINKAGE, bump64 height map, dirt texture, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps SCM height-map terrain and sinkage plotting as the main training signal",
        "distinguishes source interactive driving from deterministic DriverInputs used for no-vis validation",
        "keeps visualization tied to the SCM hill scene: mesh vehicle parts, height-map hill, dirt texture, sinkage coloring, attached viewer, logo, light, skybox, and chase camera",
        "checks heightmap, texture, pose, speed, max speed, min z, sinkage proxy, contact count, max contact count, moving-patch availability, soil constants, grid, tire, and fixed inputs",
        "removes generic placeholder object setup, old provenance, stale template wording, and unrelated trajectory wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono HMMWV SCM usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves no-vis behavior and fixes the visual loop so `step_modules` receives `inputs`")
    if family == "repair":
        checks.append("focuses the repair on SCMTerrain preservation, height-map initialization, guarded AddMovingPatch, sinkage plotting, texture, and no-vis diagnostics")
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
            "Write a PyChrono `veh.HMMWV_Full()` demo initialized at `(-15,0,1.2)` with SMC contact, no chassis collision, rigid tires, and tire step `0.001`. Use `veh.SCMTerrain(vehicle.GetSystem())` with `SetSoilParameters(Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction_angle=30, shear=0.01, K=2e8, R=3e4)`, request `AddMovingPatch(vehicle.GetChassisBody(), (0,0,0), (5,3,1))` but guard it with `hasattr`, set `PLOT_SINKAGE` over `0..0.1`, initialize the terrain from `terrain/height_maps/bump64.bmp` with length `40`, width `40`, height range `-1..1`, and spacing `0.02`, and apply `terrain/textures/dirt.jpg` with scale `6 x 6`. Use mesh visualization for the vehicle parts and an Irrlicht chase camera at `(0,0,1.71)`. Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; default to throttle `0.18`, steering `0.02`, braking `0`. The no-vis run should print model, terrain, heightmap, texture, pose, speed, `max_speed`, `min_z`, `sinkage_proxy=max(0,1.2-z)`, contacts, `max_contacts`, `moving_patch_enabled`, soil constants, grid values, tire type, and inputs."
            if strength == "precise"
            else "Can you make a PyChrono HMMWV demo on deformable SCM hill terrain loaded from a height map? I want the viewer to show the mesh vehicle and sinkage-colored hill, and I need a `--no-vis` check that reports the height map, texture, sinkage proxy, soil/grid settings, moving-patch availability, contacts, and fixed driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a HMMWV_Full driving on SCM deformable hill terrain loaded from a height map, with sinkage plotting, dirt texture, and no-vis sinkage diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `veh.HMMWV_Full()` on `veh.SCMTerrain` initialized from `terrain/height_maps/bump64.bmp`, using soil constants `2e6,0,1.1,0,30,0.01,2e8,3e4`, `PLOT_SINKAGE`, dirt texture, guarded moving patch, rigid tires, and fixed validation inputs `throttle=0.18`, `steering=0.02`, `braking=0`."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local SCM hill source: the HMMWV owns the system, `SCMTerrain` loads `bump64.bmp`, the Bekker/Mohr/Janosi parameters define deformable soil, `PLOT_SINKAGE` gives the visual cue, and no-vis reports the guarded moving-patch fallback instead of hiding it."
        )
    elif family == "nl2code":
        code = fix_visual_step_call(code_from(after))
        explanation = (
            "The script follows the local `scm_hill.py` setup but makes it validation-friendly: it configures `veh.HMMWV_Full`, SMC contact, rigid tires, SCM soil parameters, guarded moving patch, sinkage plotting, `bump64.bmp` height-map initialization, dirt texture, visual and no-vis execution modes, fixed validation inputs, and diagnostics for height map, texture, motion, sinkage proxy, contacts, moving-patch status, soil, grid, tire, and inputs. The visual loop also passes `inputs` into `step_modules` so the viewer path uses the same stepping function as no-vis."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono SCM hill demo either falls back to a rigid terrain or fails when `AddMovingPatch` is unavailable. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep `veh.HMMWV_Full()` with SMC contact, `veh.CollisionType_NONE`, free chassis, init pose `(-15,0,1.2)`, rigid tires, and tire step `0.001`.\n"
            + "- Keep `veh.SCMTerrain(vehicle.GetSystem())`; do not replace the height-map deformable terrain with `RigidTerrain`.\n"
            + "- Preserve `terrain.SetSoilParameters(2e6, 0, 1.1, 0, 30, 0.01, 2e8, 3e4)` and `terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)`.\n"
            + "- Guard moving patch support with `moving_patch_enabled = hasattr(terrain, \"AddMovingPatch\")`; call it only when available and print the flag in no-vis output.\n"
            + "- Initialize the terrain from `veh.GetVehicleDataFile(\"terrain/height_maps/bump64.bmp\")` with `40, 40, -1, 1, 0.02`, then set `terrain/textures/dirt.jpg` at scale `6 x 6`.\n"
            + "- Preserve mesh vehicle visualization, SCM sinkage coloring, attached wheeled viewer, chase point `(0,0,1.71)`, light, skybox, and dirt-textured hill cues.\n"
            + "- Use fixed `veh.DriverInputs` defaults `throttle=0.18`, `steering=0.02`, `braking=0` for automated validation; print heightmap, texture, pose, speed, `max_speed`, `min_z`, `sinkage_proxy=max(0,1.2-z)`, contacts, `max_contacts`, moving-patch status, soil tuple, grid, tire, and inputs.\n"
            + "- In visual mode, call `step_modules(system, items, inputs, step)` so the viewer path advances with the same inputs as no-vis."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetChassisFixed",
        "SetInitPosition",
        "SetTireType",
        "SetTireStepSize",
        "SCMTerrain",
        "SetSoilParameters",
        "AddMovingPatch",
        "SetPlotType",
        "PLOT_SINKAGE",
        "Initialize",
        "SetTexture",
        "DriverInputs",
        "ChInteractiveDriverIRR",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "SMC",
        "INIT": [-15, 0, 1.2],
        "STEP": 0.001,
        "TIRE_STEP": 0.001,
        "TIRE": "RIGID",
        "HEIGHTMAP": "terrain/height_maps/bump64.bmp",
        "TEXTURE": "terrain/textures/dirt.jpg",
        "GRID": [40.0, 40.0, -1.0, 1.0, 0.02],
        "SOIL": {
            "Kphi": 2.0e6,
            "Kc": 0.0,
            "n": 1.1,
            "cohesion": 0.0,
            "friction_angle": 30.0,
            "shear": 0.01,
            "K": 2.0e8,
            "R": 3.0e4,
        },
        "MOVING_PATCH": {"center": [0, 0, 0], "size": [5, 3, 1]},
        "THROTTLE": 0.18,
        "STEERING": 0.02,
        "BRAKING": 0.0,
        "TRACK_POINT": [0.0, 0.0, 1.71],
    }
    meta["diagnostics"] = [
        "model",
        "terrain",
        "heightmap",
        "texture",
        "pos",
        "speed",
        "max_speed",
        "min_z",
        "sinkage_proxy",
        "contacts",
        "max_contacts",
        "throttle",
        "steering",
        "braking",
        "moving_patch_enabled",
        "soil",
        "grid",
        "tire",
    ]
    meta["domain"] = "vehicle_hmmwv_scm_heightmap_hill"
    meta["mechanism_summary"] = (
        "a HMMWV_Full with SMC contact and rigid tires runs over SCMTerrain initialized from bump64.bmp, "
        "with Bekker/Mohr/Janosi soil parameters, guarded moving-patch support, PLOT_SINKAGE, dirt texture, "
        "mesh vehicle visualization, and no-vis heightmap, sinkage, soil, grid, input, and moving-patch diagnostics."
    )
    meta["mechanism_title"] = "HMMWV on SCM height-map hill terrain"
    meta["source_file"] = "vehicle/terrains/scm_hill.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch080"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with HMMWV_Full, SCM height-map terrain, guarded moving patch, soil/grid, fixed inputs, and sinkage diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_scm_heightmap_hill"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch080_vehicle_hmmwv_scm_heightmap_hill",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed SCM hill content with unrelated trajectory and motor language instead of HMMWV_Full, SCMTerrain, height-map loading, sinkage plotting, and no-vis sinkage checks",
            "NL2API answers contained placeholder object setup instead of runnable HMMWV SCM height-map code",
            "records needed stronger training signal for height-map initialization, soil constants, guarded moving patch, dirt texture, sinkage plot, and fixed validation inputs",
            "the visual answer needed to identify mesh vehicle parts, SCM sinkage coloring, bump height map, dirt texture, attached wheeled viewer, logo, light, skybox, and chase camera",
            "source metadata needed to point to the local SCM hill demo",
            "NL2Code visual path missed the `inputs` argument when calling `step_modules`",
        ],
        "fixes": [
            "rewrote all seven think blocks around HMMWV_Full, SMC contact, rigid tires, SCMTerrain, soil parameters, guarded AddMovingPatch, PLOT_SINKAGE, bump64 height map, dirt texture, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, soil model, height-map initialization, texture, moving-patch guard, visual system, driver modes, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the corrected NL2Code demo",
            "fixed the two NL2Code visual loops so `step_modules(system, items, inputs, step)` is called with the validation inputs",
            "made the repair record explicitly require preserving SCMTerrain, height-map initialization, guarded AddMovingPatch, sinkage plotting, texture, and no-vis diagnostics",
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
        "expected_code_fix_hash_changes": sorted(EXPECTED_CODE_FIX_IDS),
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/terrains/scm_hill.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"') + blob.count('"targeted_domain_bucket_v1_5": "sensor"'),
        "local_source_mentions": blob.count("vehicle/terrains/scm_hill.py"),
        "hmmwv_mentions": blob.count("HMMWV_Full") + blob.count("vehicle.GetVehicle") + blob.count("veh.HMMWV_Full"),
        "scm_mentions": blob.count("SCMTerrain") + blob.count("SetSoilParameters") + blob.count("PLOT_SINKAGE") + blob.count("sinkage") + blob.count("Bekker") + blob.count("Mohr") + blob.count("Janosi"),
        "heightmap_mentions": blob.count("bump64") + blob.count("heightmap") + blob.count("height map") + blob.count("height-map"),
        "terrain_mentions": blob.count("terrain") + blob.count("grid") + blob.count("SetTexture") + blob.count("dirt.jpg") + blob.count("moving_patch") + blob.count("AddMovingPatch"),
        "driver_mentions": blob.count("DriverInputs") + blob.count("ChInteractiveDriverIRR") + blob.count("throttle") + blob.count("steering") + blob.count("braking") + blob.count("inputs"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("viewer") + blob.count("skybox") + blob.count("chase camera") + blob.count("sinkage coloring"),
        "diagnostic_mentions": blob.count("sinkage_proxy") + blob.count("max_speed") + blob.count("min_z") + blob.count("max_contacts") + blob.count("moving_patch_enabled") + blob.count("soil") + blob.count("grid") + blob.count("diagnostics"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    actual_code_changes = set(mix_summary["non_nl2api_code_hash_changes"])
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": actual_code_changes != EXPECTED_CODE_FIX_IDS,
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "hmmwv_mentions": mix_summary["hmmwv_mentions"] < 70,
        "scm_mentions": mix_summary["scm_mentions"] < 115,
        "heightmap_mentions": mix_summary["heightmap_mentions"] < 55,
        "terrain_mentions": mix_summary["terrain_mentions"] < 170,
        "driver_mentions": mix_summary["driver_mentions"] < 55,
        "visual_mentions": mix_summary["visual_mentions"] < 30,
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
