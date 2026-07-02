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
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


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


def tsda_pair_records() -> list[dict]:
    code = (MANUAL_DIR / "stock_tsda_pair_curated.py").read_text(encoding="utf-8")
    title = "paired TSDA built-in versus ForceFunctor demo"
    summary = "two side-by-side zero-gravity bodies suspended from fixed anchors by identical linear TSDA laws, one using built-in coefficients and one using a custom ForceFunctor."
    constants = {"REST_LENGTH": 1.5, "SPRING_COEF": 50.0, "DAMPING_COEF": 1.0, "MASS": 1.0, "STEP": 0.001}
    diagnostics = ["lengths", "velocities", "forces", "force_delta", "body_y", "body_vy"]
    metadata = {
        "source_file": "pychrono_demos/mbs/misc/tsda_builtin_vs_force_functor.py",
        "source_group": "stock_mbs_examples",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeBox", "ChVisualShapeSphere", "ChLinkTSDA", "ChVisualShapeSpring", "ForceFunctor", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis run printed equal lengths/forces and force_delta=0"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "two anchor spheres at x=-1 and x=+1"},
            {"name": "built_in_body", "api": "ChBody", "mass": 1.0, "initial_position": [-1, -3, 0], "visual": "red box"},
            {"name": "functor_body", "api": "ChBody", "mass": 1.0, "initial_position": [1, -3, 0], "visual": "blue box"},
        ],
        "links": [
            {"name": "built_in_tsda", "api": "ChLinkTSDA", "rest_length": 1.5, "stiffness": 50.0, "damping": 1.0, "visual": "red coil"},
            {"name": "functor_tsda", "api": "ChLinkTSDA", "rest_length": 1.5, "force_functor": "F=-k*(length-L0)-c*velocity", "visual": "blue coil"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equation": "F=-k*(length-L0)-c*v", "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono demo comparing a normal linear TSDA spring-damper against the same law implemented with a custom ForceFunctor?"
    precise_prompt = "Write a PyChrono TSDA comparison with two bodies at x=-1 and x=+1, rest length 1.5, k=50, c=1, mass=1, zero gravity, one built-in coefficient spring, one custom ForceFunctor spring, coil visuals, dt=0.001, and no-vis force_delta diagnostics."
    prefix = "pychrono_manual_gold_v2_000021"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono TSDA comparison graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a pairwise comparison of two equivalent TSDA force implementations",
            "Translate ForceFunctor as a custom spring law while preserving the same F=-k*dx-c*v equation",
            "Mention side-by-side bodies and coil visuals so the comparison is inspectable",
            "Use force_delta as the headless equality check",
            "Ask for no-vis output with lengths, velocities, forces, and body motion",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono TSDA comparison graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve rest length 1.5, k=50, c=1, mass 1, and zero gravity",
            "Require one ChLinkTSDA using SetSpringCoefficient and SetDampingCoefficient",
            "Require the second ChLinkTSDA to use a ForceFunctor with the same linear law",
            "Keep both springs rendered as coils rather than rods",
            "Request force_delta and body y/vy diagnostics",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want an API graph for checking that a custom TSDA ForceFunctor matches the built-in linear spring-damper behavior. What objects should I use?", think(
            "Use a zero-gravity ChSystemNSC",
            "Create fixed ground with two anchor markers and two dynamic box bodies",
            "Use one ChLinkTSDA with built-in stiffness/damping",
            "Use one ChLinkTSDA with a ForceFunctor implementing F=-k*(length-L0)-c*v",
            "Validate by comparing both link forces and lengths",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for two zero-gravity TSDA bodies: anchors at x=-1/+1, bodies at y=-3, L0=1.5, k=50, c=1, one built-in coefficient spring, one ForceFunctor spring, coil visuals, and no-vis force_delta check.", think(
            "Map the red and blue bodies to separate ChBody objects with box visuals",
            "Attach both links between each body and the corresponding ground anchor point",
            "Represent ForceFunctor explicitly with the same linear spring equation",
            "Keep rest length and coefficients in graph parameters",
            "Expose lengths, velocities, forces, force_delta, y, and vy diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        precision_step = (
            "For the precise request, keep rest length 1.5, k=50, c=1, mass=1, and dt=0.001 in top-level constants"
            if strength == "precise"
            else "For the weak request, choose the stock comparison constants and make the equality check easy to read"
        )
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity disabled and a fixed ground body",
            "Create two visible box bodies at symmetric anchor locations",
            "Configure the left ChLinkTSDA with rest length, stiffness, and damping coefficients",
            "Configure the right ChLinkTSDA with LinearTsdaFunctor.evaluate returning F=-k*(length-L0)-c*v",
            "Attach ChVisualShapeSpring coils to both links",
            "In --no-vis, print both lengths, velocities, forces, force_delta, y, and vy",
            "Use the same build_system() for viewer and validation",
            precision_step,
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe useful check is `force_delta`: it should stay near zero because both spring laws are intentionally identical.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A TSDA training example says it compares a ForceFunctor with the built-in spring law, but the two links use different formulas and one spring is drawn as a straight rod. How should I repair it?", think(
        "Keep the intended side-by-side TSDA comparison",
        "Use the same linear equation F=-k*(length-L0)-c*v for built-in and functor paths",
        "Set built-in stiffness/damping coefficients on the first link",
        "Register a ForceFunctor with the same constants on the second link",
        "Render both links as ChVisualShapeSpring coils",
        "Validate with force_delta, length, and velocity diagnostics",
    ) + "\n\nTargeted repair:\n- Keep two separate `ChLinkTSDA` links, one coefficient-based and one functor-based.\n- Use the same `REST_LENGTH=1.5`, `SPRING_COEF=50`, and `DAMPING_COEF=1` in both equations.\n- Attach `ChVisualShapeSpring` to both links; do not use a rod for either spring.\n- In `--no-vis`, print both forces and `force_delta = built_in_force - functor_force`.\n- Reject the example if `force_delta` is not near zero for the symmetric setup.", metadata))
    return records


