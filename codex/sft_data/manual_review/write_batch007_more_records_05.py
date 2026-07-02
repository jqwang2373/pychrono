#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_007_accepted_partial.jsonl"


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step.rstrip('.')}." for i, step in enumerate(steps, 1)) + "\n</think>"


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


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def rigid_tutorial_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000141"
    diagnostics = ["angle_z", "omega_z", "tip", "com", "pivot_error", "max_pivot_error", "max_abs_angle", "energy_delta", "mass", "inertia_pivot_z", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_tutorial.py",
        "source_group": "ports",
        "domain": "rigid_body_revolute_tutorial",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute", "TransformPointLocalToParent"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "GRAVITY": 9.81, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "single rigid link revolute tutorial",
        "mechanism_summary": "A 1 m rigid box link with density 5000 kg/m^3 is pinned at the origin by a z-axis revolute joint and swings under gravity with visible endpoint and pivot markers.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with pivot-error, tip, angle, angular velocity, and energy diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "link", "api": "ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "density": 5000.0, "initial_com": [0.5, 0, 0], "visual": "red bar with endpoint markers"},
            {"name": "pivot_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "black pivot marker"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "between": ["link", "ground"], "pivot": [0, 0, 0], "axis": "z"}],
        "validation": {"equations": ["pivot_error=||link.TransformPointLocalToParent((-L/2,0,0))||", "I_pivot=I_com+m*(L/2)^2", "E=m*g*y+0.5*I_pivot*wz^2"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a simple PyChrono rigid-link tutorial: one visible bar pinned at the origin, swinging under gravity, with a headless pivot-error check?"
    precise_prompt = "Write a PyChrono revolute rigid-link tutorial with gravity (0,-9.81,0), a 1.0 by 0.1 by 0.1 m ChBodyEasyBox at density 5000, COM initially at (0.5,0,0), a ChLinkLockRevolute at the origin about z, visible endpoint markers and a pivot marker, dt=0.001, and no-vis diagnostics for angle_z, omega_z, tip, COM, pivot_error, max_pivot_error, max_abs_angle, energy_delta, mass, pivot inertia, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this revolute-link graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a single rigid link pinned at the origin", "Use ChBodyEasyBox for the visible bar", "Use ChLinkLockRevolute for the z-axis pivot", "Use endpoint and pivot markers to make the joint readable", "Ask for pivot_error, angle, angular velocity, and energy diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this revolute-link graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve length, width, density, gravity, COM position, and timestep", "Map the pivot to a ChLinkLockRevolute at the origin", "Compute mass from density times volume", "Use TransformPointLocalToParent for the pivot closure check", "Require I_pivot and mechanical-energy diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a single rigid bar pinned at one end under gravity.", think("Use ChSystemNSC with -y gravity", "Use a visible ChBodyEasyBox for the bar", "Use fixed ground and a ChLinkLockRevolute at the root", "Add marker spheres for the pivot and endpoints", "Validate with pivot error, tip position, angle, and energy drift") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 1 m by 0.1 m by 0.1 m box link, density 5000, pinned at the origin with a z revolute joint.", think("Map density and dimensions to ChBodyEasyBox", "Place the COM at L/2 from the pivot", "Map the pivot to ChLinkLockRevolute", "Map the root check to TransformPointLocalToParent((-L/2,0,0))", "Map validation to mass, pivot inertia, energy delta, and max pivot error") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose L=1 m, width=0.1 m, density=5000, and gravity in -y", "Create a visible ChBodyEasyBox with endpoint markers", "Place the COM half a link length from the origin", "Attach the root to fixed ground with ChLinkLockRevolute", "Add a visible fixed pivot marker", "Compute pivot_error from the local root transformed to world coordinates", "Print angle_z, omega_z, tip, COM, energy_delta, mass, inertia, and counts") + "\n\n" + code_answer("rigid_body_revolute_tutorial_curated.py", "weak") + "\n\nThe pivot-error diagnostic confirms the visible bar is actually constrained, not just animated around a point.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact dimensions, density, gravity, COM position, and step", "Build the bar with ChBodyEasyBox and marker spheres", "Initialize the revolute frame at the origin", "Use I_pivot=I_com+m*(L/2)^2 for the energy proxy", "Track max_abs_angle and max_pivot_error during integration", "Print the requested no-vis diagnostics", "Keep the program extractable with argparse --no-vis, --duration, and --step") + "\n\n" + code_answer("rigid_body_revolute_tutorial_curated.py", "precise") + "\n\nThis is a minimal but real rigid-body joint example with visual and numerical checks tied to the same pivot.", metadata),
        record(prefix, 7, "repair", "mixed", "My rigid-link tutorial just rotates a box visually, and I cannot tell whether the pivot is physically constrained. What should I repair?", think("Keep the mechanism as a single rigid link under gravity", "Add fixed ground and a real ChLinkLockRevolute at the root", "Place the COM half a link length from the pivot", "Add visible pivot and endpoint markers", "Validate with pivot_error and energy_delta") + "\n\nTargeted repair:\n- Add a real `ChLinkLockRevolute` between the link and fixed ground at the origin.\n- Position the link COM at `(L/2,0,0)` so the left endpoint lies on the pivot.\n- Add visible endpoint and pivot markers so the joint is readable.\n- Add `--no-vis` diagnostics for `pivot_error`, `angle_z`, `omega_z`, `tip`, and `energy_delta`.", metadata),
    ]


