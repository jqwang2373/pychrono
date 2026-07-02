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


def bushing_records() -> list[dict]:
    code = (MANUAL_DIR / "bushing_load_curated.py").read_text(encoding="utf-8")
    title = "elastic bushing with hanging load"
    summary = "a fixed cube supports a cylinder through a 6-DOF ChLinkBushing, while a green weight is attached to the cylinder tip by a ChLinkDistance and pulls the bushing under gravity."
    constants = {
        "WEIGHT_MASS": 50.0,
        "TRANSLATIONAL_STIFFNESS": 50000.0,
        "TRANSLATIONAL_DAMPING": 1000.0,
        "ROTATIONAL_STIFFNESS": 3000.0,
        "ROTATIONAL_DAMPING": 20.0,
        "BUSHING_FRAME": [0, 0.5, 0],
        "STEP": 0.005,
    }
    diagnostics = ["cylinder_pos", "weight_y", "link_distance", "link_error", "max_link_error", "bushing_force", "max_deflection", "expected_static_y"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/link_bushing.py",
        "source_group": "mbs_misc",
        "domain": "bushing_flexible_joint",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkDistance", "ChLinkBushing", "ChMatrix66d", "ChVisualShapeLine", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05, 0.5, and 1.0 s no-vis runs passed; distance-link error remains small while bushing force/deflection respond to the hanging weight."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "cube", "api": "ChBodyEasyBox", "fixed": True, "visual": "black support cube"},
            {"name": "cylinder", "api": "ChBodyEasyCylinder", "fixed": False, "visual": "blue cylinder carried by bushing"},
            {"name": "weight", "api": "ChBodyEasyBox", "mass": 50.0, "initial_position": [0, -1, 0.5], "visual": "green hanging block"},
        ],
        "links": [
            {"name": "weight_to_cylinder", "api": "ChLinkDistance", "points": [[0, 0, 0], [0, 0, 0.5]], "visual": "green line updated from endpoints"},
            {"name": "six_dof_bushing", "api": "ChLinkBushing", "frame": [0, 0.5, 0], "translational_k": 50000.0, "translational_c": 1000.0, "rotational_k": 3000.0, "rotational_c": 20.0},
        ],
        "simulation": {"step": 0.005, "short_validation_duration": 0.05},
        "validation": {"equations": ["approx static y deflection = m*g/k_y", "link_error=current_distance-imposed_distance"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono bushing demo where a cylinder is flexibly mounted to a fixed cube and a small hanging block loads it through a distance link?"
    precise_prompt = "Write a PyChrono bushing-load demo with a fixed 0.5 m cube, a cylinder connected by ChLinkBushing at frame (0,0.5,0), diagonal 6x6 stiffness/damping matrices with translational k=50000 c=1000 and rotational k=3000 c=20, a 50 kg green block linked to the cylinder tip by ChLinkDistance, visible link line, dt=0.005, and no-vis bushing-force/link-error diagnostics."
    prefix = "pychrono_manual_gold_v2_000033"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono bushing-load graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a flexible joint under a hanging load",
            "Translate ChLinkBushing as a 6-DOF stiffness/damping connection between cube and cylinder",
            "Translate ChLinkDistance as the physical tether from weight to cylinder tip",
            "Mention the green line visual must update from link endpoints",
            "Ask for bushing force, cylinder deflection, and distance-link error diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono bushing-load graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve 50 kg hanging block, bushing frame (0,0.5,0), and gravity",
            "Fill ChMatrix66d diagonal entries for translational and rotational stiffness/damping",
            "Use ChLinkBushing for the flexible support and ChLinkDistance for the hanging tether",
            "Use expected_static_y=m*g/k_y as a scale check, not as an exact dynamic solution",
            "Request link_error, max_link_error, bushing_force, max_deflection, and weight_y",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono API graph for a cylinder mounted to a fixed support through a flexible bushing and loaded by a hanging weight. What should be in it?", think(
            "Use ChSystemNSC with gravity",
            "Create fixed support, dynamic cylinder, and dynamic hanging block bodies",
            "Connect weight to cylinder with ChLinkDistance",
            "Create ChMatrix66d stiffness/damping matrices and initialize ChLinkBushing",
            "Validate with distance-link error, bushing force, and cylinder deflection",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a ChLinkBushing load case: fixed cube, dynamic cylinder, 50 kg weight at (0,-1,0.5), ChLinkDistance to the cylinder tip, bushing frame (0,0.5,0), translational k/c 50000/1000, rotational k/c 3000/20, and no-vis force/deflection diagnostics.", think(
            "Map the support, cylinder, and weight to visible easy bodies",
            "Map the hanging tether to ChLinkDistance with an updating line visual",
            "Map the flexible connection to ChLinkBushing with diagonal ChMatrix66d factors",
            "Keep gravity active so the weight loads the bushing",
            "Expose link distance error, reaction force, cylinder position, weight y, and static deflection scale",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity",
            "Create a fixed cube, dynamic cylinder, and 50 kg hanging block with visible shapes",
            "Connect the block to the cylinder tip with ChLinkDistance and update a line visual from endpoints",
            "Create diagonal ChMatrix66d stiffness and damping matrices",
            "Initialize ChLinkBushing between cube and cylinder at frame (0,0.5,0)",
            "Use m*g/k_y as a rough expected static deflection scale",
            "Print cylinder position, weight_y, link distance/error, bushing force, and max deflection in --no-vis",
            "Keep exact bushing constants and time step" if strength == "precise" else "Choose readable defaults that preserve the bushing-load mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe important checks are the `ChLinkDistance` error and the bushing reaction/deflection under the hanging weight.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A bushing example has a cube, cylinder, and hanging block, but the block is only visually connected and the bushing stiffness matrix is never filled. How should I repair it?", think(
        "Keep the intended loaded bushing mechanism",
        "Use ChLinkDistance for the physical tether from weight to cylinder",
        "Fill all diagonal ChMatrix66d translational and rotational stiffness/damping entries",
        "Initialize ChLinkBushing at the support frame",
        "Validate with link_error, bushing_force, and cylinder deflection",
    ) + "\n\nTargeted repair:\n- Replace the decorative tether with a real `ChLinkDistance` between the weight and cylinder tip.\n- Fill the `ChMatrix66d` diagonal entries before `ChLinkBushing.Initialize()`.\n- Use translational entries for rows 0-2 and rotational entries for rows 3-5.\n- Update the line visual from `GetEndPoint1Abs()` and `GetEndPoint2Abs()`.\n- Add `--no-vis` diagnostics for link distance error, bushing force, cylinder position, and maximum deflection.", metadata))
    return records


