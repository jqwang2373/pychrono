#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {s.rstrip('.')}." for i, s in enumerate(steps, 1)) + "\n</think>"


def write_jsonl(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            text = json.dumps(record, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {record['id']}")
            handle.write(text + "\n")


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


def mass_point_records() -> list[dict]:
    code = (MANUAL_DIR / "mass_point_force_curated.py").read_text(encoding="utf-8")
    title = "tiny constant force on a free mass point"
    summary = "a single visible sphere of mass 10 kg moving in zero gravity under a constant +X force of 0.001 N, with an axis marker and an analytic F=m*a diagnostic."
    diagnostics = ["accel", "x", "vx", "expected_x", "expected_vx", "x_error", "vx_error"]
    constants = {"FORCE_X": 0.001, "MASS": 10.0, "X0": -0.8, "STEP": 0.001}
    api_tags = ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLoadContainer", "ChLoadBodyForce", "ChVector3d", "ChVisualSystemIrrlicht"]
    metadata = {
        "source_file": "pychrono_demos/ports/tiny_constant_force_mass_point.py",
        "source_group": "codex_manual_review",
        "domain": "rigid_body",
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
            "validation_note": "0.05 s no-vis run printed x_error=+2.500e-09 and vx_error near zero",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "mass_point", "api": "ChBodyEasySphere", "mass": 10.0, "initial_position": [-0.8, 0, 0], "visual": "blue sphere"},
            {"name": "axis_marker", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray rail"},
        ],
        "loads": [{"api": "ChLoadBodyForce", "body": "mass_point", "force": [0.001, 0, 0], "frame": "absolute"}],
        "visualization": {"backend": "Irrlicht", "camera": "front oblique view of the rail and sphere"},
        "validation": {"equation": "a = F/m, x = x0 + 0.5*a*t^2, vx = a*t", "diagnostics": diagnostics},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}

    records = []
    records.append(
        record(
            "pychrono_manual_gold_v2_000002",
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono API sketch into a short natural request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Read the graph as one free mass point in zero gravity with a persistent +X body force",
                "Translate ChLoadBodyForce into user language as a tiny constant push",
                "Keep the visible sphere and rail because the displacement is very small",
                "Use a = F/m and x = x0 + 0.5*a*t^2 as the validation relation",
                "Ask for a headless check that compares simulated and analytic position and velocity",
            )
            + "\n\n"
            "Can you make a simple PyChrono demo where a visible mass point is pushed by a tiny constant horizontal force? I want a rail or axis marker so the motion is readable, plus a no-vis check comparing the simulated motion with the analytic F=m*a result.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000002",
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono API sketch into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Preserve the exact force, mass, starting position, and step size",
                "Mention zero gravity so the x motion is only caused by the body force",
                "Keep ChLoadContainer and ChLoadBodyForce grounded in natural language as a persistent applied load",
                "Use a = 0.001/10 = 1e-4 m/s^2 for the expected acceleration",
                "Request x_error and vx_error diagnostics from --no-vis",
            )
            + "\n\n"
            "Please build a PyChrono mass-point demo in zero gravity with one 10 kg visible sphere starting at x=-0.8 m and a constant +X force of 0.001 N. Use a 0.001 s step, show a thin axis marker, and make `--no-vis` print acceleration, x/vx, analytic expected x/vx, and the errors.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000002",
            3,
            "nl2api",
            "weak",
            "I need a tiny PyChrono example for a free mass point under a constant horizontal push. Can you outline the API graph before writing code?",
            think(
                "Choose ChSystemNSC with zero gravity for the free mass point",
                "Use ChBodyEasySphere for the physical body and ChBodyEasyBox for a visual axis",
                "Attach a ChLoadBodyForce through ChLoadContainer so the force is part of the physics model",
                "Use a = F/m as the smoke-test equation",
                "Plan no-vis diagnostics for x, vx, expected_x, expected_vx, and errors",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000002",
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for a 10 kg sphere in zero gravity with force [0.001, 0, 0] N, initial x=-0.8, dt=0.001, a visible axis marker, and no-vis analytic error checks.",
            think(
                "Map the request to one dynamic sphere, one fixed rail, and one persistent body force",
                "Set gravity to [0,0,0] so the exact solution is one-dimensional",
                "Keep the absolute force vector [0.001,0,0] in the load entry",
                "Expose X0=-0.8, MASS=10, FORCE_X=0.001, and STEP=0.001 in parameters",
                "Validate against x = x0 + 0.5*(F/m)*t^2 and vx = (F/m)*t",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    for idx, strength, prompt in [
        (
            5,
            "weak",
            "Write a runnable PyChrono script for a free blue sphere slowly pushed along a rail by a tiny constant force. Include the viewer and a no-vis check against the analytic constant-acceleration solution.",
        ),
        (
            6,
            "precise",
            "Write complete PyChrono code for a zero-gravity mass point: MASS=10 kg, FORCE_X=0.001 N, X0=-0.8 m, STEP=0.001. Use ChLoadBodyForce, show a rail, and make `--no-vis` print x_error and vx_error against a=F/m.",
        ),
    ]:
        records.append(
            record(
                "pychrono_manual_gold_v2_000002",
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Create one ChSystemNSC with gravity disabled",
                    "Add a visible ChBodyEasySphere and a fixed ChBodyEasyBox rail",
                    "Apply the constant load with ChLoadContainer and ChLoadBodyForce",
                    "Step the same model in visual and --no-vis modes",
                    "Compute a = F/m, expected_x, expected_vx, x_error, and vx_error after the run",
                )
                + f"\n\n```python\n{code}```\n\n"
                "The headless path validates that the numerical motion follows the constant-acceleration solution.",
                metadata,
            )
        )
    records.append(
        record(
            "pychrono_manual_gold_v2_000002",
            7,
            "repair",
            "mixed",
            "A draft mass-point-force record only moves the sphere by manually setting x(t) each frame. How should I repair it so the PyChrono example actually models a constant body force and still has a clean no-vis check?",
            think(
                "Keep the intended one-dimensional constant-force mechanism",
                "Replace manual position assignment with a ChLoadBodyForce attached through ChLoadContainer",
                "Use zero gravity and a free dynamic ChBodyEasySphere so a = F/m is the only acceleration",
                "Keep the axis marker for visual readability because the displacement is tiny",
                "Verify the repaired code with x_error and vx_error against the analytic solution",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Do not drive the body by calling `SetPos` every frame; that hides the force model.\n"
            "- Add a `ChLoadContainer` and a `ChLoadBodyForce(body, [0.001,0,0], ...)` so Chrono integrates the acceleration.\n"
            "- Keep gravity at zero and keep the sphere dynamic.\n"
            "- In `--no-vis`, compare `x` and `vx` with `x0 + 0.5*(F/m)*t^2` and `(F/m)*t`.\n"
            "- Reject the record unless it reports small `x_error` and `vx_error` after a short run.",
            metadata,
        )
    )
    return records


def spring_pendulum_records() -> list[dict]:
    code = (MANUAL_DIR / "spring_pendulum_curated.py").read_text(encoding="utf-8")
    title = "stiff spring pendulum"
    summary = "a 2.5 kg visible bob attached to a fixed ground anchor through a stiff ChLinkTSDA spring-damper under gravity."
    diagnostics = ["length", "stretch", "spring_force", "body_position", "speed"]
    constants = {"LENGTH": 0.8, "MASS": 2.5, "SPRING": 4000.0, "DAMPING": 200.0, "GRAVITY": 9.81, "STEP": 0.001}
    api_tags = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"]
    metadata = {
        "source_file": "pychrono_demos/ports/stiff_spring_pendulum.py",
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
            "validation_note": "0.05 s no-vis run printed length, stretch, spring_force, position, and speed",
        },
    }
    weak_graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "dark pivot sphere"},
            {"name": "bob", "api": "ChBodyEasySphere", "mass": 2.5, "initial_position": [0.8, 0, 0], "visual": "blue sphere"},
            {"name": "reference_bar", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray rest-length cue"},
        ],
        "links": [
            {"name": "spring", "api": "ChLinkTSDA", "between": ["ground", "bob"], "rest_length": 0.8, "stiffness": 4000.0, "damping": 200.0, "visual": "ChVisualShapeSpring coil"}
        ],
        "visualization": {"backend": "Irrlicht", "spring_visual": "coil, not a rod", "camera": "front oblique view of anchor, coil, and bob"},
        "validation": {"equation": "F = -k(x-L0) - c*v", "diagnostics": diagnostics},
    }
    precise_graph = dict(weak_graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}

    records = []
    records.append(
        record(
            "pychrono_manual_gold_v2_000003",
            1,
            "api2nl",
            "weak",
            "Turn this PyChrono spring-damper object graph into a short realistic user request.\n\n"
            f"```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Identify the mechanism as a gravity-loaded spring pendulum, not a rigid rod pendulum",
                "Translate ChLinkTSDA into a spring-damper between ground and the bob",
                "Preserve the coil visual because springs should not look like rods",
                "Use F = -k(x-L0) - c*v as the physical relation",
                "Ask for length, stretch, force, position, and speed diagnostics",
            )
            + "\n\n"
            "Can you make a PyChrono spring-pendulum demo with a visible anchor, a blue bob, and a coil spring-damper between them? It should run under gravity and have a no-vis check that reports spring length, stretch, force, position, and speed.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000003",
            2,
            "api2nl",
            "precise",
            "Turn this PyChrono spring-damper object graph into a parameter-specific user request.\n\n"
            f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            think(
                "Keep LENGTH=0.8, MASS=2.5, SPRING=4000, DAMPING=200, GRAVITY=9.81, and STEP=0.001",
                "Describe the bob starting at the spring rest length from the fixed anchor",
                "Mention ChLinkTSDA behavior in user language as a stiff spring-damper",
                "Require ChVisualShapeSpring or equivalent coil visualization",
                "Request no-vis diagnostics tied to spring force and stretch",
            )
            + "\n\n"
            "Please write a PyChrono stiff spring pendulum: a 2.5 kg bob starts at [0.8, 0, 0], gravity is 9.81 m/s^2, the spring rest length is 0.8 m, stiffness is 4000 N/m, damping is 200 Ns/m, and the step is 0.001 s. Show the spring as a coil and make `--no-vis` print length, stretch, spring force, bob position, and speed.",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000003",
            3,
            "nl2api",
            "weak",
            "I want a spring pendulum in PyChrono, but the spring has to look like a coil instead of a straight bar. Can you outline the API graph before code?",
            think(
                "Use ChSystemNSC with gravity and a fixed ground body",
                "Create a visible anchor marker and a dynamic bob sphere",
                "Connect bob to ground with ChLinkTSDA and set rest length, stiffness, and damping",
                "Attach ChVisualShapeSpring to the link so the spring is a coil",
                "Plan no-vis diagnostics for length, stretch, force, position, and speed",
            )
            + f"\n\n```json\n{json.dumps(weak_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    records.append(
        record(
            "pychrono_manual_gold_v2_000003",
            4,
            "nl2api",
            "precise",
            "Give me the PyChrono API graph for a ChLinkTSDA spring pendulum with L0=0.8, k=4000, c=200, mass=2.5, gravity=9.81, dt=0.001, a visible anchor, a blue bob, and coil spring visualization.",
            think(
                "Map the request to ground, anchor marker, bob, reference bar, and one ChLinkTSDA",
                "Set the bob initial position at [L0,0,0] so the link starts unstretched",
                "Store k and c on the link with SetSpringCoefficient and SetDampingCoefficient",
                "Attach a ChVisualShapeSpring to the link, not a segment rod",
                "Expose the diagnostics needed to verify the spring-damper behavior",
            )
            + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```",
            metadata,
        )
    )
    for idx, strength, prompt in [
        (
            5,
            "weak",
            "Write a runnable PyChrono spring pendulum with a visible coil spring, a fixed anchor, and a bob under gravity. Include a viewer and a no-vis spring diagnostic.",
        ),
        (
            6,
            "precise",
            "Write complete PyChrono code for a stiff ChLinkTSDA spring pendulum: L0=0.8, mass=2.5, k=4000, c=200, gravity=9.81, dt=0.001. The spring must render as a coil and `--no-vis` must print length, stretch, force, position, and speed.",
        ),
    ]:
        records.append(
            record(
                "pychrono_manual_gold_v2_000003",
                idx,
                "nl2code",
                strength,
                prompt,
                think(
                    "Create ChSystemNSC with downward gravity",
                    "Add a fixed ground, a visible anchor sphere, and a dynamic bob sphere",
                    "Initialize ChLinkTSDA between bob and ground at local endpoints",
                    "Set rest length, stiffness, damping, and attach ChVisualShapeSpring as a coil",
                    "Use the same build_system() for viewer and --no-vis diagnostics",
                    "Print length, stretch, spring_force, bob position, and speed after stepping",
                )
                + f"\n\n```python\n{code}```\n\n"
                "The spring is modeled by `ChLinkTSDA`; the visible coil is attached to that link rather than drawn as a fake rod.",
                metadata,
            )
        )
    records.append(
        record(
            "pychrono_manual_gold_v2_000003",
            7,
            "repair",
            "mixed",
            "A spring-pendulum training example uses a straight segment to show the connector and does not report spring force in headless mode. How should I repair it?",
            think(
                "Keep the intended stiff spring-damper pendulum under gravity",
                "Use ChLinkTSDA as the physical spring-damper connector",
                "Replace rod-like spring presentation with ChVisualShapeSpring coil visualization",
                "Preserve rest length, stiffness, damping, mass, and gravity constants",
                "Add --no-vis diagnostics for length, stretch, spring_force, body position, and speed",
            )
            + "\n\n"
            "Targeted repair:\n"
            "- Keep the connector as `ChLinkTSDA`; do not replace the physics with a rigid distance link.\n"
            "- Attach `ChVisualShapeSpring(radius, resolution, turns)` to the spring link so it reads as a coil.\n"
            "- Keep `LENGTH=0.8`, `SPRING=4000`, `DAMPING=200`, `MASS=2.5`, and gravity explicit.\n"
            "- Add `--no-vis`, `--duration`, and `--step` arguments.\n"
            "- In the headless path, print `spring.GetLength()`, `length-LENGTH`, `spring.GetForce()`, bob position, and speed.",
            metadata,
        )
    )
    return records


def main() -> int:
    mass_records = mass_point_records()
    spring_records = spring_pendulum_records()
    write_jsonl(MANUAL_DIR / "mass_point_force_records.jsonl", mass_records)
    write_jsonl(MANUAL_DIR / "spring_pendulum_records.jsonl", spring_records)

    accepted = []
    for path in [
        MANUAL_DIR / "pytest_example_records.jsonl",
        MANUAL_DIR / "mass_point_force_records.jsonl",
        MANUAL_DIR / "spring_pendulum_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(mass_records)} mass records, {len(spring_records)} spring records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
