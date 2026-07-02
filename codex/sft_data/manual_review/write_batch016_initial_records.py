#!/usr/bin/env python3
from __future__ import annotations

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_016_accepted_partial.jsonl"


def camera_config() -> dict:
    diagnostics = ["camera_pose", "orbit_angle", "update_rate", "expected_frames", "resolution", "resized", "fov", "noise", "filters", "lights", "target_visual", "bodies", "sensors"]
    metadata = {
        "source_file": "pychrono_demos/sensor/models/camera.py",
        "source_group": "sensor_models",
        "domain": "orbiting_camera_sensor_filter_chain",
        "api_tags": ["ChSystemNSC", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChSensorManager", "ChCameraSensor", "ChFilterCameraNoiseConstNormal", "ChFilterRGBA8Access", "ChFilterGrayscale", "ChFilterImageResize", "ChFilterR8Access"],
        "constants": {"UPDATE_RATE": 30.0, "IMAGE_WIDTH": 1280, "IMAGE_HEIGHT": 720, "FOV": 1.408, "ORBIT_RADIUS": 10.0, "ORBIT_RATE": 0.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "orbiting camera sensor filter chain",
        "mechanism_summary": "A camera orbits a fixed HMMWV chassis target, using sensor-manager lighting, camera noise, RGBA access, grayscale conversion, resize, and R8 access filters with headless pose/filter diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with orbit pose, expected frame count, resolution, filter count, light count, target visual type, body count, and sensor count."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "role": "fixed target plus orbiting camera sensor"},
        "bodies": [{"api": "ChBody", "name": "fixed_chassis_target", "visual": "scaled HMMWV mesh with box fallback", "fixed": True}],
        "sensors": [{"api": "ChCameraSensor", "update_rate": 30, "resolution": [1280, 720], "fov": 1.408, "offset_pose": "orbit radius 10, rate 0.5 rad/s"}],
        "filters": ["ChFilterCameraNoiseConstNormal", "ChFilterRGBA8Access", "ChFilterGrayscale", "ChFilterImageResize", "ChFilterR8Access"],
        "validation": {"diagnostics": diagnostics, "equations": ["p(t)=(-R*cos(omega*t), -R*sin(omega*t), 1)", "expected_frames=floor(t*update_rate)", "resized=(width/2,height/2)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000305",
        "name": "orbiting camera sensor filter chain",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sensor_camera_orbit_curated.py",
        "weak_prompt": "Can you make a PyChrono camera-sensor demo that orbits a vehicle mesh and still has a headless check for the camera pose and filter chain?",
        "precise_prompt": "Write a PyChrono camera sensor demo with a fixed HMMWV chassis target, `ChSensorManager` point/disk lighting, one `ChCameraSensor` at 30 Hz, 1280x720 resolution, FOV 1.408, lag 0, exposure 0, orbit pose `(-10*cos(0.5*t), -10*sin(0.5*t), 1)`, constant-normal camera noise, RGBA8 access, grayscale, resize to 640x360, R8 access, and a `--no-vis` path that reports camera pose, orbit angle, expected frame count, resolution, resized resolution, FOV, noise model, filter count, light count, target visual type, body count, and sensor count.",
        "nl2api_weak_user": "I need the PyChrono object graph for a camera orbiting a fixed vehicle mesh with grayscale output.",
        "nl2api_precise_user": "Give me the API graph for a 30 Hz 1280x720 orbiting camera with noise, RGBA, grayscale, resize, and R8 access filters.",
        "think_api2nl_weak": ["Read the graph as a Chrono sensor scene, not a rigid-body dynamics test", "Mention the fixed vehicle target and orbiting camera pose", "Ask for the camera filter chain and lighting", "Use expected frame count and pose as no-vis checks", "Keep resolution, FOV, and update rate visible"],
        "think_api2nl_precise": ["Preserve update rate, image size, FOV, lag, exposure, orbit radius, and orbit rate", "Map the target to a fixed ChBody with triangle-mesh visual fallback", "Map the camera to ChCameraSensor", "Map post-processing to RGBA, grayscale, resize, and R8 access filters", "Require no-vis diagnostics that avoid requiring a renderer"],
        "think_nl2api_weak": ["Use ChSystemNSC for the static sensed target", "Add a fixed target body with a mesh visual", "Attach ChSensorManager lights", "Create one ChCameraSensor with orbiting offset pose", "Validate pose, frame count, filters, and target visual"],
        "think_nl2api_precise": ["Set p(t)=(-R*cos(omega*t), -R*sin(omega*t), 1)", "Set R=10 and omega=0.5", "Set expected_frames=floor(t*30)", "Set filter order noise -> RGBA8 -> grayscale -> resize -> R8", "Expose image size and resized image size"],
        "think_code_weak": ["Build the fixed target body and sensor configuration", "Keep the visual path with ChSensorManager and ChCameraSensor", "Use a headless path that checks pose and filter parameters without creating a renderer", "Compute expected_frames from update_rate", "Print target visual, light, body, and sensor counts", "Keep argparse --no-vis runnable"],
        "think_code_precise": ["Use exact camera resolution, FOV, update rate, lag, exposure, orbit radius, and orbit rate", "Try the HMMWV mesh and fall back to a visible box", "Push the noise, RGBA, grayscale, resize, and R8 filters", "Compute orbit pose and angle at the final time", "Report resized 640x360 dimensions and filter count", "Keep the no-vis path independent of OptiX"],
        "repair_user": "My camera sensor example only opens a render window, so it fails in headless validation and I cannot tell what filters are active. How should I repair it?",
        "think_repair": ["Keep the camera sensor and orbiting target", "Separate visual rendering from the --no-vis path", "Print camera pose and expected frame count", "Report filter order and image dimensions", "Avoid creating the sensor renderer in headless mode"],
        "repair_answer": "Targeted repair:\n- Keep `ChSensorManager` and `ChCameraSensor` in the visual path.\n- Add a `--no-vis` path that computes the same orbit pose without constructing a renderer.\n- Print `camera_pose`, `orbit_angle`, `expected_frames=floor(t*update_rate)`, resolution, resized resolution, FOV, noise model, filter count, light count, target visual type, body count, and sensor count.\n- Keep filter order explicit: noise, RGBA access, grayscale, resize, then R8 access.",
        "code_note": "The no-vis path validates the sensor configuration and camera trajectory without depending on GPU rendering.",
    }


def lidar_config() -> dict:
    diagnostics = ["lidar_pose", "orbit_angle", "update_rate", "expected_scans", "samples", "points_per_scan", "horizontal_fov", "vertical_fov", "range", "sample_radius", "divergence", "filters", "target_visual", "bodies", "sensors"]
    metadata = {
        "source_file": "pychrono_demos/sensor/models/lidar.py",
        "source_group": "sensor_models",
        "domain": "orbiting_lidar_sensor_point_cloud",
        "api_tags": ["ChSystemNSC", "ChTriangleMeshConnected", "ChVisualShapeTriangleMesh", "ChSensorManager", "ChLidarSensor", "ChFilterDIAccess", "ChFilterPCfromDepth", "ChFilterXYZIAccess"],
        "constants": {"UPDATE_RATE": 5.0, "HORIZONTAL_SAMPLES": 800, "VERTICAL_SAMPLES": 300, "MAX_RANGE": 100.0, "SAMPLE_RADIUS": 2, "DIVERGENCE_ANGLE": 0.003, "ORBIT_RADIUS": 10.0, "ORBIT_RATE": 0.1},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "orbiting lidar sensor point-cloud pipeline",
        "mechanism_summary": "A 5 Hz lidar orbits a fixed chassis target with 800x300 scan samples, 360-degree horizontal FOV, vertical scan limits, depth/intensity access, point-cloud conversion, and XYZI access diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with orbit pose, expected scan count, sample grid size, point count, FOV/range/divergence constants, filter count, body count, and sensor count."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "role": "fixed target plus orbiting lidar sensor"},
        "bodies": [{"api": "ChBody", "name": "fixed_chassis_target", "visual": "scaled HMMWV mesh with box fallback", "fixed": True}],
        "sensors": [{"api": "ChLidarSensor", "update_rate": 5, "samples": [800, 300], "horizontal_fov": "2*pi", "vertical_fov": [-0.523599, 0.261799], "range": 100.0, "return_mode": "strongest"}],
        "filters": ["ChFilterDIAccess", "ChFilterPCfromDepth", "ChFilterXYZIAccess"],
        "validation": {"diagnostics": diagnostics, "equations": ["points_per_scan=horizontal_samples*vertical_samples", "expected_scans=floor(t*update_rate)", "p(t)=(-R*cos(omega*t), -R*sin(omega*t), 1)"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000306",
        "name": "orbiting lidar sensor point-cloud pipeline",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sensor_lidar_orbit_curated.py",
        "weak_prompt": "Can you make a PyChrono lidar demo that circles a vehicle mesh and reports the scan geometry without needing to open the point-cloud viewer?",
        "precise_prompt": "Write a PyChrono lidar sensor demo with a fixed HMMWV chassis target, one `ChLidarSensor` at 5 Hz, 800 horizontal samples, 300 vertical samples, horizontal FOV `2*pi`, vertical limits `-pi/6` to `pi/12`, max range 100, rectangular beam shape, sample radius 2, divergence 0.003, strongest-return mode, orbit pose `(-10*cos(0.1*t), -10*sin(0.1*t), 1)`, filters for depth/intensity access, point-cloud-from-depth, and XYZI access, plus `--no-vis` diagnostics for pose, orbit angle, expected scans, sample grid, points per scan, FOVs, range, sample radius, divergence, filter count, target visual type, body count, and sensor count.",
        "nl2api_weak_user": "I need the PyChrono graph for a lidar orbiting a fixed vehicle target and producing an XYZI point cloud.",
        "nl2api_precise_user": "Give me the API graph for a 5 Hz 800x300 lidar with 360-degree horizontal FOV, vertical limits, strongest-return mode, and XYZI access.",
        "think_api2nl_weak": ["Read the graph as a lidar scan pipeline around a static mesh", "Mention the sample grid and point-cloud conversion", "Ask for scan geometry diagnostics instead of only rendered windows", "Use expected_scans and points_per_scan for validation", "Keep range, divergence, and FOV values explicit"],
        "think_api2nl_precise": ["Preserve update rate, sample grid, horizontal and vertical FOVs, max range, sample radius, and divergence", "Map the target to a fixed ChBody mesh visual", "Map the lidar to ChLidarSensor with strongest return mode", "Map filters to DI access, PC-from-depth, and XYZI access", "Require headless diagnostics that do not construct a renderer"],
        "think_nl2api_weak": ["Use ChSystemNSC as the static target system", "Add fixed chassis target body", "Create a ChLidarSensor with an orbiting offset pose", "Add depth/intensity and point-cloud filters", "Validate scans, points per scan, FOVs, and counts"],
        "think_nl2api_precise": ["Set horizontal_fov=2*pi", "Set vertical_fov=(-pi/6, pi/12)", "Set points_per_scan=800*300", "Set expected_scans=floor(t*5)", "Expose range, divergence, sample radius, filters, and sensor count"],
        "think_code_weak": ["Build the target body and lidar configuration", "Keep the visual path with ChSensorManager and ChLidarSensor", "Use a no-vis path for deterministic scan-geometry diagnostics", "Compute orbit pose and expected scans", "Report points per scan and filter count", "Keep argparse --no-vis runnable"],
        "think_code_precise": ["Use exact sample counts, FOVs, range, sample radius, divergence, update rate, and orbit rate", "Try the HMMWV mesh and fall back to a visible box", "Push DI access, PC-from-depth, and XYZI filters", "Calculate points_per_scan=240000", "Report body and sensor counts", "Keep the no-vis path independent of OptiX"],
        "repair_user": "My lidar example depends on the point-cloud viewer, so it fails on a headless machine and gives no scan geometry checks. What should I repair?",
        "think_repair": ["Keep the lidar sensor configuration", "Separate renderer-dependent manager updates from --no-vis", "Print sample grid and points_per_scan", "Report FOV, range, divergence, return mode, and filters", "Validate expected scan count from update rate"],
        "repair_answer": "Targeted repair:\n- Keep `ChLidarSensor` and the XYZI filter graph for the visual/rendering path.\n- Add a `--no-vis` path that computes the orbit pose and scan schedule without creating the sensor renderer.\n- Print `points_per_scan=horizontal_samples*vertical_samples`, expected scan count, horizontal and vertical FOVs, max range, sample radius, divergence, filter count, body count, and sensor count.\n- Keep the target visual explicit so a missing sensed object is caught during review.",
        "code_note": "The record teaches lidar scan geometry and filter wiring while keeping validation independent of point-cloud rendering.",
    }


def vehicle_sensor_config() -> dict:
    diagnostics = ["chassis", "orbit_cam", "orbit_angle", "sensors", "cameras", "depth_cameras", "update_rate", "expected_frames", "resolution", "fov", "max_depth", "terrain_size", "track_point", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/sensor/misc/vehicle_sens.py",
        "source_group": "sensor_misc",
        "domain": "vehicle_camera_depth_sensor_rig",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasyCylinder", "ChSensorManager", "ChCameraSensor", "ChDepthCamera", "ChFilterRGBA8Access", "ChFilterDepthAccess"],
        "constants": {"UPDATE_RATE": 30.0, "IMAGE_WIDTH": 1280, "IMAGE_HEIGHT": 720, "FOV": 1.408, "MAX_DEPTH": 30.0, "ORBIT_RADIUS": 15.0, "ORBIT_RATE": 1.0, "TRACK_POINT": [0, 0, 1.75], "TERRAIN_SIZE": 600.0},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "vehicle camera and depth sensor rig",
        "mechanism_summary": "A Gator-like chassis proxy carries first-person and orbiting camera sensors plus a depth camera, preserving the vehicle-sensor layout, track point, update rate, FOV, max depth, and terrain-scale diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with chassis pose, orbit camera pose, sensor counts, expected frame count, resolution/FOV/depth constants, terrain size, track point, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "collision": "BULLET", "role": "vehicle chassis sensor rig"},
        "bodies": [{"api": "ChBodyEasyBox", "name": "Gator chassis proxy", "visual": "chassis box plus four wheel cylinders"}, {"api": "ChBodyEasyBox", "name": "rigid terrain patch proxy", "size": [18, 0.04, 18]}],
        "sensors": [{"api": "ChCameraSensor", "name": "First Person POV", "pose": [0.1, 0, 1.45]}, {"api": "ChCameraSensor", "name": "Orbiting Third Person POV", "pose": "radius 15, rate 1 rad/s"}, {"api": "ChDepthCamera", "name": "Depth Camera Sensor", "max_depth": 30.0}],
        "validation": {"diagnostics": diagnostics, "equations": ["orbit=(-15*cos(t), -15*sin(t), 3)", "expected_frames=floor(t*30)", "sensor_count=2 cameras + 1 depth camera"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000307",
        "name": "vehicle camera and depth sensor rig",
        "metadata": metadata,
        "graph": graph,
        "code_file": "sensor_vehicle_gator_rig_curated.py",
        "weak_prompt": "Can you make a PyChrono vehicle sensor rig with a front camera, an orbiting chase camera, and a depth camera, but keep it runnable in headless mode?",
        "precise_prompt": "Write a PyChrono vehicle-sensor rig based on a Gator-style chassis at `(0,0,0.4)` with a rigid terrain patch, two `ChCameraSensor` objects and one `ChDepthCamera`, update rate 30 Hz, 1280x720 images, FOV 1.408, first-person camera offset `(0.1,0,1.45)`, orbiting third-person camera `(-15*cos(t), -15*sin(t), 3)`, depth max 30, track point `(0,0,1.75)`, terrain size label 600, and `--no-vis` diagnostics for chassis pose, orbit camera pose, orbit angle, sensor/camera/depth counts, expected frames, resolution, FOV, max depth, terrain size, track point, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a vehicle-like chassis with two cameras and a depth camera.",
        "nl2api_precise_user": "Give me the graph for a Gator-style sensor rig with a front camera, orbiting third-person camera, depth camera, 30 Hz update rate, 1280x720 images, and max depth 30.",
        "think_api2nl_weak": ["Read the graph as a vehicle-mounted sensor rig", "Mention first-person, orbiting, and depth sensors", "Ask for headless diagnostics rather than a GUI-only driver loop", "Use expected_frames and sensor counts for validation", "Keep track point, FOV, and depth range explicit"],
        "think_api2nl_precise": ["Preserve chassis start, track point, update rate, image size, FOV, depth range, orbit radius, and terrain label", "Map the chassis to a visible proxy with wheels", "Map sensors to two ChCameraSensor objects plus one ChDepthCamera", "Map filters to RGBA and depth access", "Require body and link counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with a visible chassis proxy", "Add rigid terrain visual", "Attach front and orbiting cameras to the chassis", "Attach a depth camera with max depth 30", "Validate camera pose, frame count, sensor counts, and terrain label"],
        "think_nl2api_precise": ["Set the front camera pose to (0.1,0,1.45)", "Set orbit pose to (-15*cos(t),-15*sin(t),3)", "Set expected_frames=floor(t*30)", "Set sensor_count=3", "Expose max depth, track point, bodies, and links"],
        "think_code_weak": ["Build a vehicle-like chassis and terrain proxy", "Attach two cameras and one depth camera in the visual path", "Use a no-vis path that reports the same sensor rig geometry", "Compute orbit pose and expected frame count", "Report sensor counts and depth range", "Keep argparse --no-vis runnable"],
        "think_code_precise": ["Use exact update rate, resolution, FOV, front pose, orbit radius, max depth, and track point", "Create visible chassis and wheel bodies so the sensor target is not invisible", "Push RGBA access for cameras and depth access for the depth camera", "Compute the final orbit camera pose at t", "Report terrain size label and object counts", "Keep no-vis independent of sensor renderer creation"],
        "repair_user": "My vehicle sensor demo only works interactively and the validator cannot tell which sensors are attached. What should I repair?",
        "think_repair": ["Keep the vehicle-mounted camera and depth layout", "Add a no-vis path that avoids interactive rendering", "Print first-person/orbit/depth sensor counts", "Report camera pose, expected frames, FOV, and max depth", "Keep visible chassis and terrain bodies"],
        "repair_answer": "Targeted repair:\n- Separate the interactive rendering loop from a `--no-vis` validation path.\n- Keep two `ChCameraSensor` objects and one `ChDepthCamera` in the visual path.\n- Print chassis pose, orbit camera pose, orbit angle, expected frame count, sensor counts, image size, FOV, max depth, terrain size label, track point, and object counts.\n- Use visible chassis, wheel, and terrain bodies so the sensor rig is inspectable.",
        "code_note": "The code keeps the vehicle-sensor layout testable even when the sensor renderer is unavailable.",
    }


def ancf_beam_config() -> dict:
    diagnostics = ["cases", "elements_per_case", "nodes_per_case", "total_nodes", "load_cases", "torque_cases", "max_tip_norm", "reference_result", "beta", "tip_u", "load", "torque", "EA", "GAy", "GAz", "GJ", "EIy", "EIz", "rhoA", "csFact", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/ancf_beam_test.py",
        "source_group": "ports",
        "domain": "ancf_beam_five_case_benchmark_replay",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChVisualShapeLine", "ChLinePoly"],
        "constants": {"CASES": 5, "ELEMENTS": 8, "NODE_COUNT": 9, "BETA_DEGREE": 45.0, "REFERENCE_TEST_RESULT": 1.010486312300459, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_016_partial",
        "mechanism_title": "five-case ANCF beam benchmark replay",
        "mechanism_summary": "Five ANCF beam benchmark cases are shown together with root clamps, reference/deformed centerlines, node markers, force arrows, torque cue, material-section stiffness diagnostics, and source tip-displacement values.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with five case summaries, section stiffness constants, load/torque values, beta/reference scalars, total node count, body count, and link count."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "role": "ANCF benchmark visual replay"},
        "bodies": [{"api": "ChBodyEasySphere", "name": "node_markers", "count": 45}, {"api": "ChVisualShapeLine", "name": "reference_and_deformed_centerlines", "count": 10}, {"api": "ChVisualShapeLine", "name": "load_and_torque_cues", "role": "force arrows and bending torque arc"}],
        "cases": ["CantileverLinear2011", "Cantilever2011", "GeneralBending2013", "PrincetonBeamF2", "PrincetonBeamF3"],
        "validation": {"diagnostics": diagnostics, "equations": ["A=h*w", "Iyy=h*w^3/12", "Izz=w*h^3/12", "EA=E*A", "GA=G*A*ks", "tip_norm=||tip_u||"]},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000308",
        "name": "five-case ANCF beam benchmark replay",
        "metadata": metadata,
        "graph": graph,
        "code_file": "ancf_beam_five_case_curated.py",
        "weak_prompt": "Can you make a PyChrono visual replay of several ANCF beam benchmark cases at once, with the loads, nodes, and section stiffness numbers printed headlessly?",
        "precise_prompt": "Write a PyChrono five-case ANCF beam benchmark replay with cases `CantileverLinear2011`, `Cantilever2011`, `GeneralBending2013`, `PrincetonBeamF2`, and `PrincetonBeamF3`, 8 elements and 9 nodes per case, zero gravity, visible root clamps, reference and deformed centerlines, 45 node markers, force-arrow cues for loaded cases, a torque arc for the general-bending case, beta=45 degrees for Princeton loads, reference scalar 1.010486312300459, and no-vis diagnostics for case count, element/node counts, total nodes, load/torque case counts, max tip norm, beta/reference values, each case's tip displacement, load, torque, EA, GAy, GAz, GJ, EIy, EIz, rhoA, cross-section factor, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a five-case ANCF beam benchmark replay with visible nodes and load cues.",
        "nl2api_precise_user": "Give me the graph for five ANCF beam benchmark cases, 8 elements each, 9 nodes each, section stiffness diagnostics, force arrows, and one torque cue.",
        "think_api2nl_weak": ["Read the graph as a benchmark replay with five beam cases", "Mention root clamps, node markers, centerlines, load arrows, and torque cue", "Ask for section stiffness diagnostics", "Use tip displacement and max_tip_norm for validation", "Keep beta and reference scalar in the request"],
        "think_api2nl_precise": ["Preserve five case names, element/node counts, beta, reference scalar, and tip values", "Map centerlines to ChVisualShapeLine and nodes to sphere markers", "Map loads and torque to visual cues", "Compute EA, GAy, GAz, GJ, EIy, EIz, and rhoA from section constants", "Require body/link counts"],
        "think_nl2api_weak": ["Use ChSystemNSC as a zero-gravity replay host", "Create reference and deformed centerlines for each case", "Create node markers and root clamps", "Add force arrows and a torque arc where appropriate", "Validate counts, tip norms, loads, torques, and stiffness constants"],
        "think_nl2api_precise": ["Set total_nodes=5*9", "Compute A=h*w and inertia terms for each rectangular section", "Use G=E/(2*(1+nu)) and shear correction factors", "Compute tip_norm=||tip_u||", "Expose load_cases and torque_cases"],
        "think_code_weak": ["Build a self-contained visual replay with --no-vis", "Encode the five benchmark case constants", "Draw centerlines, node markers, clamps, and load/torque cues", "Compute section stiffness diagnostics", "Print case summaries and total counts", "Keep the visual scene readable"],
        "think_code_precise": ["Use exact case names, tip displacements, loads, torques, beta, and reference result", "Use 8 elements and 9 nodes for every case", "Compute EA, GAy, GAz, GJ, EIy, EIz, and rhoA", "Draw 45 node markers and per-case deformed lines", "Report max_tip_norm, load/torque case counts, bodies, and links", "Keep argparse --no-vis runnable"],
        "repair_user": "My ANCF beam benchmark replay draws five curves but loses the case constants, loads, and section stiffness checks. How should I repair it?",
        "think_repair": ["Keep all five beam benchmark cases", "Add visible node markers, root clamps, and load/torque cues", "Print tip displacement and load/torque per case", "Compute section stiffness from geometry and material constants", "Report total nodes and object counts"],
        "repair_answer": "Targeted repair:\n- Keep the five named cases and their exact tip displacement, load, torque, length, material, and section constants.\n- Add node markers and root clamps so the 8-element discretization is visible.\n- Draw force arrows for loaded cases and a torque arc for the general-bending case.\n- In `--no-vis`, compute and print `EA`, `GAy`, `GAz`, `GJ`, `EIy`, `EIz`, `rhoA`, `max_tip_norm`, beta, reference scalar, total node count, body count, and link count.",
        "code_note": "The replay is a benchmark summary: the value is in preserving the five distinct cases and their stiffness/load diagnostics.",
    }


def main() -> int:
    configs = [camera_config(), lidar_config(), vehicle_sensor_config(), ancf_beam_config()]
    rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch016 initial records")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
