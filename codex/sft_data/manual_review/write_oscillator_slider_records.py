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
    marker = f'RECORD_VARIANT = "{variant}"\n'
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + marker, code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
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


def n_mass_records() -> list[dict]:
    base_code = (MANUAL_DIR / "n_mass_oscillator_curated.py").read_text(encoding="utf-8")
    title = "12-mass base-driven oscillator chain"
    summary = (
        "twelve visible point masses connected in series by spring-dampers, with the left end anchored and the right end driven by a sinusoidal base motion through the final spring."
    )
    constants = {
        "N": 12,
        "MASS": 1.0,
        "K": 800.0,
        "D": 2.0,
        "REST": 0.22,
        "DRIVE_AMPLITUDE": 0.12,
        "DRIVE_FREQ": 3.55,
        "STEP": 0.001,
    }
    diagnostics = ["masses", "springs", "driver_disp", "driver_vx", "first_disp", "last_disp", "spring_length_range", "spring_force_range"]
    api_tags = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"]
    metadata = {
        "source_file": "pychrono_demos/ports/base_driven_n_mass_oscillator.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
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
            "validation_note": "0.05 s no-vis run printed masses=12, springs=13, driver displacement, end displacements, and spring force range",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary, "mass_count": 12, "spring_count": 13},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "role": "left anchor for first spring"},
            {"name": "mass[i]", "api": "ChBodyEasySphere", "count": 12, "mass": 1.0, "visual": "colored spheres"},
            {"name": "driver", "api": "ChBodyEasyBox", "fixed": True, "motion": "x0 + A*sin(freq*t)", "visual": "yellow moving base"},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray reference rail"},
        ],
        "links": [{"name": "spring[i]", "api": "ChLinkTSDA", "count": 13, "rest_length": 0.22, "stiffness": 800.0, "damping": 2.0, "visual": "coil"}],
        "drive": {"equation": "x_driver = (N+1)*REST + A*sin(omega*t)", "velocity": "A*omega*cos(omega*t)"},
        "visualization": {"backend": "Irrlicht", "spring_visuals": "ChVisualShapeSpring coil for every TSDA"},
        "validation": {"equations": ["F_i = -k(x_i-L0) - c*v_i", "x_driver = x0 + A*sin(omega*t)"], "diagnostics": diagnostics},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    records = []
    records.append(
        record(
            "pychrono_manual_gold_v2_000005",
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono spring-chain graph into a short natural user request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the graph as a serial mass-spring-damper chain with a driven right base",
                "Mention that every spring-damper should be visible as a coil",
                "Translate the sinusoidal driver into user language as base excitation",
                "Use F = -k(x-L0) - c*v and x_driver = x0 + A*sin(omega*t) as the key relations",
                "Ask for diagnostics on driver motion, end-mass displacements, and spring ranges",
            )
            + "\n\n"
            "Can you make a PyChrono demo of a chain of masses connected by visible coil spring-dampers? The right end should be driven back and forth sinusoidally, and I want a headless check that prints the driver motion, first and last mass displacement, and spring length/force ranges.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000005",
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono spring-chain graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve N=12 masses and 13 TSDA spring-dampers including the driven end spring",
                "Keep MASS=1, K=800, D=2, REST=0.22, DRIVE_AMPLITUDE=0.12, DRIVE_FREQ=3.55, STEP=0.001",
                "Specify zero gravity so the motion is along the spring chain",
                "Require ChVisualShapeSpring coil visuals on all TSDA links",
                "Request no-vis diagnostics for driver, first/last displacement, spring length range, and force range",
            )
            + "\n\n"
            "Please build a PyChrono 12-mass oscillator chain in zero gravity. Use mass=1 kg, spring stiffness 800 N/m, damping 2 Ns/m, rest length 0.22 m, and a right-end driver with x=(N+1)*REST + 0.12*sin(3.55*t), dt=0.001. Render all 13 spring-dampers as coils and make `--no-vis` report driver displacement/velocity, first and last mass displacement, and spring length/force ranges.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000005",
            3,
            "nl2api",
            "weak",
            "I want a PyChrono model of a base-driven chain of masses connected with springs. Can you outline the bodies, spring links, driver, visuals, and no-vis checks before code?",
            think(
                "Use ChSystemNSC with no gravity for a one-dimensional oscillator chain",
                "Create twelve ChBodyEasySphere masses and one fixed moving driver body",
                "Connect ground-to-mass, mass-to-mass, and last-mass-to-driver with ChLinkTSDA",
                "Attach ChVisualShapeSpring to every TSDA link",
                "Plan diagnostics for driver displacement, first/last mass displacement, and spring ranges",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000005",
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for a 12-mass spring-damper chain: k=800, c=2, rest=0.22, mass=1, zero gravity, right base driver A=0.12 and freq=3.55, dt=0.001, with coil visuals and no-vis displacement/force diagnostics.",
            think(
                "Map the 12 masses to repeated ChBodyEasySphere entries",
                "Create 13 ChLinkTSDA entries: ground to mass 0, mass i to i-1, and mass 11 to driver",
                "Represent the fixed driver body as a prescribed sinusoidal position and velocity",
                "Keep all TSDA spring coefficients, damping coefficients, rest lengths, and coil visuals explicit",
                "Expose the validation metrics that catch missing driver updates or missing spring links",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    for idx, strength, prompt in [
        (
            5,
            "weak",
            "Write a runnable PyChrono demo for a chain of masses joined by coil spring-dampers, with the right end driven sinusoidally. Include a viewer and a no-vis oscillator diagnostic.",
        ),
        (
            6,
            "precise",
            "Write complete PyChrono code for N=12 masses, MASS=1, K=800, D=2, REST=0.22, right driver x=(N+1)*REST+0.12*sin(3.55*t), dt=0.001. Use ChLinkTSDA coil springs and print driver/endpoint/spring range diagnostics in `--no-vis`.",
        ),
    ]:
        code = variant_code(base_code, strength)
        records.append(
            record(
                "pychrono_manual_gold_v2_000005",
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Build ChSystemNSC with zero gravity and a fixed ground anchor",
                    "Create twelve visible masses at REST-spaced x positions",
                    "Add ChLinkTSDA spring-dampers from ground through the chain and to the sinusoidal driver",
                    "Attach ChVisualShapeSpring coils to every TSDA link",
                    "Update driver position and velocity before each dynamics step",
                    "Print mass count, spring count, driver motion, endpoint displacements, and spring length/force ranges",
                )
                + f"\n\n```python\n{code}```\n\n"
                "The final spring connects the last mass to the moving base, so the base excitation enters through the same TSDA physics as the internal chain springs.",
                metadata,
            )
        )
    records.append(
        record(
            "pychrono_manual_gold_v2_000005",
            7,
            "repair",
            "mixed",
            "A mass-chain training example draws springs as straight line segments and forgets to update the right-end driver velocity. How should I repair it?",
            think(
                "Keep the intended N=12 spring-damper chain with a sinusoidal driven base",
                "Use ChLinkTSDA for all internal and driver spring-damper links",
                "Attach ChVisualShapeSpring to each TSDA so springs render as coils",
                "Update both driver position and driver velocity from A*sin(omega*t)",
                "Verify with driver displacement, endpoint displacements, spring length range, and spring force range",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Replace rod-like spring drawings with `ChVisualShapeSpring` attached to every `ChLinkTSDA`.\n"
            "- Confirm there are 13 TSDA links: ground-to-first, 11 internal mass-to-mass links, and last-to-driver.\n"
            "- Update the driver each step with `x=x0+A*sin(freq*t)` and `vx=A*freq*cos(freq*t)`.\n"
            "- Keep zero gravity so the chain motion remains one-dimensional.\n"
            "- Add `--no-vis` diagnostics for mass/spring counts, driver displacement/velocity, first/last mass displacement, and spring length/force ranges.",
            metadata,
        )
    )
    return records


def slider_records() -> list[dict]:
    base_code = (MANUAL_DIR / "slider_crank_curated.py").read_text(encoding="utf-8")
    title = "motorized slider-crank mechanism"
    summary = "a speed-driven crank connected to a rod by a revolute joint, with the rod driving a piston constrained by a prismatic guide."
    constants = {"CRANK_RADIUS": 0.4, "CRANK_THICKNESS": 0.1, "ROD_LENGTH": 1.5, "MOTOR_SPEED": "pi rad/s", "STEP": 0.001}
    diagnostics = ["motor_angle", "motor_speed", "piston_x", "piston_vx", "rod_x", "joint_count"]
    api_tags = ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChBodyEasySphere", "ChLinkMotorRotationSpeed", "ChFunctionConst", "ChLinkLockRevolute", "ChLinkLockPrismatic", "ChFramed", "ChVector3d", "ChVisualSystemIrrlicht"]
    metadata = {
        "source_file": "pychrono_demos/ports/motorized_slider_crank.py",
        "source_group": "codex_manual_review",
        "domain": "slider_crank",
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
            "validation_note": "0.05 s no-vis run printed motor angle, piston position/velocity, rod position, and joint count",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray base"},
            {"name": "crank", "api": "ChBodyEasyCylinder", "radius": 0.4, "visual": "red crank disk"},
            {"name": "rod", "api": "ChBodyEasyBox", "length": 1.5, "visual": "blue connecting rod"},
            {"name": "piston", "api": "ChBodyEasyCylinder", "visual": "yellow piston"},
            {"name": "piston_guide", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray slider rail"},
        ],
        "links": [
            {"name": "motor", "api": "ChLinkMotorRotationSpeed", "between": ["crank", "floor"], "speed": "pi rad/s"},
            {"name": "crank_pin", "api": "ChLinkLockRevolute", "between": ["rod", "crank"]},
            {"name": "piston_pin", "api": "ChLinkLockRevolute", "between": ["piston", "rod"]},
            {"name": "slider", "api": "ChLinkLockPrismatic", "between": ["piston", "floor"]},
        ],
        "visualization": {"backend": "Irrlicht", "markers": ["crank pin sphere", "piston guide rail"]},
        "validation": {"equation": "piston x follows the crank-rod closure; x is bounded by crank radius and rod length", "diagnostics": diagnostics},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    records = []
    records.append(
        record(
            "pychrono_manual_gold_v2_000006",
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono mechanism graph into a short natural user request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Identify the mechanism as a motorized slider crank with crank, rod, and piston",
                "Translate the motor, revolute joints, and prismatic guide into user-facing mechanism language",
                "Keep the pin joints and piston guide visible so the closure is inspectable",
                "Use piston_x and piston_vx as the headless diagnostic",
                "Ask for a viewer plus no-vis check of motor angle and piston travel",
            )
            + "\n\n"
            "Can you make a PyChrono slider-crank demo with a motorized crank, a connecting rod, and a piston sliding in a guide? I want the crank pins and piston rail to be visible, plus a no-vis check that reports motor angle and piston motion.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000006",
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono mechanism graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve crank radius 0.4, rod length 1.5, motor speed pi rad/s, and step 0.001",
                "Describe the four constraints: motor, two revolute pins, and one prismatic slider",
                "Require visible crank, rod, piston, crank pin marker, and piston guide",
                "Use piston_x, piston_vx, rod_x, and motor_angle as validation metrics",
                "Keep zero gravity so the kinematic closure dominates the motion",
            )
            + "\n\n"
            "Please write a PyChrono slider-crank simulation with crank radius 0.4 m, rod length 1.5 m, motor speed pi rad/s, and dt=0.001. Use a `ChLinkMotorRotationSpeed`, revolute joints at the crank and piston pins, and a prismatic joint for the piston guide. Show the mechanism clearly and make `--no-vis` print motor angle, piston x/vx, rod x, and joint count.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000006",
            3,
            "nl2api",
            "weak",
            "I need a PyChrono slider crank before code: motorized crank, connecting rod, and piston constrained to slide. What API graph should I use?",
            think(
                "Use ChSystemNSC with no gravity for a clean planar mechanism",
                "Create visible floor, crank, rod, piston, and guide bodies",
                "Use ChLinkMotorRotationSpeed to drive the crank at fixed angular speed",
                "Use two ChLinkLockRevolute joints for the pins and ChLinkLockPrismatic for the piston guide",
                "Plan no-vis output around motor angle and piston travel",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000006",
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for a slider crank with crank radius 0.4, rod length 1.5, motor speed pi rad/s, zero gravity, revolute crank/rod and rod/piston joints, a prismatic piston guide, visible markers, and no-vis piston diagnostics.",
            think(
                "Map the fixed floor, crank cylinder, rod box, piston cylinder, and guide rail to body entries",
                "Place the motor at the crank center and use ChFunctionConst(pi) for speed",
                "Place revolute joints at crank radius and crank radius plus rod length",
                "Orient the prismatic guide along the piston travel axis",
                "Expose diagnostics that detect broken motor or guide setup",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    for idx, strength, prompt in [
        (
            5,
            "weak",
            "Write a runnable PyChrono slider-crank mechanism with a visible crank, rod, piston, pin marker, and slider guide. Include a viewer and no-vis piston-travel diagnostic.",
        ),
        (
            6,
            "precise",
            "Write complete PyChrono code for a slider crank: crank radius=0.4, rod length=1.5, motor speed=pi rad/s, dt=0.001, two revolute joints, one prismatic piston guide, visible pin/guide cues, and no-vis motor/piston diagnostics.",
        ),
    ]:
        code = variant_code(base_code, strength)
        records.append(
            record(
                "pychrono_manual_gold_v2_000006",
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Create ChSystemNSC with zero gravity and a fixed base body",
                    "Add visible crank, rod, piston, crank-pin marker, and piston guide rail",
                    "Drive the crank with ChLinkMotorRotationSpeed and ChFunctionConst(pi)",
                    "Close the mechanism with two ChLinkLockRevolute pin joints and one ChLinkLockPrismatic slider",
                    "Run visual and --no-vis modes from the same build_system()",
                    "Print motor_angle, piston_x, piston_vx, rod_x, and joint_count",
                )
                + f"\n\n```python\n{code}```\n\n"
                "The piston is constrained by the prismatic link; the guide rail is only a visual cue for the sliding direction.",
                metadata,
            )
        )
    records.append(
        record(
            "pychrono_manual_gold_v2_000006",
            7,
            "repair",
            "mixed",
            "A slider-crank training example animates the piston by setting its x position manually and does not use a prismatic joint. How should I repair it?",
            think(
                "Keep the intended motorized crank-rod-piston mechanism",
                "Use ChLinkMotorRotationSpeed for the crank instead of manual angle updates",
                "Use ChLinkLockRevolute for the crank and piston pins",
                "Use ChLinkLockPrismatic so Chrono constrains the piston to slide",
                "Verify with no-vis motor angle, piston x/vx, rod x, and joint count",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Remove manual piston `SetPos` animation; it bypasses the mechanism constraints.\n"
            "- Add a `ChLinkMotorRotationSpeed` between crank and fixed floor at the crank center.\n"
            "- Add revolute joints at the crank pin and piston pin.\n"
            "- Add a `ChLinkLockPrismatic` between piston and floor, aligned with piston travel.\n"
            "- Keep visible crank, rod, piston, pin marker, and guide rail.\n"
            "- Add `--no-vis` diagnostics for `motor_angle`, `piston_x`, `piston_vx`, `rod_x`, and `joint_count`.",
            metadata,
        )
    )
    return records


def main() -> int:
    n_mass = n_mass_records()
    slider = slider_records()
    write_jsonl(MANUAL_DIR / "n_mass_oscillator_records.jsonl", n_mass)
    write_jsonl(MANUAL_DIR / "slider_crank_records.jsonl", slider)

    accepted = []
    for path in [
        MANUAL_DIR / "pytest_example_records.jsonl",
        MANUAL_DIR / "mass_point_force_records.jsonl",
        MANUAL_DIR / "spring_pendulum_records.jsonl",
        MANUAL_DIR / "newtons_cradle_restitution_records.jsonl",
        MANUAL_DIR / "n_mass_oscillator_records.jsonl",
        MANUAL_DIR / "slider_crank_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(n_mass)} oscillator records, {len(slider)} slider records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
