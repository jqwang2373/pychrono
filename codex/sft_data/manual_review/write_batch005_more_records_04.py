#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_005_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def rows_for_vehicle(
    *,
    prefix: str,
    code_file: str,
    metadata: dict,
    graph: dict,
    weak_prompt: str,
    precise_prompt: str,
    api_weak_user: str,
    api_precise_user: str,
    focus: str,
    precise_focus: str,
    repair_prompt: str,
    repair_answer: str,
) -> list[dict]:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this vehicle model API graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            f"Read the graph as the {metadata['mechanism_title']} source, not a generic vehicle",
            f"Translate the model-specific signal: {focus}",
            "Mention rigid terrain and deterministic no-vis controls",
            "Keep visualization choices visible as part of the requested demo",
            "Ask for model label, mass, pose, speed, and system-count diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this vehicle model API graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve the concrete vehicle class, contact method, initial pose, tire type, and terrain size",
            f"Preserve the source-specific configuration: {precise_focus}",
            "Replace the interactive driver with deterministic DriverInputs for validation",
            "Advance terrain and vehicle modules in the same order as the visual demo",
            "Validate mass, pose, speed, max speed, inputs, body/contact counts, and source-specific labels",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", api_weak_user, think(
            f"Use the {metadata['mechanism_title'].split()[0]} vehicle class and RigidTerrain",
            "Configure NSC contact, no chassis collision, and TMeasy tires",
            "Use deterministic DriverInputs instead of keyboard control",
            f"Expose the source-specific field: {focus}",
            "Report model label, mass, pose, speed, bodies, and contacts",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", api_precise_user, think(
            "Map vehicle construction to the exact PyChrono vehicle model class",
            "Map terrain to ChContactMaterialNSC plus a 100 by 100 RigidTerrain patch",
            "Map controls to deterministic DriverInputs with the requested throttle and steering",
            f"Map model-specific validation to {focus}",
            "Map no-vis diagnostics to GetMass, GetPos, GetSpeed, max speed, bodies, and contacts",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think(
            f"Set the Chrono vehicle data path and create the {metadata['mechanism_title']} class",
            "Configure contact, chassis collision, initial pose, TMeasy tires, and visualization settings",
            f"Preserve the source-specific setup: {focus}",
            "Create the NSC rigid terrain patch with friction and restitution",
            "Use deterministic DriverInputs in --no-vis mode",
            "Synchronize terrain and vehicle before advancing each step",
            "Print model-specific labels plus mass, pose, speed, max speed, inputs, bodies, and contacts",
            "Choose stable defaults that preserve the source mechanism",
        ) + f"\n\n```python\n{variant_code(code, 'weak')}```\n\nThe no-vis diagnostics keep the vehicle class and source-specific configuration visible even without Irrlicht.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think(
            "Instantiate the exact vehicle class and preserve the source pose/contact/tire settings",
            f"Apply the exact source-specific configuration: {precise_focus}",
            "Create Bullet collision and a 100 by 100 NSC terrain patch",
            "Drive with the requested deterministic throttle, steering, and braking values",
            "Advance terrain and vehicle with the requested time step",
            "Attach the same class of wheeled-vehicle Irrlicht visual system for visual runs",
            "Print model, mass, pose, speed, max speed, inputs, bodies, contacts, tire, and terrain constants",
            "Keep the exact constants, class name, visualization choices, and timestep",
        ) + f"\n\n```python\n{variant_code(code, 'precise')}```\n\nThis code record is intentionally model-specific; it does not hide the distinctive setup behind a generic vehicle helper.", metadata),
        record(prefix, 7, "repair", "mixed", repair_prompt, think(
            "Keep the exact vehicle class and terrain mechanism",
            f"Restore the source-specific detail: {focus}",
            "Replace interactive-only controls with a no-vis deterministic path",
            "Use current vehicle data-path and visualization enum names",
            "Print model identity and validation metrics instead of relying on the visual window",
        ) + "\n\n" + repair_answer, metadata),
    ]
    return rows


