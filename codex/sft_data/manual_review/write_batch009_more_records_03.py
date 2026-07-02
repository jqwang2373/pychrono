#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import BATCH_PATH, MANUAL_DIR, make_records, write_jsonl


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    return [json.loads(line) for line in BATCH_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def heavy_top_config() -> dict:
    diagnostics = [
        "com",
        "omega",
        "spin_norm",
        "max_spin_norm",
        "pivot_gap",
        "max_pivot_gap",
        "tilt_from_z",
        "rotational_energy",
        "min_com_z",
        "mass",
        "length",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/heavy_top.py",
        "source_group": "ports",
        "domain": "spherical_joint_heavy_top",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockSpherical", "ChVisualShapeBox", "ChVisualShapeSphere"],
        "constants": {"MASS": 15.0, "LENGTH": 1.0, "RADIUS": 0.5, "GRAVITY": 9.81, "INITIAL_OMEGA": [0, 150, -4.61538], "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "spherical-joint heavy top",
        "mechanism_summary": "A spinning heavy rigid body is pinned to ground by a spherical joint while gravity produces precession under gyroscopic torque.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with local angular velocity, pivot gap, tilt, rotational energy, COM height, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, -9.81]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "top", "api": "ChBody", "mass": 15.0, "inertia": [0.234375, 0.46875, 0.234375], "position": [0, 1, 0], "local_angular_velocity": [0, 150, -4.61538], "use_gyro_torque": True, "visual": "box body plus pivot marker"},
        ],
        "links": [{"api": "ChLinkLockSpherical", "between": ["top", "ground"], "world_frame": [0, 0, 0]}],
        "validation": {"equations": ["pivot_gap=|top.TransformPointLocalToParent([0,-L,0])|", "E_rot=0.5*(Ix*wx^2+Iy*wy^2+Iz*wz^2)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000173",
        "name": "spherical-joint heavy top",
        "metadata": metadata,
        "graph": graph,
        "code_file": "heavy_top_spherical_joint_curated.py",
        "weak_prompt": "Can you make a PyChrono heavy-top demo with a visible spinning body pinned at one point, and print a headless check for pivot drift and spin?",
        "precise_prompt": "Write a PyChrono NSC heavy top with gravity [0,0,-9.81], a 15 kg ChBody at [0,1,0], inertia [0.234375,0.46875,0.234375], local angular velocity [0,150,-4.61538], gyroscopic torque enabled, collision disabled, one ChLinkLockSpherical pivot at the world origin, visible body and pivot marker, dt=0.0001, and no-vis diagnostics for COM, local omega, spin norm, max spin norm, pivot gap, max pivot gap, tilt from z, rotational energy, min COM z, mass, length, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a heavy rigid top pinned by a spherical joint.",
        "nl2api_precise_user": "Give me the graph for a 15 kg heavy top with local omega [0,150,-4.61538] and a ChLinkLockSpherical pivot at the origin.",
        "think_api2nl_weak": [
            "Read the graph as a pinned heavy top",
            "Use ChBody with custom inertia and gyroscopic torque",
            "Use ChLinkLockSpherical for the fixed pivot",
            "Apply gravity along negative z",
            "Ask for pivot-gap and spin diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve mass, inertia, initial omega, gravity, and step",
            "Map the pivot to a spherical lock at the world origin",
            "Compute pivot_gap from the local pivot point",
            "Compute rotational energy from principal inertias",
            "Require tilt, COM height, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with negative-z gravity",
            "Create one visible spinning ChBody top",
            "Enable gyroscopic torque and disable collision",
            "Pin the local pivot to ground with ChLinkLockSpherical",
            "Validate pivot closure and angular velocity",
        ],
        "think_nl2api_precise": [
            "Map inertia to SetInertiaXX",
            "Map local spin to SetAngVelLocal",
            "Map the spherical pivot to ChLinkLockSpherical",
            "Track max pivot gap and max spin norm",
            "Expose no-vis COM and energy metrics",
        ],
        "think_code_weak": [
            "Build the gravity-driven NSC system",
            "Add a visible heavy top body and pivot marker",
            "Set inertia, local spin, and gyro torque",
            "Add the spherical pivot constraint",
            "Step the top precession",
            "Compute pivot gap and rotational energy",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact mass, inertia, length, spin, gravity, and dt",
            "Attach a visible body shape and colored pivot sphere",
            "Compute pivot_world=TransformPointLocalToParent([0,-L,0])",
            "Track max_pivot_gap and max_spin_norm",
            "Compute E_rot=0.5*omega^T*I*omega",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My heavy top spins, but the pivot point drifts because I only placed it visually at the origin. How should I fix it?",
        "think_repair": [
            "Keep the visible spinning top body",
            "Create a fixed ground body",
            "Add ChLinkLockSpherical at the pivot",
            "Enable gyroscopic torque on the top",
            "Print pivot-gap and spin diagnostics",
        ],
        "repair_answer": "Targeted repair:\n- Add a fixed ground body and initialize `ChLinkLockSpherical(top, ground, ChFramed([0,0,0]))`.\n- Keep the top as a real `ChBody` with mass, inertia, and `SetUseGyroTorque(True)`.\n- Compute the world pivot from the top's local pivot offset and print its distance from the origin.\n- Track maximum pivot gap, local angular velocity, and rotational energy in `--no-vis`.",
        "code_note": "The key validation signal is the spherical pivot gap; the pivot marker alone is not a constraint.",
    }


def rolling_coin_config() -> dict:
    diagnostics = [
        "position",
        "vy",
        "omega_z",
        "rolling_speed",
        "height_error",
        "path_error",
        "max_path_error",
        "tilt",
        "radius",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/rolling_coin.py",
        "source_group": "ports",
        "domain": "ideal_tilted_rolling_coin",
        "api_tags": ["ChSystemNSC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChVisualShapeBox"],
        "constants": {"PHI0": 0.017453292519943295, "RADIUS": 0.01, "WIDTH": 0.001, "MASS": 1.0, "OMEGA_Z": 31.41592653589793, "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "ideal tilted rolling coin trajectory",
        "mechanism_summary": "A thin visible coin follows the ideal rolling kinematic relation for a small tilt angle, with spokes showing orientation.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with path, height, rolling speed, angular speed, and object-count diagnostics.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "kinematic_update": True},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "visual": "thin gray plane"},
            {"name": "coin", "api": "ChBodyEasyCylinder", "axis": "X", "radius": 0.01, "width": 0.001, "mass": 1.0, "visual": "blue cylinder plus spokes"},
        ],
        "kinematics": {"center": ["R*sin(phi0)", "omega_z*R*sin(phi0)*t", "R*cos(phi0)"], "rotation": "QuatZ(omega_z*t)*QuatY(phi0)"},
        "validation": {"equations": ["vy=omega_z*R*sin(phi0)", "height_error=z-R*cos(phi0)", "path_error=|x-x_expected|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000174",
        "name": "ideal rolling coin",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ideal_rolling_coin_curated.py",
        "weak_prompt": "Can you make a PyChrono tilted rolling-coin demo that follows the ideal rolling path and prints a no-vis check for path and height errors?",
        "precise_prompt": "Write a PyChrono ideal tilted rolling coin with zero gravity, a fixed ground plate, a visible ChBodyEasyCylinder coin about the X axis with radius 0.01, width 0.001, mass 1.0, tilt phi0=pi/180, omega_z=10*pi, kinematic center [R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0)], rotation QuatZ(omega_z*t)*QuatY(phi0), dt=0.0005, and no-vis diagnostics for position, vy, omega_z, rolling speed, height error, path error, max path error, tilt, radius, mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a tilted coin following an ideal rolling trajectory.",
        "nl2api_precise_user": "Give me the graph for a radius 0.01 tilted coin with phi0=pi/180 and omega_z=10*pi following the ideal center path.",
        "think_api2nl_weak": [
            "Read the graph as a kinematic ideal rolling coin",
            "Use ChBodyEasyCylinder for the visible coin",
            "Use a fixed ground plate for context",
            "Update position and rotation from the rolling equations",
            "Ask for path and height error diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve radius, width, mass, tilt, omega, and step",
            "Map the center path to R*sin(phi0) and R*cos(phi0)",
            "Map rotation to QuatZ(omega*t)*QuatY(phi0)",
            "Compute vy=omega*R*sin(phi0)",
            "Require path_error and max_path_error",
        ],
        "think_nl2api_weak": [
            "Use a zero-gravity ChSystemNSC",
            "Create a fixed visual ground plate",
            "Create a visible thin cylinder coin with spokes",
            "Apply the ideal rolling kinematic update each step",
            "Validate height and path errors",
        ],
        "think_nl2api_precise": [
            "Map phi0=pi/180 and omega_z=10*pi",
            "Map center(t) to the ideal rolling formula",
            "Map angular velocity to [0,0,omega_z]",
            "Compute rolling_speed from omega_z*R*sin(phi0)",
            "Keep --no-vis diagnostics deterministic",
        ],
        "think_code_weak": [
            "Build the zero-gravity NSC scene",
            "Add a fixed ground plate and visible coin",
            "Add spokes to show the coin orientation",
            "Update center and rotation from the ideal path",
            "Compute rolling speed and height error",
            "Track maximum path error",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact radius, width, mass, tilt, omega_z, and dt",
            "Set center=[R*sin(phi0),omega*R*sin(phi0)*t,R*cos(phi0)]",
            "Set rotation=QuatZ(omega*t)*QuatY(phi0)",
            "Set velocity to the ideal rolling speed",
            "Compute height_error and path_error",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My rolling coin demo has a cylinder spinning in place, but it does not follow the intended ideal rolling path. What should I repair?",
        "think_repair": [
            "Keep the visible thin cylinder coin",
            "Define the ideal tilted rolling center path",
            "Update rotation and velocity consistently",
            "Add spokes so the spin is visible",
            "Print path and height errors",
        ],
        "repair_answer": "Targeted repair:\n- Update the coin center each step with `[R*sin(phi0), omega_z*R*sin(phi0)*t, R*cos(phi0)]`.\n- Set rotation to `QuatFromAngleZ(omega_z*t) * QuatFromAngleY(phi0)`.\n- Set `SetPosDt([0, omega_z*R*sin(phi0), 0])` and `SetAngVelParent([0,0,omega_z])`.\n- Add visible spokes to the cylinder.\n- In `--no-vis`, print rolling speed, height error, path error, and max path error.",
        "code_note": "This is an ideal rolling-constraint analogue, so the no-vis check validates the kinematic rolling equations rather than contact force.",
    }


def cylinder_config() -> dict:
    diagnostics = [
        "position",
        "vx",
        "speed",
        "omega_y",
        "roll_speed",
        "slip",
        "max_slip",
        "contacts",
        "max_contacts",
        "min_height",
        "qnorm",
        "friction",
        "kn",
        "gn",
        "radius",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_cylinder.py",
        "source_group": "ports",
        "domain": "smc_rolling_cylinder_contact",
        "api_tags": ["ChSystemSMC", "ChBodyEasyCylinder", "ChBodyEasyBox", "ChContactMaterialSMC", "ChVisualShapeBox"],
        "constants": {"RADIUS": 0.25, "WIDTH": 0.10, "OMEGA_Y": 12.0, "FRICTION": 0.2, "KN": 10000.0, "GN": 5.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "SMC rolling cylinder contact",
        "mechanism_summary": "A short cylinder with visible spokes rolls on a fixed contact ground using SMC material stiffness, damping, and friction.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with cylinder pose, roll speed, slip, contacts, material parameters, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -9.81]},
        "bodies": [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "contact": "SMC"},
            {"name": "cylinder", "api": "ChBodyEasyCylinder", "axis": "Y", "radius": 0.25, "width": 0.10, "initial_velocity": [3.0, 0, 0], "initial_angular_velocity": [0, 12.0, 0], "contact": "SMC"},
        ],
        "contact": {"api": "ChContactMaterialSMC", "friction": 0.2, "kn": 10000.0, "gn": 5.0, "kt": 10000.0, "gt": 5.0, "restitution": 0.02},
        "validation": {"equations": ["roll_speed=omega_y*R", "slip=vx-roll_speed", "contacts=system.GetNumContacts()"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000175",
        "name": "SMC rolling cylinder",
        "metadata": metadata,
        "graph": graph,
        "code_file": "smc_rolling_cylinder_contact_curated.py",
        "weak_prompt": "Can you build a PyChrono rolling-cylinder contact demo with visible spokes and a no-vis report for slip and contact counts?",
        "precise_prompt": "Write a PyChrono SMC rolling cylinder contact scene with Bullet collision, gravity [0,0,-9.81], a fixed ChBodyEasyBox ground, a visible ChBodyEasyCylinder about the Y axis with radius 0.25 and width 0.10, initial velocity [3,0,0], initial angular velocity [0,12,0], ChContactMaterialSMC friction 0.2, kn=10000, gn=5, kt=10000, gt=5, restitution 0.02, dt=0.001, and no-vis diagnostics for position, vx, speed, omega_y, roll speed, slip, max slip, contacts, max contacts, minimum height, qnorm, friction, kn, gn, radius, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a short cylinder rolling on a contact ground.",
        "nl2api_precise_user": "Give me the API graph for an SMC cylinder contact test with R=0.25, omega_y=12, vx=3, and friction 0.2.",
        "think_api2nl_weak": [
            "Read the graph as an SMC rolling contact scene",
            "Use ChBodyEasyCylinder for the visible roller",
            "Use a fixed ChBodyEasyBox ground",
            "Use ChContactMaterialSMC for friction and stiffness",
            "Ask for slip and contact diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve radius, width, initial velocity, omega_y, and material constants",
            "Map rolling speed to omega_y*R",
            "Map slip to vx-roll_speed",
            "Track contacts and minimum cylinder height",
            "Require material parameters in the diagnostics",
        ],
        "think_nl2api_weak": [
            "Use ChSystemSMC with Bullet collision",
            "Create a fixed collision ground",
            "Create a collision-enabled cylinder about Y",
            "Set initial forward velocity and angular velocity",
            "Validate slip, height, and contact count",
        ],
        "think_nl2api_precise": [
            "Map R=0.25 and width=0.10 to ChBodyEasyCylinder",
            "Map vx=3 and omega_y=12 to initial states",
            "Map friction, kn, gn, kt, gt, and restitution to ChContactMaterialSMC",
            "Compute slip=vx-omega_y*R",
            "Expose max_slip and max_contacts",
        ],
        "think_code_weak": [
            "Build the SMC contact system",
            "Add a fixed ground with contact material",
            "Add a visible cylinder with spokes",
            "Advance rolling contact under gravity",
            "Compute roll_speed and slip",
            "Track contacts and minimum height",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact radius, width, friction, stiffness, damping, and dt",
            "Set cylinder velocity and angular velocity consistently",
            "Use Bullet collision for SMC contact",
            "Track max_slip and max_contacts",
            "Compute qnorm as a compact pose/state metric",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My rolling cylinder is visible, but it has no contact material diagnostics and I cannot tell whether it is slipping. What should I add?",
        "think_repair": [
            "Keep the cylinder-ground contact scene",
            "Use ChSystemSMC and ChContactMaterialSMC",
            "Set friction, stiffness, and damping",
            "Compute roll_speed=omega_y*R",
            "Print slip and contact counts",
        ],
        "repair_answer": "Targeted repair:\n- Use `ChSystemSMC` with Bullet collision and a shared `ChContactMaterialSMC` for the ground and cylinder.\n- Set friction, normal/tangential stiffness, damping, and restitution on the material.\n- Compute `roll_speed = omega_y * radius` and `slip = vx - roll_speed`.\n- Track maximum slip, current/max contacts, and minimum cylinder height in `--no-vis`.\n- Add simple spokes so rotation is visible.",
        "code_note": "The mechanism-specific diagnostics are slip and contact count; a moving cylinder alone is not enough.",
    }


def com_config() -> dict:
    diagnostics = [
        "centered_norm",
        "offset_norm",
        "diff_norm",
        "max_diff_norm",
        "root_gap_centered",
        "elbow_gap_centered",
        "root_gap_offset",
        "elbow_gap_offset",
        "max_joint_gap",
        "solution_metric",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_body_com_test.py",
        "source_group": "ports",
        "domain": "rigid_body_com_reference_comparison",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChLinkLockSpherical", "ChVisualShapeBox", "ChVisualShapeSphere", "ChVisualShapeCylinder"],
        "constants": {"S": 0.1, "SX": 0.3, "MASS": 25.0, "GRAVITY": 9.81, "STEP": 0.001, "INERTIA_XX": [10.0, 7.0, 6.0], "INERTIA_XY": [1.0, 2.0, 3.0]},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "rigid-body COM reference comparison",
        "mechanism_summary": "Two equivalent two-link rigid chains compare centered and offset reference graphics while retaining identical COM dynamics and joint topology.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with displacement norms, row-difference norm, joint gaps, solution metric, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "rows": [
            {"name": "centered COM row", "bodies": 2, "body_api": "ChBody", "reference_offset": [0, 0, 0], "z": 0.30},
            {"name": "offset reference row", "bodies": 2, "body_api": "ChBody", "reference_offset": [0.40, 0.22, -0.35], "z": -0.30},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "per_row": 1, "role": "root hinge"},
            {"api": "ChLinkLockSpherical", "per_row": 1, "role": "inter-body joint"},
        ],
        "validation": {"equations": ["diff_norm=|disp_centered-disp_offset|", "root_gap=|body0_left-pivot|", "elbow_gap=|body0_right-body1_left|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000176",
        "name": "rigid-body COM comparison",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_body_comparison_curated.py",
        "weak_prompt": "Can you make a PyChrono comparison showing two equivalent rigid-body chains, one with centered COM graphics and one with an offset reference marker, and verify their COM motion matches?",
        "precise_prompt": "Write a PyChrono NSC rigid-body COM reference comparison with gravity [0,-9.81,0], two rows of two ChBody links each, mass 25, inertia diagonal [10,7,6], inertia products [1,2,3], link half-spacing SX=0.3, one centered-reference row at z=0.30, one offset-reference row at z=-0.30 with offset [0.40,0.22,-0.35] shown visually, a root ChLinkLockRevolute and an elbow ChLinkLockSpherical per row, dt=0.001, and no-vis diagnostics for centered and offset displacement norms, difference norm, max difference norm, each root/elbow gap, max joint gap, solution metric, mass, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for comparing centered and offset-reference rigid-body chains in PyChrono.",
        "nl2api_precise_user": "Give me the graph for two equivalent two-body COM chains with revolute roots, spherical elbows, mass 25, and offset reference graphics.",
        "think_api2nl_weak": [
            "Read the graph as an equivalence comparison between two rigid chains",
            "Use ChBody objects with the same mass and inertia",
            "Use visual markers to show centered versus offset references",
            "Use revolute root and spherical elbow joints per row",
            "Ask for displacement difference and joint-gap diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve mass, inertia, offsets, row z positions, gravity, and step",
            "Map each row to two ChBody links",
            "Map root and elbow constraints to the endpoint frames",
            "Compute diff_norm between last-body COM displacements",
            "Require per-row joint gaps and max_joint_gap",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with gravity",
            "Create two comparable two-link rows",
            "Add centered and offset reference visuals",
            "Constrain each row with root revolute and elbow spherical joints",
            "Validate equivalent COM displacement",
        ],
        "think_nl2api_precise": [
            "Map mass and inertia values to each ChBody",
            "Map visual offset markers without changing COM dynamics",
            "Map root gap and elbow gap from endpoint positions",
            "Map diff_norm from last-link displacement difference",
            "Expose no-vis solution_metric and object counts",
        ],
        "think_code_weak": [
            "Build the NSC gravity system",
            "Create two rows of visible rigid links",
            "Add COM and reference-point visuals",
            "Add root revolute and elbow spherical constraints",
            "Step both chains together",
            "Compute displacement difference and joint gaps",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact mass, inertia, offsets, SX, gravity, and dt",
            "Keep the offset as a visual reference marker only",
            "Compute each row's last-link displacement norm",
            "Compute diff_norm between the two rows",
            "Track max_diff_norm and max_joint_gap",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My COM comparison changes the actual body position when I draw the offset reference point, so the two rows no longer match. How should I repair it?",
        "think_repair": [
            "Keep COM dynamics identical between rows",
            "Represent the offset as local visual geometry",
            "Use the same mass and inertia on all links",
            "Keep the same joint topology per row",
            "Compare last-link COM displacement norms",
        ],
        "repair_answer": "Targeted repair:\n- Do not move the actual `ChBody` COM to draw the reference offset.\n- Add the offset point as a local `ChVisualShapeSphere` and a small visual connector on the same body.\n- Keep the same mass, inertia, gravity, and joint topology in both rows.\n- Validate with `diff_norm=|disp_centered-disp_offset|` and endpoint-based root/elbow joint gaps.\n- Print `max_diff_norm` and `max_joint_gap` in `--no-vis`.",
        "code_note": "The record teaches that COM dynamics and reference-point graphics should be separated; the row comparison is verified numerically.",
    }


def main() -> int:
    configs = [heavy_top_config(), rolling_coin_config(), cylinder_config(), com_config()]
    existing = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, existing + new_rows)
    print(f"appended {len(new_rows)} records; batch009 now has {len(existing) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
