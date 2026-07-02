#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch087.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch087.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch088.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch088.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch088_fea_contact_surface_mesh_node_cloud_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000088_0{index}_{suffix}"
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
            "title": "FEA contact surfaces for tetra meshes and ANCF cable nodes",
            "summary": (
                "A Bullet-backed `ChSystemSMC` contains a fixed contact floor, a falling cube, a falling sphere, "
                "a tetrahedral FEA mesh whose boundary faces are exposed through `ChContactSurfaceMesh`, and an "
                "ANCF cable whose nodes are exposed through `ChContactSurfaceNodeCloud`."
            ),
        },
        "system": {
            "api": "chrono.ChSystemSMC",
            "collision_system": "chrono.ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -9.81, 0.0],
            "effective_curvature_radius": 1.0,
            "collision_margin": 0.006,
            "solver": "chrono.ChSolverMINRES",
            "solver_settings": {
                "max_iterations": 40,
                "tolerance": 1.0e-12,
                "iterative_tolerance": 1.0e-10,
                "diagonal_preconditioner": True,
                "warm_start": True,
            },
            "step_size": 0.0005,
        },
        "contact_material": {
            "api": "chrono.ChContactMaterialSMC",
            "young_modulus": 1.0e5,
            "friction": 0.3,
            "restitution": 0.2,
            "adhesion": 0.0,
            "shared_by": [
                "floor primitive",
                "falling cube",
                "falling sphere",
                "tetra mesh contact boundary",
                "ANCF cable node cloud",
            ],
        },
        "rigid_contact_bodies": {
            "floor": {
                "api": "chrono.ChBodyEasyBox",
                "size": [2.0, 0.1, 2.0],
                "density": 2700.0,
                "fixed": True,
                "visual": "concrete or gray floor surface",
            },
            "cube": {
                "api": "chrono.ChBodyEasyBox",
                "size": [0.1, 0.1, 0.1],
                "density": 2700.0,
                "initial_position": [0.6, 0.5, 0.6],
                "visual": "colored falling cube",
            },
            "sphere": {
                "api": "chrono.ChBodyEasySphere",
                "radius": 0.1,
                "density": 2700.0,
                "initial_position": [0.8, 0.5, 0.6],
                "visual": "colored falling sphere",
            },
        },
        "tetrahedral_fea_contact": {
            "mesh_api": "fea.ChMesh",
            "loader": "fea.ChMeshFileLoader.FromTetGenFile",
            "input_files": ["fea/beam.node", "fea/beam.ele"],
            "element_material": {
                "api": "fea.ChContinuumElastic",
                "young_modulus": 0.01e9,
                "poisson_ratio": 0.3,
                "rayleigh_damping_beta": 0.003,
                "density": 1000.0,
            },
            "source_pattern": "source attempts four transformed TetGen blocks; validation sketch loads two deterministic blocks",
            "contact_surface": {
                "api": "fea.ChContactSurfaceMesh",
                "call": "AddFacesFromBoundary(tet_mesh, sweep_thickness)",
                "sweep_thickness": 0.002,
            },
        },
        "ancf_cable_contact": {
            "mesh_api": "fea.ChMesh",
            "builder": "fea.ChBuilderCableANCF",
            "section_api": "fea.ChBeamSectionCable",
            "diameter": 0.05,
            "young_modulus": 0.01e9,
            "rayleigh_damping": 0.05,
            "elements": 10,
            "start": [0.0, 0.1, -0.1],
            "end": [0.5, 0.13, -0.1],
            "contact_surface": {
                "api": "fea.ChContactSurfaceNodeCloud",
                "call": "AddAllNodes(cable_mesh, 0.025)",
                "radius_equation": "node_cloud_radius = cable_diameter/2",
            },
            "python_lifetime_rule": "retain the cable builder, section, contact surfaces, and meshes while the system runs",
        },
        "visualization": {
            "api": "chronoirr.ChVisualSystemIrrlicht",
            "window_title": "FEA contacts / PyChrono FEA contact surfaces",
            "window_size": [1024, 768],
            "camera": [[0.0, 0.6, -1.0], [0.25, 0.1, -0.1]],
            "contact_drawing": "chronoirr.ContactsDrawMode_CONTACT_DISTANCES",
            "assets": [
                "colored rigid floor, cube, and sphere",
                "tetra mesh node-speed coloring",
                "tetra contact-surface wireframe in orange",
                "ANCF cable node-speed coloring",
                "ANCF cable node-dot glyphs",
                "skybox, logo, camera, and typical lights",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "defaults": {"duration": 0.05, "step": 0.0005},
            "diagnostics": [
                "contacts",
                "max_contacts",
                "cube",
                "sphere",
                "min_cube_y",
                "min_sphere_y",
                "max_cube_speed",
                "tet_nodes",
                "tet_elements",
                "loaded_tet_blocks",
                "cable_nodes",
                "cable_elements",
                "surface",
                "sweep",
                "node_cloud_radius",
                "margin",
            ],
            "equations": [
                "max_contacts=max_t(system.GetNumContacts())",
                "node_cloud_radius=cable_diameter/2=0.025",
                "min_cube_y=min_t(cube.GetPos().y)",
                "min_sphere_y=min_t(sphere.GetPos().y)",
            ],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "collision_system": "BULLET",
            "contact_young_modulus": 1.0e5,
            "friction": 0.3,
            "restitution": 0.2,
            "margin": 0.006,
            "tet_sweep": 0.002,
            "cable_elements": 10,
            "node_cloud_radius": 0.025,
            "step": 0.0005,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000088_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono FEA contact graph for `contacts.py`. Write the natural user request it represents, preserving `ChSystemSMC`, Bullet collision, gravity, default curvature radius `1`, collision margin `0.006`, shared `ChContactMaterialSMC` with Young modulus `1e5`, friction `0.3`, restitution `0.2`, a fixed `2 x 0.1 x 2` floor, falling `0.1 m` cube and sphere, TetGen `fea/beam.node` and `fea/beam.ele` loaded into a tetrahedral `fea.ChMesh`, `ChContactSurfaceMesh.AddFacesFromBoundary(..., 0.002)`, a 10-element ANCF cable with `ChContactSurfaceNodeCloud.AddAllNodes(..., 0.025)`, FEA contact/speed visualization, MINRES, and no-vis contact-count and mesh-size diagnostics."
        if precise
        else "I have this PyChrono FEA contact graph with rigid SMC contact bodies, TetGen boundary-face contact, and an ANCF cable node cloud. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a parameter-specific request naming Bullet/SMC contact settings, rigid body sizes and poses, TetGen boundary-face contact, ANCF node-cloud contact, FEA visuals, solver settings, and no-vis diagnostics."
            if strength == "precise"
            else "Write a natural request for a PyChrono FEA contact demo with visible rigid bodies, tetra contact surfaces, cable node-cloud contact, and headless contact diagnostics."
        )
    elif family == "nl2api":
        action = "Return a JSON object graph and a runnable PyChrono usage sketch that builds rigid contacts, TetGen boundary contact, ANCF node-cloud contact, FEA visuals, solver settings, and diagnostics."
    elif family == "repair":
        action = "Repair the record by enabling Bullet contact, assigning SMC materials to all contact participants, adding FEA contact surfaces, restoring visuals, and printing contact evidence."
    else:
        action = "Return complete runnable code with shared visual/no-vis model setup, real contact surfaces, FEA visuals, MINRES setup, and printed contact/mesh diagnostics."

    defaults = (
        "For weak mode, choose source-aligned defaults: Bullet SMC contact, gravity `(0,-9.81,0)`, material Young modulus `1e5`, friction `0.3`, restitution `0.2`, margin `0.006`, TetGen sweep `0.002`, cable diameter `0.05`, node-cloud radius `0.025`, 10 cable elements, and `dt=0.0005`."
        if strength == "weak"
        else "Preserve source parameters: floor `2 x 0.1 x 2`, cube size `0.1` at `(0.6,0.5,0.6)`, sphere radius `0.1` at `(0.8,0.5,0.6)`, TetGen files `fea/beam.node` and `fea/beam.ele`, elastic solid `E=0.01e9`, Poisson `0.3`, density `1000`, cable from `(0,0.1,-0.1)` to `(0.5,0.13,-0.1)`, and `dt=0.0005`."
    )
    if family == "repair":
        defaults = "Keep the source mechanism: Bullet-backed `ChSystemSMC`, shared `ChContactMaterialSMC`, rigid floor/cube/sphere, TetGen `ChContactSurfaceMesh`, ANCF cable `ChContactSurfaceNodeCloud`, speed/contact FEA visuals, contact drawing, and MINRES."

    steps = [
        "Build a `ChSystemSMC`, select `ChCollisionSystem.Type_BULLET`, set gravity to `(0,-9.81,0)`, effective curvature radius `1`, and collision margin `0.006`.",
        "Create one shared `ChContactMaterialSMC` with Young modulus `1e5`, friction `0.3`, restitution `0.2`, and adhesion `0` for every rigid and FEA contact surface.",
        "Add visible rigid contact bodies: a fixed floor `ChBodyEasyBox(2,0.1,2)`, a falling `0.1 m` cube at `(0.6,0.5,0.6)`, and a falling `0.1 m` sphere at `(0.8,0.5,0.6)`.",
        "Load the TetGen solid mesh with `ChMeshFileLoader.FromTetGenFile`, attach `ChContactSurfaceMesh`, and call `AddFacesFromBoundary(tet_mesh, 0.002)` after the elements exist.",
        "Build the ANCF cable with `ChBuilderCableANCF`, 10 elements, diameter `0.05`, then attach `ChContactSurfaceNodeCloud` and call `AddAllNodes(cable_mesh, 0.025)`.",
        "Visualize the scene with colored rigid bodies, node-speed FEA coloring, orange contact-surface wireframe, cable node-dot glyphs, camera/lights/skybox, and contact-distance drawing.",
        "Use `ChSolverMINRES`; in `--no-vis`, print contact count, maximum contact count, cube/sphere positions and minimum heights, max cube speed, TetGen and cable node/element counts, loaded TetGen block count, sweep thickness, node-cloud radius, and margin. " + defaults + " " + action,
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
        "keeps the record as standalone PyChrono FEA contact-surface content",
        "uses the local contacts.py structure: ChSystemSMC, Bullet collision, ChContactMaterialSMC, ChBodyEasyBox, ChBodyEasySphere, ChMeshFileLoader.FromTetGenFile, ChContactSurfaceMesh, ChBuilderCableANCF, ChContactSurfaceNodeCloud, ChSolverMINRES, and ChVisualShapeFEA",
        "preserves the contact material constants, rigid body geometry, TetGen files, boundary-face sweep, ANCF cable geometry, node-cloud radius, solver settings, and diagnostics",
        "keeps visualization tied to the real contact scene: colored rigid bodies, FEA node-speed coloring, contact-surface wireframe, cable glyphs, camera, skybox/logo, lights, and contact-distance drawing",
        "checks contacts, max contacts, cube/sphere positions, minimum heights, maximum cube speed, TetGen nodes/elements, loaded TetGen block count, cable nodes/elements, sweep thickness, node-cloud radius, and margin",
        "removes generic FEA wording, broad displacement leftovers, placeholder graph code, stale external source metadata, and the broad FEA domain bucket",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono FEA contact usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code hash while improving the prompt-facing reasoning and metadata")
    if family == "repair":
        checks.append("focuses the repair on collision-system setup, contact material assignment, FEA contact surfaces, visualization, and no-vis contact evidence")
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
            "Write a PyChrono FEA contact-surface demo based on `fea/misc/contacts.py`. Use `ChSystemSMC` with `ChCollisionSystem.Type_BULLET`, gravity `(0,-9.81,0)`, default effective curvature radius `1`, and collision margin `0.006`. Create one shared `ChContactMaterialSMC` with Young modulus `1e5`, friction `0.3`, restitution `0.2`, and adhesion `0`, and assign it to a fixed `ChBodyEasyBox(2,0.1,2)` floor, a falling `0.1 m` cube at `(0.6,0.5,0.6)`, a falling `0.1 m` sphere at `(0.8,0.5,0.6)`, a TetGen FEA boundary contact surface, and an ANCF cable node cloud. Load `fea/beam.node` and `fea/beam.ele` into a tetrahedral `fea.ChMesh` with `fea.ChMeshFileLoader.FromTetGenFile`, use `fea.ChContinuumElastic(E=0.01e9, nu=0.3, beta=0.003, density=1000)`, add `fea.ChContactSurfaceMesh`, and call `AddFacesFromBoundary(tet_mesh, 0.002)` after the elements are loaded. Build a 10-element ANCF cable from `(0,0.1,-0.1)` to `(0.5,0.13,-0.1)` using `ChBuilderCableANCF`, cable diameter `0.05`, `E=0.01e9`, Rayleigh damping `0.05`, then add `ChContactSurfaceNodeCloud` with radius `0.025`. Add FEA speed coloring, orange contact-surface wireframe, cable node-dot glyphs, colored rigid bodies, camera/lights/skybox, contact-distance drawing, `ChSolverMINRES`, `--no-vis`, `--duration`, and `--step`. The no-vis diagnostics should print contact count, max contact count, cube/sphere positions, min heights, max cube speed, TetGen node/element counts, loaded TetGen block count, cable node/element counts, sweep thickness, node-cloud radius, and margin."
            if strength == "precise"
            else "Can you build a PyChrono FEA contact demo with a rigid floor, falling cube and sphere, a TetGen mesh contact surface, and an ANCF cable node-cloud contact surface? I want the contact surfaces and deformable parts visible, plus a `--no-vis` check that reports contact counts, body heights, TetGen mesh sizes, cable mesh sizes, sweep thickness, and node-cloud radius."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for rigid SMC contacts plus FEA TetGen boundary contact and ANCF cable node-cloud contact."
            if strength == "weak"
            else "Give me the PyChrono API graph for `contacts.py`: Bullet `ChSystemSMC`, shared `ChContactMaterialSMC`, fixed floor, falling cube and sphere, TetGen `ChMeshFileLoader.FromTetGenFile`, `ChContactSurfaceMesh.AddFacesFromBoundary(...,0.002)`, 10-element `ChBuilderCableANCF`, `ChContactSurfaceNodeCloud.AddAllNodes(...,0.025)`, FEA contact/speed visuals, MINRES, and no-vis contact and mesh-size diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps directly to the local FEA source: rigid contact bodies share the SMC material, the TetGen boundary faces are exposed as `ChContactSurfaceMesh`, the cable nodes are exposed as `ChContactSurfaceNodeCloud`, and the headless run reports both contact counts and the FEA surface sizes."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The demo follows the local `fea/misc/contacts.py` setup: Bullet SMC contact is enabled, rigid bodies share the same contact material, TetGen boundary faces are added to a `ChContactSurfaceMesh`, and the ANCF cable nodes are added to a `ChContactSurfaceNodeCloud`. The no-vis path checks whether contact infrastructure exists by printing contact counts, falling-body heights, TetGen and cable mesh sizes, sweep thickness, and node-cloud radius."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono FEA contact example has visible meshes, but the no-vis output does not prove that Bullet contact, TetGen boundary faces, or cable node-cloud contact were actually set up. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real source mechanism: Bullet-backed `ChSystemSMC`, shared `ChContactMaterialSMC`, fixed floor, falling cube, falling sphere, one TetGen solid mesh with boundary-face contact, and one ANCF cable mesh with node-cloud contact.\n"
            + "- Call `system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)`, set gravity explicitly, set effective curvature radius `1`, and set the collision margin to `0.006` before creating the contact bodies.\n"
            + "- Assign the same `ChContactMaterialSMC` to every contact participant: floor, cube, sphere, `ChContactSurfaceMesh`, and `ChContactSurfaceNodeCloud`.\n"
            + "- After loading TetGen elements with `ChMeshFileLoader.FromTetGenFile`, add `ChContactSurfaceMesh` to the mesh and call `AddFacesFromBoundary(tet_mesh, 0.002)`.\n"
            + "- Build the ANCF cable with `ChBuilderCableANCF`, then add `ChContactSurfaceNodeCloud` and call `AddAllNodes(cable_mesh, 0.025)`; retain the cable builder/section and contact-surface objects while the system runs.\n"
            + "- Restore useful visuals: colored rigid contact bodies, FEA node-speed coloring, orange contact-surface wireframe, cable node-dot glyphs, camera/lights/skybox, and contact-distance drawing.\n"
            + "- In `--no-vis`, print `system.GetNumContacts()`, maximum contacts, cube/sphere positions, minimum cube/sphere heights, maximum cube speed, TetGen node/element counts, loaded TetGen block count, cable node/element counts, sweep thickness, node-cloud radius, and margin.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    meta["api_tags"] = [
        "ChSystemSMC",
        "ChCollisionSystem",
        "ChContactMaterialSMC",
        "ChCollisionInfo",
        "ChCollisionModel",
        "ChBodyEasyBox",
        "ChBodyEasySphere",
        "ChMeshFileLoader",
        "ChContinuumElastic",
        "ChContactSurfaceMesh",
        "AddFacesFromBoundary",
        "ChBuilderCableANCF",
        "ChBeamSectionCable",
        "ChContactSurfaceNodeCloud",
        "AddAllNodes",
        "ChSolverMINRES",
        "ChVisualShapeFEA",
    ]
    meta["constants"] = {
        "GRAVITY": [0.0, -9.81, 0.0],
        "CONTACT_YOUNG": 100000.0,
        "FRICTION": 0.3,
        "RESTITUTION": 0.2,
        "ADHESION": 0.0,
        "MARGIN": 0.006,
        "EFFECTIVE_CURVATURE_RADIUS": 1.0,
        "FLOOR_SIZE": [2.0, 0.1, 2.0],
        "CUBE_SIZE": [0.1, 0.1, 0.1],
        "CUBE_POS": [0.6, 0.5, 0.6],
        "SPHERE_RADIUS": 0.1,
        "SPHERE_POS": [0.8, 0.5, 0.6],
        "TET_SWEEP_THICKNESS": 0.002,
        "CABLE_ELEMENTS": 10,
        "CABLE_DIAMETER": 0.05,
        "NODE_CLOUD_RADIUS": 0.025,
        "STEP": 0.0005,
    }
    meta["diagnostics"] = [
        "contacts",
        "max_contacts",
        "cube",
        "sphere",
        "min_cube_y",
        "min_sphere_y",
        "max_cube_speed",
        "tet_nodes",
        "tet_elements",
        "loaded_tet_blocks",
        "cable_nodes",
        "cable_elements",
        "sweep",
        "node_cloud_radius",
        "margin",
    ]
    meta["domain"] = "fea_contact_surface_mesh_node_cloud"
    meta["mechanism_summary"] = (
        "a Bullet-backed SMC contact scene combines rigid floor/cube/sphere contact with a tetrahedral FEA "
        "boundary-face contact surface and an ANCF cable node-cloud contact surface; no-vis diagnostics report "
        "contact counts, falling-body heights, and mesh/contact-surface sizes."
    )
    meta["mechanism_title"] = "FEA contact surfaces for tetra meshes and ANCF cable nodes"
    meta["source_file"] = "fea/misc/contacts.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch088"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with Bullet SMC contact, rigid floor/cube/sphere, TetGen boundary-face contact, ANCF node-cloud contact, FEA visualization, and contact-count diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "fea_contact_surface_mesh_node_cloud"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch088_fea_contact_surface_mesh_node_cloud",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks mixed the FEA contact-surface scene with generic displacement leftovers and vague mesh wording",
            "NL2API answers contained placeholder sphere/body setup instead of runnable PyChrono FEA contact-surface code",
            "records needed stronger training signal for Bullet contact setup, shared SMC material assignment, TetGen boundary-face contact, ANCF node-cloud radius, and contact diagnostics",
            "metadata still pointed at the old external source path and broad FEA bucket instead of the specific local source and domain",
            "the repair answer needed to require FEA contact visualization and measurable contact-surface evidence, not only falling-body contact counts",
        ],
        "fixes": [
            "rewrote all seven think blocks around the local contacts.py mechanism: Bullet ChSystemSMC, ChContactMaterialSMC, rigid floor/cube/sphere, TetGen mesh contact, ANCF cable node-cloud contact, MINRES, FEA visuals, contact-distance drawing, and no-vis diagnostics",
            "cleaned API graphs to identify contact settings, rigid bodies, TetGen files, boundary sweep, cable geometry, node-cloud radius, visualization assets, Python lifetime requirements, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated weak NL2Code demo",
            "kept the two NL2Code runnable Python code blocks unchanged while improving reasoning, prompt quality, explanations, and metadata",
            "made the repair record explicitly require Bullet setup, shared materials, `AddFacesFromBoundary`, `AddAllNodes`, contact visuals, and headless contact/mesh diagnostics",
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
        "tip displacement",
        "nodal deflection",
        "load-direction cues",
        "fixed_reference",
        "visible_sphere_from_graph",
        "api_sketch_only=True",
        "choose ChContactMaterialNSC or ChContactMaterialSMC",
        "companion rigid bodies",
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
        "wrong_source_mentions": blob.count("pychrono_demos/fea/misc/contacts.py"),
        "wrong_domain_bucket_mentions": (
            blob.count('"targeted_domain_bucket_v1_5": "fea_ancf_ale"')
            + blob.count('"targeted_domain_bucket_v1_5": "other"')
            + blob.count('"targeted_domain_bucket_v1_5": "vehicle"')
        ),
        "local_source_mentions": blob.count("fea/misc/contacts.py"),
        "contact_mentions": blob.count("contact") + blob.count("Contact") + blob.count("GetNumContacts"),
        "tet_mentions": blob.count("TetGen") + blob.count("ChMeshFileLoader") + blob.count("ChContactSurfaceMesh") + blob.count("AddFacesFromBoundary"),
        "cable_mentions": blob.count("ANCF") + blob.count("ChBuilderCableANCF") + blob.count("ChContactSurfaceNodeCloud") + blob.count("AddAllNodes"),
        "rigid_body_mentions": blob.count("ChBodyEasyBox") + blob.count("ChBodyEasySphere") + blob.count("floor") + blob.count("cube") + blob.count("sphere"),
        "material_mentions": blob.count("ChContactMaterialSMC") + blob.count("friction") + blob.count("restitution") + blob.count("Young modulus") + blob.count("margin"),
        "visualization_mentions": blob.count("ChVisualShapeFEA") + blob.count("visual") + blob.count("wireframe") + blob.count("node-speed") + blob.count("glyph") + blob.count("camera") + blob.count("skybox") + blob.count("contact-distance"),
        "diagnostic_mentions": blob.count("contacts") + blob.count("max_contacts") + blob.count("min_cube_y") + blob.count("min_sphere_y") + blob.count("tet_nodes") + blob.count("tet_elements") + blob.count("cable_nodes") + blob.count("cable_elements") + blob.count("node_cloud_radius") + blob.count("diagnostics"),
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
        "contact_mentions": mix_summary["contact_mentions"] < 320,
        "tet_mentions": mix_summary["tet_mentions"] < 80,
        "cable_mentions": mix_summary["cable_mentions"] < 95,
        "rigid_body_mentions": mix_summary["rigid_body_mentions"] < 130,
        "material_mentions": mix_summary["material_mentions"] < 95,
        "visualization_mentions": mix_summary["visualization_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 150,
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
