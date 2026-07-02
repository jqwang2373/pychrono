#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = ROOT / "codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1.jsonl"
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_009_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_009_nl2code_gold_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000216_nl2code_precise_spring_mass",
        "source_id": "pychrono_gold_rewrite_v1_000001_nl2code_spring_mass",
        "prompt": "Build a zero-gravity PyChrono TSDA spring-mass demo with a 1 kg visible sphere initially at x=1.05 m, a fixed anchor at the origin, rest length 1.0 m, stiffness 100 N/m, damping 1 Ns/m, and a real `ChVisualShapeSpring` coil. Include `--no-vis --duration --step` and print x, vx, spring length, extension, link force, analytic `F=-k(x-L0)-c*v`, body count, and link count.",
        "think_steps": [
            "Use ChSystemNSC with gravity set to zero and one fixed anchor plus one visible 1 kg sphere.",
            "Place the sphere at x=1.05 m so the TSDA starts 0.05 m beyond its 1.0 m rest length.",
            "Connect ground to the mass with ChLinkTSDA, k=100 N/m, c=1 Ns/m, and a ChVisualShapeSpring coil.",
            "Use the same build_system path for viewer and --no-vis so validation exercises the actual model.",
            "In the diagnostic, compare Chrono's link force to F=-k(x-L0)-c*v and print object counts.",
        ],
        "explanation": "This precise version fixes the mass, rest length, stiffness, damping, and initial stretch in the request. The generated code keeps the spring physical through `ChLinkTSDA` and visual through `ChVisualShapeSpring`.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000217_nl2code_precise_distance_constraint_mass",
        "source_id": "pychrono_gold_rewrite_v1_000002_nl2code_distance_constraint",
        "prompt": "Create a PyChrono distance-constraint demo with gravity [0, -9.81, 0], a 50 kg visible red sphere initially at [1, 0, 0], a fixed anchor at the origin, and a `ChLinkDistance` target length of 1.0 m. Add a visible anchor marker and a segment cue, support `--no-vis --duration --step`, and print position, current distance, length error, target length, mass, gravity, body count, and link count.",
        "think_steps": [
            "Use ChSystemNSC with -y gravity and a fixed ground body at the anchor frame.",
            "Create a visible 50 kg sphere at [1,0,0] and a visible fixed anchor marker at the origin.",
            "Use ChLinkDistance with target length 1.0 m for the physical constraint; the segment is only a visual cue.",
            "Run the same system in visual and --no-vis modes with a stable 1 ms step.",
            "Report current distance and length_error so the fixed-length constraint is checked directly.",
        ],
        "explanation": "The important modeling choice is `ChLinkDistance`: the visual segment helps the viewer, but the distance link enforces the one-meter relation used in the diagnostic.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000218_nl2code_precise_revolute_torque_arm",
        "source_id": "pychrono_gold_rewrite_v1_000003_nl2code_revolute_torque",
        "prompt": "Build a zero-gravity PyChrono revolute-Z mechanism with one visible rigid arm, inertia_z=1.0, and a `ChLinkLockRevolute` at the origin. Activate the joint `ForceRz` actuator with a constant 1.0 N m torque, add an arm box, hub, and tip marker for visualization, support `--no-vis --duration --step`, and print angle_z, omega_z, expected omega from tau/Izz*t, torque, inertia, body count, and link count.",
        "think_steps": [
            "Use a single rigid arm body with explicit inertia and zero gravity.",
            "Attach box, hub, and tip visuals so rotation about z is visible in the viewer.",
            "Constrain the arm with ChLinkLockRevolute at the origin and drive ForceRz with 1 N m.",
            "Use tau=Izz*alpha to compute expected omega_z=tau/Izz*t for the no-vis check.",
            "Print angle, omega, expected omega, torque, inertia, and object counts.",
        ],
        "explanation": "The code keeps actuation on the revolute joint through `ForceRz`; the visual arm is a real simulated body, not a drawn-only line.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000219_nl2code_precise_free_mass_constant_velocity",
        "source_id": "pychrono_gold_rewrite_v1_000004_nl2code_free_mass_constant_velocity",
        "prompt": "Create a zero-gravity PyChrono baseline with one visible 1 kg sphere at [1.5, 1.0, 0] and initial velocity [0.5, 0, 0], plus a fixed visual rail for scale. Do not add links or loads. Support `--no-vis --duration --step` and print position, velocity, exact_x=x0+vx0*t, x_error, speed, mass, body count, and link count.",
        "think_steps": [
            "Use ChSystemNSC with gravity [0,0,0] and no constraints or loads.",
            "Represent the point mass as a visible ChBodyEasySphere with mass 1 kg.",
            "Initialize p0=[1.5,1,0] and v0=[0.5,0,0], then add a fixed rail only as a visual reference.",
            "Use x(t)=x0+vx0*t as the exact no-vis reference.",
            "Print position, velocity, x error, speed, mass, and object counts.",
        ],
        "explanation": "This is a clean baseline record for unconstrained motion: the absence of links and forces is part of the expected result.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000220_nl2code_precise_prismatic_mass_1d",
        "source_id": "pychrono_gold_rewrite_v1_000005_nl2code_prismatic_mass_baseline",
        "prompt": "Build a zero-gravity PyChrono 1D mass baseline: a visible 1 kg box starts at x=1.5 m with vx=0.5 m/s and is constrained along x by `ChLinkLockPrismatic`. Add a fixed guide rail visual, support `--no-vis --duration --step`, and print x, vx, exact_x=x0+vx0*t, x_error, y/z drift, mass, body count, and link count.",
        "think_steps": [
            "Create a visible slider body and fixed ground in a zero-gravity ChSystemNSC.",
            "Use ChLinkLockPrismatic so the slider has only the x translational degree of freedom.",
            "Initialize x0=1.5 m and vx0=0.5 m/s, with a fixed rail visual for readability.",
            "Use x(t)=x0+vx0*t for the exact check and inspect y/z drift for constraint leakage.",
            "Print x, vx, exact_x, x_error, transverse drift, mass, and counts.",
        ],
        "explanation": "The prismatic guide is a real Chrono link, and the no-vis report verifies both the expected x motion and the locked transverse coordinates.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000221_nl2code_precise_shaft_rotor",
        "source_id": "pychrono_gold_rewrite_v1_000006_nl2code_shaft_rotor_constant_speed",
        "prompt": "Create a PyChrono rotational 1D baseline using `ChShaft` with inertia 1.0 kg m^2, initial angle 1.5 rad, and angular speed 0.5 rad/s. Add a visible rotor body with a disk and marker that follows the shaft angle, support `--no-vis --duration --step`, and print angle, omega, exact_angle=theta0+omega0*t, angle error, wrapped angle, shaft count, and visual-body count.",
        "think_steps": [
            "Use ChShaft for the one-dimensional rotational state rather than a free rigid body.",
            "Set inertia=1.0, initial angle=1.5 rad, and omega=0.5 rad/s with no applied torque.",
            "Drive a fixed rotor visual from the shaft angle so the state is readable in the viewer.",
            "Use theta(t)=theta0+omega0*t as the exact no-vis reference.",
            "Print shaft angle, angular speed, error, wrapped angle, and object counts.",
        ],
        "explanation": "This record teaches the dedicated 1D rotational API: `ChShaft` owns the dynamics while the rotor body visualizes the shaft state.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000222_nl2code_precise_mass_proportional_gravity",
        "source_id": "pychrono_gold_rewrite_v1_000007_nl2code_mass_proportional_gravity",
        "prompt": "Build a PyChrono gravity-load baseline with one visible 2 kg sphere initially at [1, 0, 0] and system acceleration [0, 0, -9.81]. Add a fixed reference marker, support `--no-vis --duration --step`, and print position, velocity, exact_z=0.5*a*t^2, z_error, exact_vz=a*t, vz_error, mass, acceleration_z, force_z=m*a, and body count.",
        "think_steps": [
            "Set system gravity to [0,0,-9.81] so the acceleration is mass-proportional.",
            "Use one visible 2 kg sphere at [1,0,0] plus a fixed reference marker.",
            "Do not add constraints; the exact motion is z=0.5*a*t^2 and vz=a*t from rest.",
            "Print both z and vz errors because the integration check is headless.",
            "Include mass, acceleration, and force_z=m*a to connect load and trajectory.",
        ],
        "explanation": "The code uses Chrono's gravitational acceleration for a mass-proportional load, then checks the exact constant-acceleration trajectory in no-vis mode.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000223_nl2code_precise_planar_mass_point",
        "source_id": "pychrono_gold_rewrite_v1_000008_nl2code_planar_mass_point",
        "prompt": "Create a zero-gravity PyChrono planar mass-point baseline: a visible 1 kg sphere starts at [1.5, 1.0, 0] with velocity [0.5, 0, 0] and is constrained to the xy plane by `ChLinkLockPlanar`. Add a thin plane visual, support `--no-vis --duration --step`, and print position, velocity, exact x, x error, z-plane error, xy speed, mass, body count, and link count.",
        "think_steps": [
            "Use a visible sphere and fixed ground in a zero-gravity ChSystemNSC.",
            "Constrain the sphere to the xy plane with ChLinkLockPlanar.",
            "Initialize p0=[1.5,1,0] and v0=[0.5,0,0], and add a plane visual as context.",
            "Use the exact x motion and z_plane_error to verify both integration and the planar lock.",
            "Print position, velocity, speed_xy, mass, body count, and link count.",
        ],
        "explanation": "The plane visual is only a cue; the actual 2D behavior comes from `ChLinkLockPlanar`, which the z-plane diagnostic checks.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000224_nl2code_precise_planar_rigid_body",
        "source_id": "pychrono_gold_rewrite_v1_000009_nl2code_planar_rigid_body",
        "prompt": "Build a zero-gravity PyChrono planar rigid-body baseline with a visible 1 kg box at x=1.5, y=1.0, vx=0.5, initial yaw pi/4, and initial omega_z=0.75*pi. Add an asymmetric marker so the spin is visible, support `--no-vis --duration --step`, and print position, velocity, exact x, x error, unwrapped theta, wrapped rotation z, omega_z, and wrapped angle error.",
        "think_steps": [
            "Use a rigid box body so translation and yaw are both simulated state variables.",
            "Initialize position, velocity, yaw pi/4, and omega_z=0.75*pi in zero gravity.",
            "Attach an asymmetric marker so the visual body clearly shows rotation.",
            "Use exact x motion and exact theta progression as the no-vis references.",
            "Print position, velocity, wrapped/unwrapped angle, omega_z, and errors.",
        ],
        "explanation": "This precise prompt fixes both the translational and angular initial state; the output checks constant linear and angular motion.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000225_nl2code_precise_prismatic_spring",
        "source_id": "pychrono_gold_rewrite_v1_000010_nl2code_prismatic_spring_damper",
        "prompt": "Create a zero-gravity PyChrono prismatic slider: a visible box constrained along x by `ChLinkLockPrismatic`, attached to ground by a `ChLinkTSDA` with k=2000 N/m and c=20 Ns/m, rendered with `ChVisualShapeSpring`, and pulled by a 1 N x load. Support `--no-vis --duration --step` and print x, vx, spring length, spring force, static_x=F/k, body count, and link count.",
        "think_steps": [
            "Use ChLinkLockPrismatic to define the slider's single x degree of freedom.",
            "Attach a ChLinkTSDA to ground with k=2000 N/m and c=20 Ns/m.",
            "Render the TSDA with ChVisualShapeSpring so the compliant element is a coil.",
            "Apply a 1 N x load and compare displacement scale to static_x=F/k.",
            "Print x, vx, spring length, spring force, static reference, and object counts.",
        ],
        "explanation": "This precise version makes the load and spring parameters explicit, while the no-vis diagnostic reports the force and static displacement scale.",
    },
]


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1).rstrip() + "\n" if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def load_sources() -> dict[str, dict]:
    wanted = {spec["source_id"] for spec in SPECS}
    found = {}
    with SOURCE_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item["id"] in wanted:
                found[item["id"]] = item
    missing = sorted(wanted - set(found))
    if missing:
        raise RuntimeError(f"missing source code records: {missing}")
    return found


