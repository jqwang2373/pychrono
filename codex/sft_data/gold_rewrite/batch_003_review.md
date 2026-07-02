# Gold Rewrite Batch 003 Review

Status: validated cross-folder batch.

Purpose:

- Add gold `nl2code` coverage outside the small ports-heavy examples.
- Cover MBS mechanisms, meaningful vibration examples, FEA, robotics, vehicle, and sensor demos.
- Preserve the original user prompts and rewrite the assistant answer with a compact simulation plan, complete runnable code, and a short explanation.

Records:

- Count: 20
- Task family: `nl2code`
- Quality tier: `gold_rewrite_v1_batch_003`
- Covered source groups:
  - `pychrono_demos/mbs/...`
  - `pychrono_demos/meaningful/...`
  - `pychrono_demos/fea/...`
  - `pychrono_demos/robotics/...`
  - `pychrono_demos/vehicle/...`
  - `pychrono_demos/sensor/...`

Accepted records:

1. `pychrono_gold_rewrite_v1_000024_nl2code_tsda_builtin_vs_functor`
   - Built-in TSDA spring-damper vs custom `ForceFunctor`
   - Validator: `force_delta=+0.000e+00`

2. `pychrono_gold_rewrite_v1_000025_nl2code_seismic_isolation`
   - Stiff vs isolated structure under the same shaking base
   - Validator: `stiff_drift=-0.150511 isolated_drift=-0.260888`

3. `pychrono_gold_rewrite_v1_000026_nl2code_tuned_mass_damper`
   - Tower with absorber mass compared against plain tower
   - Validator: `tmd_force=-1.022337`

4. `pychrono_gold_rewrite_v1_000027_nl2code_prismatic_joint_force_vs_body_force`
   - Joint force vs equivalent body force on prismatic sliders
   - Validator: `x_delta=+0.000e+00 vx_delta=+0.000e+00`

5. `pychrono_gold_rewrite_v1_000028_nl2code_slider_crank_engine`
   - Motorized crank, rod, and piston linkage
   - Validator: `kinematic_error=+1.776e-06`

6. `pychrono_gold_rewrite_v1_000029_nl2code_universal_joint_bent_shafts`
   - Driven bent shafts coupled through a universal joint
   - Validator: `ratio_error=-2.806e-03`

7. `pychrono_gold_rewrite_v1_000030_nl2code_rotational_spring_functor`
   - Tilted revolute body with custom RSDA torque functor
   - Validator: `torque_error=+0.000e+00`

8. `pychrono_gold_rewrite_v1_000031_nl2code_revolute_limits_pendulum`
   - Revolute pendulum with hard rotation stops
   - Validator: `limit_violation=+0`

9. `pychrono_gold_rewrite_v1_000032_nl2code_single_revolute_pendulum`
   - Single visible rod pendulum
   - Validator: `max_pivot_error=+4.803e-07`

10. `pychrono_gold_rewrite_v1_000033_nl2code_double_pendulum`
    - Two-link pendulum with two revolute joints
    - Validator: `joint_errors=(+4.775e-07,+4.776e-07)`

11. `pychrono_gold_rewrite_v1_000034_nl2code_bushing_loaded_by_distance_link`
    - Flexible bushing mount loaded through a distance link
    - Validator: `link_error=+1.335e-06`

12. `pychrono_gold_rewrite_v1_000035_nl2code_gear_constraint_train`
    - Ideal gear train using gear constraints instead of tooth collision
    - Validator: `bevel_error=+7.450e-07`

13. `pychrono_gold_rewrite_v1_000036_nl2code_fea_ancf_cable_tip_load`
    - ANCF cable with tip load and attached rigid body
    - Validator: `tip_body_gap=+2.895e-06`

14. `pychrono_gold_rewrite_v1_000037_nl2code_fea_euler_beam`
    - Euler beam elements with mixed supports and load checks
    - Validator: `mid_disp=+4.083e-03`

15. `pychrono_gold_rewrite_v1_000038_nl2code_fea_ancf_beam_ramped_load`
    - ANCF cantilever beam under ramped load
    - Validator: `tip_disp=+1.265674e-03`

16. `pychrono_gold_rewrite_v1_000039_nl2code_turtlebot_differential_drive`
    - TurtleBot differential-drive command switch
    - Validator: `mode=right_turn`

17. `pychrono_gold_rewrite_v1_000040_nl2code_viper_rover_steering`
    - Viper rover steering ramp
    - Validator: `max_steering=+0.523599`

18. `pychrono_gold_rewrite_v1_000041_nl2code_hmmwv_path_follower`
    - HMMWV double-lane-change path follower
    - Validator: `target_speed=+12.000000 throttle=+1.000000`

19. `pychrono_gold_rewrite_v1_000042_nl2code_hmmwv_tire_choice`
    - HMMWV tire-model selection smoke test
    - Validator: `tire_model=TMEASY`

20. `pychrono_gold_rewrite_v1_000043_nl2code_camera_sensor_filter_chain`
    - Orbiting camera sensor and filter-chain inventory
    - Validator: `expected_frames=6 resolution=1280x720 resized=640x360`

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Duplicate think blocks: 0
- Duplicate code blocks: 0
- Missing think: 0
- Missing code: 0
- Missing `--no-vis`: 0
- Missing `--duration`: 0
- Missing `--step`: 0

Validation:

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_003_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_003 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60`
- Result: 20/20 records OK
- Code extraction: 20/20
- Compile: 20/20
- No-vis run: 20/20
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_003_nl2code_gold.jsonl`
- `batch_003_nl2code_gold_summary.json`
- `write_gold_rewrite_batch003.py`
- `validation_batch_003/validation_report.jsonl`
- `scripts/000024_nl2code_tsda_builtin_vs_functor.py` through `scripts/000043_nl2code_camera_sensor_filter_chain.py`
