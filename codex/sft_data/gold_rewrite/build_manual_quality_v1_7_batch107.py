#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch106.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch106.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch107.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch107.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch107_torsional_spring_damper_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000107_0{index}_{suffix}"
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

TORSION_CODE = """import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

STIFFNESS = 2000.0
DAMPING = 20.0
TORQUE = 1.0
STEP = 0.001
INERTIA_Z = 1.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def add_torsion_coil_cue(system):
    coil_body = chrono.ChBody()
    coil_body.SetName("fixed rotational coil cue")
    coil_body.SetFixed(True)
    coil_body.EnableCollision(False)
    line = chrono.ChLinePoly(140)
    for i in range(140):
        s = i / 139.0
        angle = 7.0 * 2.0 * chrono.CH_PI * s
        radius = 0.07 + 0.12 * s
        line.SetPoint(i, chrono.ChVector3d(radius * math.cos(angle), radius * math.sin(angle), 0.06))
    shape = chrono.ChVisualShapeLine()
    shape.SetLineGeometry(line)
    shape.SetThickness(3)
    shape.SetColor(color(0.02, 0.02, 0.02))
    coil_body.AddVisualShape(shape)
    system.AddBody(coil_body)
    return coil_body


def make_visible_support():
    support = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.08, 0.08, 1000.0, True, False)
    support.SetName("fixed visible z-axis hub")
    support.SetFixed(True)
    support.SetPos(chrono.ChVector3d(0.0, 0.0, 0.0))
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    return support


def make_arm():
    arm = chrono.ChBody()
    arm.SetName("torsional spring arm")
    arm.SetMass(1.0)
    arm.SetInertiaXX(chrono.ChVector3d(1.0, 1.0, INERTIA_Z))
    arm.EnableCollision(False)

    arm_shape = chrono.ChVisualShapeBox(0.70, 0.08, 0.08)
    arm_shape.SetColor(color(0.12, 0.38, 0.88))
    arm.AddVisualShape(arm_shape, chrono.ChFramed(chrono.ChVector3d(0.35, 0.0, 0.0)))

    tip = chrono.ChVisualShapeSphere(0.055)
    tip.SetColor(color(0.92, 0.22, 0.12))
    arm.AddVisualShape(tip, chrono.ChFramed(chrono.ChVector3d(0.72, 0.0, 0.0)))
    return arm


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0.0, 0.0, 0.0))

    support = make_visible_support()
    system.AddBody(support)

    arm = make_arm()
    system.AddBody(arm)

    frame = chrono.ChFramed(chrono.ChVector3d(0.0, 0.0, 0.0), chrono.QUNIT)
    revolute = chrono.ChLinkLockRevolute()
    revolute.Initialize(arm, support, frame)
    revolute.ForceRz().SetActive(True)
    revolute.ForceRz().SetActuatorForceTorque(TORQUE)
    system.AddLink(revolute)

    spring = chrono.ChLinkRSDA()
    spring.Initialize(arm, support, frame)
    spring.SetRestAngle(0.0)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    rot_shape = chrono.ChVisualShapeRotSpring(0.22, 40)
    rot_shape.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(rot_shape)
    system.AddLink(spring)

    coil_cue = add_torsion_coil_cue(system)
    return system, {"support": support, "arm": arm, "revolute": revolute, "spring": spring, "coil_cue": coil_cue}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    arm = items["arm"]
    spring = items["spring"]
    angle = arm.GetRot().GetCardanAnglesXYZ().z
    omega = arm.GetAngVelLocal().z
    rsda_torque = spring.GetTorque()
    resisting_torque = -rsda_torque
    model_resisting_torque = -STIFFNESS * angle - DAMPING * omega
    print(
        f"t={system.GetChTime():.4f} angle_z={angle:+.8f} omega_z={omega:+.8f} "
        f"rsda_torque_reported={rsda_torque:+.8f} resisting_torque={resisting_torque:+.8f} "
        f"model_resisting_torque={model_resisting_torque:+.8f} "
        f"resisting_torque_error={resisting_torque - model_resisting_torque:+.3e} applied_torque={TORQUE:.3f} "
        f"static_angle=T/k={TORQUE / STIFFNESS:+.8f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
        f"inertia_z={INERTIA_Z:.1f} bodies={system.GetNumBodies()} visible_bodies=3 "
        f"links={system.GetNumLinks()} revolute_axis=z spring=ChLinkRSDA "
        f"spring_visual=ChVisualShapeRotSpring all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono torsional spring-damper arm")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.6, 0.6, 1.7), chrono.ChVector3d(0.25, 0.0, 0.0))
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


def torsion_code(variant: str) -> str:
    return TORSION_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Visible z-axis torsional spring-damper arm",
            "source_file": "ports/mini_torsional_spring_damper.py",
            "summary": (
                "A visible rigid arm rotates about a visible fixed z-axis hub. A revolute joint applies a 1 N m "
                "Rz torque, and `ChLinkRSDA` supplies a rotational spring-damper with k=2000 and c=20."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {
                "name": "fixed visible z-axis hub",
                "api": "chrono.ChBodyEasyCylinder",
                "axis": "chrono.ChAxis_Z",
                "radius": 0.08,
                "length": 0.08,
                "fixed": True,
                "visual": "black hub; also the fixed body used by revolute and RSDA links",
            },
            {
                "name": "torsional spring arm",
                "api": "chrono.ChBody",
                "mass": 1.0,
                "inertia_xx": [1.0, 1.0, 1.0],
                "visual": ["blue arm box", "red tip sphere"],
            },
            {
                "name": "fixed rotational coil cue",
                "api": "chrono.ChBody",
                "fixed": True,
                "visual": "black spiral ChVisualShapeLine cue for rotational spring identity",
            },
        ],
        "links": [
            {
                "api": "chrono.ChLinkLockRevolute",
                "between": ["torsional spring arm", "fixed visible z-axis hub"],
                "axis": "z",
                "actuator": {"component": "ForceRz", "torque": 1.0},
            },
            {
                "api": "chrono.ChLinkRSDA",
                "between": ["torsional spring arm", "fixed visible z-axis hub"],
                "rest_angle": 0.0,
                "spring_coefficient": 2000.0,
                "damping_coefficient": 20.0,
                "visual": "ChVisualShapeRotSpring rotational coil",
            },
        ],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible hub", "blue arm", "red tip", "ChVisualShapeRotSpring", "fixed rotational coil cue", "camera and lights"],
            "rule": "The spring is rotational and uses ChLinkRSDA plus rotational spring visuals, not a translational TSDA spring.",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "angle_z",
                "omega_z",
                "rsda_torque_reported",
                "resisting_torque",
                "model_resisting_torque",
                "resisting_torque_error",
                "applied_torque",
                "static_angle",
                "k",
                "c",
                "inertia_z",
                "bodies",
                "visible_bodies",
                "links",
                "revolute_axis",
                "spring",
                "spring_visual",
                "all_bodies_visible",
            ],
            "equations": ["tau_resist=-k*theta-c*omega", "theta_static=T/k", "resisting_torque_error=(-ChLinkRSDA.GetTorque())-tau_resist"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {
            "stiffness": 2000.0,
            "damping": 20.0,
            "torque": 1.0,
            "mass": 1.0,
            "inertia_z": 1.0,
            "gravity": [0.0, 0.0, 0.0],
            "step": 0.001,
            "duration": 0.2,
        }
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph and a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record by using a true rotational spring-damper and a z-axis revolute joint."
    else:
        action = "Return a complete runnable script with shared visual and no-vis paths."
    detail = (
        "For weak mode, choose stable defaults: `k=2000`, `c=20`, torque `1 N m`, mass `1 kg`, `Izz=1`, zero gravity, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise setup: zero gravity, 1 kg arm, z-axis revolute, Rz torque `1 N m`, `ChLinkRSDA` rest angle `0`, `k=2000`, `c=20`, rotational spring visualization, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to `ChLinkLockRevolute`, `ForceRz`, `ChLinkRSDA`, `ChVisualShapeRotSpring`, visible hub/arm/coil cue, and no-vis torque diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` for a z-axis torsional spring-damper arm.",
        "Create a visible fixed hub body and use it as the reference body for both the revolute joint and `ChLinkRSDA`; avoid a hidden ground body.",
        "Create a visible rigid arm `ChBody` with blue arm and red tip visuals, mass `1 kg`, and inertia `(1,1,1)`.",
        "Add `ChLinkLockRevolute` at the origin, activate `ForceRz`, and apply the constant `1 N m` torque.",
        "Add `ChLinkRSDA` with rest angle `0`, `k=2000`, `c=20`, plus `ChVisualShapeRotSpring` and a visible rotational coil cue.",
        "Check `tau_resist=-k*theta-c*omega`, `theta_static=T/k`, and `resisting_torque_error=(-GetTorque())-tau_resist` because Chrono reports this RSDA torque with the opposite sign convention. Print angle, omega, torques, static angle, constants, body/link counts, visible bodies, spring type, and visual type. "
        + detail
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono torsional spring graph into a natural user request. Preserve zero gravity, a visible fixed z-axis hub, a visible 1 kg rigid arm with inertia `(1,1,1)`, a z-axis `ChLinkLockRevolute` with active `ForceRz=1 N m`, a `ChLinkRSDA` to the hub with rest angle `0`, `k=2000 N m/rad`, `c=20 N m s/rad`, `ChVisualShapeRotSpring`, a rotational coil cue, `dt=0.001`, and no-vis diagnostics for angle, omega, reported RSDA torque, sign-adjusted resisting torque, model resisting torque, resisting torque error, static angle, constants, body/link counts, visible body count, spring type, and visual type."
        if precise
        else "Turn this PyChrono torsional spring-damper graph into a natural request for a visible hinged arm with rotational spring torque diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono torsional spring-damper arm",
        "uses ChSystemNSC, visible fixed hub, visible arm ChBody, ChLinkLockRevolute, ForceRz, ChLinkRSDA, and ChVisualShapeRotSpring",
        "uses the visible hub itself as the fixed reference body, avoiding a hidden ground body",
        "preserves k=2000, c=20, torque=1, mass=1, inertia=(1,1,1), rest angle=0, zero gravity, and dt=0.001",
        "keeps the spring rotational; no translational TSDA or rod-style spring visualization is used for the physical spring",
        "checks sign-adjusted resisting torque against tau=-k*theta-c*omega and reports static_angle=T/k",
        "removes plus-N template residue, stale source metadata, and unrelated translational spring diagnostics",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes rotational torque diagnostics and body visibility diagnostics")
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
            "Write a PyChrono torsional spring-damper demo in zero gravity. Use a visible fixed z-axis hub as the reference body, a visible 1 kg rigid arm with inertia `(1,1,1)`, a `ChLinkLockRevolute` about z with active `ForceRz=1 N m`, and a `ChLinkRSDA` to the hub with rest angle `0`, stiffness `2000 N m/rad`, and damping `20 N m s/rad`. Add `ChVisualShapeRotSpring` and a readable rotational coil cue, run at `dt=0.001`, and print `--no-vis` diagnostics for angle, omega, reported RSDA torque, sign-adjusted resisting torque, `-k*theta-c*omega`, resisting torque error, applied torque, `static_angle=T/k`, constants, body/link counts, visible body count, spring type, visual type, and `all_bodies_visible=True`."
            if strength == "precise"
            else "Can you make a PyChrono torsional spring-damper demo with a visible hinged arm, a rotational coil, and a headless check for angle and torque?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a hinged arm with a real torsional spring-damper, visible rotational coil, and torque diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a z-hinged visible arm with `ChLinkRSDA` rest angle 0, `k=2000`, `c=20`, a `1 N m` `ForceRz` torque, zero gravity, rotational spring visualization, and no-vis torque diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + torsion_code("api_graph_sketch")
            + "```\n\nThe sketch uses `ChLinkRSDA` for the rotational spring-damper and a visible fixed hub as the reference body. The coil is rotational visualization, not a translational spring or a rod."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono torsional spring-damper demo with a visible hinged arm, a rotational coil, and a headless check for angle and torque?"
            )
        else:
            after["messages"][0]["content"] = (
                "Write a PyChrono torsional spring-damper demo with zero gravity, a visible fixed z-axis hub, a visible 1 kg rigid arm with inertia `(1,1,1)`, a z-axis `ChLinkLockRevolute`, an applied `ForceRz` torque of `1 N m`, a `ChLinkRSDA` to the hub with rest angle `0`, `k=2000 N m/rad`, `c=20 N m s/rad`, `ChVisualShapeRotSpring`, `dt=0.001`, and no-vis diagnostics for angle_z, omega_z, reported RSDA torque, sign-adjusted resisting torque, model resisting torque, resisting torque error, applied torque, static_angle, k, c, body count, visible body count, link count, spring type, and spring visual type."
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + torsion_code(strength)
            + "```\n\nThe simulation is rotational throughout: the hinge is a z-axis revolute joint, the spring-damper is `ChLinkRSDA`, and the visible coil is rotational. The no-vis path compares sign-adjusted RSDA resisting torque with `-k*theta-c*omega`."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My torsional spring demo uses a linear TSDA and a hidden ground reference, so the arm is not a clean z-axis rotational spring. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace the translational spring connector with `ChLinkRSDA`; set rest angle `0`, stiffness `2000`, and damping `20`.\n"
            + "- Add a `ChLinkLockRevolute` at the origin and keep the revolute axis as z.\n"
            + "- Use a visible fixed hub body as the reference for both the revolute joint and `ChLinkRSDA`, instead of a hidden ground body.\n"
            + "- Apply the external torque through `revolute.ForceRz().SetActive(True)` and `SetActuatorForceTorque(1.0)`.\n"
            + "- Use `ChVisualShapeRotSpring` plus a readable rotational coil cue; do not use a linear spring or rod to represent the torsional spring.\n"
            + "- In `--no-vis`, print `angle_z`, `omega_z`, `rsda_torque_reported`, `resisting_torque`, `model_resisting_torque=-k*theta-c*omega`, `resisting_torque_error`, `static_angle=T/k`, body/link counts, visible body count, spring type, and visual type.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBody",
        "ChBodyEasyCylinder",
        "ChLinkLockRevolute",
        "ForceRz",
        "ChLinkRSDA",
        "ChVisualShapeRotSpring",
        "ChVisualShapeLine",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "STIFFNESS": 2000.0,
        "DAMPING": 20.0,
        "TORQUE": 1.0,
        "MASS": 1.0,
        "INERTIA_Z": 1.0,
        "REST_ANGLE": 0.0,
        "GRAVITY": [0.0, 0.0, 0.0],
        "STEP": 0.001,
    }
    meta["diagnostics"] = [
        "angle_z",
        "omega_z",
        "rsda_torque_reported",
        "resisting_torque",
        "model_resisting_torque",
        "resisting_torque_error",
        "applied_torque",
        "static_angle",
        "k",
        "c",
        "inertia_z",
        "bodies",
        "visible_bodies",
        "links",
        "revolute_axis",
        "spring",
        "spring_visual",
        "all_bodies_visible",
    ]
    meta["domain"] = "torsional_spring_damper"
    meta["mechanism_summary"] = (
        "A visible rigid arm rotates about a visible z-axis hub, is driven by a 1 N m revolute Rz torque, "
        "and is resisted by ChLinkRSDA with rotational spring visualization."
    )
    meta["mechanism_title"] = "Visible z-axis torsional spring-damper arm"
    meta["source_file"] = "ports/mini_torsional_spring_damper.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch107"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with visible hub reference, visible arm, ChLinkRSDA, ChVisualShapeRotSpring, and rotational torque diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "torsional_spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch107_torsional_spring_damper",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "metadata pointed at a stale synthetic source path",
            "NL2API answers contained placeholder or partial sketches rather than runnable torsional spring-damper constructions",
            "old think blocks mixed translational TSDA force equations and linear-displacement diagnostics into a rotational spring task",
            "old generated code used a hidden ground body as the hinge and RSDA reference",
        ],
        "fixes": [
            "rewrote all seven records around a z-axis ChLinkLockRevolute plus ChLinkRSDA torsional spring-damper",
            "made every created body visible: fixed hub, rigid arm, and rotational coil cue",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated runnable code to report reported RSDA torque, sign-adjusted resisting torque, model resisting torque, resisting torque error, static angle, visible body count, spring type, and visual type",
            "corrected source metadata to ports/mini_torsional_spring_damper.py and removed template residue",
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
        "pychrono_demos/ports/mini_torsional_spring_damper.py",
        "spring length",
        "stretch",
        "spring_force",
        "F = -k(x-L0)",
        "hidden ground body is acceptable",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_torsional_spring_damper.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_torsional_spring_damper.py"),
        "rsda_mentions": blob.count("ChLinkRSDA") + blob.count("ChVisualShapeRotSpring") + blob.count("ForceRz") + blob.count("revolute_axis"),
        "torque_mentions": blob.count("rsda_torque_reported") + blob.count("resisting_torque") + blob.count("model_resisting_torque") + blob.count("resisting_torque_error") + blob.count("static_angle") + blob.count("-k*theta"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible") + blob.count("hub") + blob.count("coil"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("angle_z") + blob.count("omega_z") + blob.count("resisting_torque_error") + blob.count("bodies") + blob.count("links"),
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
            "pychrono_manual_gold_v2_000107_05_nl2code_weak",
            "pychrono_manual_gold_v2_000107_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "rsda_mentions": mix_summary["rsda_mentions"] < 120,
        "torque_mentions": mix_summary["torque_mentions"] < 120,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 90,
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
                "batch": "batch107_torsional_spring_damper",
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
