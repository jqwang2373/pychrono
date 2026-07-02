# Genesis-to-PyChrono Inventory

- Genesis repo: `external/genesis-world`
- Genesis commit: `616b583ef222bb4eb7b95782126d3e4003dc9b70`
- Example files scanned: `116`

## Category Counts

| category | count |
|---|---:|
| `IPC_Solver` | 4 |
| `collision` | 3 |
| `coupling` | 11 |
| `drone` | 7 |
| `gui` | 1 |
| `kinematic` | 1 |
| `locomotion` | 4 |
| `manipulation` | 4 |
| `rendering` | 4 |
| `rigid` | 31 |
| `root` | 9 |
| `sap_coupling` | 4 |
| `sensors` | 9 |
| `speed_benchmark` | 3 |
| `tutorials` | 18 |
| `usd` | 1 |
| `viewer_plugin` | 2 |

## Portability Counts

| portability | count |
|---|---:|
| `direct` | 14 |
| `direct_or_partial` | 10 |
| `partial` | 63 |
| `review` | 2 |
| `surrogate` | 27 |

## Conversion Actions

| action | count |
|---|---:|
| `drone_force_dynamics_port` | 7 |
| `manual_source_card_first` | 2 |
| `mjcf_semantic_robot_port` | 39 |
| `rigid_contact_dynamics_port` | 14 |
| `semantic_surrogate_port` | 27 |
| `sensor_diagnostic_port` | 9 |
| `urdf_import_or_semantic_port` | 14 |
| `visual_scene_port` | 4 |

## Example-Level Plan

