# Gold Rewrite Batch 009 Review

Status: validated precise `nl2code` batch.

Purpose:

- Start the second runnable-code pass: add precise parameterized `nl2code` records for demos that already had weak `nl2code`.
- Keep the same validated Python code paths, but rewrite the user request and compact `<think>` as a precise engineering request.
- Revalidate the extracted code for this batch.

Records:

- Count: 10
- Task family: `nl2code`
- Prompt strength: `precise`
- Quality tier: `gold_rewrite_v1_batch_009`

Covered demos:

1. `linear_tsda_spring_mass`
   - Source: `pychrono_demos/ports/mini_spring_damper.py`
   - Key request: 1 kg sphere, x=1.05 m, rest length 1.0 m, k=100 N/m, c=1 Ns/m, coil visual

2. `distance_constraint_mass`
   - Source: `pychrono_demos/ports/mini_distance_constraint.py`
   - Key request: 50 kg sphere, fixed anchor, `ChLinkDistance` target 1.0 m

3. `revolute_z_torque`
   - Source: `pychrono_demos/ports/mini_revolute_z.py`
   - Key request: revolute-Z arm, inertia_z=1.0, constant `ForceRz` torque 1.0 N m

4. `free_mass_point_constant_velocity`
   - Source: `pychrono_demos/ports/mini_mass_point.py`
   - Key request: free 1 kg sphere, p0=[1.5,1,0], v0=[0.5,0,0], no links or loads

5. `prismatic_mass_1d`
   - Source: `pychrono_demos/ports/mini_mass_1d.py`
   - Key request: 1 kg slider, `ChLinkLockPrismatic`, exact x motion and y/z drift

6. `shaft_rotational_mass_1d`
   - Source: `pychrono_demos/ports/mini_rotational_mass_1d.py`
   - Key request: `ChShaft` inertia 1.0, theta0=1.5 rad, omega0=0.5 rad/s, rotor visual

7. `mass_proportional_gravity_load`
   - Source: `pychrono_demos/ports/mini_load_mass_proportional.py`
   - Key request: 2 kg sphere, acceleration [0,0,-9.81], exact z/vz

8. `planar_mass_point_2d`
   - Source: `pychrono_demos/ports/mini_mass_point_2d.py`
   - Key request: 1 kg point constrained to xy by `ChLinkLockPlanar`

9. `planar_rigid_body_2d`
   - Source: `pychrono_demos/ports/mini_rigid_body_2d.py`
   - Key request: box with vx=0.5, yaw pi/4, omega_z=0.75*pi

10. `prismatic_linear_spring_damper`
    - Source: `pychrono_demos/ports/mini_linear_spring_damper.py`
    - Key request: prismatic slider, TSDA k=2000 N/m, c=20 Ns/m, 1 N x load, coil visual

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

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_009_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_009 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60`
- Result: 10/10 records OK
- Code extraction: 10/10
- Compile: 10/10
- No-vis run: 10/10
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_009_nl2code_gold.jsonl`
- `batch_009_nl2code_gold_summary.json`
- `write_gold_rewrite_batch009.py`
- `validation_batch_009/validation_report.jsonl`
