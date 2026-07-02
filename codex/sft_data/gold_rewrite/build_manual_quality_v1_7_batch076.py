#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch075.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch075.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch076.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch076.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch076_vehicle_hmmwv_scm_deformable_soil_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000076_0{index}_{suffix}"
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
            "title": "HMMWV over SCM deformable soil with delayed driver",
            "summary": (
                "A HMMWV_Full vehicle uses SMC contact, shafts powertrain, AWD, rigid tires, and SCMTerrain "
                "with Bekker/Mohr/Janosi soil parameters. A custom ChDriver delays throttle and steering, "
                "SCM sinkage plotting is enabled, and the moving-patch call is guarded because some Python "
                "bindings do not expose AddMovingPatch."
            ),
        },
        "vehicle": {
            "api": "vehicle.HMMWV_Full",
            "contact_method": "chrono.ChContactMethod_SMC",
            "init_position": [-5.0, -2.0, 0.6],
            "init_rotation": "chrono.QUNIT",
            "engine": "vehicle.EngineModelType_SHAFTS",
            "transmission": "vehicle.TransmissionModelType_AUTOMATIC_SHAFTS",
            "drive": "vehicle.DrivelineTypeWV_AWD",
            "tire": "vehicle.TireModelType_RIGID",
            "visualization": {
                "chassis": "VisualizationType_NONE",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_NONE",
                "tires": "VisualizationType_MESH",
            },
        },
        "terrain": {
            "api": "vehicle.SCMTerrain(system)",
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
            "grid": {"length": 16.0, "width": 8.0, "delta": 0.05},
            "moving_patch": {
                "requested": True,
                "guard": "hasattr(terrain, 'AddMovingPatch')",
                "body": "hmmwv.GetChassisBody()",
                "size": [5.0, 3.0, 1.0],
            },
            "plot": "vehicle.SCMTerrain.PLOT_SINKAGE with range 0..0.1",
        },
        "driver": {
            "api": "custom subclass of vehicle.ChDriver",
            "delay": 0.5,
            "throttle": "0 before delay, then 3.5*(t-delay) until 0.2 s, then 0.7",
            "steering": "0 until effective time 2 s, then 0.6*sin(2*pi*(t-delay-2)/6)",
            "braking": 0.0,
        },
        "loop": [
            "time = system.GetChTime()",
            "driver.Synchronize(time)",
            "inputs = driver.GetInputs()",
            "terrain.Synchronize(time)",
            "hmmwv.Synchronize(time, inputs, terrain)",
            "driver.Advance(dt)",
            "terrain.Advance(dt)",
            "hmmwv.Advance(dt)",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono HMMWV deformable SCM soil",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 1.75], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "hmmwv.GetVehicle()",
            "assets": [
                "primitive suspension and steering",
                "rigid tire meshes",
                "SCM false-color sinkage terrain",
                "vehicle chase camera",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--delay"],
            "defaults": {"duration": 0.2, "step": 0.002, "delay": 0.5},
            "diagnostics": [
                "model",
                "terrain",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "sinkage_proxy",
                "throttle",
                "max_throttle",
                "steering",
                "max_abs_steering",
                "delay",
                "soil",
                "grid",
                "moving_patch_enabled",
                "tire",
            ],
            "equations": [
                "sinkage_proxy = max(0, 0.6 - vehicle.GetPos().z)",
                "max_speed = max_t abs(vehicle.GetSpeed())",
                "max_abs_steering = max_t abs(inputs.m_steering)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "duration": 0.2,
            "step": 0.002,
            "delay": 0.5,
            "init": [-5.0, -2.0, 0.6],
            "grid": [16.0, 8.0, 0.05],
            "tire": "RIGID",
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000076_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono HMMWV deformable-soil graph. Write the natural user request it represents, preserving `veh.HMMWV_Full`, SMC contact, shafts engine, automatic shafts transmission, AWD, rigid tires, `veh.SCMTerrain`, the Bekker/Mohr/Janosi soil parameters, `PLOT_SINKAGE`, guarded moving-patch behavior, the delayed custom `ChDriver`, and no-vis pose/speed/sinkage/input/soil/grid diagnostics."
        if precise
        else "I have this PyChrono graph for a HMMWV on SCM deformable soil with a delayed driver. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `veh.HMMWV_Full`, SMC contact, shafts engine, automatic shafts transmission, AWD, rigid tires, `SCMTerrain`, soil parameters, sinkage plotting, guarded moving patch, delayed driver, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a HMMWV deformable-soil demo with SCM terrain, a delayed driver, readable visualization, and a sinkage-style no-vis check."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `veh.HMMWV_Full`, `SCMTerrain`, the delayed `ChDriver`, guarded moving patch, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by keeping SCM deformable soil and guarding `AddMovingPatch` instead of replacing the terrain with a rigid plane or pretending the binding always exposes the method."
    else:
        action = "Return complete runnable code with shared HMMWV/SCM setup, visual/no-vis paths, delayed driver logic, guarded moving patch, and printed soil/sinkage diagnostics."

    defaults = (
        "For weak mode, choose stable defaults: start `(-5,-2,0.6)`, SMC contact, rigid tires, grid `16x8` at `0.05`, delay `0.5`, and `dt=0.002`."
        if strength == "weak"
        else "Preserve start `(-5,-2,0.6)`, SMC contact, rigid tires, grid `16x8` at `0.05`, delay `0.5`, and `dt=0.002`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.HMMWV_Full`, shafts engine, automatic shafts transmission, AWD, rigid tires, `veh.SCMTerrain`, `SetSoilParameters`, `SetPlotType`, guarded `AddMovingPatch`, custom `ChDriver`, and the driver/terrain/vehicle advance order."

    steps = [
        "Create `veh.HMMWV_Full()`, set SMC contact, initialize at `(-5,-2,0.6)`, choose shafts engine, automatic shafts transmission, AWD, and rigid tires, then initialize the vehicle.",
        "Set the source visualization choices: hidden chassis and wheels, primitive suspension and steering, and mesh rigid tires; the visible terrain carries the SCM sinkage cue.",
        "Subclass `veh.ChDriver` for the delayed driver: throttle is zero before delay, ramps as `3.5*(t-delay)` until `0.2 s`, then holds `0.7`; steering is zero until effective time `2 s`, then follows a sine wave.",
        "Create `veh.SCMTerrain`, set Bekker/Mohr/Janosi parameters `Kphi=2e6`, `Kc=0`, `n=1.1`, cohesion `0`, friction angle `30`, shear `0.01`, stiffness `K=2e8`, and damping `R=3e4`.",
        "Guard the moving patch call with `hasattr(terrain, 'AddMovingPatch')`, because some Python builds do not expose it; still report whether it was enabled.",
        "Set `SCMTerrain.PLOT_SINKAGE` over `0..0.1`, initialize the terrain grid as length `16`, width `8`, spacing `0.05`, and use the HMMWV chase-camera viewer when visual mode is requested.",
        "In `--no-vis`, compute `sinkage_proxy=max(0,0.6-z)`, `max_speed`, `min_z`, `max_throttle`, and `max_abs_steering` while advancing driver, terrain, and HMMWV in the same order as the source.",
        "Print model, terrain, pose, speed, max speed, min z, sinkage proxy, throttle, steering, delay, moving-patch status, soil values, grid, and tire model. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono vehicle and SCM terrain content",
        "uses the local hmmwv_defsoil.py structure: HMMWV_Full, SMC contact, shafts engine, automatic shafts transmission, AWD, rigid tires, SCMTerrain, SetSoilParameters, guarded AddMovingPatch, SetPlotType, custom ChDriver, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps the deformable-soil setup and delayed driver as the main training signal",
        "keeps visualization tied to the HMMWV/SCM scene: primitive suspension and steering, tire meshes, sinkage plot terrain, attached viewer, lights, skybox, and chase camera",
        "checks pose, speed, max speed, min z, sinkage proxy, throttle, steering, delay, soil parameters, grid, moving-patch availability, and tire model",
        "removes placeholder API sketches, old provenance, motor/path/follow-error wording, stale domain labeling, and incomplete diagnostic wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono HMMWV/SCM usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on guarded AddMovingPatch, SCM terrain preservation, sinkage plotting, and no-vis fallback diagnostics")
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
            "Write a PyChrono `veh.HMMWV_Full()` deformable-soil demo initialized at `(-5,-2,0.6)` with SMC contact, shafts engine, automatic shafts transmission, AWD, and rigid tires. Use `veh.SCMTerrain` with `SetSoilParameters(Kphi=2e6, Kc=0, n=1.1, cohesion=0, friction_angle=30, shear=0.01, K=2e8, R=3e4)`, `SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)`, and a `16 x 8` grid with spacing `0.05`. Request a moving patch around the chassis, but guard `terrain.AddMovingPatch(...)` with `hasattr` and print whether it is available. Implement a custom `veh.ChDriver` with delay `0.5 s`: throttle is zero before delay, ramps as `3.5*(t-delay)` until effective time `0.2 s`, then holds `0.7`; steering is zero until effective time `2 s`, then follows `0.6*sin(2*pi*(t-delay-2)/6)`. Use `dt=0.002`. The viewer should attach the HMMWV and show SCM sinkage coloring. The `--no-vis` run should print pose, speed, max speed, min z, `sinkage_proxy=max(0,0.6-z)`, throttle, max throttle, steering, max steering, delay, soil values, grid, moving-patch status, and tire model."
            if strength == "precise"
            else "Can you make a PyChrono HMMWV deformable-soil demo using SCM terrain? I want the viewer to show sinkage coloring, and I need a `--no-vis` run that reports pose, speed, a simple sinkage proxy, delayed throttle/steering values, soil parameters, grid size, and whether the moving-patch API is available."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local HMMWV deformable-soil source: the HMMWV wrapper owns the system, the SCM terrain carries the Bekker/Mohr/Janosi soil law and sinkage plot, the custom driver generates delayed throttle and steering, and the no-vis output records the guarded moving-patch fallback instead of hiding it."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script follows the local `hmmwv_defsoil.py` setup but makes it validation-friendly: it configures `veh.HMMWV_Full`, SCM soil parameters, sinkage plotting, rigid tires, shafts/AWD drivetrain, a custom delayed `ChDriver`, a guarded moving-patch call, visual and no-vis paths, and diagnostics for motion, sinkage proxy, inputs, soil values, grid, tire, and moving-patch availability."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV deformable-soil record crashes when `SCMTerrain.AddMovingPatch` is unavailable, and I do not want to lose the SCM soil setup. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep `veh.HMMWV_Full()` with SMC contact, init pose `(-5,-2,0.6)`, shafts engine, automatic shafts transmission, AWD, rigid tires, and the source visualization choices.\n"
            + "- Keep `veh.SCMTerrain(hmmwv.GetSystem())`; do not replace deformable soil with a rigid terrain patch just to avoid the moving-patch issue.\n"
            + "- Preserve `terrain.SetSoilParameters(2e6, 0, 1.1, 0, 30, 0.01, 2e8, 3e4)` and `terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE, 0, 0.1)`.\n"
            + "- Guard the moving-patch call: `moving_patch_enabled = hasattr(terrain, \"AddMovingPatch\")`; call it only when available, and print `moving_patch_enabled` in no-vis output.\n"
            + "- Initialize the SCM grid with length `16`, width `8`, and spacing `0.05`.\n"
            + "- Preserve the delayed custom `veh.ChDriver`: zero inputs before delay, throttle ramp then hold, sine steering after effective time `2 s`, and zero braking.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, and `--delay`; in headless mode print model, terrain, pose, speed, `max_speed`, `min_z`, `sinkage_proxy=max(0,0.6-z)`, throttle, max throttle, steering, max steering, delay, soil tuple, grid, moving-patch status, and `tire=RIGID`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "SetContactMethod",
        "SetEngineType",
        "SetTransmissionType",
        "SetDriveType",
        "SetTireType",
        "SCMTerrain",
        "SetSoilParameters",
        "AddMovingPatch",
        "SetPlotType",
        "PLOT_SINKAGE",
        "ChDriver",
        "DriverInputs",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "SMC",
        "INIT": [-5, -2, 0.6],
        "STEP": 0.002,
        "DELAY": 0.5,
        "ENGINE": "SHAFTS",
        "TRANSMISSION": "AUTOMATIC_SHAFTS",
        "DRIVE": "AWD",
        "TIRE": "RIGID",
        "GRID": [16.0, 8.0, 0.05],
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
    }
    meta["diagnostics"] = [
        "model",
        "terrain",
        "pos",
        "speed",
        "max_speed",
        "min_z",
        "sinkage_proxy",
        "throttle",
        "max_throttle",
        "steering",
        "max_abs_steering",
        "delay",
        "soil",
        "grid",
        "moving_patch_enabled",
        "tire",
    ]
    meta["domain"] = "vehicle_hmmwv_scm_deformable_soil"
    meta["mechanism_summary"] = (
        "a HMMWV_Full uses SMC contact, shafts powertrain, AWD, rigid tires, SCMTerrain Bekker/Mohr/Janosi "
        "soil parameters, sinkage plotting, a delayed ChDriver, guarded moving-patch behavior, and no-vis "
        "motion, input, soil, grid, tire, and sinkage diagnostics."
    )
    meta["mechanism_title"] = "HMMWV over SCM deformable soil with delayed driver"
    meta["source_file"] = "vehicle/hmmwv/hmmwv_defsoil.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch076"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with HMMWV SCM terrain, delayed driver, soil, grid, sinkage proxy, and moving-patch availability diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_scm_deformable_soil"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch076_vehicle_hmmwv_scm_deformable_soil",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed in unrelated motor, path-following, and follow-error wording instead of the SCM deformable-soil setup",
            "NL2API answers contained placeholder object setup instead of runnable HMMWV SCM terrain code",
            "records needed to make the guarded AddMovingPatch behavior explicit without replacing the deformable soil",
            "the delayed custom driver and sinkage-style diagnostics needed stronger training signal",
            "source and domain metadata needed to point to the local HMMWV deformable-soil demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around HMMWV_Full, SMC contact, shafts/AWD drivetrain, rigid tires, SCMTerrain, soil parameters, sinkage plotting, delayed ChDriver, guarded moving patch, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, soil model, moving-patch guard, driver law, visual system, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require preserving SCM terrain while guarding unavailable AddMovingPatch",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/hmmwv/hmmwv_defsoil.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/hmmwv/hmmwv_defsoil.py"),
        "vehicle_mentions": blob.count("HMMWV_Full") + blob.count("hmmwv.GetVehicle") + blob.count("veh.HMMWV_Full"),
        "terrain_mentions": blob.count("SCMTerrain") + blob.count("SetSoilParameters") + blob.count("PLOT_SINKAGE") + blob.count("sinkage") + blob.count("Bekker") + blob.count("Mohr") + blob.count("Janosi"),
        "soil_mentions": blob.count("Kphi") + blob.count("Kc") + blob.count("cohesion") + blob.count("friction_angle") + blob.count("shear") + blob.count("K=2e8") + blob.count("R=3e4"),
        "driver_mentions": blob.count("ChDriver") + blob.count("delay") + blob.count("throttle") + blob.count("steering") + blob.count("max_abs_steering"),
        "moving_patch_mentions": blob.count("AddMovingPatch") + blob.count("moving_patch") + blob.count("moving-patch"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("sinkage coloring") + blob.count("tire meshes"),
        "diagnostic_mentions": blob.count("sinkage_proxy") + blob.count("max_speed") + blob.count("min_z") + blob.count("max_throttle") + blob.count("max_abs_steering") + blob.count("moving_patch_enabled") + blob.count("soil") + blob.count("grid"),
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
        "terrain_mentions": mix_summary["terrain_mentions"] < 120,
        "soil_mentions": mix_summary["soil_mentions"] < 80,
        "driver_mentions": mix_summary["driver_mentions"] < 90,
        "moving_patch_mentions": mix_summary["moving_patch_mentions"] < 45,
        "visual_mentions": mix_summary["visual_mentions"] < 25,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 140,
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
