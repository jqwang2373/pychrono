# Robot Dynamics Validation Notes

These selected PyChrono demos are dynamics demonstrations rather than
kinematic pose replays. Each script runs with `--no-vis`, integrates Chrono
dynamics, and prints bounded diagnostics for paper evidence.

## Selected demos

- `ports/mujoco_cartpole_dynamics.py`: MuJoCo-style cart-pole dynamics
  reconstruction with a prismatic cart, revolute pole, hinge torque motor,
  gravity, and pivot-gap diagnostics.
- `ports/mujoco_hopper_dynamics.py`: MuJoCo-style guided hopper dynamics
  reconstruction with vertical guide, hip/knee torque motors, support spring,
  contact foot, and bounded balance diagnostics.
- `ports/robot_2r_arm_dynamics.py`: dynamic two-link arm with revolute joints,
  torque motors, a PD torque law, gravity, and a welded payload.
- `ports/robot_skid_steer_dynamics.py`: four-wheel mobile base with dynamic
  chassis, torque-driven wheel bodies, wheel-ground contact, friction, and yaw
  diagnostics.
- `ports/robot_quadruped_leg_dynamics.py`: quadruped stance mechanism with
  torque-driven hip/knee joints, dynamic leg links, contact feet, and a fixed
  trunk reference. This is a stance-leg dynamics artifact, not locomotion.
- `ports/robot_quadruped_compliant_dynamics.py`: free-body quadruped stance
  abstraction with a floating trunk, massive contact feet, and four
  spring-damper legs. This is short-horizon compliant-body evidence.

## Verification commands

```bash
conda run -n chrono python -m py_compile \
  codex/cross_sim_ports/ports/mujoco_cartpole_dynamics.py \
  codex/cross_sim_ports/ports/mujoco_hopper_dynamics.py \
  codex/cross_sim_ports/ports/robot_dynamics_common.py \
  codex/cross_sim_ports/ports/robot_2r_arm_dynamics.py \
  codex/cross_sim_ports/ports/robot_skid_steer_dynamics.py \
  codex/cross_sim_ports/ports/robot_quadruped_leg_dynamics.py \
  codex/cross_sim_ports/ports/robot_quadruped_compliant_dynamics.py

conda run -n chrono python codex/cross_sim_ports/ports/mujoco_cartpole_dynamics.py --no-vis --duration 1.2
conda run -n chrono python codex/cross_sim_ports/ports/mujoco_hopper_dynamics.py --no-vis --duration 0.8
conda run -n chrono python codex/cross_sim_ports/ports/robot_2r_arm_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_skid_steer_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_quadruped_leg_dynamics.py --no-vis --duration 0.5
conda run -n chrono python codex/cross_sim_ports/ports/robot_quadruped_compliant_dynamics.py --no-vis --duration 1.0
```

## Latest bounded outputs

```text
MuJoCo-style cart-pole:
t= 1.201 bodies=6 links=4 cart_x=-0.0387 cart_vx=-0.0031 pole_angle=-0.3611 tip_z=+1.5245 hinge_tau=+2.574 pivot_gap=3.574e-10

MuJoCo-style guided hopper:
t= 0.800 bodies=5 links=7 contacts=1 torso_z=+1.0204 torso_vz=+0.0435 foot_z=+0.1140 hip=+0.6273 knee=-1.0139 tau=(+0.180,-0.130) support_L=0.3996

2R arm:
t=0.500 bodies=6 links=5 shoulder=-0.4106/-0.65 elbow=+1.7576/+1.25 servo_tau=(-8.942,-1.612) tip=(+0.4605,-0.0000,+0.2961) payload_z=+0.2961

Skid steer:
t=0.500 bodies=7 links=9 contacts=13 chassis=(-0.0728,-0.0005,+0.2190) speed=(-0.287,-0.000,-0.001) yaw=+0.0018 tau_lr=(-0.820,-0.180)

Quadruped stance legs:
t=0.500 bodies=19 links=20 contacts=5 min_foot_z=+0.0428 hip_span=1.4558 knee_span=2.0018 tau_span=(0.080,0.060) max_foot_speed=1.4239

Compliant free-body quadruped:
t=1.000 bodies=11 links=9 contacts=4 trunk=(-0.0381,+0.0000,+0.4879) trunk_speed=(-0.211,+0.000,-0.054) min_foot_z=+0.0449 leg_L=(0.3548,0.3587) leg_F=(+10.96,+14.32) max_foot_speed=0.3264
```
