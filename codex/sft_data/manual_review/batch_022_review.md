# Batch 022 Review

Status: finalized.

Batch 022 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records
- Visualization rule: generated scripts keep physical bodies visible; translational springs use `ChVisualShapeSpring`, torsional spring cues use `ChVisualShapeRotSpring`

Final batch files:

- `batch_022_final_quality.jsonl`
- `batch_022_final_quality_summary.json`
- `finalize_batch_022_quality.py`
- `validation_batch_022_final_quality/validation_report.jsonl`
- `batch_022_accepted_partial.jsonl`
- `batch_022_partial_quality_summary.json`
- `check_batch_022_partial_quality.py`
- `validation_batch_022_partial/validation_report.jsonl`
- `write_batch022_initial_records.py`

Curated runnable scripts:

- `serial_robot_flexible_tsd_curated.py`
- `four_link_revolute_pendulum_curated.py`
- `car_particle_coupling_curated.py`
- `explicit_ode1_ode2_oscillator_curated.py`
- `solver_function_beam_eigenvalues_curated.py`
- `marker_two_link_rigid_tutorial_curated.py`
- `rigid_body_user_function_compare_curated.py`
- `atan2_sensor_user_function_curated.py`
- `main_system_extensions_suite_curated.py`
- `revolute_joint_args_compare_curated.py`
- `multi_mbs_hinged_links_curated.py`
- `spot_quadruped_rl_curated.py`
- `differential_drive_rl_robot_curated.py`
- `ros_mass_point_replay_curated.py`
- `ros_turtle_replay_curated.py`
- `ros_mobile_manipulator_curated.py`
- `gym_cartpole_driver_curated.py`
- `gym_double_pendulum_driver_curated.py`
- `gym_triple_pendulum_curated.py`
- `gym_nlink_continuous_curated.py`

Accepted demos:

1. `pychrono_demos/ports/serial_robot_flexible.py`
   - Serial robot replay with six torsional spring-damper joint coils, link-chain visualization, TCP target, joint vector, damping demand, and TCP diagnostic.

2. `pychrono_demos/ports/simple_4link_pendulum_bing.py`
   - Four-link revolute pendulum under gravity with visible support, four colored links, joint chain, tip output, and per-link z-angle diagnostics.

3. `pychrono_demos/ports/simulator_coupling_two_mbs.py`
   - Car/particle coupling replay with chassis, four driven wheels, shield blade, contact particle bed, drive-omega output, near-shield count, and particle-height diagnostic.

4. `pychrono_demos/ports/solver_explicit_ode1_ode2_test.py`
   - Explicit ODE1/ODE2 oscillator integrator comparison with two visible coordinate masses, two coil springs, exact `q0` check, and convergence-error sum.

5. `pychrono_demos/ports/solver_functions_test_eigenvalues.py`
   - Solver-function beam eigenvalue replay with four bending mode curves, analytical markers, numerical/analytical frequency lists, and max relative error.

6. `pychrono_demos/ports/rigid_body_tutorial_3_markers.py`
   - Marker-style two-link rigid-body tutorial with ground pivot, elbow revolute, red/green links, elbow marker, and 3D tip position.

7. `pychrono_demos/ports/rigid_body_as_user_function_test.py`
   - Native-vs-user-function rigid-body comparison with two equivalent free rigid bodies, initial velocity/spin, displacement difference, rotation difference, and result scalar.

8. `pychrono_demos/ports/sensor_user_function_test.py`
   - Point-mass atan2 sensor replay with reference plane, sensor ray, projection line, moving mass, angle in degrees, and source-delta check.

9. `pychrono_demos/ports/main_system_extensions_tests.py`
   - MainSystem extension suite replay covering mass points, rigid bodies, spring dampers, joints, eigen, DOF, and distance constraints, with test cells and a visible spring thumbnail.

10. `pychrono_demos/ports/joint_args_test.py`
    - Revolute joint-argument comparison with four bodies, global/local axis cases, marker-derived copies, visible joint axes, and checksum diagnostics.

11. `pychrono_demos/ports/multi_mbs_test.py`
    - Multi-system hinged-link replay with two group offsets, four pendulum rows, pivot markers, group count, pendulum count, and angle output.

12. `pychrono_demos/ports/spot_reinforcement_learning.py`
    - Spot-like quadruped RL replay with floating base, four articulated legs, foot contacts, target marker, 12 action bars, distance, target velocity, and reward proxy.

13. `pychrono_demos/ports/reinforcement_learning_robot.py`
    - Differential-drive RL robot with platform cylinder, two wheels, target marker, heuristic path, wheel omega, distance, and reward proxy.

14. `pychrono_demos/ports/ros_mass_point.py`
    - Deterministic ROS-style mass-point replay with 3D mass, checkerboard wall, command wrench arrows, visible spring coil, topic counts, and spring-force norm.

15. `pychrono_demos/ports/ros_turtle.py`
    - ROS turtle command replay with red body, heading nose, saved track, command arrow, Cartesian coil, torsional yaw spring cue, position, heading, and velocity command.

16. `pychrono_demos/ports/ros_mobile_manipulator.py`
    - KAIROS/UR5 mobile manipulator replay with platform, four mecanum wheels, six-link arm, target cylinder, platform path, grasp coil, wheel omegas, and UR5 q-sum.

17. `pychrono_demos/ports/test_gym_cartpole.py`
    - Gym cart-pole driver replay with cart, pole, pivot/tip markers, force arrow, state-size/action-space metadata, reward, and done flag.

18. `pychrono_demos/ports/test_gym_double_pendulum.py`
    - Gym double-pendulum driver replay with cart, two arms, three joint markers, force arrow, state vector fields, reward, and threshold done flag.

19. `pychrono_demos/ports/openai_gym_triple_pendulum.py`
    - Triple-pendulum Gym replay with cart, three links, four joint markers, discrete force action, angle max, reward proxy, and done flag.

20. `pychrono_demos/ports/openai_gym_nlink_continuous.py`
    - Continuous-action two-link Gym replay with cart, two links, Box action, scaled force, reward proxy, and angle threshold diagnostics.

Final validation evidence:

- Partial quality command: `python3 codex/sft_data/manual_review/check_batch_022_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_022_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_022_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `python3 codex/sft_data/manual_review/finalize_batch_022_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_022_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_022_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no blocked source keyword hits in the final JSONL, summaries, writer, quality checker, finalizer, generated scripts, or review.

Running totals:

- Finalized batches only: 22 batches, 444 demo-record slots, 3108 records, 888 runnable code records
- Unique source labels in finalized JSONL: 426

Next work:

- Continue batch 023 from the 39 remaining uncovered candidate demos.
- Remaining candidates are increasingly tool/driver oriented, so batch 023 should split true simulation mechanisms from utility/interface records and keep the same compile/run and dedup gates.
