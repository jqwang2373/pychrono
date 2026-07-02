#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_008_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def variant_code(code: str, variant: str) -> str:
    if "RECORD_VARIANT =" in code:
        return code
    return re.sub(r"(import pychrono(?:\.core)? as chrono\n)", r"\1\n" + f'RECORD_VARIANT = "{variant}"\n', code, count=1)


def code_answer(code_file: str, variant: str) -> str:
    code = (MANUAL_DIR / code_file).read_text(encoding="utf-8")
    return f"```python\n{variant_code(code, variant)}```"


def record(prefix: str, idx: int, family: str, strength: str, user: str, assistant: str, metadata: dict) -> dict:
    meta = dict(metadata)
    meta["task_family"] = family
    meta["prompt_strength"] = strength
    return {
        "id": f"{prefix}_{idx:02d}_{family}_{strength}",
        "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}],
        "metadata": meta,
    }


def write_jsonl(path: Path, rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if "exudyn" in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def append_to_batch(new_records: list[dict]) -> None:
    new_sources = {row["metadata"]["source_file"] for row in new_records}
    existing: list[dict] = []
    if BATCH_PATH.exists():
        for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            item = json.loads(line)
            if item["metadata"]["source_file"] not in new_sources:
                existing.append(item)
    write_jsonl(BATCH_PATH, existing + new_records)


def make_records(cfg: dict) -> list[dict]:
    prefix = cfg["prefix"]
    metadata = cfg["metadata"]
    graph = cfg["graph"]
    return [
        record(prefix, 1, "api2nl", "weak", f"Turn this {cfg['name']} API graph into a natural PyChrono request.\n\n" + json_block(graph), think(*cfg["think_api2nl_weak"]) + "\n\n" + cfg["weak_prompt"], metadata),
        record(prefix, 2, "api2nl", "precise", f"Turn this {cfg['name']} API graph into a parameter-specific PyChrono request.\n\n" + json_block(graph), think(*cfg["think_api2nl_precise"]) + "\n\n" + cfg["precise_prompt"], metadata),
        record(prefix, 3, "nl2api", "weak", cfg["nl2api_weak_user"], think(*cfg["think_nl2api_weak"]) + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", cfg["nl2api_precise_user"], think(*cfg["think_nl2api_precise"]) + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", cfg["weak_prompt"], think(*cfg["think_code_weak"]) + "\n\n" + code_answer(cfg["code_file"], "weak") + "\n\n" + cfg["code_note"], metadata),
        record(prefix, 6, "nl2code", "precise", cfg["precise_prompt"], think(*cfg["think_code_precise"]) + "\n\n" + code_answer(cfg["code_file"], "precise") + "\n\n" + cfg["code_note"], metadata),
        record(prefix, 7, "repair", "mixed", cfg["repair_user"], think(*cfg["think_repair"]) + "\n\n" + cfg["repair_answer"], metadata),
    ]


def tutorial2_config() -> dict:
    diagnostics = [
        "tip",
        "link0_pos",
        "link1_pos",
        "angle0_z",
        "angle1_x",
        "root_gap",
        "elbow_gap",
        "max_root_gap",
        "max_elbow_gap",
        "min_tip_y",
        "max_tip_speed",
        "density",
        "mass0",
        "mass1",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_tutorial_2.py",
        "source_group": "ports",
        "domain": "two_link_3d_revolute_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute", "ChFramed", "Q_ROTATE_Z_TO_X"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "two-link 3D revolute tutorial",
        "mechanism_summary": "Two dense visible rigid links form a 3D chain under gravity: an x-axis link pinned to ground about z and a z-axis link pinned to the elbow about x.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip motion, root/elbow closure gaps, joint angles, speed, masses, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "link0", "api": "ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "density": 5000, "pose": "center at [0.5,0,0]", "visual": "red x-axis bar"},
            {"name": "link1", "api": "ChBodyEasyBox", "size": [0.1, 0.1, 1.0], "density": 5000, "pose": "center at [1,0,0.5]", "visual": "blue z-axis bar"},
            {"name": "pivot_markers", "api": "ChBodyEasySphere", "count": 2, "fixed": True},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["link0", "ground"], "anchor": [0, 0, 0], "axis": "global z"},
            {"api": "ChLinkLockRevolute", "between": ["link1", "link0"], "anchor": [1, 0, 0], "axis": "global x via Q_ROTATE_Z_TO_X"},
        ],
        "validation": {"equations": ["root_gap=||T0[-L/2,0,0]||", "elbow_gap=||T0[L/2,0,0]-T1[0,0,-L/2]||"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000153",
        "name": "two-link 3D revolute tutorial",
        "metadata": metadata,
        "graph": graph,
        "code_file": "two_link_rigid_tutorial2_curated.py",
        "weak_prompt": "Can you make a PyChrono demo with two rigid 3D links pinned together at right angles, and print a no-vis check that the two revolute pivots stay closed?",
        "precise_prompt": "Write a PyChrono two-link rigid-body tutorial with gravity [0,-9.81,0], LENGTH=1.0, WIDTH=0.1, DENSITY=5000, an x-axis ChBodyEasyBox centered at [0.5,0,0], a z-axis ChBodyEasyBox centered at [1,0,0.5], a root ChLinkLockRevolute at [0,0,0] about global z, an elbow ChLinkLockRevolute at [1,0,0] about global x using Q_ROTATE_Z_TO_X, fixed sphere pivot markers, dt=0.001, and no-vis diagnostics for tip position, link positions, angle0_z, angle1_x, root/elbow gap, max gaps, min tip y, max tip speed, density, masses, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a two-link 3D rigid-body pendulum with different revolute axes.",
        "nl2api_precise_user": "Give me the API graph for two 1 m dense box links, one along x and one along z, with a ground z-axis revolute and an elbow x-axis revolute.",
        "think_api2nl_weak": ["Read the graph as two visible 3D bars, not as a planar rod", "Map the first pivot to a ground revolute about z", "Map the elbow to a revolute whose axis is rotated to global x", "Mention visible pivot markers", "Ask for closure-gap diagnostics at both joints"],
        "think_api2nl_precise": ["Preserve L=1, W=0.1, density=5000, gravity, and timestep", "Keep link0 along x and link1 along z", "Use Q_ROTATE_Z_TO_X for the elbow axis", "Use root_gap and elbow_gap as constraint checks", "Require tip and mass diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create fixed ground plus two visible ChBodyEasyBox links", "Add two ChLinkLockRevolute joints with different axes", "Add fixed sphere markers at root and elbow", "Validate by transforming local joint points to world space"],
        "think_nl2api_precise": ["Map the x bar and z bar dimensions to ChBodyEasyBox", "Map anchor [0,0,0] to root and [1,0,0] to elbow", "Set the elbow frame orientation with Q_ROTATE_Z_TO_X", "Map diagnostics to tip, angles, gaps, and speeds", "Expose body/link counts for validator-friendly output"],
        "think_code_weak": ["Build ChSystemNSC with gravity", "Create two visible dense box links and fixed pivot markers", "Initialize the root revolute at the first link's left end", "Initialize the elbow revolute between link0 right end and link1 lower end", "Compute root_gap and elbow_gap from transformed local points", "Track tip y and speed", "Print constraints, motion, masses, and counts in --no-vis"],
        "think_code_precise": ["Use exact geometry, density, joint anchors, axes, gravity, and step", "Keep the physical links as ChBodyEasyBox objects with visuals", "Use ChLinkLockRevolute rather than visual-only hinges", "Use Q_ROTATE_Z_TO_X for the elbow frame", "Measure closure gaps at both pivots over the run", "Report all requested diagnostics", "Keep argparse --no-vis, --duration, and --step"],
        "repair_user": "My two-link rigid demo has the second link drawn at the elbow, but the elbow axis is wrong and I do not measure whether the pivots stay closed. What should I repair?",
        "think_repair": ["Keep the model as two 3D rigid links", "Use a real root ChLinkLockRevolute and elbow ChLinkLockRevolute", "Rotate the elbow frame so the free axis is global x", "Use pivot markers only as visuals", "Add root_gap and elbow_gap no-vis checks"],
        "repair_answer": "Targeted repair:\n- Keep the x-axis and z-axis links as visible `ChBodyEasyBox` bodies.\n- Initialize the root with `ChLinkLockRevolute` at `[0,0,0]`.\n- Initialize the elbow at `[1,0,0]` with `chrono.Q_ROTATE_Z_TO_X` so the revolute axis is global x.\n- Leave pivot spheres as markers, not constraints.\n- In `--no-vis`, compute `root_gap` and `elbow_gap` from transformed local endpoints and print max gaps plus the moving tip position.",
        "code_note": "The no-vis diagnostics check the same two pivot locations used to initialize the revolute constraints.",
    }


def tutorial3_config() -> dict:
    diagnostics = ["tip", "link1_vel", "angle0_z", "angle1_x", "root_gap", "elbow_gap", "max_root_gap", "max_elbow_gap", "min_tip_y", "max_tip_speed", "force_y", "torque_x", "force_moment_scale", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_tutorial_3.py",
        "source_group": "ports",
        "domain": "loaded_two_link_revolute_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute", "ChLoadContainer", "ChLoadBodyForce", "ChLoadBodyTorque", "Q_ROTATE_Z_TO_X"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "FORCE_Y": 0.5, "TORQUE_X": 0.1, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "loaded two-link revolute tutorial",
        "mechanism_summary": "The same 3D two-link chain adds an upward body force at the second-link tip and a body torque about x, so link motion is driven by both gravity and applied loads.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with load constants, tip state, pivot gaps, speed, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "link0", "api": "ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "density": 5000},
            {"name": "link1", "api": "ChBodyEasyBox", "size": [0.1, 0.1, 1.0], "density": 5000},
            {"name": "markers", "api": "ChBodyEasySphere", "count": 3, "fixed": True},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "role": "root z-axis pivot"},
            {"api": "ChLinkLockRevolute", "role": "elbow x-axis pivot"},
        ],
        "loads": [
            {"api": "ChLoadBodyForce", "body": "link1", "force": [0, 0.5, 0], "local_application": [0, 0, 0.5]},
            {"api": "ChLoadBodyTorque", "body": "link1", "torque": [0.1, 0, 0]},
        ],
        "validation": {"equations": ["tip=T1[0,0,L/2]", "load_scale=FORCE_Y*LENGTH+TORQUE_X", "gap=||world_anchor_a-world_anchor_b||"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000154",
        "name": "loaded two-link revolute tutorial",
        "metadata": metadata,
        "graph": graph,
        "code_file": "two_link_rigid_tutorial3_loads_curated.py",
        "weak_prompt": "Can you extend the two-link PyChrono rigid-body tutorial with a force and torque on the second link, while keeping the two revolute joints visible and checkable headlessly?",
        "precise_prompt": "Write a PyChrono loaded two-link chain with LENGTH=1.0, WIDTH=0.1, DENSITY=5000, gravity [0,-9.81,0], link0 as a red x-axis box, link1 as a green z-axis box, root revolute at [0,0,0] about z, elbow revolute at [1,0,0] about x using Q_ROTATE_Z_TO_X, a ChLoadBodyForce [0,0.5,0] applied at link1 local [0,0,0.5], a ChLoadBodyTorque [0.1,0,0], fixed markers at root, elbow, and loaded tip, dt=0.001, and no-vis diagnostics for tip position, link1 velocity, angles, root/elbow gaps and max gaps, min tip y, max tip speed, force_y, torque_x, force_moment_scale, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a two-link revolute chain with an applied body force and torque.",
        "nl2api_precise_user": "Give me the API graph for a 1 m two-link chain with a 0.5 N upward force at the second-link tip and a 0.1 Nm x torque.",
        "think_api2nl_weak": ["Read the graph as a loaded two-link 3D chain", "Keep the root and elbow as revolute constraints", "Map the body force to the second-link tip", "Map the body torque to the same moving link", "Ask for load constants and pivot-gap diagnostics"],
        "think_api2nl_precise": ["Preserve force [0,0.5,0], torque [0.1,0,0], density, geometry, and step", "Use ChLoadContainer for the force and torque", "Keep Q_ROTATE_Z_TO_X at the elbow", "Use tip=T1[0,0,L/2] for the loaded point", "Require closure gaps and speed diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC under gravity", "Create two visible dense box links", "Connect them with root and elbow ChLinkLockRevolute joints", "Attach ChLoadBodyForce and ChLoadBodyTorque to the second link", "Validate loads, tip motion, and pivot gaps"],
        "think_nl2api_precise": ["Map the upward force to local point [0,0,L/2]", "Map torque_x=0.1 to ChLoadBodyTorque", "Map the two pivot axes to z and x", "Map markers to visual fixed spheres", "Map diagnostics to tip, velocity, gaps, and load scale"],
        "think_code_weak": ["Build the two-link gravity system", "Add a load container for force and torque", "Use revolute joints for root and elbow", "Add marker spheres for root, elbow, and load point", "Compute the loaded tip by transforming link1 local [0,0,L/2]", "Track joint gaps and tip speed", "Print load constants with the diagnostics"],
        "think_code_precise": ["Use exact geometry, density, force, torque, and timestep", "Create the force with ChLoadBodyForce at the local tip", "Create the torque with ChLoadBodyTorque about x", "Keep the elbow axis aligned by Q_ROTATE_Z_TO_X", "Track root and elbow max gaps", "Report velocity and load scale", "Keep --no-vis validation enabled"],
        "repair_user": "My loaded two-link example applies forces by moving the body positions manually, and the no-vis output does not prove the loads or joints are real. How should I fix it?",
        "think_repair": ["Keep the loaded two-link mechanism", "Use ChLoadContainer with ChLoadBodyForce and ChLoadBodyTorque", "Keep the root and elbow as ChLinkLockRevolute links", "Do not replace loads with prescribed positions", "Add load constants and closure gaps to --no-vis"],
        "repair_answer": "Targeted repair:\n- Add a `ChLoadContainer` to the system.\n- Add `ChLoadBodyForce(link1, [0,0.5,0], ..., local_point=[0,0,0.5])` and `ChLoadBodyTorque(link1, [0.1,0,0])`.\n- Keep both revolute joints as physical `ChLinkLockRevolute` constraints.\n- Use markers only to show root, elbow, and force application point.\n- Print tip position, link velocity, load constants, and max root/elbow closure gaps in `--no-vis`.",
        "code_note": "The force and torque are Chrono loads on the moving body; the printed load scale and closure gaps make that testable headlessly.",
    }


def point_four_bar_config() -> dict:
    diagnostics = ["point1", "point2", "v1", "v2", "lengths", "errors", "max_distance_error", "point1_y_displacement", "min_point1_y", "kinetic", "max_point2_speed", "mass", "omega0", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_point_mechanism.py",
        "source_group": "ports",
        "domain": "point_distance_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment"],
        "constants": {"MASS": 3.0, "GRAVITY": 9.81, "OMEGA0": 2.0, "LENGTHS": [2.0, 5.0, 5.0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "point-distance four-bar mechanism",
        "mechanism_summary": "Four point bodies form a planar four-bar: two fixed anchors and two moving masses connected by three exact ChLinkDistance constraints with initial tangential velocities.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with point states, three distance errors, kinetic proxy, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground0", "api": "ChBodyEasySphere", "fixed": True, "position": [0, 0, 0]},
            {"name": "point1", "api": "ChBodyEasySphere", "mass": 3.0, "position": [0, 2, 0], "velocity": [4, 0, 0]},
            {"name": "point2", "api": "ChBodyEasySphere", "mass": 3.0, "position": [4, 5, 0], "velocity": [10, 0, 0]},
            {"name": "ground3", "api": "ChBodyEasySphere", "fixed": True, "position": [4, 0, 0]},
        ],
        "links": [
            {"api": "ChLinkDistance", "between": ["ground0", "point1"], "length": 2.0, "visual": "segment"},
            {"api": "ChLinkDistance", "between": ["point1", "point2"], "length": 5.0, "visual": "segment"},
            {"api": "ChLinkDistance", "between": ["point2", "ground3"], "length": 5.0, "visual": "segment"},
        ],
        "validation": {"equations": ["|p1-p0|=2", "|p2-p1|=5", "|p3-p2|=5", "v1=[2*omega0,0,0]", "v2=[5*omega0,0,0]"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000155",
        "name": "point-distance four-bar",
        "metadata": metadata,
        "graph": graph,
        "code_file": "point_distance_four_bar_curated.py",
        "weak_prompt": "Can you build a PyChrono four-bar made from point masses and exact distance constraints, with visible links and a no-vis report of the constraint errors?",
        "precise_prompt": "Write a PyChrono point-distance four-bar with fixed anchors at [0,0,0] and [4,0,0], moving 3 kg spheres at [0,2,0] and [4,5,0], initial velocities [4,0,0] and [10,0,0] from omega0=2, gravity [0,-9.81,0], three ChLinkDistance constraints of lengths 2, 5, and 5 rendered with segment visuals, dt=0.001, and no-vis diagnostics for point positions, velocities, all three lengths and errors, max distance error, point1 y displacement, minimum point1 y, kinetic energy proxy, max point2 speed, mass, omega0, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a point-mass four-bar using distance constraints instead of rigid rods.",
        "nl2api_precise_user": "Give me the API graph for fixed points (0,0,0) and (4,0,0), moving masses at (0,2,0) and (4,5,0), and distance lengths 2, 5, 5.",
        "think_api2nl_weak": ["Read the graph as a point-distance four-bar", "Use ChLinkDistance for exact bars", "Treat the segment shapes as visualization only", "Include initial velocities from omega0", "Ask for all three distance-error diagnostics"],
        "think_api2nl_precise": ["Preserve anchor positions, moving point positions, masses, velocities, gravity, and dt", "Use lengths 2, 5, and 5 for the three constraints", "Map v1 and v2 from omega0=2", "Render each distance link as a segment", "Require max distance error and kinetic proxy"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create two fixed and two moving ChBodyEasySphere points", "Add three ChLinkDistance constraints", "Attach segment visuals to the constraints", "Validate by comparing current distances to target lengths"],
        "think_nl2api_precise": ["Map fixed anchors and moving masses to spheres", "Map initial velocities [4,0,0] and [10,0,0]", "Map three target lengths to ChLinkDistance links", "Map diagnostics to lengths, errors, y displacement, and kinetic energy", "Keep no-vis validation explicit"],
        "think_code_weak": ["Build the four point bodies", "Set the two anchors fixed and the two masses dynamic", "Assign initial tangential velocities from omega0", "Connect neighboring points with ChLinkDistance", "Add segment visuals to each distance link", "Track max absolute distance error", "Print point states, distance errors, energy proxy, and counts"],
        "think_code_precise": ["Use exact positions, masses, velocities, gravity, lengths, and step", "Initialize each distance link with its target length", "Use segments as visuals, not springs", "Compute lengths from body positions and compare with link lengths", "Track min point1 y and max point2 speed", "Report all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My point four-bar uses three drawn rods between spheres, but the rods do not constrain the points and I only print one distance. What should I repair?",
        "think_repair": ["Keep the four point layout", "Replace visual-only rods with ChLinkDistance constraints", "Keep segment shapes only as visuals attached to the links", "Validate all three equations |p1-p0|=2, |p2-p1|=5, |p3-p2|=5", "Print max distance error and point velocities"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLinkDistance` for each of the three links with lengths 2, 5, and 5.\n- Leave line segments as visuals attached to those links; do not rely on them for physics.\n- Set the moving masses to 3 kg and initialize velocities `[4,0,0]` and `[10,0,0]`.\n- In `--no-vis`, print all three current lengths, all three errors, the maximum absolute error, point positions, velocities, and a kinetic-energy proxy.",
        "code_note": "This is a constraint four-bar: every printed length error corresponds to one `ChLinkDistance` object.",
    }


def four_link_config() -> dict:
    diagnostics = ["tip", "angles", "joint_gaps", "max_joint_gap", "min_tip_y", "max_tip_speed", "link_count", "joint_count", "mass", "length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/simple_four_link_pendulum.py",
        "source_group": "ports",
        "domain": "four_link_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "ChLinkLockRevolute"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.065, "MASS": 1.0, "INERTIA_ZZ": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_008_partial",
        "mechanism_title": "four-link revolute pendulum",
        "mechanism_summary": "Four visible unit rigid links start horizontal and swing under gravity through a root revolute and three internal revolute joints.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip state, four link angles, four closure gaps, speed, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "support", "api": "ChBodyEasyBox", "fixed": True, "position": [-0.5, 0, 0]},
            {"name": "reference_line", "api": "ChBodyEasyBox", "fixed": True, "role": "initial horizontal guide"},
            {"name": "links", "api": "ChBodyEasyBox", "count": 4, "length": 1.0, "mass": 1.0, "visual": "colored bars with endpoint spheres"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "role": "root support joint", "anchor": [-0.5, 0, 0]},
            {"api": "ChLinkLockRevolute", "count": 3, "role": "internal bar-to-bar joints", "anchors": [[0.5, 0, 0], [1.5, 0, 0], [2.5, 0, 0]]},
        ],
        "validation": {"equations": ["joint_gap_i=||child_left_i-parent_right_i||", "tip=T_last[L/2,0,0]"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000156",
        "name": "four-link revolute pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "four_link_revolute_pendulum_curated.py",
        "weak_prompt": "Can you make a four-link PyChrono pendulum that starts horizontal, uses real revolute joints, and prints the tip motion plus joint-gap checks without visualization?",
        "precise_prompt": "Write a PyChrono four-link revolute pendulum with gravity [0,-9.81,0], four ChBodyEasyBox links of LENGTH=1.0, WIDTH=0.065, MASS=1.0, inertia zz=1.0, colored bodies with endpoint sphere visuals, a fixed support at [-0.5,0,0], a root ChLinkLockRevolute plus three internal ChLinkLockRevolute joints at x=0.5, 1.5, and 2.5, an initial reference line, dt=0.001, and no-vis diagnostics for tip position, all four link angles, all four joint gaps, max joint gap, min tip y, max tip speed, link count, joint count, mass, length, Chrono body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a four-link pendulum made from rigid bars and revolute joints.",
        "nl2api_precise_user": "Give me the API graph for four 1 m rigid links, one fixed support, a root revolute, and three internal revolute joints at x=0.5, 1.5, and 2.5.",
        "think_api2nl_weak": ["Read the graph as four rigid bars, not point masses", "Use ChLinkLockRevolute for all pivots", "Mention that the chain starts horizontal", "Keep endpoint spheres as visuals", "Ask for tip and joint-gap no-vis checks"],
        "think_api2nl_precise": ["Preserve length, width, mass, inertia, gravity, and timestep", "Map four colored bars to ChBodyEasyBox", "Map root and internal pivots to four revolute links", "Use joint_gap_i to validate closure", "Require link angles and tip-speed diagnostics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create a fixed support and four visible bar bodies", "Add a root revolute and three internal revolutes", "Add endpoint marker spheres for readability", "Validate by transforming bar endpoints and computing joint gaps"],
        "think_nl2api_precise": ["Map the support to a fixed ChBodyEasyBox at x=-0.5", "Map links to four unit ChBodyEasyBox bodies", "Map anchors at -0.5, 0.5, 1.5, and 2.5", "Map diagnostics to tip, angles, gaps, speed, and counts", "Keep the reference line visual separate from physics"],
        "think_code_weak": ["Build the gravity-loaded chain", "Create four colored visible rigid bars", "Attach endpoint sphere visuals to each bar", "Connect the support and bars with four revolute joints", "Compute tip from the last link local endpoint", "Compute closure gaps from transformed endpoints", "Print angles, gaps, tip motion, and counts"],
        "think_code_precise": ["Use exact geometry, mass, inertia, anchors, gravity, and dt", "Keep the bars dynamic and the support/reference fixed", "Use ChLinkLockRevolute for root and internal pivots", "Track max joint gap over the short run", "Track min tip y and max tip speed", "Report all requested diagnostics", "Keep --no-vis, --duration, and --step"],
        "repair_user": "My four-link pendulum looks okay in the viewer, but the links are just placed next to each other and there is no proof that the hinge points match. What should I repair?",
        "think_repair": ["Keep the four-link pendulum mechanism", "Add one root and three internal ChLinkLockRevolute constraints", "Keep endpoint spheres as visuals only", "Compute joint gaps from local endpoints", "Print tip motion, angles, and max gap in --no-vis"],
        "repair_answer": "Targeted repair:\n- Add `ChLinkLockRevolute` at the support and at the three internal bar interfaces.\n- Put endpoint sphere visuals on each bar, but do not treat them as constraints.\n- Compute each hinge gap from transformed local endpoints.\n- Print the four link angles, four joint gaps, max joint gap, tip position, min tip y, and max tip speed in `--no-vis`.",
        "code_note": "The headless output checks the four hinge closures rather than just confirming that colored bars were drawn.",
    }


def main() -> int:
    configs = [tutorial2_config(), tutorial3_config(), point_four_bar_config(), four_link_config()]
    rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    append_to_batch(rows)
    print(f"wrote {len(rows)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
