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


def gear_records() -> list[dict]:
    code = (MANUAL_DIR / "gear_pulley_curated.py").read_text(encoding="utf-8")
    title = "constraint-based epicyclic and bevel gear train"
    summary = "a motorized gear drives a planet gear on a rotating carrier, the planet gear meshes with a fixed internal ring, and the motor gear also drives a side bevel gear through ChLinkLockGear constraints instead of tooth collision."
    constants = {"RAD_A": 2.0, "RAD_B": 4.0, "RAD_C": 10.0, "RAD_D": 5.0, "MOTOR_SPEED": 6.0, "STEP": 0.001}
    diagnostics = ["motor_angle", "omega_a", "omega_carrier", "omega_b", "omega_d", "bevel_error", "constraint_norms", "ratios"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/gears.py",
        "source_group": "mbs_misc",
        "domain": "gear_constraints",
        "api_tags": [
            "ChSystemNSC",
            "ChBodyEasyBox",
            "ChBodyEasyCylinder",
            "ChLinkMotorRotationSpeed",
            "ChLinkLockRevolute",
            "ChLinkLockGear",
            "ChVisualShapeCylinder",
            "ChVisualSystemIrrlicht",
        ],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 and 0.5 s no-vis runs passed; gear AB, BC, and AD constraint norms remain small and the bevel gear speed converges to the motor speed.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "timestepper": "EULER_IMPLICIT_PROJECTED"},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "truss", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray support frame"},
            {"name": "carrier", "api": "ChBodyEasyBox", "fixed": False, "visual": "blue epicyclic carrier bar"},
            {"name": "gear_a", "api": "ChBodyEasyCylinder", "radius": 2.0, "axis": "local Y rotated to global Z", "visual": "red motor gear plus shaft"},
            {"name": "gear_b", "api": "ChBodyEasyCylinder", "radius": 4.0, "axis": "parallel to gear A", "visual": "blue planet gear"},
            {"name": "gear_d", "api": "ChBodyEasyCylinder", "radius": 5.0, "axis": "horizontal bevel shaft", "visual": "yellow side bevel gear"},
        ],
        "links": [
            {"name": "carrier_revolute", "api": "ChLinkLockRevolute", "between": ["truss", "carrier"], "axis": "Z"},
            {"name": "gear_a_motor", "api": "ChLinkMotorRotationSpeed", "between": ["gear_a", "truss"], "speed": 6.0},
            {"name": "gear_b_revolute", "api": "ChLinkLockRevolute", "between": ["gear_b", "carrier"], "axis": "Z"},
            {"name": "gear_ab", "api": "ChLinkLockGear", "between": ["gear_a", "gear_b"], "ratio": "RAD_A/RAD_B", "enforce_phase": True},
            {"name": "gear_bc", "api": "ChLinkLockGear", "between": ["gear_b", "truss"], "ratio": "RAD_B/RAD_C", "epicyclic": True},
            {"name": "gear_ad", "api": "ChLinkLockGear", "between": ["gear_a", "gear_d"], "ratio": 1.0, "style": "bevel"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["external gear ratio tau=RAD_A/RAD_B", "internal ring ratio tau=RAD_B/RAD_C", "bevel_error=omega_d-omega_a"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono demo where a motorized gear drives an epicyclic gear train and a side bevel gear without using tooth collision?"
    precise_prompt = "Write a PyChrono gear-constraint demo with zero gravity, a fixed truss, a rotating carrier, gear A radius 2 driven at 6 rad/s, gear B radius 4 on the carrier, a fixed internal ring represented by the truss with radius 10, a bevel gear D radius 5, ChLinkLockGear ratios A/B=0.5, B/C=0.4 with epicyclic enabled, A/D=1.0, dt=0.001, visible cylinders, and no-vis constraint-norm diagnostics."
    prefix = "pychrono_manual_gold_v2_000035"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono gear-constraint graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a gear-constraint mechanism, not a tooth-contact model",
            "Translate ChLinkMotorRotationSpeed as the driven gear A shaft",
            "Translate ChLinkLockGear AB as the external gear pair with tau=RAD_A/RAD_B",
            "Translate ChLinkLockGear BC with epicyclic=True as the fixed internal ring relation",
            "Translate ChLinkLockGear AD as the side bevel gear relation",
            "Ask for angular speeds, gear ratios, and constraint residual diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono gear-constraint graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve zero gravity, radii 2, 4, 10, and 5, motor speed 6, and dt=0.001",
            "Use revolute supports to define each shaft before adding gear constraints",
            "Set shaft frames so the link Z axes match the visible cylinder axes",
            "Use SetTransmissionRatio(0.5), SetTransmissionRatio(0.4), and SetEpicyclic(True) for the ring",
            "Validate AB, BC, and AD constraint norms plus bevel_error=omega_d-omega_a",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want the PyChrono object graph for a visible gear train that uses gear constraints instead of physical gear teeth. What should I build?", think(
            "Use ChSystemNSC with zero gravity for a clean kinematic constraint demo",
            "Create fixed truss, rotating carrier, motor gear, planet gear, and bevel gear bodies",
            "Support carrier, planet gear, and bevel gear with ChLinkLockRevolute links",
            "Drive gear A with ChLinkMotorRotationSpeed",
            "Use ChLinkLockGear for external, epicyclic internal, and bevel relations",
            "Expose angular speeds and constraint residuals for no-vis validation",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a gear constraint demo: A radius 2 at 6 rad/s, B radius 4 on a carrier, internal ring C radius 10 fixed to ground, side bevel gear D radius 5, revolute shaft supports, ratios 0.5, 0.4, 1.0, and diagnostics for angular speeds and constraint norms.", think(
            "Map the truss and visible gear cylinders to easy bodies",
            "Map the carrier and shaft supports to revolute joints with correct axes",
            "Map A/B to an external ChLinkLockGear with enforced phase",
            "Map B/C to an epicyclic ChLinkLockGear against the fixed truss",
            "Map A/D to a 1:1 ChLinkLockGear for the bevel shaft",
            "Report omega_a, omega_carrier, omega_b, omega_d, bevel_error, and gear constraint norms",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with zero gravity and an implicit projected timestepper",
            "Create visible truss, carrier bar, and cylinder gears with shaft visuals where useful",
            "Add revolute shaft supports before applying gear constraints",
            "Drive gear A with ChLinkMotorRotationSpeed at 6 rad/s",
            "Initialize ChLinkLockGear AB, BC, and AD with shaft frames aligned to the cylinder axes",
            "Use tau=RAD_A/RAD_B for AB, tau=RAD_B/RAD_C with epicyclic=True for BC, and tau=1 for AD",
            "Print motor angle, angular speeds, bevel_error, ratios, and constraint norms in --no-vis",
            "Keep exact radii, ratios, motor speed, and dt" if strength == "precise" else "Choose readable defaults that preserve the gear-constraint mechanism",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis demo validates the constraints directly; the gears are visible cylinders and the transmission is imposed by `ChLinkLockGear`, not by tooth contact.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "I have a PyChrono gear demo with nice cylinders, but they only spin independently or rely on collision teeth. How should I repair it so the transmission is actually constrained?", think(
        "Keep the visible gear bodies but stop relying on tooth collision for the ratio",
        "Give each shaft a revolute or motor support so the axis is well defined",
        "Use ChLinkLockGear for each gear relation",
        "Set the local shaft frames so the link Z axes coincide with the gear axes",
        "Use SetTransmissionRatio(rad1/rad2) and SetEpicyclic(True) for an internal ring",
        "Validate with angular speeds, bevel_error, and constraint norms",
    ) + "\n\nTargeted repair:\n- Add a real `ChLinkMotorRotationSpeed` for the driven shaft.\n- Add `ChLinkLockRevolute` supports before each gear constraint.\n- Replace visual-only or tooth-contact coupling with `ChLinkLockGear`.\n- For external gears, set `SetTransmissionRatio(radA / radB)` and align both shaft frames.\n- For the internal ring, initialize the link against the fixed truss and call `SetEpicyclic(True)`.\n- Add a `--no-vis` path that prints angular speeds and constraint residuals.", metadata))
    return records


def collision_records() -> list[dict]:
    code = (MANUAL_DIR / "collision_nsc_mixer_curated.py").read_text(encoding="utf-8")
    title = "deterministic NSC collision mixer"
    summary = "a Bullet NSC container with floor and walls holds deterministic falling spheres, boxes, and cylinders while a speed motor rotates a collision-enabled mixer paddle."
    constants = {"ITEM_COUNT": 9, "MIXER_SPEED": "pi/4", "SOLVER": "PSOR", "SOLVER_ITERATIONS": 20, "GRAVITY": [0, -9.81, 0], "STEP": 0.01}
    diagnostics = ["item_count", "contact_count", "max_contacts", "mixer_angle", "mixer_speed", "mixer_contact_force", "min_item_y", "avg_item_speed", "solver_iterations"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/collisionNSC.py",
        "source_group": "mbs_misc",
        "domain": "nsc_collision_mixer",
        "api_tags": [
            "ChSystemNSC",
            "ChCollisionSystem",
            "ChSolver",
            "ChContactMaterialNSC",
            "ChBodyEasyBox",
            "ChBodyEasySphere",
            "ChBodyEasyCylinder",
            "ChLinkMotorRotationSpeed",
            "ChVisualSystemIrrlicht",
        ],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 and 1.0 s no-vis runs passed; gravity moves the deterministic items and max_contacts confirms NSC collision activity.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0], "collision_system": "BULLET", "solver": "PSOR", "solver_iterations": 20},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor_and_walls", "api": "ChBodyEasyBox", "fixed": True, "collision": True, "visual": "gray container"},
            {"name": "mixer", "api": "ChBodyEasyBox", "fixed": False, "collision": True, "visual": "orange rotating paddle"},
            {"name": "falling_sphere[i]", "api": "ChBodyEasySphere", "count": 3, "collision": True, "visual": "blue spheres"},
            {"name": "falling_box[i]", "api": "ChBodyEasyBox", "count": 3, "collision": True, "visual": "purple boxes"},
            {"name": "falling_cylinder[i]", "api": "ChBodyEasyCylinder", "count": 3, "collision": True, "visual": "orange cylinders"},
        ],
        "links": [{"name": "mixer_motor", "api": "ChLinkMotorRotationSpeed", "between": ["mixer", "floor"], "speed": "pi/4"}],
        "materials": {"api": "ChContactMaterialNSC", "floor_friction": 0.5, "mixer_friction": 0.4, "item_friction": ["sphere 0.2", "box 0.45", "cylinder 0.35"]},
        "simulation": {"step": 0.01, "short_validation_duration": 0.05},
        "validation": {"equations": ["mixer angle = omega*t", "max_contacts = max(system.GetNumContacts())"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a small PyChrono collision mixer demo with a rotating paddle and a few falling shapes in a box?"
    precise_prompt = "Write a deterministic PyChrono NSC collision mixer with Bullet collision, gravity (0,-9.81,0), PSOR solver with 20 iterations, a fixed floor and four walls, a collision-enabled mixer paddle driven at pi/4 rad/s, 3 spheres, 3 boxes, and 3 cylinders at deterministic positions, visible materials, dt=0.01, and no-vis diagnostics for contacts, mixer angle/speed, item height, and average item speed."
    prefix = "pychrono_manual_gold_v2_000036"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono NSC collision graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a deterministic collision mixer, not a random particle source",
            "Translate ChSystemNSC plus Bullet as the contact model",
            "Translate the fixed floor and walls as the collision container",
            "Translate the mixer motor as a constant-speed rotating paddle",
            "Mention spheres, boxes, and cylinders with collision enabled",
            "Ask for contact count, maximum contact count, item height, and mixer-speed diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono NSC collision graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve gravity, Bullet collision, PSOR with 20 iterations, and dt=0.01",
            "Create the fixed container from collision-enabled boxes",
            "Drive the mixer paddle with ChLinkMotorRotationSpeed at pi/4 rad/s",
            "Create 3 spheres, 3 boxes, and 3 cylinders with deterministic initial positions",
            "Validate with GetNumContacts, max_contacts, mixer angle/speed, min_item_y, and avg_item_speed",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a compact collision mixer: a box, a rotating paddle, and a few falling solids. What should it include?", think(
            "Use ChSystemNSC with gravity and Bullet collision",
            "Create collision-enabled floor and walls as fixed boxes",
            "Create the mixer as a dynamic collision box driven by a speed motor",
            "Create deterministic sphere, box, and cylinder items with contact materials",
            "Validate contacts, mixer speed, item height, and average speed in no-vis mode",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for an NSC mixer: Bullet collision, gravity, PSOR 20 iterations, fixed floor/walls, a pi/4 rad/s motorized paddle, 9 deterministic falling items split across spheres/boxes/cylinders, and no-vis contact diagnostics.", think(
            "Map the container to fixed ChBodyEasyBox bodies with collision enabled",
            "Map the mixer paddle to a dynamic ChBodyEasyBox with ChLinkMotorRotationSpeed",
            "Map each item type to an easy collision body and a material with suitable friction",
            "Use deterministic starting positions so validation is repeatable",
            "Expose item count, current/max contacts, mixer state, min item height, and average item speed",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity, Bullet collision, and PSOR solver iterations",
            "Create fixed floor and wall boxes with collision enabled",
            "Create a dynamic mixer paddle and drive it with ChLinkMotorRotationSpeed at pi/4 rad/s",
            "Add deterministic falling spheres, boxes, and cylinders with distinct contact materials",
            "Render the container, paddle, and every falling item with visible colors",
            "Track max_contacts while stepping because final contact_count can drop back to zero",
            "Print item count, contact metrics, mixer state, min item height, average speed, and solver iterations in --no-vis",
            "Keep exact item count, motor speed, solver setting, gravity, and dt" if strength == "precise" else "Choose readable defaults that preserve the collision mixer",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis check reports both instantaneous contacts and `max_contacts`; the latter is the better signal for a short falling-body validation run.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "My PyChrono collision mixer shows shapes and a paddle, but the items never fall or register contacts in headless runs. What should I fix?", think(
        "Keep the intended container, paddle, and falling shapes",
        "Set gravity explicitly for the NSC system",
        "Enable Bullet collision and collision shapes on floor, walls, mixer, and items",
        "Drive the paddle with ChLinkMotorRotationSpeed instead of only rotating its visual transform",
        "Use deterministic item positions for repeatable validation",
        "Validate with max_contacts, item height, mixer speed, and average item speed",
    ) + "\n\nTargeted repair:\n- Call `system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))`.\n- Call `system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)`.\n- Construct the floor, walls, mixer, and falling items with collision enabled.\n- Use `ChLinkMotorRotationSpeed` to rotate the mixer at `pi/4` rad/s.\n- Track `max_contacts` during the loop, not only final `GetNumContacts()`.\n- Print `min_item_y` and `avg_item_speed` so a no-vis run proves the items are moving.", metadata))
    return records


def main() -> int:
    groups = [
        ("gear_pulley_records.jsonl", gear_records()),
        ("collision_nsc_mixer_records.jsonl", collision_records()),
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
