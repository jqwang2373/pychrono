#!/usr/bin/env python3
from __future__ import annotations

import json
from copy import deepcopy
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "codex/sft_data/manual_review/pytest_example_records.jsonl"
CODE_PATH = ROOT / "codex/sft_data/manual_review/pytest_example_curated.py"


TITLE = "ten distance-constrained pendulums"
SUMMARY = (
    "ten equal point-mass pendulums arranged side by side, each with its own fixed anchor, "
    "a red bob, and a ChLinkDistance constraint of length 0.8 m. Gravity is 9.81 m/s^2, "
    "each bob has mass 2.5 kg, and the initial transverse velocity is LENGTH * OMEGA_INIT."
)
CONSTANTS = {
    "COUNT": 10,
    "LENGTH": 0.8,
    "MASS": 2.5,
    "GRAVITY": 9.81,
    "OMEGA_INIT": 2.0,
    "STEP": 0.001,
}
DIAGNOSTICS = ["count", "max_length_error", "distance_range", "y_range", "first_bob_position"]
API_TAGS = [
    "ChSystemNSC",
    "ChBody",
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChLinkDistance",
    "ChVisualShapeSegment",
    "ChLineSegment",
    "ChVector3d",
    "ChVisualSystemIrrlicht",
]


def think(*steps: str) -> str:
    body = "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1))
    return f"<think>\n{body}\n</think>"


