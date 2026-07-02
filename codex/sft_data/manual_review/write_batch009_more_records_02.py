#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import BATCH_PATH, MANUAL_DIR, make_records, write_jsonl


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    return [json.loads(line) for line in BATCH_PATH.read_text(encoding="utf-8").splitlines() if line.strip()]


def distance_pendulum_config() -> dict:
    diagnostics = [
        "position",
        "speed",
        "angle",
        "distance",
        "length_error",
        "max_length_error",
        "min_y",
        "max_speed",
        "energy_proxy",
        "length",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/distance_constraint_pendulum.py",
        "source_group": "ports",
        "domain": "distance_constraint_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 0.8, "MASS": 2.5, "RADIUS": 0.055, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "distance-constrained point pendulum",
        "mechanism_summary": "A visible point mass is constrained to remain a fixed distance from a ground anchor while gravity drives pendulum motion.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with distance, length-error, angle, speed, energy proxy, and object-count diagnostics.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "none"},
            {"name": "pendulum_mass", "api": "ChBodyEasySphere", "radius": 0.055, "mass": 2.5, "initial_position": [0.8, 0, 0], "visual": "red sphere"},
            {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.045, "visual": "dark sphere"},
        ],
        "links": [{"api": "ChLinkDistance", "between": ["pendulum_mass", "ground"], "rest_length": 0.8}],
        "validation": {
            "equations": ["length_error=distance.GetCurrentDistance()-L", "angle=atan2(y,x)", "energy_proxy=0.5*m*|v|^2+m*g*y"],
            "diagnostics": diagnostics,
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000169",
        "name": "distance-constrained pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "distance_constraint_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono distance-constraint pendulum with a visible point mass and a headless check that tells me whether the fixed length is being maintained?",
        "precise_prompt": "Write a PyChrono NSC distance-constrained pendulum using gravity [0,-9.81,0], a 2.5 kg visible sphere of radius 0.055 initially at [0.8,0,0], a fixed ground anchor, one ChLinkDistance of length 0.8, dt=0.001, and no-vis diagnostics for position, speed, angle, current distance, length error, maximum length error, minimum y, maximum speed, energy proxy, length, mass, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a simple point-mass pendulum held by a fixed-distance constraint.",
        "nl2api_precise_user": "Give me the API graph for a 2.5 kg sphere constrained by a ChLinkDistance of length 0.8 to a fixed ground anchor.",
        "think_api2nl_weak": [
            "Read the graph as a pendulum with a holonomic distance constraint",
            "Use ChSystemNSC with gravity",
            "Represent the bob as a visible ChBodyEasySphere",
            "Represent the fixed length with ChLinkDistance, not a spring",
            "Ask for length-error and angle diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve mass, radius, length, gravity, and step",
            "Map the anchor to a fixed ground frame",
            "Map distance.GetCurrentDistance()-L to the constraint error",
            "Use atan2(y,x) for a planar pendulum angle",
            "Require speed, min_y, energy proxy, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC and negative-y gravity",
            "Create a fixed ground body and visible anchor marker",
            "Create a visible sphere bob at the constraint length",
            "Attach ChLinkDistance between bob and ground",
            "Validate distance error, angle, and speed",
        ],
        "think_nl2api_precise": [
            "Map the 2.5 kg bob to ChBodyEasySphere",
            "Map the 0.8 m fixed length to ChLinkDistance",
            "Keep the anchor at the world origin",
            "Compute length_error and max_length_error during stepping",
            "Expose --no-vis duration and step controls",
        ],
        "think_code_weak": [
            "Build a gravity-driven NSC system",
            "Add a visible bob and fixed anchor marker",
            "Add ChLinkDistance with rest length L",
            "Step the constrained pendulum",
            "Compute angle=atan2(y,x) and length error",
            "Track min_y and max_speed",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact mass, radius, length, gravity, and dt",
            "Initialize the bob at [L,0,0]",
            "Use ChLinkDistance rather than a visual-only rod",
            "Track max |distance-L| across the run",
            "Compute energy_proxy=0.5*m*v^2+m*g*y",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My pendulum bob is visible, but I only drew a line to the anchor, so the bob does not actually stay at a fixed length. What should I repair?",
        "think_repair": [
            "Keep the visible pendulum bob",
            "Add a fixed ground body at the anchor",
            "Use ChLinkDistance for the holonomic length constraint",
            "Initialize the bob on the length circle",
            "Report distance error and maximum distance error",
        ],
        "repair_answer": "Targeted repair:\n- Add a fixed ground body that owns the anchor frame.\n- Replace the decorative line with `ChLinkDistance` initialized with rest length 0.8.\n- Keep the bob as a visible `ChBodyEasySphere` with mass 2.5 kg.\n- In `--no-vis`, print `distance.GetCurrentDistance()-L`, the maximum absolute length error, angle, speed, and object counts.",
        "code_note": "The no-vis check is mechanism-specific: the main correctness signal is that the distance constraint length remains near 0.8 m.",
    }


def double_pendulum_config() -> dict:
    diagnostics = [
        "upper_position",
        "lower_position",
        "tip_position",
        "bar_angles",
        "root_gap",
        "elbow_gap",
        "max_root_gap",
        "max_elbow_gap",
        "min_tip_y",
        "max_tip_speed",
        "length",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/double_pendulum_2d.py",
        "source_group": "ports",
        "domain": "planar_double_revolute_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.06, "MASS": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "planar double revolute pendulum",
        "mechanism_summary": "Two visible rigid bars swing under gravity with a root revolute joint to ground and an elbow revolute joint between the bars.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with bar positions, tip position, joint closure gaps, angles, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "upper_bar", "api": "ChBodyEasyBox", "size": [1.0, 0.06, 0.06], "mass": 1.0, "visual": "red bar"},
            {"name": "lower_bar", "api": "ChBodyEasyBox", "size": [1.0, 0.06, 0.06], "mass": 1.0, "visual": "blue bar"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "name": "root", "between": ["upper_bar", "ground"], "world_frame": [-0.5, 0, 0]},
            {"api": "ChLinkLockRevolute", "name": "elbow", "between": ["lower_bar", "upper_bar"], "world_frame": [0.5, 0, 0]},
        ],
        "validation": {"equations": ["root_gap=|upper_left-root_anchor|", "elbow_gap=|upper_right-lower_left|", "angle=atan2(axis_x.y,axis_x.x)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000170",
        "name": "planar double pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "planar_double_revolute_pendulum_curated.py",
        "weak_prompt": "Can you build a PyChrono two-link planar pendulum with visible bars and a no-vis report that checks the two revolute joints are staying closed?",
        "precise_prompt": "Write a PyChrono NSC planar double pendulum with gravity [0,-9.81,0], two visible ChBodyEasyBox bars of length 1.0, width 0.06, mass 1.0, a root ChLinkLockRevolute at world [-0.5,0,0], an elbow ChLinkLockRevolute at world [0.5,0,0], dt=0.001, and no-vis diagnostics for upper/lower bar positions, tip position, both bar angles, root gap, elbow gap, maximum root gap, maximum elbow gap, minimum tip y, maximum tip speed, length, mass, body count, and link count.",
        "nl2api_weak_user": "I need an API graph for a planar double pendulum made from two rigid bars and revolute joints.",
        "nl2api_precise_user": "Give me the PyChrono graph for two 1 m bars joined by root and elbow ChLinkLockRevolute constraints.",
        "think_api2nl_weak": [
            "Read the graph as a two-rigid-link pendulum",
            "Use ChBodyEasyBox for both visible bars",
            "Use ChLinkLockRevolute at the root and elbow",
            "Use gravity to drive the swing",
            "Ask for joint gap and tip diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve bar length, width, mass, gravity, and step",
            "Map the root frame to world [-0.5,0,0]",
            "Map the elbow frame to world [0.5,0,0]",
            "Compute gaps from bar endpoints",
            "Require angles, tip travel, and object counts",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with gravity",
            "Create two visible rigid box bars",
            "Pin the first bar to ground with ChLinkLockRevolute",
            "Pin the second bar to the first with ChLinkLockRevolute",
            "Validate root and elbow closure errors",
        ],
        "think_nl2api_precise": [
            "Map each 1 m bar to ChBodyEasyBox",
            "Map the root anchor to the left end of the upper bar",
            "Map the elbow anchor to the shared bar endpoint",
            "Compute angles from each body's local x axis",
            "Track min_tip_y and max_tip_speed",
        ],
        "think_code_weak": [
            "Build the gravity-driven NSC system",
            "Add two colored visible bars",
            "Add root and elbow revolute joints",
            "Advance the swing dynamics",
            "Compute endpoint-based joint gaps",
            "Track tip height and speed",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact bar size, mass, gravity, joint frames, and dt",
            "Compute world endpoints from body rotation",
            "Set root_gap=|upper_left-root_anchor|",
            "Set elbow_gap=|upper_right-lower_left|",
            "Track maximum gaps over the run",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My double pendulum has two bars, but the elbow is just drawn at the connection and the bars separate numerically. How should I repair it?",
        "think_repair": [
            "Keep two visible rigid bars",
            "Use ChLinkLockRevolute for the root hinge",
            "Use another ChLinkLockRevolute for the elbow hinge",
            "Place joint frames at the true bar endpoints",
            "Report endpoint closure gaps",
        ],
        "repair_answer": "Targeted repair:\n- Create two `ChBodyEasyBox` bars with visible shapes.\n- Add a root `ChLinkLockRevolute` at the upper bar's left end.\n- Add an elbow `ChLinkLockRevolute` at the shared endpoint between bars.\n- Validate by computing `root_gap=|upper_left-root_anchor|` and `elbow_gap=|upper_right-lower_left|`.\n- Print both current and maximum gaps in `--no-vis`.",
        "code_note": "The training signal is the actual revolute constraint graph plus endpoint-based closure diagnostics, not just two moving boxes.",
    }


def sphere_contact_config() -> dict:
    diagnostics = [
        "y",
        "vy",
        "speed",
        "lower_gap",
        "upper_gap",
        "min_gap",
        "contacts",
        "max_contacts",
        "max_speed",
        "kinetic",
        "kn",
        "gn",
        "restitution",
        "radius",
        "mass",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_sphere_sphere_test.py",
        "source_group": "ports",
        "domain": "smc_sphere_sphere_restitution",
        "api_tags": ["ChSystemSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChContactMaterialSMC"],
        "constants": {"RADIUS": 0.1, "MASS": 1.6, "VY_INIT": 10.0, "KN": 1000000.0, "GN": 0.0, "RESTITUTION": 0.7, "STEP": 0.0004},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "SMC sphere-sphere restitution contact",
        "mechanism_summary": "A moving sphere travels between two fixed spheres in zero gravity with SMC contact stiffness and restitution controlling bounce behavior.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with moving sphere state, fixed-sphere gaps, contact counts, contact parameters, and kinetic energy.",
        },
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "lower_fixed_sphere", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.1, "position": [0, -0.2, 0]},
            {"name": "upper_fixed_sphere", "api": "ChBodyEasySphere", "fixed": True, "radius": 0.1, "position": [0, 1.2, 0]},
            {"name": "moving_sphere", "api": "ChBodyEasySphere", "mass": 1.6, "radius": 0.1, "initial_position": [0, 0.5, 0], "initial_velocity": [0, 10, 0]},
        ],
        "contact": {"api": "ChContactMaterialSMC", "friction": 0.0, "restitution": 0.7, "kn": 1000000.0, "gn": 0.0, "kt": 1000000.0, "gt": 0.0},
        "validation": {"equations": ["lower_gap=y-y_lower-2R", "upper_gap=y_upper-y-2R", "kinetic=0.5*m*|v|^2"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000171",
        "name": "SMC sphere-sphere contact",
        "metadata": metadata,
        "graph": graph,
        "code_file": "smc_sphere_sphere_restitution_curated.py",
        "weak_prompt": "Can you make a PyChrono sphere-sphere bounce test with a moving ball between two fixed balls, and print the contact gaps and contact count headlessly?",
        "precise_prompt": "Write a PyChrono SMC sphere-sphere restitution demo with Bullet collision, zero gravity, two fixed ChBodyEasySphere bodies of radius 0.1 at y=-0.2 and y=1.2, one visible moving sphere of radius 0.1 and mass 1.6 starting at y=0.5 with velocity [0,10,0], ChContactMaterialSMC with friction 0, restitution 0.7, kn=1e6, gn=0, kt=1e6, gt=0, dt=0.0004, and no-vis diagnostics for y, vy, speed, lower/upper gaps, minimum gap, contacts, maximum contacts, maximum speed, kinetic energy, kn, gn, restitution, radius, mass, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a soft-contact restitution test where one sphere bounces between two fixed spheres.",
        "nl2api_precise_user": "Give me the PyChrono graph for an SMC sphere contact test with R=0.1, moving mass 1.6, vy=10, kn=1e6, and restitution 0.7.",
        "think_api2nl_weak": [
            "Read the graph as a sphere-sphere contact benchmark",
            "Use ChSystemSMC and Bullet collision",
            "Make two fixed spheres and one moving sphere",
            "Use ChContactMaterialSMC for restitution and stiffness",
            "Ask for gaps, contact count, and kinetic diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve radius, mass, initial y velocity, kn, gn, and restitution",
            "Map fixed spheres to y=-0.2 and y=1.2",
            "Map zero gravity to isolate contact bounce",
            "Compute lower/upper sphere gaps from centers",
            "Require contacts, min_gap, and kinetic energy",
        ],
        "think_nl2api_weak": [
            "Use ChSystemSMC with zero gravity",
            "Create fixed lower and upper contact spheres",
            "Create the moving ChBodyEasySphere between them",
            "Assign SMC contact stiffness and restitution",
            "Validate with contact gaps and contact count",
        ],
        "think_nl2api_precise": [
            "Map R=0.1 and mass=1.6 to sphere bodies",
            "Map vy=10 to SetPosDt on the moving sphere",
            "Map kn, gn, kt, gt, and restitution to ChContactMaterialSMC",
            "Track min_gap to catch penetration/contact",
            "Expose --no-vis diagnostics",
        ],
        "think_code_weak": [
            "Build an SMC collision system",
            "Add two fixed visible contact spheres",
            "Add one moving visible contact sphere",
            "Step the zero-gravity bounce",
            "Compute lower and upper contact gaps",
            "Track contacts, min_gap, and kinetic energy",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact radius, mass, centers, velocity, restitution, and stiffness",
            "Set material friction to zero for a clean bounce",
            "Compute density from mass and radius",
            "Track max_contacts and max_speed over the run",
            "Compute kinetic=0.5*m*|v|^2",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My sphere bounce test uses collision-enabled spheres, but restitution and stiffness never affect the result. What is missing?",
        "think_repair": [
            "Keep the three-sphere contact layout",
            "Use ChSystemSMC for penalty contact",
            "Create a ChContactMaterialSMC with restitution and stiffness",
            "Pass the material into all contact spheres",
            "Print gaps and contacts to verify collision",
        ],
        "repair_answer": "Targeted repair:\n- Switch the system to `ChSystemSMC` and Bullet collision.\n- Build a `ChContactMaterialSMC` and set `SetRestitution(0.7)`, `SetKn(1e6)`, `SetGn(0)`, `SetKt(1e6)`, and `SetGt(0)`.\n- Pass that material to the fixed and moving `ChBodyEasySphere` objects with collision enabled.\n- Print lower/upper contact gaps, `system.GetNumContacts()`, and kinetic energy in `--no-vis`.",
        "code_note": "This record is about SMC contact parameters and restitution, so the diagnostics focus on gaps, contacts, and moving-sphere energy.",
    }


def gyro_config() -> dict:
    diagnostics = [
        "omega0",
        "omega1",
        "omega2",
        "transverse_ratios",
        "max_middle_ratio",
        "energies",
        "max_omega_norm",
        "inertia",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/gyro_stability.py",
        "source_group": "ports",
        "domain": "free_rigid_gyro_stability",
        "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
        "constants": {"ANGULAR_SPEED": 5.0, "EPS": 0.0002, "INERTIA": [0.0002, 0.0007, 0.0011], "STEP": 0.0005},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_009_partial",
        "mechanism_title": "free rigid gyroscope stability comparison",
        "mechanism_summary": "Three identical free rigid bodies spin about their minimum, intermediate, and maximum principal inertia axes with small transverse disturbances.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with local angular velocities, transverse ratios, kinetic energies, inertia values, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "gyro_x_axis", "api": "ChBody", "mass": 1.0, "inertia": [0.0002, 0.0007, 0.0011], "local_angular_velocity": [5.0, 0.001, 0.001], "visual": "crossed cylinders plus marker"},
            {"name": "gyro_y_axis", "api": "ChBody", "mass": 1.0, "inertia": [0.0002, 0.0007, 0.0011], "local_angular_velocity": [0.001, 5.0, 0.001], "visual": "crossed cylinders plus marker"},
            {"name": "gyro_z_axis", "api": "ChBody", "mass": 1.0, "inertia": [0.0002, 0.0007, 0.0011], "local_angular_velocity": [0.001, 0.001, 5.0], "visual": "crossed cylinders plus marker"},
        ],
        "settings": {"use_gyro_torque": True, "collision": False},
        "validation": {"equations": ["E=0.5*(Ix*wx^2+Iy*wy^2+Iz*wz^2)", "middle_ratio=sqrt(wx^2+wz^2)/|wy|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000172",
        "name": "free rigid gyro stability",
        "metadata": metadata,
        "graph": graph,
        "code_file": "gyro_stability_axes_curated.py",
        "weak_prompt": "Can you make a PyChrono gyro stability comparison with three free rigid bodies spinning about different principal axes and a no-vis summary of angular velocity drift?",
        "precise_prompt": "Write a PyChrono free-rigid-body gyro stability demo with zero gravity, three visible ChBody gyros of mass 1.0, inertia [2e-4,7e-4,1.1e-3], gyroscopic torque enabled, no collision, initial local angular velocities [5,0.001,0.001], [0.001,5,0.001], and [0.001,0.001,5], dt=0.0005, and no-vis diagnostics for all three local angular velocity vectors, transverse ratios, maximum middle-axis transverse ratio, kinetic energies, maximum angular speed norm, inertia values, body count, and link count.",
        "nl2api_weak_user": "I need the API graph for a free rigid-body gyroscope stability demo comparing spin about the principal axes.",
        "nl2api_precise_user": "Give me the PyChrono graph for three no-gravity gyros with inertia [2e-4,7e-4,1.1e-3] and local spins mostly about x, y, and z.",
        "think_api2nl_weak": [
            "Read the graph as a principal-axis spin comparison",
            "Use free ChBody objects with SetUseGyroTorque(True)",
            "Use zero gravity and no collision",
            "Visualize each gyro with cylinders and an orientation marker",
            "Ask for angular velocity and energy diagnostics",
        ],
        "think_api2nl_precise": [
            "Preserve inertia, spin magnitude, disturbance EPS, and step",
            "Map three bodies to x-, y-, and z-axis spin cases",
            "Use local angular velocity vectors",
            "Compute E=0.5*omega^T I omega",
            "Require transverse ratios and max middle-axis ratio",
        ],
        "think_nl2api_weak": [
            "Use ChSystemNSC with zero gravity",
            "Create three free ChBody gyros",
            "Set the same principal inertia on each body",
            "Enable gyro torque and disable collision",
            "Validate local angular velocities and transverse ratios",
        ],
        "think_nl2api_precise": [
            "Map inertia to SetInertiaXX",
            "Map initial spins to SetAngVelLocal",
            "Map visual crossed cylinders to ChVisualShapeCylinder",
            "Compute energy and transverse ratios from local omega",
            "Keep the run headless-testable",
        ],
        "think_code_weak": [
            "Build a zero-gravity NSC system",
            "Add three free visible rigid gyros",
            "Enable gyroscopic torque on each body",
            "Assign x-, y-, and z-dominant local spins",
            "Step the free rigid-body dynamics",
            "Track transverse ratios and angular speed norms",
            "Print no-vis diagnostics",
        ],
        "think_code_precise": [
            "Use exact inertia, spin speed, EPS disturbance, and dt",
            "Create crossed-cylinder visuals plus orientation markers",
            "Set collision off so only free rotation remains",
            "Compute energy=0.5*(Ix*wx^2+Iy*wy^2+Iz*wz^2)",
            "Track the maximum middle-axis transverse ratio",
            "Print all requested diagnostics",
            "Keep argparse --no-vis runnable",
        ],
        "repair_user": "My gyro comparison rotates three shapes visually, but the angular velocities stay artificial and I do not see the intermediate-axis behavior. What should I fix?",
        "think_repair": [
            "Keep the three free rigid bodies",
            "Set realistic principal inertias",
            "Enable gyroscopic torque on each body",
            "Set local angular velocities about x, y, and z axes",
            "Report transverse ratios and kinetic energy",
        ],
        "repair_answer": "Targeted repair:\n- Use real `ChBody` objects with `SetInertiaXX([2e-4, 7e-4, 1.1e-3])`.\n- Call `SetUseGyroTorque(True)` on every gyro.\n- Disable collision and set gravity to zero so the test isolates free rigid-body rotation.\n- Initialize local angular velocities mostly about x, y, and z with a small transverse disturbance.\n- In `--no-vis`, print local angular velocity vectors, transverse ratios, and kinetic energies.",
        "code_note": "The diagnostics teach the free rigid-body mechanism: angular velocity drift and transverse ratios are more relevant than position.",
    }


def main() -> int:
    configs = [distance_pendulum_config(), double_pendulum_config(), sphere_contact_config(), gyro_config()]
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
