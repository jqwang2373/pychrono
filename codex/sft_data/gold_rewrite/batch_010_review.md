# Gold Rewrite Batch 010 Review

Status: validated precise `nl2code` batch.

Purpose:

- Continue the second runnable-code pass with precise parameterized prompts.
- Reuse locally validated code paths from the weak `nl2code` records while rewriting user requests and compact `<think>` blocks for explicit constants, APIs, visuals, and diagnostics.

Records:

- Count: 10
- Task family: `nl2code`
- Prompt strength: `precise`
- Quality tier: `gold_rewrite_v1_batch_010`

Covered demos:

1. `coordinate_motor_offset`
   - Source: `pychrono_demos/ports/mini_coordinate_constraint.py`
   - Key request: 5 kg sphere, `ChLinkMotorLinearPosition`, `ChFunctionInterp`, 0.1 m offset, tracking error

2. `torsional_spring_damper`
   - Source: `pychrono_demos/ports/mini_torsional_spring_damper.py`
   - Key request: revolute arm, `ChLinkRSDA`, k=2000, c=20, 1 N m applied torque

3. `cartesian_bushing_spring_damper`
   - Source: `pychrono_demos/ports/mini_cartesian_spring_damper.py`
   - Key request: 5 kg sphere, `ChLinkBushing`, [5000,5000,5000] N/m stiffness, -5 N y load, coil cue

4. `nonlinear_coordinate_spring_damper`
   - Source: `pychrono_demos/ports/mini_coordinate_spring_damper.py`
   - Key request: prismatic mass, custom TSDA `ForceFunctor`, nonlinear analytic force check

5. `rigid_body_bushing_launch`
   - Source: `pychrono_demos/ports/mini_rigid_body_spring_damper.py`
   - Key request: 1 kg box, vy=1000 m/s, bushing y stiffness/damping, energy proxy

6. `tiny_constant_force_mass_point`
   - Source: `pychrono_demos/ports/mass_point_force.py`
   - Key request: 10 kg sphere, 0.001 N force, exact constant-acceleration check

7. `rolling_disc_contact`
   - Source: `pychrono_demos/ports/rolling_disc.py`
   - Key request: radius 0.2 m, width 0.02 m, contact friction, rolling/slip diagnostic

8. `planar_joint_with_tsda_spring`
   - Source: `pychrono_demos/mbs/misc/planar.py`
   - Key request: planar box, `ChLinkLockPlanar`, TSDA rest length 1.9 m, k=100, c=5, coil visual

9. `distance_constraint_pendulum`
   - Source: `pychrono_demos/ports/distance_constraint_pendulum.py`
   - Key request: 2.5 kg bob, length 0.8 m, `ChLinkDistance`, length-error check

10. `spring_damper`
    - Source: `pychrono_demos/ports/stiff_spring_pendulum.py`
    - Key request: spring pendulum, mass 2.5 kg, rest length 0.8 m, k=4000, c=200, gravity 9.81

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
- Provenance scan: clean

Validation:

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_010_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_010 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60`
- Result: 10/10 records OK
- Code extraction: 10/10
- Compile: 10/10
- No-vis run: 10/10
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_010_nl2code_gold.jsonl`
- `batch_010_nl2code_gold_summary.json`
- `write_gold_rewrite_batch010.py`
- `precise_nl2code_writer_common.py`
- `validation_batch_010/validation_report.jsonl`
