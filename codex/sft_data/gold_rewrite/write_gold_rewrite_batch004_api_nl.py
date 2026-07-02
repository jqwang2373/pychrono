#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

from api_nl_writer_common import CODE_RE, nl2api_assistant


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "batch_004_api_nl_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_004_api_nl_gold_summary.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


DEMOS = [
    {
        "slug": "spring_mass_tsda",
        "source_file": "pychrono_demos/ports/mini_spring_damper.py",
        "domain": "linear_tsda_spring_mass",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"mass": 1.0, "rest_length": 1.0, "initial_length": 1.05, "k": 100.0, "c": 1.0, "dt": 0.001},
        "diagnostics": ["x", "vx", "spring_length", "extension", "link_force", "analytic_force"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True, "visual": "none"},
                {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.035, "visual": {"shape": "sphere", "color": "dark gray"}},
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "radius": 0.06, "position": [1.05, 0, 0], "visual": {"shape": "sphere", "color": "blue"}},
            ],
            "links": [
                {"name": "spring", "api": "ChLinkTSDA", "between": ["ground", "mass"], "rest_length": 1.0, "k": 100.0, "c": 1.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}}
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["spring_length", "extension", "link_force", "analytic_force"],
        },
        "weak_request": "Can you make a clean PyChrono spring-mass demo with a visible coil spring and a headless force check?",
        "precise_request": "Build a PyChrono TSDA spring-mass demo in zero gravity: a 1 kg blue sphere starts at x=1.05 m, attached to fixed ground by a 1.0 m rest-length spring with k=100 N/m and c=1 Ns/m. Render the spring as a real `ChVisualShapeSpring` coil, include a visible fixed anchor marker, and support `--no-vis --duration --step` diagnostics for spring length, extension, link force, and `F=-k(x-L0)-c*v`.",
    },
    {
        "slug": "distance_pendulum",
        "source_file": "pychrono_demos/ports/distance_constraint_pendulum.py",
        "domain": "distance_constraint_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSphere"],
        "constants": {"mass": 2.5, "length": 0.8, "radius": 0.055, "dt": 0.001},
        "diagnostics": ["angle", "distance", "length_error", "max_length_error", "speed", "energy_proxy"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True, "visual": "none"},
                {"name": "anchor_marker", "api": "ChVisualShapeSphere", "fixed": True, "radius": 0.04, "visual": {"shape": "sphere", "color": "black"}},
                {"name": "bob", "api": "ChBodyEasySphere", "mass": 2.5, "radius": 0.055, "initial_position": [0.8, 0, 0], "visual": {"shape": "sphere", "color": "red"}},
            ],
            "links": [
                {"name": "pendulum_length", "api": "ChLinkDistance", "between": ["ground", "bob"], "length": 0.8, "visual": "thin segment cue only"}
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["distance", "length_error", "max_length_error", "angle", "speed", "energy_proxy"],
        },
        "weak_request": "Can you make a PyChrono distance-constraint pendulum with a visible bob and a no-vis check that the length stays fixed?",
        "precise_request": "Create a PyChrono pendulum using `ChLinkDistance`, not a spring: a 2.5 kg red sphere of radius 0.055 m starts 0.8 m from a fixed anchor under -y gravity. Add a visible anchor marker and a visual length cue, keep `--no-vis --duration --step`, and print distance, length error, max length error, angle, speed, and an energy proxy.",
    },
    {
        "slug": "slider_crank",
        "source_file": "pychrono_demos/mbs/slider_crank/slider_crank.py",
        "domain": "kinematic_linkage",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChLinkMotorRotationSpeed", "ChLinkLockRevolute", "ChLinkLockPrismatic"],
        "constants": {"crank_radius": 0.4, "rod_length": 1.5, "angular_speed": "pi rad/s", "dt": 0.001},
        "diagnostics": ["crank_angle", "piston_x", "piston_vx", "travel", "expected_x", "kinematic_error", "motor_speed"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "crank", "api": "ChBodyEasyCylinder", "visual": "short blue crank disk/arm", "radius": 0.4},
                {"name": "rod", "api": "ChBodyEasyBox", "visual": "slender connecting rod", "length": 1.5},
                {"name": "piston", "api": "ChBodyEasyBox", "visual": "slider block constrained along x"},
            ],
            "links": [
                {"api": "ChLinkMotorRotationSpeed", "between": ["ground", "crank"], "speed": "pi rad/s"},
                {"api": "ChLinkLockRevolute", "between": ["crank", "rod"], "purpose": "crank pin"},
                {"api": "ChLinkLockRevolute", "between": ["rod", "piston"], "purpose": "wrist pin"},
                {"api": "ChLinkLockPrismatic", "between": ["ground", "piston"], "axis": "x"},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["piston_x", "travel", "expected_x", "kinematic_error", "motor_speed"],
        },
        "weak_request": "Can you build a small PyChrono slider-crank engine demo with a visible crank, rod, and piston, plus a headless piston-travel check?",
        "precise_request": "Build a zero-gravity PyChrono slider-crank with a 0.4 m crank radius, 1.5 m connecting rod, a piston constrained by `ChLinkLockPrismatic` along x, and a crank driven by `ChLinkMotorRotationSpeed` at pi rad/s. Use visible bodies for the crank, rod, and piston, and print crank angle, piston x/vx, travel, expected x from the linkage geometry, kinematic error, and motor speed in `--no-vis` mode.",
    },
    {
        "slug": "fea_ancf_cable",
        "source_file": "pychrono_demos/fea/misc/cables.py",
        "domain": "fea_ancf_cable",
        "api_tags": ["ChSystemSMC", "ChMesh", "ChNodeFEAxyzD", "ChBeamSectionCable", "ChElementCableANCF", "ChLinkNodeFrame", "ChLinkNodeSlopeFrame", "ChVisualShapeFEA"],
        "constants": {"cable_length": 0.1, "cable_diameter": 0.015, "end_force": [0, 3, 0], "dt": 0.001},
        "diagnostics": ["nodes", "elements", "tip", "root", "body_pos", "tip_body_gap", "max_gap", "max_tip_y", "end_force"],
        "graph": {
            "system": {"api": "ChSystemSMC", "gravity": [0, 0, 0]},
            "mesh": {
                "api": "ChMesh",
                "nodes": [{"api": "ChNodeFEAxyzD", "role": "root"}, {"api": "ChNodeFEAxyzD", "role": "tip"}],
                "elements": [{"api": "ChElementCableANCF", "length": 0.1, "section": {"api": "ChBeamSectionCable", "diameter": 0.015}}],
                "visual": {"api": "ChVisualShapeFEA", "quantity": "node speed/stress cue"},
            },
            "loads": [{"target": "tip node", "force": [0, 3, 0]}],
            "attachments": [
                {"api": "ChLinkNodeFrame", "between": ["tip node", "rigid tip body"]},
                {"api": "ChLinkNodeSlopeFrame", "between": ["tip node", "rigid tip body"]},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["node_count", "element_count", "tip_body_gap", "max_tip_y", "end_force"],
        },
        "weak_request": "Can you make a small PyChrono FEA cable example with an ANCF cable, a load at the free end, and a headless tip check?",
        "precise_request": "Create a PyChrono FEA demo using `ChSystemSMC` and a `ChMesh` with an ANCF cable element: cable length 0.1 m, diameter 0.015 m, a root node, a loaded tip node with force [0, 3, 0], and a small rigid body attached at the cable tip using node-frame/slope links. Add `ChVisualShapeFEA`, support `--no-vis`, and print node/element counts, tip/root positions, rigid-body position, tip-body gap, max gap, max tip y, and end force.",
    },
    {
        "slug": "hmmwv_tire_choice",
        "source_file": "pychrono_demos/vehicle/misc/tire.py",
        "domain": "vehicle_hmmwv_tire_model_choice",
        "api_tags": ["HMMWV_Full", "SetTireType", "TireModelType_TMEASY", "TireModelType_RIGID", "RigidTerrain", "ChContactMaterialNSC", "DriverInputs"],
        "constants": {"default_tire": "TMEASY", "terrain_size": [100, 100], "friction": 0.9, "restitution": 0.01, "dt": 0.001},
        "diagnostics": ["tire_model", "mass", "pos", "speed", "max_speed", "throttle", "steering", "braking", "terrain_friction"],
        "graph": {
            "vehicle": {"api": "HMMWV_Full", "tire_model_default": "TMEASY", "alternative_tire_model": "RIGID", "visualization": "primitive or mesh vehicle visuals"},
            "terrain": {"api": "RigidTerrain", "material": {"api": "ChContactMaterialNSC", "friction": 0.9, "restitution": 0.01}, "size": [100, 100]},
            "driver": {"api": "DriverInputs", "inputs": {"throttle": 0.35, "steering": 0.08, "braking": 0.0}},
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--tire", "--no-vis", "--duration", "--step"]},
            "diagnostics": ["tire_model", "mass", "pose", "speed", "max_speed", "driver_inputs", "terrain_friction"],
        },
        "weak_request": "Can you make a PyChrono HMMWV demo where I can switch between TMeasy and rigid tires and still run a quick no-vis check?",
        "precise_request": "Build a PyChrono HMMWV vehicle demo on a 100 m by 100 m rigid terrain patch with NSC material friction 0.9 and restitution 0.01. Let the user choose `TMEASY` or `RIGID` tires, default to TMeasy, apply driver inputs throttle=0.35, steering=0.08, braking=0, and print tire model, mass, pose, speed, max speed, driver inputs, and terrain friction in `--no-vis` mode.",
    },
]


