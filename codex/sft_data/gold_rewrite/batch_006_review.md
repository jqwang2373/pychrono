# Gold Rewrite Batch 006 Review

Status: validated API/NL expansion batch.

Purpose:

- Continue source-file-level API grounding for `nl2code` demos that did not yet have API2NL/NL2API records.
- Add 10 baseline dynamics, constraint, spring, motor, and bushing demos with 4 records each:
  - `api2nl` short high-level request
  - `api2nl` parameter-specific request
  - `nl2api` from high-level request to object graph
  - `nl2api` from parameter-specific request to object graph
- Introduce `api_nl_writer_common.py` so future API/NL batches reuse the same quality checks.

Records:

- Count: 40
- Task families:
  - `api2nl`: 20
  - `nl2api`: 20
- Prompt strengths:
  - `weak`: 20
  - `precise`: 20
- Quality tier: `gold_rewrite_v1_batch_006`

Covered demos:

1. `free_mass_point_constant_velocity`
   - Source: `pychrono_demos/ports/mini_mass_point.py`
   - Key grounding: free visible sphere, zero gravity, exact `x=x0+vx0*t`

2. `prismatic_mass_1d`
   - Source: `pychrono_demos/ports/mini_mass_1d.py`
   - Key grounding: `ChLinkLockPrismatic`, guide rail visual, transverse drift checks

3. `shaft_rotational_mass_1d`
   - Source: `pychrono_demos/ports/mini_rotational_mass_1d.py`
   - Key grounding: `ChShaft`, rotor visual, exact angle check

4. `mass_proportional_gravity_load`
   - Source: `pychrono_demos/ports/mini_load_mass_proportional.py`
   - Key grounding: system acceleration, `F=m*a`, exact z/vz check

5. `planar_mass_point_2d`
   - Source: `pychrono_demos/ports/mini_mass_point_2d.py`
   - Key grounding: planar constraint, xy-plane visual, z-plane error

6. `planar_rigid_body_2d`
   - Source: `pychrono_demos/ports/mini_rigid_body_2d.py`
   - Key grounding: constant translation plus z spin, asymmetric marker

7. `coordinate_motor_offset`
   - Source: `pychrono_demos/ports/mini_coordinate_constraint.py`
   - Key grounding: `ChLinkMotorLinearPosition`, `ChFunctionInterp`, tracking error

8. `cartesian_bushing_spring_damper`
   - Source: `pychrono_demos/ports/mini_cartesian_spring_damper.py`
   - Key grounding: `ChLinkBushing`, force load, coil visual cue, bushing force

9. `nonlinear_coordinate_spring_damper`
   - Source: `pychrono_demos/ports/mini_coordinate_spring_damper.py`
   - Key grounding: prismatic coordinate, TSDA `ForceFunctor`, analytic nonlinear force

10. `rigid_body_bushing_launch`
    - Source: `pychrono_demos/ports/mini_rigid_body_spring_damper.py`
    - Key grounding: fast launched box, bushing force, energy proxy, coil visual cue

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Missing think blocks: 0
- `nl2api` JSON object graph parse errors: 0
- Provenance scan: clean

Validation:

- `write_gold_rewrite_batch006_api_nl.py` generated and parsed 40 JSONL records.
- Every `nl2api` answer has a valid fenced JSON object graph.
- This batch has no runnable Python code blocks; runnable-code validation remains covered by the `nl2code` export.

Artifacts:

- `batch_006_api_nl_gold.jsonl`
- `batch_006_api_nl_gold_summary.json`
- `write_gold_rewrite_batch006_api_nl.py`
- `api_nl_writer_common.py`
