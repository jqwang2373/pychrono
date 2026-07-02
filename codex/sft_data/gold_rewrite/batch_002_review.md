# Gold Rewrite Batch 002 Review

Status: validated mechanism batch.

Purpose:

- Expand the pilot from 3 records to a 20-record `nl2code` gold batch.
- Preserve the original user prompt from the validated broad corpus.
- Rewrite the assistant answer with a clearer compact `<think>` plan, runnable code, and short user-facing explanation.
- Keep local PyChrono code and validator output as the truth source.

Records:

- Count: 20
- Task family: `nl2code`
- Prompt policy: same prompt as the validated broad corpus
- Quality tier: `gold_rewrite_v1_batch_002`

Accepted records:

1. `pychrono_gold_rewrite_v1_000004_nl2code_free_mass_constant_velocity`
   - Source: `pychrono_demos/ports/mini_mass_point.py`
   - Mechanism: free visible sphere in zero gravity
   - No-vis check: constant-velocity exact x solution
   - Validator stdout: `x_error=-1.110e-14 speed=+0.50000000`

2. `pychrono_gold_rewrite_v1_000005_nl2code_prismatic_mass_baseline`
   - Source: `pychrono_demos/ports/mini_mass_1d.py`
   - Mechanism: one-dimensional visible slider with `ChLinkLockPrismatic`
   - No-vis check: exact x solution and y/z drift
   - Validator stdout: `x_error=-1.110e-14 y=+0.000e+00`

3. `pychrono_gold_rewrite_v1_000006_nl2code_shaft_rotor_constant_speed`
   - Source: `pychrono_demos/ports/mini_rotational_mass_1d.py`
   - Mechanism: `ChShaft` inertia with rotor visual
   - No-vis check: exact angle and omega
   - Validator stdout: `angle_error=-1.110e-14 omega=+0.50000000`

4. `pychrono_gold_rewrite_v1_000007_nl2code_mass_proportional_gravity`
   - Source: `pychrono_demos/ports/mini_load_mass_proportional.py`
   - Mechanism: 2 kg sphere with downward mass-proportional acceleration
   - No-vis check: exact z and vz under `a_z=-9.81`
   - Validator stdout: `vz_error=+3.508e-14 force_z=m*a=-19.`

5. `pychrono_gold_rewrite_v1_000008_nl2code_planar_mass_point`
   - Source: `pychrono_demos/ports/mini_mass_point_2d.py`
   - Mechanism: point mass constrained to xy plane
   - No-vis check: exact x and z-plane error
   - Validator stdout: `x_error=-1.110e-14 z_plane_error=-3.976e-46`

6. `pychrono_gold_rewrite_v1_000009_nl2code_planar_rigid_body`
   - Source: `pychrono_demos/ports/mini_rigid_body_2d.py`
   - Mechanism: visible rigid box translating and spinning in plane
   - No-vis check: exact x and wrapped z rotation
   - Validator stdout: `omega_z=+2.35619449`

7. `pychrono_gold_rewrite_v1_000010_nl2code_prismatic_spring_damper`
   - Source: `pychrono_demos/ports/mini_linear_spring_damper.py`
   - Mechanism: prismatic slider with `ChLinkTSDA`, coil spring, and 1 N load
   - No-vis check: x, spring force, and `F/k` scale
   - Validator stdout: `spring_force=-1.12515623 static_x=F/k=+0.00050000`

8. `pychrono_gold_rewrite_v1_000011_nl2code_coordinate_motor_offset`
   - Source: `pychrono_demos/ports/mini_coordinate_constraint.py`
   - Mechanism: linear position motor with smooth coordinate command
   - No-vis check: command tracking error
   - Validator stdout: `tracking_error=+4.337e-19`

9. `pychrono_gold_rewrite_v1_000012_nl2code_torsional_spring_damper`
   - Source: `pychrono_demos/ports/mini_torsional_spring_damper.py`
   - Mechanism: revolute arm with `ChLinkRSDA`
   - No-vis check: angle, omega, spring torque, static torque scale
   - Validator stdout: `spring_torque=+1.12515623 static_angle=T/k=+0.00050000`

10. `pychrono_gold_rewrite_v1_000013_nl2code_cartesian_bushing`
    - Source: `pychrono_demos/ports/mini_cartesian_spring_damper.py`
    - Mechanism: Cartesian bushing with coil visual cue
    - No-vis check: displacement, bushing force, and static y scale
    - Validator stdout: `static_y=F/k=-0.00100000 bushing_force=(+0.000000,-4.996832,+0.000000)`

