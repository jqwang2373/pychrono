#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {s.rstrip('.')}." for i, s in enumerate(steps, 1)) + "\n</think>"


def variant_code(code: str, variant: str) -> str:
    return re.sub(r"(import pychrono\.core as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            text = json.dumps(row, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {row['id']}")
            handle.write(text + "\n")


def spring_constraints_records() -> list[dict]:
    code = (MANUAL_DIR / "spring_with_constraints_curated.py").read_text(encoding="utf-8")
    title = "constrained spring with constant x load"
    summary = "one mass constrained to slide along x by a prismatic guide, connected to ground by a coil TSDA spring-damper, and pulled by a constant +X force."
    constants = {"LENGTH": 1.0, "MASS": 1.0, "STIFFNESS": 1000.0, "DAMPING": 80.0, "FORCE": 10.0, "STEP": 0.001}
    diagnostics = ["displacement", "static_ref", "spring_length", "spring_force", "transverse", "vx"]
    metadata = {
        "source_file": "pychrono_demos/ports/constrained_spring_with_x_load.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_rewrite", "validated_no_vis": True, "validation_note": "0.05 s no-vis run printed displacement, static reference, spring force, and near-zero transverse coordinates"},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "mechanism": {"title": title, "summary": summary},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "initial_position": [1.0, 0, 0], "visual": "orange sphere"},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True},
            {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "x-axis guide"},
        ],
        "links": [
            {"name": "slider", "api": "ChLinkLockPrismatic", "axis": "x", "role": "constrain y and z"},
            {"name": "spring", "api": "ChLinkTSDA", "rest_length": 1.0, "stiffness": 1000.0, "damping": 80.0, "visual": "coil"},
        ],
        "loads": [{"api": "ChForce", "Fx": 10.0}],
        "validation": {"equations": ["u_static=F/k", "F_s=-k(x-L0)-c*v"], "diagnostics": diagnostics},
    }
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    prefix = "pychrono_manual_gold_v2_000013"
    weak_prompt = "Can you make a PyChrono demo of a mass on a prismatic guide, pulled by a constant x-force and attached to ground by a visible coil spring-damper? I need a no-vis check for displacement, transverse lock, and spring force."
    precise_prompt = "Write a PyChrono constrained spring demo with LENGTH=1.0, MASS=1.0, K=1000, D=80, FORCE=10, dt=0.001. Use a ChLinkLockPrismatic x guide, a ChLinkTSDA coil spring, and no-vis diagnostics for displacement, static_ref=F/k, spring force, transverse coordinates, and vx."
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono constrained-spring graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Identify one sliding mass with a prismatic guide and spring-damper", "Translate the constant force and static reference into user language", "Keep the TSDA rendered as a coil", "Use u_static=F/k and transverse coordinates as checks", "Ask for no-vis displacement and spring force diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono constrained-spring graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", think("Preserve LENGTH=1, MASS=1, K=1000, D=80, FORCE=10, and STEP=0.001", "Mention the prismatic guide locks transverse motion", "Require a coil visual for the TSDA spring", "Use static_ref=F/k as a scalar verification target", "Request spring length and force diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need an API graph for a mass constrained to slide along x with a spring-damper to ground and a constant x load. What PyChrono objects should I use?", think("Use ChSystemNSC without gravity", "Create a dynamic sphere, fixed ground, anchor marker, and rail", "Add ChLinkLockPrismatic along x", "Add ChLinkTSDA with coil visualization", "Apply ChForce with constant Fx and validate transverse lock") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for a constrained spring: sphere mass at x=1, ChLinkLockPrismatic x guide, ChLinkTSDA L0=1 k=1000 c=80, Fx=10, no gravity, dt=0.001, and no-vis transverse/spring diagnostics.", think("Map the sphere, ground, rail, slider, TSDA spring, and force to explicit entries", "Keep x=LENGTH as the initial unstretched position", "Set slider orientation so x is the free axis", "Attach ChVisualShapeSpring to the TSDA", "Expose F/k and spring force diagnostics") + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think("Build a zero-gravity ChSystemNSC", "Create the visible mass, ground anchor, and guide rail", "Add the prismatic guide to lock transverse coordinates", "Add ChLinkTSDA with rest length, stiffness, damping, and coil visual", "Apply constant x force", "Print displacement, static reference, spring force, transverse coordinates, and vx") + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe prismatic link is the constraint; the rail is only a visual cue.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "A constrained spring example lets the sphere move in y/z and draws the spring as a straight rod. How should I repair it?", think("Keep the intended one-dimensional constrained spring mechanism", "Add ChLinkLockPrismatic so y and z are constrained", "Use ChLinkTSDA for spring-damper physics", "Render the spring with ChVisualShapeSpring", "Verify transverse coordinates and spring force in --no-vis") + "\n\nTargeted repair:\n- Add a `ChLinkLockPrismatic` aligned with x between mass and ground.\n- Keep the physical spring as `ChLinkTSDA`, not a visual-only rod.\n- Attach `ChVisualShapeSpring` to the link.\n- Preserve `FORCE=10`, `K=1000`, `D=80`, and `LENGTH=1`.\n- Print displacement, static reference `F/k`, spring force, y/z transverse coordinates, and vx in `--no-vis`.", metadata))
    return rows


