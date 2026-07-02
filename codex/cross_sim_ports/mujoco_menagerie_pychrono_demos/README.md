# MuJoCo Menagerie to PyChrono Demo Ports

This folder is generated from the local `external/mujoco_menagerie` checkout.
Each portable entry is a visual/asset import demo: MJCF hierarchy, mesh assets,
materials, poses, and common visual primitives are loaded into PyChrono.
The demos intentionally do not claim full MuJoCo dynamics equivalence for
actuators, tendons, contacts, or sensors.

Motion support is split into two levels. `--motion kinematic` applies a
PyChrono-side forward-kinematics preview over parsed MJCF hinge/slide joints
so articulated meshes visibly move in the Irrlicht scene. Full dynamics
requires a separate mapping of MJCF inertials, joints, constraints, actuators,
contacts, and controllers into Chrono bodies, links, motors, and contact
materials; these visual-import demos do not claim that equivalence.

- Portable demos: 86
- Portable demos with MJCF joints for kinematic preview: 83
- MJCF joint declarations in portable demos: 2013
- Skipped candidates: 3
- Catalog: `catalog/portable_catalog.json`
- Screenshots: `screenshots/`
- Contact sheets: `contact_sheets/`

Run one demo:

```bash
conda run -n chrono python codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py --no-vis --duration 0.05
conda run -n chrono python codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py --motion kinematic --duration 1.2
```

Capture the portable set:

```bash
conda run -n chrono python codex/cross_sim_ports/tools/capture_mujoco_menagerie_pychrono_demos.py
conda run -n chrono python codex/cross_sim_ports/tools/capture_mujoco_menagerie_pychrono_demos.py --motion kinematic
```

## Portable Demos

