# Gold Rewrite Batch 005 Review

Status: validated API/NL expansion batch.

Purpose:

- Extend API grounding beyond the first 5 pilot demos.
- Add 10 more demo families with 4 records each:
  - `api2nl` short high-level request
  - `api2nl` parameter-specific request
  - `nl2api` from high-level request to object graph
  - `nl2api` from parameter-specific request to object graph
- Keep user-facing requests natural while preserving concrete PyChrono API/object graph grounding.

Records:

- Count: 40
- Task families:
  - `api2nl`: 20
  - `nl2api`: 20
- Prompt strengths:
  - `weak`: 20
  - `precise`: 20
- Quality tier: `gold_rewrite_v1_batch_005`

Covered demos:

1. `distance_constraint_mass`
   - Source: `pychrono_demos/ports/mini_distance_constraint.py`
   - Key grounding: `ChLinkDistance`, visible anchor/mass, length-error diagnostics

2. `revolute_z_torque`
   - Source: `pychrono_demos/ports/mini_revolute_z.py`
   - Key grounding: `ChLinkLockRevolute`, active `ForceRz`, angular-speed check

3. `prismatic_linear_spring_damper`
   - Source: `pychrono_demos/ports/mini_linear_spring_damper.py`
   - Key grounding: prismatic slider, `ChLinkTSDA`, coil visualization, `F/k` displacement scale

4. `torsional_spring_damper`
   - Source: `pychrono_demos/ports/mini_torsional_spring_damper.py`
   - Key grounding: revolute arm, `ChLinkRSDA`, rotational spring visual, torque diagnostics

5. `rolling_disc_contact`
   - Source: `pychrono_demos/ports/rolling_disc.py`
   - Key grounding: thin wheel contact, rolling/spinning friction, slip diagnostic

6. `contact`
   - Source: `pychrono_demos/meaningful/momentum_transfer.py`
   - Key grounding: nearly elastic sphere row, contact count, momentum-transfer diagnostics

7. `pendulum_revolute`
   - Source: `pychrono_demos/mbs/single_pendulum/single_pendulum.py`
   - Key grounding: visible rod, revolute hinge, pivot-error check

8. `multi_link_pendulum`
   - Source: `pychrono_demos/mbs/double_pendulum/double_pendulum.py`
   - Key grounding: two visible rods, two revolute joints, joint closure errors

9. `fea_euler_beam`
   - Source: `pychrono_demos/fea/misc/beams.py`
   - Key grounding: `ChMesh`, Euler beam elements, mixed supports, force/torque loads

10. `robot_turtlebot_differential_drive`
    - Source: `pychrono_demos/robotics/turtlebot/turtlebot_rigid.py`
    - Key grounding: TurtleBot drive-wheel commands, command switch times, active wheel diagnostics

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Missing think blocks: 0
- `nl2api` JSON object graph parse errors: 0
- Provenance scan: clean

Validation:

- `write_gold_rewrite_batch005_api_nl.py` generated and parsed 40 JSONL records.
- Every `nl2api` answer has a valid fenced JSON object graph.
- This batch has no runnable Python code blocks; runnable-code validation remains covered by the `nl2code` export.

Artifacts:

- `batch_005_api_nl_gold.jsonl`
- `batch_005_api_nl_gold_summary.json`
- `write_gold_rewrite_batch005_api_nl.py`