def rolling_disc_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000142"
    diagnostics = ["wheel", "vel", "omega", "contacts", "max_contacts", "min_height", "height_error", "slip_proxy", "max_abs_slip_proxy", "max_speed", "force_indicator", "radius", "arm_length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_disc_tangential_forces.py",
        "source_group": "ports",
        "domain": "articulated_rolling_disc_tangential",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChLinkLockSpherical", "ChLinkLockRevolute", "SetCollisionSystemType"],
        "constants": {"MASS": 30.0, "RADIUS": 1.8, "ARM_LENGTH": 3.0, "WIDTH": 0.1, "INERTIA_RADIUS": 1.2, "NORMAL_FORCE_REFERENCE": 400.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "articulated rolling disc tangential contact",
        "mechanism_summary": "A large collision-enabled wheel rolls on a high-friction ground plane while attached to a visible arm by a revolute axle and to a fixed spherical support at the arm root.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with contact, height, slip-proxy, angular-velocity, and force-indicator diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81], "collision": "BULLET"},
        "material": {"api": "ChContactMaterialNSC", "friction": 1.0, "rolling_friction": 0.0, "spinning_friction": 0.0, "restitution": 0.0},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "collision": True, "fixed": True},
            {"name": "arm", "api": "ChBodyEasyBox", "length": 3.0, "visual": "red support arm"},
            {"name": "wheel", "api": "ChBodyEasyCylinder", "axis": "x", "radius": 1.8, "width": 0.1, "mass": 30.0, "visual": "blue disc with white spokes", "collision": True},
        ],
        "links": [{"api": "ChLinkLockSpherical", "role": "arm root support"}, {"api": "ChLinkLockRevolute", "role": "wheel axle", "axis": "x"}],
        "validation": {"equations": ["omega_z=sqrt(R*(N-m*g)/(m*r_i^2))", "omega_x=-(arm_length/R)*omega_z", "slip_proxy=v_y+omega_x*R"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono articulated rolling-disc demo with a big wheel on a plane, an arm support, and no-vis contact/slip diagnostics?"
    precise_prompt = "Write a PyChrono articulated rolling-disc contact demo with gravity (0,0,-9.81), Bullet collision, friction 1.0, a fixed ground plane, a 3 m visible arm rooted by ChLinkLockSpherical at height R=1.8, a 30 kg ChBodyEasyCylinder wheel along x with radius 1.8, width 0.1, inertia radius 1.2, white spoke visuals, a ChLinkLockRevolute axle at the arm end, initial omega_z from sqrt(R*(400-m*g)/(m*1.2^2)), omega_x=-(3/R)*omega_z, dt=0.001, and no-vis diagnostics for wheel position, velocity, omega, contacts, max contacts, min height, height error, slip proxy, max slip proxy, max speed, force indicator, radius, arm length, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this rolling-disc graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a wheel rolling while attached to an articulated arm", "Use Bullet contact and a high-friction NSC material", "Use ChLinkLockSpherical for the arm root and ChLinkLockRevolute for the axle", "Initialize omega_x and omega_z from the rolling-disc relation", "Ask for contacts, height, slip proxy, and force indicator") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this rolling-disc graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve mass, radius, arm length, inertia radius, normal-force reference, and step", "Map the wheel to a collision-enabled x-axis cylinder", "Map the support arm to a visible box", "Use the kinematic equations for initial angular rates", "Require contact, slip, height, and angular-velocity diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for an articulated rolling wheel on a high-friction plane.", think("Use ChSystemNSC with z gravity and Bullet collision", "Use ChContactMaterialNSC with high friction", "Use ChBodyEasyCylinder for the wheel", "Constrain the arm root with ChLinkLockSpherical and the axle with ChLinkLockRevolute", "Validate with contact count, slip_proxy, height, and wheel omega") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 30 kg, R=1.8 rolling disc at the end of a 3 m support arm with spherical root support and revolute axle.", think("Map ground and wheel to collision-enabled contact bodies", "Map the arm to a visible rigid box", "Map root support to ChLinkLockSpherical", "Map the axle to ChLinkLockRevolute along x", "Map diagnostics to contacts, slip proxy, force indicator, and height error") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with -z gravity and Bullet collision", "Create high-friction NSC material for ground and wheel", "Build fixed ground, visible arm, and collision-enabled wheel with spokes", "Add ChLinkLockSpherical at the arm root", "Add ChLinkLockRevolute for the wheel axle", "Set initial rates from omega_z=sqrt(R*(N-m*g)/(m*r_i^2)) and omega_x=-(A/R)*omega_z", "Print contact count, slip_proxy, height, omega, force_indicator, and counts") + "\n\n" + code_answer("articulated_rolling_disc_tangential_curated.py", "weak") + "\n\nThe force indicator is a compact headless proxy for the changing tangential/contact state of the rolling assembly.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use the exact wheel mass, radius, width, inertia radius, arm length, material settings, and timestep", "Enable collision on ground and wheel", "Place the spherical support at wheel radius height", "Initialize wheel translational and angular velocity consistently", "Track contacts and min height during the run", "Compute slip_proxy=v_y+omega_x*R", "Print all requested contact and kinematic diagnostics") + "\n\n" + code_answer("articulated_rolling_disc_tangential_curated.py", "precise") + "\n\nThis is a contact-based rolling-disc training example with both joint constraints and contact diagnostics.", metadata),
        record(prefix, 7, "repair", "mixed", "My rolling-disc arm demo looks right, but the wheel has no collision material and I only print its position. What should I repair?", think("Keep the intended model as a contact rolling disc on an articulated arm", "Enable collision and assign ChContactMaterialNSC to wheel and ground", "Use ChLinkLockSpherical for the arm root and ChLinkLockRevolute for the axle", "Initialize angular and translational rates from the rolling relation", "Validate contacts, slip_proxy, height_error, and omega") + "\n\nTargeted repair:\n- Use a collision-enabled `ChBodyEasyCylinder` for the wheel and `ChBodyEasyBox` for the ground.\n- Assign an NSC material with friction to both contact bodies and enable Bullet collision.\n- Keep the support arm and axle as real Chrono links, not just visual geometry.\n- Add no-vis diagnostics for `contacts`, `max_contacts`, `height_error`, `slip_proxy`, and wheel angular velocity.", metadata),
    ]


