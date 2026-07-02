# Batch 020 Review

Status: finalized.

Batch 020 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records

Final batch files:

- `batch_020_final_quality.jsonl`
- `batch_020_final_quality_summary.json`
- `finalize_batch_020_quality.py`
- `validation_batch_020_final_quality/validation_report.jsonl`
- `batch_020_accepted_partial.jsonl`
- `batch_020_partial_quality_summary.json`
- `check_batch_020_partial_quality.py`
- `validation_batch_020_partial/validation_report.jsonl`
- `write_batch020_initial_records.py`

Curated runnable scripts:

- `ancf_ale_convergence_curated.py`
- `ancf_ale_moving_mass_factor_curated.py`
- `ancf_two_cable_gondola_curated.py`
- `ancf_output_sensor_curated.py`
- `ancf_sliding_ale_joint_curated.py`
- `ancf_large_bending_cable_curated.py`
- `sphere_triangle_quad_contact_curated.py`
- `laser_scanner_mecanum_curated.py`
- `mecanum_robot_lidar_curated.py`
- `moving_ground_robot_redundant_curated.py`
- `rigid_rotor_nutation_curated.py`
- `velocity_verlet_spring_oscillator_curated.py`
- `symbolic_mass_spring_lattice_curated.py`
- `symbolic_nonlinear_spring_curated.py`
- `stiff_flyball_governor_curated.py`
- `flyball_governor_kt_curated.py`
- `iftomm_distance_pendulum_curated.py`
- `ur5_urdf_trajectory_curated.py`
- `puma_interactive_limits_curated.py`
- `spot_quadruped_urdf_curated.py`

Accepted demos:

1. `pychrono_demos/ports/all_tests_convergence_parameter_variation.py`
   - ANCF/ALE convergence parameter sweep with fixed-fixed beam, material-flow markers, element-refinement curves, and ALE coordinate diagnostics.

2. `pychrono_demos/ports/all_tests_moving_mass_factor.py`
   - Moving-mass-factor replay with fixed-fixed analytical frequency branches, ALE flow state, and frequency-list diagnostics.

3. `pychrono_demos/ports/ancf_moving_rigidbody_test.py`
   - Two-cable moving rigid-body cableway with suspension/haulage paths, carrier wheel, gondola body, hanger, and contact-segment count.

4. `pychrono_demos/ports/ancf_output_test.py`
   - Cable2D sensor-output replay with visible nodes, sensor body marker, tip velocity/acceleration diagnostics, and root clamp.

5. `pychrono_demos/ports/ancf_sliding_and_ale_joint_test.py`
   - Sliding/ALE joint cableway replay with two ropes, carrier contact, friction flag, and ramped load cue.

6. `pychrono_demos/ports/ancf_tests_2.py`
   - Large-bending ANCF Cable2D torque replay with curved cable centerline, node markers, torque arrow, curvature, and polyline-length checks.

7. `pychrono_demos/ports/create_sphere_triangle_contact.py`
   - SMC sphere contact comparison over two patch styles, with colored moving spheres, contact material constants, average height, and position norm.

8. `pychrono_demos/ports/laser_scanner_test.py`
   - Compact mecanum vehicle with lidar ray fan, obstacle cylinders, pose replay, hit count, and range statistics.

9. `pychrono_demos/ports/mobile_mecanum_wheel_robot_with_lidar.py`
   - Larger mecanum robot with 50 lidar rays, wheel-speed signs, 360-degree scan, and obstacle range diagnostics.

10. `pychrono_demos/ports/moving_ground_robot_test.py`
    - Six-joint redundant-coordinate robot replay with joint vector, trajectory path, TCP proxy, torque sum, and damping-path diagnostics.

11. `pychrono_demos/ports/rigid_rotor_3d_nutation.py`
    - Nutating Laval rotor replay with rotor disk, shaft, spin-axis cue, bearing coil visual, and pulse-load state.

12. `pychrono_demos/ports/velocity_verlet_test.py`
    - Conservative mass-spring oscillator with real `ChLinkTSDA`, `ChVisualShapeSpring` coil, Velocity Verlet step check, and exact-position formula.

13. `pychrono_demos/ports/symbolic_user_function_masses.py`
    - Symbolic 25x4x4 mass-spring lattice with node families, representative coil springs, active-source-count diagnostics, and gated spring-force equation.

14. `pychrono_demos/ports/symbolic_user_function_test.py`
    - Nonlinear symbolic spring with sinusoidal load, visible mass, native coil visual, compact scalar integrator, and force diagnostics.

15. `pychrono_demos/ports/stiff_flyball_governor2.py`
    - Stiff flyball governor with vertical shaft, sliding sleeve, two rods/flyballs, and two sleeve-to-rod TSDA coil springs.

16. `pychrono_demos/ports/stiff_flyball_governor_kt.py`
    - Kinematic-tree flyball governor replay with high-stiffness spring constants, spring-length checks, sleeve height, and shaft-speed diagnostics.

17. `pychrono_demos/ports/pendulum_iftomm_benchmark.py`
    - IFToMM one-meter pendulum with `ChLinkDistance`, visible pivot/bob, segment visualization, distance-error, and energy checks.

18. `pychrono_demos/ports/serial_robot_urdf.py`
    - UR5 URDF trajectory replay with six-link chain, TCP diagnostic, trajectory segment count, and joint-vector sum.

19. `pychrono_demos/ports/serial_robot_interactive_limits.py`
    - PUMA interactive-limits replay with six torsional spring visuals, limit cues, Cartesian drag coil, and joint-limit diagnostics.

20. `pychrono_demos/ports/spot_model.py`
    - Spot-like quadruped replay with floating base, four visible legs, hip/knee/foot markers, contact-height source value, and minimum foot height.

Final validation evidence:

- Partial quality command: `python3 codex/sft_data/manual_review/check_batch_020_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_020_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_020_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `python3 codex/sft_data/manual_review/finalize_batch_020_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_020_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_020_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no blocked provenance keyword hits in the final JSONL, summaries, writer, quality checker, finalizer, generated scripts, or review.

Running totals:

- Finalized batches only: 20 batches, 404 demo-record slots, 2828 records, 808 runnable code records
- Unique source labels in finalized JSONL: 386

Next work:

- Continue batch 021 from the remaining uncovered PyChrono examples.
- Keep prioritizing demos with real physics mechanisms, sensors, contact, vehicles, robotics, springs, and validation diagnostics.
