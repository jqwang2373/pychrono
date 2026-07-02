#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = ROOT / "codex/sft_data/pychrono_sft_final_quality.jsonl"
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_002_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_002_nl2code_gold_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000004_nl2code_free_mass_constant_velocity",
        "original_id": "pychrono_manual_gold_v2_000111_05_nl2code_weak",
        "mechanism_title": "free point mass with exact constant-velocity check",
        "mechanism_summary": "A visible 1 kg sphere moves in zero gravity with initial velocity 0.5 m/s and no constraints.",
        "think_steps": [
            "Use the simplest baseline first: one free body in ChSystemNSC with gravity set to zero.",
            "Represent the point mass as a visible ChBodyEasySphere and add a fixed rail/scale visual only for context.",
            "Set the initial state to p0=(1.5,1,0) and v0=(0.5,0,0), with no forces or constraints.",
            "Use the closed-form relation x(t)=x0+v0*t for the headless correctness check.",
            "Expose --no-vis, --duration, and --step; print position, velocity, exact_x, x_error, and object counts.",
        ],
        "explanation": "This is a clean baseline for unconstrained motion: the only real dynamic object is the visible sphere, and the no-vis path checks the exact constant-velocity solution instead of relying on a visual impression.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000005_nl2code_prismatic_mass_baseline",
        "original_id": "pychrono_manual_gold_v2_000115_05_nl2code_weak",
        "mechanism_title": "one-dimensional mass guided by a prismatic joint",
        "mechanism_summary": "A visible box mass translates along x through a real prismatic guide in zero gravity.",
        "think_steps": [
            "Build a one-axis dynamics baseline with a 1 kg visible slider and a fixed ground body.",
            "Use ChLinkLockPrismatic so the body is physically constrained to translate only along x.",
            "Set x0=1.5 m and vx0=0.5 m/s, with zero gravity and no applied load.",
            "Add a visible guide/rail so the prismatic constraint is legible in the viewer.",
            "Check x(t)=x0+vx0*t headlessly and also print y/z drift to verify the transverse lock.",
        ],
        "explanation": "The rail is visual, but the one-degree-of-freedom behavior comes from the `ChLinkLockPrismatic`. The headless output is useful because it checks both the expected x motion and the suppressed y/z drift.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000006_nl2code_shaft_rotor_constant_speed",
        "original_id": "pychrono_manual_gold_v2_000116_05_nl2code_weak",
        "mechanism_title": "shaft inertia with visible rotor and exact angle check",
        "mechanism_summary": "A ChShaft rotates at constant speed while a visible rotor body mirrors the shaft angle.",
        "think_steps": [
            "Use ChShaft for the one-dimensional rotational inertia instead of faking the state with a body transform.",
            "Set inertia=1, initial angle=1.5 rad, and omega=0.5 rad/s with no torque input.",
            "Attach a lightweight visual rotor body and update it from the shaft angle during visual playback.",
            "Use theta(t)=theta0+omega0*t as the no-vis reference and report wrapped angle for readability.",
            "Print angle, omega, exact_angle, angle_error, shaft count, and visual-body count.",
        ],
        "explanation": "The dynamic state is carried by `ChShaft`; the rotor is a readable visualization of that state. The no-vis check keeps the training example grounded in the exact constant-speed solution.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000007_nl2code_mass_proportional_gravity",
        "original_id": "pychrono_manual_gold_v2_000117_05_nl2code_weak",
        "mechanism_title": "2 kg mass under mass-proportional downward acceleration",
        "mechanism_summary": "A visible sphere accelerates downward with a=-9.81 m/s^2 from a known starting point.",
        "think_steps": [
            "Represent the test as a single 2 kg visible sphere acted on by the system gravitational acceleration.",
            "Use the downward acceleration a_z=-9.81 m/s^2 so the equivalent load is Fz=m*a_z.",
            "Keep the scene simple with a fixed reference marker/ground visual and no extra constraints.",
            "Check z(t)=z0+0.5*a_z*t^2 and vz(t)=a_z*t in the headless diagnostic.",
            "Print position, velocity, exact z/vz values, errors, mass, acceleration, and force.",
        ],
        "explanation": "This record teaches the difference between mass-proportional acceleration and a constant force: the printed `force_z` is derived from mass times acceleration, while the exact trajectory checks the same acceleration model.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000008_nl2code_planar_mass_point",
        "original_id": "pychrono_manual_gold_v2_000118_05_nl2code_weak",
        "mechanism_title": "2D mass-point baseline constrained to the xy plane",
        "mechanism_summary": "A visible sphere moves in the xy plane with constant x velocity and a planar constraint suppressing z motion.",
        "think_steps": [
            "Use a visible point-mass sphere plus fixed ground in ChSystemNSC.",
            "Constrain the body with ChLinkLockPlanar so the state remains in the xy plane.",
            "Give it x0=1.5 m, y0=1.0 m, and vx0=0.5 m/s in a zero-gravity system.",
            "Add a plane/guide visual that explains the constraint without replacing the real link.",
            "Check exact x motion and report z_plane_error, speed_xy, body count, and link count.",
        ],
        "explanation": "The planar constraint is a real Chrono link, while the visual plane is only a guide. The no-vis diagnostic catches both wrong x integration and accidental out-of-plane drift.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000009_nl2code_planar_rigid_body",
        "original_id": "pychrono_manual_gold_v2_000119_05_nl2code_weak",
        "mechanism_title": "planar rigid body with translation and spin",
        "mechanism_summary": "A visible box translates at constant speed while rotating about z from a known initial angle.",
        "think_steps": [
            "Use a rigid ChBodyEasyBox so both translation and rotation are part of the simulated state.",
            "Initialize x=1.5, y=1.0, vx=0.5, theta=pi/4, and omega_z=0.75*pi in zero gravity.",
            "Add asymmetric marker visuals so spin direction is obvious in the viewer.",
            "Use x(t)=x0+vx*t and theta(t)=theta0+omega_z*t as the verification references.",
            "Print position, velocity, unwrapped angle, wrapped angle, omega_z, and angle/x errors.",
        ],
        "explanation": "This is a compact rigid-body baseline: no joints or loads, just constant translational and angular velocity. The visual marker prevents the rotating box from looking static.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000010_nl2code_prismatic_spring_damper",
        "original_id": "pychrono_manual_gold_v2_000102_05_nl2code_weak",
        "mechanism_title": "prismatic slider with linear coil spring-damper and 1 N load",
        "mechanism_summary": "A visible slider is constrained along x, pulled by a constant load, and attached to ground by a coil-rendered TSDA.",
        "think_steps": [
            "Model a one-axis slider with ChLinkLockPrismatic so only x motion is allowed.",
            "Attach a ChLinkTSDA to ground with k=2000 N/m and c=20 Ns/m, and render it with ChVisualShapeSpring.",
            "Apply a constant 1 N force along x to create a small displacement from rest.",
            "Use the static reference x_static=F/k as a scale check, not as a full transient solution.",
            "Print x, vx, spring length, spring force, static_x, body count, and link count in --no-vis mode.",
        ],
        "explanation": "The sample uses the right separation of concerns: the prismatic joint provides the degree of freedom, the TSDA provides the physical spring-damper, and the coil shape makes the spring visible without turning it into a rigid rod.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000011_nl2code_coordinate_motor_offset",
        "original_id": "pychrono_manual_gold_v2_000106_05_nl2code_weak",
        "mechanism_title": "linear position motor with smooth coordinate command",
        "mechanism_summary": "A visible mass is driven along x by a prescribed coordinate trajectory with a 0.1 m amplitude offset.",
        "think_steps": [
            "Use a physical body and a ChLinkMotorLinearPosition instead of setting body position by hand.",
            "Define the x command with ChFunctionInterp so the prescribed coordinate is smooth and inspectable.",
            "Keep gravity zero and give the mass a clear visual body plus a fixed reference rail.",
            "Compute tracking_error as actual coordinate minus commanded coordinate in the no-vis run.",
            "Print coordinate, command, error, offset amplitude, mass, and object counts.",
        ],
        "explanation": "This turns a coordinate prescription into a runnable Chrono mechanism: the motor link owns the imposed x motion, and the headless output checks whether the body follows the command.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000012_nl2code_torsional_spring_damper",
        "original_id": "pychrono_manual_gold_v2_000107_05_nl2code_weak",
        "mechanism_title": "revolute arm with torsional spring-damper",
        "mechanism_summary": "A visible arm rotates about z, resists motion through an RSDA, and is loaded by a small torque.",
        "think_steps": [
            "Use ChLinkLockRevolute to define the single rotational degree of freedom about z.",
            "Attach ChLinkRSDA for the torsional spring-damper with k=2000 and c=20.",
            "Drive the arm with a constant applied torque so the spring develops a measurable opposing torque.",
            "Use a rotational spring visual/line cues so the torsional element is visible and not confused with a rod.",
            "Print angle_z, omega_z, spring_torque, applied torque, static angle, stiffness, damping, and object counts.",
        ],
        "explanation": "The important API choice is `ChLinkRSDA`: it is the rotational spring-damper, while the revolute joint defines the axis. The diagnostic reports both the dynamic angle and the torque balance scale.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000013_nl2code_cartesian_bushing",
        "original_id": "pychrono_manual_gold_v2_000109_05_nl2code_weak",
        "mechanism_title": "Cartesian bushing spring-damper with coil visual",
        "mechanism_summary": "A visible sphere is held by a 3D bushing at an anchor and pulled down by a small force.",
        "think_steps": [
            "Use ChLinkBushing for the actual 3D Cartesian stiffness/damping rather than separate visual geometry.",
            "Place the anchor at (1,1,0), give the body mass 5 kg, and apply a -5 N y load.",
            "Set the bushing translational stiffness to 5000 N/m and y damping to 250 Ns/m.",
            "Add a ChLinkTSDA with ChVisualShapeSpring only as a coil visualization aligned with the bushing span.",
            "Print displacement, velocity, static_y=F/k, bushing force, damping, load, and visual spring length.",
        ],
        "explanation": "Here the bushing is the physical element and the coil is a readable visual cue. The no-vis report connects the displacement and force scale to the bushing stiffness.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000014_nl2code_nonlinear_coordinate_spring",
        "original_id": "pychrono_manual_gold_v2_000110_05_nl2code_weak",
        "mechanism_title": "one-axis nonlinear coordinate spring-damper",
        "mechanism_summary": "A prismatic mass is loaded along x and resisted by a custom nonlinear spring force.",
        "think_steps": [
            "Use ChLinkLockPrismatic to keep the mass on a single x coordinate.",
            "Attach a TSDA with a custom force functor so the force includes linear, cubic, and damping terms.",
            "Apply a constant external load and render the spring with ChVisualShapeSpring.",
            "Compute the analytic force from the same nonlinear law for the headless check.",
            "Print x, vx, spring length, link force, analytic_force, load, stiffness terms, damping, and object counts.",
        ],
        "explanation": "This record is useful because it shows how to move beyond a purely linear TSDA while keeping the visualization and verification tied to the same one-axis coordinate.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000015_nl2code_rigid_body_bushing_launch",
        "original_id": "pychrono_manual_gold_v2_000114_05_nl2code_weak",
        "mechanism_title": "rigid body launched against a bushing spring-damper",
        "mechanism_summary": "A visible box starts with a very large y velocity and is restrained by a translational bushing.",
        "think_steps": [
            "Use a visible rigid box and initialize it with a large y velocity so the bushing response is obvious.",
            "Attach ChLinkBushing to ground with y stiffness 500 N/m and y damping 5 Ns/m.",
            "Add a coil spring visual aligned to the bushing span so the compliant connection is visible.",
            "Track the y displacement, y velocity, bushing force, and a simple energy proxy in no-vis mode.",
            "Use a small default step because the initial velocity is intentionally aggressive.",
        ],
        "explanation": "The launch speed makes this a stress test for the bushing setup, so the example uses a smaller step and prints both force and an energy proxy instead of only final position.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000016_nl2code_tiny_force_mass",
        "original_id": "pychrono_manual_gold_v2_000133_05_nl2code_weak",
        "mechanism_title": "tiny constant force on a mass point",
        "mechanism_summary": "A 10 kg visible sphere receives a 0.001 N x-force and is checked against constant-acceleration motion.",
        "think_steps": [
            "Use a single visible mass in zero gravity so the tiny applied force is the only acceleration source.",
            "Apply a constant ChForce of 0.001 N along x to a 10 kg body.",
            "Keep a fixed reference rail/scale in the scene so the very small displacement is interpretable.",
            "Use a=F/m, x=x0+0.5*a*t^2, and vx=a*t as the no-vis references.",
            "Print x, vx, exact values, errors, maximum errors, force, mass, acceleration, and object counts.",
        ],
        "explanation": "Because the force is deliberately tiny, the numerical check matters more than the visual motion. The output reports both instantaneous and maximum error against the constant-acceleration reference.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000017_nl2code_rolling_disc_contact",
        "original_id": "pychrono_manual_gold_v2_000103_05_nl2code_weak",
        "mechanism_title": "thin rolling disc contact with slip diagnostic",
        "mechanism_summary": "A narrow wheel rolls on a contact plane with visible geometry and a headless slip-speed check.",
        "think_steps": [
            "Use ChBodyEasyCylinder for a thin visible wheel and ChBodyEasyBox for the ground plane.",
            "Enable NSC contact material properties including rolling and spinning friction settings.",
            "Initialize translational and angular velocity so rolling speed R*omega can be compared with vx.",
            "Use the contact system to report contact count rather than assuming the wheel is touching.",
            "Print position, velocity, omega, rolling_speed, slip_error, contact count, radius, and width.",
        ],
        "explanation": "This is a contact example, not just a kinematic wheel drawing. The no-vis slip diagnostic compares translational speed with rolling speed and also reports whether contact was detected.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000018_nl2code_planar_joint_tsda",
        "original_id": "pychrono_manual_gold_v2_000081_05_nl2code_weak",
        "mechanism_title": "planar box pulled by a visible TSDA coil spring",
        "mechanism_summary": "A box is constrained to a plane and attached to ground by a damped translational spring rendered as a coil.",
        "think_steps": [
            "Use ChLinkLockPlanar to enforce planar motion instead of relying on visual placement alone.",
            "Attach a ChLinkTSDA from the box to a fixed anchor with rest length 1.9 m, k=100, and c=5.",
            "Render the compliant element with ChVisualShapeSpring so the spring is a coil, not a rigid rod.",
            "Track planar violation/max z drift to verify the planar joint while also checking spring length and force.",
            "Print body position, speed, constraint metrics, spring velocity, spring force, and visual-spring status.",
        ],
        "explanation": "The example has two separate pieces of physics: the planar joint controls allowable motion, and the TSDA supplies the force. The coil visual is attached to the TSDA so the viewer shows the actual spring element.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000019_nl2code_distance_pendulum",
        "original_id": "pychrono_manual_gold_v2_000169_05_nl2code_weak",
        "mechanism_title": "distance-constraint pendulum with visible point mass",
        "mechanism_summary": "A bob is held at a fixed 0.8 m distance from an anchor and swings under gravity.",
        "think_steps": [
            "Model the pendulum length with ChLinkDistance so |p_bob-p_anchor|=0.8 m is a real constraint.",
            "Use a visible sphere for the bob and a visible marker at the fixed anchor.",
            "Let gravity drive the swing while the distance link maintains the pendulum radius.",
            "Compute angle, speed, distance, length_error, max_length_error, min_y, and an energy proxy.",
            "Run the same build path in viewer and --no-vis modes for repeatable validation.",
        ],
        "explanation": "This is a constraint pendulum rather than a drawn pendulum. The no-vis report verifies the fixed-length relation directly and gives a few motion summaries for regression checks.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000020_nl2code_stiff_spring_pendulum",
        "original_id": "pychrono_manual_gold_v2_000003_05_nl2code_weak",
        "mechanism_title": "stiff spring pendulum with coil spring and gravity",
        "mechanism_summary": "A visible bob hangs from a fixed anchor through a stiff damped TSDA and moves under gravity.",
        "think_steps": [
            "Use a TSDA spring-damper for the compliant pendulum connection, not a rigid distance link.",
            "Set the bob mass to 2.5 kg, spring rest length to 0.8 m, k=4000 N/m, c=200 Ns/m, and gravity to 9.81.",
            "Add visible anchor and bob bodies and attach ChVisualShapeSpring to the TSDA for the coil.",
            "Use F=-k(x-L0)-c*v as the spring force reference in the diagnostic.",
            "Print length, stretch, spring force, bob position, and speed from the headless run.",
        ],
        "explanation": "The spring is intentionally compliant and stiff, so the diagnostic reports stretch and force rather than only bob coordinates. The visual coil is bound to the same TSDA that produces the force.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000021_nl2code_constrained_spring_x_load",
        "original_id": "pychrono_manual_gold_v2_000013_05_nl2code_weak",
        "mechanism_title": "prismatic mass pulled by x load and coil spring-damper",
        "mechanism_summary": "A mass slides on a prismatic guide, receives a constant x force, and is restrained by a TSDA spring-damper.",
        "think_steps": [
            "Use ChLinkLockPrismatic to create the slider coordinate and suppress transverse motion.",
            "Connect the slider to ground with ChLinkTSDA using length 1.0 m, k=1000 N/m, and c=80 Ns/m.",
            "Apply a constant 10 N x load and render the spring with ChVisualShapeSpring.",
            "Compare the displacement scale with static_ref=F/k and print transverse lock error.",
            "Report displacement, vx, spring length, spring force, static reference, and y/z drift.",
        ],
        "explanation": "This is the pattern a lot of spring-slider demos need: one real joint, one real TSDA, one visible coil, and a diagnostic that checks both the spring force scale and the locked transverse axes.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000022_nl2code_momentum_transfer_contacts",
        "original_id": "pychrono_manual_gold_v2_000024_05_nl2code_weak",
        "mechanism_title": "nearly elastic sphere-row momentum transfer",
        "mechanism_summary": "One incoming sphere strikes a row of six nearly elastic spheres and transfers momentum through contact.",
        "think_steps": [
            "Use ChBodyEasySphere bodies with collision enabled and a nearly elastic NSC contact material.",
            "Place one incoming sphere and a row of target spheres with spacing just above 2R.",
            "Give only the incoming sphere an initial x velocity so contact transfers momentum through the row.",
            "Use the collision system contact count and final sphere velocities as the main diagnostics.",
            "Print sphere count, contact count, x range, incoming and last velocities, and momentum delta.",
        ],
        "explanation": "The mechanism is contact-driven: the row motion comes from collisions, not constraints or prescribed animation. The no-vis output checks contact activity and momentum transfer through the velocity report.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000023_nl2code_newton_cradle_restitution_rows",
        "original_id": "pychrono_manual_gold_v2_000134_05_nl2code_weak",
        "mechanism_title": "Newton-cradle rows comparing restitution values",
        "mechanism_summary": "Several small sphere rows run side-by-side with different restitution coefficients for contact comparison.",
        "think_steps": [
            "Create separate visible rows of contact spheres so each row can use a different restitution value.",
            "Launch one projectile sphere per row and keep the spacing tight enough for cradle-like collisions.",
            "Use NSC contact materials with restitution values 1.0, 0.95, 0.8, and 0.1.",
            "Report contact counts, row count, sphere count, first/projectile velocities, and row kinetic energy.",
            "Keep --no-vis short and deterministic so the contact comparison can be regression-tested.",
        ],
        "explanation": "This record teaches a comparative contact setup: each row uses the same geometry but different restitution, so the no-vis report can summarize how much velocity and energy each row retains.",
    },
]


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1).rstrip() + "\n" if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def load_originals() -> dict[str, dict]:
    wanted = {spec["original_id"] for spec in SPECS}
    found: dict[str, dict] = {}
    with SOURCE_PATH.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item.get("id") in wanted:
                found[item["id"]] = item
    missing = sorted(wanted - set(found))
    if missing:
        raise RuntimeError(f"missing original records: {missing}")
    return found


