# EXUDYN-to-PyChrono Porting Workspace

This folder is a staged effort to reproduce EXUDYN examples in PyChrono where
there is a practical modeling equivalent.

Source reference:

- EXUDYN repository: https://github.com/jgerstmayr/EXUDYN
- Source folder inventoried recursively: `main/pythonDev`

## Run The Ports

From the PyChrono examples repository root:

```bash
conda run -n chrono python codex/exudyn_ports/ports/pytest_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mass_point_force.py
conda run -n chrono python codex/exudyn_ports/ports/spring_pendulum.py
conda run -n chrono python codex/exudyn_ports/ports/newtons_cradle_restitution.py
conda run -n chrono python codex/exudyn_ports/ports/n_mass_oscillator.py
conda run -n chrono python codex/exudyn_ports/ports/slider_crank.py
conda run -n chrono python codex/exudyn_ports/ports/double_pendulum_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/revolute_joint_chain.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/prismatic_joint_chain.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/cartesian_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/coordinate_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/three_springs_distance.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_with_constraints.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_masspoint_grid.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/symbolic_user_function_masses.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/sparse_matrix_spring_damper_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_user_function_numba_jit.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_mass_friction.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/lugre_friction_ode1.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/lugre_friction_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/cartesian_spring_damper_user_function.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_mass_user_function.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/load_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/symbolic_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/pendulum_friction.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_pendulum.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/distance_constraint_pendulum.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/distance_sensor.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/laser_scanner_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mobile_mecanum_wheel_robot_with_lidar.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_mechanism_3d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_kinematic_tree_gravity.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_kinematic_tree_joint_control.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_kinematic_tree_load_dep.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_kinematic_tree_robot.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_kinematic_tree_uf.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/particles_bowl.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/particles_silo.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/gyro_stability.py --no-vis --duration 2.0
conda run -n chrono python codex/exudyn_ports/ports/kinematic_tree_pendulum.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/kinematic_tree_and_mbs.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/kinematic_tree_and_mbs_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/kinematic_tree_constraint_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/kinematic_tree_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_cartesian_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_distance_constraint.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_revolute_z.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/particles_3d_box.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rolling_disc.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rolling_disc_penalty_two_wheeler.py --no-vis --duration 0.25
conda run -n chrono python codex/exudyn_ports/ports/revolute_prismatic_joint_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rotating_table_rolling_disc.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_coordinate_constraint.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_coordinate_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_gravity_orbit.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_linear_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_ancf_thin_plate.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_examples_file_list.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_object_ancf_cable.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_object_ancf_cable_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ale_ancf_pipe.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_ale_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/finite_segment_method.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/fixed_fixed_ancf_ale_discrete_masses.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/fixed_fixed_ancf_ale_discrete_masses_postprocessing.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/all_tests_convergence_parameter_variation.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/all_tests_moving_mass_factor.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ancf_belt_drive.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_belt_drive_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/belt_drive_ale.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_cable_2d_user_function.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_contact_circle.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_contact_circle_2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_contact_circle_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_contact_friction_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_general_contact_circle.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_cantilever_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_cantilever_test_dyn.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_test_halfcircle.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_tests_2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_rotating_cable_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_moving_rigidbody.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_moving_rigidbody_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_sliding_joint_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_sliding_joint_2d_rigid.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_sliding_and_ale_joint_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/acnf_sliding_and_ale_joint_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_switching_sliding_joint_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_output_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_cable_cantilevered.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_beam_3d_eig_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_beam_3d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_beam_eig_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ancf_beam_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/flexible_pendulum_ancf.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/beam_tutorial.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/pendulum_geom_exact_beam_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/pendulum_geom_exact_beam_2d_simple.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/l_shape_geom_exact_beam_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/geometrically_exact_beam_2d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/geometrically_exact_beam_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/geometrically_exact_beam_3d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/grid_geom_exact_beam_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/manual_explicit_integrator.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_object_kinematic_tree.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/marker_super_element_position.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_generic_ode1.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_generic_ode2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_generic_ode2_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/generic_ode2_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_rigid_body_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_torsional_spring_damper.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/particles_3d_dense.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/particle_clusters.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_load_mass_proportional.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_mass_point.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_mass_point_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_rigid_body_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_mass_1d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mini_rotational_mass_1d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/basic_tutorial_2024.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_tutorial.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/parameter_variation_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/minimize_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/genetic_optimization_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/genetic_optimization_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/genetic_optimization_slider_crank.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/shape_optimization.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/compute_sensitivities_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_test2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_reduced_order_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_reduced_order_show_modes.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/abaqus_import_test.py --no-vis --duration 0.005
conda run -n chrono python codex/exudyn_ports/ports/compare_abaqus_ansys_rotor_eigenfrequencies.py --no-vis --duration 0.2
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_reduced_order_accelerations.py --no-vis --duration 0.001
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_reduced_order_stress_modes_test.py --no-vis --duration 0.002
conda run -n chrono python codex/exudyn_ports/ports/super_element_rigid_joint_test.py --no-vis --duration 0.005
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_convergence_test_beam.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_convergence_test_hinge.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/cms_example_course.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/netgen_stl_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/object_ffrf_reduced_order_netgen.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_cms_tutorial.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_craig_bampton.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_cms_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_linear_fem.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_postprocessing_stresses.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_geometry.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_occ_geometry.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_modal_analysis.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_ffrf.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/pendulum_verify.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_flexible.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/acf_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_crankshaft_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/ngsolve_piston_engine.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/performance_multithreading_ng.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/lie_group_integration_unit_tests.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/delete_items_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/interface_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/main_system_extensions_tests.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/main_system_user_functions_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/matrix_container_test.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/model_unit_tests.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/perf_3d_rigid_bodies.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/perf_object_ffrf_reduced_order.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/perf_rigid_pendulum.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/perf_spring_damper_explicit.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/perf_spring_damper_user_function.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/pickle_copy_mbs.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/run_performance_tests.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/run_test_examples.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/run_test_suite.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/run_test_suite_ref_sol.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/run_unit_tests.py --no-vis --duration 0.5
conda run -n chrono python codex/exudyn_ports/ports/linear_fem_generic_ode2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/linear_fem_generic_ode2_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/pendulum_iftomm_benchmark.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/n_mass_oscillator_eigenmodes.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/create_kinematic_tree_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/connector_gravity_system.py --no-vis --duration 100000 --step 1000
conda run -n chrono python codex/exudyn_ports/ports/spring_damper_tutorial_new.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/velocity_verlet_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/connector_rigid_body_spring_damper_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/heavy_top.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_spheres.py --no-vis --duration 0.03 --count 128
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_tutorial.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_tutorial_2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_point_mechanism.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/four_bar_iftomm.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_cylinder.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_tutorial_3.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_tutorial_3_markers.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rolling_coin_penalty.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_cylinder_trigs.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_implicit_1.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/slidercrank_with_mass_spring.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_3d_spring_chain.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_3d_benchmark.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_3d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_3d_with_ancf_belt_drive.py --no-vis --duration 0.8
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_3d_with_ancf_belt_drive2.py --no-vis --duration 0.8
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_cms_acme.py --no-vis --duration 0.05
conda run -n chrono python codex/exudyn_ports/ports/publication_slider_crank_cms_acme.py --no-vis --duration 0.05
conda run -n chrono python codex/exudyn_ports/ports/rolling_coin.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rolling_disc_tangential_forces.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/cam_follower_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ball_bearing_model.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/universal_joint.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/bungee_jump.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/tippe_top.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/piston_engine.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/multi_mbs_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/simple_4link_pendulum_bing.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/switching_constraints_pendulum.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/laval_rotor_2d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_rotor_3d_basic_behaviour.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/flexible_rotor_3d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_rotor_3d_fwbw.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_rotor_3d_nutation.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_rotor_3d_runup.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/ball_bearing_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/roller_bearing_model.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/graphics_data_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/stiff_flyball_governor2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/stiff_flyball_governor_kt.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/stiff_flyball_governor.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/bicycle_iftomm_benchmark.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/bicycle_iftomm_marker_based_joints.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/reeving_system.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/reeving_system_springs_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/belt_drive_reeving_system.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/reeving_system_open.py --no-vis --duration 0.8
conda run -n chrono python codex/exudyn_ports/ports/crane_reeving_system.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/chain_drive_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/springs_deactivate_connectors.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_spring_damper_intrinsic.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/spherical_joint_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/coordinate_vector_constraint.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/coordinate_vector_constraint_generic_ode2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_2d_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/taskmanager_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_com_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_as_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/rigid_body_imu_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/joint_args_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/generic_joint_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/double_pendulum_2d_control.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_sphere_sphere_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_coordinate_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_curve_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/post_newton_step_contact_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_sphere_sphere_eapm.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_curve_polynomial.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/contact_curve_with_long_curve.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/coordinate_spring_damper_ext.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/compare_full_modified_newton.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_implicit_2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/general_contact_friction_tests.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/sphere_triangle_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/sphere_triangle_test2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/create_sphere_quad_contact.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/create_sphere_quad_contact2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/create_sphere_triangle_contact.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/involute_gear_graphics.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/inverse_kinematics_numerical_example.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/stl_file_import.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/x_exudyn_config_special.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/solution_viewer_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/solution_viewer_multiple_simulations.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/chatgpt_update.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/chatgpt_update2.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/convex_contact_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/complex_eigenvalues_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/hydraulic_actuator_simple_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/hydraulic_actuator_2arms.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/hydraulics_user_function.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/hydraulic_actuator_static_initialization.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/bricard_mechanism.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/car_rolling_disc_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/mecanum_wheel_rolling_disc_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/drive_train_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/right_angle_frame.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/explicit_lie_group_integrator_python_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/explicit_lie_group_integrator_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/explicit_lie_group_mbs_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/create_functions_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/relative_rotation_translation_mechanism.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/belt_drives_comparison.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/legged_robot.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/reinforcement_learning_robot.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/spot_model.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/spot_reinforcement_learning.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/human_robot_interaction.py --no-vis --duration 0.6
conda run -n chrono python codex/exudyn_ports/ports/test_gym_cartpole.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/test_gym_cartpole_env.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/test_gym_cartpole_env_slow.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/test_gym_double_pendulum.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/test_gym_double_pendulum_env.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/openai_gym_interface_test.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/openai_gym_triple_pendulum.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/openai_gym_nlink_continuous.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/openai_gym_nlink_advanced.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/tcpip_client_test.py --no-vis --duration 1.5
conda run -n chrono python codex/exudyn_ports/ports/tcpip_server_test.py --no-vis --duration 1.5
conda run -n chrono python codex/exudyn_ports/ports/tcpip_exudyn_matlab.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ros_example_mass_point.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ros_mass_point.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ros_example_turtle.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ros_turtle.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/ros_mobile_manipulator.py --no-vis --duration 1.2
conda run -n chrono python codex/exudyn_ports/ports/interactive_tutorial.py --no-vis --duration 0.8
conda run -n chrono python codex/exudyn_ports/ports/simulate_interactively.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/mass_spring_friction_interactive.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/n_mass_oscillator_interactive.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_interactive_limits.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/dispy_parameter_variation_example.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/mpi4py_example.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/multiprocessing_test.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/mouse_interaction_example.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/openvr_engine.py --no-vis --duration 1.0
conda run -n chrono python codex/exudyn_ports/ports/tutorial_neural_network.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/parts_ates_moving.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/scissor_prismatic_revolute_2d.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/slider_crank_floating_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/simulator_coupling_two_mbs.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_inverse_kinematics.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_tsd.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/moving_ground_robot_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_kinematic_tree.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_kinematic_tree_digging.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/serial_robot_urdf.py --no-vis --duration 0.6
conda run -n chrono python codex/exudyn_ports/ports/plot_sensor_examples.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/plot_sensor_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/sensor_user_function_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/symbolic_module_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/solver_functions_test_eigenvalues.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/compute_ode2_eigenvalues_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/compute_ode2_ae_eigenvalues_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/solver_explicit_ode1_ode2_test.py --no-vis
conda run -n chrono python codex/exudyn_ports/ports/test_hdf5_load_save.py --no-vis
```

