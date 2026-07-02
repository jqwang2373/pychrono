# Gold Rewrite Batch 001 Review

Status: validated pilot batch.

Purpose:

- Test the new high-quality rewrite flow before rewriting hundreds of records.
- Preserve the original user prompt.
- Rewrite only the assistant answer into a cleaner, more teaching-oriented `nl2code` response.
- Keep local PyChrono source/API/validator as truth.

Records:

- Count: 3
- Task family: `nl2code`
- Prompt policy: same prompt as the validated broad corpus
- Domains:
  - `linear_tsda_spring_mass`
  - `distance_constraint_mass`
  - `revolute_z_torque`

Accepted records:

1. `pychrono_gold_rewrite_v1_000001_nl2code_spring_mass`
   - Source: `pychrono_demos/ports/mini_spring_damper.py`
   - Mechanism: 1 kg visible sphere, zero gravity, `ChLinkTSDA`, rest length 1.0 m, initial length 1.05 m, `k=100`, `c=1`
   - Visualization: visible anchor, visible mass sphere, native `ChVisualShapeSpring` coil
   - No-vis check: length, extension, link force, analytic force from `F=-k(x-L0)-c*v`
   - Validator stdout: `spring_length=+0.98311140 extension=-0.01688860 link_force=+2.10122108 analytic_force=+2.10122108`

2. `pychrono_gold_rewrite_v1_000002_nl2code_distance_constraint`
   - Source: `pychrono_demos/ports/mini_distance_constraint.py`
   - Mechanism: 50 kg visible sphere constrained to remain 1 m from a fixed anchor under gravity
   - Visualization: visible anchor, visible mass, visible segment cue
   - Physical constraint: `ChLinkDistance`, with the segment used only as visual cue
   - No-vis check: current distance and `length_error`
   - Validator stdout: `distance=+1.00000191 length_error=+1.910e-06`

3. `pychrono_gold_rewrite_v1_000003_nl2code_revolute_torque`
   - Source: `pychrono_demos/ports/mini_revolute_z.py`
   - Mechanism: visible rigid arm constrained by `ChLinkLockRevolute`, driven by active `ForceRz` torque
   - Visualization: arm box, hub cylinder, tip sphere
   - No-vis check: angle, local `omega_z`, expected `omega_z=tau/Izz*t`
   - Validator stdout: `rz=+0.02010000 wz=+0.20000000 expected_wz=+0.20000000`

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Duplicate think blocks: 0
- Duplicate code blocks: 0
- Missing think: 0
- Missing code: 0
- Missing `--no-vis`: 0

Validation:

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_001_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_001 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Result: 3/3 records OK
- Code extraction: 3/3
- Compile: 3/3
- No-vis run: 3/3
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_001_nl2code_gold.jsonl`
- `batch_001_nl2code_gold_summary.json`
- `write_gold_rewrite_batch001.py`
- `validation_batch_001/validation_report.jsonl`
- `scripts/000001_nl2code_spring_mass.py`
- `scripts/000002_nl2code_distance_constraint.py`
- `scripts/000003_nl2code_revolute_torque.py`

Next batch recommendation:

- Expand to 20-30 `nl2code` examples after reviewing this pilot.
- Prefer mechanism classes with clear physics checks: spring-damper, pendulum, slider-crank, contact, FEA cable/beam, vehicle subsystem demos.
- Keep workflow/test-runner records out of the gold rewrite subset unless the user explicitly wants workflow data.
