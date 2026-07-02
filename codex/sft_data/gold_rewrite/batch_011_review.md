# Gold Rewrite Batch 011 Review

Status: validated precise `nl2code` batch.

Purpose:

- Continue precise runnable-code coverage for the current gold subset.
- Add parameter-specific `nl2code` prompts for contact, spring, vibration, linkage, and rotational mechanisms.
- Reuse locally validated runnable code and revalidate the extracted code for this batch.

Records:

- Count: 10
- Task family: `nl2code`
- Prompt strength: `precise`
- Quality tier: `gold_rewrite_v1_batch_011`

Covered demos:

1. `spring_damper`
   - Source: `pychrono_demos/ports/constrained_spring_with_x_load.py`
   - Key request: 1 kg prismatic mass, 10 N x-force, TSDA L0=1.0 m, k=1000, c=80, coil visual

2. `contact`
   - Source: `pychrono_demos/meaningful/momentum_transfer.py`
   - Key request: one incoming sphere, six targets, radius 0.35 m, restitution 0.92, momentum delta

3. `newton_cradle_restitution_rows`
   - Source: `pychrono_demos/ports/newtons_cradle_restitution.py`
   - Key request: four restitution rows 1.0, 0.95, 0.8, 0.1

4. `spring_damper`
   - Source: `pychrono_demos/mbs/misc/tsda_builtin_vs_force_functor.py`
   - Key request: built-in TSDA vs custom `ForceFunctor`, same linear force law

5. `vibration_isolation`
   - Source: `pychrono_demos/meaningful/seismic_isolation.py`
   - Key request: stiff vs isolated structures on sinusoidal base x=0.35*sin(2*pi*1.15*t)

6. `vibration_control`
   - Source: `pychrono_demos/meaningful/tuned_mass_damper.py`
   - Key request: plain tower vs tower with 2 kg absorber and tuned TSDA

7. `actuated_prismatic_joint`
   - Source: `pychrono_demos/mbs/misc/prismatic_force.py`
   - Key request: `ChLinkForce` vs equivalent `ChForce`, sinusoidal 4 N at 1 Hz

8. `kinematic_linkage`
   - Source: `pychrono_demos/mbs/slider_crank/slider_crank.py`
   - Key request: crank radius 0.4 m, rod length 1.5 m, motor speed pi rad/s, piston geometry check

9. `shaft_coupling`
   - Source: `pychrono_demos/mbs/universal_joint/universal_joint_simulation.py`
   - Key request: two shafts, bend angle pi/6, input ramp 1 rad/s, universal-joint speed ratio

10. `rotational_spring_damper`
    - Source: `pychrono_demos/mbs/misc/rot_spring.py`
    - Key request: tilted revolute joint, RSDA `TorqueFunctor`, rest angle pi/6, k=40, c=2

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

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_011_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_011 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 60`
- Result: 10/10 records OK
- Code extraction: 10/10
- Compile: 10/10
- No-vis run: 10/10
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_011_nl2code_gold.jsonl`
- `batch_011_nl2code_gold_summary.json`
- `write_gold_rewrite_batch011.py`
- `validation_batch_011/validation_report.jsonl`