def art_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "motor_voltage_ratio", "stall_torque", "rolling_resistance", "bodies", "contacts"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/ART.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_artcar_motor_parameters",
        "api_tags": ["ARTcar", "SetMaxMotorVoltageRatio", "SetStallTorque", "SetTireRollingResistance", "RigidTerrain", "DriverInputs"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "VOLTAGE_RATIO": 0.16, "STALL_TORQUE": 0.3, "ROLLING_RESISTANCE": 0.06},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "ARTcar motor-parameter model wrapper",
        "mechanism_summary": "ARTcar is initialized with TMeasy tires plus source-specific motor voltage ratio, stall torque, and tire rolling resistance before running on NSC rigid terrain.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with motor-parameter diagnostics."},
    }
    graph = {"vehicle": {"api": "ARTcar", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "motor_voltage_ratio": 0.16, "stall_torque": 0.3, "rolling_resistance": 0.06}, "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01}, "driver_inputs": {"throttle": 0.30, "steering": 0.06, "braking": 0}, "validation": {"equations": ["max_speed=max(|GetSpeed()|)"], "diagnostics": diagnostics}}
    return rows_for_vehicle(prefix="pychrono_manual_gold_v2_000097", code_file="vehicle_artcar_model_curated.py", metadata=metadata, graph=graph, weak_prompt="Can you make the PyChrono ARTcar model demo run headless and show the motor voltage, stall torque, and rolling resistance settings?", precise_prompt="Write a PyChrono ARTcar model demo with NSC contact, initial pose (0,0,0.5), TMeasy tires, tire step 0.001, MaxMotorVoltageRatio=0.16, StallTorque=0.3, TireRollingResistance=0.06, mesh visualization, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.30 steering 0.06 braking 0, and no-vis diagnostics for model, mass, pose, speed, max speed, motor parameters, inputs, bodies, and contacts.", api_weak_user="I need the PyChrono object graph for an ARTcar model with motor-parameter diagnostics.", api_precise_user="Give me the API graph for ARTcar with voltage ratio 0.16, stall torque 0.3, rolling resistance 0.06, and NSC terrain.", focus="motor voltage ratio, stall torque, and tire rolling resistance", precise_focus="SetMaxMotorVoltageRatio(0.16), SetStallTorque(0.3), and SetTireRollingResistance(0.06)", repair_prompt="My ARTcar record lost the electric motor parameters and looks like a generic wheeled vehicle. What should I repair?", repair_answer="Targeted repair:\n- Instantiate `veh.ARTcar()` and call `SetMaxMotorVoltageRatio(0.16)`, `SetStallTorque(0.3)`, and `SetTireRollingResistance(0.06)` before `Initialize()`.\n- Add `--no-vis` with deterministic `DriverInputs`.\n- Print the three motor/tire parameters together with model, mass, pose, speed, and max speed.\n- Keep NSC rigid terrain and TMeasy tires.\n- Keep Irrlicht only for visual inspection.")


def citybus_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "vis", "bodies", "contacts", "tire", "terrain"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/Citybus.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_citybus_mixed_visualization",
        "api_tags": ["CityBus", "RigidTerrain", "DriverInputs", "VisualizationType_MESH", "VisualizationType_PRIMITIVES", "TireModelType_TMEASY"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "VIS": {"chassis": "MESH", "suspension": "PRIMITIVES", "steering": "PRIMITIVES", "wheel": "MESH", "tire": "MESH"}},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "CityBus mixed-visualization model wrapper",
        "mechanism_summary": "CityBus uses mesh chassis/wheels/tires but primitive suspension and steering visualization on an NSC rigid terrain patch.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with mixed-visualization diagnostics."},
    }
    graph = {"vehicle": {"api": "CityBus", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": {"chassis": "MESH", "suspension": "PRIMITIVES", "steering": "PRIMITIVES", "wheel": "MESH", "tire": "MESH"}}, "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01}, "driver_inputs": {"throttle": 0.22, "steering": 0.025, "braking": 0}, "validation": {"equations": ["max_speed=max(|GetSpeed()|)"], "diagnostics": diagnostics}}
    return rows_for_vehicle(prefix="pychrono_manual_gold_v2_000098", code_file="vehicle_citybus_model_curated.py", metadata=metadata, graph=graph, weak_prompt="Can you make a PyChrono CityBus model demo with the same mixed mesh/primitive visuals and a no-vis mass/speed check?", precise_prompt="Write a PyChrono CityBus model demo with NSC contact, initial pose (0,0,0.5), TMeasy tires, chassis MESH visualization, suspension PRIMITIVES, steering PRIMITIVES, wheel MESH, tire MESH, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.22 steering 0.025 braking 0, dt=0.001, and no-vis diagnostics for model, mass, pose, speed, max speed, mixed visualization settings, inputs, bodies, contacts, tire, and terrain.", api_weak_user="I need the PyChrono object graph for a CityBus model with mixed subsystem visualization.", api_precise_user="Give me the API graph for CityBus with mesh chassis/wheels/tires, primitive suspension/steering, and TMeasy tires.", focus="mixed mesh/primitive visualization by subsystem", precise_focus="MESH for chassis/wheels/tires and PRIMITIVES for suspension/steering", repair_prompt="My CityBus record collapsed all visualization settings to one value and no longer matches the source. What should I repair?", repair_answer="Targeted repair:\n- Instantiate `veh.CityBus()` and keep the mixed visualization choices: chassis/wheels/tires as mesh, suspension/steering as primitives.\n- Use deterministic `DriverInputs` for `--no-vis`.\n- Print the visualization tuple, model label, mass, pose, speed, max speed, bodies, and contacts.\n- Keep NSC terrain with friction 0.9 and restitution 0.01.\n- Keep visual mode with the chase camera used for the bus-scale model.")


