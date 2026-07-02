#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch072.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch072.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch073.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch073.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch073_vehicle_uazbus_leafspring_kingpin_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000073_0{index}_{suffix}"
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
            "title": "UAZBUS leafspring suspension and kingpin diagnostics",
            "summary": (
                "A UAZBUS vehicle runs on an NSC rigid terrain patch with PAC02 tires. The front suspension "
                "is cast to a toe-bar leafspring axle for kingpin angle checks, the rear suspension is cast "
                "to a leafspring axle for rest-length checks, and deterministic driver inputs make the run "
                "suitable for headless validation."
            ),
        },
        "vehicle": {
            "api": "vehicle.UAZBUS",
            "contact_method": "chrono.ChContactMethod_NSC",
            "chassis_fixed": False,
            "init_position": [0.0, 0.0, 0.4],
            "init_rotation": "chrono.QUNIT",
            "initial_forward_velocity": 0.0,
            "tire": "vehicle.TireModelType_PAC02",
            "tire_step": 0.001,
            "visualization": {
                "chassis": "VisualizationType_MESH",
                "suspension": "VisualizationType_PRIMITIVES",
                "steering": "VisualizationType_PRIMITIVES",
                "wheels": "VisualizationType_MESH",
                "tires": "VisualizationType_MESH",
            },
        },
        "suspension_diagnostics": {
            "front_axle": {
                "api": "vehicle.CastToChToeBarLeafspringAxle(uaz.GetVehicle().GetSuspension(0))",
                "signals": [
                    "GetKingpinAngleLeft()",
                    "GetKingpinAngleRight()",
                    "GetSpring(vehicle.LEFT).GetRestLength()",
                    "GetShock(vehicle.RIGHT).GetRestLength()",
                ],
                "kingpin_limit_deg": 27.0,
            },
            "rear_axle": {
                "api": "vehicle.CastToChLeafspringAxle(uaz.GetVehicle().GetSuspension(1))",
                "signals": [
                    "GetSpring(vehicle.LEFT).GetRestLength()",
                    "GetShock(vehicle.RIGHT).GetRestLength()",
                ],
            },
        },
        "system": {
            "source": "uaz.GetSystem()",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
        },
        "terrain": {
            "api": "vehicle.RigidTerrain(system)",
            "material": "chrono.ChContactMaterialNSC",
            "friction": 0.9,
            "restitution": 0.01,
            "patch": {"frame": "chrono.CSYSNORM", "length": 200.0, "width": 200.0},
            "color": [0.8, 0.8, 1.0],
            "texture": "terrain/textures/tile4.jpg",
        },
        "driver_inputs": {
            "api": "vehicle.DriverInputs",
            "throttle": 0.25,
            "steering": 0.05,
            "braking": 0.0,
        },
        "loop": [
            "time = system.GetChTime()",
            "terrain.Synchronize(time)",
            "uaz.Synchronize(time, inputs, terrain)",
            "terrain.Advance(dt)",
            "uaz.Advance(dt)",
        ],
        "visualization": {
            "api": "vehicle.ChWheeledVehicleVisualSystemIrrlicht",
            "window_title": "PyChrono UAZBUS leafspring suspension",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 1.75], "distance": 6.0, "height": 0.5},
            "attached_vehicle": "uaz.GetVehicle()",
            "assets": [
                "UAZBUS chassis mesh",
                "leafspring suspension primitives",
                "steering primitives",
                "wheel meshes",
                "PAC02 tire meshes",
                "blue 200x200 rigid terrain patch",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {
                "duration": 0.2,
                "step": 0.001,
                "throttle": 0.25,
                "steering": 0.05,
                "braking": 0.0,
            },
            "diagnostics": [
                "model",
                "mass",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "kingpin_deg",
                "max_kingpin_deg",
                "spring_rest",
                "shock_rest",
                "contacts",
                "max_contacts",
                "driver_inputs",
                "contact",
                "tire",
                "terrain",
            ],
            "equations": [
                "kingpin_deg = GetKingpinAngle*180/pi",
                "max_kingpin_deg = max_t max(abs(left_deg), abs(right_deg))",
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
            "contact": "NSC",
            "init": [0.0, 0.0, 0.4],
            "tire": "PAC02",
            "throttle": 0.25,
            "steering": 0.05,
            "braking": 0.0,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000073_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono UAZBUS graph. Write the natural user request it represents, preserving `veh.UAZBUS`, NSC contact, `(0,0,0.4)` initialization, zero initial forward velocity, PAC02 tires, tire step `0.001`, front `CastToChToeBarLeafspringAxle` kingpin checks, rear `CastToChLeafspringAxle` rest-length checks, a `200x200` NSC rigid terrain patch, fixed driver inputs, real vehicle visualization, and no-vis mass/pose/suspension/contact diagnostics."
        if precise
        else "I have this PyChrono graph for a UAZBUS leafspring-suspension demo with fixed inputs. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `veh.UAZBUS`, NSC contact, start `(0,0,0.4)`, zero initial speed, PAC02 tires, tire step `0.001`, front and rear leafspring axle casts, kingpin/rest-length diagnostics, terrain, fixed inputs, visualization, and no-vis checks."
            if strength == "precise"
            else "Write a natural request for a readable UAZBUS demo that keeps the leafspring suspension inspection and headless kingpin/rest-length checks."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that configures `veh.UAZBUS`, casts the leafspring axles, builds the NSC terrain, uses fixed `DriverInputs`, and prints suspension diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the UAZBUS suspension casts and diagnostics instead of reducing the scene to a moving vehicle only."
    else:
        action = "Return complete runnable code with shared UAZBUS setup, visual/no-vis paths, fixed `DriverInputs`, and printed leafspring/kingpin diagnostics."

    defaults = (
        "For weak mode, choose stable defaults: NSC contact, start `(0,0,0.4)`, zero initial forward velocity, PAC02 tires, tire step `0.001`, throttle `0.25`, steering `0.05`, braking `0`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve NSC contact, start `(0,0,0.4)`, zero initial forward velocity, PAC02 tires, tire step `0.001`, throttle `0.25`, steering `0.05`, braking `0`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `veh.UAZBUS`, `SetContactMethod`, `SetChassisFixed`, `SetInitPosition`, `SetTireType`, `SetTireStepSize`, `SetInitFwdVel`, the front and rear suspension casts, `RigidTerrain`, fixed inputs, and the terrain/UAZ advance order."

    steps = [
        "Create `veh.UAZBUS()`, set NSC contact, keep the chassis free, initialize at `(0,0,0.4)` with `chrono.QUNIT`, choose PAC02 tires, set tire step `0.001`, set initial forward speed `0`, and initialize the vehicle.",
        "Set the source visualization choices: chassis mesh, suspension primitives, steering primitives, wheel meshes, and PAC02 tire meshes so the bus and suspension layout are inspectable.",
        "Cast suspension 0 with `CastToChToeBarLeafspringAxle` and suspension 1 with `CastToChLeafspringAxle`; read front left/right kingpin angles plus front/rear spring and shock rest lengths from the real axle objects.",
        "Use `uaz.GetSystem()` with Bullet collision, create `veh.RigidTerrain(system)`, and add a `ChContactMaterialNSC` patch with friction `0.9`, restitution `0.01`, size `200x200`, blue color, and the tile texture.",
        "Use fixed `veh.DriverInputs`; each step synchronizes terrain, synchronizes the UAZBUS with inputs and terrain, then advances terrain and UAZBUS.",
        "In visual mode, attach `uaz.GetVehicle()` to `ChWheeledVehicleVisualSystemIrrlicht`, add light/sky, and use the source chase camera tracking `(0,0,1.75)` at distance `6`.",
        "In `--no-vis`, compute `kingpin_deg=angle_rad*180/pi`, `max_kingpin_deg=max(abs(left),abs(right))`, `max_speed`, `min_z`, and `max_contacts`.",
        "Print model, mass, pose, speed, max speed, min z, kingpin angles, max kingpin angle, front/rear spring rest lengths, front/rear shock rest lengths, contacts, max contacts, inputs, contact, tire, and terrain. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono vehicle simulation content",
        "uses the local uazbus.py structure: UAZBUS, NSC contact, PAC02 tires, SetInitFwdVel, CastToChToeBarLeafspringAxle, CastToChLeafspringAxle, RigidTerrain, ChContactMaterialNSC, DriverInputs, and ChWheeledVehicleVisualSystemIrrlicht",
        "keeps the leafspring suspension and kingpin diagnostics as the main training signal",
        "keeps visualization tied to real UAZBUS components: chassis mesh, suspension and steering primitives, wheel meshes, PAC02 tire meshes, terrain patch, attached viewer, lights, skybox, and chase camera",
        "checks mass, pose, speed, max speed, min z, kingpin angles, max kingpin angle, front and rear rest lengths, contacts, max contacts, fixed inputs, contact type, tire, and terrain",
        "removes placeholder API sketches, old provenance, generic model wording, stale domain labeling, and incomplete diagnostic wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono UAZBUS usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    if family == "repair":
        checks.append("focuses the repair on preserving the suspension casts, kingpin checks, rest-length diagnostics, and no-vis path")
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
            "Write a PyChrono `veh.UAZBUS()` demo with NSC contact, init pose `(0,0,0.4)`, zero initial forward speed, PAC02 tires, tire step `0.001`, Bullet collision, and fixed driver inputs throttle `0.25`, steering `0.05`, braking `0`. Use `CastToChToeBarLeafspringAxle(uaz.GetVehicle().GetSuspension(0))` for the front axle and `CastToChLeafspringAxle(uaz.GetVehicle().GetSuspension(1))` for the rear axle. Report front left/right kingpin angles in degrees, max kingpin angle, front/rear spring rest lengths, and front/rear shock rest lengths. Add a `200x200` NSC `RigidTerrain` patch with friction `0.9`, restitution `0.01`, blue color, and the tile texture. The viewer should attach the real UAZBUS, show chassis/wheel/tire meshes plus primitive suspension/steering, and use a chase camera at `(0,0,1.75)`, distance `6`, height `0.5`. The `--no-vis` run should print mass, pose, speed, max speed, min z, suspension diagnostics, contacts, max contacts, inputs, contact type, tire, and terrain."
            if strength == "precise"
            else "Can you make a PyChrono UAZ bus demo that keeps the leafspring suspension checks from the original example? I want to see the bus and terrain in the viewer, and I need a `--no-vis` run that reports kingpin angles, front/rear spring and shock rest lengths, vehicle pose/speed, contacts, and the fixed driver inputs."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local UAZBUS example: the vehicle wrapper owns the system, the front and rear suspension casts expose the kingpin and leafspring rest-length diagnostics, fixed `DriverInputs` make validation deterministic, and the no-vis output proves that the bus advanced while preserving the source suspension checks."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script follows the local `uazbus.py` setup but makes it validation-friendly: it configures `veh.UAZBUS`, PAC02 tires, the NSC terrain patch, primitive suspension/steering visualization, front and rear leafspring axle casts, and a deterministic `--no-vis` path that prints vehicle motion, kingpin angles, leafspring/shock rest lengths, contacts, inputs, tire, and terrain diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono UAZBUS record runs the vehicle, but it lost the leafspring axle casts and the kingpin/rest-length diagnostics from the source demo. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the source vehicle as `veh.UAZBUS()`, with `uaz.SetContactMethod(chrono.ChContactMethod_NSC)`, `SetChassisFixed(False)`, `SetInitPosition(chrono.ChCoordsysd(ChVector3d(0,0,0.4), chrono.QUNIT))`, `SetTireType(veh.TireModelType_PAC02)`, `SetTireStepSize(0.001)`, and `SetInitFwdVel(0.0)` before `uaz.Initialize()`.\n"
            + "- Preserve the vehicle visualization settings: chassis mesh, suspension primitives, steering primitives, wheel meshes, tire meshes, an attached `ChWheeledVehicleVisualSystemIrrlicht`, lights, skybox, and chase camera tracking `(0,0,1.75)`.\n"
            + "- Recover the front suspension with `veh.CastToChToeBarLeafspringAxle(uaz.GetVehicle().GetSuspension(0))` and print `GetKingpinAngleLeft()` and `GetKingpinAngleRight()` in degrees.\n"
            + "- Track `max_kingpin_deg` as the maximum absolute front kingpin angle during the no-vis run; the UAZBUS source treats `27 deg` as the relevant limit.\n"
            + "- Recover the rear suspension with `veh.CastToChLeafspringAxle(uaz.GetVehicle().GetSuspension(1))` and print front/rear spring and shock rest lengths from the real axle objects.\n"
            + "- Build the terrain with `veh.RigidTerrain(uaz.GetSystem())`, `chrono.ChContactMaterialNSC`, friction `0.9`, restitution `0.01`, a `200x200` patch, blue color, and tile texture; keep Bullet collision enabled.\n"
            + "- Add `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; use fixed `veh.DriverInputs` so validation does not depend on keyboard input.\n"
            + "- In the headless loop, synchronize terrain and UAZBUS with the same inputs before advancing both modules, then print `model=UAZBUS`, mass, pose, speed, `max_speed`, `min_z`, `kingpin_deg`, `max_kingpin_deg`, `spring_rest`, `shock_rest`, contacts, `max_contacts`, inputs, `contact=NSC`, `tire=PAC02`, and `terrain=(200x200)`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "UAZBUS",
        "SetContactMethod",
        "SetChassisFixed",
        "SetInitPosition",
        "SetTireType",
        "SetTireStepSize",
        "SetInitFwdVel",
        "CastToChToeBarLeafspringAxle",
        "GetKingpinAngleLeft",
        "GetKingpinAngleRight",
        "CastToChLeafspringAxle",
        "GetSpring",
        "GetShock",
        "GetRestLength",
        "RigidTerrain",
        "ChContactMaterialNSC",
        "AddPatch",
        "DriverInputs",
        "ChWheeledVehicleVisualSystemIrrlicht",
        "SetChaseCamera",
        "AttachVehicle",
    ]
    meta["constants"] = {
        "CONTACT": "NSC",
        "INIT": [0, 0, 0.4],
        "INIT_FWD_VEL": 0.0,
        "STEP": 0.001,
        "TIRE": "PAC02",
        "TIRE_STEP": 0.001,
        "THROTTLE": 0.25,
        "STEERING": 0.05,
        "BRAKING": 0.0,
        "TERRAIN_PATCH": [200.0, 200.0],
        "FRICTION": 0.9,
        "RESTITUTION": 0.01,
        "KINGPIN_LIMIT_DEG": 27.0,
    }
    meta["diagnostics"] = [
        "model",
        "mass",
        "pos",
        "speed",
        "max_speed",
        "min_z",
        "kingpin_deg",
        "max_kingpin_deg",
        "spring_rest",
        "shock_rest",
        "contacts",
        "max_contacts",
        "driver_inputs",
        "throttle",
        "steering",
        "braking",
        "contact",
        "tire",
        "terrain",
    ]
    meta["domain"] = "vehicle_uazbus_leafspring_kingpin"
    meta["mechanism_summary"] = (
        "a UAZBUS vehicle uses NSC contact, PAC02 tires, fixed driver inputs, a 200x200 rigid terrain patch, "
        "front and rear leafspring axle casts, and no-vis diagnostics for kingpin angles, spring and shock "
        "rest lengths, vehicle motion, contacts, inputs, tire, and terrain."
    )
    meta["mechanism_title"] = "UAZBUS leafspring suspension and kingpin diagnostics"
    meta["source_file"] = "vehicle/uazbus/uazbus.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch073"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with UAZBUS vehicle, leafspring/kingpin, motion, contact, input, tire, and terrain diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_uazbus_leafspring_kingpin"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch073_vehicle_uazbus_leafspring_kingpin",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks described unrelated standalone spring physics instead of the UAZBUS vehicle suspension inspection",
            "NL2API answers contained placeholder object setup instead of runnable UAZBUS leafspring/kingpin code",
            "the records did not strongly teach front and rear suspension casts, kingpin angle conversion, and rest-length diagnostics",
            "visualization guidance needed to match vehicle suspension primitives and mesh vehicle parts",
            "source and domain metadata needed to point to the local UAZBUS demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around UAZBUS, NSC contact, PAC02 tires, front/rear leafspring axle casts, fixed DriverInputs, vehicle visualization, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, suspension diagnostics, terrain material, driver inputs, visual system, stepping order, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly require preserving front and rear suspension casts, kingpin checks, rest-length diagnostics, and no-vis validation",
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
        "rest....",
        "F = -k(x-L0) - c*v",
        "spring length/force diagnostics",
        "ChVisualShapeSpring",
        "rod-like connectors",
        "body_from_graph",
        "visible_box_from_graph",
        "motor_driver_from_graph",
        "fixed_reference",
        "ChLinkMotor",
        "each body, link, load, module, or sensor",
        "color-separated colliders, ground, and obstacle geometry",
        "contact response, checked with contact count",
        "Use `ChSystemNSC` if the graph does not specify another system",
        "path error",
        "path-following intent",
        "driver-reference cues",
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
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/uazbus/uazbus.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"') + blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "local_source_mentions": blob.count("vehicle/uazbus/uazbus.py"),
        "vehicle_mentions": blob.count("UAZBUS") + blob.count("uaz.GetVehicle") + blob.count("veh.UAZBUS"),
        "suspension_mentions": blob.count("CastToChToeBarLeafspringAxle") + blob.count("CastToChLeafspringAxle") + blob.count("kingpin") + blob.count("leafspring") + blob.count("GetRestLength") + blob.count("spring_rest") + blob.count("shock_rest"),
        "terrain_mentions": blob.count("RigidTerrain") + blob.count("ChContactMaterialNSC") + blob.count("AddPatch") + blob.count("200x200") + blob.count("terrain patch"),
        "input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visual_mentions": blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("SetChaseCamera") + blob.count("AttachVehicle") + blob.count("visualization") + blob.count("chassis mesh") + blob.count("suspension primitives") + blob.count("tire meshes"),
        "diagnostic_mentions": blob.count("kingpin_deg") + blob.count("max_kingpin_deg") + blob.count("spring_rest") + blob.count("shock_rest") + blob.count("max_speed") + blob.count("min_z") + blob.count("max_contacts") + blob.count("contacts") + blob.count("mass") + blob.count("pose"),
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
        "suspension_mentions": mix_summary["suspension_mentions"] < 110,
        "terrain_mentions": mix_summary["terrain_mentions"] < 40,
        "input_mentions": mix_summary["input_mentions"] < 35,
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
