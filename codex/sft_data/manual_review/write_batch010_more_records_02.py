#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_010_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000189",
    "pychrono_manual_gold_v2_000190",
    "pychrono_manual_gold_v2_000191",
    "pychrono_manual_gold_v2_000192",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def four_bar_config() -> dict:
    diagnostics = [
        "bar0",
        "bar4",
        "bar0_angle",
        "energy",
        "energy_drift",
        "max_energy_drift",
        "joint_gap_sum",
        "max_joint_gap",
        "joints",
        "bars",
        "mass",
        "length",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/four_bar_iftomm.py",
        "source_group": "ports",
        "domain": "iftomm_double_four_bar",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeSphere", "QuatFromAngleZ"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "MASS": 1.0, "V0": 1.0, "STEP": 0.001, "JOINTS": 7, "BARS": 5},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "IFToMM double four-bar linkage",
        "mechanism_summary": "Five visible rigid bars form a planar double four-bar mechanism with three ground pins and four inter-bar revolute joints.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with seven joint-closure gaps, bar state, energy drift, and object-count diagnostics.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "ground rail and pin markers", "api": "ChBodyEasyBox/ChBodyEasySphere", "fixed": True, "visual": "rail plus six black pin markers"},
            {
                "name": "bars",
                "api": "ChBodyEasyBox",
                "count": 5,
                "length": 1.0,
                "width": 0.1,
                "mass": 1.0,
                "centers": [[0, 0.5], [0.5, 1.0], [1.0, 0.5], [1.5, 1.0], [2.0, 0.5]],
                "initial_angles": ["pi/2", 0, "pi/2", 0, "pi/2"],
                "visual": "colored bars with endpoint markers",
            },
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["bar0", "ground"], "point": [0, 0, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar2", "ground"], "point": [1, 0, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar4", "ground"], "point": [2, 0, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar1", "bar0"], "point": [0, 1, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar3", "bar1"], "point": [1, 1, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar3", "bar2"], "point": [1, 1, 0]},
            {"api": "ChLinkLockRevolute", "between": ["bar4", "bar3"], "point": [2, 1, 0]},
        ],
        "validation": {
            "equations": ["joint_gap=|world(endpoint_a)-world(endpoint_b)|", "E=sum(0.5*m*v^2+0.5*Jz*wz^2+m*g*y)", "energy_drift=E-E0"],
            "diagnostics": diagnostics,
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000189",
        "name": "IFToMM double four-bar linkage",
        "metadata": metadata,
        "graph": graph,
        "code_file": "iftomm_double_four_bar_curated.py",
        "weak_prompt": "Can you make a PyChrono double four-bar linkage with visible bars and pins, then give me a no-vis check for joint closure?",
        "precise_prompt": "Write a PyChrono NSC IFToMM-style double four-bar with five 1 m by 0.1 m visible ChBodyEasyBox bars, 1 kg per bar, initial centers (0,0.5), (0.5,1), (1,0.5), (1.5,1), and (2,0.5), vertical bars rotated pi/2, initial velocities matching V0=1, three ground revolutes at (0,0), (1,0), (2,0), four inter-bar revolutes at (0,1), shared (1,1), and (2,1), dt=0.001, and no-vis diagnostics for bar positions, bar0 angle, total energy, energy drift, seven joint gaps, max joint gap, bar count, joint count, mass, length, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a planar double four-bar linkage with pin joints.",
        "nl2api_precise_user": "Give me the API graph for the five-bar IFToMM double four-bar with seven revolute constraints and closure-gap diagnostics.",
        "think_api2nl_weak": ["Read the graph as a constrained planar linkage", "Translate five ChBodyEasyBox bars into user-facing mechanism language", "Mention three ground pins and four inter-bar pins", "Keep endpoint markers and fixed pin markers visible", "Ask for joint closure and energy diagnostics"],
        "think_api2nl_precise": ["Preserve the five initial bar centers and pi/2 rotations", "Preserve V0-based translational and angular velocities", "Map seven pin constraints to ChLinkLockRevolute", "Compute closure gaps from local endpoints", "Require total energy and energy drift"],
        "think_nl2api_weak": ["Use ChSystemNSC with negative-y gravity", "Create ground, rail, pin markers, and five colored bars", "Use ChLinkLockRevolute at the three ground pins", "Use four more revolutes at shared bar endpoints", "Validate all seven closure gaps"],
        "think_nl2api_precise": ["Map each bar center and angle to SetPos and SetRot", "Map V0 to SetPosDt and SetAngVelLocal", "Map pin coordinates to world ChFramed joints", "Compute E=sum(T+V) as an energy proxy", "Expose max_joint_gap and energy_drift"],
        "think_code_weak": ["Build the five-bar NSC linkage", "Add visible rail, pin markers, and endpoint markers", "Attach seven revolute constraints", "Step the constrained mechanism", "Compute endpoint closure gaps", "Track energy drift and max gap", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact length, width, mass, V0, gravity, and dt", "Set vertical bars with QuatFromAngleZ(pi/2)", "Create the three ground joints and four inter-bar joints", "Compute joint_gap=|p_a-p_b| for all seven pins", "Compute total energy and drift from initial energy", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My double four-bar draws five bars but the shared pins are not checked, so I cannot tell if the mechanism is really closed. What should I repair?",
        "think_repair": ["Keep the five visible rigid bars", "Add all seven ChLinkLockRevolute pin constraints", "Compute endpoint-to-endpoint closure gaps", "Track the maximum joint gap", "Print bar state and energy drift"],
        "repair_answer": "Targeted repair:\n- Use seven real `ChLinkLockRevolute` constraints: three to ground and four between bar endpoints.\n- Add fixed pin markers only as visualization, not as substitutes for constraints.\n- Compute each closure gap from the bars' local endpoints transformed to world coordinates.\n- Print `joint_gap_sum`, `max_joint_gap`, bar positions, bar0 angle, and energy drift in `--no-vis`.",
        "code_note": "The useful check is the seven-pin closure error; visible bars alone do not prove the linkage constraints are correct.",
    }


def laval_rotor_config() -> dict:
    diagnostics = [
        "shaft",
        "left_deflection",
        "right_deflection",
        "max_deflection",
        "omega",
        "spin_error",
        "max_spin_error",
        "omega0",
        "resonance_ratio",
        "eps",
        "damping",
        "bushings",
        "visual_springs",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/rigid_rotor_3d_basic_behaviour.py",
        "source_group": "ports",
        "domain": "laval_rotor_bearing_bushing",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualShapeCylinder"],
        "constants": {"LENGTH": 1.0, "MASS": 2.0, "RADIUS": 0.75, "DISK_LENGTH": 0.2, "STIFFNESS": 800.0, "OMEGA0": 28.2842712475, "BASE_EPS": 0.01, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "Laval rotor with Cartesian bearing bushings",
        "mechanism_summary": "An eccentric rotor spins about its shaft while two Cartesian ChLinkBushing bearing supports provide translational stiffness and damping; coil springs are visual-only bearing indicators.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with shaft point, bearing deflections, spin error, resonance ratio, bushing count, and visual-spring count.",
        },
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "left_support/right_support", "api": "ChBodyEasyBox", "fixed": True, "anchors": [[-0.5, 0, 0], [0.5, 0, 0]]},
            {"name": "rotor", "api": "ChBody", "mass": 2.0, "inertia": ["Jxx=0.5*m*r^2", "Jyy=Jzz=0.25*m*r^2+m*disk_length^2/12"], "visual": "shaft cylinder, disk cylinder, COM marker, shaft marker, body axes"},
        ],
        "links": [
            {"api": "ChLinkBushing", "name": "left bearing", "stiffness": [800, 800, 800], "damping": "mode dependent"},
            {"api": "ChLinkBushing", "name": "right bearing", "stiffness": [0, 800, 800], "damping": "mode dependent"},
            {"api": "ChLinkTSDA", "count": 2, "role": "zero-force coil visualization", "visual": "ChVisualShapeSpring"},
        ],
        "equations": ["omega0=sqrt(2*k/m)", "bearing_deflection=|world(rotor_bearing_local)-anchor|", "spin_error=omega_x-omega_initial"],
        "validation": {"diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000190",
        "name": "Laval rotor bearing bushing",
        "metadata": metadata,
        "graph": graph,
        "code_file": "laval_rotor_bearing_curated.py",
        "weak_prompt": "Can you build a PyChrono Laval rotor demo with an eccentric spinning disk, bearing stiffness, and a no-vis check for bearing deflection?",
        "precise_prompt": "Write a PyChrono Laval rotor with zero gravity, length 1.0, mass 2.0, radius parameter 0.75, disk length 0.2, inertia Jxx=0.5*m*r^2 and Jyy=Jzz=0.25*m*r^2+m*disk_length^2/12, bearing anchors at x=+-0.5, ChLinkBushing translational stiffness 800 N/m, damping ratio 0.002, selectable modes 0/1/2 with omega values 0.5*omega0, omega0, and 2*omega0 where omega0=sqrt(2*k/m), visual shaft/disk/support bodies plus visual-only coil springs, dt=0.001, and no-vis diagnostics for shaft point, left/right bearing deflection, max deflection, omega vector, spin error, max spin error, omega0, resonance ratio, eccentricity, damping, bushing count, visual-spring count, bodies, and links.",
        "nl2api_weak_user": "I need the API graph for a spinning Laval rotor supported by flexible bearings.",
        "nl2api_precise_user": "Give me the object graph for a 2 kg eccentric rotor with two ChLinkBushing bearings and mode-dependent spin speeds.",
        "think_api2nl_weak": ["Read the graph as a 3D rotor-bearing model", "Translate ChLinkBushing matrices as bearing stiffness and damping", "Keep the TSDA springs as visual-only coils", "Mention the eccentric shaft and disk visuals", "Ask for bearing deflection and spin diagnostics"],
        "think_api2nl_precise": ["Preserve mass, inertia formulas, k=800, eps, and omega0", "Map left bearing to xyz stiffness", "Map right bearing to yz stiffness only", "Use omega/omega0 as the resonance ratio", "Require deflection and spin-error checks"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed bearing support bodies", "Create a ChBody rotor with shaft and disk visuals", "Connect supports with ChLinkBushing matrices", "Add zero-force TSDA coil visuals and deflection diagnostics"],
        "think_nl2api_precise": ["Map mode 0/1/2 to omega choices", "Map stiffness and damping to ChMatrix66d diagonals", "Map rotor bearing points to local coordinates", "Compute bearing_deflection from world points", "Expose max_spin_error and resonance_ratio"],
        "think_code_weak": ["Build the zero-gravity rotor system", "Add visible supports, shaft, disk, COM marker, and axes", "Add two ChLinkBushing bearing supports", "Add visual-only coil springs for readability", "Enforce the target x spin in the short run", "Track bearing deflections and spin error", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact rotor constants, inertia formulas, k, damping ratio, and dt", "Compute omega0=sqrt(2*k/m)", "Map mode to eps, damping, and omega_initial", "Use ChMatrix66d for bushing stiffness/damping", "Compute deflection=|world(local_bearing)-anchor|", "Print all requested diagnostics", "Keep --mode and --no-vis runnable"],
        "repair_user": "My rotor script shows a shaft and two rods, but it does not model bearing stiffness or verify spin. What should I repair?",
        "think_repair": ["Keep the visible rotor and support bodies", "Replace rod-like bearing placeholders with ChLinkBushing", "Use ChMatrix66d translational stiffness and damping", "Keep springs only as coil visualization", "Print deflection and spin-error diagnostics"],
        "repair_answer": "Targeted repair:\n- Add two `ChLinkBushing` connectors between fixed supports and the rotor using 6x6 stiffness/damping matrices.\n- Use xyz stiffness on the left bearing and yz stiffness on the right bearing.\n- Keep `ChLinkTSDA` springs at zero stiffness/damping only as `ChVisualShapeSpring` coil visuals.\n- Track `bearing_deflection=|world(rotor_local)-anchor|` and `spin_error=omega_x-omega_target`.\n- Print deflections, resonance ratio, spin error, bushing count, and visual-spring count in `--no-vis`.",
        "code_note": "The bearing behavior is carried by ChLinkBushing matrices; the coil springs are only visual indicators.",
    }


def friction_suite_config() -> dict:
    diagnostics = [
        "coordinate_sum",
        "free",
        "stair",
        "cube",
        "cube_speed",
        "max_cube_speed",
        "min_stair_z",
        "contacts",
        "max_contacts",
        "friction",
        "kn",
        "gn",
        "tracked_bodies",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/general_contact_friction_tests.py",
        "source_group": "ports",
        "domain": "smc_friction_contact_suite",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox", "ChForce", "ChVisualShapeBox"],
        "constants": {"L": 1.0, "A": 0.1, "R": 0.05, "MASS": 0.025, "K_CONTACT": 1000.0, "D_CONTACT": 0.2, "FRICTION": 0.8, "GRAVITY": 10.0, "STEP": 0.0002},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "SMC friction contact test suite",
        "mechanism_summary": "A single SMC scene combines rolling spheres, pressure contact pairs, a small sphere climbing stairs, and a sliding contact cube in a walled floor.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with tracked body positions, cube speed, stair height, contact count, and SMC material constants.",
        },
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, -10]},
        "materials": [{"api": "ChContactMaterialSMC", "friction": 0.8, "restitution": 0.02, "kn": 1000, "gn": 0.2, "kt": 1000, "gt": 0.2}],
        "bodies": [
            {"name": "floor and walls", "api": "ChBodyEasyBox", "fixed": True, "contact": True},
            {"name": "stair blocks", "api": "ChBodyEasyBox", "count": 3, "fixed": True, "contact": True},
            {"name": "rolling and pressure spheres", "api": "ChBodyEasySphere", "roles": ["free rolling", "critical midpoint", "pressure pair", "rolling-friction pair"]},
            {"name": "stair sphere", "api": "ChBodyEasySphere", "radius": 0.025, "initial_omega": [-0.05, -5, 0]},
            {"name": "sliding cube analogue", "api": "ChBodyEasyBox", "velocity": [-2, 0, 0], "visual": "red corner markers"},
        ],
        "loads": [{"api": "ChForce", "body": "loaded pressure sphere", "Fy": "-K_CONTACT*R*0.10"}],
        "validation": {"equations": ["coordinate_sum=sum(|tracked positions and rotations|)", "contacts=system.GetNumContacts()", "cube_speed=||v_cube||"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000191",
        "name": "SMC friction contact suite",
        "metadata": metadata,
        "graph": graph,
        "code_file": "smc_friction_contact_suite_curated.py",
        "weak_prompt": "Can you make a PyChrono SMC friction test scene with rolling spheres, a stair sphere, and a sliding cube, plus a concise no-vis contact report?",
        "precise_prompt": "Write a PyChrono SMC friction contact suite using Bullet collision, gravity [0,0,-10], contact material friction 0.8, restitution 0.02, kn=kt=1000, gn=gt=0.2, a contact floor and four walls, three stair blocks, a free rolling sphere, a slow critical midpoint sphere, a fixed/loaded pressure sphere pair with Fy=-K_CONTACT*R*0.10, a fixed/moving rolling-friction sphere pair, a smaller stair sphere, a sliding cube analogue with corner markers, dt=0.0002, and no-vis diagnostics for coordinate sum, free sphere position, stair sphere position, cube position, cube speed, max cube speed, min stair z, contacts, max contacts, friction, kn, gn, tracked body count, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a mixed SMC friction/contact benchmark.",
        "nl2api_precise_user": "Give me the API graph for the SMC scene with floor walls, stairs, rolling spheres, pressure contact pair, and sliding cube.",
        "think_api2nl_weak": ["Read the graph as a mixed soft-contact suite", "Translate SMC material settings into user-facing friction/contact requirements", "Mention rolling, pressure, stair, and sliding cases", "Keep all contact bodies visible", "Ask for contact counts and tracked positions"],
        "think_api2nl_precise": ["Preserve L, A, R, mass, friction, kn, gn, gravity, and step", "Map floor/walls/stairs to fixed contact boxes", "Map each sphere role to ChBodyEasySphere", "Map pressure load to ChForce", "Require coordinate_sum, cube speed, stair z, and contacts"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create SMC material with friction and stiffness/damping", "Add fixed floor, walls, and stair blocks", "Add rolling, pressure, and stair sphere cases", "Add sliding cube and contact diagnostics"],
        "think_nl2api_precise": ["Map kn/kt and gn/gt to ChContactMaterialSMC setters", "Map the loaded pressure pair force to ChForce.SetF_y", "Map cube velocity to SetPosDt", "Track selected bodies with coordinate_sum", "Expose contacts and max_contacts"],
        "think_code_weak": ["Build the SMC contact scene", "Add contact-enabled floor, walls, and stairs", "Create visible rolling and pressure sphere cases", "Create the sliding cube with corner markers", "Advance soft-contact dynamics", "Track contacts, stair height, and cube speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, mass, material, gravity, and dt", "Set SMC friction, restitution, kn, kt, gn, and gt", "Apply the pressure-pair load with ChForce", "Compute coordinate_sum over tracked bodies", "Track max_contacts, min_stair_z, and max_cube_speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My friction contact scene has shapes, but the material constants and contact summary are missing. How should I fix it?",
        "think_repair": ["Keep the mixed contact benchmark", "Use ChSystemSMC with Bullet collision", "Set SMC friction, restitution, stiffness, and damping", "Enable collision on all floor/sphere/cube bodies", "Print contacts plus tracked motion diagnostics"],
        "repair_answer": "Targeted repair:\n- Use `ChSystemSMC` and `ChContactMaterialSMC` with explicit friction, restitution, normal/tangential stiffness, and damping.\n- Make floor, walls, stairs, spheres, and the sliding cube collision-enabled.\n- Apply the pressure-pair preload with `ChForce.SetF_y`.\n- Add visual axis/corner markers so rolling and sliding are readable.\n- Print tracked positions, `system.GetNumContacts()`, max contacts, cube speed, stair height, and material constants in `--no-vis`.",
        "code_note": "This record is contact-heavy: correctness comes from SMC material settings and contact diagnostics, not only from visible bodies.",
    }


def sphere_bounce_config() -> dict:
    diagnostics = [
        "y",
        "vy",
        "gaps",
        "min_gaps",
        "max_overlap",
        "contacts",
        "max_contacts",
        "max_speed",
        "kinetic_y",
        "restitution",
        "kn",
        "gn",
        "bodies",
        "links",
    ]
    metadata = {
        "source_file": "pychrono_demos/ports/contact_sphere_sphere_test.py",
        "source_group": "ports",
        "domain": "smc_sphere_sphere_bounce",
        "api_tags": ["ChSystemSMC", "ChContactMaterialSMC", "ChBodyEasySphere", "ChBodyEasyBox"],
        "constants": {"RADIUS": 0.1, "MASS": 1.6, "Y_INIT": 0.5, "VY_INIT": 10.0, "CONTACT_STIFFNESS": 1000000.0, "RESTITUTION": 0.7, "STEP": 0.0004},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "SMC sphere-sphere bounce test",
        "mechanism_summary": "A moving contact sphere travels along y between two fixed contact spheres in a zero-gravity SMC system with restitution and stiffness set explicitly.",
        "manual_review": {
            "status": "accepted_after_manual_read",
            "validated_no_vis": True,
            "validation_note": "0.2 s no-vis run passed with moving sphere state, two contact gaps, overlap, contact count, restitution, stiffness, and object counts.",
        },
    }
    graph = {
        "system": {"api": "ChSystemSMC", "collision": "BULLET", "gravity": [0, 0, 0]},
        "material": {"api": "ChContactMaterialSMC", "friction": 0, "restitution": 0.7, "kn": 1000000, "gn": 0, "kt": 1000000, "gt": 0},
        "bodies": [
            {"name": "lower fixed sphere", "api": "ChBodyEasySphere", "radius": 0.1, "fixed": True, "position": [0, -0.2, 0], "contact": True},
            {"name": "upper fixed sphere", "api": "ChBodyEasySphere", "radius": 0.1, "fixed": True, "position": [0, 1.2, 0], "contact": True},
            {"name": "moving sphere", "api": "ChBodyEasySphere", "radius": 0.1, "mass": 1.6, "position": [0, 0.5, 0], "velocity": [0, 10, 0], "contact": True},
            {"name": "travel guide", "api": "ChBodyEasyBox", "fixed": True, "visual_only": True},
        ],
        "validation": {
            "equations": ["gap_lower=y-y_lower-2R", "gap_upper=y_upper-y-2R", "max_overlap=max(0,-gap_lower,-gap_upper)", "K_y=0.5*m*vy^2"],
            "diagnostics": diagnostics,
        },
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000192",
        "name": "SMC sphere-sphere bounce",
        "metadata": metadata,
        "graph": graph,
        "code_file": "smc_sphere_sphere_bounce_curated.py",
        "weak_prompt": "Can you make a small PyChrono sphere-sphere contact test where one sphere bounces between two fixed spheres, with a headless gap report?",
        "precise_prompt": "Write a PyChrono SMC sphere-sphere bounce test with Bullet collision, zero gravity, radius 0.1, moving sphere mass 1.6, moving sphere initial y=0.5 and vy=10, lower fixed sphere center y=-0.2, upper fixed sphere center y=1.2, ChContactMaterialSMC friction 0, restitution 0.7, kn=kt=1e6, gn=gt=0, dt=0.0004, a visible travel guide, and no-vis diagnostics for y, vy, lower/upper gaps, min gaps, max overlap, contacts, max contacts, max speed, y kinetic energy, restitution, kn, gn, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a moving sphere bouncing between two fixed contact spheres.",
        "nl2api_precise_user": "Give me the API graph for an SMC sphere-sphere bounce with R=0.1, m=1.6, vy0=10, restitution 0.7, and kn=1e6.",
        "think_api2nl_weak": ["Read the graph as an isolated SMC sphere-sphere contact test", "Translate the two fixed spheres and one moving sphere into a simple request", "Mention zero gravity and restitution", "Keep the travel guide visual-only", "Ask for gap and contact diagnostics"],
        "think_api2nl_precise": ["Preserve radius, mass, y positions, velocity, restitution, kn, and step", "Map all three spheres to contact-enabled ChBodyEasySphere", "Compute two signed gaps from center distances", "Compute max_overlap from negative gaps", "Require contact count and kinetic energy"],
        "think_nl2api_weak": ["Use ChSystemSMC with Bullet collision", "Create two fixed contact spheres", "Create one moving contact sphere with initial y velocity", "Use SMC material with restitution", "Validate lower/upper gaps and contacts"],
        "think_nl2api_precise": ["Map material constants to ChContactMaterialSMC setters", "Map moving sphere mass and density", "Map fixed sphere centers at -0.2 and 1.2", "Compute gap_lower and gap_upper", "Expose max_overlap and max_contacts"],
        "think_code_weak": ["Build the zero-gravity SMC system", "Add two fixed visible contact spheres", "Add the moving contact sphere and guide", "Step the contact dynamics", "Compute signed lower and upper gaps", "Track overlap, contacts, and speed", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact R, mass, initial y/vy, material constants, and dt", "Enable collision on all three spheres", "Compute gap_lower=y-y_lower-2R and gap_upper=y_upper-y-2R", "Track max_overlap=max(0,-gaps)", "Compute kinetic_y=0.5*m*vy^2", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My sphere bounce example only prints y position, so I cannot tell when contact occurs or whether the contact material is configured. What should I add?",
        "think_repair": ["Keep the moving-between-fixed-spheres setup", "Use ChSystemSMC and contact-enabled spheres", "Set restitution and stiffness explicitly", "Compute lower and upper signed gaps", "Print overlap and contact-count diagnostics"],
        "repair_answer": "Targeted repair:\n- Use `ChSystemSMC` with Bullet collision and `ChContactMaterialSMC` on all three spheres.\n- Set restitution, normal/tangential stiffness, and damping explicitly.\n- Compute `gap_lower=y-y_lower-2R` and `gap_upper=y_upper-y-2R`.\n- Track `max_overlap=max(0,-gap_lower,-gap_upper)` and `max_contacts`.\n- Print y, vy, gaps, overlap, contacts, material constants, and kinetic energy in `--no-vis`.",
        "code_note": "This compact contact record teaches signed gap checks and SMC material parameters for sphere-sphere collision.",
    }


def main() -> int:
    configs = [four_bar_config(), laval_rotor_config(), friction_suite_config(), sphere_bounce_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch010 now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