def feda_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "native_init_logs", "bodies", "contacts", "tire", "terrain"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/FEDA.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_feda_fsd_suspension",
        "api_tags": ["FEDA", "RigidTerrain", "DriverInputs", "TireModelType_TMEASY", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "THROTTLE": 0.27, "STEERING": 0.045},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "FEDA FSD-suspension model wrapper",
        "mechanism_summary": "FEDA initializes its FSD suspension and pressure-related native logs, then runs with TMeasy tires on NSC rigid terrain; no-vis suppresses native logs after recording that behavior.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after suppressing verbose native FEDA initialization logs."},
    }
    graph = {"vehicle": {"api": "FEDA", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "MESH", "native_init_logs": "FSD damper mode and ride-height pressure output"}, "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01}, "driver_inputs": {"throttle": 0.27, "steering": 0.045, "braking": 0}, "validation": {"equations": ["max_speed=max(|GetSpeed()|)"], "diagnostics": diagnostics}}
    return rows_for_vehicle(prefix="pychrono_manual_gold_v2_000099", code_file="vehicle_feda_model_curated.py", metadata=metadata, graph=graph, weak_prompt="Can you make a PyChrono FEDA model demo that runs headless, suppresses the noisy native init logs, and still reports that FSD suspension setup was used?", precise_prompt="Write a PyChrono FEDA model demo with NSC contact, initial pose (0,0,0.5), TMeasy tires, mesh visualization, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.27 steering 0.045 braking 0, dt=0.001, native FEDA FSD/ride-height initialization logs suppressed in no-vis mode, and diagnostics for model, mass, pose, speed, max speed, inputs, body count, contacts, tire, terrain, and native_init_logs=suppressed.", api_weak_user="I need the PyChrono object graph for the FEDA model and its FSD initialization behavior.", api_precise_user="Give me the API graph for FEDA with TMeasy tires, mesh visuals, NSC terrain, and suppressed native FSD init logs in no-vis.", focus="FEDA's verbose FSD damper and ride-height initialization behavior", precise_focus="FEDA class initialization with no-vis native log suppression and TMeasy tires", repair_prompt="My FEDA generated code passes, but the no-vis output is polluted by native suspension initialization logs. What should I repair?", repair_answer="Targeted repair:\n- Keep `veh.FEDA()` and its mesh/TMeasy/NSC terrain setup.\n- In no-vis mode, suppress native stdout/stderr during `Initialize()` and stepping, then print a clean diagnostic line.\n- Include `native_init_logs=suppressed` so the record still teaches why the wrapper exists.\n- Print model, mass, pose, speed, max speed, body/contact counts, tire, and terrain constants.\n- Keep visual mode unsuppressed for normal inspection.")


def gator_records() -> list[dict]:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "bodies", "contacts", "tire", "terrain"]
    metadata = {
        "source_file": "pychrono_demos/vehicle/models/Gator.py",
        "source_group": "vehicle",
        "domain": "vehicle_model_gator_utility",
        "api_tags": ["Gator", "RigidTerrain", "DriverInputs", "TireModelType_TMEASY", "ChWheeledVehicleVisualSystemIrrlicht"],
        "constants": {"STEP": 0.001, "INIT": [0, 0, 0.5], "THROTTLE": 0.26, "STEERING": 0.045},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_005_partial",
        "mechanism_title": "Gator utility-vehicle model wrapper",
        "mechanism_summary": "Gator is initialized as a compact utility vehicle with TMeasy tires, mesh visualization, and deterministic no-vis controls on NSC rigid terrain.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with Gator mass, pose, speed, and system-count diagnostics."},
    }
    graph = {"vehicle": {"api": "Gator", "contact": "NSC", "init": [0, 0, 0.5], "tire": "TMEASY", "visualization": "MESH"}, "terrain": {"api": "RigidTerrain", "size": [100, 100], "friction": 0.9, "restitution": 0.01}, "driver_inputs": {"throttle": 0.26, "steering": 0.045, "braking": 0}, "validation": {"equations": ["max_speed=max(|GetSpeed()|)"], "diagnostics": diagnostics}}
    return rows_for_vehicle(prefix="pychrono_manual_gold_v2_000100", code_file="vehicle_gator_model_curated.py", metadata=metadata, graph=graph, weak_prompt="Can you make a PyChrono Gator utility vehicle model demo with a quick headless speed and mass check?", precise_prompt="Write a PyChrono Gator vehicle-model demo with NSC contact, initial pose (0,0,0.5), TMeasy tires with tire step 0.001, mesh visualization for chassis/suspension/steering/wheels/tires, Bullet collision, a 100 by 100 RigidTerrain patch with friction 0.9 and restitution 0.01, deterministic inputs throttle 0.26 steering 0.045 braking 0, and no-vis diagnostics for model, mass, pose, speed, max speed, inputs, body count, contacts, tire, and terrain constants.", api_weak_user="I need the PyChrono API graph for a Gator utility vehicle model on rigid terrain.", api_precise_user="Give me the API graph for Gator with TMeasy tires, mesh visualization, NSC terrain, and deterministic inputs.", focus="the compact Gator utility-vehicle class and its much smaller mass/body count", precise_focus="veh.Gator with TMeasy tires, mesh visuals, and deterministic controls", repair_prompt="My Gator record is too generic and does not prove the Gator class was instantiated. What should I repair?", repair_answer="Targeted repair:\n- Instantiate `veh.Gator()` directly and print `model=Gator` plus mass and body count.\n- Keep TMeasy tires, mesh subsystem visualization, and NSC terrain.\n- Replace interactive driving with deterministic `DriverInputs` for no-vis validation.\n- Print pose, speed, max speed, inputs, contacts, tire type, and terrain constants.\n- Keep visual mode with `ChWheeledVehicleVisualSystemIrrlicht` for inspection.")


def main() -> int:
    groups = [
        ("vehicle_artcar_model_records.jsonl", art_records()),
        ("vehicle_citybus_model_records.jsonl", citybus_records()),
        ("vehicle_feda_model_records.jsonl", feda_records()),
        ("vehicle_gator_model_records.jsonl", gator_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
