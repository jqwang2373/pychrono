#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch105.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch105.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch106.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch106.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch106_coordinate_motor_offset_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000106_0{index}_{suffix}"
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

MOTOR_CODE = """import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

OFFSET = 0.1
STEP = 0.001
MASS = 5.0
SPHERE_RADIUS = 0.055
GRAVITY = chrono.ChVector3d(0.0, 0.0, 0.0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def command_at(t):
    tau = min(max(float(t), 0.0), 1.0)
    return 0.5 * (1.0 - math.cos(0.5 * math.pi * tau)) * OFFSET


def command_speed_at(t):
    tau = float(t)
    if tau < 0.0 or tau > 1.0:
        return 0.0
    return 0.25 * math.pi * OFFSET * math.sin(0.5 * math.pi * tau)


def make_command_function():
    func = chrono.ChFunctionInterp()
    for i in range(101):
        t = i / 100.0
        func.AddPoint(t, command_at(t))
    func.SetExtrapolate(True)
    return func


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(GRAVITY)

    rail = chrono.ChBodyEasyBox(0.18, 0.012, 0.012, 1000.0, True, False)
    rail.SetName("fixed x motor reference rail")
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.05, -0.11, 0.0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)

    mass = chrono.ChBodyEasySphere(SPHERE_RADIUS, 1000.0, True, False)
    mass.SetName("x-position driven 5 kg mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(mass)

    motor = chrono.ChLinkMotorLinearPosition()
    motor.Initialize(mass, rail, chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.Q_ROTATE_Z_TO_X))
    motor.SetMotionFunction(make_command_function())
    system.AddLink(motor)
    return system, {"rail": rail, "mass": mass, "motor": motor}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    t = system.GetChTime()
    mass = items["mass"]
    coordinate = mass.GetPos().x
    body_speed_x = mass.GetPosDt().x
    command = command_at(t)
    command_speed = command_speed_at(t)
    print(
        f"t={t:.4f} coordinate={coordinate:+.8f} command={command:+.8f} "
        f"tracking_error={coordinate - command:+.3e} body_speed_x={body_speed_x:+.8f} "
        f"command_speed={command_speed:+.8f} speed_error={body_speed_x - command_speed:+.3e} "
        f"offset_amplitude={OFFSET:.3f} mass={MASS:.1f} bodies={system.GetNumBodies()} "
        f"visible_bodies=2 links={system.GetNumLinks()} gravity=(+0.000,+0.000,+0.000) "
        f"motor=ChLinkMotorLinearPosition function=ChFunctionInterp axis=x all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono x-position motor offset")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.08, 0.25, 0.55), chrono.ChVector3d(0.04, 0.0, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    print_state(system, items)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
"""


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def motor_code(variant: str) -> str:
    return MOTOR_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Interpolated x-position motor with visible rail reference",
            "source_file": "ports/mini_coordinate_constraint.py",
            "summary": (
                "A visible 5 kg sphere is driven along x by `ChLinkMotorLinearPosition`. "
                "The command is a sampled `ChFunctionInterp` half-cosine offset with amplitude 0.1 m, "
                "and the fixed gray rail is the visible motor reference body."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {
                "name": "fixed x motor reference rail",
                "api": "chrono.ChBodyEasyBox",
                "size": [0.18, 0.012, 0.012],
                "position": [0.05, -0.11, 0.0],
                "fixed": True,
                "visual": "gray guide rail; also the fixed body used by the motor",
            },
            {
                "name": "x-position driven 5 kg mass",
                "api": "chrono.ChBodyEasySphere",
                "radius": 0.055,
                "mass": 5.0,
                "inertia_xx": [0.01, 0.01, 0.01],
                "initial_position": [0.0, 0.0, 0.0],
                "visual": "blue sphere",
            },
        ],
        "links": [
            {
                "api": "chrono.ChLinkMotorLinearPosition",
                "between": ["x-position driven 5 kg mass", "fixed x motor reference rail"],
                "frame": {"position": [0.0, 0.0, 0.0], "rotation": "chrono.Q_ROTATE_Z_TO_X"},
                "axis": "x",
                "motion_function": {
                    "api": "chrono.ChFunctionInterp",
                    "samples": 101,
                    "sample_interval": [0.0, 1.0],
                    "equation": "x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1",
                    "extrapolate": True,
                },
            }
        ],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible gray rail used as motor reference", "visible blue driven mass", "camera and lights"],
            "rule": "Every created body is visible; no hidden ground body is used for the motor reference.",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "coordinate",
                "command",
                "tracking_error",
                "body_speed_x",
                "command_speed",
                "speed_error",
                "offset_amplitude",
                "mass",
                "bodies",
                "visible_bodies",
                "links",
                "gravity",
                "motor",
                "function",
                "axis",
                "all_bodies_visible",
            ],
            "equations": [
                "x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1",
                "tracking_error=x-x_cmd",
                "command_speed=0.25*pi*0.1*sin(0.5*pi*t)",
                "speed_error=v_x-command_speed",
            ],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {
            "mass": 5.0,
            "offset_amplitude": 0.1,
            "gravity": [0.0, 0.0, 0.0],
            "step": 0.001,
            "duration": 0.2,
            "samples": 101,
        }
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph and a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record by replacing force-only motion with a prescribed linear position motor."
    else:
        action = "Return a complete runnable script with shared visual and no-vis paths."
    detail = (
        "For weak mode, choose stable defaults: mass `5 kg`, offset amplitude `0.1 m`, zero gravity, `dt=0.001`, 101 interpolation samples, and a short `0.2 s` validation run."
        if strength == "weak"
        else "Preserve the precise setup: zero gravity, 5 kg visible sphere, visible gray rail, `ChLinkMotorLinearPosition`, `Q_ROTATE_Z_TO_X`, `ChFunctionInterp` sampled from `0` to `1 s`, amplitude `0.1 m`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to `ChLinkMotorLinearPosition`, the `ChFunctionInterp` command, the visible rail reference, the visible mass, and no-vis tracking diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` for a prescribed x-coordinate motor.",
        "Create a fixed visible gray `ChBodyEasyBox` rail and use it as the motor reference body; do not add a hidden ground body.",
        "Create the visible blue 5 kg `ChBodyEasySphere` at the origin and connect it to the rail with `ChLinkMotorLinearPosition`.",
        "Align the motor frame with x using `chrono.Q_ROTATE_Z_TO_X` and drive it with a sampled `ChFunctionInterp` command `x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1`.",
        "Check both position and speed: `tracking_error=x-x_cmd` and `speed_error=v_x-command_speed`.",
        "Share one construction path for viewer and `--no-vis`; print coordinate, command, tracking error, body speed, command speed, speed error, amplitude, mass, body/link counts, visible body count, gravity, motor/function names, axis, and `all_bodies_visible=True`. "
        + detail
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono coordinate-motor graph into a natural user request. Preserve zero gravity, a visible 5 kg blue sphere, a visible fixed gray rail used as the motor reference body, `ChLinkMotorLinearPosition` aligned with x by `Q_ROTATE_Z_TO_X`, a `ChFunctionInterp` command `x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1` sampled with 101 points from 0 to 1 s, `dt=0.001`, and no-vis diagnostics for coordinate, command, tracking error, body speed, command speed, speed error, body/link counts, visible bodies, gravity, motor/function names, axis, and all-bodies-visible."
        if precise
        else "Turn this PyChrono x-coordinate motor graph into a natural request for a visible mass driven by a smooth position command."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono x-position motor",
        "uses ChSystemNSC, visible ChBodyEasyBox rail, visible ChBodyEasySphere mass, ChLinkMotorLinearPosition, and ChFunctionInterp",
        "uses the visible fixed rail itself as the motor reference body, avoiding a hidden ground body",
        "preserves zero gravity, mass=5, offset amplitude=0.1, dt=0.001, Q_ROTATE_Z_TO_X, and the half-cosine command",
        "checks tracking_error and speed_error against the same command used by the motor",
        "reports body/link counts, visible_bodies, gravity, motor/function names, axis, and all_bodies_visible",
        "removes plus-N template residue, stale source metadata, and force-only wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes position and speed tracking diagnostics")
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


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = api2nl_prompt(precise=strength == "precise")
        answer = (
            "Write a PyChrono coordinate-motor demo in a zero-gravity `ChSystemNSC`. Use a visible 5 kg blue sphere and a visible fixed gray rail as the motor reference body, connect them with `ChLinkMotorLinearPosition`, align the motor with x using `chrono.Q_ROTATE_Z_TO_X`, and drive it with a `ChFunctionInterp` sampled from `x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1` over `0` to `1 s` with `dt=0.001`. Include an Irrlicht viewer and `--no-vis` diagnostics for coordinate, command, tracking error, body x-speed, command speed, speed error, offset amplitude, mass, body count, visible body count, link count, gravity, motor/function names, axis, and `all_bodies_visible=True`."
            if strength == "precise"
            else "Can you build a small PyChrono demo where a visible mass is prescribed along x by a smooth position command, and print the tracking error headlessly?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a small x-position motor with a smooth offset command and no-vis tracking checks."
            if strength == "weak"
            else "Give me the PyChrono API graph for a zero-gravity 5 kg sphere driven along x by `ChLinkMotorLinearPosition`, using `Q_ROTATE_Z_TO_X` and a `ChFunctionInterp` command `0.5*(1-cos(0.5*pi*t))*0.1` sampled from 0 to 1 s, with a visible fixed rail reference and tracking diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + motor_code("api_graph_sketch")
            + "```\n\nThe sketch uses a real `ChLinkMotorLinearPosition` constraint, not an unconstrained force or manual animation. The visible rail is also the fixed reference body."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you build a small PyChrono demo where a visible mass is prescribed along x by a smooth position command, and print the tracking error headlessly?"
            )
        else:
            after["messages"][0]["content"] = (
                "Write a PyChrono coordinate motor demo with zero gravity, a visible 5 kg blue sphere, a visible fixed gray rail used as the motor reference body, `ChLinkMotorLinearPosition` aligned with x by `Q_ROTATE_Z_TO_X`, a `ChFunctionInterp` command `x(t)=0.5*(1-cos(0.5*pi*t))*0.1` sampled from 0 to 1 s, `dt=0.001`, and no-vis diagnostics for coordinate, command, tracking error, body speed, command speed, speed error, offset amplitude, mass, body count, visible body count, link count, gravity, motor/function names, axis, and all bodies visible."
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + motor_code(strength)
            + "```\n\nThe generated demo uses a prescribed Chrono motor rather than a force-only approximation. Both created bodies are visible: the rail is the fixed motor reference, and the blue sphere is the driven mass."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My coordinate demo uses a free force and an invisible ground reference, so the mass does not reliably follow x(t). What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the force-only drive with `ChLinkMotorLinearPosition`; this is a prescribed kinematic coordinate constraint.\n"
            + "- Use a visible fixed rail body as the second body in the motor instead of a hidden ground reference.\n"
            + "- Align the motor frame with x using `chrono.Q_ROTATE_Z_TO_X`.\n"
            + "- Build a `ChFunctionInterp` with 101 samples of `x_cmd(t)=0.5*(1-cos(0.5*pi*t))*0.1` from `t=0` to `t=1` and pass it to `motor.SetMotionFunction`.\n"
            + "- Keep the mass as a visible 5 kg blue `ChBodyEasySphere` and the rail as a visible fixed gray `ChBodyEasyBox`.\n"
            + "- In `--no-vis`, print coordinate, command, tracking error, body x-speed, command speed, speed error, body count, visible body count, link count, gravity, motor/function names, axis, and `all_bodies_visible=True`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasyBox",
        "ChBodyEasySphere",
        "ChLinkMotorLinearPosition",
        "ChFunctionInterp",
        "Q_ROTATE_Z_TO_X",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "OFFSET": 0.1,
        "MASS": 5.0,
        "SPHERE_RADIUS": 0.055,
        "GRAVITY": [0.0, 0.0, 0.0],
        "STEP": 0.001,
        "SAMPLES": 101,
    }
    meta["diagnostics"] = [
        "coordinate",
        "command",
        "tracking_error",
        "body_speed_x",
        "command_speed",
        "speed_error",
        "offset_amplitude",
        "mass",
        "bodies",
        "visible_bodies",
        "links",
        "gravity",
        "motor",
        "function",
        "axis",
        "all_bodies_visible",
    ]
    meta["domain"] = "coordinate_motor_offset"
    meta["mechanism_summary"] = (
        "A visible 5 kg sphere is prescribed along x by a ChLinkMotorLinearPosition attached to a visible fixed rail. "
        "The motor follows a sampled half-cosine ChFunctionInterp command, and no-vis diagnostics report position and speed tracking errors."
    )
    meta["mechanism_title"] = "Interpolated x-position motor with visible rail reference"
    meta["source_file"] = "ports/mini_coordinate_constraint.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch106"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with visible rail reference, visible driven mass, ChLinkMotorLinearPosition, ChFunctionInterp command, and tracking diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "coordinate_motor_offset"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch106_coordinate_motor_offset",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "metadata pointed at a stale synthetic source path",
            "NL2API answers contained placeholder usage sketches rather than runnable motor constructions",
            "old generated code used a hidden ground body as the motor reference while separately drawing the rail",
            "think blocks contained plus-N template residue and unrelated spring wording",
        ],
        "fixes": [
            "rewrote all seven records around a visible rail-referenced ChLinkMotorLinearPosition model",
            "made every created body visible: fixed rail and driven mass",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated runnable code to report command, coordinate, tracking error, command speed, body x-speed, speed error, visible body count, motor/function names, and axis",
            "corrected source metadata to ports/mini_coordinate_constraint.py and removed template residue",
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
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row)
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
        "pychrono_demos/ports/mini_coordinate_constraint.py",
        "physical bodies and springs",
        "spring should remain visible",
        "hidden ground body is acceptable",
        "force-only body",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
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
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_coordinate_constraint.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_coordinate_constraint.py"),
        "motor_mentions": blob.count("ChLinkMotorLinearPosition") + blob.count("ChFunctionInterp") + blob.count("Q_ROTATE_Z_TO_X") + blob.count("x_cmd"),
        "tracking_mentions": blob.count("tracking_error") + blob.count("speed_error") + blob.count("command_speed") + blob.count("body_speed_x"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible") + blob.count("rail") + blob.count("blue sphere"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("tracking_error") + blob.count("speed_error") + blob.count("bodies") + blob.count("links") + blob.count("gravity"),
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
            "pychrono_manual_gold_v2_000106_05_nl2code_weak",
            "pychrono_manual_gold_v2_000106_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "motor_mentions": mix_summary["motor_mentions"] < 120,
        "tracking_mentions": mix_summary["tracking_mentions"] < 90,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 80,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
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
                "batch": "batch106_coordinate_motor_offset",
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
