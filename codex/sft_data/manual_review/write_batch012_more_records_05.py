#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_012_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000241",
    "pychrono_manual_gold_v2_000242",
    "pychrono_manual_gold_v2_000243",
    "pychrono_manual_gold_v2_000244",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def gps_imu_config() -> dict:
    diagnostics = ["model", "mass", "pos", "speed", "max_speed", "accel_frames", "gps_frames", "last_accel", "last_gps", "max_accel_norm", "gps_reference", "throttle", "steering", "braking", "update_rate", "terrain", "bodies", "contacts"]
    metadata = {
        "source_file": "sensor/models/gps_imu.py",
        "source_group": "sensor",
        "domain": "vehicle_gps_imu_sensors",
        "api_tags": ["HMMWV_Full", "RigidTerrain", "ChSensorManager", "ChAccelerometerSensor", "ChGPSSensor", "ChFilterAccelAccess", "ChFilterGPSAccess", "DriverInputs"],
        "constants": {"UPDATE_RATE": 10.0, "GPS_REFERENCE": [-89.400, 43.070, 260.0], "TERRAIN": [100, 100], "THROTTLE": 0.22, "STEERING": 0.02, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": False,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "HMMWV GPS and accelerometer sensor manager",
        "mechanism_summary": "A deterministic HMMWV run on rigid terrain attaches an accelerometer and GPS sensor to the chassis and verifies host-access buffers in no-vis mode.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed after installing GLFW; accelerometer and GPS access buffers produced 200 samples each."},
    }
    graph = {
        "system": {"api": "HMMWV_Full", "contact": "NSC", "collision": "BULLET", "terrain": "RigidTerrain 100 x 100"},
        "vehicle": {"initial_position": [0, 0, 0.5], "tire": "TMEASY", "inputs": {"throttle": 0.22, "steering": 0.02, "braking": 0.0}},
        "sensors": [
            {"api": "ChAccelerometerSensor", "body": "HMMWV chassis", "update_rate": 10.0, "offset": [-8, 0, 1], "noise": "ChNoiseNone", "filter": "ChFilterAccelAccess"},
            {"api": "ChGPSSensor", "body": "HMMWV chassis", "update_rate": 10.0, "offset": [-8, 0, 1], "reference": [-89.400, 43.070, 260.0], "noise": "ChNoiseNone", "filter": "ChFilterGPSAccess"},
        ],
        "validation": {"equations": ["max_accel_norm=max(||a_i||)", "max_speed=max(|vehicle.GetSpeed()|)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000241",
        "name": "HMMWV GPS IMU sensors",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sensor_gps_imu_hmmwv_curated.py",
        "weak_prompt": "Can you make a PyChrono vehicle sensor example that runs headlessly, attaches GPS and accelerometer sensors to a HMMWV chassis, and proves the access buffers are producing data?",
        "precise_prompt": "Write a PyChrono HMMWV sensor demo with NSC contact, Bullet collision, initial pose `(0,0,0.5)`, TMeasy tires at step 0.001, a 100 by 100 rigid terrain patch with friction 0.9, deterministic inputs throttle 0.22, steering 0.02, braking 0, and a `ChSensorManager` with a `ChAccelerometerSensor` and `ChGPSSensor` attached to the chassis at offset `(-8,0,1)`. Use update rate 10 Hz, `ChNoiseNone`, `ChFilterAccelAccess`, `ChFilterGPSAccess`, GPS reference `(-89.400,43.070,260.0)`, and no-vis diagnostics for vehicle mass/pose/speed, max speed, accel/GPS frame counts, last accel/GPS vectors, max acceleration norm, inputs, update rate, terrain constants, body count, and contact count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a vehicle with GPS and IMU-style acceleration sensors in a no-vis run.",
        "nl2api_precise_user": "Give me the graph for a HMMWV with `ChAccelerometerSensor` and `ChGPSSensor` on the chassis, access filters, GPS reference `(-89.400,43.070,260)`, and deterministic terrain driving.",
        "think_api2nl_weak": ["Read the graph as a vehicle sensor-manager demo", "Mention chassis-mounted accelerometer and GPS sensors", "Ask for host-access filters instead of image visualization", "Use max_accel_norm and frame counts as validation", "Require deterministic driver inputs for no-vis"],
        "think_api2nl_precise": ["Preserve HMMWV setup, terrain, tire type, inputs, offset pose, update rate, and GPS reference", "Map accelerometer to ChAccelerometerSensor plus ChFilterAccelAccess", "Map GPS to ChGPSSensor plus ChFilterGPSAccess", "Advance vehicle and terrain before checking speed maxima", "Require sample counts and last sensor vectors"],
        "think_nl2api_weak": ["Use HMMWV_Full with NSC contact and rigid terrain", "Create deterministic DriverInputs", "Create ChSensorManager on the vehicle system", "Attach accelerometer and GPS sensors to the chassis", "Validate access buffers, acceleration norm, and vehicle state"],
        "think_nl2api_precise": ["Map update_rate=10 and offset=(-8,0,1)", "Map ChNoiseNone for both sensors", "Map GPS reference to (-89.400,43.070,260)", "Map TMEASY tires and 100x100 terrain", "Expose accel_frames, gps_frames, last_accel, last_gps, and max_speed"],
        "think_code_weak": ["Build the HMMWV and rigid terrain", "Replace keyboard driving with fixed DriverInputs", "Attach accelerometer and GPS sensors to the chassis", "Push host access filters", "Update the sensor manager and vehicle modules in the loop", "Print frame counts and latest sensor vectors"],
        "think_code_precise": ["Use exact vehicle, terrain, sensor, input, and GPS constants", "Use ChFilterAccelAccess and ChFilterGPSAccess", "Compute max_accel_norm from the access buffer", "Track max vehicle speed", "Print sample counts, vectors, constants, and object counts", "Keep argparse --no-vis runnable"],
        "repair_user": "My vehicle sensor script is copied from an interactive demo, so it depends on rendering and keyboard input. How should I make it valid for headless SFT validation?",
        "think_repair": ["Keep the HMMWV, terrain, GPS, and accelerometer sensors", "Remove interactive driver dependency from no-vis", "Use deterministic DriverInputs", "Use access filters instead of visualization filters", "Print buffer frame counts and latest values"],
        "repair_answer": "Targeted repair:\n- Use fixed `veh.DriverInputs` in `--no-vis` instead of an interactive Irrlicht driver.\n- Keep `ChSensorManager`, `ChAccelerometerSensor`, and `ChGPSSensor` attached to the chassis.\n- Push `ChFilterAccelAccess` and `ChFilterGPSAccess` so the run can verify buffers without a window.\n- Print accelerometer/GPS frame counts, latest vectors, vehicle pose/speed, inputs, and terrain constants.",
        "code_note": "This record tests sensor access buffers that do not require camera or lidar rendering.",
    }


def eigenmode_config() -> dict:
    diagnostics = ["mode", "omega", "first_omegas", "mode_sample", "x_first4", "phase", "max_modal_disp", "max_spring_extension", "masses", "mass", "k", "c", "rest", "bodies", "links"]
    metadata = {
        "source_file": "standalone_pychrono_ports/n_mass_oscillator_eigenmodes.py",
        "source_group": "standalone_ports",
        "domain": "n_mass_eigenmode_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "numpy.linalg.eigh"],
        "constants": {"N": 12, "MASS": 1.0, "STIFFNESS": 800.0, "DAMPING": 2.0, "REST": 0.2, "MODE_AMPLITUDE": 0.08, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "12-mass spring-chain eigenmode visualizer",
        "mechanism_summary": "A fixed 12-mass spring chain computes eigenfrequencies from the stiffness matrix and animates selected mode shapes with visible TSDA coil springs.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with eigenfrequency list, mode shape sample, modal positions, displacement and spring-extension checks."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "math": {"stiffness_matrix": "fixed-left 12-mass chain", "eigenproblem": "K/M phi = omega^2 phi"},
        "bodies": [{"name": "mode_masses", "api": "ChBodyEasySphere", "count": 12, "fixed": True, "mass": 1.0, "visual": "colored spheres on a rail"}],
        "links": [{"api": "ChLinkTSDA", "count": 12, "rest_length": 0.2, "k": 800.0, "c": 2.0, "visual": "coil springs"}],
        "validation": {"equations": ["x_i=(i+1)*REST+A*phi_i*sin(omega*t)", "max_spring_extension=max(|dx_i-REST|)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000242",
        "name": "n-mass eigenmode chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "n_mass_eigenmode_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono spring-chain eigenmode visualizer with 12 masses, coil springs, and a no-vis report of the modal frequencies and displacement amplitude?",
        "precise_prompt": "Write a PyChrono 12-mass spring-chain eigenmode demo with zero gravity, mass 1 for each sphere, spring stiffness 800, damping 2, rest spacing 0.2, a fixed left anchor, 12 `ChLinkTSDA` coil springs, eigenfrequencies computed from the tridiagonal stiffness matrix using `numpy.linalg.eigh`, modal animation `x_i=(i+1)*0.2+0.08*phi_i*sin(omega*t)`, and no-vis diagnostics for selected mode index, omega, first six omegas, first four mode entries, first four x positions, phase, max modal displacement, max spring extension, mass/stiffness/damping/rest constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a fixed-end chain of masses and coil springs that visualizes normal modes.",
        "nl2api_precise_user": "Give me the graph for a 12-mass eigenmode chain with `ChLinkTSDA` springs, k=800, c=2, rest=0.2, and the matrix eigenproblem for omega and mode shapes.",
        "think_api2nl_weak": ["Read the graph as a modal spring-chain visualization", "Mention 12 visible masses and coil TSDA springs", "Ask for eigenfrequencies from a stiffness matrix", "Use x_i=x0+A*phi_i*sin(omega*t) as the animation law", "Require modal displacement and spring extension diagnostics"],
        "think_api2nl_precise": ["Preserve N, mass, stiffness, damping, rest spacing, amplitude, and step", "Map springs to ChLinkTSDA with ChVisualShapeSpring", "Map eigenpairs to numpy.linalg.eigh(K/M)", "Map selected mode to fixed body positions", "Require first_omegas and mode_sample output"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed visible masses on a rail", "Connect adjacent masses and the anchor with TSDA springs", "Compute eigenpairs from the chain stiffness matrix", "Validate omega, mode shape, displacement, and spring extension"],
        "think_nl2api_precise": ["Map N=12, M=1, K=800, C=2, REST=0.2", "Build the fixed-left tridiagonal stiffness matrix", "Normalize each mode by max absolute component", "Animate x positions from modal phase", "Expose max_modal_disp and max_spring_extension"],
        "think_code_weak": ["Build the fixed mass-chain scene", "Create one TSDA coil per spring interval", "Compute the eigenpairs", "Move fixed visual masses according to the selected mode", "Track modal displacement and spring extension", "Print frequency and mode diagnostics"],
        "think_code_precise": ["Use exact chain constants, eigenproblem, amplitude, and step", "Normalize mode vectors before animation", "Render all springs as coil springs", "Advance time explicitly for the modal visualization", "Print first six omegas and first four mode entries", "Keep argparse --no-vis runnable"],
        "repair_user": "My spring-chain mode demo only draws dots moving by hand and does not show the stiffness matrix or spring extension checks. What should I repair?",
        "think_repair": ["Keep the 12-mass modal-chain mechanism", "Build the fixed-end stiffness matrix", "Compute eigenpairs with numpy.linalg.eigh", "Attach ChLinkTSDA coil springs between masses", "Print omega, mode entries, displacements, and spring extension"],
        "repair_answer": "Targeted repair:\n- Build the tridiagonal fixed-end stiffness matrix and solve `K/M phi = omega^2 phi`.\n- Normalize the mode vector before using it for the visual positions.\n- Use `ChLinkTSDA` plus `ChVisualShapeSpring` for the chain springs.\n- In `--no-vis`, print selected omega, a mode-shape sample, modal positions, max modal displacement, and max spring extension.",
        "code_note": "The training signal is the connection between the matrix eigenproblem and the visible PyChrono spring-chain construction.",
    }


def marker_chain_config() -> dict:
    diagnostics = ["link0", "link1", "tip", "elbow", "joint_gaps", "max_joint_gap", "speeds", "max_speed", "length", "width", "density", "bodies", "links"]
    metadata = {
        "source_file": "standalone_pychrono_ports/rigid_body_marker_two_link.py",
        "source_group": "standalone_ports",
        "domain": "marker_style_two_link_revolute_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkLockRevolute"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.1, "DENSITY": 5000.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "marker-style two-link revolute chain",
        "mechanism_summary": "Two perpendicular rigid links are joined by marker-style revolute constraints, with visible support and elbow markers and joint-gap diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with link poses, tip/elbow positions, joint gaps, speeds, dimensions, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "support", "api": "ChBodyEasySphere", "fixed": True, "visual": "black pivot marker"},
            {"name": "link0", "api": "ChBodyEasyBox", "size": [1.0, 0.1, 0.1], "density": 5000.0, "visual": "red horizontal link"},
            {"name": "link1", "api": "ChBodyEasyBox", "size": [0.1, 0.1, 1.0], "density": 5000.0, "visual": "green perpendicular link"},
        ],
        "links": [
            {"api": "ChLinkLockRevolute", "between": ["link0", "support"], "pivot": [0, 0, 0]},
            {"api": "ChLinkLockRevolute", "between": ["link1", "link0"], "pivot": [1, 0, 0], "orientation": "Q_ROTATE_Z_TO_X"},
        ],
        "validation": {"equations": ["ground_gap=|link0_left-support|", "elbow_gap=|link0_right-link1_bottom|"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000243",
        "name": "marker two-link chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "marker_two_link_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono two-link marker-style revolute chain with visible pivot markers and a no-vis check that the hinge points stay together?",
        "precise_prompt": "Write a PyChrono gravity demo with a fixed support marker, a red `ChBodyEasyBox` first link of size `(1,0.1,0.1)` and density 5000, a green perpendicular second link of size `(0.1,0.1,1)` and density 5000, a `ChLinkLockRevolute` from link0 to support at `(0,0,0)`, another `ChLinkLockRevolute` from link1 to link0 at `(1,0,0)` with `Q_ROTATE_Z_TO_X`, dt=0.001, and no-vis diagnostics for link positions, tip position, elbow point, ground/elbow joint gaps, max joint gap, link speeds, max speed, geometry constants, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for two rigid links connected with marker-style revolute joints.",
        "nl2api_precise_user": "Give me the object graph for a 1 m red link, a perpendicular 1 m green link, revolute pivots at `(0,0,0)` and `(1,0,0)`, and hinge-gap diagnostics.",
        "think_api2nl_weak": ["Read the graph as a two-link marker-style rigid-body tutorial", "Mention fixed support and elbow pivot markers", "Ask for revolute constraints rather than visual-only markers", "Use hinge gaps as no-vis validation", "Require link tip and speed diagnostics"],
        "think_api2nl_precise": ["Preserve link dimensions, density, pivots, orientation, gravity, and step", "Map both hinges to ChLinkLockRevolute", "Map local endpoints to joint-gap equations", "Use the second link tip as a motion diagnostic", "Require max_joint_gap and max_speed"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create support marker plus two visible rigid links", "Add a ground revolute and an elbow revolute", "Compute endpoint positions from local body frames", "Validate joint gaps and tip motion"],
        "think_nl2api_precise": ["Map link0 size to (1,0.1,0.1)", "Map link1 size to (0.1,0.1,1)", "Map the elbow frame to (1,0,0) with Q_ROTATE_Z_TO_X", "Map density=5000 and dt=0.001", "Expose ground_gap and elbow_gap"],
        "think_code_weak": ["Build the support and two visible links", "Initialize the ground and elbow revolute joints", "Compute local endpoint positions in absolute coordinates", "Advance under gravity", "Track max joint gap and speeds", "Print tip, elbow, and gap diagnostics"],
        "think_code_precise": ["Use exact geometry, density, frames, gravity, and dt", "Keep support and elbow markers visible", "Use ChLinkLockRevolute for physical hinges", "Compute ground and elbow gaps from transformed endpoints", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My two-link marker demo has black dots at the pivots, but the links are not constrained at those markers. What should I repair?",
        "think_repair": ["Keep the marker-style two-link mechanism", "Add real revolute constraints at the marker positions", "Use transformed local endpoints to validate each hinge", "Keep both links visible", "Print joint gaps and tip motion"],
        "repair_answer": "Targeted repair:\n- Treat marker spheres as visual references only; add actual `ChLinkLockRevolute` constraints.\n- Initialize the ground hinge at `(0,0,0)` and the elbow hinge at `(1,0,0)`.\n- Use `TransformPointLocalToParent` on link endpoints to compute ground and elbow gaps.\n- Print `joint_gaps`, `max_joint_gap`, tip position, speeds, and object counts in `--no-vis`.",
        "code_note": "The important distinction is visual markers versus physical revolute constraints.",
    }


def four_link_config() -> dict:
    diagnostics = ["tip", "angles", "joint_gaps", "speeds", "max_joint_gap", "max_tip_speed", "max_tip_drop", "links_count", "mass", "inertia_zz", "bodies", "links"]
    metadata = {
        "source_file": "standalone_pychrono_ports/four_link_pendulum_chain.py",
        "source_group": "standalone_ports",
        "domain": "four_link_revolute_pendulum_chain",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChVisualShapeSphere", "ChLinkLockRevolute"],
        "constants": {"LINKS": 4, "LENGTH": 1.0, "WIDTH": 0.065, "MASS": 1.0, "INERTIA_ZZ": 1.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_012_partial",
        "mechanism_title": "four-link revolute pendulum chain",
        "mechanism_summary": "Four colored box links start horizontal under gravity and are connected by revolute joints with endpoint markers and joint-gap validation.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with tip motion, link angles, joint gaps, speeds, max tip drop, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [{"name": "four_links", "api": "ChBodyEasyBox", "count": 4, "length": 1.0, "width": 0.065, "mass": 1.0, "visual": "colored links with endpoint spheres"}],
        "links": [{"api": "ChLinkLockRevolute", "count": 4, "topology": "support-to-link0 then link-to-link chain"}],
        "validation": {"equations": ["theta_i=atan2(y_right-y_left,x_right-x_left)", "joint_gap_i=|right_endpoint_i-left_endpoint_{i+1}|", "tip_drop=max(-tip_y)"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000244",
        "name": "four-link pendulum chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "four_link_pendulum_chain_curated.py",
        "weak_prompt": "Can you make a PyChrono four-link pendulum chain with colored links, endpoint markers, and a no-vis report of tip motion and joint errors?",
        "precise_prompt": "Write a PyChrono gravity four-link pendulum with four `ChBodyEasyBox` links of length 1, width 0.065, mass 1, inertia zz 1, endpoint sphere visuals, a fixed support at x=-0.5, one ground `ChLinkLockRevolute`, three inter-link `ChLinkLockRevolute` joints, dt=0.001, and no-vis diagnostics for final tip position, each link angle, all joint gaps, each link speed, max joint gap, max tip speed, max tip drop, link count, mass, inertia, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a four-link pendulum made from revolute-connected rigid bodies.",
        "nl2api_precise_user": "Give me the graph for four 1 m links, four revolute joints, endpoint markers, mass 1, inertia zz 1, and tip/joint-gap diagnostics.",
        "think_api2nl_weak": ["Read the graph as a four-link gravity pendulum chain", "Mention colored links and endpoint markers", "Ask for actual revolute joints between links", "Use tip position and joint gaps as validation", "Require per-link angles and speeds"],
        "think_api2nl_precise": ["Preserve link count, length, width, mass, inertia, gravity, and step", "Map support and inter-link pivots to ChLinkLockRevolute", "Map angles from transformed endpoints", "Map tip_drop=max(-tip_y)", "Require all joint gaps and max speed"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create four visible link bodies", "Add endpoint sphere visuals", "Connect support and links with revolute joints", "Validate tip, angles, speeds, and hinge gaps"],
        "think_nl2api_precise": ["Map four ChBodyEasyBox links with length 1", "Map support pivot at x=-0.5", "Map three inter-link pivots between local endpoints", "Map mass=1 and inertia_zz=1", "Expose max_joint_gap, max_tip_speed, and max_tip_drop"],
        "think_code_weak": ["Build the support, reference line, and four links", "Attach endpoint markers to each link", "Initialize one support revolute and three link revolutes", "Advance under gravity", "Compute angles from link endpoints", "Print tip motion, gaps, and speed diagnostics"],
        "think_code_precise": ["Use exact link geometry, mass, inertia, gravity, and dt", "Compute each endpoint with TransformPointLocalToParent", "Use ChLinkLockRevolute for all four joints", "Track max joint gap, tip speed, and tip drop", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My four-link pendulum has four boxes, but some links are just placed next to each other and not physically hinged. How should I repair it?",
        "think_repair": ["Keep the four rigid links", "Add one ground revolute and three inter-link revolutes", "Use endpoint markers only as visuals", "Compute joint gaps from transformed endpoints", "Print tip, angle, and gap diagnostics"],
        "repair_answer": "Targeted repair:\n- Use `ChLinkLockRevolute` for the support hinge and every inter-link hinge.\n- Keep endpoint spheres as visuals, not constraints.\n- Compute each link angle from transformed left/right endpoints.\n- Compute joint gaps between adjacent endpoints and print `max_joint_gap`, tip position, speeds, and tip drop in `--no-vis`.",
        "code_note": "The record distinguishes a true revolute chain from a row of adjacent visual boxes.",
    }


def main() -> int:
    configs = [gps_imu_config(), eigenmode_config(), marker_chain_config(), four_link_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"wrote {len(new_rows)} new records; batch now has {len(rows) + len(new_rows)} records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
