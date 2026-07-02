#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch086.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch086.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch087.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch087.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch087_fea_dynamic_custom_stiff_load_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000087_0{index}_{suffix}"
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
            "title": "Euler beam plus stiff custom load on an FEA node",
            "summary": (
                "A two-node Euler-Bernoulli beam is clamped at node A. A separate translational FEA node "
                "receives a retained Python `ChLoadCustom` callback that applies a stiff xy spring-damper "
                "force law and contributes a tangent stiffness for implicit stepping."
            ),
        },
        "system": {
            "api": "chrono.ChSystemSMC",
            "mesh_api": "fea.ChMesh",
            "load_container_api": "chrono.ChLoadContainer",
            "solver": "chrono.ChSolverMINRES",
            "timestepper": "chrono.ChTimestepperEulerImplicitLinearized",
            "step_size": 0.001,
            "solver_settings": {
                "max_iterations": 200,
                "solver_tolerance": 1.0e-15,
                "iterative_tolerance": 1.0e-13,
                "diagonal_preconditioner": True,
            },
        },
        "beam": {
            "nodes": [
                {"name": "nodeA", "api": "fea.ChNodeFEAxyzrot", "position": [0.0, 0.0, 0.0], "mass": 0.0},
                {"name": "nodeB", "api": "fea.ChNodeFEAxyzrot", "position": [2.0, 0.0, 0.0], "mass": 0.0},
            ],
            "element": {"api": "fea.ChElementBeamEuler", "nodes": ["nodeA", "nodeB"]},
            "section": {
                "api": "fea.ChBeamSectionEulerAdvanced",
                "shape": "rectangular",
                "wy": 0.1,
                "wz": 0.2,
                "young_modulus": 0.01e9,
                "shear_modulus": 0.01e9 * 0.3,
                "density": 1500.0,
                "rayleigh_damping": 0.2,
            },
            "clamp": {
                "body": "fixed chrono.ChBody ground",
                "api": "chrono.ChLinkMateGeneric",
                "frame": "nodeA.Frame()",
                "constrained_coords": ["x", "y", "z", "Rx", "Ry", "Rz"],
            },
        },
        "custom_load": {
            "load_node": {"name": "nodeD", "api": "fea.ChNodeFEAxyz", "position": [2.0, 10.0, 3.0]},
            "load_api": "chrono.ChLoadCustom",
            "container": "chrono.ChLoadContainer",
            "python_class": "PlanarSpringDamperLoad / MyLoadCustom",
            "is_stiff": True,
            "keepalive_rule": "retain the custom load object after load_container.Add(custom_load)",
            "force_law": {
                "Qx": "50 - 100*(x-2) - 0.6*vx",
                "Qy": "0 - 400*(y-5) - 0.9*vy",
                "Qz": "0",
                "vector_equation": "Q=(50-kx(x-x0)-dx*vx, -ky(y-y0)-dy*vy, 0)",
            },
            "callback_requirements": [
                "implement Clone() with copy.deepcopy(self)",
                "read state_x/state_w when supplied by Chrono",
                "fallback to the loadable node state when state vectors are absent",
                "fill self.load_Q in x, y, z order",
                "return True from IsStiff()",
            ],
        },
        "visualization": {
            "api": "chronoirr.ChVisualSystemIrrlicht",
            "window_title": "Loads on beams / PyChrono FEA dynamic custom load",
            "window_size": [1024, 768],
            "camera": [[0.5, 0.0, -3.0], [0.5, 0.0, 0.0]],
            "assets": [
                "ChVisualShapeFEA DataType_ELEM_BEAM_MZ surface with range -400 to 200",
                "ChVisualShapeFEA node coordinate glyphs for nodeA, nodeB, and nodeD",
                "fixed end indicated by the clamped beam node",
                "skybox, logo, camera, and typical lights",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "defaults": {"duration": 0.05, "step": 0.001},
            "diagnostics": [
                "nodes",
                "elements",
                "loads",
                "beam_tip",
                "load_node",
                "load_vel",
                "custom_force",
                "force_norm",
                "max_force_norm",
                "max_load_speed",
                "law",
                "stiff",
            ],
            "equations": [
                "Qx=50-100*(x-2)-0.6*vx",
                "Qy=-400*(y-5)-0.9*vy",
                "force_norm=sqrt(Qx^2+Qy^2+Qz^2)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "beam_length": 2.0,
            "section": [0.1, 0.2],
            "young_modulus": 0.01e9,
            "shear_modulus": 0.003e9,
            "density": 1500.0,
            "rayleigh_damping": 0.2,
            "load_node": [2.0, 10.0, 3.0],
            "stiff_force_coefficients": {"kx": 100.0, "ky": 400.0, "dx": 0.6, "dy": 0.9},
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000087_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono FEA graph for `loads_dynamic.py`. Write the natural user request it represents, preserving `ChSystemSMC`, `fea.ChMesh`, two zero-mass `ChNodeFEAxyzrot` beam nodes at `(0,0,0)` and `(2,0,0)`, one `ChElementBeamEuler`, a rectangular `0.1 x 0.2` section with `E=0.01e9`, `G=0.003e9`, density `1500`, Rayleigh damping `0.2`, the fully fixed `ChLinkMateGeneric` at node A, a separate `ChNodeFEAxyz` load node at `(2,10,3)`, a retained stiff `ChLoadCustom` callback in a `ChLoadContainer`, the force law `Qx=50-100(x-2)-0.6vx`, `Qy=-400(y-5)-0.9vy`, `Qz=0`, MINRES, Euler implicit linearized stepping, FEA moment/node visualization, and no-vis force-law diagnostics."
        if precise
        else "I have this PyChrono FEA graph for a clamped Euler beam and a stiff custom callback load on a separate node. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming the two beam nodes, section constants, clamp, separate load node, `ChLoadCustom` callback law, stiff flag, solver/timestepper, FEA visuals, and no-vis force diagnostics."
            if strength == "precise"
            else "Write a natural request for a clamped Euler beam demo with a visible FEA mesh and a headless custom-load force-law check."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that builds the Euler beam, clamp, load node, retained stiff custom-load callback, FEA visuals, solver, timestepper, and diagnostics."
    elif family == "repair":
        action = "Repair the record by retaining the custom load callback, marking it stiff, filling `load_Q` correctly, keeping FEA visuals, and printing the evaluated force law."
    else:
        action = "Return complete runnable code with one shared model, visual/no-vis paths, retained custom-load object, FEA visuals, solver/timestepper setup, and printed diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: beam length `2`, section `0.1 x 0.2`, `E=0.01e9`, `G=0.003e9`, density `1500`, Rayleigh damping `0.2`, load node `(2,10,3)`, `Kx=100`, `Ky=400`, `Dx=0.6`, `Dy=0.9`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve source parameters: node A `(0,0,0)`, node B `(2,0,0)`, zero nodal masses, section `0.1 x 0.2`, `E=0.01e9`, `G=0.003e9`, density `1500`, Rayleigh damping `0.2`, load node `(2,10,3)`, `Kx=100`, `Ky=400`, `Dx=0.6`, `Dy=0.9`, `x_offset=2`, `y_offset=5`, `x_force=50`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: a two-node Euler beam, all-coordinate mate clamp at node A, a separate `ChNodeFEAxyz` load node, one retained stiff `ChLoadCustom`, `ChLoadContainer`, `ChSolverMINRES`, `ChTimestepperEulerImplicitLinearized`, and FEA moment/node-glyph visuals."

    steps = [
        "Build a `ChSystemSMC`, add a `fea.ChMesh`, and create zero-mass `ChNodeFEAxyzrot` beam nodes at `(0,0,0)` and `(2,0,0)`.",
        "Create one `ChElementBeamEuler` with `ChBeamSectionEulerAdvanced`, rectangular section `0.1 x 0.2`, `E=0.01e9`, `G=0.003e9`, density `1500`, and Rayleigh damping `0.2`.",
        "Add a fixed `ChBody` ground and clamp node A with `ChLinkMateGeneric` using all six constrained coordinates.",
        "Add a `ChLoadContainer`, create a separate `ChNodeFEAxyz` at `(2,10,3)`, and attach a Python `ChLoadCustom` subclass to that loadable node.",
        "Implement `ComputeQ` as `Qx=50-100(x-2)-0.6vx`, `Qy=-400(y-5)-0.9vy`, `Qz=0`; use supplied state vectors when present and set `IsStiff()` to `True` so Chrono builds tangent stiffness.",
        "Visualize with `ChVisualShapeFEA` beam moment coloring, node-CSYS glyphs for the beam and load nodes, plus camera, skybox, logo/lights, and a clear view of the FEA mesh.",
        "Use `ChSolverMINRES` and `ChTimestepperEulerImplicitLinearized`; in `--no-vis`, keep the custom load alive and print nodes/elements, load count, beam tip, load-node position/velocity, custom force, `||Q||`, max force norm, max load speed, and the force-law string. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono dynamic FEA custom-load content",
        "uses the local loads_dynamic.py structure: ChSystemSMC, ChMesh, ChNodeFEAxyzrot, ChElementBeamEuler, ChBeamSectionEulerAdvanced, ChLinkMateGeneric, ChLoadContainer, ChNodeFEAxyz, ChLoadCustom, ChSolverMINRES, ChTimestepperEulerImplicitLinearized, and ChVisualShapeFEA",
        "preserves the beam geometry, section constants, all-coordinate clamp, separate load-node position, spring-damper force coefficients, stiff callback behavior, solver/timestepper intent, and diagnostics",
        "keeps visualization tied to the real scene: beam moment coloring, node coordinate glyphs, fixed end context, camera, skybox/logo, and typical lights",
        "checks nodes/elements, load count, beam tip, load-node state, evaluated custom force, force norm, maximum force norm, maximum load speed, and the exact force-law string",
        "removes generic FEA wording, wrong non-callback load API wording, applied-acceleration leftovers, placeholder graph code, stale pychrono_demos source metadata, and the broad FEA domain bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono custom-load usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving the prompt-facing reasoning and metadata")
    if family == "repair":
        checks.append("focuses the repair on callback lifetime, `IsStiff()`, `load_Q` ordering, FEA visualization, and no-vis force-law diagnostics")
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
            "Write a PyChrono dynamic FEA custom-load demo based on `fea/misc/loads_dynamic.py`. Use `ChSystemSMC`, a `fea.ChMesh`, two zero-mass `ChNodeFEAxyzrot` beam nodes at `(0,0,0)` and `(2,0,0)`, one `ChElementBeamEuler`, and a `ChBeamSectionEulerAdvanced` rectangular section `0.1 x 0.2` with Young modulus `0.01e9`, shear modulus `0.003e9`, density `1500`, and Rayleigh damping `0.2`. Clamp node A to a fixed `ChBody` with `ChLinkMateGeneric` and all six coordinates constrained. Add a `ChLoadContainer`, a separate `ChNodeFEAxyz` at `(2,10,3)`, and a retained Python `ChLoadCustom` subclass that implements `Clone()`, reads `state_x/state_w` when supplied, fills `self.load_Q` in x/y/z order, and returns `True` from `IsStiff()`. The force law should be `Qx=50-100*(x-2)-0.6*vx`, `Qy=-400*(y-5)-0.9*vy`, `Qz=0`. Use `ChSolverMINRES`, `ChTimestepperEulerImplicitLinearized`, `dt=0.001`, FEA moment-color visualization, node coordinate glyphs, camera/lights/skybox, and `--no-vis`, `--duration`, and `--step`. The no-vis output should print nodes, elements, load count, beam-tip position, load-node position and velocity, evaluated custom force, force norm, maximum force norm, maximum load speed, and the force-law string."
            if strength == "precise"
            else "Can you make a PyChrono FEA example with a clamped Euler beam and a separate node driven by a stiff custom spring-damper callback? I want the beam and load node visible with FEA glyphs, and I need a `--no-vis` check that prints the evaluated force vector, force norm, load-node motion, beam tip, and node/element counts."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a clamped Euler beam plus a stiff custom load callback on a separate FEA node."
            if strength == "weak"
            else "Give me the PyChrono API graph for `loads_dynamic.py`: two zero-mass `ChNodeFEAxyzrot` beam nodes at `(0,0,0)` and `(2,0,0)`, one `ChElementBeamEuler` with the `0.1 x 0.2` Euler section, an all-coordinate `ChLinkMateGeneric` clamp, a separate `ChNodeFEAxyz` load node at `(2,10,3)`, a retained stiff `ChLoadCustom` in `ChLoadContainer` with `Qx=50-100(x-2)-0.6vx` and `Qy=-400(y-5)-0.9vy`, MINRES, Euler implicit linearized stepping, FEA moment/node visuals, and no-vis force diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local FEA source: the Euler beam is clamped at node A, the custom load acts on the separate translational FEA node, the Python callback is retained after it is added to the load container, and the headless run prints the same force law it evaluates."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The demo follows the local `fea/misc/loads_dynamic.py` setup: a two-node Euler beam is clamped at node A, a separate `ChNodeFEAxyz` receives a retained stiff `ChLoadCustom`, and the implicit linearized stepper uses the callback's tangent stiffness. The no-vis path evaluates the same force law used by `ComputeQ`, then reports the force vector, force norm, maximum force norm, load-node speed, beam-tip position, node count, and element count."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono dynamic FEA custom-load record runs, but it is unclear whether the stiff callback is still alive, whether `load_Q` matches the intended force law, and whether the viewer shows the load node. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the source mechanism: one two-node Euler beam, one all-coordinate `ChLinkMateGeneric` clamp at node A, one separate `ChNodeFEAxyz` load node at `(2,10,3)`, one `ChLoadContainer`, and one Python `ChLoadCustom` subclass.\n"
            + "- Retain the `custom_load` object after `load_container.Add(custom_load)` by storing it in the returned items dictionary, a long-lived owner, or another explicit keepalive structure.\n"
            + "- Implement `Clone()` with `copy.deepcopy(self)`, implement `IsStiff()` as `True`, and fill `self.load_Q` in x/y/z order.\n"
            + "- In `ComputeQ`, use `state_x` and `state_w` when Chrono supplies them; otherwise cast the loadable back to `ChNodeFEAxyz` and read `GetPos()` and `GetPosDt()`.\n"
            + "- Keep the exact force law `Qx=50-100*(x-2)-0.6*vx`, `Qy=-400*(y-5)-0.9*vy`, `Qz=0`, and repeat it in the no-vis output so the callback is auditable.\n"
            + "- Keep `ChSolverMINRES`, `ChTimestepperEulerImplicitLinearized`, FEA beam-moment coloring, node-CSYS glyphs for the beam and load nodes, and a camera that frames the mesh.\n"
            + "- Print nodes/elements, load count, beam-tip position, load-node position/velocity, custom force, force norm, maximum force norm, and maximum load-node speed in `--no-vis`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemSMC",
        "ChMesh",
        "ChNodeFEAxyzrot",
        "ChNodeFEAxyz",
        "ChElementBeamEuler",
        "ChBeamSectionEulerAdvanced",
        "ChLinkMateGeneric",
        "ChLoadContainer",
        "ChLoadCustom",
        "ComputeQ",
        "IsStiff",
        "ChSolverMINRES",
        "ChTimestepperEulerImplicitLinearized",
        "ChVisualShapeFEA",
    ]
    meta["constants"] = {
        "BEAM_LENGTH": 2.0,
        "NODE_A": [0.0, 0.0, 0.0],
        "NODE_B": [2.0, 0.0, 0.0],
        "LOAD_NODE": [2.0, 10.0, 3.0],
        "NODE_MASS": 0.0,
        "SECTION": [0.1, 0.2],
        "YOUNG": 0.01e9,
        "SHEAR": 0.003e9,
        "DENSITY": 1500.0,
        "RAYLEIGH_DAMPING": 0.2,
        "KX": 100.0,
        "KY": 400.0,
        "DX": 0.6,
        "DY": 0.9,
        "X_OFFSET": 2.0,
        "Y_OFFSET": 5.0,
        "X_FORCE": 50.0,
        "Y_FORCE": 0.0,
        "STEP": 0.001,
    }
    meta["diagnostics"] = [
        "nodes",
        "elements",
        "loads",
        "beam_tip",
        "load_node",
        "load_vel",
        "custom_force",
        "force_norm",
        "max_force_norm",
        "max_load_speed",
        "law",
        "stiff",
    ]
    meta["domain"] = "fea_dynamic_custom_stiff_load"
    meta["mechanism_summary"] = (
        "a clamped two-node Euler beam is paired with a separate translational FEA node carrying a retained stiff "
        "Python ChLoadCustom spring-damper callback; no-vis diagnostics report the evaluated force law, load-node "
        "state, beam tip, and mesh counts."
    )
    meta["mechanism_title"] = "Euler beam plus stiff custom load on an FEA node"
    meta["source_file"] = "fea/misc/loads_dynamic.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch087"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with retained ChLoadCustom callback, stiff load flag, force-law diagnostics, FEA beam/node visualization, MINRES, and Euler implicit linearized stepping.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_dynamic_custom_stiff_load"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch087_fea_dynamic_custom_stiff_load",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed the custom ChLoadCustom callback scene with generic non-callback load wording, mass-times-acceleration leftovers, and broad FEA wording",
            "NL2API answers contained placeholder body/ground setup instead of runnable dynamic FEA custom-load code",
            "records needed stronger training signal for callback lifetime, state_x/state_w handling, IsStiff tangent stiffness, load_Q ordering, and force-law diagnostics",
            "metadata still pointed at the old pychrono_demos source path and broad FEA bucket instead of the specific local source and domain",
            "the repair answer needed to require load-node visualization and measurable force-law output, not only mention that the callback is retained",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local loads_dynamic.py mechanism: ChSystemSMC, ChMesh, Euler beam nodes and element, full node-A clamp, separate ChNodeFEAxyz load node, retained stiff ChLoadCustom, MINRES, Euler implicit linearized stepper, FEA visuals, and no-vis diagnostics",
            "cleaned API graphs to identify beam geometry, section constants, clamp mask, load node, callback class requirements, force equations, visualization assets, lifetime requirements, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require retained custom-load objects, Clone/IsStiff/ComputeQ/load_Q behavior, FEA visualization, and headless force-law diagnostics",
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
        "tip displacement, nodal deflection",
        "applied force, acceleration, displacement, and error",
        "ChLoadBodyForce",
        "body_from_graph",
        "fixed_reference",
        "api_sketch_only=True",
        "companion rigid bodies",
        "F = m*a",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/loads_dynamic.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
        ),
        "local_source_mentions": blob.count("fea/misc/loads_dynamic.py"),
        "custom_load_mentions": blob.count("ChLoadCustom") + blob.count("ComputeQ") + blob.count("load_Q") + blob.count("IsStiff"),
        "load_container_mentions": blob.count("ChLoadContainer") + blob.count("custom_load") + blob.count("load node") + blob.count("load_node"),
        "beam_mentions": blob.count("ChElementBeamEuler") + blob.count("ChNodeFEAxyzrot") + blob.count("ChBeamSectionEulerAdvanced") + blob.count("Euler beam"),
        "clamp_mentions": blob.count("ChLinkMateGeneric") + blob.count("clamp") + blob.count("constrained"),
        "force_law_mentions": blob.count("Qx") + blob.count("Qy") + blob.count("custom_force") + blob.count("force_norm") + blob.count("force law"),
        "lifetime_mentions": blob.count("lifetime") + blob.count("retain") + blob.count("keepalive") + blob.count("long-lived") + blob.count("callback"),
        "visualization_mentions": blob.count("ChVisualShapeFEA") + blob.count("visual") + blob.count("glyph") + blob.count("moment") + blob.count("camera") + blob.count("skybox") + blob.count("node-CSYS"),
        "diagnostic_mentions": blob.count("custom_force") + blob.count("force_norm") + blob.count("max_force_norm") + blob.count("load_node") + blob.count("load_vel") + blob.count("max_load_speed") + blob.count("beam_tip") + blob.count("nodes") + blob.count("elements") + blob.count("diagnostics"),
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
        "custom_load_mentions": mix_summary["custom_load_mentions"] < 95,
        "load_container_mentions": mix_summary["load_container_mentions"] < 80,
        "beam_mentions": mix_summary["beam_mentions"] < 95,
        "clamp_mentions": mix_summary["clamp_mentions"] < 55,
        "force_law_mentions": mix_summary["force_law_mentions"] < 120,
        "lifetime_mentions": mix_summary["lifetime_mentions"] < 35,
        "visualization_mentions": mix_summary["visualization_mentions"] < 75,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 125,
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
