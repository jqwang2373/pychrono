# Gold Rewrite Batch 007 Review

Status: validated API/NL expansion batch.

Purpose:

- Add API2NL/NL2API coverage for 9 remaining source files focused on tiny force, springs, contact, vibration, and prismatic-force comparisons.
- Continue the 4-record API grounding mix per demo:
  - `api2nl` short high-level request
  - `api2nl` parameter-specific request
  - `nl2api` high-level request to object graph
  - `nl2api` parameter-specific request to object graph

Records:

- Count: 36
- Task families:
  - `api2nl`: 18
  - `nl2api`: 18
- Prompt strengths:
  - `weak`: 18
  - `precise`: 18
- Quality tier: `gold_rewrite_v1_batch_007`

Covered demos:

1. `tiny_constant_force_mass_point`
   - Source: `pychrono_demos/ports/mass_point_force.py`
   - Key grounding: `ChForce`, `ChFunctionConst`, exact constant-acceleration check

2. `planar_joint_with_tsda_spring`
   - Source: `pychrono_demos/mbs/misc/planar.py`
   - Key grounding: `ChLinkLockPlanar`, `ChLinkTSDA`, coil spring visual

3. `spring_damper`
   - Source: `pychrono_demos/ports/stiff_spring_pendulum.py`
   - Key grounding: stiff TSDA pendulum under gravity with visible coil spring

4. `spring_damper`
   - Source: `pychrono_demos/ports/constrained_spring_with_x_load.py`
   - Key grounding: prismatic guide, constant x load, TSDA force/lock checks

5. `newton_cradle_restitution_rows`
   - Source: `pychrono_demos/ports/newtons_cradle_restitution.py`
   - Key grounding: four restitution rows, contact diagnostics, row kinetic energy

6. `spring_damper`
   - Source: `pychrono_demos/mbs/misc/tsda_builtin_vs_force_functor.py`
   - Key grounding: built-in TSDA vs `ForceFunctor` with force delta check

7. `vibration_isolation`
   - Source: `pychrono_demos/meaningful/seismic_isolation.py`
   - Key grounding: stiff vs isolated support springs under sinusoidal base input

8. `vibration_control`
   - Source: `pychrono_demos/meaningful/tuned_mass_damper.py`
   - Key grounding: two tower comparison with absorber mass and TMD force

9. `actuated_prismatic_joint`
   - Source: `pychrono_demos/mbs/misc/prismatic_force.py`
   - Key grounding: `ChLinkForce` vs equivalent `ChForce` on prismatic sliders

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Missing think blocks: 0
- `nl2api` JSON object graph parse errors: 0
- Provenance scan: clean

Artifacts:

- `batch_007_api_nl_gold.jsonl`
- `batch_007_api_nl_gold_summary.json`
- `write_gold_rewrite_batch007_api_nl.py`
