# Batch 021 Review

Status: finalized.

Batch 021 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records
- Visualization rule: generated scripts use visible shapes for mechanism bodies and spring endpoints; translational springs use `ChVisualShapeSpring`, torsional spring cues use `ChVisualShapeRotSpring`

Final batch files:

- `batch_021_final_quality.jsonl`
- `batch_021_final_quality_summary.json`
- `finalize_batch_021_quality.py`
- `validation_batch_021_final_quality/validation_report.jsonl`
- `batch_021_accepted_partial.jsonl`
- `batch_021_partial_quality_summary.json`
- `check_batch_021_partial_quality.py`
- `validation_batch_021_partial/validation_report.jsonl`
- `write_batch021_initial_records.py`

Curated runnable scripts:

- `abaqus_fem_hcb_import_curated.py`
- `acf_nonlinear_fem_block_curated.py`
- `sliding_ale_joint_legacy_name_curated.py`
- `main_system_extensions_mixed_curated.py`
- `rigid_chain_distance_revolute_curated.py`
- `rotor_fem_frequency_compare_curated.py`
- `complex_damped_eigen_scenes_curated.py`
- `constrained_ode2_ae_eigen_curated.py`
- `free_free_beam_eigenvalues_curated.py`
- `mass_spring_sensitivity_curated.py`
- `heavy_top_lie_rk4_python_curated.py`
- `lie_group_solver_comparison_curated.py`
- `lie_group_two_body_mbs_curated.py`
- `interactive_n_mass_oscillator_curated.py`
- `ffrf_rotor_acceleration_curated.py`
- `netgen_reduced_order_beam_curated.py`
- `ffrf_rotor_stress_modes_curated.py`
- `mass_spring_parameter_variation_curated.py`
- `ngsolve_hcb_pendulum_verify_curated.py`
- `cms_acme_slider_crank_curated.py`

Accepted demos:

1. `pychrono_demos/ports/abaqus_import_test.py`
   - Abaqus FEM import/HCB replay with five element blocks, constrained faces, node clouds, HCB displacement curves, tip sensors, and replayed tip-sum diagnostics.

2. `pychrono_demos/ports/acf_test.py`
   - Nonlinear FEM ACF block replay with a clamped left face, visible mesh nodes, deformed centerline, load cue, and tip/path diagnostics.

3. `pychrono_demos/ports/acnf_sliding_and_ale_joint_test.py`
   - Legacy-spelling sliding/ALE cableway with two rope paths, carrier wheel, gondolas, node markers, ALE drive arrow, and static/dynamic reference sum.

4. `pychrono_demos/ports/chatgpt_update.py`
   - Mixed rigid-body extension scene with distance/prismatic/revolute relationships, loaded body, mass points, coil spring-dampers, and spring-length diagnostics.

5. `pychrono_demos/ports/chatgpt_update2.py`
   - Rigid body plus two-link revolute chain with distance constraint guide, axis markers, load arrow, and distance/body-position diagnostics.

6. `pychrono_demos/ports/compare_abaqus_ansys_rotor_eigenfrequencies.py`
   - Rotor FEM eigenfrequency comparison with shaft/disc mesh, support coils, frequency bars, mode centerline, and f6 difference checks.

7. `pychrono_demos/ports/complex_eigenvalues_test.py`
   - Three damped eigenvalue scenes: mass-spring-damper, hinged beam with tip spring, and two-link Cartesian spring, all rendered with native coil visuals.

8. `pychrono_demos/ports/compute_ode2_ae_eigenvalues_test.py`
   - Constrained ODE2/AE eigen replay with hinged beam, rotary spring cue, Cartesian spring triad, and frequency diagnostics.

9. `pychrono_demos/ports/compute_ode2_eigenvalues_test.py`
   - Free-free beam eigenvalue check with bending mode curves, analytical/numerical frequency lists, and omega-difference diagnostics.

10. `pychrono_demos/ports/compute_sensitivities_example.py`
    - Mass-spring-damper sensitivity replay with guided mass, coil spring, rail, sensitivity bars, displacement, velocity, and spring-force diagnostics.

11. `pychrono_demos/ports/explicit_lie_group_integrator_python_test.py`
    - Python heavy-top Lie-group replay with pivot, top body, COM cue, omega/gravity arrows, and angular-velocity reference diagnostics.

12. `pychrono_demos/ports/explicit_lie_group_integrator_test.py`
    - Four-method explicit Lie-group solver comparison with side-by-side heavy tops, solver labels via diagnostics, and reference-delta output.

13. `pychrono_demos/ports/explicit_lie_group_mbs_test.py`
    - Two-body Lie-group MBS replay with visible rigid bodies, marker connector, Cartesian spring coil, gravity cues, and spring-force source values.

14. `pychrono_demos/ports/n_mass_oscillator_interactive.py`
    - Interactive 12-mass oscillator chain with harmonic driver, 13 coil-rendered TSDA springs, endpoint displacement diagnostics, and period output.

15. `pychrono_demos/ports/object_ffrf_reduced_order_accelerations.py`
    - Reduced-order rotor acceleration replay with shaft/disc mesh, support coils, unbalance marker, mode centerline, and acceleration-sum diagnostic.

16. `pychrono_demos/ports/object_ffrf_reduced_order_netgen.py`
    - Netgen reduced-order flexible beam with visible mesh nodes, support coils, tip marker, deflected centerline, and tip/path diagnostics.

17. `pychrono_demos/ports/object_ffrf_reduced_order_stress_modes_test.py`
    - FFRF rotor stress-mode replay with mesh node cloud, stress contour rings, support coils, and stress-mode metadata diagnostics.

18. `pychrono_demos/ports/parameter_variation_example.py`
    - Mass-spring-damper parameter variation replay with nominal oscillator, coil spring, rail, error-surface bars, and coarse/refined metrics.

19. `pychrono_demos/ports/pendulum_verify.py`
    - HCB pendulum verification replay with slender beam, clamp, visible nodes, tip sensor, gravity cue, mesh/analytical deflection checks.

20. `pychrono_demos/ports/slider_crank_cms_acme.py`
    - CMS ACME slider-crank replay with crank, conrod, piston, joint markers, piston rails, modal deflection line, torque cue, and slider position output.

Final validation evidence:

- Partial quality command: `python3 codex/sft_data/manual_review/check_batch_021_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_021_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_021_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `python3 codex/sft_data/manual_review/finalize_batch_021_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_021_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_021_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no blocked source keyword hits in the final JSONL, summaries, writer, quality checker, finalizer, or review.

Running totals:

- Finalized batches only: 21 batches, 424 demo-record slots, 2968 records, 848 runnable code records
- Unique source labels in finalized JSONL: 406

Next work:

- Continue batch 022 from the remaining uncovered PyChrono examples.
- Remaining count after this batch is roughly 66 uncovered candidate demos, so the expected full run is about 25 finalized batches depending on exclusions.
