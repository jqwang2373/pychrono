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


def tmd_records() -> list[dict]:
    code = (MANUAL_DIR / "tuned_mass_damper_curated.py").read_text(encoding="utf-8")
    title = "tuned mass damper tower comparison"
    summary = "two initially displaced tower blocks are connected to fixed anchors; the second tower carries a small yellow absorber mass connected by a tuned spring-damper."
    constants = {"REST_TO_ANCHOR": 0.9, "INITIAL_OFFSET": 0.65, "TOWER_MASS": 20.0, "ABSORBER_MASS": 2.0, "TOWER_K": 85.0, "TOWER_C": 0.9, "TMD_K": 8.5, "TMD_C": 1.6, "STEP": 0.001}
    diagnostics = ["plain_x", "tmd_tower_x", "absorber_x", "peak", "anchor_forces", "tmd_force"]
    metadata = {
        "source_file": "pychrono_demos/meaningful/tuned_mass_damper.py",
        "source_group": "meaningful_demos",
        "domain": "vibration_control",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis passed; 0.5 s no-vis prints tower, absorber, anchor force, and tuned damper force states"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "plain_anchor", "api": "ChBodyEasyBox", "fixed": True, "position": [-0.9, 1.0, -1.35]},
            {"name": "tmd_anchor", "api": "ChBodyEasyBox", "fixed": True, "position": [-0.9, 1.0, 1.35]},
            {"name": "plain_tower", "api": "ChBodyEasyBox", "mass": 20.0, "initial_x": 0.65, "visual": "red tower"},
            {"name": "tmd_tower", "api": "ChBodyEasyBox", "mass": 20.0, "initial_x": 0.65, "visual": "blue tower"},
            {"name": "absorber", "api": "ChBodyEasyBox", "mass": 2.0, "initial_x": 0.65, "visual": "yellow top mass"},
        ],
        "links": [
            {"name": "plain_anchor_spring", "api": "ChLinkTSDA", "rest_length": 0.9, "stiffness": 85.0, "damping": 0.9, "visual": "red coil"},
            {"name": "tmd_anchor_spring", "api": "ChLinkTSDA", "rest_length": 0.9, "stiffness": 85.0, "damping": 0.9, "visual": "blue coil"},
            {"name": "absorber_tuned_spring", "api": "ChLinkTSDA", "rest_length": 0.40, "stiffness": 8.5, "damping": 1.6, "visual": "yellow coil"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["F=-k*(length-L0)-c*v", "absorber should move relative to the tower"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a PyChrono tuned-mass-damper demo with two towers, where one tower has a small yellow absorber mass on top?"
    precise_prompt = "Write a PyChrono tuned mass damper comparison with two 20 kg towers initially displaced by x=0.65, anchor springs k=85 c=0.9 L0=0.9, a 2 kg absorber on the second tower with k=8.5 c=1.6 L0=0.40, coil visuals, dt=0.001, and no-vis tower/absorber/force diagnostics."
    prefix = "pychrono_manual_gold_v2_000023"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono tuned-mass-damper graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a side-by-side vibration-control comparison",
            "Translate the yellow absorber as a tuned mass attached to the blue tower",
            "Keep all three TSDA links visible as coil springs",
            "Mention initial displacement because both towers are released from the same offset",
            "Ask for no-vis tower, absorber, peak, and force diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono tuned-mass-damper graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve tower mass 20, absorber mass 2, initial offset 0.65, and dt=0.001",
            "Specify anchor spring k=85, c=0.9, L0=0.9 for both towers",
            "Specify tuned absorber spring k=8.5, c=1.6, L0=0.40",
            "Require red, blue, and yellow visual bodies plus coil springs",
            "Request anchor spring forces and tuned damper force in --no-vis",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want an API graph for a PyChrono tuned mass damper: compare a plain tower with a tower that has a small absorber mass. What objects and links should be in it?", think(
            "Use a zero-gravity ChSystemNSC for horizontal vibration",
            "Create two fixed anchors, two tower bodies, and one absorber body",
            "Connect both towers to anchors with ChLinkTSDA springs",
            "Connect absorber to the TMD tower with a softer ChLinkTSDA",
            "Validate by tracking tower positions, absorber position, peaks, and spring forces",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for two 20 kg towers with initial x=0.65, anchor TSDA k=85 c=0.9 L0=0.9, a 2 kg absorber on one tower with TSDA k=8.5 c=1.6 L0=0.40, and no-vis force/peak diagnostics.", think(
            "Map anchors, towers, absorber, and floor to visible bodies",
            "Use ChLinkTSDA for both tower-anchor springs",
            "Use a third ChLinkTSDA for the absorber-to-tower tuned connection",
            "Keep all physical spring links visible as ChVisualShapeSpring coils",
            "Expose plain_x, tmd_tower_x, absorber_x, peak, anchor_forces, and tmd_force",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with fixed anchors and visible tower bodies",
            "Release both towers from the same initial x offset",
            "Attach both towers to fixed anchors using ChLinkTSDA with k=85 and c=0.9",
            "Add the absorber body on the TMD tower and connect it with a softer tuned ChLinkTSDA",
            "Render all three spring-dampers as coil springs",
            "Print tower positions, absorber position, peaks, anchor forces, and tmd_force in --no-vis",
            "Use a shared build_system() for viewer and headless checks",
            "Keep the precise mass and stiffness constants explicit" if strength == "precise" else "Use readable defaults that preserve the damper comparison",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe diagnostic focus is the relative motion and force path introduced by the yellow absorber mass.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A tuned-mass-damper example only adds a yellow box visually on top of the tower, with no spring-damper connection or absorber force diagnostic. How should I repair it?", think(
        "Keep the intended plain-tower versus TMD-tower comparison",
        "Make the yellow absorber a real dynamic body with mass",
        "Connect absorber to the tower with ChLinkTSDA using the tuned k/c values",
        "Render the absorber link as a coil spring",
        "Validate with absorber_x and tuned damper force",
    ) + "\n\nTargeted repair:\n- Create the absorber as a dynamic `ChBodyEasyBox` with `mass=2.0`, not a visual-only shape.\n- Connect it to the tower using `ChLinkTSDA` with `rest_length=0.40`, `k=8.5`, and `c=1.6`.\n- Keep the two tower-anchor springs at `k=85`, `c=0.9`, `L0=0.9`.\n- Attach `ChVisualShapeSpring` to all three physical TSDA links.\n- In `--no-vis`, print tower positions, absorber position, anchor spring forces, and `tmd_force`.", metadata))
    return records