def build_record(spec: dict, original: dict) -> dict:
    code = extract_code(original["messages"][1]["content"])
    if not code:
        raise RuntimeError(f"missing code block in {spec['original_id']}")

    think = "<think>\n" + "\n".join(
        f"{index + 1}. {step}" for index, step in enumerate(spec["think_steps"])
    ) + "\n</think>"
    assistant = f"{think}\n\n```python\n{code}```\n\n{spec['explanation']}"
    original_meta = original["metadata"]
    text_to_scan = json.dumps(
        {
            "prompt": original["messages"][0]["content"],
            "assistant": assistant,
            "source_file": original_meta.get("source_file"),
        },
        ensure_ascii=False,
    ).lower()
    if PROVENANCE_TOKEN in text_to_scan:
        raise RuntimeError(f"provenance leak in {spec['new_id']}")

    return {
        "id": spec["new_id"],
        "messages": [
            {"role": "user", "content": original["messages"][0]["content"]},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": "nl2code",
            "prompt_strength": original_meta.get("prompt_strength", "weak"),
            "source_file": original_meta.get("source_file"),
            "source_group": original_meta.get("source_group"),
            "domain": original_meta.get("domain"),
            "api_tags": original_meta.get("api_tags", []),
            "constants": original_meta.get("constants", {}),
            "diagnostics": original_meta.get("diagnostics", []),
            "mechanism_title": spec["mechanism_title"],
            "mechanism_summary": spec["mechanism_summary"],
            "requires_no_vis": True,
            "requires_visualization": True,
            "original_record_id": spec["original_id"],
            "quality_tier": "gold_rewrite_v1_batch_002",
            "gold_rewrite": {
                "prompt_preserved": True,
                "assistant_rewritten": True,
                "code_source": "validated broad corpus code block, revalidated for this gold batch",
                "style_goal": "frontier-model-like teaching answer with locally verified PyChrono API",
                "truth_source": "local PyChrono source plus validator",
                "validator_required": True,
            },
        },
    }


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
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
        "source_files": [item["metadata"]["source_file"] for item in data],
    }


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPT_DIR.mkdir(parents=True, exist_ok=True)

    originals = load_originals()
    data = [build_record(spec, originals[spec["original_id"]]) for spec in SPECS]
    write_jsonl(OUT_PATH, data)

    for item in data:
        code = extract_code(item["messages"][1]["content"])
        script_name = item["id"].replace("pychrono_gold_rewrite_v1_", "") + ".py"
        (SCRIPT_DIR / script_name).write_text(code, encoding="utf-8")

    summary = make_summary(data)
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, indent=2, sort_keys=True))

    quality_failures = {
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
    if quality_failures:
        raise RuntimeError(f"gold rewrite batch002 quality failure: {quality_failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
