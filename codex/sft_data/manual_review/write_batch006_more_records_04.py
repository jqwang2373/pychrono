#!/usr/bin/env python3
from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANUAL_DIR = ROOT / "codex/sft_data/manual_review"
BATCH_PATH = MANUAL_DIR / "batch_006_accepted_partial.jsonl"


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
    return {"id": f"{prefix}_{idx:02d}_{family}_{strength}", "messages": [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}], "metadata": meta}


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


def mass_proportional_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000117"
    diagnostics = ["pos", "vel", "exact_z", "z_error", "exact_vz", "vz_error", "mass", "acceleration_z", "force_z", "bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_load_mass_proportional.py",
        "source_group": "ports",
        "domain": "mass_proportional_gravity_load",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetGravitationalAcceleration"],
        "constants": {"MASS": 2.0, "ACCELERATION_Z": -9.81, "INITIAL_POS": [1, 0, 0], "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "mass-proportional acceleration load",
        "mechanism_summary": "A 2 kg sphere experiences a mass-proportional z acceleration through system gravity, equivalent to Fz=m*a, with exact z=0.5*a*t^2.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact z/vz acceleration diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]}, "bodies": [{"name": "mass", "api": "ChBodyEasySphere", "mass": 2.0, "initial_position": [1, 0, 0], "visual": "blue sphere"}, {"name": "reference", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray marker"}], "validation": {"equations": ["F_z=m*a_z", "z_exact=0.5*a_z*t^2", "v_z_exact=a_z*t"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono demo where a 2 kg mass gets a mass-proportional downward acceleration and the headless output checks the exact z motion?"
    precise_prompt = "Write a PyChrono mass-proportional load demo with ChSystemNSC gravity (0,0,-9.81), a visible 2 kg sphere initially at (1,0,0), a fixed visual reference marker, dt=0.0001, and no-vis diagnostics for position, velocity, exact_z=0.5*a*t^2, z error, exact_vz=a*t, vz error, mass, acceleration_z, force_z=m*a, and body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this acceleration-load graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as mass-proportional acceleration, equivalent to F=m*a", "Translate system gravity as the applied acceleration field", "Keep the 2 kg sphere and reference marker visible", "Use z_exact=0.5*a*t^2 and vz_exact=a*t for validation", "Ask for no-vis z and velocity error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this acceleration-load graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 2 kg, acceleration -9.81 in z, and initial position (1,0,0)", "Use ChSystemNSC.SetGravitationalAcceleration for the load", "Keep a visible mass and fixed reference marker", "Use dt=0.0001 for the falling-motion check", "Validate z_error, vz_error, mass, acceleration, and force_z=m*a") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a mass-proportional acceleration load test.", think("Use ChSystemNSC with z gravity", "Use ChBodyEasySphere for the 2 kg mass", "Use a fixed visual marker for the initial height", "Do not add springs or contacts", "Report F_z=m*a_z and exact kinematics") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a 2 kg sphere under acceleration az=-9.81 with exact z=0.5*a*t^2.", think("Map acceleration to system gravity (0,0,-9.81)", "Map mass to ChBodyEasySphere.SetMass(2)", "Map initial position to (1,0,0)", "Map reference marker to a fixed ChBodyEasyBox", "Map validation to exact_z and exact_vz formulas") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity (0,0,-9.81)", "Create a visible 2 kg sphere at (1,0,0)", "Add a fixed marker at the initial position", "Run a no-vis loop with dt=0.0001", "Compute z_exact=0.5*a*t^2", "Compute vz_exact=a*t and force_z=m*a", "Print position, velocity, errors, mass, acceleration, force, and body count") + "\n\n" + code_answer("mass_proportional_gravity_load_curated.py", "weak") + "\n\nThe diagnostics make the mass-proportional acceleration explicit through both force and exact kinematics.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mass, acceleration, initial position, and time step constants", "Use system gravity rather than a contact or spring load", "Keep the reference body fixed and visual-only", "Advance the same physical system in visual and no-vis modes", "Compute z and vz exact solutions from constant acceleration", "Report numerical errors so the headless run can be checked", "Keep the code self-contained with argparse") + "\n\n" + code_answer("mass_proportional_gravity_load_curated.py", "precise") + "\n\nThis is a minimal load-validation example: no springs, joints, or contacts are involved.", metadata),
        record(prefix, 7, "repair", "mixed", "My mass-proportional load example adds a constant force but forgets that the requested load should scale with mass. What should I repair?", think("Use acceleration as the mechanism, not a fixed force", "Set system gravity to the requested acceleration", "Keep mass explicit so force_z=m*a can be printed", "Avoid extra constraints or springs", "Validate z=0.5*a*t^2 and v_z=a*t") + "\n\nTargeted repair:\n- Use `system.SetGravitationalAcceleration(ChVector3d(0,0,-9.81))` for the mass-proportional load.\n- Keep the mass at 2 kg and print `force_z=m*a` as a diagnostic.\n- Do not replace this with a fixed external force unless the mass scaling is intentionally removed.\n- Add `--no-vis` diagnostics for `z_error` and `vz_error` against constant-acceleration formulas.", metadata),
    ]