| Demo | Source XML | Mesh geoms | Primitive geoms |
|---|---|---:|---:|
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/agilex_piper_piper.py` | `external/mujoco_menagerie/agilex_piper/piper.xml` | 77 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/agility_cassie_cassie.py` | `external/mujoco_menagerie/agility_cassie/cassie.xml` | 25 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/aloha_aloha.py` | `external/mujoco_menagerie/aloha/aloha.xml` | 24 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/anybotics_anymal_b_anymal_b.py` | `external/mujoco_menagerie/anybotics_anymal_b/anymal_b.xml` | 92 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/anybotics_anymal_c_anymal_c.py` | `external/mujoco_menagerie/anybotics_anymal_c/anymal_c.xml` | 50 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/apptronik_apollo_apptronik_apollo.py` | `external/mujoco_menagerie/apptronik_apollo/apptronik_apollo.xml` | 52 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/arx_l5_arx_l5.py` | `external/mujoco_menagerie/arx_l5/arx_l5.xml` | 10 | 2 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/berkeley_humanoid_berkeley_humanoid.py` | `external/mujoco_menagerie/berkeley_humanoid/berkeley_humanoid.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/bitcraze_crazyflie_2_cf2.py` | `external/mujoco_menagerie/bitcraze_crazyflie_2/cf2.xml` | 7 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/booster_t1_t1.py` | `external/mujoco_menagerie/booster_t1/t1.xml` | 24 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/boston_dynamics_spot_spot.py` | `external/mujoco_menagerie/boston_dynamics_spot/spot.xml` | 18 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/boston_dynamics_spot_spot_arm.py` | `external/mujoco_menagerie/boston_dynamics_spot/spot_arm.xml` | 30 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/dynamixel_2r_dynamixel_2r.py` | `external/mujoco_menagerie/dynamixel_2r/dynamixel_2r.xml` | 80 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/flexiv_rizon4_flexiv_rizon4.py` | `external/mujoco_menagerie/flexiv_rizon4/flexiv_rizon4.xml` | 14 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/flexiv_rizon4s_flexiv_rizon4s.py` | `external/mujoco_menagerie/flexiv_rizon4s/flexiv_rizon4s.xml` | 14 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/flybody_fruitfly.py` | `external/mujoco_menagerie/flybody/fruitfly.xml` | 85 | 72 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/fourier_n1_n1.py` | `external/mujoco_menagerie/fourier_n1/n1.xml` | 29 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/franka_emika_panda_hand.py` | `external/mujoco_menagerie/franka_emika_panda/hand.xml` | 9 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/franka_emika_panda_panda.py` | `external/mujoco_menagerie/franka_emika_panda/panda.xml` | 58 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/franka_emika_panda_panda_nohand.py` | `external/mujoco_menagerie/franka_emika_panda/panda_nohand.xml` | 49 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/franka_fr3_fr3.py` | `external/mujoco_menagerie/franka_fr3/fr3.xml` | 28 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/franka_fr3_v2_fr3v2.py` | `external/mujoco_menagerie/franka_fr3_v2/fr3v2.xml` | 28 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/google_barkour_v0_barkour_v0.py` | `external/mujoco_menagerie/google_barkour_v0/barkour_v0.xml` | 14 | 15 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/google_barkour_vb_barkour_vb.py` | `external/mujoco_menagerie/google_barkour_vb/barkour_vb.xml` | 25 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/google_robot_robot.py` | `external/mujoco_menagerie/google_robot/robot.xml` | 16 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/hello_robot_stretch_stretch.py` | `external/mujoco_menagerie/hello_robot_stretch/stretch.xml` | 64 | 1 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/hello_robot_stretch_3_stretch.py` | `external/mujoco_menagerie/hello_robot_stretch_3/stretch.xml` | 75 | 1 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/i2rt_yam_yam.py` | `external/mujoco_menagerie/i2rt_yam/yam.xml` | 17 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/iit_softfoot_softfoot.py` | `external/mujoco_menagerie/iit_softfoot/softfoot.xml` | 54 | 95 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/kinova_gen3_gen3.py` | `external/mujoco_menagerie/kinova_gen3/gen3.xml` | 8 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/kuka_iiwa_14_iiwa14.py` | `external/mujoco_menagerie/kuka_iiwa_14/iiwa14.xml` | 15 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/leap_hand_left_hand.py` | `external/mujoco_menagerie/leap_hand/left_hand.xml` | 21 | 67 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/leap_hand_right_hand.py` | `external/mujoco_menagerie/leap_hand/right_hand.xml` | 21 | 67 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/low_cost_robot_arm_low_cost_robot_arm.py` | `external/mujoco_menagerie/low_cost_robot_arm/low_cost_robot_arm.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/pal_talos_talos.py` | `external/mujoco_menagerie/pal_talos/talos.xml` | 48 | 5 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/pal_tiago_tiago.py` | `external/mujoco_menagerie/pal_tiago/tiago.xml` | 17 | 18 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/pal_tiago_dual_tiago_dual.py` | `external/mujoco_menagerie/pal_tiago_dual/tiago_dual.xml` | 22 | 17 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/pndbotics_adam_lite_adam_lite.py` | `external/mujoco_menagerie/pndbotics_adam_lite/adam_lite.xml` | 73 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rainbow_robotics_rby1_rby1a_1_2.py` | `external/mujoco_menagerie/rainbow_robotics_rby1/rby1a_1.2.xml` | 57 | 66 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rainbow_robotics_rby1_rby1a_1_2_no_gripper.py` | `external/mujoco_menagerie/rainbow_robotics_rby1/rby1a_1.2_no_gripper.xml` | 45 | 56 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rainbow_robotics_rby1_rby1m_1_2.py` | `external/mujoco_menagerie/rainbow_robotics_rby1/rby1m_1.2.xml` | 60 | 66 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rainbow_robotics_rby1_rby1m_1_2_no_gripper.py` | `external/mujoco_menagerie/rainbow_robotics_rby1/rby1m_1.2_no_gripper.xml` | 50 | 56 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rainbow_robotics_rby1_rby1m_1_3.py` | `external/mujoco_menagerie/rainbow_robotics_rby1/rby1m_1.3.xml` | 56 | 62 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/realsense_d435i_d435i.py` | `external/mujoco_menagerie/realsense_d435i/d435i.xml` | 9 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/rethink_robotics_sawyer_sawyer.py` | `external/mujoco_menagerie/rethink_robotics_sawyer/sawyer.xml` | 48 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/robot_soccer_kit_robot_soccer_kit.py` | `external/mujoco_menagerie/robot_soccer_kit/robot_soccer_kit.xml` | 303 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/robotiq_2f85_2f85.py` | `external/mujoco_menagerie/robotiq_2f85/2f85.xml` | 14 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/robotiq_2f85_v4_2f85.py` | `external/mujoco_menagerie/robotiq_2f85_v4/2f85.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/robotis_op3_op3.py` | `external/mujoco_menagerie/robotis_op3/op3.xml` | 21 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/robotstudio_so101_so101.py` | `external/mujoco_menagerie/robotstudio_so101/so101.xml` | 21 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/shadow_dexee_shadow_dexee.py` | `external/mujoco_menagerie/shadow_dexee/shadow_dexee.xml` | 50 | 31 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/shadow_hand_left_hand.py` | `external/mujoco_menagerie/shadow_hand/left_hand.xml` | 24 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/shadow_hand_right_hand.py` | `external/mujoco_menagerie/shadow_hand/right_hand.xml` | 24 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/sharpa_wave_left_hand.py` | `external/mujoco_menagerie/sharpa_wave/left_hand.xml` | 28 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/sharpa_wave_right_hand.py` | `external/mujoco_menagerie/sharpa_wave/right_hand.xml` | 28 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/skydio_x2_x2.py` | `external/mujoco_menagerie/skydio_x2/x2.xml` | 1 | 1 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/stanford_tidybot_base.py` | `external/mujoco_menagerie/stanford_tidybot/base.xml` | 5 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/stanford_tidybot_tidybot.py` | `external/mujoco_menagerie/stanford_tidybot/tidybot.xml` | 26 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/tetheria_aero_hand_open_left_hand.py` | `external/mujoco_menagerie/tetheria_aero_hand_open/left_hand.xml` | 27 | 37 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/tetheria_aero_hand_open_right_hand.py` | `external/mujoco_menagerie/tetheria_aero_hand_open/right_hand.xml` | 27 | 37 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/toddlerbot_2xc_toddlerbot_2xc.py` | `external/mujoco_menagerie/toddlerbot_2xc/toddlerbot_2xc.xml` | 45 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/toddlerbot_2xm_toddlerbot_2xm.py` | `external/mujoco_menagerie/toddlerbot_2xm/toddlerbot_2xm.xml` | 45 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/trossen_vx300s_vx300s.py` | `external/mujoco_menagerie/trossen_vx300s/vx300s.xml` | 11 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/trossen_wx250s_wx250s.py` | `external/mujoco_menagerie/trossen_wx250s/wx250s.xml` | 10 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/trossen_wxai_wxai_follower.py` | `external/mujoco_menagerie/trossen_wxai/wxai_follower.xml` | 13 | 2 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/trossen_wxai_wxai_follower_biarm.py` | `external/mujoco_menagerie/trossen_wxai/wxai_follower_biarm.xml` | 26 | 4 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/trs_so_arm100_so_arm100.py` | `external/mujoco_menagerie/trs_so_arm100/so_arm100.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_lite6_lite6.py` | `external/mujoco_menagerie/ufactory_lite6/lite6.xml` | 7 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_lite6_lite6_gripper_narrow.py` | `external/mujoco_menagerie/ufactory_lite6/lite6_gripper_narrow.xml` | 10 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_lite6_lite6_gripper_wide.py` | `external/mujoco_menagerie/ufactory_lite6/lite6_gripper_wide.xml` | 10 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_xarm7_hand.py` | `external/mujoco_menagerie/ufactory_xarm7/hand.xml` | 7 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_xarm7_xarm7.py` | `external/mujoco_menagerie/ufactory_xarm7/xarm7.xml` | 15 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/ufactory_xarm7_xarm7_nohand.py` | `external/mujoco_menagerie/ufactory_xarm7/xarm7_nohand.xml` | 8 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/umi_gripper_umi_gripper.py` | `external/mujoco_menagerie/umi_gripper/umi_gripper.xml` | 6 | 21 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_a1_a1.py` | `external/mujoco_menagerie/unitree_a1/a1.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_g1_g1.py` | `external/mujoco_menagerie/unitree_g1/g1.xml` | 35 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_g1_g1_with_hands.py` | `external/mujoco_menagerie/unitree_g1/g1_with_hands.xml` | 49 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go1_go1.py` | `external/mujoco_menagerie/unitree_go1/go1.xml` | 13 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py` | `external/mujoco_menagerie/unitree_go2/go2.xml` | 33 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_h1_h1.py` | `external/mujoco_menagerie/unitree_h1/h1.xml` | 21 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_z1_z1.py` | `external/mujoco_menagerie/unitree_z1/z1.xml` | 7 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_z1_z1_gripper.py` | `external/mujoco_menagerie/unitree_z1/z1_gripper.xml` | 9 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/universal_robots_ur10e_ur10e.py` | `external/mujoco_menagerie/universal_robots_ur10e/ur10e.xml` | 20 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/universal_robots_ur5e_ur5e.py` | `external/mujoco_menagerie/universal_robots_ur5e/ur5e.xml` | 20 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/wonik_allegro_left_hand.py` | `external/mujoco_menagerie/wonik_allegro/left_hand.xml` | 21 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/wonik_allegro_right_hand.py` | `external/mujoco_menagerie/wonik_allegro/right_hand.xml` | 21 | 0 |

## Skipped Candidates

| Source XML | Reason |
|---|---|
| `external/mujoco_menagerie/ms_human_700/MS-Human-700-Locomotion.xml` | failed stats gate |
| `external/mujoco_menagerie/ms_human_700/MS-Human-700-Manipulation.xml` | failed stats gate |
| `external/mujoco_menagerie/ms_human_700/MS-Human-700.xml` | failed stats gate |