def mixed_chain_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000143"
    diagnostics = ["last_pos", "last_vel", "slider_slide", "slider_lateral_error", "max_slider_slide", "max_lateral_error", "tip_force_z", "k", "c", "link_bodies", "joints", "bushings", "bodies", "chrono_links"]
    metadata = {
        "source_file": "pychrono_demos/ports/revolute_prismatic_joint_test.py",
        "source_group": "ports",
        "domain": "revolute_prismatic_bushing_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChLinkLockPrismatic", "ChLinkBushing", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChMatrix66d"],
        "constants": {"LENGTH": 0.4, "WIDTH": 0.1, "SPRING": 500.0, "DAMPING": 10.0, "TIP_FORCE_Z": 20.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "mixed revolute-prismatic bushing chain",
        "mechanism_summary": "Five visible rigid links are connected by revolute joints except for a middle prismatic joint, where a six-DOF bushing and a coil visual represent a spring-damper limiting the slider motion under a +z tip force.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with slider slide/lateral error, tip state, force, bushing, and link-count diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [{"api": "ChBodyEasyBox", "count": 5, "size": [0.4, 0.1, 0.1], "visual": "blue chain links"}, {"name": "ground", "api": "ChBody", "fixed": True}],
        "links": [{"api": "ChLinkLockRevolute", "count": 4, "axes": ["z", "x", "z", "z"]}, {"api": "ChLinkLockPrismatic", "role": "middle slider", "axis": "y"}, {"api": "ChLinkBushing", "role": "slider spring-damper", "translational_k": 500.0, "translational_c": 10.0}, {"api": "ChLinkTSDA", "role": "coil visual for slider compliance", "visual": "coil"}],
        "loads": [{"api": "ChForce", "body": "last link", "F_z": 20.0}],
        "validation": {"equations": ["slide=dot(body2.pos-nominal, slider_axis)", "lateral_error=||delta-slide*axis||"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you build a PyChrono chain with mostly revolute joints but one prismatic slider in the middle, plus a spring-damper limiter and useful headless diagnostics?"
    precise_prompt = "Write a PyChrono mixed joint chain with five visible 0.4 by 0.1 by 0.1 m box links under gravity, revolute joints on links 0,1,3,4 with axes z, x, z, z, a middle ChLinkLockPrismatic with global y axis, a ChLinkBushing at the prismatic joint with translational stiffness 500 N/m and damping 10 Ns/m, a zero-force ChLinkTSDA with ChVisualShapeSpring as the visible coil at the slider, a +20 N z ChForce on the final link, dt=0.001, and no-vis diagnostics for last-link position/velocity, slider slide, lateral error, max slide, max lateral error, tip force, k, c, link count, joint count, bushing count, body count, and Chrono link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this mixed-joint chain graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a five-link chain with one slider among revolute joints", "Use ChLinkLockPrismatic for the middle joint", "Use ChLinkBushing for the slider spring-damper", "Use ChLinkTSDA only as a visible coil for the limiter", "Ask for slide, lateral error, tip state, and link counts") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this mixed-joint chain graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve link size, gravity, joint axes, bushing k/c, tip force, and timestep", "Map four joints to ChLinkLockRevolute", "Map the middle joint to ChLinkLockPrismatic", "Map spring-damper compliance to ChLinkBushing and coil visualization", "Require slider projection and lateral-error diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a rigid-link chain with a prismatic spring-damper stage.", think("Use ChSystemNSC with gravity", "Use ChBodyEasyBox for all links", "Use revolute joints for the non-sliding stages", "Use ChLinkLockPrismatic plus ChLinkBushing for the sliding stage", "Validate with slide, lateral error, tip force, and object counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a five-link chain where the third connection is prismatic with k=500, c=10, and the final link gets Fz=20.", think("Map the five boxes to visible link bodies", "Map the third connection to a y-axis ChLinkLockPrismatic", "Map k and c to diagonal ChMatrix66d values for ChLinkBushing", "Map the force to ChForce.SetF_z", "Map validation to slider_slide, lateral_error, max values, and counts") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create five visible rigid box links under gravity", "Attach them in sequence with revolute joints except for the middle prismatic joint", "Build a joint frame from each requested global axis", "Add ChLinkBushing at the prismatic stage with translational k and c", "Add ChLinkTSDA with ChVisualShapeSpring for the visible slider coil", "Apply +20 N in z to the last link", "Print last-link state, slider slide/lateral error, max values, stiffness, damping, and counts") + "\n\n" + code_answer("revolute_prismatic_bushing_chain_curated.py", "weak") + "\n\nThe slider diagnostics separate allowed motion along the prismatic axis from unwanted lateral drift.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link dimensions, axes, spring, damping, load, and timestep", "Create each link with a visible shape", "Use ChLinkLockRevolute and ChLinkLockPrismatic rather than visual-only constraints", "Use ChLinkBushing for translational compliance at the slider", "Render the limiter as a coil spring, not a rod", "Measure slide by projecting displacement onto the slider axis", "Print all requested no-vis diagnostics") + "\n\n" + code_answer("revolute_prismatic_bushing_chain_curated.py", "precise") + "\n\nThis record combines joint selection, bushing compliance, spring visualization, and headless constraint diagnostics.", metadata),
        record(prefix, 7, "repair", "mixed", "My mixed joint chain uses a visual spring near the slider, but it does not actually limit the prismatic motion and I cannot measure slider drift. What should I repair?", think("Keep the mechanism as a revolute-prismatic rigid-link chain", "Use ChLinkLockPrismatic for the slider degree of freedom", "Add ChLinkBushing with translational stiffness and damping", "Keep a ChLinkTSDA coil only for readable visualization if needed", "Validate slide and lateral_error separately") + "\n\nTargeted repair:\n- Add a real `ChLinkBushing` at the prismatic joint with the translational stiffness/damping matrix.\n- Keep `ChVisualShapeSpring` for the visible coil; do not rely on a decorative spring alone for compliance.\n- Compute `slider_slide=dot(delta, axis)` and `slider_lateral_error=||delta-slider_slide*axis||`.\n- Print last-link state, slider metrics, and link/bushing counts in `--no-vis`.", metadata),
    ]