| id | source | portability | action | gate |
|---|---|---|---|---|
| `IPC_Solver__ipc_momentum` | `examples/IPC_Solver/ipc_momentum.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `IPC_Solver__ipc_objects_falling` | `examples/IPC_Solver/ipc_objects_falling.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `IPC_Solver__ipc_robot_cloth_teleop` | `examples/IPC_Solver/ipc_robot_cloth_teleop.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `IPC_Solver__ipc_robot_grasp_cube` | `examples/IPC_Solver/ipc_robot_grasp_cube.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `collision__contype` | `examples/collision/contype.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `collision__pyramid` | `examples/collision/pyramid.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `collision__tower` | `examples/collision/tower.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `coupling__cloth_attached_to_rigid` | `examples/coupling/cloth_attached_to_rigid.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__cloth_on_rigid` | `examples/coupling/cloth_on_rigid.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__cut_dragon` | `examples/coupling/cut_dragon.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__fem_cube_linked_with_arm` | `examples/coupling/fem_cube_linked_with_arm.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__flush_cubes` | `examples/coupling/flush_cubes.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__grasp_soft_cube` | `examples/coupling/grasp_soft_cube.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__rigid_mpm_attachment` | `examples/coupling/rigid_mpm_attachment.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__sand_wheel` | `examples/coupling/sand_wheel.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__sph_mpm` | `examples/coupling/sph_mpm.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__sph_rigid` | `examples/coupling/sph_rigid.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `coupling__water_wheel` | `examples/coupling/water_wheel.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `ddp_multi_gpu` | `examples/ddp_multi_gpu.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `differentiable_push` | `examples/differentiable_push.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `drone__fly` | `examples/drone/fly.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__fly_route` | `examples/drone/fly_route.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__hover_env` | `examples/drone/hover_env.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__hover_eval` | `examples/drone/hover_eval.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__hover_train` | `examples/drone/hover_train.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__interactive_drone` | `examples/drone/interactive_drone.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `drone__quadcopter_controller` | `examples/drone/quadcopter_controller.py` | `partial` | `drone_force_dynamics_port` | `static_plus_headless_dynamics_gate` |
| `elastic_dragon` | `examples/elastic_dragon.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `fem_hard_and_soft_constraint` | `examples/fem_hard_and_soft_constraint.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `gui__imgui_joint_control` | `examples/gui/imgui_joint_control.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `hibernation` | `examples/hibernation.py` | `partial` | `visual_scene_port` | `static_plus_headless_visual_gate` |
| `keyboard_teleop` | `examples/keyboard_teleop.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `kinematic__go2_kinematic` | `examples/kinematic/go2_kinematic.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `locomotion__go2_backflip` | `examples/locomotion/go2_backflip.py` | `partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `locomotion__go2_env` | `examples/locomotion/go2_env.py` | `partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `locomotion__go2_eval` | `examples/locomotion/go2_eval.py` | `partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `locomotion__go2_train` | `examples/locomotion/go2_train.py` | `partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `manipulation__behavior_cloning` | `examples/manipulation/behavior_cloning.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `manipulation__grasp_env` | `examples/manipulation/grasp_env.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `manipulation__grasp_eval` | `examples/manipulation/grasp_eval.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `manipulation__grasp_train` | `examples/manipulation/grasp_train.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `pbd_liquid` | `examples/pbd_liquid.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `render_async` | `examples/render_async.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rendering__demo` | `examples/rendering/demo.py` | `partial` | `visual_scene_port` | `static_plus_headless_visual_gate` |
| `rendering__follow_entity` | `examples/rendering/follow_entity.py` | `partial` | `visual_scene_port` | `static_plus_headless_visual_gate` |
| `rendering__moving_camera` | `examples/rendering/moving_camera.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rendering__speed_test` | `examples/rendering/speed_test.py` | `partial` | `visual_scene_port` | `static_plus_headless_visual_gate` |
| `rigid__accelerometer_duck` | `examples/rigid/accelerometer_duck.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__accelerometer_franka` | `examples/rigid/accelerometer_franka.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__apply_external_force_torque` | `examples/rigid/apply_external_force_torque.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__authored_decomp` | `examples/rigid/authored_decomp.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `rigid__bolt_nut_self_screw` | `examples/rigid/bolt_nut_self_screw.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__closed_loop` | `examples/rigid/closed_loop.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__control_franka` | `examples/rigid/control_franka.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__control_mesh` | `examples/rigid/control_mesh.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__convex_decomposition` | `examples/rigid/convex_decomposition.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__diffik_controller` | `examples/rigid/diffik_controller.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__domain_randomization` | `examples/rigid/domain_randomization.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `rigid__franka_cube` | `examples/rigid/franka_cube.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__grasp_bottle` | `examples/rigid/grasp_bottle.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__gravity_compensation` | `examples/rigid/gravity_compensation.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__heterogeneous_simulation` | `examples/rigid/heterogeneous_simulation.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__ik_custom_chain` | `examples/rigid/ik_custom_chain.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `rigid__ik_duck` | `examples/rigid/ik_duck.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__ik_franka` | `examples/rigid/ik_franka.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__ik_franka_batched` | `examples/rigid/ik_franka_batched.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__ik_shadow_hand` | `examples/rigid/ik_shadow_hand.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `rigid__merge_entities` | `examples/rigid/merge_entities.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__multi_gpu` | `examples/rigid/multi_gpu.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__nonconvex_mesh` | `examples/rigid/nonconvex_mesh.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__set_phys_attr` | `examples/rigid/set_phys_attr.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__single_franka` | `examples/rigid/single_franka.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__single_franka_batch_render` | `examples/rigid/single_franka_batch_render.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__single_franka_envs` | `examples/rigid/single_franka_envs.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__suction_cup` | `examples/rigid/suction_cup.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `rigid__terrain_from_mesh` | `examples/rigid/terrain_from_mesh.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__terrain_height_field` | `examples/rigid/terrain_height_field.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `rigid__terrain_subterrain` | `examples/rigid/terrain_subterrain.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `sap_coupling__fem_fixed_constraint` | `examples/sap_coupling/fem_fixed_constraint.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `sap_coupling__fem_sphere_and_cube` | `examples/sap_coupling/fem_sphere_and_cube.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `sap_coupling__franka_grasp_fem_sphere` | `examples/sap_coupling/franka_grasp_fem_sphere.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `sap_coupling__franka_grasp_rigid_cube` | `examples/sap_coupling/franka_grasp_rigid_cube.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `sensors__camera_as_sensor` | `examples/sensors/camera_as_sensor.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__contact_force_go2` | `examples/sensors/contact_force_go2.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__depth_camera_custom_vverts` | `examples/sensors/depth_camera_custom_vverts.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__imu_franka` | `examples/sensors/imu_franka.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__lidar_teleop` | `examples/sensors/lidar_teleop.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__surface_distance_shadowhand` | `examples/sensors/surface_distance_shadowhand.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__tactile_franka` | `examples/sensors/tactile_franka.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__tactile_sandbox` | `examples/sensors/tactile_sandbox.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `sensors__temperature_grid` | `examples/sensors/temperature_grid.py` | `partial` | `sensor_diagnostic_port` | `static_plus_headless_sensor_gate` |
| `smoke` | `examples/smoke.py` | `review` | `manual_source_card_first` | `static_catalog_gate` |
| `speed_benchmark__anymal_c` | `examples/speed_benchmark/anymal_c.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `speed_benchmark__franka` | `examples/speed_benchmark/franka.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `speed_benchmark__timers` | `examples/speed_benchmark/timers.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `tutorials__IK_motion_planning_grasp` | `examples/tutorials/IK_motion_planning_grasp.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__advanced_IK_multilink` | `examples/tutorials/advanced_IK_multilink.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__advanced_hybrid_robot` | `examples/tutorials/advanced_hybrid_robot.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__advanced_muscle` | `examples/tutorials/advanced_muscle.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__advanced_worm` | `examples/tutorials/advanced_worm.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__batched_IK` | `examples/tutorials/batched_IK.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__control_your_robot` | `examples/tutorials/control_your_robot.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__draw_debug` | `examples/tutorials/draw_debug.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
| `tutorials__entity_name` | `examples/tutorials/entity_name.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `tutorials__hello_genesis` | `examples/tutorials/hello_genesis.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__interactive_debugging` | `examples/tutorials/interactive_debugging.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__mpm` | `examples/tutorials/mpm.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__parallel_simulation` | `examples/tutorials/parallel_simulation.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__pbd_cloth` | `examples/tutorials/pbd_cloth.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__position_control_comparison` | `examples/tutorials/position_control_comparison.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__selecting_rendered_envs` | `examples/tutorials/selecting_rendered_envs.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `tutorials__sph_liquid` | `examples/tutorials/sph_liquid.py` | `surrogate` | `semantic_surrogate_port` | `static_plus_headless_surrogate_gate` |
| `tutorials__visualization` | `examples/tutorials/visualization.py` | `partial` | `mjcf_semantic_robot_port` | `static_plus_headless_robot_gate` |
| `usd__import_stage` | `examples/usd/import_stage.py` | `review` | `manual_source_card_first` | `static_catalog_gate` |
| `viewer_plugin__mesh_point_selector` | `examples/viewer_plugin/mesh_point_selector.py` | `direct_or_partial` | `urdf_import_or_semantic_port` | `static_plus_headless_robot_gate` |
| `viewer_plugin__mouse_interaction` | `examples/viewer_plugin/mouse_interaction.py` | `direct` | `rigid_contact_dynamics_port` | `static_plus_headless_contact_gate` |
