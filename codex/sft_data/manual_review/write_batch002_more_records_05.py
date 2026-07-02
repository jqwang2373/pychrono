#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_002_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def single_pendulum_records() -> list[dict]:
    code = (MANUAL_DIR / "single_pendulum_curated.py").read_text(encoding="utf-8")
    title = "single revolute pendulum"
    summary = "one red cylindrical rod body starts horizontal, is pinned to fixed ground at a revolute joint, and falls under gravity while the pivot endpoint remains constrained."
    constants = {"GRAVITY": [0, -9.81, 0], "MASS": 1.0, "ROD_LENGTH": 2.0, "PIVOT": [0, 0, 1], "INITIAL_COM": [1, 0, 1], "STEP": 0.001}
    diagnostics = ["angle", "omega_z", "pos", "vel", "pivot_error", "max_pivot_error", "y_range", "energy_proxy", "energy_drift"]
    metadata = {
        "source_file": "pychrono_demos/mbs/single_pendulum/single_pendulum.py",
        "source_group": "mbs_single_pendulum",
        "domain": "pendulum_revolute",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s and 1.0 s no-vis passed; pivot endpoint error stays near zero while the rod falls under gravity."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "gray bearing cylinder at pivot"},
            {"name": "pendulum", "api": "ChBody", "mass": 1.0, "inertia": [0.2, 1.0, 1.0], "initial_com": [1, 0, 1], "visual": "red cylinder length 2 along local X"},
        ],
        "links": [
            {"name": "ground_pivot", "api": "ChLinkLockRevolute", "between": ["ground", "pendulum"], "frame": {"position": [0, 0, 1], "rotation": "identity"}},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["angle=atan2(-(y-y0), x-x0)", "pivot_error=|body.local(-L/2,0,0)-pivot|"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a simple PyChrono single-pendulum demo with a visible red rod pinned to ground, and a headless check that the pivot constraint is holding?"
    precise_prompt = "Write a PyChrono single pendulum with gravity (0,-9.81,0), a 1 kg ChBody rod of visual length 2 starting with COM at (1,0,1), a ground revolute joint at (0,0,1), red cylinder visualization, dt=0.001, and no-vis angle, angular speed, pivot-error, and vertical-travel diagnostics."
    prefix = "pychrono_manual_gold_v2_000031"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono single-pendulum graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as one rigid rod constrained by a ground revolute pivot",
            "Translate the red cylinder as the visible pendulum body",
            "Mention gravity as the driver rather than a motor or spring",
            "Use the rod endpoint at local -L/2 as the pivot constraint check",
            "Ask for angle, angular velocity, pivot error, and vertical travel diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono single-pendulum graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve gravity, mass 1, rod length 2, COM (1,0,1), and pivot (0,0,1)",
            "Require ChBody plus ChVisualShapeCylinder instead of a point-mass shortcut",
            "Require ChLinkLockRevolute at the ground pivot",
            "Compute angle from the COM relative to the pivot",
            "Request pivot_error, max_pivot_error, y_range, and energy proxy diagnostics",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need an API graph for a basic rigid-body pendulum in PyChrono. It should be a visible rod pinned to ground, not just a plotted point mass.", think(
            "Use ChSystemNSC with gravity in negative Y",
            "Create fixed ground and one dynamic ChBody rod",
            "Attach a cylinder visual along the rod body's local X axis",
            "Connect ground and rod with ChLinkLockRevolute at the pivot",
            "Validate the local rod endpoint against the pivot position",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a 1 kg single pendulum: rod COM at (1,0,1), pivot at (0,0,1), gravity down, revolute joint to ground, red cylinder visual length 2, and no-vis pivot error diagnostics.", think(
            "Map the support and rod to ChBody objects",
            "Set rod mass and inertia explicitly",
            "Use ChVisualShapeCylinder rotated from Y to X for the rod visual",
            "Initialize ChLinkLockRevolute at the absolute pivot frame",
            "Expose angle, omega_z, COM position/velocity, pivot error, and y range",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity (0,-9.81,0)",
            "Create fixed ground with a visible bearing at the pivot",
            "Create a dynamic ChBody rod with mass, inertia, COM at (1,0,1), and red cylinder visual",
            "Initialize ChLinkLockRevolute between ground and rod at (0,0,1)",
            "Compute pendulum angle from COM relative to pivot",
            "Compute pivot_error from the rod's local -L/2 endpoint to the pivot",
            "Print angle, omega_z, COM state, pivot errors, y range, and energy proxy in --no-vis",
            "Keep exact requested geometry and gravity constants" if strength == "precise" else "Choose readable defaults that preserve the rigid pendulum mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe important validation is the endpoint-based `pivot_error`, which checks the actual revolute constraint instead of only reporting the COM path.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A single-pendulum script shows a rod falling, but it never checks whether the rod endpoint actually stays on the ground pivot. How should I repair it?", think(
        "Keep the intended rigid-body pendulum",
        "Use ChLinkLockRevolute at the fixed pivot",
        "Make the rod a visible ChBody cylinder with its COM one meter from the pivot",
        "Transform the local rod endpoint to absolute coordinates for validation",
        "Print pivot_error and max_pivot_error in no-vis mode",
    ) + "\n\nTargeted repair:\n- Keep a real `ChLinkLockRevolute` between ground and the pendulum body at `(0,0,1)`.\n- Add a cylinder visual to the physical body, not a detached drawing.\n- Compute `pendulum.TransformPointLocalToParent((-L/2,0,0))` and compare it with the pivot.\n- Add `--no-vis` diagnostics for angle, angular speed, pivot error, maximum pivot error, and COM travel.", metadata))
    return records


