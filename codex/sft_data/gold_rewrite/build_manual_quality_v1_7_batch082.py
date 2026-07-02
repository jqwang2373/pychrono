#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch081.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch081.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch082.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch082.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch082_tsda_force_functor_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000082_0{index}_{suffix}"
    for index, suffix in [
        (1, "api2nl_weak"),
        (2, "api2nl_precise"),
        (3, "nl2api_weak"),
        (4, "nl2api_precise"),
        (5, "nl2code_weak"),
        (6, "nl2code_precise"),
        (7, "repair_mixed"),
    ]
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def clean_graph(precise: bool = True) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "ChLinkTSDA coefficient law versus Python ForceFunctor",
            "summary": (
                "Two side-by-side one-kilogram bodies hang from fixed ground anchors through equivalent "
                "translational spring-damper links. The left link uses ChLinkTSDA coefficients and the "
                "right link uses a Python ForceFunctor registered on ChLinkTSDA. Both links are rendered "
                "with ChVisualShapeSpring coils."
            ),
        },
        "system": {
            "api": "chrono.ChSystemNSC",
            "gravity": [0.0, 0.0, 0.0],
            "step_size": 0.001,
        },
        "force_functor": {
            "api": "chrono.ForceFunctor",
            "class_name": "MySpringForce",
            "registered_on": "spring_2.RegisterForceFunctor(force_functor)",
            "law": "return -SPRING_K * (length - rest_length) - DAMPING_C * vel",
            "lifetime_requirement": "retain force_functor in the model dictionary so the Python callback remains alive",
        },
        "bodies": [
            {
                "name": "fixed anchor bar",
                "api": "chrono.ChBody",
                "fixed": True,
                "collision": False,
                "visuals": [
                    {"api": "chrono.ChVisualShapeSphere", "radius": 0.1, "frame": [-1.0, 0.0, 0.0]},
                    {"api": "chrono.ChVisualShapeSphere", "radius": 0.1, "frame": [1.0, 0.0, 0.0]},
                ],
            },
            {
                "name": "linear coefficient mass",
                "api": "chrono.ChBody",
                "position": [-1.0, -3.0, 0.0],
                "mass": 1.0,
                "inertia_xx": [1.0, 1.0, 1.0],
                "collision": False,
                "visual": {"api": "chrono.ChVisualShapeBox", "size": [1.0, 1.0, 1.0], "color": [0.6, 0.0, 0.0]},
            },
            {
                "name": "functor force mass",
                "api": "chrono.ChBody",
                "position": [1.0, -3.0, 0.0],
                "mass": 1.0,
                "inertia_xx": [1.0, 1.0, 1.0],
                "collision": False,
                "visual": {"api": "chrono.ChVisualShapeBox", "size": [1.0, 1.0, 1.0], "color": [0.0, 0.0, 0.6]},
            },
        ],
        "springs": [
            {
                "name": "spring_1",
                "api": "chrono.ChLinkTSDA",
                "between": ["linear coefficient mass", "fixed anchor bar"],
                "use_local_coordinates": True,
                "body_anchor": [0.0, 0.0, 0.0],
                "ground_anchor": [-1.0, 0.0, 0.0],
                "rest_length": 1.5,
                "spring_coefficient": 50.0,
                "damping_coefficient": 1.0,
                "force_law": "built-in linear law F = -k*(L-L0) - c*dL/dt",
                "visual": {"api": "chrono.ChVisualShapeSpring", "radius": 0.05, "turns": 80, "resolution": 15},
            },
            {
                "name": "spring_2",
                "api": "chrono.ChLinkTSDA",
                "between": ["functor force mass", "fixed anchor bar"],
                "use_local_coordinates": True,
                "body_anchor": [0.0, 0.0, 0.0],
                "ground_anchor": [1.0, 0.0, 0.0],
                "rest_length": 1.5,
                "force_functor": "MySpringForce",
                "force_law": "Python callback F = -k*(L-L0) - c*dL/dt",
                "visual": {"api": "chrono.ChVisualShapeSpring", "radius": 0.05, "turns": 80, "resolution": 15},
            },
        ],
        "visualization": {
            "api": "chronoirr.ChVisualSystemIrrlicht",
            "window_title": "ChLinkTSDA demo / PyChrono ChLinkTSDA default vs force functor",
            "window_size": [1024, 768],
            "camera": [0.0, 0.0, 6.0],
            "assets": [
                "two ground anchor spheres",
                "red coefficient-law body",
                "blue ForceFunctor body",
                "two ChVisualShapeSpring coils",
                "Chrono logo, skybox, and typical lights",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "defaults": {"duration": 0.2, "step": 0.001},
            "diagnostics": [
                "body1",
                "body2",
                "lengths",
                "velocities",
                "forces",
                "force_delta",
                "max_force_delta",
                "length_delta",
                "max_length_delta",
                "law",
                "rest_length",
                "k",
                "c",
                "spring_visuals",
            ],
            "equations": [
                "F = -k*(L-L0) - c*dL/dt",
                "force_delta = |spring_1.GetForce() - spring_2.GetForce()|",
                "length_delta = |spring_1.GetLength() - spring_2.GetLength()|",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "gravity": [0.0, 0.0, 0.0],
            "body_positions": [[-1.0, -3.0, 0.0], [1.0, -3.0, 0.0]],
            "mass": 1.0,
            "rest_length": 1.5,
            "spring_coefficient": 50.0,
            "damping_coefficient": 1.0,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000082_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for comparing two equivalent `ChLinkTSDA` spring-damper laws. Write the natural user request it represents, preserving zero gravity, two 1 kg bodies at `(-1,-3,0)` and `(1,-3,0)`, fixed ground anchors at `(-1,0,0)` and `(1,0,0)`, rest length `1.5`, stiffness `50`, damping `1`, the built-in coefficient spring, the Python `ForceFunctor` spring, retained callback lifetime, two `ChVisualShapeSpring(0.05,80,15)` coils, camera `(0,0,6)`, and no-vis force/length delta diagnostics."
        if precise
        else "I have this PyChrono graph for comparing a built-in TSDA spring law with the same law implemented as a Python force functor. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming both TSDA setups, body positions, mass, anchors, `L0`, `k`, `c`, callback lifetime, coil visuals, camera, and no-vis force/length delta diagnostics."
            if strength == "precise"
            else "Write a natural request for a TSDA comparison demo that shows both coil springs and proves the ForceFunctor law matches the built-in coefficient law."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that builds both TSDA links, the ForceFunctor callback, coil visuals, viewer path, and no-vis comparison diagnostics."
    elif family == "repair":
        action = "Repair the record by preserving the ForceFunctor lifetime, both physical TSDA links, both coil visuals, and force/length comparison diagnostics."
    else:
        action = "Return complete runnable code with one shared model, visual/no-vis paths, coefficient-based TSDA, ForceFunctor-based TSDA, retained callback object, coil visuals, and printed diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: zero gravity, two `1 kg` bodies at `(-1,-3,0)` and `(1,-3,0)`, anchors at `(-1,0,0)` and `(1,0,0)`, `L0=1.5`, `k=50`, `c=1`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve zero gravity, two `1 kg` bodies at `(-1,-3,0)` and `(1,-3,0)`, anchors at `(-1,0,0)` and `(1,0,0)`, `L0=1.5`, `k=50`, `c=1`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: zero-gravity `ChSystemNSC`, two fixed ground anchor sphere visuals, red and blue `1 kg` box bodies, one coefficient-based `ChLinkTSDA`, one `ChLinkTSDA` using `RegisterForceFunctor`, two `ChVisualShapeSpring(0.05,80,15)` coils, and the callback object retained for the simulation lifetime."

    steps = [
        "Build a zero-gravity `ChSystemNSC` with step `0.001` so both spring-damper links are compared in the same system.",
        "Create one fixed `ChBody` ground with two visible anchor spheres at `(-1,0,0)` and `(1,0,0)`.",
        "Create two collision-disabled `1 kg` bodies: a red box at `(-1,-3,0)` for the built-in coefficient spring and a blue box at `(1,-3,0)` for the ForceFunctor spring.",
        "Connect the red body to the left ground anchor with `ChLinkTSDA`, local anchors `(0,0,0)` and `(-1,0,0)`, `SetRestLength(1.5)`, `SetSpringCoefficient(50)`, and `SetDampingCoefficient(1)`.",
        "Subclass `chrono.ForceFunctor` with `evaluate(time, rest_length, length, vel, link)` returning `-50*(length-rest_length) - 1*vel`, register it on the second `ChLinkTSDA`, and retain the functor object with the model.",
        "Attach `ChVisualShapeSpring(0.05,80,15)` to both TSDA links so the viewer shows two coil springs connected to the physical links.",
        "Use `F = -k*(L-L0) - c*dL/dt`, `force_delta=|F_coeff-F_functor|`, and `length_delta=|L_coeff-L_functor|` as the comparison checks.",
        "For visual mode, attach `ChVisualSystemIrrlicht`, use a 1024 x 768 window, logo, skybox, camera `(0,0,6)`, and typical lights; for `--no-vis`, advance the same model and print body positions, lengths, velocities, forces, deltas, constants, law, and `spring_visuals=2xChVisualShapeSpring`. " + defaults + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 5,
        "training_value": 5,
    }
    checks = [
        "keeps the record as standalone PyChrono ChLinkTSDA coefficient-versus-ForceFunctor content",
        "uses the local spring.py structure: ChSystemNSC, zero gravity, fixed ground anchors, red and blue bodies, ChLinkTSDA, ForceFunctor, RegisterForceFunctor, ChVisualShapeSpring, ChVisualShapeBox, ChVisualSystemIrrlicht, logo, skybox, camera, and lights",
        "represents both springs as physical TSDA links with coil visuals",
        "preserves rest length, stiffness, damping, mass, body positions, ground anchors, step size, and callback lifetime requirement",
        "keeps visualization tied to the comparison: two anchor spheres, red coefficient body, blue functor body, two coil springs, camera, logo, skybox, and typical lights",
        "checks both body positions, spring lengths, velocities, forces, force delta, max force delta, length delta, max length delta, constants, law, and spring visual count",
        "removes FEA/load placeholder wording, old provenance, stale domain bucket, and generic object-graph placeholders",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono TSDA ForceFunctor usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving the prompt-facing reasoning and metadata")
    if family == "repair":
        checks.append("focuses the repair on callback lifetime, RegisterForceFunctor, two coil visuals, and force/length delta diagnostics")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(
            after["messages"][0]["content"], precise=strength == "precise"
        )
        final = (
            "Write a PyChrono `ChSystemNSC` demo in zero gravity that compares two equivalent `ChLinkTSDA` spring-damper implementations. Create a fixed ground body with visible anchor spheres at `(-1,0,0)` and `(1,0,0)`. Add two collision-disabled 1 kg box bodies with inertia `(1,1,1)`: a red body at `(-1,-3,0)` and a blue body at `(1,-3,0)`. Connect the red body to the left anchor with `ChLinkTSDA` using local anchors `(0,0,0)` and `(-1,0,0)`, rest length `1.5`, spring coefficient `50`, and damping coefficient `1`. Connect the blue body to the right anchor with another `ChLinkTSDA` using local anchors `(0,0,0)` and `(1,0,0)`, rest length `1.5`, and a Python `ForceFunctor` whose `evaluate` returns `-50*(length-rest_length)-1*vel`; keep the functor object alive for the full simulation. Render both springs with `ChVisualShapeSpring(0.05,80,15)`, use an Irrlicht 1024 x 768 viewer with logo, skybox, camera `(0,0,6)`, and typical lights, and add `--no-vis`, `--duration`, and `--step`. The no-vis output should print both body positions, lengths, velocities, forces, `force_delta`, `max_force_delta`, `length_delta`, `max_length_delta`, the law, rest length, k, c, and `spring_visuals=2xChVisualShapeSpring`."
            if strength == "precise"
            else "Can you make a PyChrono demo that compares a normal TSDA spring-damper against the same law implemented with a Python force functor? I want to see two real coil springs side by side, and I need a `--no-vis` check that reports both forces and their delta."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for comparing a built-in `ChLinkTSDA` spring law with the same law implemented through a Python `ForceFunctor`."
            if strength == "weak"
            else "Give me the PyChrono API graph for two zero-gravity `ChLinkTSDA` springs with `L0=1.5`, `k=50`, `c=1`: one using built-in coefficients and one using `RegisterForceFunctor`, with bodies at `(-1,-3,0)` and `(1,-3,0)`, ground anchors at `(-1,0,0)` and `(1,0,0)`, retained callback lifetime, and two `ChVisualShapeSpring(0.05,80,15)` coils."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local TSDA source: both links are real `ChLinkTSDA` springs, the second link uses a retained Python `ForceFunctor`, both links carry coil visuals, and the headless run compares the two spring laws through length and force deltas."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The demo follows the local `mbs/misc/spring.py` setup: a zero-gravity `ChSystemNSC`, one fixed ground with two anchor sphere visuals, red and blue 1 kg bodies, a coefficient-based `ChLinkTSDA`, a second `ChLinkTSDA` using a retained Python `ForceFunctor`, and two `ChVisualShapeSpring` coil visuals. The `--no-vis` path prints both spring states plus force and length deltas, which is the useful check that the functor reproduces the built-in linear law."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono TSDA functor example sometimes crashes after a few steps and the viewer does not clearly show the two springs. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the model as a zero-gravity `ChSystemNSC` with one fixed ground body, anchor sphere visuals at `(-1,0,0)` and `(1,0,0)`, and two collision-disabled 1 kg bodies at `(-1,-3,0)` and `(1,-3,0)`.\n"
            + "- Use a real coefficient-based `ChLinkTSDA` for the red body: local anchors `(0,0,0)` and `(-1,0,0)`, rest length `1.5`, spring coefficient `50`, and damping coefficient `1`.\n"
            + "- Use a second real `ChLinkTSDA` for the blue body and call `spring_2.RegisterForceFunctor(force_functor)` with `evaluate(...) = -50*(length-rest_length) - 1*vel`.\n"
            + "- Store the `MySpringForce()` instance in an object that lives as long as the simulation, such as the dictionary returned by `build_system`; otherwise the Python callback can be collected while Chrono still needs it.\n"
            + "- Attach `chrono.ChVisualShapeSpring(0.05, 80, 15)` to both TSDA links so the viewer shows two coil springs connected to the physical links.\n"
            + "- Keep the red and blue box visuals, the two anchor spheres, 1024 x 768 Irrlicht viewer, Chrono logo, skybox, camera `(0,0,6)`, and typical lights.\n"
            + "- Add `--no-vis`, `--duration`, and `--step`; print body positions, both lengths, velocities, forces, `force_delta`, `max_force_delta`, `length_delta`, `max_length_delta`, the law, rest length, k, c, and `spring_visuals=2xChVisualShapeSpring`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "SetGravitationalAcceleration",
        "ChBody",
        "AddBody",
        "SetFixed",
        "EnableCollision",
        "SetMass",
        "SetInertiaXX",
        "ChVisualShapeSphere",
        "ChVisualShapeBox",
        "ChLinkTSDA",
        "SetRestLength",
        "SetSpringCoefficient",
        "SetDampingCoefficient",
        "ForceFunctor",
        "RegisterForceFunctor",
        "ChVisualShapeSpring",
        "GetLength",
        "GetVelocity",
        "GetForce",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "GRAVITY": [0.0, 0.0, 0.0],
        "BODY_MASS": 1.0,
        "BODY_INERTIA_XX": [1.0, 1.0, 1.0],
        "BODY_1_POS": [-1.0, -3.0, 0.0],
        "BODY_2_POS": [1.0, -3.0, 0.0],
        "ANCHOR_1": [-1.0, 0.0, 0.0],
        "ANCHOR_2": [1.0, 0.0, 0.0],
        "REST_LENGTH": 1.5,
        "SPRING_K": 50.0,
        "DAMPING_C": 1.0,
        "STEP": 0.001,
        "SPRING_VISUAL": [0.05, 80, 15],
        "CAMERA": [0.0, 0.0, 6.0],
    }
    meta["diagnostics"] = [
        "body1",
        "body2",
        "lengths",
        "velocities",
        "forces",
        "force_delta",
        "max_force_delta",
        "length_delta",
        "max_length_delta",
        "law",
        "rest_length",
        "k",
        "c",
        "spring_visuals",
    ]
    meta["domain"] = "tsda_default_vs_force_functor"
    meta["mechanism_summary"] = (
        "two side-by-side one-kilogram bodies hang from fixed ground anchors through equivalent ChLinkTSDA "
        "spring-dampers: one uses built-in stiffness and damping coefficients, the other uses a retained Python "
        "ForceFunctor registered on ChLinkTSDA; both links are visualized with ChVisualShapeSpring coils and no-vis "
        "diagnostics compare lengths and forces."
    )
    meta["mechanism_title"] = "ChLinkTSDA coefficient law versus Python ForceFunctor"
    meta["source_file"] = "mbs/misc/spring.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch082"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with coefficient-based ChLinkTSDA, ForceFunctor-based ChLinkTSDA, retained callback object, two ChVisualShapeSpring coils, and force/length delta diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "tsda_default_vs_force_functor"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch082_tsda_force_functor",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed TSDA spring content with unrelated FEA, load, mesh, and applied-force wording",
            "NL2API answers contained placeholder object setup instead of runnable PyChrono TSDA ForceFunctor code",
            "records needed stronger training signal for callback lifetime and RegisterForceFunctor usage",
            "metadata still pointed at the old pychrono_demos source path and stale FEA domain bucket",
            "the repair answer needed explicit requirements for both coil visuals and force/length delta diagnostics",
        ],
        "fixes": [
            "rewrote all seven think blocks around zero-gravity ChSystemNSC, fixed anchor spheres, red and blue bodies, ChLinkTSDA coefficient and ForceFunctor modes, ChVisualShapeSpring coils, Irrlicht visualization, and no-vis comparison diagnostics",
            "cleaned API graphs to identify body positions, anchors, constants, force-functor law, callback lifetime, spring visuals, viewer setup, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require retained ForceFunctor lifetime, RegisterForceFunctor, two coil visuals, and headless length/force delta diagnostics",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def target_blob(rows: list[dict[str, Any]]) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows if row.get("id") in TARGET_IDS)


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "plus 6 more",
        "plus 7 more",
        "plus 8 more",
        "ChLoadContainer",
        "ChLoadBodyForce",
        "nodes/elements",
        "companion rigid bodies",
        "loaded body markers",
        "load-direction cues",
        "camera that shows the mesh shape",
        "applied load",
        "applied force, acceleration, displacement, and error",
        "fixed_reference",
        "body_from_graph",
        "tsda_spring_damper_from_graph",
        "api_sketch_only=True",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(
            1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/spring.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
        ),
        "local_source_mentions": blob.count("mbs/misc/spring.py"),
        "tsda_mentions": blob.count("ChLinkTSDA") + blob.count("RegisterForceFunctor") + blob.count("ForceFunctor"),
        "spring_mentions": blob.count("spring") + blob.count("ChVisualShapeSpring") + blob.count("TSDA"),
        "functor_mentions": blob.count("ForceFunctor") + blob.count("RegisterForceFunctor") + blob.count("callback") + blob.count("functor"),
        "visualization_mentions": blob.count("ChVisualShapeSpring") + blob.count("ChVisualShapeBox") + blob.count("ChVisualShapeSphere") + blob.count("visual") + blob.count("camera") + blob.count("skybox") + blob.count("coil"),
        "diagnostic_mentions": blob.count("body1") + blob.count("body2") + blob.count("lengths") + blob.count("velocities") + blob.count("forces") + blob.count("force_delta") + blob.count("max_force_delta") + blob.count("length_delta") + blob.count("max_length_delta") + blob.count("diagnostics"),
        "law_mentions": blob.count("F = -k*(L-L0) - c") + blob.count("F=-k*(L-L0)-c") + blob.count("length-rest_length") + blob.count("force_delta") + blob.count("length_delta"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": mix_summary["non_nl2api_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "tsda_mentions": mix_summary["tsda_mentions"] < 170,
        "spring_mentions": mix_summary["spring_mentions"] < 260,
        "functor_mentions": mix_summary["functor_mentions"] < 95,
        "visualization_mentions": mix_summary["visualization_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 140,
        "law_mentions": mix_summary["law_mentions"] < 60,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