def right_angle_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000144"
    diagnostics = ["load", "load_ratio", "elbow_disp", "tip_disp", "max_elbow_z", "max_tip_z", "critical_load_ref", "ref_z_at_critical", "tip_z_error_vs_ref", "elements", "nodes"]
    metadata = {
        "source_file": "pychrono_demos/ports/right_angle_frame.py",
        "source_group": "ports",
        "domain": "right_angle_frame_static_load",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeSegment", "ChLineSegment"],
        "constants": {"LENGTH": 0.24, "N_ELEMENTS": 16, "FINAL_LOAD_X": 1.2, "FINAL_LOAD_Z": 0.0012, "CRITICAL_LOAD_REF": 1.088, "REF_Z_AT_CRITICAL": 0.035, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_007_partial",
        "mechanism_title": "right-angle frame static load replay",
        "mechanism_summary": "A thin right-angle frame with 16 segments per leg is driven through a smooth static load path and rendered with mutable segment visuals, nodes, elbow/tip markers, and load-arrow diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with load ratio, elbow/tip displacement, maximum z displacement, and reference-load diagnostics."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "frame": {"shape": "right angle", "leg_length": 0.24, "segments_per_leg": 16, "visual": "mutable ChVisualShapeSegment plus node spheres"},
        "load_path": {"final_load": [1.2, 0, 0.0012], "smooth_factor": "tau^2*(3-2*tau)", "critical_load_ref": 1.088, "reference_z_at_critical": 0.035},
        "markers": [{"name": "elbow", "visual": "yellow sphere"}, {"name": "loaded_tip", "visual": "red sphere"}, {"name": "load_arrow", "api": "ChVisualShapeSegment"}],
        "validation": {"equations": ["load_ratio=load_x/critical_load_ref", "tip_z_error=tip_z-ref_z_at_critical*load_ratio"], "diagnostics": diagnostics},
    }
    weak_prompt = "Can you make a PyChrono right-angle frame demo that replays a static load path, shows the frame deformation, and prints elbow/tip displacement checks?"
    precise_prompt = "Write a PyChrono right-angle frame static-load replay with two 0.24 m legs, 16 visual segments per leg, smooth load factor tau^2*(3-2*tau), final load (1.2,0,0.0012), critical load reference 1.088, reference z displacement 0.035, mutable segment visuals, visible node spheres, elbow and loaded-tip markers, a load arrow, dt=0.001, and no-vis diagnostics for load, load_ratio, elbow displacement, tip displacement, max elbow/tip z, critical load reference, reference z, tip_z_error_vs_ref, element count, and node count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this right-angle-frame graph into a natural PyChrono request.\n\n" + json_block(graph), think("Read the graph as a static right-angle frame load replay", "Use mutable segment visuals and node spheres for the deformed frame", "Use a smooth load factor to move through the load path", "Track elbow and tip displacement", "Ask for load_ratio and reference z-error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this right-angle-frame graph into a parameter-specific request.\n\n" + json_block(graph), think("Preserve leg length, segment count, final load, critical load, reference z, and step", "Map the frame to ChVisualShapeSegment bodies and node spheres", "Map the load arrow to a mutable segment", "Use load_ratio=load_x/Pcr for validation", "Require elbow/tip displacement and max z diagnostics") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a right-angle frame static load visualization with displacement checks.", think("Use ChSystemNSC as the visualization host", "Use ChVisualShapeSegment for the frame centerline", "Use ChBodyEasySphere for frame nodes and sensor markers", "Use a smooth static load path", "Validate with load ratio and elbow/tip displacement") + "\n\n" + json_block(graph), metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 0.24 m by 0.24 m right-angle frame with 16 segments per leg and final load (1.2,0,0.0012).", think("Map the two frame legs to 32 mutable segments", "Map the 33 frame nodes to visible sphere bodies", "Map elbow and tip to highlighted markers", "Map the load to tau^2*(3-2*tau)", "Map validation to load_ratio, tip_z_error_vs_ref, and max z displacement") + "\n\n" + json_block(graph), metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Choose a 0.24 m right-angle frame with 16 segments per leg", "Define a smooth load path from zero to the final force", "Compute deformed frame points from the load ratio", "Create fixed segment bodies and node spheres for visualization", "Add elbow, tip, and load-arrow visuals", "Compute elbow and tip displacement from reference points", "Print load, load ratio, displacements, max z values, reference error, and counts") + "\n\n" + code_answer("right_angle_frame_static_curated.py", "weak") + "\n\nThis is a compact static-response replay: the visualization shows the frame shape while the no-vis path reports the same load-displacement quantities.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact length, segment count, final load, critical-load reference, reference z, and timestep", "Build the reference L-shaped frame and a smooth deformed path", "Render each span using ChVisualShapeSegment", "Render every node plus elbow/tip markers as visible spheres", "Scale the load arrow with load_x", "Compute tip_z_error_vs_ref=tip_z-ref_z_at_critical*load_ratio", "Print all requested diagnostics in --no-vis mode") + "\n\n" + code_answer("right_angle_frame_static_curated.py", "precise") + "\n\nThe record is useful for training static geometry/load-path visualizations with clear numerical checks.", metadata),
        record(prefix, 7, "repair", "mixed", "My right-angle frame display only shows the undeformed L shape and never reports whether the loaded tip follows the reference curve. What should I repair?", think("Keep the intended artifact as a static load-response frame", "Compute deformed node positions from a smooth load factor", "Update mutable segment geometry each frame", "Add visible elbow/tip markers and a load arrow", "Validate load_ratio, tip displacement, max z, and tip_z_error_vs_ref") + "\n\nTargeted repair:\n- Replace the fixed undeformed polyline with mutable `ChVisualShapeSegment` pieces updated from the current load factor.\n- Add visible node, elbow, and tip markers so the deformation can be inspected.\n- Compute `load_ratio=load_x/critical_load_ref` and `tip_z_error_vs_ref=tip_z-ref_z_at_critical*load_ratio`.\n- Print elbow/tip displacements, maximum z displacement, load values, and element/node counts in `--no-vis`.", metadata),
    ]


def main() -> int:
    groups = [
        ("rigid_body_revolute_tutorial_records.jsonl", rigid_tutorial_records()),
        ("articulated_rolling_disc_tangential_records.jsonl", rolling_disc_records()),
        ("revolute_prismatic_bushing_chain_records.jsonl", mixed_chain_records()),
        ("right_angle_frame_static_records.jsonl", right_angle_records()),
    ]
    new_records: list[dict] = []
    for filename, rows in groups:
        write_jsonl(MANUAL_DIR / filename, rows)
        new_records.extend(rows)
    append_to_batch(new_records)
    print(f"wrote {len(new_records)} new records, batch now updated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