def grid_records() -> list[dict]:
    code = (MANUAL_DIR / "spring_damper_masspoint_grid_curated.py").read_text(encoding="utf-8")
    title = "6 by 4 mass-point spring-damper grid"
    summary = "a 6x4 lattice of visible mass points under z-gravity, with left and right columns fixed and horizontal, vertical, and both diagonal TSDA spring-dampers."
    constants = {"NODES_X": 6, "NODES_Y": 4, "REST": 1.0, "MASS": 0.5, "STIFFNESS": 1000.0, "DAMPING": 5.0, "STEP": 0.001}
    diagnostics = ["nodes", "fixed_nodes", "free_nodes", "springs", "center", "free_z_range", "spring_length_range", "spring_force_range"]
    metadata = {
        "source_file": "pychrono_demos/ports/masspoint_spring_damper_grid.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_rewrite", "validated_no_vis": True, "validation_note": "0.05 s no-vis run printed nodes=24, fixed_nodes=8, free_nodes=16, springs=68, sag and spring ranges"},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]}, "mechanism": {"title": title, "summary": summary}, "bodies": [{"name": "node[i,j]", "api": "ChBodyEasySphere", "count": 24, "fixed_rule": "j==0 or j==NODES_X-1"}], "links": [{"api": "ChLinkTSDA", "families": ["horizontal", "vertical", "diagonal +", "diagonal -"], "count": 68, "stiffness": 1000.0, "damping": 5.0, "visual": "coil"}], "validation": {"diagnostics": diagnostics}}
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.001, "short_validation_duration": 0.05}
    prefix = "pychrono_manual_gold_v2_000014"
    weak_prompt = "Can you build a PyChrono mass-spring grid with fixed left and right edges, coil springs in horizontal/vertical/diagonal directions, and a no-vis sag and spring-range check?"
    precise_prompt = "Write a PyChrono 6x4 mass-point grid: REST=1, MASS=0.5, K=1000, D=5, gravity [0,0,-9.81], fixed left/right columns, horizontal/vertical/both diagonal TSDA coil springs, dt=0.001, and no-vis node/spring count plus sag diagnostics."
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono grid graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a 6x4 mass-point lattice", "Preserve fixed left/right boundary columns", "Include horizontal, vertical, and both diagonal spring families", "Require every TSDA to be visible as a coil", "Ask for no-vis node counts, sag range, and spring ranges") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono grid graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", think("Preserve 24 nodes and 68 spring-damper links", "Keep REST=1, MASS=0.5, K=1000, D=5, and gravity along -z", "Specify the fixed-column boundary rule", "Mention all four connector families", "Request center position, free_z_range, spring length range, and force range") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I want a PyChrono API graph for a rectangular mass-spring grid with fixed side columns and diagonal bracing. Can you outline it before code?", think("Create a 6 by 4 array of ChBodyEasySphere nodes", "Fix the first and last x columns", "Add TSDA links horizontally, vertically, and along both diagonals", "Attach coil visuals to all springs", "Plan no-vis counts and sag diagnostics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for a 6x4 mass-point grid, left/right columns fixed, rest=1, mass=0.5, k=1000, c=5, gravity -z, x/y/diagonal TSDA springs, and no-vis center/free_z/spring-range diagnostics.", think("Map each node to ChBodyEasySphere with fixed boundary flags", "Generate horizontal and vertical spring loops", "Generate both diagonal spring loops with rest length sqrt(2)*REST", "Keep ChVisualShapeSpring on all connectors", "Expose node/spring count and force-range validation") + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think("Build ChSystemNSC with gravity in -z", "Create 24 sphere nodes and fix left/right columns", "Add horizontal, vertical, and two diagonal ChLinkTSDA spring families", "Use rest length REST or sqrt(2)*REST as appropriate", "Attach ChVisualShapeSpring to every connector", "Print node counts, spring count, center position, free_z_range, length range, and force range") + f"\n\n```python\n{variant_code(code, strength)}```\n\nThe boundary rule and connector-family counts are the important checks for this grid.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "A mass-spring grid example only connects horizontal and vertical neighbors, so the sheet is missing its diagonal bracing. How should I repair it?", think("Keep the intended 6x4 grid with fixed side columns", "Add both diagonal TSDA connector families", "Use sqrt(2)*REST as diagonal rest length", "Keep coil visuals on every spring", "Verify node count, spring count, sag range, and force range") + "\n\nTargeted repair:\n- Preserve 24 nodes with left and right columns fixed.\n- Add horizontal, vertical, down-right, and down-left `ChLinkTSDA` connectors.\n- Use `REST` for horizontal/vertical links and `sqrt(2)*REST` for diagonals.\n- Attach `ChVisualShapeSpring` to every spring-damper.\n- In `--no-vis`, print node counts, `springs=68`, center position, `free_z_range`, and spring length/force ranges.", metadata))
    return rows