def graph(precise: bool) -> dict:
    data = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {
            "title": TITLE,
            "summary": SUMMARY,
            "count": 10,
            "layout": "pendulum i uses anchor at [i*L, 0, 0] and bob at [(i+1)*L, 0, 0]",
        },
        "bodies": [
            {"name": "base_strip", "api": "ChBodyEasyBox", "fixed": True, "visual": "pale reference strip"},
            {"name": "anchor_body[i]", "api": "ChBody", "fixed": True, "count": 10, "collision": False},
            {"name": "anchor_marker[i]", "api": "ChBodyEasySphere", "fixed": True, "count": 10, "visual": "dark pivot sphere"},
            {"name": "bob[i]", "api": "ChBodyEasySphere", "mass": 2.5, "count": 10, "visual": "red bob sphere"},
        ],
        "links": [
            {
                "name": "distance[i]",
                "api": "ChLinkDistance",
                "count": 10,
                "between": ["bob[i]", "anchor_body[i]"],
                "distance": 0.8,
                "physics_role": "|p_bob[i]-p_anchor[i]| = LENGTH",
            }
        ],
        "initial_conditions": {
            "bob_position[i]": "[(i+1)*LENGTH, 0, 0]",
            "anchor_position[i]": "[i*LENGTH, 0, 0]",
            "bob_velocity[i]": "[0, -LENGTH*OMEGA_INIT, 0]",
        },
        "visualization": {
            "backend": "Irrlicht",
            "body_visuals": True,
            "constraint_visuals": "mutable ChVisualShapeSegment guide for every distance link",
            "camera": "frame the full row of pendulums",
        },
        "validation": {
            "same_model_for_visual_and_headless": True,
            "no_vis_args": ["--no-vis", "--duration", "--step"],
            "diagnostics": DIAGNOSTICS,
        },
    }
    if precise:
        data["parameters"] = CONSTANTS
        data["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    else:
        data["simulation"] = {"short_validation_duration": 0.05}
    return data


def meta(task_family: str, strength: str) -> dict:
    return {
        "task_family": task_family,
        "prompt_strength": strength,
        "source_file": "pychrono_demos/ports/ten_distance_constrained_pendulums.py",
        "source_group": "codex_manual_review",
        "domain": "pendulum",
        "api_tags": API_TAGS,
        "constants": CONSTANTS,
        "diagnostics": DIAGNOSTICS,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": TITLE,
        "mechanism_summary": SUMMARY,
        "manual_review": {
            "status": "accepted_after_rewrite",
            "reason": "draft collapsed the 10-pendulum source mechanism to a single pendulum",
            "validated_no_vis": True,
        },
    }


def record(idx: int, family: str, strength: str, user: str, assistant: str) -> dict:
    return {
        "id": f"pychrono_manual_gold_v2_000001_{idx:02d}_{family}_{strength}",
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": meta(family, strength),
    }


def main() -> int:
    code = CODE_PATH.read_text(encoding="utf-8")
    records = []

    weak_graph = graph(False)
    precise_graph = graph(True)

    records.append(
        record(
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono API sketch into a short, natural user request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the object graph as a row of 10 distance-constrained pendulums, not one pendulum",
                "Keep the user-facing request focused on anchors, red bobs, visible length guides, and a headless check",
                "Use |p_bob-p_anchor| = L as the physical relation that must survive translation",
                "Avoid exposing implementation-only details unless they help the user specify the mechanism",
                "Ask for a readable viewer and a quick no-vis diagnostic",
            )
            + "\n\n"
            "Can you make a compact PyChrono demo with ten pendulums arranged in a row? "
            "Each one should have a visible pivot, a red bob, and a visible length guide, and I need a headless check that reports whether the distance constraints stay close to 0.8 m.",
        )
    )

    records.append(
        record(
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono API sketch into a specific user request with the important parameters preserved.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the graph as 10 repeated anchor-bob systems coupled only through shared parameters",
                "Preserve COUNT=10, LENGTH=0.8, MASS=2.5, GRAVITY=9.81, OMEGA_INIT=2.0, and STEP=0.001",
                "Mention ChLinkDistance behavior in user language as a fixed pendulum length",
                "Require visible anchors, bobs, and segment guides for all 10 constraints",
                "Request diagnostics for count, max length error, distance range, y range, and the first bob position",
            )
            + "\n\n"
            "Please build a PyChrono simulation of 10 identical distance-constrained pendulums. "
            "Use length 0.8 m, mass 2.5 kg per bob, gravity 9.81 m/s^2, initial angular-rate equivalent omegaInit=2.0 rad/s, and a 0.001 s step. "
            "Show each pivot and red bob, draw a guide for every distance constraint, and make `--no-vis` print count, max length error, distance range, y range, and the first bob position.",
        )
    )

    records.append(
        record(
            3,
            "nl2api",
            "weak",
            "I want a PyChrono demo with a row of small pendulums. Each bob should swing from its own pivot, and I want to see the constraint lengths instead of just invisible links. Can you outline the API graph before code?",
            think(
                "Convert the request into a repeated anchor-bob-distance-link pattern",
                "Use ChSystemNSC with gravity and one fixed anchor body per pendulum",
                "Use ChBodyEasySphere for visible pivot markers and red bob bodies",
                "Use ChLinkDistance for the real pendulum constraint and ChVisualShapeSegment only as the guide",
                "Plan a no-vis run that reports aggregate length errors across all pendulums",
            )
            + "\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
        )
    )

    records.append(
        record(
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for 10 distance-constrained pendulums: L=0.8 m, mass=2.5 kg, gravity=9.81, omegaInit=2.0, step=0.001. I want all pivots, bobs, and distance guides visible, plus a no-vis length-error check.",
            think(
                "Represent the mechanism as 10 repeated pendulum entries with shifted x positions",
                "Set anchor_i at i*L and bob_i at (i+1)*L so each ChLinkDistance starts at its rest length",
                "Assign each bob velocity [0, -L*omegaInit, 0]",
                "Keep ChLinkDistance as the physical constraint and a mutable segment as the visual guide",
                "Expose the exact constants and validation metrics in the graph",
            )
            + "\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
        )
    )

    weak_code_prompt = (
        "Can you write a runnable PyChrono script for a row of pendulums? "
        "I want ten visible pivots and bobs, visible distance guides, and a quick `--no-vis` check that proves the constraints are staying healthy."
    )
    precise_code_prompt = (
        "Write the complete PyChrono code for 10 distance-constrained pendulums. "
        "Use COUNT=10, LENGTH=0.8, MASS=2.5, GRAVITY=9.81, OMEGA_INIT=2.0, STEP=0.001. "
        "Initialize anchor_i at i*L, bob_i at (i+1)*L, bob velocity [0, -L*OMEGA_INIT, 0], draw a segment guide for each ChLinkDistance, and add `--no-vis` diagnostics."
    )

    code_think_common = [
        "Build a single build_system() that creates the same model for viewer and headless modes",
        "Loop over COUNT=10 and create a fixed anchor, visible pivot marker, red bob, and ChLinkDistance for each pendulum",
        "Use |p_bob[i]-p_anchor[i]| = LENGTH and report max_length_error after stepping",
        "Use ChVisualShapeSegment guides only for visualization; ChLinkDistance remains the real constraint",
        "Run Irrlicht only in visual mode and keep --no-vis free of GUI imports",
    ]
    records.append(
        record(
            5,
            "nl2code",
            "weak",
            weak_code_prompt,
            think(*code_think_common, "Print count, distance range, y range, and first bob position as a smoke test")
            + f"\n\n```python\n{code}```\n\n"
            "This program creates ten independent distance-constrained pendulums in one PyChrono system. "
            "Run `python demo.py --no-vis --duration 0.05` to check the constraint errors without opening the viewer.",
        )
    )

    records.append(
        record(
            6,
            "nl2code",
            "precise",
            precise_code_prompt,
            think(
                *code_think_common,
                "Keep COUNT, LENGTH, MASS, GRAVITY, OMEGA_INIT, and DEFAULT_STEP as top-level constants",
                "Verify the precise setup by printing max_length_error and distance_range",
            )
            + f"\n\n```python\n{code}```\n\n"
            "The constants at the top match the requested values, and the same `build_system()` is used by visual and no-vis runs.",
        )
    )

    records.append(
        record(
            7,
            "repair",
            "mixed",
            "I have a draft PyChrono training example that was supposed to model 10 distance-constrained pendulums, but the code only creates one pendulum and the API graph only has one anchor and one bob. How should I repair it so the data matches the intended simulation?",
            think(
                "Keep the intended mechanism as ten repeated ChLinkDistance pendulums",
                "Reject a single-pendulum simplification because it loses COUNT, shifted anchors, and aggregate diagnostics",
                "Update the API graph to include repeated anchor_body[i], anchor_marker[i], bob[i], and distance[i] entries",
                "Rewrite the code loop so every physical bob and pivot has visualization",
                "Use segment guides for constraints and report max_length_error across all 10 links in --no-vis",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Replace the single anchor/mass graph with a repeated 10-pendulum graph.\n"
            "- Preserve `COUNT=10`, `LENGTH=0.8`, `MASS=2.5`, `GRAVITY=9.81`, `OMEGA_INIT=2.0`, and `STEP=0.001`.\n"
            "- In code, loop over `i in range(COUNT)` and create `anchor_body`, `anchor_marker`, `bob`, and `ChLinkDistance` for each pendulum.\n"
            "- Add a mutable `ChVisualShapeSegment` guide for every distance link so the constraint is visible without pretending it is a rigid rod.\n"
            "- Make `--no-vis` print `count`, `max_length_error`, `distance_range`, `y_range`, and `first_bob_position`.\n"
            "- Re-run compile plus `--no-vis --duration 0.05`; reject the record unless `count=10` appears in the diagnostic output.",
        )
    )

    for item in records:
        text = json.dumps(item, ensure_ascii=False).lower()
        if "exudyn" in text:
            raise RuntimeError(f"provenance leak in {item['id']}")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as handle:
        for item in records:
            handle.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"wrote {len(records)} records to {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