def momentum_records() -> list[dict]:
    code = (MANUAL_DIR / "momentum_transfer_curated.py").read_text(encoding="utf-8")
    title = "nearly elastic momentum transfer row"
    summary = "one incoming sphere strikes a row of six target spheres with restitution 0.92 and zero friction, transferring most velocity to the last sphere."
    constants = {"RADIUS": 0.35, "SPACING": "2.02*RADIUS", "INCOMING_X": -2.4, "INCOMING_VX": 4.0, "RESTITUTION": 0.92, "FRICTION": 0.0, "TARGET_COUNT": 6, "STEP": 0.0008}
    diagnostics = ["sphere_count", "contact_count", "vx", "x_range", "incoming_vx", "last_vx", "momentum_delta"]
    metadata = {
        "source_file": "pychrono_demos/meaningful/momentum_transfer.py",
        "source_group": "meaningful_demos",
        "domain": "contact",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChCollisionSystem", "ChSolver", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis passed; 1.2 s no-vis shows last_vx about 3.13 and momentum_delta near zero"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "collision_system": "BULLET", "solver": "PSOR"},
        "mechanism": {"title": title, "summary": summary},
        "material": {"api": "ChContactMaterialNSC", "friction": 0.0, "restitution": 0.92},
        "bodies": [
            {"name": "incoming", "api": "ChBodyEasySphere", "radius": 0.35, "initial_x": -2.4, "initial_vx": 4.0, "visual": "yellow sphere", "collision": True},
            {"name": "target[i]", "api": "ChBodyEasySphere", "count": 6, "spacing": "2.02*RADIUS", "initial_vx": 0.0, "visual": "blue row, green last sphere", "collision": True},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray reference rail"},
        ],
        "simulation": {"step": 0.0008, "short_validation_duration": 0.05, "impact_observation_duration": 1.2},
        "validation": {"equations": ["momentum_delta=sum(vx)-initial_sum(vx)", "last_vx should increase after contact wave"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono contact demo where one moving sphere transfers momentum through a row of nearly elastic spheres?"
    precise_prompt = "Write a PyChrono momentum-transfer contact demo with radius 0.35, spacing 2.02R, one incoming sphere at x=-2.4 with vx=4.0, six target spheres at rest, restitution=0.92, friction=0, Bullet/PSOR contact, dt=0.0008, and no-vis velocity/momentum diagnostics."
    prefix = "pychrono_manual_gold_v2_000024"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono momentum-transfer graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a contact-driven momentum transfer row",
            "Translate restitution 0.92 and zero friction into nearly elastic collision language",
            "Mention the incoming yellow sphere, target row, and last green sphere",
            "Keep Bullet/PSOR contact settings as implementation details when useful",
            "Ask for no-vis velocity and momentum_delta diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono momentum-transfer graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve radius 0.35, spacing 2.02R, incoming x=-2.4, incoming vx=4.0, restitution 0.92, and step 0.0008",
            "Specify six target spheres initially at rest",
            "Require collision-enabled spheres with zero friction",
            "Mention the gray rail as a visual reference only",
            "Request contact_count, all vx values, last_vx, and momentum_delta",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono object graph for a nearly elastic row of contact spheres where one incoming ball transfers motion to the far end. What should it include?", think(
            "Use ChSystemNSC with gravity disabled and Bullet collision",
            "Create one incoming ChBodyEasySphere and six target ChBodyEasySphere bodies",
            "Use one ChContactMaterialNSC with restitution 0.92 and friction 0",
            "Add a fixed visual rail that does not participate in contact",
            "Validate with contact_count, velocity list, last_vx, and momentum_delta",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for a seven-sphere momentum transfer row: R=0.35, spacing=2.02R, incoming sphere x=-2.4 vx=4.0, six targets at rest, e=0.92, friction=0, Bullet/PSOR, and no-vis momentum diagnostics.", think(
            "Map the incoming and target spheres to collision-enabled ChBodyEasySphere bodies",
            "Use a shared ChContactMaterialNSC with restitution 0.92",
            "Set the first body velocity to +4.0 and targets to zero",
            "Keep solver and collision settings explicit",
            "Expose vx list, x_range, incoming_vx, last_vx, contact_count, and momentum_delta",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with zero gravity, Bullet collision, and PSOR solver",
            "Create a zero-friction ChContactMaterialNSC with restitution 0.92",
            "Create one incoming sphere at x=-2.4 with vx=4.0",
            "Create six target spheres spaced by 2.02*RADIUS at rest",
            "Add a fixed gray rail only as a visual reference",
            "In --no-vis, print all x velocities, last_vx, contact_count, x_range, and momentum_delta",
            "Use the same contact model in viewer and headless runs",
            "Keep exact requested contact constants" if strength == "precise" else "Use readable defaults that preserve the near-elastic transfer mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe long no-vis check should show most of the incoming velocity appearing on the last sphere.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A momentum-transfer demo looks fine visually, but the spheres do not collide because collision is disabled and the last sphere never moves. How should I repair it?", think(
        "Keep the intended nearly elastic contact row",
        "Make every sphere collision-enabled with a shared contact material",
        "Set restitution high and friction to zero",
        "Initialize only the incoming sphere with positive x velocity",
        "Validate by checking last_vx and momentum_delta",
    ) + "\n\nTargeted repair:\n- Construct every sphere with collision enabled and a `ChContactMaterialNSC`.\n- Set `material.SetRestitution(0.92)` and `material.SetFriction(0.0)`.\n- Use Bullet collision and a PSOR solver with enough iterations.\n- Keep only the incoming sphere initialized with `vx=4.0`; all targets start at rest.\n- In `--no-vis`, print the velocity list, `last_vx`, `contact_count`, and `momentum_delta`.", metadata))
    return records


def main() -> int:
    groups = [
        ("tuned_mass_damper_records.jsonl", tmd_records()),
        ("momentum_transfer_records.jsonl", momentum_records()),
    ]
    new_records = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)

    existing = []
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