def seismic_records() -> list[dict]:
    code = (MANUAL_DIR / "seismic_isolation_curated.py").read_text(encoding="utf-8")
    title = "seismic isolation stiffness-damping comparison"
    summary = "two structures ride on identical sinusoidal base motion; the red structure uses a stiff isolator and the blue structure uses a softer, more damped isolator."
    constants = {"AMP": 0.35, "FREQ": 1.15, "ANCHOR_LENGTH": 0.75, "STRUCTURE_MASS": 10.0, "STIFF_K": 700.0, "STIFF_C": 7.0, "ISOLATED_K": 75.0, "ISOLATED_C": 18.0, "STEP": 0.001}
    diagnostics = ["base", "stiff_drift", "isolated_drift", "peak_drift", "spring_lengths", "spring_forces"]
    metadata = {
        "source_file": "pychrono_demos/meaningful/seismic_isolation.py",
        "source_group": "meaningful_demos",
        "domain": "vibration_isolation",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_002",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.05 s no-vis passed; 0.5 s check shows lower isolated peak drift than stiff peak drift"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "base_motion": {"equation": "x_base=A*sin(2*pi*f*t)", "amplitude": 0.35, "frequency": 1.15},
        "bodies": [
            {"name": "stiff_base", "api": "ChBody", "fixed": True, "visual": "gray moving foundation"},
            {"name": "isolated_base", "api": "ChBody", "fixed": True, "visual": "gray moving foundation"},
            {"name": "stiff_structure", "api": "ChBodyEasyBox", "mass": 10.0, "visual": "red tower"},
            {"name": "isolated_structure", "api": "ChBodyEasyBox", "mass": 10.0, "visual": "blue tower"},
        ],
        "links": [
            {"name": "stiff_isolator", "api": "ChLinkTSDA", "rest_length": 0.75, "stiffness": 700.0, "damping": 7.0, "visual": "red coil"},
            {"name": "soft_isolator", "api": "ChLinkTSDA", "rest_length": 0.75, "stiffness": 75.0, "damping": 18.0, "visual": "blue coil"},
        ],
        "simulation": {"step": 0.001, "short_validation_duration": 0.05},
        "validation": {"equations": ["drift = x_structure - x_base", "x_base=A*sin(omega*t)"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono seismic-isolation comparison with one stiff structure and one softer isolated structure on the same shaking base input?"
    precise_prompt = "Write a PyChrono seismic isolation demo with base motion x=0.35*sin(2*pi*1.15*t), mass 10 structures, stiff isolator k=700 c=7, isolated spring k=75 c=18, rest length 0.75, coil visuals, dt=0.001, and no-vis drift/peak/spring-force diagnostics."
    prefix = "pychrono_manual_gold_v2_000022"
    records = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono seismic-isolation graph into a natural user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Read the graph as a side-by-side vibration isolation comparison",
            "Translate sinusoidal base motion into user-facing earthquake/shaker language",
            "Distinguish the stiff red structure from the soft, damped isolated blue structure",
            "Keep TSDA coil visuals and moving foundation visuals in the request",
            "Ask for drift and peak-drift no-vis diagnostics",
        ) + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono seismic-isolation graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think(
            "Preserve A=0.35, f=1.15, mass=10, rest length 0.75, and dt=0.001",
            "Specify k/c pairs for the stiff and isolated rows",
            "Require both bases to receive identical sinusoidal displacement and velocity",
            "Keep spring forces and lengths available for validation",
            "Request stiff_drift, isolated_drift, peak_drift, and spring_force diagnostics",
        ) + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need an API graph for a simple earthquake-isolation demo: two structures on shaking bases, one stiff and one isolated. What PyChrono objects should I use?", think(
            "Use ChSystemNSC with zero gravity for a horizontal vibration model",
            "Create two fixed moving base bodies and two dynamic structure boxes",
            "Drive each base with x=A*sin(omega*t) and matching velocity",
            "Connect each structure to its base with ChLinkTSDA and coil visuals",
            "Validate drift and peak drift for both structures",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono graph for a seismic isolation comparison: base x=0.35*sin(2*pi*1.15*t), two 10 kg structures, TSDA k/c=(700,7) and (75,18), rest length 0.75, visible coils, and no-vis drift/force diagnostics.", think(
            "Map fixed base bodies, dynamic structures, and TSDA isolators explicitly",
            "Represent the base motion equation and its velocity derivative",
            "Use different k/c values for the stiff and isolated cases",
            "Keep the same input base motion for both cases",
            "Expose drift, peak drift, spring length, and spring force diagnostics",
        ) + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        precision_step = (
            "For the precise request, preserve A=0.35, f=1.15, mass=10, k/c pairs, rest length 0.75, and dt=0.001"
            if strength == "precise"
            else "For the weak request, choose stable illustrative seismic-isolation defaults and report the comparison metrics"
        )
        records.append(record(prefix, idx, "nl2code", strength, prompt, think(
            "Build ChSystemNSC with gravity disabled for horizontal base excitation",
            "Create two fixed base bodies with visible foundation geometry",
            "Create red and blue dynamic structure boxes with equal mass",
            "Connect each structure to its base using ChLinkTSDA with the requested k/c values and coil visuals",
            "Update both base positions and velocities from x=A*sin(omega*t) before stepping",
            "Print current drift, peak drift, spring lengths, and spring forces in --no-vis",
            "Use the same build_system() for visual and headless runs",
            precision_step,
        ) + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe no-vis output is tied to the engineering question: whether the softer, damped isolation row reduces peak drift relative to the stiff row.", metadata))
    records.append(record(prefix, 7, "repair", "mixed", "A seismic-isolation example only animates the bases visually and never sets base velocity, so the spring response is inconsistent and there is no drift check. How should I repair it?", think(
        "Keep the intended two-row seismic isolation comparison",
        "Move both base bodies with x=A*sin(omega*t) and set matching x velocity",
        "Use ChLinkTSDA isolators with different stiffness/damping values",
        "Render both isolators as coil springs",
        "Validate by printing structure-base drift, peak drift, spring length, and spring force",
    ) + "\n\nTargeted repair:\n- Update each base with both `SetPos` and `SetPosDt` using `x=A*sin(omega*t)` and `vx=A*omega*cos(omega*t)`.\n- Keep one stiff TSDA row `(k=700,c=7)` and one isolated row `(k=75,c=18)`.\n- Attach `ChVisualShapeSpring` to both links so the isolators are visible as coils.\n- Compute `drift = structure.x - base.x` for both rows.\n- In `--no-vis`, print current drift, peak drift, spring lengths, and spring forces.", metadata))
    return records


def main() -> int:
    groups = [
        ("stock_tsda_pair_records.jsonl", tsda_pair_records()),
        ("seismic_isolation_records.jsonl", seismic_records()),
    ]
    all_records = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        all_records.extend(rows)
    write_jsonl(BATCH_PATH, all_records)
    print(f"wrote {len(all_records)} batch 002 records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