11. `pychrono_gold_rewrite_v1_000014_nl2code_nonlinear_coordinate_spring`
    - Source: `pychrono_demos/ports/mini_coordinate_spring_damper.py`
    - Mechanism: prismatic mass with nonlinear TSDA force functor
    - No-vis check: link force against analytic nonlinear force
    - Validator stdout: `spring_force=-1.17874636 analytic_force=-1.17874636`

12. `pychrono_gold_rewrite_v1_000015_nl2code_rigid_body_bushing_launch`
    - Source: `pychrono_demos/ports/mini_rigid_body_spring_damper.py`
    - Mechanism: visible box launched against translational bushing
    - No-vis check: y, vy, bushing force, energy proxy
    - Validator stdout: `visual_spring_length=+26.310369 bodies=3 links=2`

13. `pychrono_gold_rewrite_v1_000016_nl2code_tiny_force_mass`
    - Source: `pychrono_demos/ports/mass_point_force.py`
    - Mechanism: 10 kg sphere under 0.001 N constant force
    - No-vis check: exact constant-acceleration x/vx
    - Validator stdout: `x_error=+1.000e-08 vx_error=+2.067e-19`

14. `pychrono_gold_rewrite_v1_000017_nl2code_rolling_disc_contact`
    - Source: `pychrono_demos/ports/rolling_disc.py`
    - Mechanism: thin wheel rolling on contact plane
    - No-vis check: rolling speed, slip error, contact count
    - Validator stdout: `slip_error=-0.007058 contacts=3`

15. `pychrono_gold_rewrite_v1_000018_nl2code_planar_joint_tsda`
    - Source: `pychrono_demos/mbs/misc/planar.py`
    - Mechanism: planar-constrained box pulled by coil-rendered TSDA
    - No-vis check: planar violation, max z, spring length/force
    - Validator stdout: `planar_violation=+1.354e-09`

16. `pychrono_gold_rewrite_v1_000019_nl2code_distance_pendulum`
    - Source: `pychrono_demos/ports/distance_constraint_pendulum.py`
    - Mechanism: visible bob constrained by fixed-distance pendulum link
    - No-vis check: distance, length error, max length error, energy proxy
    - Validator stdout: `length_error=+2.37717958e-06`

17. `pychrono_gold_rewrite_v1_000020_nl2code_stiff_spring_pendulum`
    - Source: `pychrono_demos/ports/stiff_spring_pendulum.py`
    - Mechanism: bob under gravity connected to anchor by stiff damped TSDA
    - No-vis check: length, stretch, spring force, position, speed
    - Validator stdout: `stretch=+2.602917e-03 spring_force=-17.314155`

18. `pychrono_gold_rewrite_v1_000021_nl2code_constrained_spring_x_load`
    - Source: `pychrono_demos/ports/constrained_spring_with_x_load.py`
    - Mechanism: prismatic mass with x load and coil spring-damper
    - No-vis check: displacement, transverse lock, spring force
    - Validator stdout: `displacement=+0.009401 static_ref=+0.010000`

19. `pychrono_gold_rewrite_v1_000022_nl2code_momentum_transfer_contacts`
    - Source: `pychrono_demos/meaningful/momentum_transfer.py`
    - Mechanism: nearly elastic contact row transferring momentum between spheres
    - No-vis check: contact count, velocities, momentum delta
    - Validator stdout: `sphere_count=7 contact_count=5 momentum_delta=-8.8818e-16`

20. `pychrono_gold_rewrite_v1_000023_nl2code_newton_cradle_restitution_rows`
    - Source: `pychrono_demos/ports/newtons_cradle_restitution.py`
    - Mechanism: side-by-side Newton-cradle rows with different restitution
    - No-vis check: contacts, row reports, velocities, kinetic energy
    - Validator stdout: `contacts=16 max_contacts=16 rows=4 spheres=20`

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

- Command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/gold_rewrite/batch_002_nl2code_gold.jsonl --out-dir codex/sft_data/gold_rewrite/validation_batch_002 --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Result: 20/20 records OK
- Code extraction: 20/20
- Compile: 20/20
- No-vis run: 20/20
- Failed: 0
- Skipped: 0

Artifacts:

- `batch_002_nl2code_gold.jsonl`
- `batch_002_nl2code_gold_summary.json`
- `write_gold_rewrite_batch002.py`
- `validation_batch_002/validation_report.jsonl`
- `scripts/000004_nl2code_free_mass_constant_velocity.py` through `scripts/000023_nl2code_newton_cradle_restitution_rows.py`
