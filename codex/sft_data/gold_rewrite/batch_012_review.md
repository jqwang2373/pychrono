# Gold Rewrite Batch 012 Review

Status: validated precise `nl2code` batch.

Purpose:

- Finish precise runnable-code coverage for the current 43-source gold code subset.
- Cover the remaining mechanism, FEA, robotics, vehicle, and sensor demos.
- Apply the teacher-reference style pass metadata and regenerate code blocks with `RECORD_VARIANT = "precise"`.
- Reuse locally validated runnable PyChrono code and revalidate the extracted code for this batch.

Records:

- Count: 13
- Task family: `nl2code`
- Prompt strength: `precise`
- Quality tier: `gold_rewrite_v1_batch_012`

Covered demos:

1. `joint_limits`
   - Source: `pychrono_demos/mbs/misc/rev_limits.py`
   - Key request: revolute pendulum with Rz hard limits [0, 0.75*pi]

2. `pendulum_revolute`
   - Source: `pychrono_demos/mbs/single_pendulum/single_pendulum.py`
   - Key request: 1 kg, 2 m red rod, pivot [0,0,1], pivot-error diagnostics

3. `multi_link_pendulum`
   - Source: `pychrono_demos/mbs/double_pendulum/double_pendulum.py`
   - Key request: two 1 kg rods, two revolute joints, joint-error diagnostics

4. `bushing_flexible_joint`
   - Source: `pychrono_demos/mbs/misc/link_bushing.py`
   - Key request: six-DOF bushing with 50 kg hanging distance-link load

5. `gear_constraints`
   - Source: `pychrono_demos/mbs/misc/gears.py`
   - Key request: motorized gear A, planet gear B, fixed ring C, side bevel gear D

6. `fea_ancf_cable`
   - Source: `pychrono_demos/fea/misc/cables.py`
   - Key request: two-node ANCF cable, [0,3,0] tip load, rigid tip body links

7. `fea_euler_beam`
   - Source: `pychrono_demos/fea/misc/beams.py`
   - Key request: three-node Euler beam, mixed supports, middle-node force

8. `fea_ancf_beam`
   - Source: `pychrono_demos/fea/misc/beamsANCF.py`
   - Key request: 5 m ANCF cantilever, cosine-ramped -500 N tip load

9. `robot_turtlebot_differential_drive`
   - Source: `pychrono_demos/robotics/turtlebot/turtlebot_rigid.py`
   - Key request: timed differential-drive wheel-speed schedule

10. `robot_viper_rover_steering`
    - Source: `pychrono_demos/robotics/viper/viper_rigid.py`
    - Key request: Viper steering ramp peaking at pi/6

11. `vehicle_hmmwv_path_follower`
    - Source: `pychrono_demos/vehicle/misc/steering_controller.py`
    - Key request: HMMWV double-lane-change path follower at 12 m/s

12. `vehicle_hmmwv_tire_model_choice`
    - Source: `pychrono_demos/vehicle/misc/tire.py`
    - Key request: HMMWV tire-model selection between TMeasy and rigid

13. `orbiting_camera_sensor_filter_chain`
    - Source: `pychrono_demos/sensor/models/camera.py`
    - Key request: orbiting camera, 1280x720, grayscale/resize/R8 filter chain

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

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_012_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_012 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60`
- Result: 13/13 records OK
- Code extraction: 13/13
- Compile: 13/13
- No-vis run: 13/13
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_012_nl2code_gold.jsonl`
- `batch_012_nl2code_gold_summary.json`
- `write_gold_rewrite_batch012.py`
- `validation_batch_012/validation_report.jsonl`
