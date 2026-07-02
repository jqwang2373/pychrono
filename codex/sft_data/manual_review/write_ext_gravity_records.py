#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
ACCEPTED = MANUAL_DIR / "batch_001_accepted_partial.jsonl"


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


def coordinate_ext_records() -> list[dict]:
    code = (MANUAL_DIR / "coordinate_spring_damper_ext_curated.py").read_text(encoding="utf-8")
    title = "coordinate spring-friction-limit extension"
    summary = (
        "three x-guided slider masses demonstrate regularized friction, bristle friction, and symmetric limit stops, with zero-stiffness TSDA coil visuals plus a two-gear speed-ratio check."
    )
    constants = {
        "MASS": 0.5,
        "STIFFNESS": 100.0,
        "DAMPING": "2*0.10*sqrt(STIFFNESS/MASS)",
        "INITIAL_VELOCITY": 10.0,
        "FRICTION_DYNAMIC": "0.3*MASS*GRAVITY",
        "LIMIT": 0.95,
        "LIMIT_STIFFNESS": 800.0,
        "LIMIT_DAMPING": 80.0,
        "GEAR_RATIO": -1.0 / 3.0,
        "STEP": 0.0005,
    }
    diagnostics = ["row_count", "x", "v", "fx", "bristle", "gear_w", "ratio_error"]
    metadata = {
        "source_file": "pychrono_demos/ports/coordinate_spring_friction_limit_gears.py",
        "source_group": "codex_manual_review",
        "domain": "coordinate_spring_friction",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChLoadContainer", "ChLoadBodyForce", "ChLinkMotorRotationSpeed", "ChFunctionConst", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis run printed three row states, explicit force loads, bristle state, gear speeds, and ratio_error near zero",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "rows": [
            {"name": "regularized friction mass", "body": "ChBodyEasyBox", "guide": "ChLinkLockPrismatic x", "force": "fx=-k*x-c*v+regularized_friction(v)", "visual_spring": "ChLinkTSDA coil, coefficients zero"},
            {"name": "bristle friction mass", "body": "ChBodyEasyBox", "guide": "ChLinkLockPrismatic x", "force": "fx=-k*x-c*v-120*z+bristle_friction(v)", "state": "z_dot=v-25*abs(v)*z", "visual_spring": "ChLinkTSDA coil, coefficients zero"},
            {"name": "limit-stop mass", "body": "ChBodyEasyBox", "guide": "ChLinkLockPrismatic x", "force": "piecewise stop force outside +/-0.95", "visual_stops": "two fixed boxes"},
        ],
        "loads": [{"api": "ChLoadBodyForce", "role": "apply each scalar coordinate force along x"}],
        "gears": [
            {"name": "input gear", "api": "ChLinkMotorRotationSpeed", "speed": "2*pi"},
            {"name": "output gear", "api": "ChLinkMotorRotationSpeed", "speed": "-1/3 * 2*pi"},
        ],
        "simulation": {"step": 0.0005, "short_validation_duration": 0.05},
        "validation": {"equations": ["row forces above", "ratio_error = w1 - GEAR_RATIO*w0"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a PyChrono demo with several x-guided coordinate sliders showing regularized friction, bristle friction, and limit-stop behavior, plus a small gear speed-ratio check?"
    precise_prompt = "Write a PyChrono coordinate spring/friction demo with three prismatic x sliders, MASS=0.5, K=100, damping=2*0.10*sqrt(K/M), initial vx=10, one regularized-friction row, one bristle-friction row, one +/-0.95 limit-stop row, visible coil spring analogues, two motorized gears with ratio -1/3, dt=0.0005, and no-vis row force plus gear ratio diagnostics."
    prefix = "pychrono_manual_gold_v2_000019"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono coordinate-extension graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as three coordinate-force slider rows, not one ordinary spring-mass",
            "Translate regularized friction, bristle friction, and limit stops into user language",
            "Mention visible rails, box masses, coil analogues, and stop blocks",
            "Keep the gear pair and ratio check in the request",
            "Ask for no-vis row forces, bristle state, gear speeds, and ratio_error",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono coordinate-extension graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve m=0.5, k=100, damping expression, initial vx=10, limit=0.95, and dt=0.0005",
            "Specify that explicit ChLoadBodyForce loads implement the coordinate laws",
            "Keep zero-coefficient ChLinkTSDA only as coil visualization",
            "Include the input and output gear motors with ratio -1/3",
            "Request x, v, fx, bristle, gear_w, and ratio_error diagnostics",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need an API graph for a PyChrono coordinate-slider demo with friction variants, a limit stop, and a gear-ratio visual. What should it contain?", think(
            "Use ChSystemNSC without global gravity",
            "Create three visible ChBodyEasyBox sliders on ChLinkLockPrismatic guides",
            "Apply explicit scalar coordinate forces through ChLoadBodyForce",
            "Add ChLinkTSDA coils as visualization for the coordinate rows",
            "Add two ChLinkMotorRotationSpeed gears and validate their ratio",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono object graph for three x sliders: regularized friction, bristle friction with z_dot=v-25*abs(v)*z, and +/-0.95 limit stops; visible coil analogues; ChLoadBodyForce coordinate loads; two motorized gears with speed ratio -1/3; no-vis x/v/fx/bristle/gear diagnostics.", think(
            "Map each row to a box body, prismatic guide, rail, anchor marker, and coil visual",
            "Represent the three force laws explicitly instead of hiding them inside one spring link",
            "Use ChLoadContainer and ChLoadBodyForce for row forces",
            "Represent gear speeds with ChLinkMotorRotationSpeed and ChFunctionConst",
            "Expose row_count, x, v, fx, bristle, gear_w, and ratio_error",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build a zero-gravity ChSystemNSC with a load container",
            "Create three visible box sliders and constrain each with ChLinkLockPrismatic along x",
            "Attach visible ChLinkTSDA coil analogues while applying physics through ChLoadBodyForce",
            "Implement regularized friction, bristle friction, and piecewise limit-stop force equations",
            "Add two ChLinkMotorRotationSpeed gears with w1 = -w0/3",
            "Print x, v, fx, bristle state, gear speeds, and ratio_error in --no-vis",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe coordinate-row forces are explicit loads; the coil links are visual analogues so the mechanism remains readable.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A coordinate-slider example collapsed all three rows into a single linear TSDA spring and lost the friction variants, limit stops, and gear ratio. How should I repair it?", think(
        "Keep the intended three-row coordinate extension demo",
        "Restore separate regularized, bristle, and limit-stop force laws",
        "Apply those laws with ChLoadBodyForce on prismatic sliders",
        "Keep coil visuals without pretending they are the only physics",
        "Validate row forces and gear ratio in --no-vis",
    ) + "\n\nTargeted repair:\n- Use three separate `ChBodyEasyBox` sliders on `ChLinkLockPrismatic` x guides.\n- Apply scalar coordinate laws with `ChLoadBodyForce`: regularized friction, bristle friction with its internal state, and piecewise limit-stop force.\n- Keep visible rails, anchor markers, stop blocks, and coil spring analogues.\n- Add two `ChLinkMotorRotationSpeed` gears with speeds `2*pi` and `-(1/3)*2*pi`.\n- Print `x`, `v`, `fx`, bristle state, gear speeds, and `ratio_error` in `--no-vis`.", metadata))
    return records