def planar_mass_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000118"
    diagnostics = ["pos", "vel", "exact_x", "x_error", "z_plane_error", "speed_xy", "mass", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_mass_point_2d.py",
        "source_group": "ports",
        "domain": "planar_mass_point_2d",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkLockPlanar", "ChBodyEasyBox"],
        "constants": {"MASS": 1.0, "INITIAL_POS": [1.5, 1.0, 0], "INITIAL_VEL": [0.5, 0, 0], "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "planar 2D mass point",
        "mechanism_summary": "A 1 kg sphere moves freely in x while a ChLinkLockPlanar keeps it in the xy plane, enabling exact x=1.5+0.5*t and z-plane checks.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with x exact solution and z-plane error diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True}, {"name": "mass", "api": "ChBodyEasySphere", "mass": 1.0, "initial_position": [1.5, 1, 0], "initial_velocity": [0.5, 0, 0], "visual": "green sphere"}, {"name": "rail", "api": "ChBodyEasyBox", "fixed": True, "visual": "gray rail"}], "links": [{"api": "ChLinkLockPlanar", "plane": "xy"}], "validation": {"equations": ["x_exact=1.5+0.5*t", "z_plane_error=z"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono 2D mass-point baseline that stays in the xy plane and prints the exact x-motion error?"
    precise_prompt = "Write a PyChrono planar mass-point demo with zero gravity, a 1 kg visible sphere at (1.5,1,0), initial velocity (0.5,0,0), ChLinkLockPlanar keeping the body in the xy plane, a fixed visual rail, dt=0.001, and no-vis diagnostics for position, velocity, exact_x=1.5+0.5*t, x_error, z_plane_error, xy speed, mass, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this planar mass graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a planar mass point, not a free 3D particle", "Translate ChLinkLockPlanar as the xy-plane constraint", "Use x_exact=1.5+0.5*t for constant-velocity validation", "Use z_plane_error to prove the planar constraint is active", "Ask for position, velocity, speed, mass, bodies, and links") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this planar mass graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve mass 1 kg, initial position, initial velocity, and zero gravity", "Preserve ChLinkLockPlanar in the xy plane", "Keep sphere and rail visuals", "Require dt=0.001 and --no-vis diagnostics", "Validate x_error and z_plane_error separately") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a 2D mass point constrained to a plane.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasySphere for the mass point", "Use ChLinkLockPlanar against fixed ground", "Set initial x velocity directly", "Report exact x motion and plane error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a planar mass point with x0=1.5, y0=1, vx=0.5, and z locked to zero.", think("Map the body to ChBodyEasySphere", "Map the plane constraint to ChLinkLockPlanar", "Map velocity to SetPosDt", "Map the rail to a fixed visual box", "Map verification to exact x and z-plane error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create ground plus a visible 1 kg sphere at (1.5,1,0)", "Set initial velocity (0.5,0,0)", "Attach ChLinkLockPlanar so z stays constrained", "Add a fixed rail visual", "Step at dt=0.001", "Print position, velocity, exact_x, x_error, z_plane_error, speed, bodies, and links") + "\n\n" + code_answer("planar_mass_point_2d_curated.py", "weak") + "\n\nThis baseline differs from the free 3D mass because the planar link is part of the mechanism and is validated numerically.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact initial position, velocity, mass, and timestep", "Initialize ChLinkLockPlanar using the xy-plane orientation", "Avoid gravity, forces, springs, or motors", "Keep the rail visual-only", "Compute x_exact=1.5+0.5*t", "Measure z_plane_error after integration", "Print all requested state and constraint diagnostics") + "\n\n" + code_answer("planar_mass_point_2d_curated.py", "precise") + "\n\nThe no-vis output checks both the exact in-plane motion and the out-of-plane constraint.", metadata),
        record(prefix, 7, "repair", "mixed", "My 2D mass-point record is actually unconstrained in 3D. What should I repair?", think("Keep the intended mechanism as a planar point mass", "Add ChLinkLockPlanar to constrain z", "Keep x0, y0, vx, and zero gravity", "Use x_exact=1.5+0.5*t as the in-plane check", "Report z_plane_error to catch missing planar constraint") + "\n\nTargeted repair:\n- Add `ChLinkLockPlanar` between the mass and fixed ground.\n- Keep the sphere visible and initialize it at `(1.5,1,0)` with velocity `(0.5,0,0)`.\n- Do not add a prismatic joint unless the y coordinate should also be constrained.\n- Print `x_error` and `z_plane_error` in `--no-vis`.", metadata),
    ]


