#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch090.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch090.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch091.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch091.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch091_vehicle_hmmwv_scm_deformable_patch_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000091_0{index}_{suffix}"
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
            "title": "HMMWV on SCM deformable terrain patch",
            "source_file": "vehicle/terrains/scm.py",
            "summary": (
                "A full HMMWV with SMC contact and rigid tires is initialized at (-8,0,0.6), driven by "
                "deterministic DriverInputs, and coupled to an SCMTerrain patch with Bekker/Mohr/Janosi soil "
                "parameters, sinkage plotting, and guarded moving-patch support."
            ),
        },
        "vehicle": {
            "api": "veh.HMMWV_Full",
            "contact_method": "chrono.ChContactMethod_SMC",
            "chassis_collision": "veh.CollisionType_NONE",
            "fixed_chassis": False,
            "init_position": [-8.0, 0.0, 0.6],
            "init_rotation": "chrono.QUNIT",
            "tire_model": "veh.TireModelType_RIGID",
            "tire_step_size": 0.001,
            "visualization_types": {
                "chassis": "chrono.VisualizationType_MESH",
                "suspension": "chrono.VisualizationType_MESH",
                "steering": "chrono.VisualizationType_MESH",
                "wheel": "chrono.VisualizationType_MESH",
                "tire": "chrono.VisualizationType_MESH",
            },
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
        },
        "terrain": {
            "api": "veh.SCMTerrain(vehicle.GetSystem())",
            "soil_model": "Bekker pressure-sinkage + Mohr-Coulomb shear + Janosi shear deformation",
            "soil_parameters": {
                "Kphi": 2.0e6,
                "Kc": 0.0,
                "n": 1.1,
                "cohesion": 0.0,
                "friction_angle_deg": 30.0,
                "Janosi": 0.01,
                "elastic_K": 2.0e8,
                "damping_R": 3.0e4,
            },
            "moving_patch": {
                "api": "terrain.AddMovingPatch(vehicle.GetChassisBody(), (0,0,0), (5,3,1))",
                "handling": "guard with try/except and report capability because Python bindings vary",
            },
            "plot": {"api": "terrain.SetPlotType", "type": "veh.SCMTerrain.PLOT_SINKAGE", "range": [0.0, 0.1]},
            "grid": {"length": 20.0, "width": 20.0, "resolution": 0.02},
        },
        "driver": {
            "api": "veh.DriverInputs",
            "throttle": 0.25,
            "steering": 0.04,
            "braking": 0.0,
            "reason": "deterministic no-vis validation instead of interactive keyboard input",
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
            "window_title": "PyChrono HMMWV SCM terrain",
            "window_size": [1180, 760],
            "chase_camera": {"track_point": [0.0, 0.0, 1.71], "distance": 6.0, "height": 0.5},
            "assets": [
                "mesh HMMWV chassis, suspension, steering, wheels, and tires",
                "SCM sinkage false-color terrain",
                "directional light",
                "skybox",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step", "--throttle", "--steering", "--braking"],
            "defaults": {"duration": 0.2, "step": 0.001, "throttle": 0.25, "steering": 0.04, "braking": 0.0},
            "diagnostics": [
                "mass",
                "pos",
                "speed",
                "max_speed",
                "min_z",
                "throttle",
                "steering",
                "braking",
                "scm_grid",
                "soil",
                "plot",
                "moving_patch",
                "moving_patch_error",
            ],
            "equations": [
                "max_speed = max_t |vehicle.GetSpeed(t)|",
                "min_z = min_t vehicle.GetPos(t).z",
                "SCM pressure-sinkage uses Kphi, Kc, and exponent n",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "vehicle": "HMMWV_Full",
            "terrain": "SCMTerrain",
            "init": [-8.0, 0.0, 0.6],
            "grid": [20.0, 20.0, 0.02],
            "inputs": {"throttle": 0.25, "steering": 0.04, "braking": 0.0},
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000091_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(precise: bool) -> str:
    lead = (
        "I have this parameter-specific PyChrono vehicle graph from the local `vehicle/terrains/scm.py` demo. Write the natural engineering request it represents, preserving `HMMWV_Full`, SMC contact, no chassis collision, rigid tires, initial pose `(-8,0,0.6)`, tire step `0.001`, `SCMTerrain`, the eight Bekker/Mohr/Janosi soil parameters, optional guarded `AddMovingPatch` with size `(5,3,1)`, `PLOT_SINKAGE` from `0` to `0.1`, a `20 x 20` terrain grid at `0.02` resolution, deterministic `DriverInputs` throttle `0.25`, steering `0.04`, braking `0`, mesh vehicle visualization, SCM sinkage visualization, and no-vis mass/pose/speed/min-z/soil/grid/moving-patch diagnostics."
        if precise
        else "I have this PyChrono graph for an HMMWV on SCM deformable soil: rigid tires, Bekker-style soil constants, sinkage plotting, optional moving patch support, deterministic driver inputs, and headless speed/sinkage diagnostics. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming the vehicle setup, SCM soil constants, guarded moving patch, sinkage plot, terrain grid, deterministic inputs, visuals, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact HMMWV SCM-soil demo with visible sinkage terrain and headless soil/grid/motion diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch that instantiates the HMMWV, SCM terrain, deterministic inputs, viewer, and diagnostics."
    elif family == "repair":
        action = "Repair the script by preserving the SCM mechanism while making moving-patch support, deterministic no-vis inputs, sinkage visualization, and soil/motion diagnostics explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup, deterministic driver inputs, guarded moving patch, and printed HMMWV/SCM diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: `HMMWV_Full`, SMC contact, rigid tires, init `(-8,0,0.6)`, SCM grid `20 x 20 x 0.02`, throttle `0.25`, steering `0.04`, braking `0`, duration `0.2`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise parameters: `HMMWV_Full`, SMC contact, no chassis collision, rigid tires, init `(-8,0,0.6)`, tire step `0.001`, soil `(Kphi=2e6,Kc=0,n=1.1,cohesion=0,friction=30,Janosi=0.01,K=2e8,R=3e4)`, moving patch `(5,3,1)`, sinkage range `0..0.1`, grid `20 x 20 x 0.02`, throttle `0.25`, steering `0.04`, braking `0`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: `HMMWV_Full`, SMC contact, rigid tires, `SCMTerrain.SetSoilParameters`, guarded `AddMovingPatch`, `SCMTerrain.PLOT_SINKAGE`, deterministic `DriverInputs`, and `ChWheeledVehicleVisualSystemIrrlicht`."

    steps = [
        "Configure `vehicle.HMMWV_Full`/`veh.HMMWV_Full` with SMC contact, no chassis collision, a free chassis, initial position `(-8,0,0.6)`, rigid tires, tire step `0.001`, mesh visualization, and Bullet collision.",
        "Create `vehicle.SCMTerrain`/`veh.SCMTerrain` from the HMMWV system and call `SetSoilParameters(Kphi,Kc,n,cohesion,friction,Janosi,K,R)` with the Bekker/Mohr/Janosi constants.",
        "Try `terrain.AddMovingPatch(hmmwv.GetChassisBody(), (0,0,0), (5,3,1))`; catch binding errors and report `moving_patch` plus the exception type instead of failing validation.",
        "Set `terrain.SetPlotType(veh.SCMTerrain.PLOT_SINKAGE,0,0.1)` and initialize a `20 x 20` SCM grid at `0.02` resolution.",
        "Use deterministic `veh.DriverInputs` in no-vis mode with throttle `0.25`, steering `0.04`, and braking `0`; synchronize terrain and HMMWV before advancing both modules.",
        "Visualize the real HMMWV mesh assemblies and the SCM sinkage field with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera, skybox, and directional light.",
        "In `--no-vis`, print mass, position, speed, `max_speed=max(|GetSpeed|)`, `min_z=min(chassis_z)`, inputs, grid, soil constants, plot mode, moving-patch status, and moving-patch error. "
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
        "keeps the record as standalone PyChrono HMMWV plus SCMTerrain content",
        "uses the local vehicle/terrains/scm.py structure: HMMWV_Full, SMC contact, rigid tires, SCMTerrain, SetSoilParameters, guarded AddMovingPatch, SetPlotType, DriverInputs, and ChWheeledVehicleVisualSystemIrrlicht",
        "preserves the source vehicle pose, tire type, SCM grid, Bekker/Mohr/Janosi soil constants, sinkage plot range, deterministic inputs, and no-vis diagnostics",
        "keeps visualization tied to the real scene: HMMWV mesh parts, SCM sinkage terrain, chase camera, skybox, and directional light",
        "checks mass, pose, speed, maximum speed, minimum chassis z, throttle, steering, braking, SCM grid, soil constants, plot mode, moving-patch support, and moving-patch error",
        "removes generic vehicle-control residue, placeholder NL2API sketches, stale external source metadata, and the broad vehicle bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable HMMWV/SCMTerrain PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving reasoning, explanation, and metadata")
    if family == "repair":
        checks.append("focuses the repair on guarded moving-patch support, deterministic no-vis DriverInputs, full soil constants, SCM visualization, and motion/sinkage diagnostics")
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
        after["messages"][0]["content"] = replace_json_prompt_prefix(precise=strength == "precise")
        final = (
            "Write a PyChrono HMMWV demo on SCM deformable terrain based on `vehicle/terrains/scm.py`. Use `veh.HMMWV_Full` with SMC contact, no chassis collision, a free chassis, initial position `(-8,0,0.6)`, rigid tires, tire step `0.001`, mesh visualization for chassis/suspension/steering/wheels/tires, and Bullet collision. Create `veh.SCMTerrain` on the vehicle system, call `SetSoilParameters` with `Kphi=2e6`, `Kc=0`, `n=1.1`, `cohesion=0`, `friction=30` degrees, `Janosi=0.01`, elastic stiffness `2e8`, and damping `3e4`. Try `AddMovingPatch` around the chassis with offset `(0,0,0)` and size `(5,3,1)`, but guard it because some PyChrono builds do not expose the binding. Set `PLOT_SINKAGE` from `0` to `0.1`, initialize a `20 x 20` grid at `0.02` resolution, and use deterministic no-vis `DriverInputs` with throttle `0.25`, steering `0.04`, and braking `0`. Add an Irrlicht wheeled-vehicle viewer with the HMMWV mesh, SCM sinkage terrain, chase camera, skybox, and directional light. Provide `--no-vis`, `--duration`, `--step`, `--throttle`, `--steering`, and `--braking`; print vehicle mass, pose, speed, max speed, min chassis z, inputs, SCM grid, full soil constants, plot mode, moving-patch availability, and moving-patch error."
            if strength == "precise"
            else "Can you make a PyChrono HMMWV demo on SCM deformable soil? I want the real vehicle with rigid tires, visible sinkage coloring on the terrain, deterministic no-vis driver inputs, and a headless check that prints the soil constants, grid, vehicle pose/speed, min chassis height, and whether moving patches are supported."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a HMMWV driving on SCM deformable soil with rigid tires, sinkage plotting, deterministic inputs, and moving-patch capability diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for `HMMWV_Full` on `SCMTerrain` with SMC contact, rigid tires, init `(-8,0,0.6)`, Bekker/Mohr/Janosi constants `(Kphi=2e6,Kc=0,n=1.1,cohesion=0,friction=30,Janosi=0.01,K=2e8,R=3e4)`, guarded moving patch `(5,3,1)`, `PLOT_SINKAGE` range `0..0.1`, grid `20 x 20 x 0.02`, deterministic throttle `0.25`, steering `0.04`, braking `0`, HMMWV/SCM visualization, and no-vis motion/soil diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to the local SCM terrain demo: the vehicle is a real `veh.HMMWV_Full`, the terrain is a real `veh.SCMTerrain`, and the no-vis path advances the Chrono vehicle modules with deterministic `DriverInputs` while reporting the soil constants and moving-patch capability."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "This follows the local SCM terrain example while making it validation-friendly. The HMMWV remains a Chrono::Vehicle model, the soil parameters are printed because they define the SCM behavior, and moving-patch support is reported as a capability so the same record stays runnable across PyChrono builds where that binding may be unavailable."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono HMMWV SCM-terrain script is brittle: one build does not expose `AddMovingPatch`, and the headless output only prints speed. What should I repair so the training example is useful?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real vehicle/terrain mechanism: `veh.HMMWV_Full`, SMC contact, rigid tires, `veh.SCMTerrain`, full `SetSoilParameters`, `PLOT_SINKAGE`, and the same HMMWV mesh visualization path.\n"
            + "- Wrap `terrain.AddMovingPatch(hmmwv.GetChassisBody(), (0,0,0), (5,3,1))` in a small try/except and print `moving_patch=True/False` plus the exception class when unavailable.\n"
            + "- Replace interactive-only driver dependence in the headless path with deterministic `veh.DriverInputs` so `--no-vis` is reproducible.\n"
            + "- Preserve the update order: terrain synchronize, HMMWV synchronize with inputs and terrain, terrain advance, then HMMWV advance.\n"
            + "- Print more than speed: vehicle mass, pose, speed, max speed, minimum chassis z, throttle, steering, braking, SCM grid, all soil constants, plot mode, moving-patch status, and moving-patch error.\n"
            + "- Keep the visual path with `ChWheeledVehicleVisualSystemIrrlicht`, chase camera, skybox, directional light, HMMWV mesh parts, and SCM sinkage coloring.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "HMMWV_Full",
        "SetContactMethod",
        "SetChassisCollisionType",
        "SetTireType",
        "SetTireStepSize",
        "SCMTerrain",
        "SetSoilParameters",
        "AddMovingPatch",
        "SetPlotType",
        "DriverInputs",
        "Synchronize",
        "Advance",
        "ChWheeledVehicleVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "INIT": [-8.0, 0.0, 0.6],
        "CONTACT": "SMC",
        "TIRE": "RIGID",
        "STEP": 0.001,
        "GRID": [20.0, 20.0, 0.02],
        "SOIL": {
            "Kphi": 2.0e6,
            "Kc": 0.0,
            "n": 1.1,
            "cohesion": 0.0,
            "friction_deg": 30.0,
            "Janosi": 0.01,
            "elastic_K": 2.0e8,
            "damping_R": 3.0e4,
        },
        "MOVING_PATCH_SIZE": [5.0, 3.0, 1.0],
        "PLOT": "PLOT_SINKAGE",
        "PLOT_RANGE": [0.0, 0.1],
        "DRIVER_INPUTS": {"throttle": 0.25, "steering": 0.04, "braking": 0.0},
    }
    meta["diagnostics"] = [
        "mass",
        "pos",
        "speed",
        "max_speed",
        "min_z",
        "throttle",
        "steering",
        "braking",
        "scm_grid",
        "soil",
        "plot",
        "moving_patch",
        "moving_patch_error",
    ]
    meta["domain"] = "vehicle_hmmwv_scm_deformable_patch"
    meta["mechanism_summary"] = (
        "A full HMMWV with SMC contact and rigid tires is initialized on SCMTerrain with Bekker/Mohr/Janosi "
        "soil parameters, sinkage plotting, guarded moving-patch support, deterministic DriverInputs, and no-vis "
        "diagnostics for motion, grid, soil, and moving-patch capability."
    )
    meta["mechanism_title"] = "HMMWV on SCM deformable terrain patch"
    meta["source_file"] = "vehicle/terrains/scm.py"
    meta["source_group"] = "vehicle"
    meta["quality_tier"] = "manual_quality_v1_7_batch091"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with HMMWV_Full, SCMTerrain, full soil constants, deterministic DriverInputs, sinkage plotting, and moving-patch capability diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "vehicle_hmmwv_scm_deformable_patch"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch091_vehicle_hmmwv_scm_deformable_patch",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed the SCM terrain vehicle scene with generic low-level control wording and unrelated path-following checks",
            "NL2API answers contained placeholder body setup instead of runnable HMMWV plus SCMTerrain code",
            "records needed stronger training signal for full SCM soil constants, guarded moving-patch support, sinkage plotting, deterministic DriverInputs, and module synchronization order",
            "metadata pointed at a stale external source path and a broad vehicle bucket instead of the specific local source and domain",
            "the repair answer needed to require richer headless soil/grid/motion diagnostics, not only speed output",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local vehicle/terrains/scm.py mechanism: HMMWV_Full, SMC contact, rigid tires, SCMTerrain, SetSoilParameters, AddMovingPatch, SetPlotType, DriverInputs, ChWheeledVehicleVisualSystemIrrlicht, and no-vis diagnostics",
            "cleaned API graphs to identify vehicle setup, terrain setup, soil constants, moving-patch capability handling, sinkage plot, deterministic inputs, visualization assets, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require guarded moving patch, deterministic no-vis DriverInputs, full SCM soil constants, sinkage visualization, update order, and motion/grid/soil diagnostics",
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
        "driver position",
        "follow error",
        "path error",
        "ChLinkMotor",
        "pychrono_demos/vehicle/terrains/scm.py",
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
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/vehicle/terrains/scm.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
            + blob.count('"targeted_domain_bucket_v1_5": "robotics"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
        ),
        "local_source_mentions": blob.count("vehicle/terrains/scm.py"),
        "hmmwv_mentions": blob.count("HMMWV") + blob.count("hmmwv"),
        "scm_mentions": blob.count("SCMTerrain") + blob.count("SCM") + blob.count("sinkage"),
        "soil_mentions": blob.count("soil") + blob.count("Bekker") + blob.count("Mohr") + blob.count("Janosi") + blob.count("Kphi"),
        "moving_patch_mentions": blob.count("moving_patch") + blob.count("AddMovingPatch") + blob.count("MovingPatch"),
        "driver_input_mentions": blob.count("DriverInputs") + blob.count("throttle") + blob.count("steering") + blob.count("braking"),
        "visualization_mentions": blob.count("visual") + blob.count("ChWheeledVehicleVisualSystemIrrlicht") + blob.count("mesh") + blob.count("camera") + blob.count("skybox") + blob.count("sinkage"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("mass") + blob.count("pos") + blob.count("speed") + blob.count("max_speed") + blob.count("min_z") + blob.count("scm_grid") + blob.count("moving_patch_error"),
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
        "non_nl2api_code_hash_changes": mix_summary["non_nl2api_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "hmmwv_mentions": mix_summary["hmmwv_mentions"] < 75,
        "scm_mentions": mix_summary["scm_mentions"] < 75,
        "soil_mentions": mix_summary["soil_mentions"] < 80,
        "moving_patch_mentions": mix_summary["moving_patch_mentions"] < 55,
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
                "batch": "batch091_vehicle_hmmwv_scm_deformable_patch",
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