The newer ports accept `--no-vis` for headless verification and can be run
without opening an Irrlicht window.

The particle ports default to bounded particle counts so they remain practical
for interactive PyChrono visualization. Use `--count` to scale them up for
heavier contact tests. `general_contact_spheres.py` also supports
`--source-count` for the 500-sphere EXUDYN test scale.

The rolling-disc ports use PyChrono cylinder contact with high-friction
materials as a native contact analogue for EXUDYN's rolling-disc connectors.
The mecanum-wheel port keeps the EXUDYN wheel-speed controller and diagonal
roller geometry; Chrono contact is supplemented with a chassis drive force
because Chrono core does not expose EXUDYN's rolling-disc friction-angle
connector.
The robotics-helper and RL examples that depend on external URDF/STL/HDF5
assets or stable-baselines training are represented as deterministic PyChrono
replays: UR5/PUMA/quadruped/differential-drive bodies remain visible, source
state/action dimensions and trajectories are preserved, and RL targets,
actions, contact markers, and reward proxies are rendered explicitly.
The Gym cart-pole and double-pendulum examples keep the source environment
geometry, step-update timing, observation/action spaces, force mapping,
thresholds, reward/done diagnostics, and visible cart/link bodies; stable-
baselines training is shown as deterministic environment replay.
The OpenAI n-link pendulum examples extend this with source nLinks,
continuous/discrete action scaling, force limits, threshold factors, reward
shaping, tip-disturbance cues where present, and visible kinematic-tree style
cart/link/joint replays.
The TCP/IP examples are replayed without opening sockets or MATLAB/Simulink,
but preserve the source packet formats, loopback host/port, checksum/ack path,
send/receive vector sizes, 0.01s MATLAB sample timing, visible double-pendulum
bodies, and a spiral visual for the hidden coordinate spring-damper channel.
The ROS examples are replayed without ROS1/rospy/roscore runtime dependencies;
they keep the source node names, topic subscriptions/publications, realtime
step intent, mass/turtle/KAIROS/UR5 geometry, state-machine channels, and use
visible coil/spiral spring-damper cues for connectors hidden in the EXUDYN
visualization.
The interactive examples are replayed without Tk/InteractiveDialog dependency;
their source sliders/radio buttons are represented by live control bars, and
the associated oscillator, friction, n-mass, and PUMA scenes keep visible
body/spring/limit/load cues.
The dispy, MPI, multiprocessing, mouse, and OpenVR examples are replayed
without their external runtimes; they preserve the source task counts,
parameter grids, worker/rank topology, mouse-drag activation, and VR engine
geometry as visible deterministic scenes.
The convex-contact port uses a Chrono SMC contact proxy for robust dynamics
and a polynomial solid-of-revolution mesh visual attached to the same roller
body so the rendered shape matches the EXUDYN convex roll.
The complex-eigenvalues port reproduces the three oscillator scenes and prints
analytic/scene metrics because this environment does not expose EXUDYN's ODE2
complex-eigenvalue solver through Chrono.
The relative-rotation/translation mechanism is reproduced as a kinematic replay
of the EXUDYN coordinate-constraint relations because Chrono core does not
provide equivalent relative-coordinate marker algebra.
The rolling coin penalty port uses Chrono NSC contact for a more robust local
thin-coin simulation while preserving the EXUDYN rolling-contact intent.
The ideal rolling coin port is scripted onto the EXUDYN rolling trajectory
because Chrono core does not expose EXUDYN's ideal rolling-disc joint and the
1 mm contact coin is too fragile for a full 0.5 s verification run.
The ball-bearing port uses explicit kinematic bearing bodies and visuals for
the shaft, rings, cages, and balls instead of EXUDYN's specialized bearing
contact helper.
The bungee-jump port approximates EXUDYN's ANCF cable with a PyChrono
mass-spring cable chain and explicit spring-coil visuals for each segment.
The two flyball-governor ports distinguish the ideal-joint and compliant-joint
EXUDYN variants; the compliant version uses Chrono bushings plus explicit coil
and rotational-spring visuals at the spring-damper connections.
The piston-engine port keeps EXUDYN's boxer-four geometry and phasing but uses
kinematic crank/conrod/piston updates for robust visual and balance checks.
The switching-constraints pendulum uses Chrono lock constraints that are
disabled at the same mass-release and support-release times as the EXUDYN
example.
The Laval-rotor ports use Chrono Cartesian bushings for the physical bearing
spring-dampers and explicit TSDA coil visuals for rendered inspection. The
runup port defaults to a shorter practical run; use `--duration 200 --step
0.005` for the EXUDYN source time scale.
The bearing contact examples are represented with explicit visible races,
shafts, cages, and rolling elements because EXUDYN's specialized bearing and
sphere-torus contact helpers are not directly mirrored by a PyChrono helper in
this environment.
The stiff flyball governor uses Chrono revolute/prismatic joints and physical
TSDA spring-dampers with explicit coil visuals between the slider and rods.
The spring-deactivation grid uses real Chrono TSDA springs, deactivates
overloaded connectors at the same chunk boundaries as the EXUDYN example, and
dims the corresponding coil visuals.
The rigid-body spring-damper intrinsic test uses Chrono six-DOF bushings for
the connector compliance and explicit zero-force TSDA coils for inspection of
each connector endpoint pair.
The spherical-joint and coordinate-vector constraint tests use Chrono's native
point-line, spherical, and distance constraints with explicit body and connector
visuals for screenshot verification.
The rigid-body 2D COM test uses three visible Chrono pendulum rows with bushing
support compliance and explicit support coils. The controlled double pendulum
uses Chrono angle motors for the EXUDYN controller's desired joint trajectories.
The contact-coordinate and sphere-sphere tests use Chrono SMC contact with
explicit visible fixed and moving contact bodies.
The post-Newton contact-stop test is represented with the same Chrono SMC
sphere-floor contact at the lower source stiffness. The adhesive
sphere-sphere test uses Chrono SMC adhesion and a visible TSDA drive spring for
the source loading/unloading cycle.
The IFToMM bicycle benchmark uses Chrono wheel/fork/frame revolute joints,
high-friction wheel contact, and wheel-center plane constraints to approximate
EXUDYN's ideal rolling-disc connectors over the full 5 s benchmark duration.
The marker-based bicycle variant uses the same geometry but initializes the
wheel and steering joints from explicit body-local marker frames.
The reeving and belt-drive examples keep the EXUDYN pulley geometry and drive
timing, but use explicit kinematic rope/belt visuals instead of the full ANCF
cable-contact solver so the PyChrono scene remains robust and inspectable.
The open reeving example extends this with a non-closed cable path, visible end
weights, and the source PTP pulley drive. The belt-driven slider-crank examples
combine the moving ANCF belt replay with visible crank/rod/slider bodies and
native/fallback coil visuals for the bearing spring-dampers.
The ACME slider-crank CMS examples are represented as modal replays with mesh
node clouds, super-element joint markers, piston guide motion, and the
CMS-vs-FullFFRF plot families rendered as fixed chart curves.
The Abaqus import and reduced-order FFRF test ports use explicit block/rotor
mesh replays, source sensor/frequency diagnostics, stress contour rings, and
native/fallback support coil springs where the EXUDYN model used elastic
connectors.
The ANCF/ALE publication ports keep the fixed-fixed beam parameters, ALE flow,
moving discrete masses, convergence/eigenvalue/postprocessing curves, and
source diagnostics as visual replays. The finite-segment method port renders
all 64 rigid segment bodies and a spiral/native rotational spring visual at
each internal coordinate-spring joint.