def planar_rigid_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000119"
    diagnostics = ["pos", "vel", "exact_x", "x_error", "theta_unwrapped", "wrapped_rz", "omega_z", "theta_wrapped_error", "bodies"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_rigid_body_2d.py",
        "source_group": "ports",
        "domain": "planar_rigid_body_2d",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "QuatFromAngleZ"],
        "constants": {"MASS": 1.0, "INITIAL_X": 1.5, "INITIAL_Y": 1.0, "INITIAL_THETA": "pi/4", "INITIAL_VX": 0.5, "INITIAL_OMEGA_Z": "0.75*pi", "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "planar rigid body constant twist",
        "mechanism_summary": "A visible rigid body starts at x=1.5 with theta=pi/4 and constant vx=0.5, omega_z=0.75*pi in zero gravity, with a tip marker exposing rotation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with exact x and wrapped-angle diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]}, "bodies": [{"name": "body", "api": "ChBodyEasyBox", "mass": 1.0, "inertia": [1, 1, 2], "initial_position": [1.5, 1, 0], "initial_angle_z": "pi/4", "initial_velocity": [0.5, 0, 0], "initial_omega_z": "0.75*pi", "visual": "blue bar plus red tip"}], "validation": {"equations": ["x_exact=1.5+0.5*t", "theta=pi/4+0.75*pi*t", "theta_wrapped_error=rz-wrap(theta)"], "diagnostics": diagnostics}}
    weak_prompt = "Can you make a PyChrono planar rigid-body baseline that translates and spins with constant velocity, with a headless exact-state check?"
    precise_prompt = "Write a PyChrono planar rigid-body demo with zero gravity, a 1 kg visible box at (1.5,1,0), inertia (1,1,2), initial rotation theta=pi/4 about z, initial velocity (0.5,0,0), angular velocity omega_z=0.75*pi, a red tip marker, dt=0.001, and no-vis diagnostics for position, velocity, exact_x, x_error, unwrapped theta, wrapped rz, omega_z, theta wrapped error, and body count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this planar rigid-body graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as constant planar translation and spin", "Translate initial theta=pi/4 and omega_z=0.75*pi", "Keep the red tip marker so rotation is visible", "Use x_exact and theta(t) as validation equations", "Ask for wrapped angle error and body diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this planar rigid-body graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve x0=1.5, y0=1, theta0=pi/4, vx=0.5, and omega_z=0.75*pi", "Preserve inertia (1,1,2) and zero gravity", "Use a ChBodyEasyBox with a tip marker visual", "Do not add force, torque, spring, or motor", "Validate exact x, unwrapped theta, wrapped rz, omega_z, and errors") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a planar rigid body with constant x velocity and z spin.", think("Use ChSystemNSC with zero gravity", "Use ChBodyEasyBox for the rigid body", "Set initial rotation with QuatFromAngleZ", "Set initial translational and angular velocities", "Report exact x and wrapped z angle") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a body with theta0=pi/4, omega_z=0.75*pi, x0=1.5, and vx=0.5.", think("Map the body to ChBodyEasyBox with inertia (1,1,2)", "Map theta0 to SetRot(QuatFromAngleZ(pi/4))", "Map omega_z to SetAngVelParent", "Map tip marker to ChVisualShapeSphere", "Map verification to x_exact and theta_wrapped_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create zero-gravity ChSystemNSC", "Create a visible rigid box with inertia (1,1,2)", "Set pose x=1.5,y=1,theta=pi/4", "Set velocity vx=0.5 and omega_z=0.75*pi", "Add a red tip marker to show rotation", "Step with dt=0.001", "Print exact x, x error, theta, wrapped rz, omega_z, angle error, and body count") + "\n\n" + code_answer("planar_rigid_body_2d_curated.py", "weak") + "\n\nThe body is not driven by a motor; the exact-state check comes from zero-force constant translation and spin.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact mass, inertia, pose, velocity, angular velocity, and timestep constants", "Initialize the z rotation with QuatFromAngleZ", "Attach a tip marker to make spin visually inspectable", "Avoid external loads and constraints", "Compute x_exact=1.5+0.5*t", "Compute theta=pi/4+0.75*pi*t and compare wrapped rz", "Print all requested state and error diagnostics") + "\n\n" + code_answer("planar_rigid_body_2d_curated.py", "precise") + "\n\nThis record is a rigid-body kinematic baseline, useful for checking translational and rotational state propagation.", metadata),
        record(prefix, 7, "repair", "mixed", "My planar rigid-body baseline uses a motor animation instead of initial velocity and angular velocity. What should I repair?", think("Keep the mechanism as free constant motion in zero gravity", "Set initial position, rotation, velocity, and omega directly", "Remove motor and torque inputs", "Use a visual tip marker for rotation", "Validate x_exact and wrapped theta error") + "\n\nTargeted repair:\n- Remove the animation or motor; set initial state with `SetPos`, `SetRot`, `SetPosDt`, and `SetAngVelParent`.\n- Keep zero gravity and no applied loads.\n- Add a visible tip marker on the body.\n- Print `x_error` and `theta_wrapped_error` against the analytic constant-velocity formulas.", metadata),
    ]