def build_record(spec: dict, source: dict) -> dict:
    code = extract_code(source["messages"][1]["content"])
    if not code:
        raise RuntimeError(f"missing code in {spec['source_id']}")
    code = code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "precise"', 1)
    think = "<think>\n" + "\n".join(
        f"{index + 1}. {step}" for index, step in enumerate(spec["think_steps"])
    ) + "\n</think>"
    assistant = f"{think}\n\n```python\n{code}```\n\n{spec['explanation']}"
    meta = source["metadata"]
    item = {
        "id": spec["new_id"],
        "messages": [
            {"role": "user", "content": spec["prompt"]},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": "nl2code",
            "prompt_strength": "precise",
            "source_file": meta.get("source_file"),
            "source_group": meta.get("source_group"),
            "domain": meta.get("domain"),
            "api_tags": meta.get("api_tags", []),
            "constants": meta.get("constants", {}),
            "diagnostics": meta.get("diagnostics", []),
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_code_record_id": spec["source_id"],
            "quality_tier": "gold_rewrite_v1_batch_009",
            "gold_rewrite": {
                "prompt_strengthened": True,
                "assistant_rewritten": True,
                "code_source": "validated gold nl2code record, revalidated for this precise batch",
                "style_goal": "precise-parameter PyChrono code-generation answer",
                "teacher_reference_style_pass": True,
                "teacher_reference_use": "style and structure only, corrected against local PyChrono truth",
                "truth_source": "local validated PyChrono code plus validator",
                "validator_required": True,
            },
        },
    }
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {spec['new_id']}")
    return item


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
    thinks = [extract_think(text) for text in assistants]
    codes = [extract_code(text) for text in assistants]
    return {
        "records": len(data),
        "task_family": "nl2code",
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_think_blocks": len(thinks) - len(set(thinks)),
        "duplicate_code_blocks": len(codes) - len(set(codes)),
        "missing_think": sum(1 for think in thinks if not think),
        "missing_code": sum(1 for code in codes if not code),
        "missing_no_vis": [item["id"] for item, code in zip(data, codes) if "--no-vis" not in code],
        "missing_duration": [item["id"] for item, code in zip(data, codes) if "--duration" not in code],
        "missing_step": [item["id"] for item, code in zip(data, codes) if "--step" not in code],
        "families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
        "source_files": [item["metadata"]["source_file"] for item in data],
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPT_DIR.mkdir(parents=True, exist_ok=True)
    sources = load_sources()
    data = [build_record(spec, sources[spec["source_id"]]) for spec in SPECS]
    write_jsonl(OUT_PATH, data)
    for item in data:
        code = extract_code(item["messages"][1]["content"])
        script_name = item["id"].replace("pychrono_gold_rewrite_v1_", "") + ".py"
        (SCRIPT_DIR / script_name).write_text(code, encoding="utf-8")
    summary = make_summary(data)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    failures = {
        key: summary[key]
        for key in [
            "duplicate_user_prompts",
            "duplicate_assistants",
            "duplicate_think_blocks",
            "duplicate_code_blocks",
            "missing_think",
            "missing_code",
            "missing_no_vis",
            "missing_duration",
            "missing_step",
        ]
        if summary[key]
    }
    if failures:
        raise RuntimeError(f"batch009 precise nl2code quality failure: {failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
