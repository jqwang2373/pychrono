# Cross-Simulation PyChrono Ports

This folder contains verified PyChrono semantic ports inspired by common demos
from other simulation ecosystems. They are not claims of line-by-line source
translation from official MuJoCo or PyBullet files. The goal is to preserve the
mechanism intent, visual state, control phase, diagnostics, and validation hooks
needed for Chrono-R1 SFT data.

## Ports

- `ports/mujoco_asset_import_demo.py`: MJCF/XML asset import proof-of-concept.
  It parses `asset/mesh`, `material`, nested `body`, and common MuJoCo
  `geom` primitives, then lowers a referenced OBJ mesh into
  `ChTriangleMeshConnected` + `ChVisualShapeTriangleMesh`.
- `ports/mujoco_robot_dog_asset_demo.py`: MJCF robot-dog asset import proof,
  including a low-poly torso OBJ, nested body geometry, capsule legs, foot
  markers, and material/rgba handling.
- `ports/mujoco_menagerie_import_demo.py`: real MuJoCo Menagerie import path for
  high-quality external MJCF assets such as Unitree Go1/Go2, Boston Dynamics
  Spot, and Franka Panda. It resolves Menagerie mesh assets, default classes,
  STL/OBJ visuals, and imports visual geoms into PyChrono.
- `ports/urdf_robot_dog_parser_demo.py`: official Chrono URDF parser proof using
  `pychrono.parsers.ChParserURDF` on a minimal quadruped URDF with base, head,
  four hip joints, four feet, parser-created bodies, links, and position motors.
- `ports/mujoco_cartpole_swingup.py`: MuJoCo-style cartpole swing-up replay with
  rail, cart, hinge, pendulum, target upright line, force proxy, and energy
  diagnostic.
- `ports/mujoco_hopper_balance.py`: MuJoCo-style hopper balance replay with
  torso, thigh, shin, foot contact proxy, gait phase, and joint diagnostics.
- `ports/pybullet_kuka_pick_place.py`: PyBullet-style KUKA pick-and-place replay
  with table, target pads, arm links, gripper, cube, grasp phase, and target
  error diagnostic.
- `ports/robot_2r_arm_dynamics.py`: Chrono-native selected dynamics demo for a
  Dynamixel-style 2R arm. It uses dynamic rigid links, two torque motors, a
  welded payload, gravity, and torque/tip diagnostics.
- `ports/robot_skid_steer_dynamics.py`: Chrono-native selected dynamics demo
  for a skid-steer mobile base. It uses four torque-driven wheel bodies,
  wheel-ground contact, chassis constraints, and contact/yaw/velocity/torque
  diagnostics.
- `ports/robot_quadruped_leg_dynamics.py`: Chrono-native selected dynamics demo
  for a quadruped stance mechanism. It uses a fixed trunk, eight dynamic leg
  links, eight rotational torque motors, four contact feet, and
  foot-contact/torque diagnostics. This is not a locomotion-policy
  reproduction.
- `ports/robot_quadruped_compliant_dynamics.py`: Chrono-native selected
  free-body dynamics demo for a simplified quadruped. It uses a floating trunk,
  four massive contact feet, four `ChLinkTSDA` spring-damper legs, gravity,
  friction, and bounded stance diagnostics. This is short-horizon compliant
  stance evidence, not a learned gait controller.
- `ports/robot_dog_trot_replay.py`: generated quadruped robot-dog trot replay
  with four-leg IK, diagonal gait phasing, contacts, and foot-clearance
  diagnostics.
- `ports/humanoid_balance_walk.py`: generated humanoid balance/walk replay with
  two-link leg IK, arm counter-swing, COM projection, and stance diagnostics.
- `ports/quadrotor_inspection_replay.py`: generated quadrotor inspection replay
  with rotors, camera ray, flight trace, target distance, and rotor-speed proxy.

## Validation Commands

```bash
conda run -n chrono python -m py_compile codex/cross_sim_ports/ports/*.py codex/cross_sim_ports/tools/capture_cross_sim_ports.py
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_asset_import_demo.py --no-vis --duration 0.1
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_robot_dog_asset_demo.py --no-vis --duration 0.1
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_menagerie_import_demo.py --model go2 --no-vis --duration 0.1
bash codex/cross_sim_ports/tools/run_chparser_urdf_demo.sh --no-vis --duration 0.1
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_cartpole_swingup.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_hopper_balance.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/pybullet_kuka_pick_place.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_2r_arm_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_skid_steer_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_quadruped_leg_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_quadruped_compliant_dynamics.py --no-vis --duration 1.0
conda run -n chrono python codex/cross_sim_ports/ports/robot_dog_trot_replay.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/humanoid_balance_walk.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/quadrotor_inspection_replay.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/tools/capture_cross_sim_ports.py
```

## Chrono-R1 Data Use

Each port can produce several SFT-ready task families:

- source-card-to-PyChrono semantic port;
- MJCF asset-to-PyChrono visual import;
- real MuJoCo Menagerie MJCF-to-PyChrono asset import;
- URDF-to-PyChrono parser import with body/link/motor introspection;
- selected Chrono-native dynamics reconstruction with links, motors, contacts,
  and diagnostics;
- natural-language-to-code mechanism construction;
- code-to-natural-language API explanation;
- visualization repair from screenshot feedback;
- verifier-driven repair using compile, no-vis, diagnostic, and visual gates.