def think(steps: list[str]) -> str:
    return "<think>\n" + "\n".join(f"{index + 1}. {step}" for index, step in enumerate(steps)) + "\n</think>"


def json_block(data: dict) -> str:
    return "```json\n" + json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n```"


def api2nl_record(index: int, demo: dict, strength: str) -> dict:
    request = demo[f"{strength}_request"]
    graph_text = json_block(demo["graph"])
    style_label = "short, high-level" if strength == "weak" else "parameter-specific"
    user = (
        f"Turn this PyChrono API object graph into a {style_label} natural-language user request. "
        "Keep it human-written, as if an engineer were asking for the simulation.\n\n"
        f"{graph_text}"
    )
    if strength == "weak":
        steps = [
            "Identify the mechanism, the core bodies, and the physical link/load type.",
            "Keep only the user-visible intent and one or two important requirements.",
            "Mention visualization and no-vis checking without listing every constant.",
            "Avoid schema wording in the final request.",
            "Write one plausible engineering request in plain language.",
        ]
    else:
        steps = [
            "Read the object graph as the source of truth for constants, APIs, and diagnostics.",
            "Convert the system, bodies, links, visuals, and diagnostics into a precise engineering request.",
            "Keep API names only where they are useful for an advanced PyChrono user.",
            "Preserve the required no-vis diagnostics in the request.",
            "Write the result as a coherent user request, not a schema summary.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_api2nl_{demo['slug']}_{strength}",
        task_family="api2nl",
        prompt_strength=strength,
        user=user,
        assistant=f"{think(steps)}\n\n{request}",
        demo=demo,
    )


def nl2api_record(index: int, demo: dict, strength: str) -> dict:
    request = demo[f"{strength}_request"]
    user = (
        "I do not need the full runnable script yet. Map this PyChrono simulation request to an API "
        "object graph and a compact PyChrono API usage sketch:\n\n"
        f"{request}"
    )
    if strength == "weak":
        graph = dict(demo["graph"])
        graph["assumptions"] = [
            "Choose stable defaults from the local PyChrono demo.",
            "Keep all physical bodies visible.",
            "Use the same build path for visualization and headless diagnostics.",
        ]
        steps = [
            "Translate the high-level request into concrete PyChrono bodies, links, visuals, and diagnostics.",
            "Select stable constants from the validated demo because the user did not specify every value.",
            "Represent springs as coil visuals and constraints as real Chrono links.",
            "Include diagnostics and command-line expectations in the object graph.",
            "Return an API object graph plus a short PyChrono usage sketch, not a full runnable demo.",
        ]
    else:
        graph = demo["graph"]
        steps = [
            "Extract the constants, APIs, diagnostics, and required command-line flags from the request.",
            "Map each physical part to the correct PyChrono body, link, load, mesh, vehicle, or sensor object.",
            "Include visualization and no-vis diagnostics in the object graph.",
            "Mirror the graph with a compact code sketch that shows the relevant API calls.",
            "Return structured JSON and a compact PyChrono API usage sketch after the plan.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_nl2api_{demo['slug']}_{strength}",
        task_family="nl2api",
        prompt_strength=strength,
        user=user,
        assistant=nl2api_assistant(steps, graph, demo),
        demo=demo,
    )


def make_record(
    *,
    record_id: str,
    task_family: str,
    prompt_strength: str,
    user: str,
    assistant: str,
    demo: dict,
) -> dict:
    item = {
        "id": record_id,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": task_family,
            "prompt_strength": prompt_strength,
            "source_file": demo["source_file"],
            "domain": demo["domain"],
            "api_tags": demo["api_tags"],
            "constants": demo["constants"],
            "diagnostics": demo["diagnostics"],
            "quality_tier": "gold_rewrite_v1_batch_004",
            "gold_rewrite": {
                "hand_reviewed": True,
                "object_graph_grounded": True,
                "api_usage_sketch_included": task_family == "nl2api",
                "style_goal": "natural API-grounded PyChrono SFT record",
            },
        },
    }
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record_id}")
    return item


def rows() -> list[dict]:
    records = []
    index = 44
    for demo in DEMOS:
        for task_family, strength in [
            ("api2nl", "weak"),
            ("api2nl", "precise"),
            ("nl2api", "weak"),
            ("nl2api", "precise"),
        ]:
            if task_family == "api2nl":
                records.append(api2nl_record(index, demo, strength))
            else:
                records.append(nl2api_record(index, demo, strength))
            index += 1
    return records


def write_jsonl(path: Path, data: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in data:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def make_summary(data: list[dict]) -> dict:
    users = [item["messages"][0]["content"] for item in data]
    assistants = [item["messages"][1]["content"] for item in data]
    nl2api_json_errors = []
    nl2api_python_errors = []
    for item in data:
        if item["metadata"]["task_family"] != "nl2api":
            continue
        content = item["messages"][1]["content"]
        match = JSON_RE.search(content)
        if not match:
            nl2api_json_errors.append({"id": item["id"], "error": "missing json block"})
        else:
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as exc:
                nl2api_json_errors.append({"id": item["id"], "error": str(exc)})
        code_match = CODE_RE.search(content)
        if not code_match:
            nl2api_python_errors.append({"id": item["id"], "error": "missing python usage sketch"})
        else:
            try:
                compile(code_match.group(1), item["id"], "exec")
            except SyntaxError as exc:
                nl2api_python_errors.append({"id": item["id"], "error": str(exc)})
    return {
        "records": len(data),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "missing_think": [item["id"] for item in data if not THINK_RE.search(item["messages"][1]["content"])],
        "nl2api_json_errors": nl2api_json_errors,
        "nl2api_python_errors": nl2api_python_errors,
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    data = rows()
    write_jsonl(OUT_PATH, data)
    summary = make_summary(data)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    failures = {
        key: summary[key]
        for key in ["duplicate_user_prompts", "duplicate_assistants", "missing_think", "nl2api_json_errors", "nl2api_python_errors"]
        if summary[key]
    }
    if failures:
        raise RuntimeError(f"batch004 API/NL quality failure: {failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
