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
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, records: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in records:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def oscillator_records(kind: str) -> list[dict]:
    is_cart = kind == "cartesian"
    file_name = "cartesian_spring_damper_curated.py" if is_cart else "coordinate_spring_damper_curated.py"
    code = (MANUAL_DIR / file_name).read_text(encoding="utf-8")
    title = "Cartesian spring-damper oscillator" if is_cart else "coordinate spring-damper slider oscillator"
    body_api = "ChBodyEasySphere" if is_cart else "ChBodyEasyBox"
    body_shape = "sphere" if is_cart else "box"
    visual_color = "blue sphere" if is_cart else "orange box"
    summary = (
        f"a one-dimensional damped spring-mass oscillator with a visible {body_shape}, prismatic guide, coil TSDA spring, constant +X force, and analytic displacement reference."
    )
    constants = {
        "LENGTH": 0.5,
        "MASS": 1.6,
        "STIFFNESS": 4000.0,
        "DAMPING_RATIO": 0.05,
        "DAMPING": "0.05 * 2*sqrt(MASS*STIFFNESS)",
        "INITIAL_DISPLACEMENT": -0.08,
        "INITIAL_VELOCITY": 1.0,
        "FORCE": 80.0,
        "STEP": 0.001,
    }
    diagnostics = ["body_shape", "displacement", "exact", "error", "velocity", "spring_length", "spring_force"]
    metadata = {
        "source_file": f"pychrono_demos/ports/{kind}_spring_damper_analytic_oscillator.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", body_api, "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst", "ChVector3d", "ChVisualSystemIrrlicht"],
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
            "validation_note": f"0.05 s no-vis run printed body_shape={body_shape}, displacement, analytic reference, error, velocity, spring length, and spring force",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary, "body_shape": body_shape},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "mass", "api": body_api, "mass": 1.6, "initial_position": [0.42, 0, 0], "initial_velocity": [1.0, 0, 0], "visual": visual_color},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "dark spring anchor"},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray guide rail"},
        ],
        "links": [
            {"name": "slider", "api": "ChLinkLockPrismatic", "axis": "x", "role": "lock transverse coordinates"},
            {"name": "spring", "api": "ChLinkTSDA", "rest_length": 0.5, "stiffness": 4000.0, "damping": "0.05*2*sqrt(m*k)", "visual": "coil"},
        ],
        "loads": [{"name": "constant_force", "api": "ChForce", "component": "Fx", "value": 80.0}],
        "validation": {"equation": "u(t)=exp(-omega0*zeta*t)*(c1*cos(omega*t)+c2*sin(omega*t))+F/k", "diagnostics": diagnostics},
    }
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    prefix = "pychrono_manual_gold_v2_000010" if is_cart else "pychrono_manual_gold_v2_000011"
    weak_prompt = (
        f"Can you make a PyChrono {kind} spring-damper oscillator with a visible {body_shape}, a coil spring, a prismatic guide, and a no-vis comparison against the analytic damped-oscillator solution?"
    )
    precise_prompt = (
        f"Please build a PyChrono {kind} spring-damper oscillator with LENGTH=0.5, MASS=1.6, K=4000, damping ratio=0.05, initial displacement=-0.08, initial velocity=1.0, constant force=80 N, dt=0.001, a visible {body_shape}, prismatic guide, coil spring, and no-vis analytic error diagnostics."
    )
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono oscillator graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            f"Read the graph as a {kind} 1D spring-damper oscillator with a {body_shape} body",
            "Translate ChLinkTSDA into a coil spring-damper and ChLinkLockPrismatic into the guide",
            "Keep the constant force and analytic reference in the request",
            "Use F = -k(x-L0) - c*v + F_ext as the physical check",
            "Ask for no-vis output with displacement, exact solution, error, velocity, and spring force",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono oscillator graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve LENGTH=0.5, MASS=1.6, K=4000, damping ratio 0.05, force 80, initial displacement -0.08, and initial velocity 1.0",
            f"Keep the body visual as a {body_shape} to distinguish this dataset item",
            "Mention the prismatic guide and coil spring visual explicitly",
            "Use the underdamped analytic solution as the verification target",
            "Request spring length and spring force in addition to displacement error",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", f"I want a PyChrono 1D spring-damper oscillator with a {body_shape} body and an analytic reference check. Can you outline the API graph before code?", think(
            "Use ChSystemNSC with zero gravity",
            f"Create the moving body with {body_api} and put it on an x-axis prismatic guide",
            "Connect it to fixed ground with ChLinkTSDA and a ChVisualShapeSpring coil",
            "Apply the constant +X force with ChForce and ChFunctionConst",
            "Plan diagnostics for u, exact u, error, velocity, spring length, and spring force",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", f"Give me the PyChrono API graph for a {kind} oscillator: {body_shape} mass, L=0.5, m=1.6, k=4000, zeta=0.05, u0=-0.08, v0=1.0, Fx=80, prismatic x guide, coil TSDA spring, dt=0.001, and no-vis analytic error check.", think(
            "Map the moving mass, anchor, rail, slider, TSDA spring, and force load to explicit graph entries",
            "Compute damping as zeta*2*sqrt(m*k)",
            "Keep the rest length and initial position relationship x=L+u0",
            "Keep body shape and color in the graph so the two related demos remain distinguishable",
            "Expose the exact-solution diagnostics in validation",
        ) + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity disabled",
            f"Create a visible {body_shape} moving body with mass, initial x=L+u0, and initial vx=v0",
            "Add ChLinkLockPrismatic along x to lock transverse coordinates",
            "Add ChLinkTSDA with rest length, stiffness, damping, and ChVisualShapeSpring coil",
            "Apply constant Fx with ChForce and ChFunctionConst",
            "Compute the underdamped analytic displacement and print simulation error in --no-vis",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis path checks the Chrono solution against the closed-form damped oscillator displacement.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", f"A {kind} oscillator record uses a plain rod for the spring and only prints the body position, so it cannot verify the analytic solution. How should I repair it?", think(
        f"Keep the intended {kind} 1D spring-damper oscillator with a {body_shape} body",
        "Use ChLinkTSDA for the physical spring-damper, not a visual-only segment",
        "Attach ChVisualShapeSpring so the spring is a coil",
        "Preserve the prismatic guide and constant force",
        "Add no-vis diagnostics for displacement, exact displacement, error, velocity, spring length, and spring force",
    ) + "\n\nTargeted repair:\n- Replace rod-like spring visuals with `ChVisualShapeSpring` attached to the `ChLinkTSDA`.\n- Keep the `ChLinkLockPrismatic` guide so only the x coordinate moves.\n- Preserve `LENGTH=0.5`, `MASS=1.6`, `STIFFNESS=4000`, damping ratio `0.05`, `FORCE=80`, `u0=-0.08`, and `v0=1.0`.\n- Implement the closed-form underdamped reference solution.\n- In `--no-vis`, print displacement, exact displacement, error, velocity, spring length, and spring force.", metadata))
    return records


