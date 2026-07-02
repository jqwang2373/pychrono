#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def record(idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"pychrono_manual_gold_v2_000004_{idx:02d}_{family}_{strength}",
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": meta,
    }


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def main() -> int:
    code = (MANUAL_DIR / "newtons_cradle_restitution_curated.py").read_text(encoding="utf-8")
    title = "Newton cradle restitution comparison"
    summary = (
        "four parallel rows of five contact-enabled steel spheres, where the final sphere in each row is offset and launched leftward; "
        "the rows differ only by contact restitution values 1.00, 0.95, 0.80, and 0.10."
    )
    constants = {
        "RADIUS": 0.14,
        "SPACING": "2.05 * RADIUS",
        "STEP": 0.00075,
        "INCOMING_OFFSET": 0.55,
        "INCOMING_VX": -1.55,
        "RESTITUTION_VALUES": [1.0, 0.95, 0.8, 0.1],
    }
    diagnostics = ["rows", "contact_count", "leading_vx_per_row", "incoming_vx_per_row", "x_range_per_row", "vx_range_per_row"]
    api_tags = [
        "ChSystemNSC",
        "ChContactMaterialNSC",
        "ChBodyEasySphere",
        "ChBodyEasyBox",
        "ChCollisionSystem",
        "ChSolver",
        "ChVector3d",
        "ChVisualSystemIrrlicht",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/newton_cradle_restitution_comparison.py",
        "source_group": "codex_manual_review",
        "domain": "contact",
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
            "validation_note": "0.45 s no-vis run shows restitution-dependent leading and incoming sphere velocities",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "collision_system": "BULLET", "solver": "PSOR"},
        "mechanism": {"title": title, "summary": summary, "row_count": 4, "spheres_per_row": 5},
        "materials": [
            {"name": "row_material[j]", "api": "ChContactMaterialNSC", "friction": 0.0, "restitution": "one of [1.00, 0.95, 0.80, 0.10]"}
        ],
        "bodies": [
            {"name": "sphere[j][i]", "api": "ChBodyEasySphere", "collision": True, "radius": 0.14, "count": "4 rows * 5 spheres"},
            {"name": "support[j]", "api": "ChBodyEasyBox", "fixed": True, "count": 4, "visual": "gray row reference bar"},
        ],
        "initial_conditions": {
            "stationary_spheres": "x=i*SPACING, vx=0",
            "incoming_sphere": "x=4*SPACING + 0.55, vx=-1.55",
            "row_offsets": "z values separate the restitution cases",
        },
        "visualization": {"backend": "Irrlicht", "labels": ["e=1.00", "e=0.95", "e=0.80", "e=0.10"]},
        "validation": {"diagnostics": diagnostics, "same_model_for_visual_and_headless": True},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.00075, "short_validation_duration": 0.05, "impact_observation_duration": 0.45}

    records = []
    records.append(
        record(
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono contact API graph into a short natural request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the graph as a restitution comparison with four parallel rows of colliding spheres",
                "Translate ChContactMaterialNSC into user language as per-row bounce settings",
                "Keep the incoming yellow sphere and stationary blue spheres visible in every row",
                "Use contact_count and row-wise velocities as the headless validation signal",
                "Ask for a viewer that labels the four restitution cases",
            )
            + "\n\n"
            "Can you make a PyChrono Newton-cradle-style contact demo comparing several restitution values? I want four visible rows of spheres, a launched sphere in each row, labels for the bounce settings, and a no-vis report of contacts and row-wise velocities.",
            metadata,
        )
    )
    records.append(
        record(
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono contact API graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve four rows and five spheres per row",
                "Keep radius 0.14, spacing 2.05*radius, incoming offset 0.55, and incoming velocity -1.55",
                "Specify restitution values 1.00, 0.95, 0.80, and 0.10 with zero friction",
                "Use Bullet collision and PSOR iterations for the rigid contact solve",
                "Request contact_count plus leading and incoming sphere velocity diagnostics",
            )
            + "\n\n"
            "Please build a PyChrono contact demo with four Newton-cradle rows of five spheres each. Use radius 0.14 m, spacing 2.05*radius, zero gravity, zero friction, restitution values 1.00/0.95/0.80/0.10, and launch the fifth sphere in every row from x=4*spacing+0.55 with vx=-1.55 m/s. Label the rows and make `--no-vis` report contact count, leading-sphere velocity, incoming-sphere velocity, and x/vx ranges per row.",
            metadata,
        )
    )
    records.append(
        record(
            3,
            "nl2api",
            "weak",
            "I want to compare how different restitution values change a simple Newton-cradle contact setup. Can you outline the PyChrono API graph first?",
            think(
                "Use ChSystemNSC with zero gravity and collision enabled",
                "Create one contact material per row so only restitution changes",
                "Build five collision-enabled spheres per row and offset the incoming sphere",
                "Add fixed support bars and row labels for visual inspection",
                "Plan diagnostics around contact count and row-wise sphere velocities",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    records.append(
        record(
            4,
            "nl2api",
            "precise",
            "Give me the API graph for four PyChrono contact rows: five spheres per row, radius 0.14, spacing 2.05R, restitution 1.00/0.95/0.80/0.10, friction 0, incoming sphere vx=-1.55, Bullet collision, PSOR solver, and no-vis velocity diagnostics.",
            think(
                "Map each restitution value to its own ChContactMaterialNSC",
                "Use ChBodyEasySphere with collision enabled for every sphere",
                "Set the first four spheres stationary and the fifth sphere offset with negative x velocity",
                "Separate rows by z offsets so the viewer can compare them side by side",
                "Expose solver, collision, step size, and validation duration explicitly",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    for idx, strength, prompt, extra_step in [
        (
            5,
            "weak",
            "Write a runnable PyChrono contact demo that compares several Newton-cradle rows with different bounciness. I need labels, visible spheres, and a no-vis velocity report.",
            "Choose stable row spacing and solver settings for a compact restitution comparison",
        ),
        (
            6,
            "precise",
            "Write complete PyChrono code for four restitution rows with five contact spheres each: radius=0.14, spacing=2.05R, e=[1.00,0.95,0.80,0.10], friction=0, incoming vx=-1.55, dt=0.00075. Include visual labels and no-vis contact/velocity diagnostics.",
            "Keep all requested constants as top-level parameters and print per-row leading/incoming velocities",
        ),
    ]:
        records.append(
            record(
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Create ChSystemNSC with zero gravity, Bullet collision, and a PSOR iterative solver",
                    "For each row, create a ChContactMaterialNSC with row-specific restitution and zero friction",
                    "Add five ChBodyEasySphere bodies per row, with the fifth sphere offset and launched leftward",
                    "Add fixed support bars and Irrlicht row labels for visual comparison",
                    "Use --no-vis to step the same model and print contact_count plus row-wise velocities",
                    extra_step,
                )
                + f"\n\n```python\n{code}```\n\n"
                "The rows differ only in restitution, so the velocity report is tied directly to the contact-material setting.",
                metadata,
            )
        )
    records.append(
        record(
            7,
            "repair",
            "mixed",
            "A Newton-cradle restitution training example uses one global contact material for all rows, so every row behaves the same. How should I repair it?",
            think(
                "Keep the intended comparison as four independent rows of contact spheres",
                "Create one ChContactMaterialNSC per row and assign its restitution before making that row's spheres",
                "Keep friction at zero so restitution is the isolated variable",
                "Preserve the incoming sphere offset and velocity in every row",
                "Add no-vis diagnostics that print leading and incoming velocity per restitution value",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Do not reuse one global material for all rows; create a row-specific `ChContactMaterialNSC`.\n"
            "- Set `material.SetFriction(0.0)` and `material.SetRestitution(e)` before constructing that row's spheres.\n"
            "- Keep the fifth sphere in each row offset by 0.55 m and launched with `vx=-1.55`.\n"
            "- Label each row in the visual scene so the restitution cases are inspectable.\n"
            "- In `--no-vis`, print `contact_count`, leading sphere velocity, incoming sphere velocity, and velocity ranges per row.",
            metadata,
        )
    )

    write_jsonl(MANUAL_DIR / "newtons_cradle_restitution_records.jsonl", records)
    accepted = []
    for path in [
        MANUAL_DIR / "pytest_example_records.jsonl",
        MANUAL_DIR / "mass_point_force_records.jsonl",
        MANUAL_DIR / "spring_pendulum_records.jsonl",
        MANUAL_DIR / "newtons_cradle_restitution_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(records)} Newton cradle records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