def gravity_records() -> list[dict]:
    code = (MANUAL_DIR / "connector_gravity_system_curated.py").read_text(encoding="utf-8")
    title = "Newtonian satellite connector-gravity system"
    summary = "four fixed visual satellite bodies replay RK4-integrated circular orbits around a massive central body under a=-G*M*r/|r|^3, with orbit guide curves and exact circular-orbit diagnostics."
    constants = {
        "G": 6.6743e-11,
        "MASS_STAR": 1.0e20,
        "MASS_SATELLITE": 1.0e3,
        "ORBIT_RADII": [2.0e5, 4.0e5, 8.0e5, 1.0e6],
        "VIS_SCALE": 1.0e-6,
        "STEP": 100.0,
    }
    diagnostics = ["satellite_count", "outer_position", "outer_exact", "exact_error", "energy_range"]
    metadata = {
        "source_file": "pychrono_demos/ports/newtonian_satellite_gravity_system.py",
        "source_group": "codex_manual_review",
        "domain": "orbital_dynamics",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine", "ChLinePoly", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.05 s no-vis passed; 100000 s with 100 s step gave outer exact_error about 7.6e-04 and negative energy range",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "central_body", "api": "ChBodyEasySphere", "fixed": True, "visual": "blue star"},
            {"name": "satellite[i]", "api": "ChBodyEasySphere", "count": 4, "fixed": True, "visual": "colored replay markers"},
            {"name": "orbit_guide_curves", "api": "ChBody with ChVisualShapeLine", "count": 4},
        ],
        "force_model": {"equation": "a = -G*M*r/|r|^3", "integrator": "RK4 on position and velocity"},
        "parameters": constants,
        "simulation": {"step": 100.0, "short_validation_duration": 0.05, "long_check_duration": 100000.0},
        "validation": {"equations": ["v0=sqrt(G*M/r)", "r_exact(t)=r*[cos(omega*t), sin(omega*t), 0]"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono orbital demo with a central body, four colored satellite markers, orbit guide curves, and a no-vis check against the circular-orbit solution?"
    precise_prompt = "Write a PyChrono Newtonian gravity replay with G=6.6743e-11, central mass 1e20, four satellites at radii [2e5,4e5,8e5,1e6], initial circular speeds sqrt(GM/r), RK4 integration with dt=100 s, visual scale 1e-6, orbit guide curves, and no-vis diagnostics for outer satellite exact error and energy range."
    prefix = "pychrono_manual_gold_v2_000020"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono satellite-gravity graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a Newtonian orbital replay, not Chrono global gravity",
            "Translate a=-G*M*r/|r|^3 and four circular radii into user language",
            "Mention visible central body, satellite markers, and orbit guide curves",
            "Keep RK4 integration as the numerical update",
            "Ask for exact circular-orbit error and energy range diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono satellite-gravity graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve G, central mass, four radii, visual scale, and RK4 step",
            "Specify initial circular speed v=sqrt(GM/r)",
            "Explain that PyChrono bodies are visual replay markers while RK4 supplies the orbit state",
            "Include orbit guide curves for all four radii",
            "Request outer exact error and energy_range in no-vis output",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want an API graph for a PyChrono satellite orbit visualization that computes Newtonian gravity itself instead of using global gravity. What should I use?", think(
            "Use ChSystemNSC with global gravity set to zero",
            "Create one fixed central sphere and four visible satellite sphere markers",
            "Draw orbit guides with ChVisualShapeLine and ChLinePoly",
            "Integrate position and velocity externally with a=-G*M*r/|r|^3",
            "Validate against circular_position(t) and energy range",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for four circular Newtonian orbits around mass 1e20: radii 2e5,4e5,8e5,1e6, G=6.6743e-11, RK4 step 100 s, visual scale 1e-6, orbit lines, and no-vis outer exact-error/energy diagnostics.", think(
            "Map star, satellites, and orbit guide curves to visible PyChrono objects",
            "Keep all force integration in a separate RK4 state update",
            "Initialize each velocity with sqrt(G*M/r)",
            "Scale positions only for visualization",
            "Expose satellite_count, outer position, exact position, exact_error, and energy_range",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with global gravity disabled",
            "Create a visible central sphere, four satellite markers, and orbit guide curves",
            "Initialize each satellite state with r and v=sqrt(G*M/r)",
            "Advance positions and velocities with RK4 using a=-G*M*r/|r|^3",
            "Scale physical positions by VIS_SCALE for display",
            "Print outer exact circular-orbit error and specific-energy range in --no-vis",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe visual bodies replay the RK4 orbital state; the no-vis output checks the numerical orbit against the exact circular solution.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A satellite demo used Chrono's uniform gravity vector and all satellites fell in the same direction instead of orbiting the central body. How should I repair it?", think(
        "Keep the intended central-body Newtonian gravity system",
        "Disable uniform global gravity",
        "Use a=-G*M*r/|r|^3 for each satellite state",
        "Integrate the states with RK4 and replay them as visible bodies",
        "Validate with circular-orbit error and energy range",
    ) + "\n\nTargeted repair:\n- Set global gravity to zero; do not use a uniform `ChSystem` gravity vector for orbital motion.\n- Maintain per-satellite position/velocity states and compute `a = -G*M*r/|r|^3`.\n- Initialize each satellite with `v = sqrt(G*M/r)` for circular orbit.\n- Replay the state on visible satellite sphere bodies and draw orbit guide curves.\n- In `--no-vis`, print satellite count, outer position, exact circular position, `exact_error`, and specific-energy range.", metadata))
    return records


def main() -> None:
    groups = [
        ("coordinate_spring_damper_ext_records.jsonl", coordinate_ext_records()),
        ("connector_gravity_system_records.jsonl", gravity_records()),
    ]
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)

    new_records = [item for _filename, rows in groups for item in rows]
    new_sources = {item["metadata"]["source_file"] for item in new_records}
    existing = []
    if ACCEPTED.exists():
        for line in ACCEPTED.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"].get("source_file") not in new_sources:
                existing.append(item)
    write_jsonl(ACCEPTED, existing + new_records)
    print(f"wrote {len(new_records)} new records, {len(existing) + len(new_records)} accepted records")


if __name__ == "__main__":
    main()