def three_springs_records() -> list[dict]:
    code = (MANUAL_DIR / "three_springs_distance_curated.py").read_text(encoding="utf-8")
    title = "three-anchor mass with one distance constraint and two springs"
    summary = "one small mass connected to three fixed anchors: one exact ChLinkDistance to the origin and two coil ChLinkTSDA spring-dampers, driven by a constant horizontal force."
    constants = {"LENGTH": 0.1, "MASS": 2.5, "STIFFNESS": 4000.0, "DAMPING": 20.0, "FORCE": 10.0, "STEP": 0.001}
    diagnostics = ["mass_position", "distance", "distance_error", "spring_lengths", "spring_forces"]
    metadata = {
        "source_file": "pychrono_demos/ports/three_anchor_distance_plus_springs.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChLinkTSDA", "ChVisualShapeSegment", "ChVisualShapeSpring", "ChForce", "ChFunctionConst", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_rewrite", "validated_no_vis": True, "validation_note": "0.05 s no-vis run printed distance_error near 2.8e-08 and two spring forces"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "anchor0", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0]},
            {"name": "anchor1", "api": "ChBodyEasySphere", "fixed": True, "position": [0.1, 0.1, 0]},
            {"name": "anchor2", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0.1, 0.1]},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 2.5, "position": [0, 0.1, 0]},
        ],
        "links": [
            {"name": "distance", "api": "ChLinkDistance", "between": ["mass", "anchor0"], "distance": 0.1, "visual": "red segment"},
            {"name": "spring1", "api": "ChLinkTSDA", "between": ["mass", "anchor1"], "rest_length": 0.1, "stiffness": 4000.0, "damping": 20.0, "visual": "coil"},
            {"name": "spring2", "api": "ChLinkTSDA", "between": ["mass", "anchor2"], "rest_length": 0.1, "stiffness": 4000.0, "damping": 20.0, "visual": "coil"},
        ],
        "loads": [{"api": "ChForce", "body": "mass", "Fx": 10.0}],
        "validation": {"equations": ["|p_mass-p_anchor0|=L", "F_s=-k(x-L0)-c*v"], "diagnostics": diagnostics},
    }
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    prefix = "pychrono_manual_gold_v2_000012"
    weak_prompt = "Can you make a PyChrono demo where one mass is tied to three anchors: one exact distance constraint and two visible coil spring-dampers, with a horizontal force and a no-vis check of constraint error and spring forces?"
    precise_prompt = "Write a PyChrono demo with LENGTH=0.1, MASS=2.5, two TSDA springs k=4000/c=20, one ChLinkDistance of length 0.1 to the origin, anchors at [0,0,0], [0.1,0.1,0], [0,0.1,0.1], Fx=10, dt=0.001, and no-vis distance/spring diagnostics."
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono mixed constraint graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as one mass connected to three anchors",
            "Distinguish the exact ChLinkDistance from the two ChLinkTSDA spring-dampers",
            "Keep the distance link as a red segment and springs as coils",
            "Use |p_mass-p_anchor0|=L and spring force as checks",
            "Ask for no-vis diagnostics on distance error and both spring forces",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono mixed constraint graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve all three anchor coordinates and the mass start position",
            "Keep LENGTH=0.1, MASS=2.5, K=4000, D=20, FORCE=10, and STEP=0.001",
            "Specify one exact distance constraint and two spring-damper connectors",
            "Require segment visual for the distance link and coil visuals for the springs",
            "Request distance_error, spring lengths, and spring forces",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need a PyChrono object graph for a point mass connected to three anchors, with one hard distance constraint and two spring-dampers. Can you outline it?", think(
            "Use ChSystemNSC with zero gravity",
            "Create three fixed anchor spheres and one dynamic mass sphere",
            "Use ChLinkDistance for the exact length to anchor0",
            "Use two ChLinkTSDA spring-dampers to anchor1 and anchor2 with coil visuals",
            "Add a constant x force and diagnostics for distance error plus spring forces",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for a mass at [0,0.1,0] connected to anchors [0,0,0], [0.1,0.1,0], [0,0.1,0.1] using one ChLinkDistance L=0.1 and two ChLinkTSDA springs k=4000 c=20, plus Fx=10 and no-vis diagnostics.", think(
            "Map each anchor and the mass to visible sphere bodies",
            "Attach the exact distance constraint only to anchor0",
            "Attach TSDA springs only to anchor1 and anchor2",
            "Keep visual styles distinct: red segment for distance, coils for springs",
            "Expose positions, distance_error, spring lengths, and spring forces",
        ) + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with no gravity and three fixed anchor spheres",
            "Create the dynamic mass at [0,L,0]",
            "Add ChLinkDistance from the mass to anchor0 and visualize it as a red segment",
            "Add two ChLinkTSDA spring-dampers to anchor1 and anchor2 with ChVisualShapeSpring coils",
            "Apply constant Fx to the mass",
            "Print mass position, distance_error, spring lengths, and spring forces in --no-vis",
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe exact distance constraint and the two spring-dampers are deliberately separate APIs, so the diagnostics report both constraint error and spring forces.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A three-anchor spring record models all three connectors as springs, but one should be an exact distance constraint. How should I repair it?", think(
        "Keep the intended one-mass three-anchor mechanism",
        "Use ChLinkDistance for the anchor0 connector so |p_mass-p_anchor0|=L is enforced",
        "Use ChLinkTSDA only for the other two connectors",
        "Render the distance constraint as a segment and the springs as coils",
        "Verify with distance_error and the two spring forces in --no-vis",
    ) + "\n\nTargeted repair:\n- Replace the first spring with `ChLinkDistance` initialized to length `LENGTH=0.1`.\n- Keep the other two connectors as `ChLinkTSDA` with `STIFFNESS=4000` and `DAMPING=20`.\n- Add a red segment visual to the distance link and coil visuals to both TSDA springs.\n- Preserve the anchor coordinates and the constant `Fx=10` load.\n- In `--no-vis`, print mass position, distance, distance error, both spring lengths, and both spring forces.", metadata))
    return records


def main() -> int:
    cart = oscillator_records("cartesian")
    coord = oscillator_records("coordinate")
    three = three_springs_records()
    write_jsonl(MANUAL_DIR / "cartesian_spring_damper_records.jsonl", cart)
    write_jsonl(MANUAL_DIR / "coordinate_spring_damper_records.jsonl", coord)
    write_jsonl(MANUAL_DIR / "three_springs_distance_records.jsonl", three)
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
        MANUAL_DIR / "cartesian_spring_damper_records.jsonl",
        MANUAL_DIR / "coordinate_spring_damper_records.jsonl",
        MANUAL_DIR / "three_springs_distance_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(cart)+len(coord)+len(three)} new records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