def friction_records() -> list[dict]:
    code = (MANUAL_DIR / "friction_rows_curated.py").read_text(encoding="utf-8")
    title = "rolling and spinning friction comparison rows"
    summary = "two rows of contact spheres share a floor: blue spheres roll with increasing rolling friction, while yellow spheres spin in place with increasing spinning friction."
    constants = {"RADIUS": 0.5, "COUNT": 10, "FRICTION": 0.4, "ROLLING_FRICTION_RANGE": "0..0.045", "SPINNING_FRICTION_RANGE": "0..0.018", "INITIAL_ANGSPEED": 10.0, "INITIAL_LINSPEED": 5.0, "STEP": 0.005}
    diagnostics = ["rolling_count", "spinning_count", "rolling_vx_first_last", "rolling_wz_first_last", "spinning_wy_first_last", "rolling_x_range", "avg_speed_drops", "friction_ranges"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/friction.py",
        "source_group": "mbs_misc",
        "domain": "rolling_spinning_friction",
        "api_tags": ["ChSystemNSC", "ChCollisionSystem", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChSolver", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05, 0.5, and 1.0 s no-vis runs passed; high rolling/spinning friction cases lose more speed than low-friction cases."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "collision_system": "BULLET", "solver": "APGD"},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "gray floor"},
            {"name": "rolling_sphere[i]", "api": "ChBodyEasySphere", "count": 10, "radius": 0.5, "initial_vx": 5.0, "initial_wz": -10.0, "rolling_friction": "i/10*0.05", "visual": "blue row"},
            {"name": "spinning_sphere[i]", "api": "ChBodyEasySphere", "count": 10, "radius": 0.5, "initial_wy": 20.0, "spinning_friction": "i/10*0.02", "visual": "yellow row"},
        ],
        "materials": {"api": "ChContactMaterialNSC", "base_friction": 0.4, "floor_rolling_friction": 1.0, "floor_spinning_friction": 1.0},
        "simulation": {"step": 0.005, "short_validation_duration": 0.05},
        "validation": {"equations": ["rolling row: v_x and omega_z decay with rolling friction", "spinning row: omega_y decays with spinning friction"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono friction comparison with one row of rolling spheres and another row of spinning spheres, so I can see how rolling and spinning friction change the speeds?"
    precise_prompt = "Write a PyChrono rolling/spinning friction demo with Bullet NSC contact, a fixed floor, 10 blue rolling spheres of radius 0.5 with base friction 0.4 and rolling friction i/10*0.05, 10 yellow spinning spheres with spinning friction i/10*0.02, initial rolling vx=5 and wz=-10, initial spinning wy=20, APGD solver, dt=0.005, and no-vis speed-drop diagnostics."
    prefix = "pychrono_manual_gold_v2_000034"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono friction-row graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as two contact-material comparison rows",
            "Translate rolling friction as the blue row's translational and angular speed decay",
            "Translate spinning friction as the yellow row's vertical spin decay",
            "Mention Bullet/APGD contact settings as implementation details",
            "Ask for first/last speed and average speed-drop diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono friction-row graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve 10 rolling and 10 spinning spheres, radius 0.5, base friction 0.4, and dt=0.005",
            "Set rolling friction as i/10*0.05 and spinning friction as i/10*0.02",
            "Initialize rolling spheres with vx=5 and wz=-10",
            "Initialize spinning spheres with wy=20",
            "Request rolling_vx, rolling_wz, spinning_wy, rolling_x_range, and avg_speed_drops",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for comparing rolling friction and spinning friction on contact spheres. What should it include?", think(
            "Use ChSystemNSC with Bullet collision and gravity",
            "Create a fixed collision floor",
            "Create a rolling row with ChContactMaterialNSC rolling friction values",
            "Create a spinning row with ChContactMaterialNSC spinning friction values",
            "Validate by comparing first and last speeds in each row",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for 10 rolling spheres and 10 spinning spheres on a floor: R=0.5, base friction 0.4, rolling friction 0..0.045, spinning friction 0..0.018, initial vx/wz and wy speeds, Bullet/APGD, and no-vis speed-drop diagnostics.", think(
            "Map the floor and both sphere rows to collision-enabled easy bodies",
            "Use separate ChContactMaterialNSC instances so each sphere can have a different coefficient",
            "Set the floor's rolling and spinning friction high enough that the sphere coefficient is the limiting pair value",
            "Use APGD solver for NSC contact",
            "Expose row counts, first/last speeds, x range, average speed drops, and coefficient ranges",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with Bullet collision and gravity",
            "Create a fixed collision floor with high rolling/spinning friction limits",
            "Create 10 blue rolling spheres with increasing rolling friction and initial vx/wz",
            "Create 10 yellow spinning spheres with increasing spinning friction and initial wy",
            "Use ChContactMaterialNSC per sphere to keep coefficients distinct",
            "Run the same system in viewer and --no-vis",
            "Print first/last rolling speeds, first/last spin speeds, x range, and average speed drops",
            "Keep exact coefficient formulas and time step" if strength == "precise" else "Choose readable defaults that preserve the friction comparison",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe useful signal is the contrast between low- and high-friction spheres in each row, not a single aggregate contact count.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A friction comparison demo creates many spheres, but all of them share the same material, so rolling and spinning friction do not vary by row. How should I repair it?", think(
        "Keep the intended two-row friction comparison",
        "Give each rolling sphere its own ChContactMaterialNSC with a distinct rolling friction",
        "Give each spinning sphere its own ChContactMaterialNSC with a distinct spinning friction",
        "Set initial rolling and spinning velocities separately",
        "Validate with first/last speed and average speed-drop diagnostics",
    ) + "\n\nTargeted repair:\n- Do not reuse one material for every sphere if the point is coefficient variation.\n- For the blue row, call `SetRollingFriction((i/10)*0.05)` on each sphere's material.\n- For the yellow row, call `SetSpinningFriction((i/10)*0.02)` on each sphere's material.\n- Keep collision enabled on the floor and spheres.\n- Add `--no-vis` diagnostics for rolling `vx/wz`, spinning `wy`, row counts, and average speed drops.", metadata))
    return records


def main() -> int:
    groups = [
        ("bushing_load_records.jsonl", bushing_records()),
        ("friction_rows_records.jsonl", friction_records()),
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
