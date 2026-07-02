from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import gc
import importlib.util
import sys
import time
from pathlib import Path

from PIL import Image

import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


REPO_ROOT = Path(__file__).resolve().parents[3]
PORT_DIR = REPO_ROOT / "codex/exudyn_ports/ports"

PORTS = {
    "pytest_example": {
        "file": "pytest_example.py",
        "camera": ((4.2, -2.35, 5.8), (4.0, -0.42, 0.0)),
        "duration": 0.7,
    },
    "ball_bearing_model": {
        "file": "ball_bearing_model.py",
        "camera": ((0.13, -0.18, 0.13), (0.0, 0.0, 0.0)),
        "duration": 0.8,
    },
    "ball_bearing_test": {
        "file": "ball_bearing_test.py",
        "camera": ((0.13, -0.18, 0.13), (0.0, 0.0, 0.0)),
        "duration": 0.45,
    },
    "ancf_cable_2d_user_function": {
        "file": "ancf_cable_2d_user_function.py",
        "camera": ((1.05, -2.35, 0.72), (1.00, -0.36, 0.0)),
        "duration": 0.45,
    },
    "ale_ancf_pipe": {
        "file": "ale_ancf_pipe.py",
        "camera": ((0.50, -1.55, 0.72), (0.50, -0.02, 0.0)),
        "duration": 0.80,
    },
    "ancf_ale_test": {
        "file": "ancf_ale_test.py",
        "camera": ((0.45, -1.65, 0.85), (0.45, 0.00, 0.0)),
        "duration": 1.20,
    },
    "finite_segment_method": {
        "file": "finite_segment_method.py",
        "camera": ((1.25, -3.20, 1.35), (1.10, -0.18, 0.0)),
        "duration": 0.80,
    },
    "fixed_fixed_ancf_ale_discrete_masses": {
        "file": "fixed_fixed_ancf_ale_discrete_masses.py",
        "camera": ((1.05, -1.75, 0.82), (0.56, -0.02, 0.0)),
        "duration": 1.20,
    },
    "fixed_fixed_ancf_ale_discrete_masses_postprocessing": {
        "file": "fixed_fixed_ancf_ale_discrete_masses_postprocessing.py",
        "camera": ((1.50, -2.05, 1.00), (0.92, 0.05, 0.06)),
        "duration": 1.20,
    },
    "all_tests_convergence_parameter_variation": {
        "file": "all_tests_convergence_parameter_variation.py",
        "camera": ((1.52, -1.95, 1.00), (0.95, -0.01, 0.06)),
        "duration": 0.80,
    },
    "all_tests_moving_mass_factor": {
        "file": "all_tests_moving_mass_factor.py",
        "camera": ((1.55, -1.96, 1.02), (0.98, -0.02, 0.06)),
        "duration": 0.80,
    },
    "ancf_belt_drive": {
        "file": "ancf_belt_drive.py",
        "camera": ((1.0, -3.65, 2.00), (1.0, 0.0, 0.0)),
        "duration": 1.20,
    },
    "ancf_belt_drive_test": {
        "file": "ancf_belt_drive_test.py",
        "camera": ((1.0, -3.65, 2.00), (1.0, 0.0, 0.0)),
        "duration": 1.20,
    },
    "belt_drive_ale": {
        "file": "belt_drive_ale.py",
        "camera": ((0.16, -0.82, 0.50), (0.16, 0.0, 0.0)),
        "duration": 1.20,
    },
    "ancf_contact_circle": {
        "file": "ancf_contact_circle.py",
        "camera": ((1.00, -2.65, 1.05), (1.00, -0.28, 0.0)),
        "duration": 0.02,
    },
    "ancf_contact_circle_2": {
        "file": "ancf_contact_circle_2.py",
        "camera": ((1.00, -2.70, 1.05), (1.00, -0.34, 0.0)),
        "duration": 0.02,
    },
    "ancf_contact_circle_test": {
        "file": "ancf_contact_circle_test.py",
        "camera": ((1.00, -2.65, 1.05), (1.00, -0.28, 0.0)),
        "duration": 0.02,
    },
    "ancf_contact_friction_test": {
        "file": "ancf_contact_friction_test.py",
        "camera": ((1.0, -2.25, 1.15), (1.0, -0.32, 0.0)),
        "duration": 0.02,
    },
    "ancf_general_contact_circle": {
        "file": "ancf_general_contact_circle.py",
        "camera": ((1.0, -3.45, 1.85), (1.0, 0.0, 0.0)),
        "duration": 0.45,
    },
    "ancf_cantilever_test": {
        "file": "ancf_cantilever_test.py",
        "camera": ((1.20, -4.30, 1.15), (1.00, -0.72, 0.0)),
        "duration": 0.02,
    },
    "ancf_cantilever_test_dyn": {
        "file": "ancf_cantilever_test_dyn.py",
        "camera": ((1.05, -2.35, 0.76), (1.05, 0.0, 0.0)),
        "duration": 0.11875,
    },
    "ancf_test_halfcircle": {
        "file": "ancf_test_halfcircle.py",
        "camera": ((0.10, -4.20, 1.75), (0.10, 0.55, 0.0)),
        "duration": 0.02,
    },
    "ancf_tests_2": {
        "file": "ancf_tests_2.py",
        "camera": ((0.12, -1.65, 0.95), (0.12, 0.34, 0.0)),
        "duration": 2.0,
    },
    "ancf_rotating_cable_2d": {
        "file": "ancf_rotating_cable_2d.py",
        "camera": ((-0.70, -3.05, 1.35), (-0.82, 0.0, 0.02)),
        "duration": 0.35,
    },
    "ancf_moving_rigidbody": {
        "file": "ancf_moving_rigidbody.py",
        "camera": ((1.05, -2.05, 0.95), (1.05, -0.18, 0.0)),
        "duration": 1.35,
    },
    "ancf_moving_rigidbody_test": {
        "file": "ancf_moving_rigidbody_test.py",
        "camera": ((5.0, -7.2, 4.3), (5.0, -0.72, 0.0)),
        "duration": 0.10,
    },
    "ancf_sliding_joint_2d": {
        "file": "ancf_sliding_joint_2d.py",
        "camera": ((1.05, -2.15, 0.95), (1.05, -0.22, 0.0)),
        "duration": 0.35,
    },
    "ancf_sliding_joint_2d_rigid": {
        "file": "ancf_sliding_joint_2d_rigid.py",
        "camera": ((0.85, -2.20, 0.95), (0.85, -0.24, 0.0)),
        "duration": 0.55,
    },
    "ancf_sliding_and_ale_joint_test": {
        "file": "ancf_sliding_and_ale_joint_test.py",
        "camera": ((31.0, -1.35, 55.0), (31.0, -1.35, 0.0)),
        "duration": 0.80,
    },
    "acnf_sliding_and_ale_joint_test": {
        "file": "acnf_sliding_and_ale_joint_test.py",
        "camera": ((31.0, -1.35, 55.0), (31.0, -1.35, 0.0)),
        "duration": 0.80,
    },
    "ancf_switching_sliding_joint_2d": {
        "file": "ancf_switching_sliding_joint_2d.py",
        "camera": ((1.0, -2.35, 1.08), (1.0, -0.23, 0.0)),
        "duration": 0.90,
    },
    "ancf_output_test": {
        "file": "ancf_output_test.py",
        "camera": ((0.45, -2.05, 1.15), (0.35, -0.42, 0.0)),
        "duration": 0.50,
    },
    "ancf_cable_cantilevered": {
        "file": "ancf_cable_cantilevered.py",
        "camera": ((0.0, -6.00, 2.80), (0.0, -0.85, 0.45)),
        "duration": 0.02,
    },
    "ancf_beam_3d_eig_test": {
        "file": "ancf_beam_3d_eig_test.py",
        "camera": ((1.05, -2.90, 1.55), (1.00, 0.0, 0.05)),
        "duration": 0.30,
    },
    "ancf_beam_3d_test": {
        "file": "ancf_beam_3d_test.py",
        "camera": ((1.05, -3.40, 1.75), (1.00, 0.35, 0.05)),
        "duration": 1.0,
    },
    "ancf_beam_eig_test": {
        "file": "ancf_beam_eig_test.py",
        "camera": ((1.05, -2.90, 1.55), (1.00, 0.0, 0.05)),
        "duration": 0.30,
    },
    "ancf_beam_test": {
        "file": "ancf_beam_test.py",
        "camera": ((1.05, -4.00, 2.10), (0.95, 0.00, 0.0)),
        "duration": 1.0,
    },
    "flexible_pendulum_ancf": {
        "file": "flexible_pendulum_ancf.py",
        "camera": ((0.45, -2.60, 1.05), (0.45, -0.45, 0.0)),
        "duration": 0.35,
    },
    "beam_tutorial": {
        "file": "beam_tutorial.py",
        "camera": ((0.95, -3.05, 1.10), (0.75, -0.36, 0.03)),
        "duration": 0.62,
    },
    "pendulum_geom_exact_beam_2d": {
        "file": "pendulum_geom_exact_beam_2d.py",
        "camera": ((0.15, -1.35, 0.92), (0.15, -0.20, 0.0)),
        "duration": 4.80,
    },
    "pendulum_geom_exact_beam_2d_simple": {
        "file": "pendulum_geom_exact_beam_2d_simple.py",
        "camera": ((0.18, -1.25, 0.82), (0.18, -0.16, 0.0)),
        "duration": 0.95,
    },
    "l_shape_geom_exact_beam_2d": {
        "file": "l_shape_geom_exact_beam_2d.py",
        "camera": ((0.80, -3.10, 1.42), (0.80, -0.68, 0.0)),
        "duration": 1.0,
    },
    "geometrically_exact_beam_2d_test": {
        "file": "geometrically_exact_beam_2d_test.py",
        "camera": ((1.10, -3.15, 1.42), (1.05, -0.18, 0.0)),
        "duration": 1.0,
    },
    "geometrically_exact_beam_test": {
        "file": "geometrically_exact_beam_test.py",
        "camera": ((1.05, -4.00, 2.10), (0.95, 0.00, 0.0)),
        "duration": 1.0,
    },
    "geometrically_exact_beam_3d_test": {
        "file": "geometrically_exact_beam_3d_test.py",
        "camera": ((0.55, -2.15, 0.95), (0.50, 0.0, 0.08)),
        "duration": 1.0,
    },
    "grid_geom_exact_beam_2d": {
        "file": "grid_geom_exact_beam_2d.py",
        "camera": ((3.75, -7.60, 3.40), (3.75, 0.58, 0.0)),
        "duration": 0.10,
    },
    "manual_explicit_integrator": {
        "file": "manual_explicit_integrator.py",
        "camera": ((1.05, -2.20, 0.72), (1.00, -0.13, 0.0)),
        "duration": 0.05,
    },
    "basic_tutorial_2024": {
        "file": "basic_tutorial_2024.py",
        "camera": ((1.2, 0.9, 4.5), (1.0, -0.8, 0.0)),
        "duration": 0.8,
    },
    "bicycle_iftomm_benchmark": {
        "file": "bicycle_iftomm_benchmark.py",
        "camera": ((3.2, 5.0, 2.2), (1.0, 0.0, 0.55)),
        "duration": 0.35,
    },
    "bicycle_iftomm_marker_based_joints": {
        "file": "bicycle_iftomm_marker_based_joints.py",
        "camera": ((3.2, 5.0, 2.2), (1.0, 0.0, 0.55)),
        "duration": 0.35,
    },
    "belt_drive_reeving_system": {
        "file": "belt_drive_reeving_system.py",
        "camera": ((0.16, -0.70, 0.42), (0.16, 0.0, 0.0)),
        "duration": 0.8,
    },
    "reeving_system_open": {
        "file": "reeving_system_open.py",
        "camera": ((0.55, -6.1, 3.2), (0.5, -1.5, 0.0)),
        "duration": 0.8,
    },
    "belt_drives_comparison": {
        "file": "belt_drives_comparison.py",
        "camera": ((2.25, -2.9, 1.25), (2.25, 0.0, 0.04)),
        "duration": 0.8,
    },
    "chain_drive_example": {
        "file": "chain_drive_example.py",
        "camera": ((0.0, -0.42, 0.42), (0.0, -0.105, 0.0)),
        "duration": 0.8,
    },
    "car_rolling_disc_test": {
        "file": "car_rolling_disc_test.py",
        "camera": ((4.6, -5.8, 5.6), (0.0, 0.0, 0.35)),
        "duration": 0.5,
    },
    "mecanum_wheel_rolling_disc_test": {
        "file": "mecanum_wheel_rolling_disc_test.py",
        "camera": ((5.2, -6.0, 5.4), (0.2, 0.0, 0.35)),
        "duration": 0.5,
    },
    "mobile_mecanum_wheel_robot_with_lidar": {
        "file": "mobile_mecanum_wheel_robot_with_lidar.py",
        "camera": ((4.6, -8.3, 5.8), (0.4, -1.7, 0.55)),
        "duration": 0.38,
    },
    "reinforcement_learning_robot": {
        "file": "reinforcement_learning_robot.py",
        "camera": ((2.8, -4.1, 2.8), (0.0, 0.0, 0.12)),
        "duration": 1.0,
    },
    "test_gym_cartpole": {
        "file": "test_gym_cartpole.py",
        "camera": ((2.0, -3.2, 1.65), (0.0, 0.0, 0.55)),
        "duration": 1.0,
    },
    "test_gym_cartpole_env": {
        "file": "test_gym_cartpole_env.py",
        "camera": ((2.0, -3.2, 1.65), (0.0, 0.0, 0.55)),
        "duration": 1.0,
    },
    "test_gym_cartpole_env_slow": {
        "file": "test_gym_cartpole_env_slow.py",
        "camera": ((2.0, -3.2, 1.65), (0.0, 0.0, 0.55)),
        "duration": 1.0,
    },
    "test_gym_double_pendulum": {
        "file": "test_gym_double_pendulum.py",
        "camera": ((2.25, -3.4, 2.25), (0.0, 0.0, 0.95)),
        "duration": 1.0,
    },
    "test_gym_double_pendulum_env": {
        "file": "test_gym_double_pendulum_env.py",
        "camera": ((2.25, -3.4, 2.25), (0.0, 0.0, 0.95)),
        "duration": 1.0,
    },
    "openai_gym_interface_test": {
        "file": "openai_gym_interface_test.py",
        "camera": ((2.25, -3.4, 2.25), (0.0, 0.0, 0.95)),
        "duration": 1.0,
    },
    "openai_gym_triple_pendulum": {
        "file": "openai_gym_triple_pendulum.py",
        "camera": ((3.0, -4.2, 3.0), (0.0, 0.0, 1.35)),
        "duration": 1.0,
    },
    "openai_gym_nlink_continuous": {
        "file": "openai_gym_nlink_continuous.py",
        "camera": ((2.65, -3.8, 2.35), (0.0, 0.0, 1.0)),
        "duration": 1.0,
    },
    "openai_gym_nlink_advanced": {
        "file": "openai_gym_nlink_advanced.py",
        "camera": ((3.0, -4.4, 3.0), (0.0, 0.0, 1.35)),
        "duration": 1.0,
    },
    "tcpip_client_test": {
        "file": "tcpip_client_test.py",
        "camera": ((2.2, -3.2, 1.8), (0.0, 0.0, 0.35)),
        "duration": 1.5,
    },
    "tcpip_server_test": {
        "file": "tcpip_server_test.py",
        "camera": ((2.2, -3.2, 1.8), (0.0, 0.0, 0.35)),
        "duration": 1.5,
    },
    "tcpip_exudyn_matlab": {
        "file": "tcpip_exudyn_matlab.py",
        "camera": ((2.2, -3.1, 1.9), (0.75, 0.0, 0.35)),
        "duration": 1.0,
    },
    "ros_example_mass_point": {
        "file": "ros_example_mass_point.py",
        "camera": ((1.35, -2.0, 1.15), (0.0, 0.0, 0.12)),
        "duration": 1.0,
    },
    "ros_mass_point": {
        "file": "ros_mass_point.py",
        "camera": ((1.35, -2.0, 1.15), (0.0, 0.0, 0.12)),
        "duration": 1.0,
    },
    "ros_example_turtle": {
        "file": "ros_example_turtle.py",
        "camera": ((2.6, -3.4, 2.1), (0.60, 0.80, 0.10)),
        "duration": 1.0,
    },
    "ros_turtle": {
        "file": "ros_turtle.py",
        "camera": ((2.6, -3.4, 2.1), (0.60, 0.80, 0.10)),
        "duration": 1.0,
    },
    "ros_mobile_manipulator": {
        "file": "ros_mobile_manipulator.py",
        "camera": ((3.1, -4.7, 2.8), (1.25, 0.10, 0.55)),
        "duration": 1.2,
    },
    "interactive_tutorial": {
        "file": "interactive_tutorial.py",
        "camera": ((1.5, -2.0, 1.15), (0.45, 0.0, 0.0)),
        "duration": 0.8,
    },
    "simulate_interactively": {
        "file": "simulate_interactively.py",
        "camera": ((1.05, -1.65, 1.05), (0.48, 0.0, 0.0)),
        "duration": 1.0,
    },
    "mass_spring_friction_interactive": {
        "file": "mass_spring_friction_interactive.py",
        "camera": ((1.15, -1.75, 1.10), (0.45, 0.0, 0.0)),
        "duration": 1.0,
    },
    "n_mass_oscillator_interactive": {
        "file": "n_mass_oscillator_interactive.py",
        "camera": ((1.35, -2.35, 1.35), (1.25, 0.0, 0.0)),
        "duration": 1.0,
    },
    "serial_robot_interactive_limits": {
        "file": "serial_robot_interactive_limits.py",
        "camera": ((1.8, -3.0, 1.7), (-0.20, 0.0, 0.10)),
        "duration": 1.0,
    },
    "dispy_parameter_variation_example": {
        "file": "dispy_parameter_variation_example.py",
        "camera": ((1.8, -2.6, 1.55), (0.45, 0.0, 0.12)),
        "duration": 1.0,
    },
    "mpi4py_example": {
        "file": "mpi4py_example.py",
        "camera": ((1.9, -2.7, 1.55), (0.60, 0.0, 0.10)),
        "duration": 1.0,
    },
    "multiprocessing_test": {
        "file": "multiprocessing_test.py",
        "camera": ((1.8, -2.5, 1.45), (0.50, 0.0, 0.08)),
        "duration": 1.0,
    },
    "mouse_interaction_example": {
        "file": "mouse_interaction_example.py",
        "camera": ((3.2, -3.2, 1.9), (1.8, 0.0, -0.10)),
        "duration": 1.0,
    },
    "openvr_engine": {
        "file": "openvr_engine.py",
        "camera": ((0.30, -0.55, 0.35), (0.0, 0.0, -0.02)),
        "duration": 1.0,
    },
    "chatgpt_update": {
        "file": "chatgpt_update.py",
        "camera": ((4.6, -6.7, 4.3), (3.8, 0.3, 0.0)),
        "duration": 0.45,
    },
    "chatgpt_update2": {
        "file": "chatgpt_update2.py",
        "camera": ((1.8, -5.4, 4.2), (1.3, -1.5, 0.0)),
        "duration": 0.45,
    },
    "bungee_jump": {
        "file": "bungee_jump.py",
        "camera": ((9.0, 4.0, 28.0), (-1.0, -8.0, 0.0)),
        "duration": 1.8,
    },
    "bricard_mechanism": {
        "file": "bricard_mechanism.py",
        "camera": ((2.2, -4.0, 2.2), (0.45, -0.55, 0.55)),
        "duration": 0.35,
    },
    "convex_contact_test": {
        "file": "convex_contact_test.py",
        "camera": ((0.24, -0.36, 0.24), (0.0, 0.0, 0.018)),
        "duration": 0.08,
    },
    "create_functions_test": {
        "file": "create_functions_test.py",
        "camera": ((6.8, -7.0, 4.6), (2.2, 0.25, -0.35)),
        "duration": 0.35,
    },
    "complex_eigenvalues_test": {
        "file": "complex_eigenvalues_test.py",
        "camera": ((0.20, -0.95, 0.55), (0.0, 0.0, 0.0)),
        "duration": 0.20,
    },
    "create_kinematic_tree_test": {
        "file": "create_kinematic_tree_test.py",
        "camera": ((0.2, -5.0, 3.1), (0.0, 0.0, 0.55)),
        "duration": 1.0,
    },
    "connector_gravity_system": {
        "file": "connector_gravity_system.py",
        "camera": ((0.4, 1.8, 1.4), (0.25, 0.25, 0.0)),
        "duration": 0.7,
    },
    "double_pendulum_2d": {
        "file": "double_pendulum_2d.py",
        "camera": ((0.8, 1.0, 3.0), (0.45, -0.35, 0.0)),
        "duration": 0.35,
    },
    "double_pendulum_2d_control": {
        "file": "double_pendulum_2d_control.py",
        "camera": ((0.7, 0.8, 3.3), (0.45, -0.75, 0.0)),
        "duration": 1.0,
    },
    "distance_constraint_pendulum": {
        "file": "distance_constraint_pendulum.py",
        "camera": ((0.35, 0.35, 2.2), (0.35, -0.25, 0.0)),
        "duration": 0.35,
    },
    "drive_train_test": {
        "file": "drive_train_test.py",
        "camera": ((0.78, -1.25, 0.72), (0.18, 0.0, 0.02)),
        "duration": 0.30,
    },
    "right_angle_frame": {
        "file": "right_angle_frame.py",
        "camera": ((0.22, -0.50, 0.23), (0.12, -0.13, 0.035)),
        "duration": 1.0,
    },
    "explicit_lie_group_integrator_python_test": {
        "file": "explicit_lie_group_integrator_python_test.py",
        "camera": ((1.45, 1.75, 1.25), (0.0, 0.45, 0.0)),
        "duration": 0.012,
    },
    "explicit_lie_group_integrator_test": {
        "file": "explicit_lie_group_integrator_test.py",
        "camera": ((0.0, -6.0, 2.2), (0.0, 0.18, -0.35)),
        "duration": 0.8,
    },
    "explicit_lie_group_mbs_test": {
        "file": "explicit_lie_group_mbs_test.py",
        "camera": ((1.55, -3.40, 1.80), (0.0, 0.02, -0.35)),
        "duration": 1.0,
    },
    "four_bar_mechanism_3d": {
        "file": "four_bar_mechanism_3d.py",
        "camera": ((0.5, 0.65, 3.0), (0.5, 0.45, 0.0)),
        "duration": 0.35,
    },
    "four_bar_kinematic_tree_gravity": {
        "file": "four_bar_kinematic_tree_gravity.py",
        "camera": ((0.50, -2.35, 2.10), (0.50, 0.0, 0.0)),
        "duration": 2.0,
    },
    "four_bar_kinematic_tree_joint_control": {
        "file": "four_bar_kinematic_tree_joint_control.py",
        "camera": ((0.50, -2.35, 2.10), (0.50, 0.0, 0.0)),
        "duration": 2.0,
    },
    "four_bar_kinematic_tree_load_dep": {
        "file": "four_bar_kinematic_tree_load_dep.py",
        "camera": ((0.50, -2.35, 2.10), (0.50, 0.0, 0.0)),
        "duration": 1.0,
    },
    "four_bar_kinematic_tree_robot": {
        "file": "four_bar_kinematic_tree_robot.py",
        "camera": ((0.50, -2.35, 2.10), (0.50, 0.0, 0.0)),
        "duration": 2.0,
    },
    "four_bar_kinematic_tree_uf": {
        "file": "four_bar_kinematic_tree_uf.py",
        "camera": ((-0.55, -2.45, 2.25), (-0.55, 0.0, 0.0)),
        "duration": 1.0,
    },
    "four_bar_iftomm": {
        "file": "four_bar_iftomm.py",
        "camera": ((1.0, 1.0, 5.2), (1.0, 0.55, 0.0)),
        "duration": 0.35,
    },
    "four_bar_point_mechanism": {
        "file": "four_bar_point_mechanism.py",
        "camera": ((2.0, 2.0, 11.0), (2.0, 1.4, 0.0)),
        "duration": 0.45,
    },
    "graphics_data_example": {
        "file": "graphics_data_example.py",
        "camera": ((4.4, -5.4, 3.2), (-0.5, -0.5, -0.6)),
        "duration": 0.4,
    },
    "involute_gear_graphics": {
        "file": "involute_gear_graphics.py",
        "camera": ((0.24, -0.42, 0.36), (0.02, 0.17, 0.0)),
        "duration": 0.5,
    },
    "inverse_kinematics_numerical_example": {
        "file": "inverse_kinematics_numerical_example.py",
        "camera": ((1.2, -1.45, 0.95), (0.05, -0.05, 0.20)),
        "duration": 0.1,
    },
    "general_contact_cylinder": {
        "file": "general_contact_cylinder.py",
        "camera": ((2.2, -1.2, 0.9), (1.0, 0.0, 0.20)),
        "duration": 0.45,
    },
    "general_contact_cylinder_trigs": {
        "file": "general_contact_cylinder_trigs.py",
        "camera": ((1.5, -0.9, 0.75), (0.75, 0.0, 0.12)),
        "duration": 0.45,
    },
    "general_contact_implicit_1": {
        "file": "general_contact_implicit_1.py",
        "camera": ((0.55, -0.75, 0.65), (0.0, 0.0, 0.20)),
        "duration": 0.45,
    },
    "general_contact_implicit_2": {
        "file": "general_contact_implicit_2.py",
        "camera": ((0.45, -0.70, 0.48), (0.0, 0.0, 0.08)),
        "duration": 0.35,
    },
    "general_contact_friction_tests": {
        "file": "general_contact_friction_tests.py",
        "camera": ((0.25, -0.35, 3.00), (-0.20, 0.05, 0.0)),
        "duration": 0.25,
    },
    "gyro_stability": {
        "file": "gyro_stability.py",
        "camera": ((0.32, 0.42, 1.15), (0.30, 0.02, 0.0)),
        "duration": 0.8,
    },
    "kinematic_tree_pendulum": {
        "file": "kinematic_tree_pendulum.py",
        "camera": ((0.28, -1.25, 1.15), (0.12, 0.0, 0.0)),
        "duration": 1.2,
    },
    "kinematic_tree_and_mbs": {
        "file": "kinematic_tree_and_mbs.py",
        "camera": ((6.0, -11.5, 6.3), (5.6, 0.2, 1.9)),
        "duration": 0.8,
    },
    "kinematic_tree_and_mbs_test": {
        "file": "kinematic_tree_and_mbs_test.py",
        "camera": ((0.8, -5.2, 3.0), (0.8, 0.85, 0.0)),
        "duration": 0.5,
    },
    "kinematic_tree_constraint_test": {
        "file": "kinematic_tree_constraint_test.py",
        "camera": ((1.05, -2.35, 1.35), (1.05, 0.0, 0.0)),
        "duration": 0.45,
    },
    "kinematic_tree_test": {
        "file": "kinematic_tree_test.py",
        "camera": ((4.6, -8.0, 6.0), (2.8, 0.0, 1.8)),
        "duration": 0.8,
    },
    "mini_cartesian_spring_damper": {
        "file": "mini_cartesian_spring_damper.py",
        "camera": ((1.0, 1.25, 1.45), (1.0, 0.92, 0.0)),
        "duration": 0.25,
    },
    "mini_coordinate_constraint": {
        "file": "mini_coordinate_constraint.py",
        "camera": ((0.08, 0.25, 0.55), (0.04, 0.0, 0.0)),
        "duration": 0.5,
    },
    "mini_coordinate_spring_damper": {
        "file": "mini_coordinate_spring_damper.py",
        "camera": ((0.10, 0.28, 0.62), (0.05, 0.0, 0.0)),
        "duration": 0.4,
    },
    "mini_distance_constraint": {
        "file": "mini_distance_constraint.py",
        "camera": ((0.45, 0.35, 2.45), (0.45, -0.25, 0.0)),
        "duration": 0.35,
    },
    "mini_gravity_orbit": {
        "file": "mini_gravity_orbit.py",
        "camera": ((0.4, 1.8, 1.4), (0.25, 0.25, 0.0)),
        "duration": 0.5,
    },
    "mini_linear_spring_damper": {
        "file": "mini_linear_spring_damper.py",
        "camera": ((0.08, 0.25, 0.58), (0.04, 0.0, 0.0)),
        "duration": 0.4,
    },
    "mini_ancf_thin_plate": {
        "file": "mini_ancf_thin_plate.py",
        "camera": ((0.70, -1.45, 0.95), (0.0, 0.0, 0.04)),
        "duration": 0.02,
    },
    "mini_examples_file_list": {
        "file": "mini_examples_file_list.py",
        "camera": ((0.0, -1.80, 1.30), (0.0, 0.0, 0.0)),
        "duration": 0.02,
    },
    "mini_object_ancf_cable": {
        "file": "mini_object_ancf_cable.py",
        "camera": ((1.00, -2.65, 0.95), (1.00, -0.62, 0.0)),
        "duration": 0.02,
    },
    "mini_object_ancf_cable_2d": {
        "file": "mini_object_ancf_cable_2d.py",
        "camera": ((1.00, -2.65, 0.95), (1.00, -0.62, 0.0)),
        "duration": 0.02,
    },
    "mini_object_kinematic_tree": {
        "file": "mini_object_kinematic_tree.py",
        "camera": ((0.55, -1.65, 1.15), (0.55, -0.25, 0.0)),
        "duration": 0.8,
    },
    "marker_super_element_position": {
        "file": "marker_super_element_position.py",
        "camera": ((0.12, -3.05, 1.18), (0.12, 0.0, 0.0)),
        "duration": 0.65,
    },
    "object_generic_ode1": {
        "file": "object_generic_ode1.py",
        "camera": ((0.15, -3.15, 1.25), (0.0, -0.16, 0.0)),
        "duration": 0.65,
    },
    "object_generic_ode2": {
        "file": "object_generic_ode2.py",
        "camera": ((0.10, -3.1, 1.20), (0.08, 0.0, 0.0)),
        "duration": 0.65,
    },
    "object_generic_ode2_test": {
        "file": "object_generic_ode2_test.py",
        "camera": ((0.85, -1.45, 0.85), (0.0, 0.0, 0.25)),
        "duration": 0.05,
    },
    "generic_ode2_test": {
        "file": "generic_ode2_test.py",
        "camera": ((0.70, -2.30, 1.40), (0.65, 0.02, 0.0)),
        "duration": 0.45,
    },
    "mini_load_mass_proportional": {
        "file": "mini_load_mass_proportional.py",
        "camera": ((1.0, 1.2, 3.0), (1.0, 0.0, -1.7)),
        "duration": 0.6,
    },
    "mini_mass_1d": {
        "file": "mini_mass_1d.py",
        "camera": ((1.7, 0.3, 1.4), (1.7, 0.0, 0.0)),
        "duration": 0.5,
    },
    "mini_mass_point": {
        "file": "mini_mass_point.py",
        "camera": ((1.7, 1.35, 1.4), (1.7, 1.0, 0.0)),
        "duration": 0.5,
    },
    "mini_mass_point_2d": {
        "file": "mini_mass_point_2d.py",
        "camera": ((1.7, 1.35, 1.4), (1.7, 1.0, 0.0)),
        "duration": 0.5,
    },
    "mini_rigid_body_spring_damper": {
        "file": "mini_rigid_body_spring_damper.py",
        "camera": ((0.45, 2.2, 4.2), (0.1, 1.2, 0.0)),
        "duration": 0.006,
    },
    "mini_rigid_body_2d": {
        "file": "mini_rigid_body_2d.py",
        "camera": ((1.8, 1.35, 1.55), (1.75, 1.0, 0.0)),
        "duration": 0.5,
    },
    "mini_revolute_z": {
        "file": "mini_revolute_z.py",
        "camera": ((0.6, 0.55, 1.75), (0.25, 0.0, 0.0)),
        "duration": 0.35,
    },
    "mini_rotational_mass_1d": {
        "file": "mini_rotational_mass_1d.py",
        "camera": ((0.35, 0.45, 1.25), (0.0, 0.0, 0.0)),
        "duration": 0.5,
    },
    "mini_spring_damper": {
        "file": "mini_spring_damper.py",
        "camera": ((0.55, 0.45, 1.8), (0.55, 0.0, 0.0)),
        "duration": 0.35,
    },
    "mini_torsional_spring_damper": {
        "file": "mini_torsional_spring_damper.py",
        "camera": ((0.6, 0.6, 1.7), (0.25, 0.0, 0.0)),
        "duration": 0.35,
    },
    "multi_mbs_test": {
        "file": "multi_mbs_test.py",
        "camera": ((1.15, -0.95, 4.4), (0.85, -0.95, 0.0)),
        "duration": 0.35,
    },
    "particle_clusters": {
        "file": "particle_clusters.py",
        "camera": ((4.2, 2.2, 4.8), (2.4, 0.5, 0.0)),
        "duration": 0.6,
    },
    "parameter_variation_example": {
        "file": "parameter_variation_example.py",
        "camera": ((1.15, 1.55, 1.95), (0.65, 0.45, 0.02)),
        "duration": 0.35,
    },
    "parts_ates_moving": {
        "file": "parts_ates_moving.py",
        "camera": ((0.46, -1.05, 0.68), (0.46, 0.23, 0.02)),
        "duration": 0.05,
    },
    "minimize_example": {
        "file": "minimize_example.py",
        "camera": ((1.15, 1.55, 1.95), (0.65, 0.45, 0.02)),
        "duration": 0.35,
    },
    "genetic_optimization_example": {
        "file": "genetic_optimization_example.py",
        "camera": ((1.20, 1.55, 1.95), (0.68, 0.46, 0.02)),
        "duration": 0.35,
    },
    "genetic_optimization_test": {
        "file": "genetic_optimization_test.py",
        "camera": ((1.20, 1.55, 1.95), (0.68, 0.46, 0.02)),
        "duration": 0.35,
    },
    "genetic_optimization_slider_crank": {
        "file": "genetic_optimization_slider_crank.py",
        "camera": ((0.72, 1.10, 1.38), (0.45, 0.26, 0.02)),
        "duration": 0.35,
    },
    "shape_optimization": {
        "file": "shape_optimization.py",
        "camera": ((0.78, -1.16, 0.82), (0.52, 0.16, 0.0)),
        "duration": 0.35,
    },
    "compute_sensitivities_example": {
        "file": "compute_sensitivities_example.py",
        "camera": ((1.15, 1.45, 1.85), (0.65, 0.42, 0.02)),
        "duration": 0.35,
    },
    "object_ffrf_test": {
        "file": "object_ffrf_test.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.12,
    },
    "object_ffrf_test2": {
        "file": "object_ffrf_test2.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.12,
    },
    "object_ffrf_reduced_order_test": {
        "file": "object_ffrf_reduced_order_test.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.12,
    },
    "object_ffrf_reduced_order_show_modes": {
        "file": "object_ffrf_reduced_order_show_modes.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.35,
    },
    "abaqus_import_test": {
        "file": "abaqus_import_test.py",
        "camera": ((0.0, -5.4, 2.2), (0.0, 0.0, 0.10)),
        "duration": 0.005,
    },
    "compare_abaqus_ansys_rotor_eigenfrequencies": {
        "file": "compare_abaqus_ansys_rotor_eigenfrequencies.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.2,
    },
    "object_ffrf_reduced_order_accelerations": {
        "file": "object_ffrf_reduced_order_accelerations.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.001,
    },
    "object_ffrf_reduced_order_stress_modes_test": {
        "file": "object_ffrf_reduced_order_stress_modes_test.py",
        "camera": ((0.58, -0.84, 0.62), (0.0, 0.0, 0.25)),
        "duration": 0.01,
    },
    "super_element_rigid_joint_test": {
        "file": "super_element_rigid_joint_test.py",
        "camera": ((0.62, -1.05, 0.92), (0.0, 0.0, 0.52)),
        "duration": 0.005,
    },
    "object_ffrf_convergence_test_beam": {
        "file": "object_ffrf_convergence_test_beam.py",
        "camera": ((0.78, -1.52, 0.62), (0.50, -0.02, 0.02)),
        "duration": 0.35,
    },
    "object_ffrf_convergence_test_hinge": {
        "file": "object_ffrf_convergence_test_hinge.py",
        "camera": ((0.26, -0.74, 0.38), (0.20, 0.0, 0.0)),
        "duration": 0.35,
    },
    "cms_example_course": {
        "file": "cms_example_course.py",
        "camera": ((0.17, -0.52, 0.28), (0.13, 0.0, 0.0)),
        "duration": 0.35,
    },
    "netgen_stl_test": {
        "file": "netgen_stl_test.py",
        "camera": ((0.25, -0.42, 0.26), (0.0, 0.0, 0.0)),
        "duration": 0.5,
    },
    "object_ffrf_reduced_order_netgen": {
        "file": "object_ffrf_reduced_order_netgen.py",
        "camera": ((0.68, -0.72, 0.36), (0.42, -0.035, 0.0)),
        "duration": 1.0,
    },
    "ngsolve_cms_tutorial": {
        "file": "ngsolve_cms_tutorial.py",
        "camera": ((0.34, -0.72, 0.34), (0.20, 0.0, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_craig_bampton": {
        "file": "ngsolve_craig_bampton.py",
        "camera": ((0.78, -1.12, 0.52), (0.50, -0.03, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_cms_test": {
        "file": "ngsolve_cms_test.py",
        "camera": ((0.82, -1.35, 0.68), (0.50, -0.04, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_linear_fem": {
        "file": "ngsolve_linear_fem.py",
        "camera": ((0.90, -1.32, 0.62), (0.50, 0.00, 0.03)),
        "duration": 0.5,
    },
    "ngsolve_postprocessing_stresses": {
        "file": "ngsolve_postprocessing_stresses.py",
        "camera": ((0.68, -0.82, 0.38), (0.46, -0.035, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_geometry": {
        "file": "ngsolve_geometry.py",
        "camera": ((0.24, -0.34, 0.19), (0.095, -0.035, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_occ_geometry": {
        "file": "ngsolve_occ_geometry.py",
        "camera": ((0.46, -0.70, 0.34), (0.15, 0.0, 0.0)),
        "duration": 0.5,
    },
    "ngsolve_modal_analysis": {
        "file": "ngsolve_modal_analysis.py",
        "camera": ((0.22, -1.55, 1.30), (0.0, 0.35, 0.45)),
        "duration": 0.5,
    },
    "ngsolve_ffrf": {
        "file": "ngsolve_ffrf.py",
        "camera": ((1.35, -1.85, 1.10), (0.58, 0.0, 0.45)),
        "duration": 0.5,
    },
    "pendulum_verify": {
        "file": "pendulum_verify.py",
        "camera": ((0.35, -0.72, 0.25), (0.20, -0.005, 0.0)),
        "duration": 0.5,
    },
    "serial_robot_flexible": {
        "file": "serial_robot_flexible.py",
        "camera": ((0.78, -1.02, 0.78), (0.16, 0.0, 0.22)),
        "duration": 0.5,
    },
    "acf_test": {
        "file": "acf_test.py",
        "camera": ((0.95, -1.42, 0.64), (0.50, 0.0, 0.045)),
        "duration": 0.5,
    },
    "ngsolve_crankshaft_test": {
        "file": "ngsolve_crankshaft_test.py",
        "camera": ((0.16, -0.42, 0.31), (0.01, 0.0, 0.20)),
        "duration": 0.5,
    },
    "ngsolve_piston_engine": {
        "file": "ngsolve_piston_engine.py",
        "camera": ((0.30, -0.62, 0.42), (0.05, 0.0, 0.17)),
        "duration": 0.5,
    },
    "performance_multithreading_ng": {
        "file": "performance_multithreading_ng.py",
        "camera": ((1.15, -1.55, 0.95), (0.45, 0.0, 0.15)),
        "duration": 0.5,
    },
    "lie_group_integration_unit_tests": {
        "file": "lie_group_integration_unit_tests.py",
        "camera": ((1.05, -1.35, 0.85), (0.30, 0.0, 0.12)),
        "duration": 0.5,
    },
    "delete_items_test": {
        "file": "delete_items_test.py",
        "camera": ((0.82, -1.22, 0.72), (0.28, -0.10, 0.0)),
        "duration": 0.5,
    },
    "interface_test": {
        "file": "interface_test.py",
        "camera": ((1.15, -1.65, 0.95), (0.38, 0.0, 0.16)),
        "duration": 0.5,
    },
    "main_system_extensions_tests": {
        "file": "main_system_extensions_tests.py",
        "camera": ((1.25, -1.60, 0.95), (0.45, 0.0, 0.16)),
        "duration": 0.5,
    },
    "main_system_user_functions_test": {
        "file": "main_system_user_functions_test.py",
        "camera": ((1.25, -1.65, 0.92), (0.55, 0.0, 0.12)),
        "duration": 0.5,
    },
    "matrix_container_test": {
        "file": "matrix_container_test.py",
        "camera": ((1.0, -1.35, 0.92), (0.32, 0.0, 0.10)),
        "duration": 0.5,
    },
    "model_unit_tests": {
        "file": "model_unit_tests.py",
        "camera": ((1.28, -1.65, 0.96), (0.52, 0.0, 0.16)),
        "duration": 0.5,
    },
    "perf_3d_rigid_bodies": {
        "file": "perf_3d_rigid_bodies.py",
        "camera": ((0.95, -1.45, 1.05), (0.42, 0.05, 0.12)),
        "duration": 0.5,
    },
    "perf_object_ffrf_reduced_order": {
        "file": "perf_object_ffrf_reduced_order.py",
        "camera": ((0.88, -1.30, 0.76), (0.25, 0.0, 0.22)),
        "duration": 0.5,
    },
    "perf_rigid_pendulum": {
        "file": "perf_rigid_pendulum.py",
        "camera": ((0.72, -1.10, 0.72), (-0.55, 0.75, 0.0)),
        "duration": 0.5,
    },
    "perf_spring_damper_explicit": {
        "file": "perf_spring_damper_explicit.py",
        "camera": ((0.62, -1.08, 0.62), (0.27, 0.0, 0.0)),
        "duration": 0.5,
    },
    "perf_spring_damper_user_function": {
        "file": "perf_spring_damper_user_function.py",
        "camera": ((0.62, -1.08, 0.62), (0.27, 0.0, 0.0)),
        "duration": 0.5,
    },
    "pickle_copy_mbs": {
        "file": "pickle_copy_mbs.py",
        "camera": ((0.95, -1.35, 0.82), (0.52, 0.75, 0.12)),
        "duration": 0.5,
    },
    "run_performance_tests": {
        "file": "run_performance_tests.py",
        "camera": ((1.20, -1.55, 0.92), (0.48, 0.0, 0.16)),
        "duration": 0.5,
    },
    "run_test_examples": {
        "file": "run_test_examples.py",
        "camera": ((1.20, -1.55, 0.92), (0.48, 0.0, 0.16)),
        "duration": 0.5,
    },
    "run_test_suite": {
        "file": "run_test_suite.py",
        "camera": ((1.20, -1.55, 0.92), (0.48, 0.0, 0.16)),
        "duration": 0.5,
    },
    "run_test_suite_ref_sol": {
        "file": "run_test_suite_ref_sol.py",
        "camera": ((1.05, -1.38, 0.88), (0.36, 0.0, 0.14)),
        "duration": 0.5,
    },
    "run_unit_tests": {
        "file": "run_unit_tests.py",
        "camera": ((1.10, -1.45, 0.90), (0.42, 0.0, 0.15)),
        "duration": 0.5,
    },
    "linear_fem_generic_ode2": {
        "file": "linear_fem_generic_ode2.py",
        "camera": ((3.0, -6.2, 2.8), (2.0, -0.2, 0.0)),
        "duration": 0.35,
    },
    "linear_fem_generic_ode2_test": {
        "file": "linear_fem_generic_ode2_test.py",
        "camera": ((3.0, -6.2, 2.8), (2.0, -0.2, 0.0)),
        "duration": 0.35,
    },
    "n_mass_oscillator_eigenmodes": {
        "file": "n_mass_oscillator_eigenmodes.py",
        "camera": ((1.35, 1.0, 2.8), (1.25, 0.0, 0.0)),
        "duration": 0.6,
    },
    "pendulum_iftomm_benchmark": {
        "file": "pendulum_iftomm_benchmark.py",
        "camera": ((0.0, 0.25, 2.65), (0.0, -0.45, 0.0)),
        "duration": 0.6,
    },
    "particles_bowl": {
        "file": "particles_bowl.py",
        "camera": ((0.0, 2.0, 9.0), (0.0, 0.0, 0.0)),
        "duration": 0.6,
    },
    "particles_silo": {
        "file": "particles_silo.py",
        "camera": ((3.2, -4.0, 3.0), (0.0, 0.0, 0.8)),
        "duration": 0.6,
    },
    "particles_3d_box": {
        "file": "particles_3d_box.py",
        "camera": ((4.0, 2.6, 6.4), (0.0, 0.15, 0.0)),
        "duration": 0.8,
    },
    "particles_3d_dense": {
        "file": "particles_3d_dense.py",
        "camera": ((4.4, 2.8, 6.6), (0.0, 0.2, 0.0)),
        "duration": 0.8,
    },
    "piston_engine": {
        "file": "piston_engine.py",
        "camera": ((0.32, 0.32, 0.36), (0.06, 0.0, 0.0)),
        "duration": 0.75,
    },
    "rolling_disc": {
        "file": "rolling_disc.py",
        "camera": ((1.55, 1.45, 0.85), (1.15, 1.45, 0.20)),
        "duration": 0.4,
    },
    "rolling_disc_penalty_two_wheeler": {
        "file": "rolling_disc_penalty_two_wheeler.py",
        "camera": ((0.65, -0.45, 0.55), (0.65, 0.0, 0.12)),
        "duration": 0.25,
    },
    "rolling_disc_tangential_forces": {
        "file": "rolling_disc_tangential_forces.py",
        "camera": ((6.0, -7.0, 4.0), (1.8, 0.0, 1.2)),
        "duration": 0.08,
    },
    "rolling_coin_penalty": {
        "file": "rolling_coin_penalty.py",
        "camera": ((0.08, -0.12, 0.08), (0.02, 0.0, 0.01)),
        "duration": 0.20,
    },
    "rolling_coin": {
        "file": "rolling_coin.py",
        "camera": ((0.055, -0.085, 0.055), (0.012, 0.0, 0.010)),
        "duration": 0.25,
    },
    "roller_bearing_model": {
        "file": "roller_bearing_model.py",
        "camera": ((0.0, -2.1, 1.45), (0.0, 0.0, 0.0)),
        "duration": 0.65,
    },
    "revolute_joint_chain": {
        "file": "revolute_joint_chain.py",
        "camera": ((0.8, 1.1, 2.4), (0.25, 0.1, -0.2)),
        "duration": 0.35,
    },
    "reeving_system": {
        "file": "reeving_system.py",
        "camera": ((2.6, -7.0, 5.2), (2.5, 0.0, 0.0)),
        "duration": 1.0,
    },
    "reeving_system_springs_test": {
        "file": "reeving_system_springs_test.py",
        "camera": ((6.0, -34.0, 12.0), (6.0, -9.5, 0.9)),
        "duration": 0.6,
    },
    "crane_reeving_system": {
        "file": "crane_reeving_system.py",
        "camera": ((31.0, -42.0, 32.0), (15.0, 22.0, 0.0)),
        "duration": 0.64,
    },
    "relative_rotation_translation_mechanism": {
        "file": "relative_rotation_translation_mechanism.py",
        "camera": ((0.95, -1.25, 0.85), (0.25, -0.05, 0.12)),
        "duration": 0.65,
    },
    "revolute_prismatic_joint_test": {
        "file": "revolute_prismatic_joint_test.py",
        "camera": ((1.2, 1.0, 2.6), (0.9, 0.0, 0.15)),
        "duration": 0.25,
    },
    "rigid_pendulum": {
        "file": "rigid_pendulum.py",
        "camera": ((-0.55, 1.0, 2.5), (-0.55, 0.55, 0.0)),
        "duration": 0.35,
    },
    "pendulum_friction": {
        "file": "pendulum_friction.py",
        "camera": ((0.15, -1.9, 1.55), (0.20, -0.30, 0.0)),
        "duration": 0.30,
    },
    "distance_sensor": {
        "file": "distance_sensor.py",
        "camera": ((-0.24, -1.55, 1.02), (-0.30, -0.02, 0.11)),
        "duration": 0.25,
    },
    "laser_scanner_test": {
        "file": "laser_scanner_test.py",
        "camera": ((8.6, -10.5, 8.0), (2.5, 1.4, 0.4)),
        "duration": 0.35,
    },
    "rigid_body_tutorial": {
        "file": "rigid_body_tutorial.py",
        "camera": ((0.45, 0.45, 2.0), (0.35, -0.20, 0.0)),
        "duration": 0.45,
    },
    "rigid_body_tutorial_2": {
        "file": "rigid_body_tutorial_2.py",
        "camera": ((1.2, 0.8, 2.5), (0.75, -0.20, 0.25)),
        "duration": 0.45,
    },
    "rigid_body_tutorial_3": {
        "file": "rigid_body_tutorial_3.py",
        "camera": ((1.2, 0.8, 2.5), (0.75, -0.20, 0.25)),
        "duration": 0.45,
    },
    "rigid_body_tutorial_3_markers": {
        "file": "rigid_body_tutorial_3_markers.py",
        "camera": ((1.2, 0.8, 2.5), (0.75, -0.20, 0.25)),
        "duration": 0.45,
    },
    "rigid_body_spring_damper_intrinsic": {
        "file": "rigid_body_spring_damper_intrinsic.py",
        "camera": ((1.55, -3.0, 2.0), (0.45, 0.25, 0.0)),
        "duration": 0.04,
    },
    "rigid_body_2d_test": {
        "file": "rigid_body_2d_test.py",
        "camera": ((-0.35, 1.0, 4.0), (-0.45, 1.0, 0.18)),
        "duration": 0.08,
    },
    "rigid_body_com_test": {
        "file": "rigid_body_com_test.py",
        "camera": ((0.75, -1.75, 1.05), (0.55, -0.25, 0.0)),
        "duration": 0.45,
    },
    "rigid_body_as_user_function_test": {
        "file": "rigid_body_as_user_function_test.py",
        "camera": ((0.45, -1.45, 0.85), (0.25, -0.15, 0.0)),
        "duration": 0.45,
    },
    "rigid_body_imu_test": {
        "file": "rigid_body_imu_test.py",
        "camera": ((0.85, -1.0, 0.85), (0.0, 0.0, 0.0)),
        "duration": 1.2,
    },
    "rigid_3d_spring_chain": {
        "file": "rigid_3d_spring_chain.py",
        "camera": ((2.8, 1.8, 2.2), (2.6, -0.3, 0.0)),
        "duration": 0.18,
    },
    "laval_rotor_2d_test": {
        "file": "laval_rotor_2d_test.py",
        "camera": ((0.42, 0.55, 1.25), (0.0, 0.04, 0.0)),
        "duration": 0.8,
    },
    "legged_robot": {
        "file": "legged_robot.py",
        "camera": ((0.86, -1.26, 1.34), (0.0, 0.16, 0.42)),
        "duration": 2.05,
    },
    "rigid_rotor_3d_basic_behaviour": {
        "file": "rigid_rotor_3d_basic_behaviour.py",
        "camera": ((0.28, 0.78, 1.45), (0.0, 0.02, 0.0)),
        "duration": 0.8,
    },
    "flexible_rotor_3d_test": {
        "file": "flexible_rotor_3d_test.py",
        "camera": ((0.9, 1.05, 1.15), (0.0, 0.0, 0.0)),
        "duration": 0.6,
    },
    "rigid_rotor_3d_fwbw": {
        "file": "rigid_rotor_3d_fwbw.py",
        "camera": ((0.36, 0.88, 1.55), (0.0, 0.02, 0.0)),
        "duration": 1.0,
    },
    "rigid_rotor_3d_nutation": {
        "file": "rigid_rotor_3d_nutation.py",
        "camera": ((0.42, 0.82, 1.45), (0.0, 0.05, 0.0)),
        "duration": 10.2,
    },
    "rigid_rotor_3d_runup": {
        "file": "rigid_rotor_3d_runup.py",
        "camera": ((0.34, 0.84, 1.55), (0.0, 0.02, 0.0)),
        "duration": 3.0,
    },
    "rotating_table_rolling_disc": {
        "file": "rotating_table_rolling_disc.py",
        "camera": ((3.5, 2.0, 5.8), (0.0, -0.25, 1.3)),
        "duration": 0.6,
    },
    "prismatic_joint_chain": {
        "file": "prismatic_joint_chain.py",
        "camera": ((0.8, 1.1, 2.4), (0.25, 0.1, -0.2)),
        "duration": 0.35,
    },
    "cartesian_spring_damper": {
        "file": "cartesian_spring_damper.py",
        "camera": ((0.5, 0.6, 1.8), (0.5, 0.0, 0.0)),
        "duration": 0.25,
    },
    "cam_follower_example": {
        "file": "cam_follower_example.py",
        "camera": ((0.16, -0.26, 0.22), (0.075, 0.0, 0.0)),
        "duration": 0.16,
    },
    "coordinate_spring_damper": {
        "file": "coordinate_spring_damper.py",
        "camera": ((0.5, 0.6, 1.8), (0.5, 0.0, 0.0)),
        "duration": 0.25,
    },
    "coordinate_vector_constraint": {
        "file": "coordinate_vector_constraint.py",
        "camera": ((0.9, 0.6, 3.1), (0.65, -0.55, 0.0)),
        "duration": 0.6,
    },
    "coordinate_vector_constraint_generic_ode2": {
        "file": "coordinate_vector_constraint_generic_ode2.py",
        "camera": ((0.25, -3.15, 2.15), (0.0, -0.70, 0.0)),
        "duration": 1.0,
    },
    "taskmanager_test": {
        "file": "taskmanager_test.py",
        "camera": ((1.35, -5.6, 3.15), (1.25, 0.45, 0.0)),
        "duration": 0.02,
    },
    "contact_coordinate_test": {
        "file": "contact_coordinate_test.py",
        "camera": ((0.45, 0.55, 0.50), (0.0, 0.06, 0.0)),
        "duration": 0.18,
    },
    "contact_curve_example": {
        "file": "contact_curve_example.py",
        "camera": ((0.55, -4.4, 3.0), (0.55, -0.18, 0.05)),
        "duration": 0.45,
    },
    "contact_curve_polynomial": {
        "file": "contact_curve_polynomial.py",
        "camera": ((0.0, -0.45, 4.7), (0.0, -0.9, 0.0)),
        "duration": 0.35,
    },
    "contact_curve_with_long_curve": {
        "file": "contact_curve_with_long_curve.py",
        "camera": ((2.0, -3.6, 3.0), (2.0, 1.35, 0.05)),
        "duration": 0.8,
    },
    "contact_sphere_sphere_eapm": {
        "file": "contact_sphere_sphere_eapm.py",
        "camera": ((0.55, 0.55, 0.45), (0.0, 0.10, 0.0)),
        "duration": 0.45,
    },
    "contact_sphere_sphere_test": {
        "file": "contact_sphere_sphere_test.py",
        "camera": ((0.55, 2.1, 1.05), (0.0, 0.5, 0.0)),
        "duration": 0.12,
    },
    "coordinate_spring_damper_ext": {
        "file": "coordinate_spring_damper_ext.py",
        "camera": ((0.25, 0.55, 3.0), (0.0, 0.05, 0.0)),
        "duration": 0.8,
    },
    "create_sphere_quad_contact": {
        "file": "create_sphere_quad_contact.py",
        "camera": ((2.35, -2.55, 1.25), (0.0, -0.05, 0.08)),
        "duration": 0.20,
    },
    "create_sphere_quad_contact2": {
        "file": "create_sphere_quad_contact2.py",
        "camera": ((0.85, -1.15, 0.75), (0.0, 0.0, 0.12)),
        "duration": 0.35,
    },
    "create_sphere_triangle_contact": {
        "file": "create_sphere_triangle_contact.py",
        "camera": ((2.35, -2.55, 1.25), (0.0, -0.05, 0.08)),
        "duration": 0.20,
    },
    "compare_full_modified_newton": {
        "file": "compare_full_modified_newton.py",
        "camera": ((0.55, 0.25, 2.2), (0.45, 0.0, 0.0)),
        "duration": 0.5,
    },
    "post_newton_step_contact_test": {
        "file": "post_newton_step_contact_test.py",
        "camera": ((0.45, 0.55, 0.50), (0.0, 0.08, 0.0)),
        "duration": 0.18,
    },
    "connector_rigid_body_spring_damper_test": {
        "file": "connector_rigid_body_spring_damper_test.py",
        "camera": ((0.45, 1.4, 3.0), (0.0, 0.6, 0.0)),
        "duration": 0.03,
    },
    "three_springs_distance": {
        "file": "three_springs_distance.py",
        "camera": ((0.18, 0.25, 0.45), (0.04, 0.08, 0.02)),
        "duration": 0.20,
    },
    "tippe_top": {
        "file": "tippe_top.py",
        "camera": ((1.0, -1.6, 0.85), (0.0, 0.0, 0.20)),
        "duration": 0.6,
    },
    "tutorial_neural_network": {
        "file": "tutorial_neural_network.py",
        "camera": ((2.0, -3.4, 2.15), (2.05, 1.55, 0.02)),
        "duration": 0.4,
    },
    "general_contact_spheres": {
        "file": "general_contact_spheres.py",
        "camera": ((8.0, 2.0, 11.0), (0.0, -2.5, 0.0)),
        "duration": 0.03,
    },
    "hydraulic_actuator_simple_test": {
        "file": "hydraulic_actuator_simple_test.py",
        "camera": ((0.85, -1.25, 0.95), (0.32, -0.02, 0.0)),
        "duration": 0.4,
    },
    "hydraulic_actuator_2arms": {
        "file": "hydraulic_actuator_2arms.py",
        "camera": ((1.35, -1.95, 1.20), (0.72, -0.35, 0.0)),
        "duration": 1.2,
    },
    "hydraulics_user_function": {
        "file": "hydraulics_user_function.py",
        "camera": ((0.85, -1.25, 0.95), (0.32, -0.02, 0.0)),
        "duration": 0.4,
    },
    "hydraulic_actuator_static_initialization": {
        "file": "hydraulic_actuator_static_initialization.py",
        "camera": ((0.85, -1.25, 0.95), (0.32, -0.02, 0.0)),
        "duration": 1.0,
    },
    "heavy_top": {
        "file": "heavy_top.py",
        "camera": ((1.6, 1.8, 1.6), (0.0, 0.45, 0.0)),
        "duration": 0.04,
    },
    "joint_args_test": {
        "file": "joint_args_test.py",
        "camera": ((1.25, 1.25, 2.65), (0.45, -0.55, 0.0)),
        "duration": 0.35,
    },
    "generic_joint_user_function_test": {
        "file": "generic_joint_user_function_test.py",
        "camera": ((0.00, -3.20, 1.55), (0.00, -0.48, 0.0)),
        "duration": 1.25,
    },
    "load_user_function_test": {
        "file": "load_user_function_test.py",
        "camera": ((1.05, -3.0, 1.35), (0.25, 0.0, -0.12)),
        "duration": 1.0,
    },
    "symbolic_user_function_test": {
        "file": "symbolic_user_function_test.py",
        "camera": ((0.38, -1.45, 0.82), (0.35, 0.0, 0.0)),
        "duration": 0.225,
    },
    "symbolic_user_function_masses": {
        "file": "symbolic_user_function_masses.py",
        "camera": ((1.15, -2.55, 1.15), (1.00, -0.08, 0.0)),
        "duration": 0.05,
    },
    "lugre_friction_ode1": {
        "file": "lugre_friction_ode1.py",
        "camera": ((0.75, -2.45, 1.30), (0.65, 0.0, 0.0)),
        "duration": 5.0,
    },
    "lugre_friction_test": {
        "file": "lugre_friction_test.py",
        "camera": ((0.85, -2.55, 1.35), (0.80, 0.0, 0.0)),
        "duration": 5.0,
    },
    "spring_with_constraints": {
        "file": "spring_with_constraints.py",
        "camera": ((0.8, 0.55, 2.2), (0.55, 0.0, 0.0)),
        "duration": 0.25,
    },
    "spring_damper_masspoint_grid": {
        "file": "spring_damper_masspoint_grid.py",
        "camera": ((2.5, 2.0, 8.0), (2.5, 1.5, 0.0)),
        "duration": 0.35,
    },
    "spring_damper_user_function_test": {
        "file": "spring_damper_user_function_test.py",
        "camera": ((0.55, -1.15, 0.72), (0.50, 0.0, 0.0)),
        "duration": 2.0,
    },
    "spring_damper_user_function_numba_jit": {
        "file": "spring_damper_user_function_numba_jit.py",
        "camera": ((0.55, -1.15, 0.72), (0.50, 0.0, 0.0)),
        "duration": 2.0,
    },
    "spring_mass_friction": {
        "file": "spring_mass_friction.py",
        "camera": ((0.85, -1.55, 0.95), (0.82, 0.0, 0.0)),
        "duration": 1.0,
    },
    "cartesian_spring_damper_user_function": {
        "file": "cartesian_spring_damper_user_function.py",
        "camera": ((0.58, -1.16, 0.72), (0.55, 0.0, 0.0)),
        "duration": 2.0,
    },
    "spring_damper_mass_user_function": {
        "file": "spring_damper_mass_user_function.py",
        "camera": ((12.0, -9.0, 12.0), (12.0, 0.3, 0.0)),
        "duration": 1.0,
    },
    "sparse_matrix_spring_damper_test": {
        "file": "sparse_matrix_spring_damper_test.py",
        "camera": ((10.0, -12.0, 14.0), (10.0, 2.5, 0.0)),
        "duration": 0.04,
    },
    "sphere_triangle_test": {
        "file": "sphere_triangle_test.py",
        "camera": ((0.85, -0.95, 0.70), (0.15, 0.15, 0.08)),
        "duration": 0.16,
    },
    "sphere_triangle_test2": {
        "file": "sphere_triangle_test2.py",
        "camera": ((0.0, -3.2, 1.45), (0.0, 0.0, 0.12)),
        "duration": 0.16,
    },
    "scissor_prismatic_revolute_2d": {
        "file": "scissor_prismatic_revolute_2d.py",
        "camera": ((2.42, -4.15, 2.55), (2.45, 0.82, 0.0)),
        "duration": 1.0,
    },
    "slider_crank_floating_test": {
        "file": "slider_crank_floating_test.py",
        "camera": ((1.08, -1.35, 1.05), (0.92, -0.02, 0.0)),
        "duration": 0.3,
    },
    "serial_robot_kinematic_tree": {
        "file": "serial_robot_kinematic_tree.py",
        "camera": ((0.72, -0.90, 0.72), (0.12, 0.0, 0.22)),
        "duration": 0.625,
    },
    "spot_model": {
        "file": "spot_model.py",
        "camera": ((1.35, -1.65, 1.30), (0.0, 0.0, 0.42)),
        "duration": 1.0,
    },
    "spot_reinforcement_learning": {
        "file": "spot_reinforcement_learning.py",
        "camera": ((3.2, -2.75, 1.75), (1.55, 0.0, 0.44)),
        "duration": 1.0,
    },
    "human_robot_interaction": {
        "file": "human_robot_interaction.py",
        "camera": ((0.82, -2.05, 1.52), (-0.46, -0.08, 0.82)),
        "duration": 0.6,
    },
    "serial_robot_tsd": {
        "file": "serial_robot_tsd.py",
        "camera": ((0.72, -0.90, 0.72), (0.12, 0.0, 0.22)),
        "duration": 0.625,
    },
    "serial_robot_test": {
        "file": "serial_robot_test.py",
        "camera": ((0.72, -0.90, 0.72), (0.12, 0.0, 0.22)),
        "duration": 0.20,
    },
    "moving_ground_robot_test": {
        "file": "moving_ground_robot_test.py",
        "camera": ((0.72, -0.90, 0.72), (0.12, 0.0, 0.22)),
        "duration": 0.20,
    },
    "serial_robot_kinematic_tree_digging": {
        "file": "serial_robot_kinematic_tree_digging.py",
        "camera": ((2.05, -2.55, 1.25), (0.15, 0.30, 0.0)),
        "duration": 1.55,
    },
    "serial_robot_urdf": {
        "file": "serial_robot_urdf.py",
        "camera": ((0.82, -1.15, 0.78), (-0.22, -0.02, 0.20)),
        "duration": 0.6,
    },
    "serial_robot_inverse_kinematics": {
        "file": "serial_robot_inverse_kinematics.py",
        "camera": ((1.15, -1.55, 1.00), (0.18, -0.02, 0.10)),
        "duration": 2.5,
    },
    "sensor_user_function_test": {
        "file": "sensor_user_function_test.py",
        "camera": ((0.85, -1.55, 1.70), (0.55, 0.55, 0.0)),
        "duration": 1.0,
    },
    "plot_sensor_test": {
        "file": "plot_sensor_test.py",
        "camera": ((0.42, -1.28, 0.74), (0.22, 0.08, 0.05)),
        "duration": 0.50,
    },
    "plot_sensor_examples": {
        "file": "plot_sensor_examples.py",
        "camera": ((0.78, -1.55, 0.95), (0.56, 0.26, 0.22)),
        "duration": 0.30,
    },
    "simulator_coupling_two_mbs": {
        "file": "simulator_coupling_two_mbs.py",
        "camera": ((4.5, 1.0, 7.2), (0.0, 5.0, 0.55)),
        "duration": 0.35,
    },
    "symbolic_module_test": {
        "file": "symbolic_module_test.py",
        "camera": ((1.35, -3.4, 2.55), (0.6, -0.05, 0.05)),
        "duration": 0.12,
    },
    "solver_functions_test_eigenvalues": {
        "file": "solver_functions_test_eigenvalues.py",
        "camera": ((1.05, -3.10, 2.10), (1.0, 0.0, 0.0)),
        "duration": 0.12,
    },
    "compute_ode2_eigenvalues_test": {
        "file": "compute_ode2_eigenvalues_test.py",
        "camera": ((1.05, -2.75, 1.85), (1.0, 0.0, 0.0)),
        "duration": 0.12,
    },
    "compute_ode2_ae_eigenvalues_test": {
        "file": "compute_ode2_ae_eigenvalues_test.py",
        "camera": ((0.20, -0.34, 0.20), (0.10, -0.06, 0.00)),
        "duration": 0.12,
    },
    "solver_explicit_ode1_ode2_test": {
        "file": "solver_explicit_ode1_ode2_test.py",
        "camera": ((1.05, -1.35, 1.55), (0.85, 0.0, 0.0)),
        "duration": 0.35,
    },
    "test_hdf5_load_save": {
        "file": "test_hdf5_load_save.py",
        "camera": ((0.85, -3.8, 2.65), (0.35, 0.02, 0.0)),
        "duration": 0.12,
    },
    "spring_damper_tutorial": {
        "file": "spring_damper_tutorial.py",
        "camera": ((0.5, 0.6, 1.8), (0.5, 0.0, 0.0)),
        "duration": 0.25,
    },
    "spring_damper_tutorial_new": {
        "file": "spring_damper_tutorial_new.py",
        "camera": ((0.5, 0.6, 1.8), (0.5, 0.0, 0.0)),
        "duration": 0.25,
    },
    "spherical_joint_test": {
        "file": "spherical_joint_test.py",
        "camera": ((0.9, -1.7, 1.1), (0.6, -0.2, 0.0)),
        "duration": 0.45,
    },
    "springs_deactivate_connectors": {
        "file": "springs_deactivate_connectors.py",
        "camera": ((3.5, -5.3, 4.1), (3.5, 1.35, 0.0)),
        "duration": 0.05,
    },
    "stl_file_import": {
        "file": "stl_file_import.py",
        "camera": ((0.42, -1.18, 0.72), (0.32, -0.12, 0.0)),
        "duration": 0.25,
    },
    "stiff_flyball_governor2": {
        "file": "stiff_flyball_governor2.py",
        "camera": ((1.55, -1.9, 1.35), (0.0, 0.0, 0.58)),
        "duration": 0.12,
    },
    "stiff_flyball_governor_kt": {
        "file": "stiff_flyball_governor_kt.py",
        "camera": ((1.65, -2.05, 1.35), (0.0, 0.0, 0.58)),
        "duration": 0.12,
    },
    "stiff_flyball_governor": {
        "file": "stiff_flyball_governor.py",
        "camera": ((1.55, -1.9, 1.35), (0.0, 0.0, 0.58)),
        "duration": 0.001,
    },
    "switching_constraints_pendulum": {
        "file": "switching_constraints_pendulum.py",
        "camera": ((-0.7, 0.45, 2.4), (-0.7, -0.25, 0.0)),
        "duration": 0.8,
    },
    "slidercrank_with_mass_spring": {
        "file": "slidercrank_with_mass_spring.py",
        "camera": ((0.45, 0.65, 1.55), (0.35, 0.05, 0.0)),
        "duration": 0.35,
    },
    "simple_4link_pendulum_bing": {
        "file": "simple_4link_pendulum_bing.py",
        "camera": ((2.0, 1.8, 5.8), (1.4, -1.0, 0.0)),
        "duration": 1.2,
    },
    "slider_crank_3d_benchmark": {
        "file": "slider_crank_3d_benchmark.py",
        "camera": ((0.42, -0.42, 0.44), (0.12, 0.03, 0.06)),
        "duration": 0.20,
    },
    "slider_crank_3d_test": {
        "file": "slider_crank_3d_test.py",
        "camera": ((0.42, -0.42, 0.44), (0.12, 0.03, 0.06)),
        "duration": 0.20,
    },
    "slider_crank_3d_with_ancf_belt_drive": {
        "file": "slider_crank_3d_with_ancf_belt_drive.py",
        "camera": ((0.18, -0.92, 0.56), (0.02, 0.0, 0.08)),
        "duration": 0.8,
    },
    "slider_crank_3d_with_ancf_belt_drive2": {
        "file": "slider_crank_3d_with_ancf_belt_drive2.py",
        "camera": ((0.18, -0.92, 0.56), (0.02, 0.0, 0.08)),
        "duration": 0.8,
    },
    "slider_crank_cms_acme": {
        "file": "slider_crank_cms_acme.py",
        "camera": ((-0.12, -0.74, 0.42), (-0.18, 0.03, 0.05)),
        "duration": 0.05,
    },
    "publication_slider_crank_cms_acme": {
        "file": "publication_slider_crank_cms_acme.py",
        "camera": ((-0.12, -0.74, 0.42), (-0.18, 0.03, 0.05)),
        "duration": 0.05,
    },
    "solution_viewer_test": {
        "file": "solution_viewer_test.py",
        "camera": ((3.0, -5.5, 2.8), (2.3, 0.3, 1.8)),
        "duration": 0.08,
    },
    "solution_viewer_multiple_simulations": {
        "file": "solution_viewer_multiple_simulations.py",
        "camera": ((1.0, -0.75, 5.0), (1.0, -0.75, 0.0)),
        "duration": 0.72,
    },
    "universal_joint": {
        "file": "universal_joint.py",
        "camera": ((1.4, 1.0, -1.0), (0.0, -0.2, 0.0)),
        "duration": 0.45,
    },
    "x_exudyn_config_special": {
        "file": "x_exudyn_config_special.py",
        "camera": ((0.36, 0.55, 1.25), (0.20, 0.02, 0.0)),
        "duration": 0.05,
    },
    "velocity_verlet_test": {
        "file": "velocity_verlet_test.py",
        "camera": ((0.65, 0.65, 2.4), (0.65, 0.0, 0.0)),
        "duration": 0.25,
    },
}


class XWindowAttributes(ctypes.Structure):
    _fields_ = [
        ("x", ctypes.c_int),
        ("y", ctypes.c_int),
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("border_width", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("visual", ctypes.c_void_p),
        ("root", ctypes.c_ulong),
        ("klass", ctypes.c_int),
        ("bit_gravity", ctypes.c_int),
        ("win_gravity", ctypes.c_int),
        ("backing_store", ctypes.c_int),
        ("backing_planes", ctypes.c_ulong),
        ("backing_pixel", ctypes.c_ulong),
        ("save_under", ctypes.c_int),
        ("colormap", ctypes.c_ulong),
        ("map_installed", ctypes.c_int),
        ("map_state", ctypes.c_int),
        ("all_event_masks", ctypes.c_long),
        ("your_event_mask", ctypes.c_long),
        ("do_not_propagate_mask", ctypes.c_long),
        ("override_redirect", ctypes.c_int),
        ("screen", ctypes.c_void_p),
    ]


class XImage(ctypes.Structure):
    _fields_ = [
        ("width", ctypes.c_int),
        ("height", ctypes.c_int),
        ("xoffset", ctypes.c_int),
        ("format", ctypes.c_int),
        ("data", ctypes.c_void_p),
        ("byte_order", ctypes.c_int),
        ("bitmap_unit", ctypes.c_int),
        ("bitmap_bit_order", ctypes.c_int),
        ("bitmap_pad", ctypes.c_int),
        ("depth", ctypes.c_int),
        ("bytes_per_line", ctypes.c_int),
        ("bits_per_pixel", ctypes.c_int),
        ("red_mask", ctypes.c_ulong),
        ("green_mask", ctypes.c_ulong),
        ("blue_mask", ctypes.c_ulong),
    ]


class X11:
    def __init__(self):
        self.lib = ctypes.CDLL(ctypes.util.find_library("X11"))
        self.lib.XOpenDisplay.restype = ctypes.c_void_p
        self.lib.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        self.lib.XDefaultRootWindow.restype = ctypes.c_ulong
        self.lib.XQueryTree.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.c_ulong),
            ctypes.POINTER(ctypes.POINTER(ctypes.c_ulong)),
            ctypes.POINTER(ctypes.c_uint),
        ]
        self.lib.XFetchName.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(ctypes.c_char_p),
        ]
        self.lib.XGetWindowAttributes.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.POINTER(XWindowAttributes),
        ]
        self.lib.XGetImage.restype = ctypes.POINTER(XImage)
        self.lib.XGetImage.argtypes = [
            ctypes.c_void_p,
            ctypes.c_ulong,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_uint,
            ctypes.c_uint,
            ctypes.c_ulong,
            ctypes.c_int,
        ]
        self.lib.XFree.argtypes = [ctypes.c_void_p]
        self.lib.XFlush.argtypes = [ctypes.c_void_p]
        self.lib.XCloseDisplay.argtypes = [ctypes.c_void_p]

        self.display = self.lib.XOpenDisplay(None)
        if not self.display:
            raise RuntimeError("could not open X display")
        self.root = self.lib.XDefaultRootWindow(self.display)

    def close(self):
        if self.display:
            self.lib.XCloseDisplay(self.display)
            self.display = None

    def window_name(self, window_id):
        name = ctypes.c_char_p()
        if not self.lib.XFetchName(self.display, window_id, ctypes.byref(name)):
            return ""
        try:
            return name.value.decode(errors="replace") if name.value else ""
        finally:
            if name:
                self.lib.XFree(name)

    def attributes(self, window_id):
        attrs = XWindowAttributes()
        if not self.lib.XGetWindowAttributes(self.display, window_id, ctypes.byref(attrs)):
            return None
        return attrs

    def children(self, window_id):
        root = ctypes.c_ulong()
        parent = ctypes.c_ulong()
        children = ctypes.POINTER(ctypes.c_ulong)()
        count = ctypes.c_uint()
        ok = self.lib.XQueryTree(
            self.display,
            window_id,
            ctypes.byref(root),
            ctypes.byref(parent),
            ctypes.byref(children),
            ctypes.byref(count),
        )
        if not ok:
            return []
        try:
            return [children[i] for i in range(count.value)]
        finally:
            if children:
                self.lib.XFree(children)

    def find_window(self, title):
        stack = list(self.children(self.root))
        while stack:
            window_id = stack.pop()
            attrs = self.attributes(window_id)
            if (
                attrs is not None
                and attrs.map_state == 2
                and attrs.width > 0
                and attrs.height > 0
                and title in self.window_name(window_id)
            ):
                return window_id
            stack.extend(self.children(window_id))
        return None

    def largest_render_window(self):
        best = None
        stack = list(self.children(self.root))
        while stack:
            window_id = stack.pop()
            attrs = self.attributes(window_id)
            if attrs is not None and attrs.map_state == 2 and attrs.width >= 640 and attrs.height >= 480:
                area = attrs.width * attrs.height
                if best is None or area > best[0]:
                    best = (area, window_id, attrs.width, attrs.height, self.window_name(window_id))
            stack.extend(self.children(window_id))
        return best

    def capture(self, window_id, out_path):
        attrs = self.attributes(window_id)
        if attrs is None:
            raise RuntimeError(f"could not read attributes for window {window_id:#x}")

        self.lib.XFlush(self.display)
        zpixmap = 2
        all_planes = ctypes.c_ulong(-1).value
        ximg = self.lib.XGetImage(
            self.display,
            window_id,
            0,
            0,
            attrs.width,
            attrs.height,
            all_planes,
            zpixmap,
        )
        if not ximg:
            raise RuntimeError(f"XGetImage failed for window {window_id:#x}")

        img = ximg.contents
        raw = ctypes.string_at(ctypes.c_void_p(img.data), img.bytes_per_line * img.height)
        order = "little" if img.byte_order == 0 else "big"
        bytes_per_pixel = max(1, img.bits_per_pixel // 8)

        rgb = bytearray(img.width * img.height * 3)
        for y in range(img.height):
            row = y * img.bytes_per_line
            out_row = y * img.width * 3
            for x in range(img.width):
                offset = row + x * bytes_per_pixel
                value = int.from_bytes(raw[offset : offset + bytes_per_pixel], order)
                p = out_row + x * 3
                rgb[p] = channel(value, img.red_mask)
                rgb[p + 1] = channel(value, img.green_mask)
                rgb[p + 2] = channel(value, img.blue_mask)

        width = img.width
        height = img.height
        Image.frombytes("RGB", (width, height), bytes(rgb)).save(out_path)
        self.lib.XFree(ximg)
        return width, height


def mask_to_shift_and_scale(mask):
    shift = 0
    while mask and not (mask & 1):
        mask >>= 1
        shift += 1
    return shift, mask or 1


def channel(value, mask):
    shift, max_value = mask_to_shift_and_scale(mask)
    return int((((value & mask) >> shift) * 255) / max_value)


def vector(values):
    return chrono.ChVector3d(values[0], values[1], values[2])


def load_port(name):
    config = PORTS[name]
    path = PORT_DIR / config["file"]
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return config, module


def capture_port(name, out_dir, frames, step):
    config, module = load_port(name)
    system_data = module.build_system()
    sys_obj = system_data[0]
    camera_pos, target = config["camera"]
    title = f"EXUDYN visual check: {name}"

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(sys_obj)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle(title)
    vis.Initialize()
    for panel_method in ("ShowExplorer", "ShowProfiler", "ShowInfoPanel"):
        if hasattr(vis, panel_method):
            getattr(vis, panel_method)(False)
    vis.AddSkyBox()
    vis.AddCamera(vector(camera_pos), vector(target))
    vis.AddTypicalLights()
    time.sleep(0.15)

    capture_frame = max(5, int(config["duration"] / step))
    capture_frame = min(capture_frame, frames - 1)
    out_path = out_dir / f"{name}.png"
    x11 = X11()
    captured = False
    window_id = None

    for frame in range(frames):
        if not vis.Run():
            break

        vis.BeginScene()
        if hasattr(module, "update_visuals"):
            module.update_visuals(sys_obj)
        vis.Render()
        vis.EndScene()
        sys_obj.DoStepDynamics(step)

        if frame >= capture_frame and not captured:
            time.sleep(0.05)
            window_id = None
            fallback = None
            for _ in range(20):
                window_id = x11.find_window(title)
                if window_id is not None:
                    break
                fallback = x11.largest_render_window()
                if fallback is not None:
                    break
                time.sleep(0.05)
            if window_id is None:
                if fallback is None:
                    raise RuntimeError(f"could not find window titled {title!r}")
                _, window_id, width, height, window_name = fallback
                print(
                    f"{name}: title lookup failed; using viewable window "
                    f"{window_id:#x} {width}x{height} {window_name!r}",
                    flush=True,
                )
            size = x11.capture(window_id, out_path)
            captured = True
            print(f"{name}: captured {out_path} window={window_id:#x} size={size[0]}x{size[1]}", flush=True)

    x11.close()
    del vis
    gc.collect()
    time.sleep(0.2)
    if not captured:
        raise RuntimeError(f"{name}: visualization window closed before capture")
    return system_data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("ports", nargs="*", choices=sorted(PORTS))
    parser.add_argument("--out-dir", default="/tmp/exudyn_port_captures")
    parser.add_argument("--frames", type=int, default=500)
    parser.add_argument("--step", type=float, default=1e-3)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    selected = args.ports or sorted(PORTS)
    for port in selected:
        capture_port(port, out_dir, args.frames, args.step)


if __name__ == "__main__":
    sys.exit(main())
