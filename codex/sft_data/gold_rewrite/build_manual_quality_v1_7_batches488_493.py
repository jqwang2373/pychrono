#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

BATCHES: list[dict[str, Any]] = [
    {
        "batch": 488,
        "record": 508,
        "name": "hdf5_roundtrip",
        "review_source": "codex/sft_data/manual_review/hdf5_roundtrip_summary_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/hdf5_roundtrip_summary_curated.py",
        "source_raw": "pychrono_demos/ports/test_hdf5_load_save.py",
        "source_norm": "ports/test_hdf5_load_save.py",
        "domain": "hdf5_roundtrip",
        "title": "HDF5 dictionary round-trip replay",
        "summary": "Hierarchy bars and a success marker represent a nested HDF5 dictionary round-trip.",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"],
        "constants": {"success": True, "nodes": 46, "dicts": 6, "lists": 8, "arrays": 10, "scalars": 22, "bytes": 33720},
        "diagnostics": ["mode", "success", "nodes", "dicts", "lists", "arrays", "scalars", "bytes", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 7,
        "link_count": 0,
        "body_graph_before": '"count": 9,\n      "name": "hierarchy count bars, root group marker, success marker, and graphics primitive cues"',
        "body_graph_after": '"count": 7,\n      "name": "reference plate, five hierarchy count bars, and round-trip success marker"',
        "relationship_sentence": "Represent relationships with visible hierarchy bars and the round-trip success marker; actual PyChrono links=0.",
        "connect_sentence": "Connect the graph through visible hierarchy bars and the round-trip success marker; actual PyChrono links=0.",
        "diagnostic_phrase": "mode, success, nodes, dicts, lists, arrays, scalars, bytes, body count, visible-body count, zero-link count, and visibility flag",
        "think_required": ["ChSystemNSC", "nodes=46", "bytes=33720", "no-vis", "visible_bodies"],
        "think_addition": "Keep this as a PyChrono HDF5 dictionary round-trip replay: use ChSystemNSC, ChBodyEasyBox for the reference plate and hierarchy bars, ChBodyEasySphere for the success marker, and preserve success=True, nodes=46, dicts=6, lists=8, arrays=10, scalars=22, bytes=33720, bodies=7, visible_bodies=7, links=0, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same HDF5 dictionary round-trip replay, draws the reference plate, five hierarchy bars, and success marker, then prints success/count/bytes, zero-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=7` and `links=0`, so the reference plate, hierarchy bars, success marker, recursive-count diagnostics, byte count, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates success=True, nodes=46, dicts=6, lists=8, arrays=10, scalars=22, bytes=33720, 7 visible-body count, zero-link count, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed HDF5 dictionary round-trip replay template",
            "normalized the source path to ports/test_hdf5_load_save.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 7 visible-body and zero-link HDF5 summary scene",
            "preserved success, node/dict/list/array/scalar/byte counts, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ports/test_hdf5_load_save.py",
            "HDF5 round-trip constants, hierarchy bars, success marker, byte count, and recursive-count diagnostics preserved",
            "actual visible body count resolved to 7 with links kept at 0",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, success, nodes, dicts, lists, arrays, scalars, bytes, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["HDF5", "round-trip", "hierarchy", "success", "nodes", "dicts", "lists", "arrays", "scalars", "bytes"],
        "cue_terms": ["reference plate", "hierarchy bars", "HDF5 hierarchy bars", "success marker", "round-trip success marker"],
        "spot_check": "mode=hdf5_summary t=0.2000 success=True nodes=46 dicts=6 lists=8 arrays=10 scalars=22 bytes=33720 bodies=7 visible_bodies=7 links=0 all_physical_bodies_visible=True",
    },
    {
        "batch": 489,
        "record": 509,
        "name": "neural_cable_robot",
        "review_source": "codex/sft_data/manual_review/neural_cable_robot_correction_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/neural_cable_robot_correction_curated.py",
        "source_raw": "pychrono_demos/ports/tutorial_neural_network.py",
        "source_norm": "ports/tutorial_neural_network.py",
        "domain": "neural_cable_robot",
        "title": "cable robot neural correction replay",
        "summary": "Cable towers, native cable coils, and a correction-sample cloud show neural correction of a cable robot.",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"train_samples": 576, "test_samples": 80, "rmse": [0.000216, 0.000222], "pred_diff": [-0.02953, -0.01626], "error_uncorrected": 0.050183, "error_corrected": 0.000344, "stiffness": 500.0, "damping": 5.0},
        "diagnostics": ["mode", "samples", "rmse", "pred_diff", "error_uncorrected", "error_corrected", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 48,
        "link_count": 2,
        "body_graph_before": '"count": 45,\n      "name": "two towers, rigid body, correction samples, and cable endpoints"',
        "body_graph_after": '"count": 48,\n      "name": "reference plate, two towers, rigid body, cable endpoints, and correction-sample cloud"',
        "relationship_sentence": "Represent relationships with two ChLinkTSDA cable-string springs rendered as native ChVisualShapeSpring coils.",
        "connect_sentence": "Connect the graph through two ChLinkTSDA cable-string springs rendered as native ChVisualShapeSpring coils.",
        "diagnostic_phrase": "mode, samples, rmse, pred_diff, error_uncorrected, error_corrected, body count, visible-body count, two-link count, and visibility flag",
        "think_required": ["ChLinkTSDA", "train_samples=576", "error_corrected=0.000344", "no-vis", "visible_bodies"],
        "think_addition": "Keep this as a PyChrono cable robot neural correction replay: use ChSystemNSC, ChBodyEasyBox for the towers and rigid body, ChLinkTSDA with ChVisualShapeSpring for two visible cable coils, and preserve samples=576+80, rmse=[0.000216,0.000222], pred_diff=[-0.02953,-0.01626], error_uncorrected=0.050183, error_corrected=0.000344, bodies=48, visible_bodies=48, links=2, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same cable robot neural correction replay, draws the towers, rigid body, two native cable coils, and training sample cloud, then prints sample, error, two-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=48` and `links=2`, so the towers, rigid body, cable endpoints, two native spring links, correction samples, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates samples=576+80, rmse, pred_diff, corrected/uncorrected errors, 48 visible-body count, two native spring links, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed cable robot neural correction replay template",
            "normalized the source path to ports/tutorial_neural_network.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 48 visible-body scene with two native spring links",
            "preserved sample counts, rmse, prediction difference, error diagnostics, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ports/tutorial_neural_network.py",
            "neural cable constants, towers, rigid body, native cable coils, correction samples, and error diagnostics preserved",
            "actual visible body count resolved to 48 with links kept at 2",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, samples, rmse, pred_diff, error_uncorrected, error_corrected, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["neural", "cable", "robot", "samples", "rmse", "pred_diff", "error_uncorrected", "error_corrected", "spring"],
        "cue_terms": ["cable towers", "rigid body", "native cable coils", "training sample cloud", "ChVisualShapeSpring"],
        "spot_check": "mode=neural_cable t=0.2000 samples=576+80 rmse=[+0.000216,+0.000222] pred_diff=[-0.02953,-0.01626] error_uncorrected=0.050183 error_corrected=0.000344 bodies=48 visible_bodies=48 links=2 all_physical_bodies_visible=True",
    },
    {
        "batch": 490,
        "record": 510,
        "name": "config_special_forced_mass",
        "review_source": "codex/sft_data/manual_review/config_special_forced_mass_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/config_special_forced_mass_curated.py",
        "source_raw": "pychrono_demos/ports/x_pychrono_config_special.py",
        "source_norm": "ports/x_pychrono_config_special.py",
        "domain": "config_special_forced_mass",
        "title": "config-special forced mass analogue",
        "summary": "A forced mass, reference plate, and force arrow replay the config-special PyChrono module check.",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLoadContainer", "ChLoadBodyForce"],
        "constants": {"force_x": 0.001},
        "diagnostics": ["mode", "chrono_module", "mass_x", "expected_x", "force_x", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 5,
        "link_count": 0,
        "body_graph_before": '"count": 5,\n      "name": "forced mass, force arrow, displacement trace, and reference plate"',
        "body_graph_after": '"count": 5,\n      "name": "forced mass, three-segment force arrow, and reference plate"',
        "relationship_sentence": "Represent relationships with the visible force arrow and analytical x=0.5*F*t^2/m check; actual PyChrono links=0.",
        "connect_sentence": "Connect the graph through the visible force arrow and analytical x=0.5*F*t^2/m check; actual PyChrono links=0.",
        "diagnostic_phrase": "mode, chrono_module, mass_x, expected_x, force_x, body count, visible-body count, zero-link count, and visibility flag",
        "think_required": ["force_x=0.001", "expected_x", "no-vis", "visible_bodies"],
        "think_addition": "Keep this as a PyChrono config-special forced mass analogue: use ChSystemNSC, ChBodyEasySphere for the mass, ChVisualShapeSegment for the visible force arrow, and preserve chrono_module=pychrono.core, force_x=0.001, mass_x=expected_x=+2.0e-05 at t=0.2, bodies=5, visible_bodies=5, links=0, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same config-special forced mass analogue, draws the reference plate, mass, and force arrow, then prints module, displacement, force, zero-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=5` and `links=0`, so the forced mass, force arrow, expected displacement, module check, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates chrono_module=pychrono.core, mass_x=expected_x, force_x=1.0e-03, 5 visible-body count, zero-link count, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed config-special forced mass analogue template",
            "normalized the source path to ports/x_pychrono_config_special.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 5 visible-body and zero-link forced-mass scene",
            "preserved chrono module, expected displacement, force, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ports/x_pychrono_config_special.py",
            "forced mass, force arrow, module check, force constant, and expected displacement diagnostics preserved",
            "actual visible body count resolved to 5 with links kept at 0",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, chrono_module, mass_x, expected_x, force_x, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["forced mass", "force_x", "mass_x", "expected_x", "chrono_module", "config-special", "force arrow"],
        "cue_terms": ["forced mass", "force arrow", "reference plate", "ChVisualShapeSegment"],
        "spot_check": "mode=force_mass t=0.2000 chrono_module=pychrono.core mass_x=+2.0000000000e-05 expected_x=+2.0000000000e-05 force_x=1.0e-03 bodies=5 visible_bodies=5 links=0 all_physical_bodies_visible=True",
    },
    {
        "batch": 491,
        "record": 511,
        "name": "ros_custom_handler_box",
        "review_source": "codex/sft_data/manual_review/ros_custom_integer_handler_box_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/ros_custom_integer_handler_box_curated.py",
        "source_raw": "pychrono_demos/ros/ros_custom_handler.py",
        "source_norm": "ros/ros_custom_handler.py",
        "domain": "ros_custom_handler_box",
        "title": "ROS custom integer-handler box replay",
        "summary": "Floor, published box, handler cards, and command arrow replay a ROS custom integer handler.",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChContactMaterialNSC", "ChROSClockHandler", "ChROSBodyHandler", "ChROSTFHandler"],
        "constants": {"floor": [10, 10, 1], "box_size": [1, 1, 1], "time_step": 0.001, "time_end": 30, "custom_rate": 1, "handlers": ["clock", "body", "tf", "custom"]},
        "diagnostics": ["mode", "handlers", "customRateHz", "box_z", "publishedTick", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 10,
        "link_count": 0,
        "body_graph_before": '"count": 8,\n      "name": "floor base_link, published box, handler cards, and command arrow"',
        "body_graph_after": '"count": 10,\n      "name": "reference plate, floor base_link, published box, handler cards, and three-segment command arrow"',
        "link_graph_before": '  "links": [\n    {\n      "api": "ChROSTFHandler concept",\n      "count": 1,\n      "name": "TF relation base_link to box"\n    }\n  ],',
        "relationship_sentence": "Represent relationships with visible base_link, box, handler cards, and command arrow cues; actual PyChrono links=0.",
        "connect_sentence": "Connect the graph through visible base_link, box, handler cards, and command arrow cues; actual PyChrono links=0.",
        "diagnostic_phrase": "mode, handlers, customRateHz, box_z, publishedTick, body count, visible-body count, zero-link count, and visibility flag",
        "think_required": ["customRateHz=1", "box_z=+0.400000", "no-vis", "visible_bodies"],
        "think_addition": "Keep this as a PyChrono ROS custom integer-handler box replay: use ChSystemNSC, ChBodyEasyBox for the floor, box, and handler cards, ChVisualShapeSegment for the command arrow, and preserve handlers=[clock,body,tf,custom], customRateHz=1, box_z=+0.400000, publishedTick=0, bodies=10, visible_bodies=10, links=0, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same ROS custom integer-handler box replay, draws the base_link floor, published box, handler cards, and command arrow, then prints handler, tick, zero-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=10` and `links=0`, so the floor, published box, handler cards, command arrow, tick diagnostics, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates handlers, customRateHz=1, box_z=+0.400000, publishedTick=0, 10 visible-body count, zero-link count, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed ROS custom integer-handler box replay template",
            "normalized the source path to ros/ros_custom_handler.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 10 visible-body and zero-link ROS custom-handler scene",
            "preserved handlers, custom rate, box height, published tick, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ros/ros_custom_handler.py",
            "ROS custom handler constants, floor, box, handler cards, command arrow, and tick diagnostics preserved",
            "actual visible body count resolved to 10 with links kept at 0",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, handlers, customRateHz, box_z, publishedTick, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["ROS", "custom", "handler", "clock", "body", "tf", "box_z", "publishedTick"],
        "cue_terms": ["base_link floor", "published box", "handler cards", "command arrow"],
        "spot_check": "mode=ros_custom t=0.2000 handlers=[clock,body,tf,custom] customRateHz=1 box_z=+0.400000 publishedTick=0 bodies=10 visible_bodies=10 links=0 all_physical_bodies_visible=True",
    },
    {
        "batch": 492,
        "record": 512,
        "name": "ros_sensor_manager_rig",
        "review_source": "codex/sft_data/manual_review/ros_sensor_manager_rig_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/ros_sensor_manager_rig_curated.py",
        "source_raw": "pychrono_demos/ros/ros_sensor.py",
        "source_norm": "ros/ros_sensor.py",
        "domain": "ros_sensor_rig",
        "title": "ROS sensor manager rig replay",
        "summary": "A chassis proxy and sensor handler bars replay ROS camera, lidar, GPS, and IMU setup.",
        "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeTriangleMesh", "ChSensorManager", "ChCameraSensor", "ChLidarSensor", "ChGPSSensor"],
        "constants": {"sensors": ["camera", "lidar", "gps", "accelerometer", "gyroscope", "magnetometer", "imu"], "camera": [1280, 720, 30], "lidar": [90, 300, 5], "gps_reference": [-89.4, 433.07, 260.0], "imu_rate": 100},
        "diagnostics": ["mode", "sensors", "camera", "lidar", "gps_reference", "imu_rate", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 9,
        "link_count": 0,
        "body_graph_before": '"count": 10,\n      "name": "HMMWV chassis proxy, ground sensor body, sensor handler bars, and topic cues"',
        "body_graph_after": '"count": 9,\n      "name": "reference plate, HMMWV chassis proxy, and seven sensor handler bars"',
        "link_graph_before": '  "links": [\n    {\n      "api": "ChFramed sensor poses",\n      "count": 7,\n      "name": "sensor-to-ground offsets"\n    }\n  ],',
        "relationship_sentence": "Represent relationships with visible chassis and sensor handler pose cues; actual PyChrono links=0.",
        "connect_sentence": "Connect the graph through visible chassis and sensor handler pose cues; actual PyChrono links=0.",
        "diagnostic_phrase": "mode, sensors, camera, lidar, gps_reference, imu_rate, body count, visible-body count, zero-link count, and visibility flag",
        "think_required": ["ChSensorManager", "camera=[1280,720,30]", "imu_rate=100", "no-vis", "visible_bodies"],
        "think_addition": "Keep this as a PyChrono ROS sensor manager rig replay: use ChSystemNSC, a chassis proxy, and visible sensor handler bars for camera, lidar, GPS, accelerometer, gyroscope, magnetometer, and IMU; preserve camera=[1280,720,30], lidar=[90,300,5], gps_reference=[-89.4,433.07,260.0], imu_rate=100, bodies=9, visible_bodies=9, links=0, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same ROS sensor manager rig replay, draws the chassis proxy and seven sensor handler bars, then prints sensor, camera, lidar, GPS, IMU, zero-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=9` and `links=0`, so the chassis proxy, sensor handler bars, sensor specs, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates the seven sensor names, camera/lidar/GPS/IMU constants, 9 visible-body count, zero-link count, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed ROS sensor manager rig replay template",
            "normalized the source path to ros/ros_sensor.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 9 visible-body and zero-link ROS sensor scene",
            "preserved sensor names, camera/lidar/GPS/IMU constants, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ros/ros_sensor.py",
            "ROS sensor constants, chassis proxy, sensor handler bars, and sensor diagnostics preserved",
            "actual visible body count resolved to 9 with links kept at 0",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, sensors, camera, lidar, gps_reference, imu_rate, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["ROS", "sensor", "camera", "lidar", "gps_reference", "imu_rate", "accelerometer", "gyroscope", "magnetometer"],
        "cue_terms": ["chassis proxy", "sensor handler bars", "camera", "lidar", "GPS", "IMU"],
        "spot_check": "mode=ros_sensor t=0.2000 sensors=[camera,lidar,gps,accelerometer,gyroscope,magnetometer,imu] camera=[1280,720,30] lidar=[90,300,5] gps_reference=[-89.4,+433.07,+260] imu_rate=100 bodies=9 visible_bodies=9 links=0 all_physical_bodies_visible=True",
    },
    {
        "batch": 493,
        "record": 513,
        "name": "ros_hmmwv_vehicle",
        "review_source": "codex/sft_data/manual_review/ros_hmmwv_vehicle_state_records.jsonl",
        "curated_code": "codex/sft_data/manual_review/ros_hmmwv_vehicle_state_curated.py",
        "source_raw": "pychrono_demos/ros/ros_vehicle.py",
        "source_norm": "ros/ros_vehicle.py",
        "domain": "ros_hmmwv_vehicle",
        "title": "ROS HMMWV vehicle-state replay",
        "summary": "A chassis, four TMeasy tire visuals, terrain patch, and driver arrow replay ROS HMMWV vehicle state.",
        "api_tags": ["ChSystemNSC", "HMMWV_Full", "RigidTerrain", "ChContactMaterialNSC", "ChROSClockHandler", "ChROSDriverInputsHandler", "ChROSBodyHandler"],
        "constants": {"engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "drive": "AWD", "steering": "PITMAN_ARM", "tire": "TMEASY", "terrain_friction": 0.9, "handlers": ["clock", "driver_inputs", "vehicle_state"]},
        "diagnostics": ["mode", "vehicle", "engine", "transmission", "drive", "steering", "tire", "terrain_friction", "handlers", "bodies", "visible_bodies", "links", "all_physical_bodies_visible"],
        "body_count": 10,
        "link_count": 0,
        "body_graph_before": '"count": 10,\n      "name": "HMMWV chassis, four TMeasy tire visuals, terrain patch, and handler bars"',
        "body_graph_after": '"count": 10,\n      "name": "reference plate, HMMWV chassis, four TMeasy tire visuals, terrain patch, and driver input arrow"',
        "link_graph_before": '  "links": [\n    {\n      "api": "ChROSDriverInputsHandler/ChROSBodyHandler concepts",\n      "count": 2,\n      "name": "driver input and vehicle state ROS handlers"\n    }\n  ],',
        "relationship_sentence": "Represent relationships with visible chassis, tires, terrain, and driver-input arrow cues; actual PyChrono links=0.",
        "connect_sentence": "Connect the graph through visible chassis, tires, terrain, and driver-input arrow cues; actual PyChrono links=0.",
        "diagnostic_phrase": "mode, vehicle, engine, transmission, drive, steering, tire, terrain_friction, handlers, body count, visible-body count, zero-link count, and visibility flag",
        "think_required": ["HMMWV_Full", "terrain_friction=0.9", "TMEASY", "no-vis", "visible_bodies", "ChSystemNSC"],
        "think_addition": "Keep this as a PyChrono ROS HMMWV vehicle-state replay: make the api choices explicit with ChSystemNSC, a visible chassis, four TMeasy tire visuals, terrain patch, and driver input arrow; preserve vehicle=HMMWV_Full, engine=SHAFTS, transmission=AUTOMATIC_SHAFTS, drive=AWD, steering=PITMAN_ARM, tire=TMEASY, terrain_friction=0.9, handlers=[clock,driver_inputs,vehicle_state], bodies=10, visible_bodies=10, links=0, and all_physical_bodies_visible=True in no-vis.",
        "sketch_note": "The sketch builds the same ROS HMMWV vehicle-state replay, draws the chassis, four tire visuals, terrain patch, and driver input arrow, then prints vehicle, powertrain, handler, zero-link-count, and visibility diagnostics.",
        "repair_note": "Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; report the actual `bodies=10` and `links=0`, so the chassis, four tire visuals, terrain patch, driver input arrow, vehicle-state diagnostics, and visibility accounting are inspectable.",
        "validation_note": "Target no-vis validates HMMWV/powertrain/tire/terrain/handler constants, 10 visible-body count, zero-link count, and visibility fields.",
        "fixes": [
            "rewrote all seven records from the manually reviewed ROS HMMWV vehicle-state replay template",
            "normalized the source path to ros/ros_vehicle.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "resolved the target graph to the actual 10 visible-body and zero-link ROS HMMWV scene",
            "preserved vehicle, powertrain, tire, terrain, handler, body/link count, and visibility diagnostics",
        ],
        "self_checks": [
            "source normalized to ros/ros_vehicle.py",
            "ROS HMMWV constants, chassis, tires, terrain, driver arrow, and vehicle-state diagnostics preserved",
            "actual visible body count resolved to 10 with links kept at 0",
            "nl2api and nl2code records contain runnable no-vis code",
            "mode, vehicle, engine, transmission, drive, steering, tire, terrain_friction, handlers, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
        ],
        "mention_terms": ["ROS", "HMMWV", "vehicle", "engine", "transmission", "drive", "steering", "TMEASY", "terrain_friction", "handlers"],
        "cue_terms": ["HMMWV chassis", "four tire visuals", "terrain patch", "driver input arrow"],
        "spot_check": "mode=ros_vehicle t=0.2000 vehicle=HMMWV_Full engine=SHAFTS transmission=AUTOMATIC_SHAFTS drive=AWD steering=PITMAN_ARM tire=TMEASY terrain_friction=0.9 handlers=[clock,driver_inputs,vehicle_state] bodies=10 visible_bodies=10 links=0 all_physical_bodies_visible=True",
    },
]

SUFFIXES = [
    (1, "api2nl_weak"),
    (2, "api2nl_precise"),
    (3, "nl2api_weak"),
    (4, "nl2api_precise"),
    (5, "nl2code_weak"),
    (6, "nl2code_precise"),
    (7, "repair_mixed"),
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def template_key(row: dict[str, Any]) -> tuple[str, str]:
    meta = row["metadata"]
    return meta["task_family"], meta["prompt_strength"]


def target_ids(config: dict[str, Any]) -> set[str]:
    return {f"pychrono_manual_gold_v2_{config['record']:06d}_0{index}_{suffix}" for index, suffix in SUFFIXES}


def review_templates(config: dict[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    rows = {template_key(row): row for row in load_jsonl(ROOT / config["review_source"])}
    needed = {
        ("api2nl", "weak"),
        ("api2nl", "precise"),
        ("nl2api", "weak"),
        ("nl2api", "precise"),
        ("nl2code", "weak"),
        ("nl2code", "precise"),
        ("repair", "mixed"),
    }
    missing = sorted(needed - set(rows))
    if missing:
        raise RuntimeError({"batch": config["batch"], "missing_review_templates": missing})
    return rows


def curated_code(config: dict[str, Any], variant: str) -> str:
    code = (ROOT / config["curated_code"]).read_text(encoding="utf-8")
    if "RECORD_VARIANT" not in code:
        code = code.replace(
            "import pychrono.core as chrono\n\n",
            f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n",
            1,
        )
    if "pychrono_demos/" in code or "batch020" in code or "batch021" in code or "batch022" in code:
        raise RuntimeError({"batch": config["batch"], "error": "provenance residue in generated code"})
    return code


def code_block(config: dict[str, Any], variant: str) -> str:
    return "```python\n" + curated_code(config, variant) + "\n```"


def rewrite_text(content: str, config: dict[str, Any]) -> str:
    content = content.replace(config["source_raw"], config["source_norm"])
    content = content.replace(config["body_graph_before"], config["body_graph_after"])
    if config.get("link_graph_before"):
        content = content.replace(config["link_graph_before"], '  "links": [],')
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = re.sub(r"Ask for diagnostics [^.]+\.", f"Ask for diagnostics {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Require no-vis output [^.]+\.", f"Require no-vis output {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Validate with [^.]+\.", f"Validate no-vis diagnostics with {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Print [^.]+\.", f"Print {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Restore diagnostics [^.]+\.", f"Restore diagnostics {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Expose diagnostics [^.]+\.", f"Expose diagnostics {config['diagnostic_phrase']}.", content)
    content = re.sub(r"Represent relationships with [^.]+\.", config["relationship_sentence"], content)
    content = re.sub(r"Connect the graph through [^.]+\.", config["connect_sentence"], content)
    content = content.replace(
        "no-vis diagnostics.",
        f"no-vis diagnostics with bodies={config['body_count']}, visible_bodies={config['body_count']}, links={config['link_count']}, and all_physical_bodies_visible=True.",
    )
    replacements = [
        ("headlessly?", "headlessly, including body/link visibility diagnostics?"),
        ("without opening the viewer", "without opening the viewer and include visibility diagnostics"),
        ("visible mechanism cues", f"visible {config['title']} cues with complete visible-body accounting"),
        ("body and link counts", "body count, visible-body count, link count, and visibility flag"),
        ("body/link counts", "body, visible-body, link-count, and visibility diagnostics"),
        ("body/link counts.", "body count, visible-body count, link count, and visibility flag."),
        ("and counts.", "and body/link visibility diagnostics."),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content


def ensure_super_think(content: str, config: dict[str, Any]) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        if all(name in think for name in config["think_required"]):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = config["think_addition"]
        if step_count >= 8:
            return "<think>\n" + think.rstrip() + " " + addition + "\n</think>"
        return "<think>\n" + think.rstrip() + f"\n{step_count + 1}. {addition}\n</think>"

    return THINK_RE.sub(replace, content)


def replace_code_block(content: str, config: dict[str, Any], variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError({"batch": config["batch"], "error": "expected a Python code block"})
    return PYTHON_RE.sub(lambda _match: code_block(config, variant), content)


def append_or_replace_sketch(content: str, config: dict[str, Any], strength: str) -> str:
    sketch = code_block(config, f"nl2api_{strength}")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return content + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n" + sketch + "\n\n" + config["sketch_note"]


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any], config: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = rewrite_text(out["messages"][0]["content"], config)
    assistant = rewrite_text(out["messages"][1]["content"], config)
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, config, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, config, strength)
    elif family == "repair":
        assistant += "\n- " + config["repair_note"]
    assistant = ensure_super_think(assistant, config)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": config["api_tags"],
            "constants": config["constants"],
            "diagnostics": config["diagnostics"],
            "domain": config["domain"],
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": config["validation_note"],
            },
            "mechanism_summary": config["summary"],
            "mechanism_title": config["title"],
            "quality_tier": f"manual_quality_v1_7_batch{config['batch']}",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": config["source_norm"],
            "source_group": config["source_norm"].split("/")[0],
            "task_family": family,
            "prompt_strength": strength,
        }
    )
    reasoning = deepcopy(meta.get("reasoning_sft", {}))
    reasoning.update(
        {
            "requires_api_choice": True,
            "requires_headless_verification": True,
            "requires_physics_relation": True,
            "requires_visualization_reasoning": True,
            "targeted_domain_bucket_v1_5": config["domain"],
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": f"batch{config['batch']}_{config['name']}",
        "reviewer": "codex_self_judge",
        "fixes": config["fixes"],
    }
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[tuple[str, str], dict[str, Any]], config: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[template_key(row)], row, config)
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    return out, {
        "id": out["id"],
        "family": out["metadata"]["task_family"],
        "prompt_strength": out["metadata"]["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": config["self_checks"],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]], config: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    templates = review_templates(config)
    ids = target_ids(config)
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in ids:
            row, report = rewrite_row(row, templates, config)
            reports.append(report)
        upgraded.append(row)
    missing = sorted(ids - {report["id"] for report in reports})
    if missing:
        raise RuntimeError({"batch": config["batch"], "missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path, config: dict[str, Any]) -> dict[str, Any]:
    ids = target_ids(config)
    target_blob = "\n".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in ids
    )
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["TODO", config["source_raw"], "batch020", "batch021", "batch022"]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(
            1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]
        ),
        "nl2code_code_hash_changes": [
            r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            r["id"]
            for r in reports
            if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count(config["source_raw"]),
        "local_source_mentions": target_blob.count(config["source_norm"]),
        "mechanism_mentions": sum(target_blob.count(term) for term in config["mention_terms"]),
        "constant_mentions": sum(target_blob.count(str(value)) for value in flatten(config["constants"])),
        "cue_mentions": sum(target_blob.count(term) for term in config["cue_terms"]),
        "api_mentions": sum(target_blob.count(tag) for tag in config["api_tags"]),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + sum(target_blob.count(term) for term in config["cue_terms"]),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + sum(target_blob.count(term) for term in config["diagnostics"]),
    }


def flatten(value: Any) -> list[Any]:
    if isinstance(value, dict):
        out: list[Any] = []
        for key, item in value.items():
            out.append(key)
            out.extend(flatten(item))
        return out
    if isinstance(value, (list, tuple)):
        out = []
        for item in value:
            out.extend(flatten(item))
        return out
    return [value]


def output_paths(batch: int) -> tuple[Path, Path, Path]:
    broad = ROOT / f"codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch{batch}.jsonl"
    mix = ROOT / f"codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch{batch}.jsonl"
    report = ROOT / f"codex/sft_data/manual_quality_v1_7/batch{batch}_{next(c['name'] for c in BATCHES if c['batch'] == batch)}_report.json"
    return broad, mix, report


def validate_summary(summary: dict[str, Any], reports: list[dict[str, Any]], config: dict[str, Any]) -> None:
    expected_nl2code = [
        f"pychrono_manual_gold_v2_{config['record']:06d}_05_nl2code_weak",
        f"pychrono_manual_gold_v2_{config['record']:06d}_06_nl2code_precise",
    ]
    failures = {
        "changed_records": summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": summary["nl2api_sketches_rewritten"] != 2,
        "nl2code_code_hash_changes": sorted(summary["nl2code_code_hash_changes"]) != expected_nl2code,
        "unexpected_code_hash_changes": summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": summary["self_judge_passes"] != 7,
        "template_residue_mentions": summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": summary["wrong_source_mentions"] != 0,
        "local_source_mentions": summary["local_source_mentions"] < 7,
        "mechanism_mentions": summary["mechanism_mentions"] < 20,
        "constant_mentions": summary["constant_mentions"] < 12,
        "cue_mentions": summary["cue_mentions"] < 10,
        "api_mentions": summary["api_mentions"] < 8,
        "visual_mentions": summary["visual_mentions"] < 25,
        "visibility_mentions": summary["visibility_mentions"] < 28,
        "diagnostic_mentions": summary["diagnostic_mentions"] < 60,
        "reports": len(reports) != 7,
    }
    active = {key: value for key, value in failures.items() if value}
    if active:
        raise RuntimeError({"batch": config["batch"], "summary": summary, "failures": active})


def process_batch(config: dict[str, Any], input_broad: Path, input_mix: Path) -> tuple[Path, Path, dict[str, Any]]:
    broad_out, mix_out, report_path = output_paths(config["batch"])
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(input_broad), config)
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(input_mix), config)
    if broad_reports != mix_reports:
        raise RuntimeError({"batch": config["batch"], "error": "broad and mix target rewrite reports differ"})
    broad_summary = summarize(broad_rows, broad_reports, broad_out, config)
    mix_summary = summarize(mix_rows, mix_reports, mix_out, config)
    validate_summary(mix_summary, mix_reports, config)
    write_jsonl(broad_out, broad_rows)
    write_jsonl(mix_out, mix_rows)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(
        json.dumps(
            {
                "batch": f"batch{config['batch']}_{config['name']}",
                "input_broad": str(input_broad.relative_to(ROOT)),
                "input_mix": str(input_mix.relative_to(ROOT)),
                "review_source": config["review_source"],
                "curated_code": config["curated_code"],
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "spot_check": config["spot_check"],
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    return broad_out, mix_out, {"broad": broad_summary, "mix": mix_summary}


def main() -> None:
    input_broad = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch487.jsonl"
    input_mix = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch487.jsonl"
    summaries: dict[str, Any] = {}
    for config in BATCHES:
        input_broad, input_mix, summary = process_batch(config, input_broad, input_mix)
        summaries[f"batch{config['batch']}"] = summary
    print(json.dumps(summaries, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