def double_pendulum_records() -> list[dict]:
    code = (MANUAL_DIR / "double_pendulum_curated.py").read_text(encoding="utf-8")
    title = "two-link double revolute pendulum"
    summary = "two rigid cylindrical rods start horizontal under gravity; the upper rod is pinned to ground and the lower rod is pinned to the upper rod by a second revolute joint."
    constants = {"GRAVITY": [0, -9.81, 0], "MASS_EACH": 1.0, "ROD_LENGTH": 2.0, "GROUND_PIVOT": [0, 0, 1], "SECOND_JOINT": [2, 0, 1], "STEP": 0.001}
    diagnostics = ["angle1", "angle2", "upper_pos", "lower_pos", "omega", "joint_errors", "max_joint_errors", "min_lower_y", "energy_proxy", "energy_drift"]
    metadata = {
        "source_file": "pychrono_demos/mbs/double_pendulum/double_pendulum.py",
        "source_group": "mbs_double_pendulum",
        "domain": "multi_link_pendulum",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeCylinder", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s and 1.0 s no-vis passed; both revolute endpoint errors remain small while the two-link chain falls under gravity."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "gray bearing at ground pivot"},
            {"name": "upper_rod", "api": "ChBody", "mass": 1.0, "initial_com": [1, 0, 1], "visual": "red cylinder length 2"},
            {"name": "lower_rod", "api": "ChBody", "mass": 1.0, "initial_com": [3, 0, 1], "visual": "blue cylinder length 2"},
        ],
        "links": [
            {"name": "ground_to_upper", "api": "ChLinkLockRevolute", "frame": {"position": [0, 0, 1], "rotation": "identity"}},
            {"name": "upper_to_lower", "api": "ChLinkLockRevolute", "frame": {"position": [2, 0, 1], "rotation": "identity"}},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["ground_error=|upper.local(-L/2)-ground_pivot|", "inter_error=|upper.local(+L/2)-lower.local(-L/2)|"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono double-pendulum demo with two visible rods and a no-vis check for both revolute joints?"
    precise_prompt = "Write a PyChrono double pendulum with gravity (0,-9.81,0), two 1 kg ChBody rods of visual length 2 starting with COMs at (1,0,1) and (3,0,1), a ground revolute at (0,0,1), an inter-rod revolute at (2,0,1), red/blue cylinder visuals, dt=0.001, and no-vis angle plus joint endpoint-error diagnostics."
    prefix = "pychrono_manual_gold_v2_000032"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono double-pendulum graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a two-link revolute pendulum chain",
            "Translate the first revolute as the ground pivot and the second as the inter-rod joint",
            "Mention the red and blue visible rod bodies",
            "Use local rod endpoints to validate both constraints",
            "Ask for two angles, angular speeds, joint errors, and lower-rod travel diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono double-pendulum graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve gravity, two 1 kg rods, length 2, COM positions, and joint frames",
            "Require two ChLinkLockRevolute constraints rather than distance-only links",
            "Render both physical rods as cylinders aligned with local X",
            "Compute endpoint errors at the ground pivot and inter-rod pin",
            "Request angle1, angle2, omega pair, max joint errors, and lower rod travel",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a two-link double pendulum made from rigid rods, with checks that both revolute joints are actually satisfied.", think(
            "Use ChSystemNSC with gravity",
            "Create fixed ground plus two dynamic ChBody rods",
            "Attach red and blue cylinder visuals to the physical rod bodies",
            "Use one ChLinkLockRevolute from ground to upper rod and one from upper to lower rod",
            "Validate both joints with transformed local endpoints",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a double pendulum: upper COM (1,0,1), lower COM (3,0,1), ground pivot (0,0,1), inter-rod pivot (2,0,1), two revolute links, visible red/blue rods, and endpoint-error diagnostics.", think(
            "Map ground, upper rod, and lower rod to ChBody objects",
            "Set the rod visuals as length-2 cylinders along local X",
            "Initialize the ground revolute at the upper rod's left endpoint",
            "Initialize the inter-rod revolute where upper right endpoint meets lower left endpoint",
            "Expose angles, angular velocities, joint endpoint errors, min lower y, and energy proxy",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity (0,-9.81,0)",
            "Create fixed ground plus red upper and blue lower ChBody rods",
            "Attach length-2 cylinder visuals along each rod's local X axis",
            "Initialize ChLinkLockRevolute from ground to upper at (0,0,1)",
            "Initialize ChLinkLockRevolute from upper to lower at (2,0,1)",
            "Compute endpoint errors using upper local -L/2, upper local +L/2, and lower local -L/2",
            "Print two angles, COM states, angular velocities, joint errors, lower-y travel, and energy proxy",
            "Keep exact requested COMs, pivots, masses, and step size" if strength == "precise" else "Choose readable defaults that preserve the two-link pendulum chain",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe useful validation is the pair of endpoint errors: one for the ground pivot and one for the joint between rods.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A double-pendulum example has two rods in the right places, but the second rod is not actually pinned to the first one and there is no joint-error check. How should I repair it?", think(
        "Keep the intended two-link pendulum chain",
        "Use a real ChLinkLockRevolute from ground to the upper rod",
        "Use a second ChLinkLockRevolute between the upper and lower rods",
        "Validate the inter-rod joint with transformed local endpoints, not just COM distance",
        "Print both joint errors and maximum errors in no-vis mode",
    ) + "\n\nTargeted repair:\n- Add `ChLinkLockRevolute` from ground to the upper rod at `(0,0,1)`.\n- Add another `ChLinkLockRevolute` from upper rod to lower rod at `(2,0,1)`.\n- Keep the rod visuals attached to the physical `ChBody` objects.\n- Compute `upper.local(+L/2)` and `lower.local(-L/2)` in absolute coordinates and report their separation.\n- Add `--no-vis` diagnostics for both joint errors, maximum joint errors, angles, and angular velocities.", metadata))
    return records


def main() -> int:
    groups = [
        ("single_pendulum_records.jsonl", single_pendulum_records()),
        ("double_pendulum_records.jsonl", double_pendulum_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)

    existing: list[dict] = []
    new_sources = {r["metadata"]["source_file"] for r in new_records}
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} batch 002 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