## Visual Checks

The spring visualization pattern follows the stock PyChrono examples such as
`mbs/misc/spring.py`: create a `ChLinkTSDA`, then attach
`chrono.ChVisualShapeSpring(...)` to the link.

Some WSL/OpenGL fallback runs do not display Chrono's link-attached
`ChVisualShapeSpring` coils even though the stock PyChrono spring examples use
that API. Spring ports still attach the standard Chrono spring visual to each
`ChLinkTSDA`, and they also add a small PyChrono visual helper that renders the
same endpoints as a helical line so screenshots show an actual spring coil.

The MiniExample Cartesian spring-damper uses a Chrono bushing for the physical
Cartesian spring and an offset zero-force coil for visual inspection.
The 3D rigid-body spring chain follows the same pattern: Chrono bushings carry
the Cartesian stiffness/damping, and explicit zero-force coils make the springs
inspectable in rendered screenshots.
Other coordinate/torsional MiniExample springs use the same approach when the
physical deflection is too small for Chrono's built-in link visual to be
inspectable in screenshots.
The eigenmode port computes the 12-mass spring-chain eigenpairs directly from
the mass/stiffness matrices and uses PyChrono bodies and spring visuals to
animate selected mode shapes.
The 1D MiniExamples are represented with the closest PyChrono primitives:
prismatic rigid-body motion for translational `Mass1D`, and `ChShaft` for
rotational `Rotor1D`.
The drivetrain test keeps its two elastic crank supports as native
`ChVisualShapeSpring` coils, with the same fallback helical visual used for
captured screenshots.

