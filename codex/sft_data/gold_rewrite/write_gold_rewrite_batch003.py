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
OUT_PATH = OUT_DIR / "batch_003_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_003_nl2code_gold_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000024_nl2code_tsda_builtin_vs_functor",
        "original_id": "pychrono_manual_gold_v2_000021_05_nl2code_weak",
        "mechanism_title": "linear TSDA compared with custom force functor",
        "mechanism_summary": "Two visible spring-mass systems run side by side, one using built-in TSDA coefficients and one using the same law in a ForceFunctor.",
        "think_steps": [
            "Build two identical visible mass-spring-damper columns in one ChSystemNSC scene.",
            "Use the built-in ChLinkTSDA k/c setters for the first column and a ForceFunctor for the second.",
            "Render both compliant elements with ChVisualShapeSpring so the comparison uses real coil springs.",
            "Use F=-k(x-L0)-c*v for both links and compare the forces directly in no-vis mode.",
            "Print lengths, velocities, forces, force_delta, body positions, and body velocities.",
        ],
        "explanation": "This record is useful for API learning: it shows the same linear spring-damper law once through Chrono's built-in TSDA coefficients and once through a custom force functor, with the force delta printed as the check.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000025_nl2code_seismic_isolation",
        "original_id": "pychrono_manual_gold_v2_000022_05_nl2code_weak",
        "mechanism_title": "stiff vs isolated structure under shaking base input",
        "mechanism_summary": "Two visible structures share the same moving base input, one stiffly connected and one softened by isolation springs.",
        "think_steps": [
            "Create a prescribed shaking base with sinusoidal displacement x=A*sin(2*pi*f*t).",
            "Place a stiff structure and an isolated structure on the same base input for side-by-side comparison.",
            "Use ChLinkTSDA elements for both support systems, with much lower k/c for the isolated case.",
            "Attach coil visuals to each spring so the isolation layer is visible in the viewer.",
            "Print base motion, structural drift, peak drift, spring lengths, and spring forces.",
        ],
        "explanation": "The data point is not just an animation of two boxes. The headless check reports the base input and the relative drift of both structures, so the softer isolation system is measurable.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000026_nl2code_tuned_mass_damper",
        "original_id": "pychrono_manual_gold_v2_000023_05_nl2code_weak",
        "mechanism_title": "tower comparison with tuned mass damper",
        "mechanism_summary": "A plain tower and a tower with a visible absorber mass run side by side to compare vibration response.",
        "think_steps": [
            "Model two flexible tower surrogates with TSDA connections to ground.",
            "Add a small absorber mass on top of the second tower, connected by its own tuned spring-damper.",
            "Render the absorber distinctly and attach coil spring visuals to tower and absorber links.",
            "Track plain tower displacement, damped tower displacement, absorber displacement, and peak response.",
            "Print anchor forces and TMD force so the control mechanism is visible in no-vis output.",
        ],
        "explanation": "This gives a compact tuned-mass-damper training example: the second tower has an extra dynamic absorber, and the output compares peak response rather than only final positions.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000027_nl2code_prismatic_joint_force_vs_body_force",
        "original_id": "pychrono_manual_gold_v2_000025_05_nl2code_weak",
        "mechanism_title": "prismatic slider driven by joint force versus body force",
        "mechanism_summary": "Two prismatic sliders receive equivalent sinusoidal forcing, one through a link force and one through a body force.",
        "think_steps": [
            "Create two identical visible sliders constrained by ChLinkLockPrismatic along x.",
            "Drive one slider using ChLinkForce on the prismatic joint and the other using ChForce on the body.",
            "Use the same sinusoidal force F=A*sin(2*pi*f*t) for both paths.",
            "Compare the two x/vx states and an analytic sinusoidal-force reference in no-vis mode.",
            "Print force, positions, velocities, deltas, analytic x/vx, and analytic error.",
        ],
        "explanation": "This record teaches a practical modeling choice: equivalent loading can be applied at the joint or the body, and the diagnostic checks that both sliders stay numerically aligned.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000028_nl2code_slider_crank_engine",
        "original_id": "pychrono_manual_gold_v2_000026_05_nl2code_weak",
        "mechanism_title": "motorized slider-crank with piston travel check",
        "mechanism_summary": "A visible crank, connecting rod, and piston form a kinematic engine mechanism driven by a rotation motor.",
        "think_steps": [
            "Build a crank, rod, and piston as visible rigid bodies connected by revolute and prismatic joints.",
            "Drive the crank with ChLinkMotorRotationSpeed at pi rad/s.",
            "Use the crank radius and rod length to compute the expected piston x position.",
            "Measure piston travel and kinematic_error in the headless run.",
            "Print crank angle, piston x/vx, travel, expected_x, error, and motor speed.",
        ],
        "explanation": "The example is a real linkage: the piston motion comes from the crank and rod constraints, not from directly prescribing the piston coordinate. The no-vis check compares the simulated piston to the slider-crank geometry.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000029_nl2code_universal_joint_bent_shafts",
        "original_id": "pychrono_manual_gold_v2_000027_05_nl2code_weak",
        "mechanism_title": "driven bent shafts coupled by a universal joint",
        "mechanism_summary": "An input shaft is motor-driven and transfers rotation through a universal joint to an angled output shaft.",
        "think_steps": [
            "Create two visible shafts whose axes differ by a fixed bend angle.",
            "Drive the input shaft with a prescribed rotation angle ramp.",
            "Connect the shafts with ChLinkUniversal and constrain the extra shaft degrees of freedom with cylindrical supports.",
            "Use the bend angle to estimate the expected speed-ratio trend for the no-vis report.",
            "Print input angle, bend angle, shaft angular speeds, ratio, expected_ratio, and ratio_error.",
        ],
        "explanation": "This is an MBS coupling example: the universal joint is the physical constraint, and the speed-ratio diagnostic gives a compact check that the bent-shaft coupling is active.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000030_nl2code_rotational_spring_functor",
        "original_id": "pychrono_manual_gold_v2_000029_05_nl2code_weak",
        "mechanism_title": "tilted revolute body with custom rotational spring torque",
        "mechanism_summary": "A visible body swings about a tilted revolute joint and is resisted by an RSDA torque functor.",
        "think_steps": [
            "Use ChLinkLockRevolute to define the tilted rotation axis and ChLinkRSDA for compliant torque.",
            "Implement the spring-damper torque as T=-k*(angle-rest)-c*omega through a torque functor.",
            "Give the body an initial angular speed so the spring torque changes over time.",
            "Render the rotational spring with ChVisualShapeRotSpring and visible joint/body geometry.",
            "Print angle, rest angle, axis speed, torque, expected_torque, torque_error, and peaks.",
        ],
        "explanation": "The force law lives in the RSDA torque functor, while the revolute joint owns the kinematics. The no-vis output compares Chrono's spring torque to the same formula used by the functor.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000031_nl2code_revolute_limits_pendulum",
        "original_id": "pychrono_manual_gold_v2_000030_05_nl2code_weak",
        "mechanism_title": "revolute pendulum with hard angular stops",
        "mechanism_summary": "A visible pendulum rotates under gravity while revolute joint limits constrain its allowable angle range.",
        "think_steps": [
            "Build a visible pendulum body pinned to ground by ChLinkLockRevolute.",
            "Enable hard rotational limits on the joint from 0 to 0.75*pi radians.",
            "Let gravity drive the pendulum into the stop range rather than prescribing the motion.",
            "Track angle, omega_z, margins to both stops, and range_seen during no-vis simulation.",
            "Print limit_violation so the sample directly checks the hard-stop constraint.",
        ],
        "explanation": "This record shows joint limits as part of the physics model, not as post-processing clamps. The headless check reports whether the simulated angle stayed inside the configured stop range.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000032_nl2code_single_revolute_pendulum",
        "original_id": "pychrono_manual_gold_v2_000031_05_nl2code_weak",
        "mechanism_title": "single red rod pendulum with pivot constraint check",
        "mechanism_summary": "A visible rod swings under gravity about a ground revolute joint.",
        "think_steps": [
            "Create one visible rod body with its center of mass offset from the fixed pivot.",
            "Use ChLinkLockRevolute for the hinge instead of a distance-only approximation.",
            "Let gravity produce the swing and compute a simple energy proxy for drift checks.",
            "Measure pivot_error from the simulated hinge point to the ground pivot.",
            "Print angle, omega_z, body position/velocity, max_pivot_error, y_range, and energy drift.",
        ],
        "explanation": "The red rod is a real rigid body attached by a revolute joint. The pivot-error diagnostic is the key no-vis check because it verifies the hinge constraint directly.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000033_nl2code_double_pendulum",
        "original_id": "pychrono_manual_gold_v2_000032_05_nl2code_weak",
        "mechanism_title": "two-link double pendulum with joint-error checks",
        "mechanism_summary": "Two visible rods form a double pendulum connected by revolute joints under gravity.",
        "think_steps": [
            "Create upper and lower rod bodies with visible cylinder geometry.",
            "Use one revolute joint from ground to the upper rod and another from upper rod to lower rod.",
            "Let gravity drive the nonlinear motion instead of prescribing either angle.",
            "Measure both joint closure errors and track their maxima in no-vis mode.",
            "Print both angles, body positions, angular velocities, joint errors, min lower y, and energy drift.",
        ],
        "explanation": "This is a compact double-pendulum training sample with actual revolute constraints. The no-vis report checks both joint closures, which is more useful than only printing end-effector motion.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000034_nl2code_bushing_loaded_by_distance_link",
        "original_id": "pychrono_manual_gold_v2_000033_05_nl2code_weak",
        "mechanism_title": "flexible bushing mount loaded through a distance link",
        "mechanism_summary": "A cylinder is flexibly mounted to a fixed cube by a bushing while a hanging block loads it through a distance constraint.",
        "think_steps": [
            "Use ChLinkBushing for the compliant mount between the cylinder and fixed support.",
            "Connect a visible hanging block to the cylinder using ChLinkDistance so the load path is constrained.",
            "Set translational and rotational stiffness/damping matrices for the bushing.",
            "Track distance-link error and bushing force to separate constraint quality from compliance response.",
            "Print cylinder position, weight y, link distance/error, max error, bushing force, deflection, and expected static y.",
        ],
        "explanation": "The bushing supplies flexibility; the distance link supplies the hanging load path. The diagnostic reports both link closure and bushing deflection so the model is not judged by visuals alone.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000035_nl2code_gear_constraint_train",
        "original_id": "pychrono_manual_gold_v2_000035_05_nl2code_weak",
        "mechanism_title": "motorized gear constraint train without tooth collision",
        "mechanism_summary": "Motorized cylindrical gears are coupled by Chrono gear constraints, including an epicyclic stage and a bevel side gear.",
        "think_steps": [
            "Represent gears as visible rotating bodies, not as colliding tooth meshes.",
            "Drive the input gear with ChLinkMotorRotationSpeed at the configured motor speed.",
            "Use ChLinkLockGear constraints to impose radius-based angular-velocity relationships.",
            "Include an epicyclic carrier and a bevel side gear as separate constrained elements.",
            "Print gear angular speeds, bevel_error, constraint norms, ratios, and motor angle.",
        ],
        "explanation": "This teaches the intended Chrono pattern for ideal gears: visual cylinders plus gear constraints. The no-vis report checks speed ratios and constraint norms rather than waiting for tooth contact.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000036_nl2code_fea_ancf_cable_tip_load",
        "original_id": "pychrono_manual_gold_v2_000049_05_nl2code_weak",
        "mechanism_title": "ANCF cable with free-end load and attached rigid body",
        "mechanism_summary": "A short ANCF cable mesh is loaded at its free end and connected to a small rigid body at the tip.",
        "think_steps": [
            "Use ChSystemSMC with a ChMesh containing ANCF cable nodes and ChElementCableANCF elements.",
            "Clamp or constrain the root side and apply the configured end force to the free-end node.",
            "Attach a rigid body to the cable tip with node-frame/slope links so the coupling is physical.",
            "Add ChVisualShapeFEA so the flexible cable is visible as an FEA object.",
            "Print node/element counts, tip/root positions, body position, tip-body gap, max gap, max tip y, and end force.",
        ],
        "explanation": "This is an FEA sample, so the visible object should come from the mesh visualization and the checks should report node-level quantities. The tip-body gap verifies the rigid attachment.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000037_nl2code_fea_euler_beam",
        "original_id": "pychrono_manual_gold_v2_000050_05_nl2code_weak",
        "mechanism_title": "Euler beam elements with mixed supports and deflection check",
        "mechanism_summary": "A compact FEA beam model uses Euler beam elements, mixed boundary supports, force and torque loads, and FEA visualization.",
        "think_steps": [
            "Build a ChMesh with ChNodeFEAxyzrot nodes and ChElementBeamEuler elements.",
            "Configure ChBeamSectionEulerAdvanced material/section properties for the elements.",
            "Apply a force to one node and a torque to another while preserving the mixed support modes.",
            "Use ChSolverMINRES and ChVisualShapeFEA for a small stable beam example.",
            "Print node/element counts, node positions, mid displacement, max mid displacement, applied force, torque, and support modes.",
        ],
        "explanation": "The record focuses on the FEA object graph: mesh, nodes, Euler elements, supports, loads, solver, and FEA visualization. The no-vis deflection output makes it testable.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000038_nl2code_fea_ancf_beam_ramped_load",
        "original_id": "pychrono_manual_gold_v2_000053_05_nl2code_weak",
        "mechanism_title": "ANCF cantilever beam with ramped free-end load",
        "mechanism_summary": "An ANCF beam cantilever bends under a ramped z load while HHT time integration reports tip deflection.",
        "think_steps": [
            "Use ChMesh with ANCF beam nodes/elements and the configured beam material parameters.",
            "Clamp the root and apply a free-end load ramp Fz=Fmax*min(t/ramp_time,1).",
            "Use ChSolverMINRES and ChTimestepperHHT for the dynamic flexible-body run.",
            "Render the beam with ChVisualShapeFEA so deformation is visible.",
            "Print element type, node/element counts, tip position, tip displacement, max displacement, tip force, ramp formula, and length.",
        ],
        "explanation": "This is a stronger FEA training record because the load is time dependent. The no-vis check reports the ramp formula and the resulting tip displacement trend.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000039_nl2code_turtlebot_differential_drive",
        "original_id": "pychrono_manual_gold_v2_000057_05_nl2code_weak",
        "mechanism_title": "TurtleBot differential-drive speed switch",
        "mechanism_summary": "A TurtleBot runs on a simple terrain while the left/right wheel speeds switch to demonstrate differential drive.",
        "think_steps": [
            "Create the robot and a flat collision terrain in a ChSystemNSC scene.",
            "Command the active drive wheels with SetMotorSpeed and switch left/right speeds at the configured times.",
            "Use the robot API to read active wheel speed and angular velocity rather than estimating from visuals.",
            "Keep the viewer optional and make the headless run report command mode and contact count.",
            "Print body count, contacts, mode, commanded speeds, measured wheel speeds, wheel angular norms, and switch times.",
        ],
        "explanation": "The robot example keeps the model API front and center: commands go through the TurtleBot wheel motors, and verification reads the active wheel states back from the robot.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000040_nl2code_viper_rover_steering",
        "original_id": "pychrono_manual_gold_v2_000058_05_nl2code_weak",
        "mechanism_title": "Viper rover with steering ramp",
        "mechanism_summary": "A Viper rover drives on simple terrain with a steering command ramp and headless chassis/wheel diagnostics.",
        "think_steps": [
            "Initialize the Viper rover on flat terrain with its DC motor control model.",
            "Apply a steering ramp from zero to max steering and back over the short run.",
            "Call the rover Update path each step so motor and steering commands affect the mechanism.",
            "Measure chassis pose/speed and one wheel angular velocity from the rover API.",
            "Print body count, contacts, chassis state, max speed, steering, max steering, wheel angular norm, and rover mass.",
        ],
        "explanation": "This gives a compact robotics example that still uses the real rover API. The no-vis output proves the steering command and wheel motion are active.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000041_nl2code_hmmwv_path_follower",
        "original_id": "pychrono_manual_gold_v2_000060_05_nl2code_weak",
        "mechanism_title": "HMMWV double-lane-change path follower",
        "mechanism_summary": "A full HMMWV vehicle follows a double-lane-change path on rigid terrain with headless driver diagnostics.",
        "think_steps": [
            "Initialize HMMWV_Full with rigid terrain and a double-lane-change path.",
            "Use ChPathFollowerDriver with lookahead and steering/speed PID gains.",
            "Advance vehicle, terrain, and driver together so inputs come from the controller.",
            "Track speed, throttle, steering, and a sentinel gap to confirm the path-following setup is active.",
            "Print mass, pose, speed, max speed, target speed, throttle, max throttle, steering, max steering, and path gap.",
        ],
        "explanation": "The vehicle data point is intentionally headless-friendly: it exercises the Chrono::Vehicle driver loop and reports controller inputs and vehicle state rather than requiring the GUI.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000042_nl2code_hmmwv_tire_choice",
        "original_id": "pychrono_manual_gold_v2_000061_05_nl2code_weak",
        "mechanism_title": "HMMWV tire model choice smoke test",
        "mechanism_summary": "A HMMWV vehicle can switch between TMeasy and rigid tire models and runs a short rigid-terrain headless check.",
        "think_steps": [
            "Build HMMWV_Full on a rigid terrain patch with configurable tire type.",
            "Expose the tire choice in argparse while defaulting to TMeasy for the weak prompt.",
            "Apply simple driver inputs so vehicle speed changes during the no-vis smoke test.",
            "Report tire model, mass, pose, speed, max speed, throttle, steering, braking, and terrain friction.",
            "Keep visualization optional with the same simulation setup for GUI and headless modes.",
        ],
        "explanation": "This record is about vehicle configuration, so the no-vis report includes the selected tire model and terrain friction as well as basic motion diagnostics.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000043_nl2code_camera_sensor_filter_chain",
        "original_id": "pychrono_manual_gold_v2_000305_05_nl2code_weak",
        "mechanism_title": "orbiting camera sensor with filter-chain inventory",
        "mechanism_summary": "A camera sensor orbits a visible vehicle mesh and reports pose, update rate, resolution, and filter chain headlessly.",
        "think_steps": [
            "Create a ChSystemNSC scene with a visible mesh target for the camera to orbit.",
            "Attach ChCameraSensor to the target/body frame through a ChSensorManager.",
            "Configure update rate, resolution, field of view, lighting, and the camera filter chain.",
            "Use the orbit radius/rate to compute camera pose and expected frame count in the no-vis run.",
            "Print camera pose, orbit angle, update rate, expected frames, resolution, resized output, fov, filters, lights, target visual, body count, and sensor count.",
        ],
        "explanation": "The sensor example is validated by configuration and pose rather than image pixels. The no-vis path reports the camera orbit and filter chain so it can be checked automatically.",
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
            "quality_tier": "gold_rewrite_v1_batch_003",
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
        raise RuntimeError(f"gold rewrite batch003 quality failure: {quality_failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