def one_link_records() -> list[dict]:
    prefix = "pychrono_manual_gold_v2_000120"
    diagnostics = ["q", "q_ref", "q_error", "qd", "qd_ref", "tip", "pivot_error", "mass", "inertia_pivot_z", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/mini_object_kinematic_tree.py",
        "source_group": "ports",
        "domain": "one_link_revolute_tree",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeSphere", "ChVisualShapeBox"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 1000.0, "GRAVITY": 9.81, "BASE_OFFSET_X": 0.5, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_006_partial",
        "mechanism_title": "one-link revolute kinematic tree analogue",
        "mechanism_summary": "A single rigid link of length 1 m is attached to a base offset by a z-axis revolute joint and falls under -y gravity; a scalar RK4 pendulum reference checks q and qd.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with q/RK4 and pivot-error diagnostics."},
    }
    graph = {"system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]}, "bodies": [{"name": "ground", "api": "ChBody", "fixed": True, "visual": "base rail and pivot marker"}, {"name": "link", "api": "ChBodyEasyBox", "length": 1.0, "width": 0.1, "density": 1000.0, "initial_angle": 0, "visual": "blue link with endpoint markers"}], "links": [{"api": "ChLinkLockRevolute", "axis": "z", "pivot": [0.5, 0, 0]}], "validation": {"equations": ["qdd=-(m*g*L/2/I_pivot)*cos(q)", "pivot_error=|world_link_root-pivot|"], "diagnostics": diagnostics}}
    weak_prompt = "Can you build a PyChrono one-link revolute mechanism like a tiny kinematic tree, with a scalar pendulum reference and pivot-error check?"
    precise_prompt = "Write a PyChrono one-link revolute-tree demo with gravity (0,-9.81,0), base pivot at (0.5,0,0), one visible link of length 1.0 m, width 0.1 m, density 1000, initial angle and angular speed zero, ChLinkLockRevolute about z, dt=0.0005, and no-vis diagnostics for q, RK4 reference q, q_error, qd, reference qd, tip position, pivot error, link mass, pivot inertia, body count, and link count."
    return [
        record(prefix, 1, "api2nl", "weak", "Turn this one-link revolute mechanism graph into a natural PyChrono request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Read the graph as a one-link revolute tree, not a free box", "Translate the base offset and ChLinkLockRevolute pivot", "Use qdd=-(m*g*L/2/I)*cos(q) for the scalar reference", "Add visible base, pivot, and endpoint markers", "Ask for q, q_ref, q_error, qd, tip, and pivot_error diagnostics") + "\n\n" + weak_prompt, metadata),
        record(prefix, 2, "api2nl", "precise", "Turn this one-link revolute mechanism graph into a parameter-specific request.\n\n" + f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", think("Preserve length 1, width 0.1, density 1000, gravity 9.81, and pivot x=0.5", "Preserve initial q=0 and qd=0", "Use ChLinkLockRevolute about z at the base pivot", "Use RK4 scalar pendulum integration as an independent reference", "Validate q_error, qd, tip position, pivot_error, mass, and pivot inertia") + "\n\n" + precise_prompt, metadata),
        record(prefix, 3, "nl2api", "weak", "I need the PyChrono API graph for a one-link revolute pendulum with a base offset.", think("Use ChSystemNSC with -y gravity", "Use ChBodyEasyBox for the visible link", "Set the COM half a link length from the pivot", "Use ChLinkLockRevolute at the base offset", "Report pivot error and scalar reference error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 4, "nl2api", "precise", "Give me the API graph for a length-1 link revolute about z at pivot (0.5,0,0), checked against qdd=-(m*g*L/2/I)*cos(q).", think("Map the link to ChBodyEasyBox length 1 and width 0.1", "Map base offset to the revolute joint frame", "Map gravity to ChSystemNSC.SetGravitationalAcceleration", "Map endpoint markers to visual spheres", "Map verification to RK4 q/qd and pivot_error") + f"\n\n```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```", metadata),
        record(prefix, 5, "nl2code", "weak", weak_prompt, think("Create ChSystemNSC with gravity in -y", "Build a fixed base with visible pivot marker at x=0.5", "Create a 1 m link body with COM half a length from the pivot", "Attach link to ground using ChLinkLockRevolute about z", "Add endpoint and COM markers on the link", "Integrate scalar qdd=-(m*g*L/2/I)*cos(q) as an RK4 reference", "Print q, q_ref, q_error, qd, tip, pivot_error, mass, inertia, bodies, and links") + "\n\n" + code_answer("one_link_revolute_tree_curated.py", "weak") + "\n\nThe independent scalar reference and pivot-error metric make the closed revolute mechanism checkable without a visual window.", metadata),
        record(prefix, 6, "nl2code", "precise", precise_prompt, think("Use exact link geometry, density, base offset, gravity, and timestep", "Compute link mass and pivot inertia from the box geometry", "Initialize the link COM at pivot plus half-length along local x", "Create ChLinkLockRevolute at the pivot", "Compute RK4 scalar reference using qdd=-(m*g*L/2/I)*cos(q)", "Measure pivot_error from the transformed local root point", "Print all requested angular, tip, mass, inertia, and constraint diagnostics") + "\n\n" + code_answer("one_link_revolute_tree_curated.py", "precise") + "\n\nThis code keeps the kinematic-tree idea explicit through one revolute joint and a reference generalized-coordinate model.", metadata),
        record(prefix, 7, "repair", "mixed", "My one-link tree demo is just a falling box, so the base pivot drifts. What should I repair?", think("Keep the intended mechanism as a revolute one-link tree", "Place the pivot at the base offset", "Attach the link with ChLinkLockRevolute", "Compute pivot_error from the link root point", "Compare q and qd to a scalar pendulum reference") + "\n\nTargeted repair:\n- Add `ChLinkLockRevolute` between the link and fixed ground at the base pivot `(0.5,0,0)`.\n- Position the link COM half a link length from that pivot.\n- Add endpoint markers so the root, COM, and tip are visually readable.\n- Print `pivot_error`, `q`, `q_ref`, and `q_error` in the no-vis path.", metadata),
    ]


def main() -> int:
    groups = [
        ("mass_proportional_gravity_load_records.jsonl", mass_proportional_records()),
        ("planar_mass_point_2d_records.jsonl", planar_mass_records()),
        ("planar_rigid_body_2d_records.jsonl", planar_rigid_records()),
        ("one_link_revolute_tree_records.jsonl", one_link_records()),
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
