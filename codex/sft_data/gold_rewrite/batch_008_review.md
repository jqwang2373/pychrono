# Gold Rewrite Batch 008 Review

Status: validated API/NL expansion batch.

Purpose:

- Finish API2NL/NL2API source-file coverage for the current 43-record runnable `nl2code` gold subset.
- Add the final 9 source files across MBS, FEA, robotics, vehicle, and sensor examples.

Records:

- Count: 36
- Task families:
  - `api2nl`: 18
  - `nl2api`: 18
- Prompt strengths:
  - `weak`: 18
  - `precise`: 18
- Quality tier: `gold_rewrite_v1_batch_008`

Covered demos:

1. `shaft_coupling`
   - Source: `pychrono_demos/mbs/universal_joint/universal_joint_simulation.py`
   - Key grounding: driven input shaft, bent output shaft, `ChLinkUniversal`, speed ratio

2. `rotational_spring_damper`
   - Source: `pychrono_demos/mbs/misc/rot_spring.py`
   - Key grounding: tilted revolute joint, `ChLinkRSDA`, `TorqueFunctor`

3. `joint_limits`
   - Source: `pychrono_demos/mbs/misc/rev_limits.py`
   - Key grounding: revolute pendulum with `ChLinkLimit` stop range

4. `bushing_flexible_joint`
   - Source: `pychrono_demos/mbs/misc/link_bushing.py`
   - Key grounding: `ChLinkBushing`, hanging block, `ChLinkDistance` load path

5. `gear_constraints`
   - Source: `pychrono_demos/mbs/misc/gears.py`
   - Key grounding: ideal `ChLinkLockGear` constraints and motorized gear body

6. `fea_ancf_beam`
   - Source: `pychrono_demos/fea/misc/beamsANCF.py`
   - Key grounding: ANCF beam mesh, ramped free-end load, HHT/MINRES setup

7. `robot_viper_rover_steering`
   - Source: `pychrono_demos/robotics/viper/viper_rigid.py`
   - Key grounding: Viper rover, steering ramp, chassis and wheel diagnostics

8. `vehicle_hmmwv_path_follower`
   - Source: `pychrono_demos/vehicle/misc/steering_controller.py`
   - Key grounding: HMMWV, `DoubleLaneChangePath`, `ChPathFollowerDriver`

9. `orbiting_camera_sensor_filter_chain`
   - Source: `pychrono_demos/sensor/models/camera.py`
   - Key grounding: `ChSensorManager`, orbiting `ChCameraSensor`, filter chain

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Missing think blocks: 0
- `nl2api` JSON object graph parse errors: 0
- Provenance scan: clean

Artifacts:

- `batch_008_api_nl_gold.jsonl`
- `batch_008_api_nl_gold_summary.json`
- `write_gold_rewrite_batch008_api_nl.py`
