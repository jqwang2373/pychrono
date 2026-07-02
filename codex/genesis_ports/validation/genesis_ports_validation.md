# Genesis Ports Validation Report

- Records validated: `116`
- Duration per record: `0.01`
- Step size: `0.001`
- Passed: `116`
- Failed: `0`

## Status By Action

| action | pass | fail |
|---|---:|---:|
| `drone_force_dynamics_port` | 7 | 0 |
| `manual_source_card_first` | 2 | 0 |
| `mjcf_semantic_robot_port` | 39 | 0 |
| `rigid_contact_dynamics_port` | 14 | 0 |
| `semantic_surrogate_port` | 27 | 0 |
| `sensor_diagnostic_port` | 9 | 0 |
| `urdf_import_or_semantic_port` | 14 | 0 |
| `visual_scene_port` | 4 | 0 |

## Record Results

| id | source | action | mode | bodies | status | message |
|---|---|---|---|---:|---|---|
| `IPC_Solver__ipc_momentum` | `examples/IPC_Solver/ipc_momentum.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `IPC_Solver__ipc_objects_falling` | `examples/IPC_Solver/ipc_objects_falling.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `IPC_Solver__ipc_robot_cloth_teleop` | `examples/IPC_Solver/ipc_robot_cloth_teleop.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 25 | `pass` | headless build/step gate passed |
| `IPC_Solver__ipc_robot_grasp_cube` | `examples/IPC_Solver/ipc_robot_grasp_cube.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `collision__contype` | `examples/collision/contype.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `collision__pyramid` | `examples/collision/pyramid.py` | `rigid_contact_dynamics_port` | `rigid_pyramid` | 16 | `pass` | headless build/step gate passed |
| `collision__tower` | `examples/collision/tower.py` | `rigid_contact_dynamics_port` | `rigid_tower` | 13 | `pass` | headless build/step gate passed |
| `coupling__cloth_attached_to_rigid` | `examples/coupling/cloth_attached_to_rigid.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 25 | `pass` | headless build/step gate passed |
| `coupling__cloth_on_rigid` | `examples/coupling/cloth_on_rigid.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 25 | `pass` | headless build/step gate passed |
| `coupling__cut_dragon` | `examples/coupling/cut_dragon.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__fem_cube_linked_with_arm` | `examples/coupling/fem_cube_linked_with_arm.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__flush_cubes` | `examples/coupling/flush_cubes.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__grasp_soft_cube` | `examples/coupling/grasp_soft_cube.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__rigid_mpm_attachment` | `examples/coupling/rigid_mpm_attachment.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__sand_wheel` | `examples/coupling/sand_wheel.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `coupling__sph_mpm` | `examples/coupling/sph_mpm.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 22 | `pass` | headless build/step gate passed |
| `coupling__sph_rigid` | `examples/coupling/sph_rigid.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 22 | `pass` | headless build/step gate passed |
| `coupling__water_wheel` | `examples/coupling/water_wheel.py` | `urdf_import_or_semantic_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `ddp_multi_gpu` | `examples/ddp_multi_gpu.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `differentiable_push` | `examples/differentiable_push.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `drone__fly` | `examples/drone/fly.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__fly_route` | `examples/drone/fly_route.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__hover_env` | `examples/drone/hover_env.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__hover_eval` | `examples/drone/hover_eval.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__hover_train` | `examples/drone/hover_train.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__interactive_drone` | `examples/drone/interactive_drone.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `drone__quadcopter_controller` | `examples/drone/quadcopter_controller.py` | `drone_force_dynamics_port` | `drone_force_dynamics` | 11 | `pass` | headless build/step gate passed |
| `elastic_dragon` | `examples/elastic_dragon.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `fem_hard_and_soft_constraint` | `examples/fem_hard_and_soft_constraint.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `gui__imgui_joint_control` | `examples/gui/imgui_joint_control.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `hibernation` | `examples/hibernation.py` | `visual_scene_port` | `visual_scene_physics_proxy` | 4 | `pass` | headless build/step gate passed |
| `keyboard_teleop` | `examples/keyboard_teleop.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `kinematic__go2_kinematic` | `examples/kinematic/go2_kinematic.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `locomotion__go2_backflip` | `examples/locomotion/go2_backflip.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `locomotion__go2_env` | `examples/locomotion/go2_env.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `locomotion__go2_eval` | `examples/locomotion/go2_eval.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `locomotion__go2_train` | `examples/locomotion/go2_train.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `manipulation__behavior_cloning` | `examples/manipulation/behavior_cloning.py` | `mjcf_semantic_robot_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `manipulation__grasp_env` | `examples/manipulation/grasp_env.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `manipulation__grasp_eval` | `examples/manipulation/grasp_eval.py` | `mjcf_semantic_robot_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `manipulation__grasp_train` | `examples/manipulation/grasp_train.py` | `mjcf_semantic_robot_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `pbd_liquid` | `examples/pbd_liquid.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 25 | `pass` | headless build/step gate passed |
| `render_async` | `examples/render_async.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rendering__demo` | `examples/rendering/demo.py` | `visual_scene_port` | `visual_scene_physics_proxy` | 4 | `pass` | headless build/step gate passed |
| `rendering__follow_entity` | `examples/rendering/follow_entity.py` | `visual_scene_port` | `visual_scene_physics_proxy` | 4 | `pass` | headless build/step gate passed |
| `rendering__moving_camera` | `examples/rendering/moving_camera.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rendering__speed_test` | `examples/rendering/speed_test.py` | `visual_scene_port` | `visual_scene_physics_proxy` | 4 | `pass` | headless build/step gate passed |
| `rigid__accelerometer_duck` | `examples/rigid/accelerometer_duck.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__accelerometer_franka` | `examples/rigid/accelerometer_franka.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__apply_external_force_torque` | `examples/rigid/apply_external_force_torque.py` | `rigid_contact_dynamics_port` | `external_force_torque` | 2 | `pass` | headless build/step gate passed |
| `rigid__authored_decomp` | `examples/rigid/authored_decomp.py` | `urdf_import_or_semantic_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `rigid__bolt_nut_self_screw` | `examples/rigid/bolt_nut_self_screw.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__closed_loop` | `examples/rigid/closed_loop.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 13 | `pass` | headless build/step gate passed |
| `rigid__control_franka` | `examples/rigid/control_franka.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__control_mesh` | `examples/rigid/control_mesh.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__convex_decomposition` | `examples/rigid/convex_decomposition.py` | `mjcf_semantic_robot_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `rigid__diffik_controller` | `examples/rigid/diffik_controller.py` | `mjcf_semantic_robot_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `rigid__domain_randomization` | `examples/rigid/domain_randomization.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `rigid__franka_cube` | `examples/rigid/franka_cube.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__grasp_bottle` | `examples/rigid/grasp_bottle.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__gravity_compensation` | `examples/rigid/gravity_compensation.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__heterogeneous_simulation` | `examples/rigid/heterogeneous_simulation.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__ik_custom_chain` | `examples/rigid/ik_custom_chain.py` | `urdf_import_or_semantic_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `rigid__ik_duck` | `examples/rigid/ik_duck.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__ik_franka` | `examples/rigid/ik_franka.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__ik_franka_batched` | `examples/rigid/ik_franka_batched.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__ik_shadow_hand` | `examples/rigid/ik_shadow_hand.py` | `urdf_import_or_semantic_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `rigid__merge_entities` | `examples/rigid/merge_entities.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 10 | `pass` | headless build/step gate passed |
| `rigid__multi_gpu` | `examples/rigid/multi_gpu.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__nonconvex_mesh` | `examples/rigid/nonconvex_mesh.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__set_phys_attr` | `examples/rigid/set_phys_attr.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__single_franka` | `examples/rigid/single_franka.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__single_franka_batch_render` | `examples/rigid/single_franka_batch_render.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__single_franka_envs` | `examples/rigid/single_franka_envs.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__suction_cup` | `examples/rigid/suction_cup.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `rigid__terrain_from_mesh` | `examples/rigid/terrain_from_mesh.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__terrain_height_field` | `examples/rigid/terrain_height_field.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `rigid__terrain_subterrain` | `examples/rigid/terrain_subterrain.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `sap_coupling__fem_fixed_constraint` | `examples/sap_coupling/fem_fixed_constraint.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `sap_coupling__fem_sphere_and_cube` | `examples/sap_coupling/fem_sphere_and_cube.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 22 | `pass` | headless build/step gate passed |
| `sap_coupling__franka_grasp_fem_sphere` | `examples/sap_coupling/franka_grasp_fem_sphere.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 22 | `pass` | headless build/step gate passed |
| `sap_coupling__franka_grasp_rigid_cube` | `examples/sap_coupling/franka_grasp_rigid_cube.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `sensors__camera_as_sensor` | `examples/sensors/camera_as_sensor.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `sensors__contact_force_go2` | `examples/sensors/contact_force_go2.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 22 | `pass` | headless build/step gate passed |
| `sensors__depth_camera_custom_vverts` | `examples/sensors/depth_camera_custom_vverts.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `sensors__imu_franka` | `examples/sensors/imu_franka.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 10 | `pass` | headless build/step gate passed |
| `sensors__lidar_teleop` | `examples/sensors/lidar_teleop.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `sensors__surface_distance_shadowhand` | `examples/sensors/surface_distance_shadowhand.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `sensors__tactile_franka` | `examples/sensors/tactile_franka.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 10 | `pass` | headless build/step gate passed |
| `sensors__tactile_sandbox` | `examples/sensors/tactile_sandbox.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `sensors__temperature_grid` | `examples/sensors/temperature_grid.py` | `sensor_diagnostic_port` | `sensor_diagnostic_proxy` | 4 | `pass` | headless build/step gate passed |
| `smoke` | `examples/smoke.py` | `manual_source_card_first` | `metadata_only_record` | 2 | `pass` | headless build/step gate passed |
| `speed_benchmark__anymal_c` | `examples/speed_benchmark/anymal_c.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `speed_benchmark__franka` | `examples/speed_benchmark/franka.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `speed_benchmark__timers` | `examples/speed_benchmark/timers.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `tutorials__IK_motion_planning_grasp` | `examples/tutorials/IK_motion_planning_grasp.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__advanced_IK_multilink` | `examples/tutorials/advanced_IK_multilink.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__advanced_hybrid_robot` | `examples/tutorials/advanced_hybrid_robot.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `tutorials__advanced_muscle` | `examples/tutorials/advanced_muscle.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `tutorials__advanced_worm` | `examples/tutorials/advanced_worm.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `tutorials__batched_IK` | `examples/tutorials/batched_IK.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__control_your_robot` | `examples/tutorials/control_your_robot.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__draw_debug` | `examples/tutorials/draw_debug.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
| `tutorials__entity_name` | `examples/tutorials/entity_name.py` | `urdf_import_or_semantic_port` | `quadruped_semantic_dynamics` | 22 | `pass` | headless build/step gate passed |
| `tutorials__hello_genesis` | `examples/tutorials/hello_genesis.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__interactive_debugging` | `examples/tutorials/interactive_debugging.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__mpm` | `examples/tutorials/mpm.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 3 | `pass` | headless build/step gate passed |
| `tutorials__parallel_simulation` | `examples/tutorials/parallel_simulation.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__pbd_cloth` | `examples/tutorials/pbd_cloth.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 25 | `pass` | headless build/step gate passed |
| `tutorials__position_control_comparison` | `examples/tutorials/position_control_comparison.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__selecting_rendered_envs` | `examples/tutorials/selecting_rendered_envs.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `tutorials__sph_liquid` | `examples/tutorials/sph_liquid.py` | `semantic_surrogate_port` | `soft_fluid_surrogate` | 22 | `pass` | headless build/step gate passed |
| `tutorials__visualization` | `examples/tutorials/visualization.py` | `mjcf_semantic_robot_port` | `mjcf_asset_kinematic_import` | 59 | `pass` | headless build/step gate passed |
| `usd__import_stage` | `examples/usd/import_stage.py` | `manual_source_card_first` | `metadata_only_record` | 2 | `pass` | headless build/step gate passed |
| `viewer_plugin__mesh_point_selector` | `examples/viewer_plugin/mesh_point_selector.py` | `urdf_import_or_semantic_port` | `serial_robot_semantic_fallback` | 10 | `pass` | headless build/step gate passed |
| `viewer_plugin__mouse_interaction` | `examples/viewer_plugin/mouse_interaction.py` | `rigid_contact_dynamics_port` | `generic_rigid_contact` | 4 | `pass` | headless build/step gate passed |
