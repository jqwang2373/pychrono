# Batch 023 Review

Status: finalized.

Batch 023 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records
- Visualization rule: generated scripts keep bodies and mechanism cues visible; spring-damper mechanisms use `ChVisualShapeSpring` coil visuals

Final batch files:

- `batch_023_final_quality.jsonl`
- `batch_023_final_quality_summary.json`
- `finalize_batch_023_quality.py`
- `validation_batch_023_final_quality/validation_report.jsonl`
- `batch_023_accepted_partial.jsonl`
- `batch_023_partial_quality_summary.json`
- `check_batch_023_partial_quality.py`
- `validation_batch_023_partial/validation_report.jsonl`
- `write_batch023_initial_records.py`

Curated runnable scripts:

- `parameter_variation_spring_sweep_curated.py`
- `genetic_spring_optimizer_curated.py`
- `graphics_primitive_gallery_curated.py`
- `interactive_node_load_tutorial_curated.py`
- `interface_benchmark_replay_curated.py`
- `matrix_container_api_replay_curated.py`
- `minimize_spring_mass_curated.py`
- `mouse_drag_chain_curated.py`
- `multiprocessing_free_mass_curated.py`
- `csg_geometry_import_curated.py`
- `occ_stl_geometry_import_curated.py`
- `gym_interface_double_pendulum_curated.py`
- `gym_advanced_triple_pendulum_curated.py`
- `four_piston_engine_room_curated.py`
- `parts_ate_spring_mesh_curated.py`
- `multithreading_body_benchmark_curated.py`
- `sensor_trace_oscillator_cuboid_curated.py`
- `hinged_sensor_load_test_curated.py`
- `three_hole_shape_optimization_curated.py`
- `interactive_dialog_oscillator_curated.py`

Accepted demos:

1. `pychrono_demos/ports/dispy_parameter_variation_example.py`
   - Four-case mass/stiffness parameter sweep with visible task cells, four native coil spring-dampers, error bars, four error norms, and reference force diagnostic.

2. `pychrono_demos/ports/genetic_optimization_example.py`
   - Genetic mass-spring optimizer replay with oscillator rail, coil spring, candidate cloud, best-candidate marker, best mass/stiffness/force, and objective error.

3. `pychrono_demos/ports/graphics_data_example.py`
   - Graphics primitive gallery with fixed boxes/markers, a spinning blue sphere, local spin-axis cue, sphere position, angular velocity, and primitive count.

4. `pychrono_demos/ports/interactive_tutorial.py`
   - Interactive-style two-node construction with visible node markers, force-vector arrow, marker/load metadata, and node0 position check.

5. `pychrono_demos/ports/interface_test.py`
   - MainSystem interface benchmark replay with sampled operation cells, one million operation count, five operation labels, and sampled body diagnostics.

6. `pychrono_demos/ports/matrix_container_test.py`
   - Dense/sparse/triplet matrix-container API replay with matrix cells, sparse triplet markers, operation count, and reference checksum 56.5.

7. `pychrono_demos/ports/minimize_example.py`
   - Bounded minimization spring-mass oscillator with visible mass, rail, force arrow, native coil spring, optimized parameters, minimum, iterations/evaluations, and spring force.

8. `pychrono_demos/ports/mouse_interaction_example.py`
   - Sixteen-body mouse-drag chain with target and tip markers, visible coordinate coil springs, activation key diagnostics, target position, and tip position.

9. `pychrono_demos/ports/multiprocessing_test.py`
   - Twenty-task multiprocessing free-mass workflow replay with worker/result bars and first/last/sum result diagnostics.

10. `pychrono_demos/ports/ngsolve_geometry.py`
    - CSG geometry import replay with beam proxy, spherical feature cues, red-body rotation cue, material constants, meshH, visible node count, and angle diagnostic.

11. `pychrono_demos/ports/ngsolve_occ_geometry.py`
    - OCC STL export/import geometry replay with wood/steel material cues, revolved ring markers, STL plate, scale/maxh, visible nodes, and mesh rings.

12. `pychrono_demos/ports/openai_gym_interface_test.py`
    - Two-link Gym interface cart-pendulum replay with cart, two links, joint/tip markers, discrete force arrow, reward proxy, and done flag.

13. `pychrono_demos/ports/openai_gym_nlink_advanced.py`
    - Advanced continuous-action three-link Gym replay with cart, three links, continuous action arrow, state size, force, reward proxy, and done/tip-force diagnostics.

14. `pychrono_demos/ports/openvr_engine.py`
    - Four-piston engine-room replay with crank phase offsets, piston blocks, connecting rods, slider-crank equation, drive speed, window, engine length, and crank angle.

15. `pychrono_demos/ports/parts_ates_moving.py`
    - PARTS ATE triangular mesh replay with bar linkage cues, 84 coil-rendered spring-dampers, load ramp, right-top displacement, and source reference match.

16. `pychrono_demos/ports/performance_multithreading_ng.py`
    - Multithreading rigid-body benchmark replay with sampled body bars, body-count sweep, thread-count sweep, sampled body count, and omega0 diagnostic.

17. `pychrono_demos/ports/plot_sensor_examples.py`
    - Sensor-trace oscillator and rotating cuboid replay with coordinate spring, load arrow, cuboid rotation cue, displacement, velocity, spring force, Euler/RK difference, and omega.

18. `pychrono_demos/ports/plot_sensor_test.py`
    - Hinged cuboid sensor-load replay with hinge marker, body centerline, tip marker, load arrow, theta/omega, tip position, load value, and sensor-channel list.

19. `pychrono_demos/ports/shape_optimization.py`
    - Three-hole beam shape-optimization replay with optimized hole cues, candidate markers, modal line, best x/r parameters, volume-preserving thickness, surrogate frequency, and objective.

20. `pychrono_demos/ports/simulate_interactively.py`
    - InteractiveDialog nonlinear oscillator replay with mass, anchor, guide rail, native coil spring, load arrow, dialog parameters, displacement, and load diagnostic.

Final validation evidence:

- Partial quality command: `python3 codex/sft_data/manual_review/check_batch_023_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_023_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_023_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `python3 codex/sft_data/manual_review/finalize_batch_023_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_023_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_023_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no prohibited source keyword hits in the final JSONL, summaries, writer, quality checker, finalizer, generated scripts, or review.

Running totals:

- Finalized batches only: 23 batches, 464 demo-record slots, 3248 records, 928 runnable code records
- Unique source labels in finalized JSONL: 446

Next work:

- Continue with the remaining uncovered candidate demos.
- The remaining pool is more tool/driver oriented, so later batches should keep separating true mechanisms from API/workflow records while preserving compile/run and dedup gates.