def symbolic_records() -> list[dict]:
    code = (MANUAL_DIR / "symbolic_user_function_masses_curated.py").read_text(encoding="utf-8")
    title = "symbolic spring-force mass lattice replay"
    summary = "a tapered 25x4x4 mass lattice with fixed first x-slice, deterministic connector families, and a symbolic spring force gate that activates only when delta_l < 0.005."
    constants = {"NX": 25, "NY": 4, "NZ": 4, "MASS": "1/(NX*NY*NZ)", "STIFFNESS": 200.0, "DAMPING": 0.1, "GRAVITY_Y": -9.81, "STEP_SIZE": 0.0005, "RANDOM_SEED": 20231128}
    diagnostics = ["nodes", "fixed_nodes", "mass_nodes", "visible_coils", "connectors", "active", "delta_range", "max_force", "sum_force", "tip_mean_y", "families"]
    metadata = {
        "source_file": "pychrono_demos/ports/symbolic_spring_force_mass_lattice.py",
        "source_group": "codex_manual_review",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeLine", "ChLinePoly", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": constants,
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2",
        "mechanism_title": title,
        "mechanism_summary": summary,
        "manual_review": {"status": "accepted_after_rewrite", "validated_no_vis": True, "validation_note": "0.001 s no-vis run printed 400 nodes, 2544 connectors, active gate count, force statistics, and connector family counts"},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "mechanism": {"title": title, "summary": summary}, "bodies": [{"name": "node[i,j,k]", "api": "ChBodyEasySphere", "count": 400, "fixed_rule": "i==0"}], "connectors": [{"name": "symbolic_connector", "count": 2544, "force_law": "(d*delta_l_t + k*delta_l) if delta_l < 0.005 else 0"}], "visualization": {"visible_coils": 420, "api": "ChVisualShapeLine helix replay"}, "validation": {"diagnostics": diagnostics}}
    precise_graph = dict(graph)
    precise_graph["parameters"] = constants
    precise_graph["simulation"] = {"step": 0.0005, "short_validation_duration": 0.001}
    prefix = "pychrono_manual_gold_v2_000015"
    weak_prompt = "Can you make a PyChrono replay of a tapered mass lattice with many symbolic spring connectors? I need visible nodes/coils and a no-vis report of connector counts, active force gates, force ranges, and tip sag."
    precise_prompt = "Write a PyChrono demo for a tapered 25x4x4 mass lattice with fixed x=0 slice, k=200, damping=0.1, gravity_y=-9.81, random seed 20231128, symbolic force gate active when delta_l<0.005, visible coil replay, and no-vis connector-family/force diagnostics."
    rows = [
        record(prefix, 1, "api2nl", "weak", "Turn this PyChrono symbolic-lattice graph into a short natural request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a large tapered mass lattice, not a small oscillator", "Preserve the fixed first x-slice and connector-family counts", "Translate the symbolic force gate into user language", "Keep visible node and coil replay for inspection", "Ask for active connector and force-stat diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this PyChrono symbolic-lattice graph into a parameter-specific user request.\n\n" + f"```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", think("Preserve NX=25, NY=4, NZ=4 and fixed x=0 slice", "Keep k=200, damping=0.1, gravity_y=-9.81, and seed 20231128", "Specify the gate force law with delta_l < 0.005", "Mention 2544 connectors and visible coil replay", "Request family counts, active count, delta range, max/sum force, and tip_mean_y") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need an API graph for a large tapered spring-force lattice with a symbolic connector gate. Can you outline the bodies, connectors, visuals, and validation?", think("Use ChSystemNSC and deterministic source/replay node positions", "Create 25x4x4 visible nodes with the first x-slice fixed", "Generate connector pairs from x, y, z, and diagonal families", "Represent the symbolic force law in validation and metadata", "Use helix line visuals for a bounded subset of connectors") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the PyChrono API graph for a 25x4x4 tapered mass lattice, fixed first x-slice, symbolic connector force `(d*dl_t+k*dl)` gated by `dl<0.005`, k=200, d=0.1, seed=20231128, and no-vis force/family diagnostics.", think("Map 400 lattice nodes to visible sphere bodies", "Keep 16 fixed nodes in the first x-slice", "Generate 2544 connector pairs with deterministic random stiffness scale", "Keep visible coil-line replay separate from the force-law statistics", "Expose active count, delta range, max/sum force, tip_mean_y, and family counts") + f"\n\n```json\n{json.dumps(precise_graph, indent=2, sort_keys=True)}\n```", metadata),
    ]
    for idx, strength, prompt in [(5, "weak", weak_prompt), (6, "precise", precise_prompt)]:
        rows.append(record(prefix, idx, "nl2code", strength, prompt, think("Build source and replay positions for a tapered 25x4x4 lattice", "Generate deterministic connector pairs and family labels", "Evaluate symbolic_spring_force(delta_l, delta_l_t, k, d) with the delta_l < 0.005 gate", "Create visible node spheres and helical line coils for inspection", "Use --no-vis to print node counts, connector count, active count, force statistics, tip_mean_y, and families", "Keep the simulation short because the mechanism is a replay/statistics demo") + f"\n\n```python\n{variant_code(code, strength)}```\n\nThis record focuses on preserving the symbolic force gate and connector topology, not replacing it with a small generic spring chain.", metadata))
    rows.append(record(prefix, 7, "repair", "mixed", "A symbolic lattice training example replaced the force gate with ordinary TSDA springs and lost the connector family counts. How should I repair it?", think("Keep the intended 25x4x4 tapered lattice", "Preserve the symbolic force gate rather than generic TSDA behavior", "Generate connector pairs deterministically from the source topology", "Render visible coils for inspection without losing force-law statistics", "Verify with active count, force statistics, tip_mean_y, and family counts") + "\n\nTargeted repair:\n- Restore the symbolic force law `force=(d*dl_t+k*dl)` only when `dl < 0.005`, otherwise zero.\n- Keep the deterministic connector topology and random seed.\n- Preserve `NX=25`, `NY=4`, `NZ=4`, fixed first x-slice, `k=200`, and `d=0.1`.\n- Add visible node bodies and helical coil-line visuals for inspection.\n- In `--no-vis`, print node counts, connector count, active count, delta range, max/sum force, tip_mean_y, and connector family counts.", metadata))
    return rows


def main() -> int:
    spring = spring_constraints_records()
    grid = grid_records()
    symbolic = symbolic_records()
    write_jsonl(MANUAL_DIR / "spring_with_constraints_records.jsonl", spring)
    write_jsonl(MANUAL_DIR / "spring_damper_masspoint_grid_records.jsonl", grid)
    write_jsonl(MANUAL_DIR / "symbolic_user_function_masses_records.jsonl", symbolic)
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
        MANUAL_DIR / "spring_with_constraints_records.jsonl",
        MANUAL_DIR / "spring_damper_masspoint_grid_records.jsonl",
        MANUAL_DIR / "symbolic_user_function_masses_records.jsonl",
    ]:
        accepted.extend(json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip())
    write_jsonl(MANUAL_DIR / "batch_001_accepted_partial.jsonl", accepted)
    print(f"wrote {len(spring)+len(grid)+len(symbolic)} new records, {len(accepted)} accepted records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