Capture the currently headless-testable ports with:

```bash
conda run -n chrono python codex/exudyn_ports/tools/capture_visual_ports.py --out-dir /tmp/exudyn_port_captures
```

## What "Reproduce" Means Here

These are PyChrono-native reproductions of the model intent, not mechanical
line-by-line translations of EXUDYN Python code. The two packages have different
modeling APIs and different coverage:

- Direct: rigid bodies, joints, constraints, springs, dampers, motors, gravity,
  basic contact, particle-like rigid-body scenes.
- Partial: flexible beams, ANCF/ALE, generic ODE objects, user functions,
  controllers, sensors, hydraulics, optimization examples.
- Not direct: NGsolve/FEM import workflows, EXUDYN test-suite plumbing, ROS,
  OpenAI Gym, TCP/IP examples, renderer-specific examples.

## Files

- `catalog/exudyn_port_inventory.csv`: machine-readable classification.
- `catalog/exudyn_port_inventory.md`: human-readable classification summary.
- `MAPPING.md`: current port table and next-batch candidates.
- `ports/`: runnable PyChrono ports started from high-value direct examples.
- `ports/visual_helpers.py`: shared spring/distance visualization helpers for
  rendered verification.
- `tools/capture_visual_ports.py`: opens selected visual ports and captures X11
  screenshots for visual inspection.
- `tools/build_inventory.py`: regenerates the inventory from a local EXUDYN
  checkout.

To regenerate the inventory after refreshing EXUDYN:

```bash
EXUDYN_ROOT=/tmp/EXUDYN conda run -n chrono python codex/exudyn_ports/tools/build_inventory.py
```

Current inventory size:

- Direct PyChrono candidates: 140
- Partial PyChrono candidates: 138
- Not direct / integration-specific: 62
- Manual review: 4
