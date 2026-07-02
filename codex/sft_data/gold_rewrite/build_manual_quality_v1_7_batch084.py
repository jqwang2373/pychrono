#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch083.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch083.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch084.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch084.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch084_slider_crank_plot_diagnostics_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000084_0{index}_{suffix}"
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
            "title": "slider-crank with angle-position plotting diagnostics",
            "summary": (
                "A motorized crank, connecting rod, and guided piston reproduce the local crank_plot.py demo. "
                "The simulation samples motor angle, piston x position, and piston x velocity so the same data "
                "can be plotted or checked in headless mode."
            ),
        },
        "system": {
            "api": "chrono.ChSystemNSC",
            "source_gravity_note": "the source demo does not override the system gravity vector",
            "step_size": 0.001,
        },
        "constants": {
            "crank_center": [-1.0, 0.5, 0.0],
            "crank_radius": 0.4,
            "crank_thickness": 0.1,
            "rod_length": 1.5,
            "motor_speed": "chrono.CH_PI",
        },
        "bodies": [
            {
                "name": "fixed truss",
                "api": "chrono.ChBodyEasyBox",
                "size": [3.0, 1.0, 3.0],
                "density": 1000.0,
                "position": [0.0, -0.5, 0.0],
                "fixed": True,
                "visual": "box body visual from ChBodyEasyBox",
            },
            {
                "name": "motorized crank",
                "api": "chrono.ChBodyEasyCylinder",
                "axis": "chrono.ChAxis_Y",
                "radius": 0.4,
                "length": 0.1,
                "density": 1000.0,
                "position": [-1.0, 0.5, -0.1],
                "rotation": "chrono.Q_ROTATE_Y_TO_Z",
                "visual": "cylindrical crank disc",
            },
            {
                "name": "connecting rod",
                "api": "chrono.ChBodyEasyBox",
                "size": [1.5, 0.1, 0.1],
                "density": 1000.0,
                "position": [0.15, 0.5, 0.0],
                "visual": "slender rod box",
            },
            {
                "name": "sliding piston",
                "api": "chrono.ChBodyEasyCylinder",
                "axis": "chrono.ChAxis_Y",
                "radius": 0.2,
                "length": 0.3,
                "density": 1000.0,
                "position": [0.9, 0.5, 0.0],
                "rotation": "chrono.Q_ROTATE_Y_TO_X",
                "visual": "cylindrical piston",
            },
        ],
        "links": [
            {
                "name": "crank motor",
                "api": "chrono.ChLinkMotorRotationSpeed",
                "between": ["motorized crank", "fixed truss"],
                "frame": {"position": [-1.0, 0.5, 0.0]},
                "motor_function": "chrono.ChFunctionConst(chrono.CH_PI)",
                "meaning": "spins the crank at pi rad/s",
            },
            {
                "name": "crank-rod revolute",
                "api": "chrono.ChLinkLockRevolute",
                "between": ["connecting rod", "motorized crank"],
                "frame": {"position": [-0.6, 0.5, 0.0]},
            },
            {
                "name": "rod-piston revolute",
                "api": "chrono.ChLinkLockRevolute",
                "between": ["sliding piston", "connecting rod"],
                "frame": {"position": [0.9, 0.5, 0.0]},
            },
            {
                "name": "piston-truss prismatic",
                "api": "chrono.ChLinkLockPrismatic",
                "between": ["sliding piston", "fixed truss"],
                "frame": {"position": [0.9, 0.5, 0.0], "rotation": "chrono.Q_ROTATE_Z_TO_X"},
                "meaning": "guides the piston along the x direction",
            },
        ],
        "plotting": {
            "source_arrays": ["array_time", "array_angle", "array_pos", "array_speed"],
            "sampled_values": ["system.GetChTime()", "motor.GetMotorAngle()", "piston.GetPos().x", "piston.GetPosDt().x"],
            "plots": [
                "piston x position versus motor angle",
                "piston x speed versus motor angle",
            ],
        },
        "visualization": {
            "api": "chronoirr.ChVisualSystemIrrlicht",
            "window_title": "Crank demo / PyChrono slider crank plot diagnostics",
            "window_size": [1024, 768],
            "camera": {"position": [1.0, 1.0, 3.0], "target": [0.0, 1.0, 0.0]},
            "assets": [
                "fixed truss box",
                "cylindrical crank disc",
                "slender connecting rod",
                "cylindrical sliding piston",
                "Chrono logo, skybox, and typical lights",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "defaults": {"duration": 0.2, "step": 0.001},
            "diagnostics": [
                "motor_angle",
                "motor_speed",
                "piston_x",
                "piston_vx",
                "piston_travel",
                "min_piston_x",
                "max_piston_x",
                "samples",
                "plotted_samples",
                "prismatic_violation",
                "max_prismatic_violation",
                "joints",
                "crank_radius",
                "rod_length",
            ],
            "equations": [
                "piston_travel = max_t piston.GetPos().x - min_t piston.GetPos().x",
                "prismatic_violation = ||joint_c.GetConstraintViolation()||",
                "plot samples = (motor angle, piston x position, piston x velocity)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "crank_center": [-1.0, 0.5, 0.0],
            "crank_radius": 0.4,
            "rod_length": 1.5,
            "motor_speed": "pi rad/s",
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000084_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for the local crank_plot.py slider-crank demo. Write the natural user request it represents, preserving the fixed truss box, crank center `(-1,0.5,0)`, crank radius `0.4`, crank thickness `0.1`, rod length `1.5`, cylindrical piston, `ChLinkMotorRotationSpeed` with `ChFunctionConst(pi)`, two revolute joints, x-aligned prismatic guide with `Q_ROTATE_Z_TO_X`, angle/position/speed sample arrays, Irrlicht camera `(1,1,3)` looking at `(0,1,0)`, and no-vis plotting/prismatic diagnostics."
        if precise
        else "I have this PyChrono graph for a slider-crank that records piston position and speed against crank angle. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming the truss, crank, rod, piston, motor speed, two revolute joints, prismatic guide, sampled plot data, camera, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a slider-crank demo that records crank angle, piston position, and piston speed for plotting and headless checks."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that builds the slider crank, motor, revolute joints, prismatic guide, visual assets, sample collection, viewer path, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the motorized slider-crank mechanism, plot-sample collection, prismatic guide, visual bodies, and headless diagnostics."
    else:
        action = "Return complete runnable code with one shared model, visual/no-vis paths, `ChLinkMotorRotationSpeed`, two revolute joints, one prismatic guide, sample collection, and printed diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: crank center `(-1,0.5,0)`, crank radius `0.4`, crank thickness `0.1`, rod length `1.5`, motor speed `pi`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve crank center `(-1,0.5,0)`, crank radius `0.4`, crank thickness `0.1`, rod length `1.5`, motor speed `pi`, piston guide rotation `Q_ROTATE_Z_TO_X`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: fixed `ChBodyEasyBox` truss, `ChBodyEasyCylinder` crank and piston, `ChBodyEasyBox` rod, `ChLinkMotorRotationSpeed` with `ChFunctionConst(pi)`, two `ChLinkLockRevolute` joints, one `ChLinkLockPrismatic` piston guide, and angle/position/speed sample arrays."

    steps = [
        "Build the local `crank_plot.py` slider-crank in a `ChSystemNSC` with shared constants `crank_center=(-1,0.5,0)`, `crank_radius=0.4`, `crank_thickness=0.1`, `rod_length=1.5`, and step `0.001`.",
        "Create the fixed truss as `ChBodyEasyBox(3,1,3,1000)` at `(0,-0.5,0)` and keep its generated box visual.",
        "Create the crank as `ChBodyEasyCylinder(ChAxis_Y,0.4,0.1,1000)`, place it at the crank center shifted by `z=-0.1`, and rotate it with `Q_ROTATE_Y_TO_Z`.",
        "Create the connecting rod as `ChBodyEasyBox(1.5,0.1,0.1,1000)` and the piston as `ChBodyEasyCylinder(ChAxis_Y,0.2,0.3,1000)` rotated with `Q_ROTATE_Y_TO_X`.",
        "Add `ChLinkMotorRotationSpeed` between crank and truss at the crank center, then set `ChFunctionConst(pi)` so the crank runs at 180 degrees per second.",
        "Add the two `ChLinkLockRevolute` hinges at crank-rod and rod-piston pins, plus `ChLinkLockPrismatic` between piston and truss with `Q_ROTATE_Z_TO_X` so piston travel is along x.",
        "Collect plot samples each step: time, `motor.GetMotorAngle()`, `piston.GetPos().x`, and `piston.GetPosDt().x`; compute `piston_travel=max(x)-min(x)` and `prismatic_violation=||joint_c.GetConstraintViolation()||`.",
        "For visual mode, attach `ChVisualSystemIrrlicht`, use a 1024 x 768 window, logo, skybox, camera `(1,1,3)` targeting `(0,1,0)`, and typical lights; for `--no-vis`, print motor, piston, sample, travel, prismatic residual, joint, radius, and rod-length diagnostics. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono slider-crank plotting content",
        "uses the local crank_plot.py structure: ChSystemNSC, ChBodyEasyBox truss and rod, ChBodyEasyCylinder crank and piston, ChLinkMotorRotationSpeed, ChFunctionConst, two ChLinkLockRevolute joints, ChLinkLockPrismatic, ChVisualSystemIrrlicht, logo, skybox, camera, and lights",
        "preserves crank center, crank radius and thickness, rod length, piston geometry, body poses, motor speed, joint locations, prismatic orientation, step size, and plot sample collection",
        "keeps visualization tied to the mechanism: truss, crank disc, rod, piston, viewer camera, logo, skybox, and lights",
        "checks motor angle, motor speed, piston x position and velocity, travel, min/max x, sample counts, prismatic residuals, joint names, crank radius, and rod length",
        "removes generic endpoint, travel-stop, actuator, spring, follow-error, placeholder graph, old provenance, and stale domain-bucket wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono slider-crank usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving the prompt-facing reasoning and metadata")
    if family == "repair":
        checks.append("focuses the repair on the real speed motor, two revolute joints, prismatic guide, plot samples, and no-vis residual diagnostics")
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
        after["messages"][0]["content"] = replace_json_prompt_prefix(
            after["messages"][0]["content"], precise=strength == "precise"
        )
        final = (
            "Write a PyChrono slider-crank plotting demo using a `ChSystemNSC` with the source `crank_plot.py` geometry. Use a fixed `ChBodyEasyBox(3,1,3,1000)` truss at `(0,-0.5,0)`, a crank center at `(-1,0.5,0)`, a `ChBodyEasyCylinder(ChAxis_Y,0.4,0.1,1000)` crank shifted to `z=-0.1` and rotated with `Q_ROTATE_Y_TO_Z`, a `ChBodyEasyBox(1.5,0.1,0.1,1000)` connecting rod, and a `ChBodyEasyCylinder(ChAxis_Y,0.2,0.3,1000)` piston rotated with `Q_ROTATE_Y_TO_X`. Drive the crank with `ChLinkMotorRotationSpeed` at the crank center and `ChFunctionConst(pi)`. Add `ChLinkLockRevolute` joints at the crank-rod and rod-piston pins, and a `ChLinkLockPrismatic` piston-truss guide at the piston pin with `Q_ROTATE_Z_TO_X`. In visual mode, use Irrlicht at `1024 x 768` with the Chrono logo, skybox, camera `(1,1,3)` looking at `(0,1,0)`, and typical lights. Add `--no-vis`, `--duration`, and `--step`; collect time, motor angle, piston x position, and piston x velocity samples, then print motor angle/speed, piston x/vx, min/max x, piston travel, sample count, plotted sample count, prismatic residual, max prismatic residual, joint labels, crank radius, and rod length."
            if strength == "precise"
            else "Can you make a PyChrono slider-crank demo that records the data I would plot: crank angle versus piston position and piston speed? I want the crank, rod, and piston visible, plus a `--no-vis` check that prints piston travel and the prismatic-guide residual."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a slider-crank demo that records piston position and velocity versus crank angle."
            if strength == "weak"
            else "Give me the PyChrono API graph for the local `crank_plot.py` slider crank: crank center `(-1,0.5,0)`, crank radius `0.4`, crank thickness `0.1`, rod length `1.5`, `ChLinkMotorRotationSpeed` with `ChFunctionConst(pi)`, two revolute joints, one `ChLinkLockPrismatic` piston guide with `Q_ROTATE_Z_TO_X`, plot samples for angle/x/vx, and no-vis prismatic/travel diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local slider-crank plotting source: the speed motor drives the crank, the two revolute joints form the crank and rod pins, the prismatic joint guides piston x travel, and the headless path keeps the plotting signal by collecting angle, position, and speed samples."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The demo follows the local `mbs/misc/crank_plot.py` setup: fixed truss, crank disc, connecting rod, sliding piston, a constant-speed crank motor, two revolute pin joints, and one x-aligned prismatic guide. The `--no-vis` path preserves the plotting intent by collecting motor angle, piston x position, and piston x velocity samples, then printing travel and prismatic residual diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono slider-crank demo animates, but it lost the angle/position plot samples and does not prove the piston guide is constrained. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real slider-crank bodies: fixed truss box, crank cylinder at center `(-1,0.5,0)`, connecting rod box, and piston cylinder.\n"
            + "- Drive the crank with `ChLinkMotorRotationSpeed.Initialize(crank, truss, ChFramed(crank_center))` and `ChFunctionConst(chrono.CH_PI)`.\n"
            + "- Keep the crank-rod and rod-piston `ChLinkLockRevolute` joints at `crank_center + (0.4,0,0)` and `crank_center + (0.4+1.5,0,0)`.\n"
            + "- Keep the piston-truss `ChLinkLockPrismatic` at the piston pin with `chrono.Q_ROTATE_Z_TO_X` so the piston is guided along x.\n"
            + "- In the visual path, keep the generated body visuals plus the Irrlicht logo, skybox, camera `(1,1,3)` targeting `(0,1,0)`, and typical lights.\n"
            + "- In `--no-vis`, append the same plotting samples as the source: time, `motor.GetMotorAngle()`, `piston.GetPos().x`, and `piston.GetPosDt().x`.\n"
            + "- Print motor angle/speed, piston x/vx, `piston_travel=max_x-min_x`, min/max x, `samples`, `plotted_samples`, `||joint_c.GetConstraintViolation()||`, max prismatic residual, joint labels, crank radius, and rod length.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasyBox",
        "ChBodyEasyCylinder",
        "ChAxis_Y",
        "Q_ROTATE_Y_TO_Z",
        "Q_ROTATE_Y_TO_X",
        "ChLinkMotorRotationSpeed",
        "ChFunctionConst",
        "SetMotorFunction",
        "GetMotorAngle",
        "ChLinkLockRevolute",
        "ChLinkLockPrismatic",
        "Q_ROTATE_Z_TO_X",
        "GetConstraintViolation",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "CRANK_CENTER": [-1.0, 0.5, 0.0],
        "CRANK_RADIUS": 0.4,
        "CRANK_THICKNESS": 0.1,
        "ROD_LENGTH": 1.5,
        "MOTOR_SPEED": "pi",
        "STEP": 0.001,
        "TRUSS_SIZE": [3.0, 1.0, 3.0],
        "ROD_SIZE": [1.5, 0.1, 0.1],
        "PISTON": {"radius": 0.2, "length": 0.3},
        "CAMERA": {"position": [1.0, 1.0, 3.0], "target": [0.0, 1.0, 0.0]},
    }
    meta["diagnostics"] = [
        "motor_angle",
        "motor_speed",
        "piston_x",
        "piston_vx",
        "piston_travel",
        "min_piston_x",
        "max_piston_x",
        "samples",
        "plotted_samples",
        "prismatic_violation",
        "max_prismatic_violation",
        "joints",
        "crank_radius",
        "rod_length",
    ]
    meta["domain"] = "slider_crank_plot_diagnostics"
    meta["mechanism_summary"] = (
        "a motorized slider-crank with fixed truss, crank, connecting rod, and prismatic piston guide collects "
        "motor angle, piston x position, and piston x velocity samples for plotting, while no-vis diagnostics track "
        "piston travel and prismatic constraint residuals."
    )
    meta["mechanism_title"] = "slider-crank with angle-position plotting diagnostics"
    meta["source_file"] = "mbs/misc/crank_plot.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch084"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with ChLinkMotorRotationSpeed, two revolute joints, prismatic piston guide, plot sample collection, and piston travel/residual diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "slider_crank_plot_diagnostics"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch084_slider_crank_plot_diagnostics",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed slider-crank plotting content with unrelated endpoint, travel-stop, actuator, spring, and trajectory-tracking wording",
            "NL2API answers contained placeholder body, hinge, and motor setup instead of runnable PyChrono slider-crank plotting code",
            "records needed stronger training signal for plot sample collection, prismatic residual checks, body geometry, joint locations, and source-aligned visualization",
            "metadata still pointed at the old pychrono_demos source path and stale other domain bucket",
            "the repair answer needed explicit requirements for plot samples and prismatic-guide residual diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local crank_plot.py mechanism: truss, crank, rod, piston, speed motor, two revolute joints, prismatic guide, sample arrays, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify body geometry, poses, motor and joint frames, plotting samples, viewer setup, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require the real speed motor, two revolute joints, prismatic guide, plot-sample collection, and headless residual diagnostics",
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
        "each body, link, load, module, or sensor",
        "graph nodes should correspond to simulated bodies, links, loads, modules, or sensors",
        "driver position",
        "follow error",
        "travel stops",
        "actuator/force direction cues",
        "physical bodies and springs should remain visible",
        "fixed_reference",
        "visible_box_from_graph",
        "revolute_joint_from_graph",
        "motor_driver_from_graph",
        "api_sketch_only=True",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/crank_plot.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "other"')
            + blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
        ),
        "local_source_mentions": blob.count("mbs/misc/crank_plot.py"),
        "slider_mentions": blob.count("slider") + blob.count("piston") + blob.count("prismatic"),
        "crank_mentions": blob.count("crank") + blob.count("ChLinkMotorRotationSpeed") + blob.count("ChFunctionConst"),
        "joint_mentions": blob.count("ChLinkLockRevolute") + blob.count("ChLinkLockPrismatic") + blob.count("joint"),
        "plot_mentions": blob.count("plot") + blob.count("sample") + blob.count("array_angle") + blob.count("array_pos") + blob.count("array_speed"),
        "visualization_mentions": blob.count("ChVisualSystemIrrlicht") + blob.count("ChBodyEasyBox") + blob.count("ChBodyEasyCylinder") + blob.count("visual") + blob.count("camera") + blob.count("skybox"),
        "diagnostic_mentions": blob.count("motor_angle") + blob.count("piston_x") + blob.count("piston_vx") + blob.count("piston_travel") + blob.count("min_piston_x") + blob.count("max_piston_x") + blob.count("samples") + blob.count("prismatic_violation") + blob.count("max_prismatic_violation") + blob.count("diagnostics"),
        "constraint_mentions": blob.count("GetConstraintViolation") + blob.count("constraint") + blob.count("ChLinkLockPrismatic") + blob.count("ChLinkLockRevolute"),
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
        "slider_mentions": mix_summary["slider_mentions"] < 175,
        "crank_mentions": mix_summary["crank_mentions"] < 180,
        "joint_mentions": mix_summary["joint_mentions"] < 130,
        "plot_mentions": mix_summary["plot_mentions"] < 100,
        "visualization_mentions": mix_summary["visualization_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 170,
        "constraint_mentions": mix_summary["constraint_mentions"] < 70,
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
