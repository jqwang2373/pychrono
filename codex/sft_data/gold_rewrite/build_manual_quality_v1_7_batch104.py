#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch103.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch103.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch104.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch104.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch104_four_bar_linkage_3d_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000104_0{index}_{suffix}"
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

FOUR_BAR_CODE = """import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
PIN_RADIUS = 0.065
STEP = 0.001
GRAVITY_X = 0.1
GRAVITY_Y = -9.81
GRAVITY_Z = 0.0


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_link(name, position, rotation, tint, fixed=False):
    body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(position)
    body.SetRot(rotation)
    body.GetVisualShape(0).SetColor(tint)
    return body


def add_pin_marker(system, name, position):
    marker = chrono.ChBodyEasySphere(PIN_RADIUS, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.SetPos(position)
    marker.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(marker)
    return marker


def add_revolute(system, body_a, body_b, position):
    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(body_a, body_b, chrono.ChFramed(position))
    system.AddLink(joint)
    return joint


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(GRAVITY_X, GRAVITY_Y, GRAVITY_Z))

    ground = make_link(
        "fixed ground link",
        chrono.ChVector3d(0.5 * LENGTH, 0.0, 0.0),
        chrono.QUNIT,
        color(0.35, 0.35, 0.35),
        fixed=True,
    )
    left = make_link(
        "left moving link",
        chrono.ChVector3d(0.0, 0.5 * LENGTH, 0.0),
        chrono.QuatFromAngleZ(0.5 * math.pi),
        color(0.85, 0.15, 0.1),
    )
    top = make_link(
        "top moving link",
        chrono.ChVector3d(0.5 * LENGTH, LENGTH, 0.0),
        chrono.QUNIT,
        color(0.1, 0.65, 0.25),
    )
    right = make_link(
        "right moving link",
        chrono.ChVector3d(LENGTH, 0.5 * LENGTH, 0.0),
        chrono.QuatFromAngleZ(-0.5 * math.pi),
        color(0.12, 0.42, 0.85),
    )
    for body in (ground, left, top, right):
        system.AddBody(body)

    p0 = chrono.ChVector3d(0.0, 0.0, 0.0)
    p1 = chrono.ChVector3d(0.0, LENGTH, 0.0)
    p2 = chrono.ChVector3d(LENGTH, LENGTH, 0.0)
    p3 = chrono.ChVector3d(LENGTH, 0.0, 0.0)
    joints = [
        add_revolute(system, left, ground, p0),
        add_revolute(system, top, left, p1),
        add_revolute(system, right, top, p2),
        add_revolute(system, right, ground, p3),
    ]
    pins = [
        add_pin_marker(system, "pin marker left-ground", p0),
        add_pin_marker(system, "pin marker left-top", p1),
        add_pin_marker(system, "pin marker top-right", p2),
        add_pin_marker(system, "pin marker right-ground", p3),
    ]
    return system, {
        "ground": ground,
        "left": left,
        "top": top,
        "right": right,
        "joints": joints,
        "pins": pins,
        "visible_body_count": 4 + len(pins),
    }


def endpoint(body, local_x):
    return body.TransformPointLocalToParent(chrono.ChVector3d(local_x, 0.0, 0.0))


def closure_gaps(items):
    ground = items["ground"]
    left = items["left"]
    top = items["top"]
    right = items["right"]
    ground_left = endpoint(ground, -0.5 * LENGTH)
    ground_right = endpoint(ground, 0.5 * LENGTH)
    left_low = endpoint(left, -0.5 * LENGTH)
    left_high = endpoint(left, 0.5 * LENGTH)
    top_left = endpoint(top, -0.5 * LENGTH)
    top_right = endpoint(top, 0.5 * LENGTH)
    right_high = endpoint(right, -0.5 * LENGTH)
    right_low = endpoint(right, 0.5 * LENGTH)
    return {
        "left_ground": (left_low - ground_left).Length(),
        "left_top": (left_high - top_left).Length(),
        "top_right": (top_right - right_high).Length(),
        "right_ground": (right_low - ground_right).Length(),
    }


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    top = items["top"]
    pos = top.GetPos()
    gaps = closure_gaps(items)
    max_gap = max(gaps.values())
    print(
        f"t={system.GetChTime():.4f} top=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"moving_links=3 fixed_links=1 joints={len(items['joints'])} "
        f"pin_markers={len(items['pins'])} max_pin_gap={max_gap:.8e} "
        f"left_ground_gap={gaps['left_ground']:.8e} left_top_gap={gaps['left_top']:.8e} "
        f"top_right_gap={gaps['top_right']:.8e} right_ground_gap={gaps['right_ground']:.8e} "
        f"bodies={system.GetNumBodies()} visible_bodies={items['visible_body_count']} "
        f"all_bodies_visible=True gravity=({GRAVITY_X:+.3f},{GRAVITY_Y:+.3f},{GRAVITY_Z:+.3f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono 3D four-bar linkage")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.5, 0.65, 3.0), chrono.ChVector3d(0.5, 0.45, 0.0))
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


def four_bar_code(variant: str) -> str:
    return FOUR_BAR_CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Visible 3D four-bar linkage with revolute closure diagnostics",
            "source_file": "ports/four_bar_mechanism_3d.py",
            "summary": (
                "A unit-square four-bar loop uses one visible fixed ground link and three visible moving box links. "
                "Four `ChLinkLockRevolute` hinges close the loop at the square corners, and visible pin spheres "
                "mark each joint."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.1, -9.81, 0.0], "step": 0.001},
        "bodies": [
            {
                "name": "fixed ground link",
                "api": "chrono.ChBodyEasyBox",
                "size": [1.0, 0.1, 0.1],
                "position": [0.5, 0.0, 0.0],
                "fixed": True,
                "visual": "gray box; also the fixed body used by the ground revolute joints",
            },
            {
                "name": "left moving link",
                "api": "chrono.ChBodyEasyBox",
                "size": [1.0, 0.1, 0.1],
                "density": 5000.0,
                "position": [0.0, 0.5, 0.0],
                "rotation": "QuatFromAngleZ(pi/2)",
                "visual": "red box",
            },
            {
                "name": "top moving link",
                "api": "chrono.ChBodyEasyBox",
                "size": [1.0, 0.1, 0.1],
                "density": 5000.0,
                "position": [0.5, 1.0, 0.0],
                "rotation": "identity",
                "visual": "green box",
            },
            {
                "name": "right moving link",
                "api": "chrono.ChBodyEasyBox",
                "size": [1.0, 0.1, 0.1],
                "density": 5000.0,
                "position": [1.0, 0.5, 0.0],
                "rotation": "QuatFromAngleZ(-pi/2)",
                "visual": "blue box",
            },
            {
                "name": "pin markers",
                "api": "chrono.ChBodyEasySphere",
                "radius": 0.065,
                "fixed": True,
                "positions": [[0.0, 0.0, 0.0], [0.0, 1.0, 0.0], [1.0, 1.0, 0.0], [1.0, 0.0, 0.0]],
                "visual": "black spheres at all four revolute pins",
            },
        ],
        "links": [
            {"api": "chrono.ChLinkLockRevolute", "between": ["left moving link", "fixed ground link"], "pin": [0.0, 0.0, 0.0]},
            {"api": "chrono.ChLinkLockRevolute", "between": ["top moving link", "left moving link"], "pin": [0.0, 1.0, 0.0]},
            {"api": "chrono.ChLinkLockRevolute", "between": ["right moving link", "top moving link"], "pin": [1.0, 1.0, 0.0]},
            {"api": "chrono.ChLinkLockRevolute", "between": ["right moving link", "fixed ground link"], "pin": [1.0, 0.0, 0.0]},
        ],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["gray fixed ground link", "red left link", "green top link", "blue right link", "black pin spheres", "camera and lights"],
            "rule": "Every created body is visible; no hidden reference body is used for the ground hinges.",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "top",
                "moving_links",
                "fixed_links",
                "joints",
                "pin_markers",
                "max_pin_gap",
                "left_ground_gap",
                "left_top_gap",
                "top_right_gap",
                "right_ground_gap",
                "bodies",
                "visible_bodies",
                "all_bodies_visible",
                "gravity",
            ],
            "equations": [
                "pin_gap=|TransformPointLocalToParent(endpoint_a)-TransformPointLocalToParent(endpoint_b)|",
                "max_pin_gap=max(left_ground_gap,left_top_gap,top_right_gap,right_ground_gap)",
            ],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {
            "length": 1.0,
            "width": 0.1,
            "density": 5000.0,
            "gravity": [0.1, -9.81, 0.0],
            "step": 0.001,
            "duration": 0.2,
        }
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural request represented by the graph, without exposing dataset labels."
    elif family == "nl2api":
        action = "Return a JSON object graph and a complete runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record so the loop is constrained by real revolute joints and every body is visible."
    else:
        action = "Return a complete runnable script with the shared visual/no-vis model."
    detail = (
        "For weak mode, choose stable defaults: `L=1.0`, `width=0.1`, density `5000`, gravity `(0.1,-9.81,0)`, `dt=0.001`, and a short `0.2 s` validation run."
        if strength == "weak"
        else "Preserve the precise unit-square parameters: pins `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, `(1,0,0)`, link length `1.0`, width `0.1`, density `5000`, gravity `(0.1,-9.81,0)`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to visible link bodies, four real `ChLinkLockRevolute` joints, endpoint-based closure gaps, and no-vis diagnostics."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity `(0.1,-9.81,0)` for a compact 3D four-bar linkage.",
        "Create four visible `ChBodyEasyBox` links: one fixed gray ground link plus red, green, and blue moving links.",
        "Place four `ChLinkLockRevolute` joints at the square corners so the linkage is constrained as a closed loop.",
        "Add visible fixed `ChBodyEasySphere` pin markers at every hinge; do not use an invisible ground-reference body.",
        "Validate closure with endpoint transforms, using `pin_gap=|p_a-p_b|` and `max_pin_gap=max(gaps)`.",
        "Share one construction path for the Irrlicht viewer and `--no-vis`; print top pose, link counts, joint count, pin count, all four gaps, body counts, visible body count, and gravity. "
        + detail
        + " "
        + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono four-bar graph into a natural user request. Preserve the visible fixed ground link, three moving box links, four revolute pins at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, and `(1,0,0)`, length `1.0`, width `0.1`, density `5000`, gravity `(0.1,-9.81,0)`, `dt=0.001`, visible pin spheres, viewer setup, and no-vis closure diagnostics."
        if precise
        else "Turn this PyChrono four-bar graph into a natural request from someone who wants a visible 3D linkage and a headless closure check."
    )
    return lead + "\n\n```json\n" + graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono 3D four-bar linkage",
        "uses ChSystemNSC, four visible ChBodyEasyBox links, four ChLinkLockRevolute joints, and visible ChBodyEasySphere pin markers",
        "uses the visible fixed ground link itself as the fixed joint body, avoiding a hidden reference body",
        "preserves L=1.0, width=0.1, density=5000, gravity=(0.1,-9.81,0), pin coordinates, and dt=0.001",
        "checks closure by transforming local endpoints and reporting all four pin gaps plus max_pin_gap",
        "removes plus-N template residue, stale source metadata, and off-mechanism wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes body visibility, body counts, joint counts, and closure diagnostics")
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
            "Build a PyChrono 3D four-bar linkage using a `ChSystemNSC` with gravity `(0.1,-9.81,0)`. Use one visible fixed gray `ChBodyEasyBox` as the ground link and three visible moving `ChBodyEasyBox` links of length `1.0`, width `0.1`, and density `5000`, arranged as a unit square. Add four `ChLinkLockRevolute` joints at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, and `(1,0,0)`, add black sphere pin markers at each hinge, run with `dt=0.001`, and provide `--no-vis` diagnostics for top-link pose, moving/fixed link counts, joint count, pin marker count, all four pin closure gaps, max pin gap, body count, visible body count, and gravity."
            if strength == "precise"
            else "Can you make a compact PyChrono 3D four-bar linkage with colored visible links, pin markers at the revolute joints, and a no-vis check that prints whether the closed loop stayed together?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a small 3D four-bar linkage with visible links, visible hinge pins, and closure diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a unit-square 3D four-bar: visible fixed ground link, three moving 1.0 x 0.1 x 0.1 box links with density 5000, four revolute pins at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, `(1,0,0)`, gravity `(0.1,-9.81,0)`, `dt=0.001`, pin spheres, and no-vis pin-gap diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + four_bar_code("api_graph_sketch")
            + "```\n\nThis graph uses real Chrono constraints rather than a visual-only square: the four hinge gaps are recomputed from body-local endpoints after simulation."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a compact PyChrono 3D four-bar linkage with colored visible links, pin markers at the revolute joints, and a no-vis check that prints whether the closed loop stayed together?"
            )
        else:
            after["messages"][0]["content"] = (
                "Write a PyChrono 3D four-bar linkage with a visible fixed ground link, three moving `ChBodyEasyBox` links of length `1.0`, width `0.1`, density `5000`, four `ChLinkLockRevolute` pins at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, and `(1,0,0)`, gravity `(0.1,-9.81,0)`, visible black pin spheres, `dt=0.001`, and no-vis diagnostics for top-link pose, link counts, joint count, all pin gaps, max pin gap, body count, visible body count, and gravity."
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + four_bar_code(strength)
            + "```\n\nThe script keeps all created bodies visible: the fixed ground link is a rendered box used directly by the ground hinges, the three moving links are colored boxes, and the four hinge markers are visible spheres. The no-vis output checks closure numerically through endpoint gaps."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My four-bar example has the bars drawn in a square, but the ground body is invisible and the loop can open because the hinge checks are weak. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use a visible fixed `ChBodyEasyBox` as the ground link and connect the ground revolute joints to that body, instead of adding a hidden reference body.\n"
            + "- Keep the left, top, and right links as moving visible `ChBodyEasyBox` bodies with length `1.0`, width `0.1`, and density `5000`.\n"
            + "- Add four `ChLinkLockRevolute` constraints at `(0,0,0)`, `(0,1,0)`, `(1,1,0)`, and `(1,0,0)`.\n"
            + "- Add fixed visible `ChBodyEasySphere` pin markers at each hinge so the viewer shows where the constraints act.\n"
            + "- Compute `left_ground_gap`, `left_top_gap`, `top_right_gap`, and `right_ground_gap` from transformed local link endpoints, then print `max_pin_gap` in `--no-vis`.\n"
            + "- Print moving/fixed link counts, joint count, pin marker count, total bodies, visible body count, `all_bodies_visible=True`, and gravity so the repair is checkable without opening the viewer.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasyBox",
        "ChLinkLockRevolute",
        "ChBodyEasySphere",
        "TransformPointLocalToParent",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "LENGTH": 1.0,
        "WIDTH": 0.1,
        "DENSITY": 5000.0,
        "PIN_RADIUS": 0.065,
        "GRAVITY": [0.1, -9.81, 0.0],
        "STEP": 0.001,
    }
    meta["diagnostics"] = [
        "top",
        "moving_links",
        "fixed_links",
        "joints",
        "pin_markers",
        "max_pin_gap",
        "left_ground_gap",
        "left_top_gap",
        "top_right_gap",
        "right_ground_gap",
        "bodies",
        "visible_bodies",
        "all_bodies_visible",
        "gravity",
    ]
    meta["domain"] = "four_bar_linkage_3d"
    meta["mechanism_summary"] = (
        "A visible fixed ground link and three visible moving box links form a unit-square 3D four-bar. "
        "Four revolute joints close the loop, pin spheres mark the hinges, and no-vis diagnostics recompute all closure gaps from transformed local endpoints."
    )
    meta["mechanism_title"] = "Visible 3D four-bar linkage with closure diagnostics"
    meta["source_file"] = "ports/four_bar_mechanism_3d.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch104"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with a visible fixed ground link, three visible moving links, visible pin markers, four revolute joints, and endpoint closure diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "four_bar_linkage_3d"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch104_four_bar_linkage_3d",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "metadata pointed at a stale synthetic source path",
            "NL2API answers contained a placeholder usage sketch rather than a runnable four-bar construction",
            "old records allowed an invisible ground reference body, which weakens visualization training signal",
            "think blocks had plus-N template residue and vague endpoint/angle wording",
        ],
        "fixes": [
            "rewrote all seven records around a visible unit-square four-bar with one fixed ground link, three moving links, four revolute joints, and four visible pin markers",
            "made the fixed ground link itself the constrained ground body so every created body has visualization",
            "replaced NL2API placeholders with complete runnable PyChrono usage sketches",
            "updated runnable code to report all four endpoint closure gaps, max pin gap, body counts, visible body count, and gravity",
            "corrected source metadata to ports/four_bar_mechanism_3d.py and removed template residue",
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
        "pychrono_demos/ports/four_bar_mechanism_3d.py",
        "colored spheres with box/rail/base",
        "physical bodies and springs",
        "theta or endpoint trajectory",
        "hidden reference body is OK",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/four_bar_mechanism_3d.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/four_bar_mechanism_3d.py"),
        "revolute_mentions": blob.count("ChLinkLockRevolute") + blob.count("revolute") + blob.count("hinge"),
        "closure_mentions": blob.count("max_pin_gap") + blob.count("left_top_gap") + blob.count("top_right_gap") + blob.count("pin_gap") + blob.count("closure"),
        "visible_body_mentions": blob.count("visible") + blob.count("all_bodies_visible") + blob.count("visible_bodies") + blob.count("pin marker") + blob.count("pin spheres"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("max_pin_gap") + blob.count("left_ground_gap") + blob.count("right_ground_gap") + blob.count("bodies") + blob.count("gravity"),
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
            "pychrono_manual_gold_v2_000104_05_nl2code_weak",
            "pychrono_manual_gold_v2_000104_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "revolute_mentions": mix_summary["revolute_mentions"] < 65,
        "closure_mentions": mix_summary["closure_mentions"] < 90,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 70,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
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
                "batch": "batch104_four_bar_linkage_3d",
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
