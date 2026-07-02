#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def double_pendulum_records() -> list[dict]:
    base_code = (MANUAL_DIR / "double_pendulum_2d_curated.py").read_text(encoding="utf-8")
    title = "planar two-bar revolute double pendulum"
    summary = "two unit-mass rigid bars of length 1.0 m connected by planar revolute joints under gravity."
    constants = {"LENGTH": 1.0, "WIDTH": 0.06, "MASS": 1.0, "GRAVITY": 9.81, "STEP": 0.001}
    diagnostics = ["joint_count", "pivot_gap", "mid_gap", "upper_position", "lower_position", "tip_position"]
    api_tags = ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeSphere", "ChVector3d", "ChVisualSystemIrrlicht"]
    metadata = {
        "source_file": "pychrono_demos/ports/planar_revolute_double_pendulum.py",
        "source_group": "codex_manual_review",
        "domain": "pendulum",
        "api_tags": api_tags,
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_rewrite",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis run printed two joint gaps near 1e-8 and bar/tip positions",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "pivot marker"},
            {"name": "upper_bar", "api": "ChBodyEasyBox", "mass": 1.0, "length": 1.0, "visual": "red bar with end markers"},
            {"name": "lower_bar", "api": "ChBodyEasyBox", "mass": 1.0, "length": 1.0, "visual": "blue bar with end markers"},
        ],
        "links": [
            {"name": "ground_joint", "api": "ChLinkLockRevolute", "between": ["upper_bar", "ground"], "location": "upper left end"},
            {"name": "mid_joint", "api": "ChLinkLockRevolute", "between": ["lower_bar", "upper_bar"], "location": "upper right / lower left"},
        ],
        "visualization": {"backend": "Irrlicht", "joint_markers": True},
        "validation": {"equations": ["pivot_gap = |upper_left - fixed_pivot|", "mid_gap = |upper_right - lower_left|"], "diagnostics": diagnostics},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    records = [
        record(
            "pychrono_manual_gold_v2_000007",
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono revolute-joint graph into a short natural request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the graph as a two-link planar double pendulum under gravity",
                "Translate the two ChLinkLockRevolute constraints into pivot and elbow joints",
                "Keep the joint markers visible because the constraint points are important",
                "Use pivot_gap and mid_gap as the geometry checks",
                "Ask for no-vis output with bar positions and tip position",
            )
            + "\n\n"
            "Can you make a PyChrono double-pendulum demo with two rigid bars connected by revolute joints? I want the pivot and middle joint to be visible, and I need a headless check that reports joint gaps and the tip position.",
            metadata,
        ),
        record(
            "pychrono_manual_gold_v2_000007",
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono revolute-joint graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve two 1.0 m rigid bars with width 0.06 and mass 1.0 each",
                "Keep gravity at 9.81 m/s^2 and dt=0.001",
                "Specify one ground revolute joint and one inter-bar revolute joint",
                "Require visual markers at the pivot, bar ends, and middle joint",
                "Request diagnostics for joint_count, pivot_gap, mid_gap, bar positions, and tip",
            )
            + "\n\n"
            "Please build a PyChrono planar double pendulum with two 1.0 m, 1 kg rigid bars under gravity 9.81 m/s^2 and dt=0.001. Use `ChLinkLockRevolute` at the fixed pivot and between the bars, show markers at the joint locations, and make `--no-vis` print joint count, pivot gap, mid-joint gap, upper/lower bar positions, and tip position.",
            metadata,
        ),
        record(
            "pychrono_manual_gold_v2_000007",
            3,
            "nl2api",
            "weak",
            "I want a PyChrono double pendulum made from two rigid bars, not just point masses. Can you outline the API graph first?",
            think(
                "Use ChSystemNSC with downward gravity",
                "Create two ChBodyEasyBox bars with endpoint markers",
                "Attach the first bar to ground with ChLinkLockRevolute",
                "Attach the second bar to the first with another ChLinkLockRevolute",
                "Plan no-vis joint gap and tip-position diagnostics",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        ),
        record(
            "pychrono_manual_gold_v2_000007",
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for a two-bar double pendulum: length=1.0, width=0.06, mass=1.0 per bar, gravity=9.81, dt=0.001, two revolute joints, visible joint markers, and no-vis joint-gap diagnostics.",
            think(
                "Map the two rigid links to red and blue ChBodyEasyBox bodies",
                "Place the fixed pivot at the upper bar's left endpoint",
                "Place the second revolute joint at the upper right and lower left endpoints",
                "Add visual endpoint markers to make constraints inspectable",
                "Expose pivot_gap and mid_gap in validation",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        ),
    ]
    for idx, strength, prompt in [
        (5, "weak", "Write a runnable PyChrono demo of a two-bar double pendulum with visible revolute joints and no-vis joint-gap diagnostics."),
        (6, "precise", "Write complete PyChrono code for a planar double pendulum with two 1.0 m, 1 kg bars, gravity=9.81, dt=0.001, two ChLinkLockRevolute joints, visible endpoint markers, and no-vis pivot/mid gap plus tip diagnostics."),
    ]:
        code = variant_code(base_code, strength)
        records.append(
            record(
                "pychrono_manual_gold_v2_000007",
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Build ChSystemNSC with gravity and a fixed ground pivot",
                    "Create two visible ChBodyEasyBox bars with local endpoint markers",
                    "Initialize one ChLinkLockRevolute from upper bar to ground",
                    "Initialize one ChLinkLockRevolute from lower bar to upper bar",
                    "Compute pivot_gap and mid_gap from transformed local endpoints",
                    "Print bar positions and tip position in --no-vis",
                )
                + f"\n\n```python\n{code}```\n\n"
                "The visual spheres mark the joint endpoints, while the revolute links enforce the actual constraints.",
                metadata,
            )
        )
    records.append(
        record(
            "pychrono_manual_gold_v2_000007",
            7,
            "repair",
            "mixed",
            "A double-pendulum record draws two bars but forgets the middle revolute joint, so the lower bar falls independently. How should I repair it?",
            think(
                "Keep the intended two-bar revolute double pendulum",
                "Use ChLinkLockRevolute at both the fixed pivot and the inter-bar joint",
                "Make the bar endpoints visible so the joint locations can be inspected",
                "Check pivot_gap and mid_gap instead of only printing body positions",
                "Validate with --no-vis after a short gravity run",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Add the missing `ChLinkLockRevolute` between the lower bar and upper bar at the shared endpoint.\n"
            "- Keep the fixed pivot revolute joint between upper bar and ground.\n"
            "- Add endpoint marker visuals on both bars so the pivot and middle joint are visible.\n"
            "- In `--no-vis`, compute `pivot_gap` and `mid_gap` from transformed local endpoints.\n"
            "- Reject the record if either gap is large after a short run.",
            metadata,
        )
    )
    return records


def chain_records(kind: str) -> list[dict]:
    is_revolute = kind == "revolute"
    file_name = "revolute_joint_chain_curated.py" if is_revolute else "prismatic_joint_chain_curated.py"
    base_code = (MANUAL_DIR / file_name).read_text(encoding="utf-8")
    title = "four-link global-axis revolute joint chain" if is_revolute else "four-link global-axis prismatic joint chain"
    summary = (
        "a four-link 3D rigid-body chain under gravity whose joint frames are built from globally specified axes; "
        + ("each connection is a ChLinkLockRevolute." if is_revolute else "each connection is a ChLinkLockPrismatic.")
    )
    constants = {
        "LENGTH": 0.4,
        "WIDTH": 0.1,
        "GRAVITY": 9.81,
        "STEP": 0.001,
        "AXES": [[0, 0, 1], [1, 1, 1], [1, 0, 0], [0, 0, 1]],
    }
    diagnostics = ["joint_type", "joint_count", "last_position", "tip_position"]
    if is_revolute:
        diagnostics += ["first_angle_z", "last_angle_z"]
    else:
        diagnostics += ["body_y_range"]
    api = "ChLinkLockRevolute" if is_revolute else "ChLinkLockPrismatic"
    metadata = {
        "source_file": f"pychrono_demos/ports/{kind}_global_axis_joint_chain.py",
        "source_group": "codex_manual_review",
        "domain": "joint_mechanism",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", api, "ChFramed", "ChQuaterniond", "ChVisualShapeSphere", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_rewrite",
            "validated_no_vis": True,
            "validation_note": f"0.05 s no-vis run printed joint_type={kind}, joint_count=4, last position, and tip position",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary, "link_count": 4, "joint_type": kind},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "role": "root body"},
            {"name": "link[i]", "api": "ChBodyEasyBox", "count": 4, "length": 0.4, "visual": "colored link with endpoint markers"},
        ],
        "joint_frames": {"constructor": "joint_frame_at(point, global_axis)", "axes": constants["AXES"]},
        "links": [{"name": f"{kind}_joint[i]", "api": api, "count": 4, "between": ["link[i]", "previous body"], "axis_source": "global axis list"}],
        "validation": {"diagnostics": diagnostics, "same_model_for_visual_and_headless": True},
    }
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    prefix = "pychrono_manual_gold_v2_000008" if is_revolute else "pychrono_manual_gold_v2_000009"
    weak_request = (
        "Can you make a PyChrono four-link chain with revolute joints whose axes come from a global axis list? I want the link endpoints visible and a no-vis check of the last link and tip."
        if is_revolute
        else "Can you make a PyChrono four-link chain with prismatic joints whose slide axes come from a global axis list? I want the link endpoints visible and a no-vis check of the last link and tip."
    )
    precise_request = (
        f"Please build a PyChrono four-link {kind} joint chain with LENGTH=0.4, WIDTH=0.1, gravity=9.81, dt=0.001, and global joint axes [[0,0,1],[1,1,1],[1,0,0],[0,0,1]]. Use {api}, show endpoint markers, and make `--no-vis` print joint type, joint count, last position, and tip position."
    )
    records = [
        record(
            prefix,
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono joint-chain graph into a short natural request.\n\n"
            f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```",
            think(
                f"Read the graph as a four-link 3D chain with {kind} joints",
                "Preserve the global-axis joint-frame construction",
                "Translate the joint API into mechanism language without hiding the axis list",
                "Keep endpoint markers visible for every link",
                "Ask for no-vis diagnostics on joint type, count, last body, and tip",
            )
            + "\n\n"
            + weak_request,
            metadata,
        ),
        record(
            prefix,
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono joint-chain graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve length 0.4, width 0.1, gravity 9.81, and dt 0.001",
                f"Require four {api} constraints",
                "Keep the four global axes in the request",
                "Mention visible endpoint markers and a camera that frames the 3D chain",
                "Request joint count, last position, and tip position diagnostics",
            )
            + "\n\n"
            + precise_request,
            metadata,
        ),
        record(
            prefix,
            3,
            "nl2api",
            "weak",
            f"I want a PyChrono four-link {kind} joint chain with globally specified joint axes. Can you outline the API graph before code?",
            think(
                "Use ChSystemNSC with gravity and a fixed ground root",
                "Create four colored ChBodyEasyBox links with endpoint markers",
                "Build a joint frame from each global axis using a normalized vector and quaternion rotation",
                f"Use {api} for every connection",
                "Plan no-vis diagnostics for joint type, joint count, last body, and tip",
            )
            + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```",
            metadata,
        ),
        record(
            prefix,
            4,
            "nl2api",
            "precise",
            f"Give me the PyChrono API graph for a four-link {kind} chain: length=0.4, width=0.1, gravity=9.81, dt=0.001, axes [[0,0,1],[1,1,1],[1,0,0],[0,0,1]], endpoint markers, and no-vis tip diagnostics.",
            think(
                "Map the ordered directions and rotations to link center placements",
                "Use joint_frame_at(point, axis) so each global axis becomes the Chrono joint frame",
                f"Use {api} instead of a generic constraint",
                "Keep all four joints and endpoint visuals explicit",
                "Expose the validation outputs that distinguish revolute and prismatic chains",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        ),
    ]
    for idx, strength, prompt in [
        (5, "weak", f"Write a runnable PyChrono demo of a four-link {kind} joint chain with visible endpoint markers and a no-vis last-link diagnostic."),
        (6, "precise", f"Write complete PyChrono code for a four-link {kind} chain using {api}, length=0.4, width=0.1, gravity=9.81, dt=0.001, global axes [[0,0,1],[1,1,1],[1,0,0],[0,0,1]], visible endpoints, and no-vis tip diagnostics."),
    ]:
        code = variant_code(base_code, strength)
        records.append(
            record(
                prefix,
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Create ChSystemNSC with downward gravity and a fixed ground root",
                    "Create four visible box links with endpoint marker spheres",
                    "Construct each joint frame from the corresponding global axis",
                    f"Connect each link to the previous body with {api}",
                    "Use the same build_system() for viewer and --no-vis",
                    "Print joint_type, joint_count, last body position, and tip position",
                )
                + f"\n\n```python\n{code}```\n\n"
                f"The important API choice is `{api}`; endpoint markers are only visual aids and do not replace the joint constraints.",
                metadata,
            )
        )
    records.append(
        record(
            prefix,
            7,
            "repair",
            "mixed",
            f"A four-link {kind} chain record creates the boxes but forgets to orient the joint frames from the global axes. How should I repair it?",
            think(
                "Keep the intended four-link global-axis joint chain",
                "Normalize each requested axis and rotate Chrono's default joint z-axis onto it",
                f"Use {api} for all four joints",
                "Keep endpoint marker visuals so the chain geometry can be inspected",
                "Verify with joint_type, joint_count, last position, and tip position in --no-vis",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Add a `joint_frame_at(point, axis)` helper that normalizes the global axis and builds the correct `ChFramed` rotation.\n"
            f"- Initialize every joint with `{api}` at the accumulated joint point.\n"
            "- Preserve the four-axis list `[[0,0,1], [1,1,1], [1,0,0], [0,0,1]]`.\n"
            "- Add endpoint marker visuals to every link, but keep the actual motion constrained by the joint APIs.\n"
            "- Add `--no-vis` diagnostics for `joint_type`, `joint_count`, last body position, and tip position.",
            metadata,
        )
    )
    return records


def main() -> int:
    records = double_pendulum_records() + chain_records("revolute") + chain_records("prismatic")
    write_jsonl(MANUAL_DIR / "double_pendulum_2d_records.jsonl", double_pendulum_records())
    write_jsonl(MANUAL_DIR / "revolute_joint_chain_records.jsonl", chain_records("revolute"))
    write_jsonl(MANUAL_DIR / "prismatic_joint_chain_records.jsonl", chain_records("prismatic"))

    accepted = []
    for path in [
        MANUAL_DIR / "pytest_example_records.jsonl",
        MANUAL_DIR / "mass_point_force_records.jsonl",
        MANUAL_DIR / "spring_pendulum_records.jsonl",
        MANUAL_DIR / "newtons_cradle_restitution_records.jsonl",
        MANUAL_DIR / "n_mass_oscillator_records.jsonl",
        MANUAL_DIR / "slider_crank_records.jsonl",
        MANUAL_DIR / "double_pendulum_2d_records.jsonl",
        MANUAL_DIR / "revolute_joint_chain_records.jsonl",
        MANUAL_DIR / "prismatic_joint_chain_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(records)} new records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
