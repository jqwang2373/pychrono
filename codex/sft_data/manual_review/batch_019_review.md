# Batch 019 Review

Status: finalized.

Batch 019 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records

Final batch files:

- `batch_019_final_quality.jsonl`
- `batch_019_final_quality_summary.json`
- `finalize_batch_019_quality.py`
- `validation_batch_019_final_quality/validation_report.jsonl`
- `batch_019_accepted_partial.jsonl`
- `batch_019_partial_quality_summary.json`
- `check_batch_019_partial_quality.py`
- `validation_batch_019_partial/validation_report.jsonl`
- `write_batch019_initial_records.py`

Curated runnable scripts:

- `ale_ancf_pipe_curated.py`
- `ale_discrete_masses_curated.py`
- `ale_mass_postprocessing_curated.py`
- `ge_beam_2d_diagonal_load_curated.py`
- `ge_beam_3d_twist_curated.py`
- `ge_beam_static_cases_curated.py`
- `ge_beam_grid_2d_curated.py`
- `ge_l_shape_beam_curated.py`
- `ge_pendulum_explicit_nodes_curated.py`
- `ge_pendulum_generated_beam_curated.py`
- `kt_rotated_axis_tree_curated.py`
- `kt_two_formulations_curated.py`
- `kt_mbs_comparison_set_curated.py`
- `kt_tip_constraint_chain_curated.py`
- `ur5_numerical_ik_curated.py`
- `human_puma_contact_curated.py`
- `rolling_foot_legged_robot_curated.py`
- `puma_redundant_torque_curated.py`
- `puma_torsional_spring_damper_curated.py`
- `puma_digging_cup_particles_curated.py`

Accepted demos:

1. `pychrono_demos/ports/ale_ancf_pipe.py`
   - ALE ANCF pipe replay with 16 elements, 17 visible nodes, vALE=10, midpoint sag sensor, material-flow markers, and gravity/flow cues.
   - Diagnostics: elements, nodes, vALE, ALE coordinate, midpoint sensor, tip, path length, bodies, and links.

2. `pychrono_demos/ports/fixed_fixed_ancf_ale_discrete_masses.py`
   - Fixed-fixed ALE cable with sliding discrete masses, ramped material speed, beam centerline, mass connector ticks, and amplitude estimate.
   - Diagnostics: L, element count, mass count, vALE target/current, ALE coordinate, tip, path length, bodies, and links.

3. `pychrono_demos/ports/fixed_fixed_ancf_ale_discrete_masses_postprocessing.py`
   - Discrete-mass ALE postprocessing replay with mass-factor list, element-count study cue, sixteen sliding masses, and nominal amplitude.
   - Diagnostics: L, elements, masses, vALE, ALE coordinate, nominal amplitude, tip, bodies, and links.

4. `pychrono_demos/ports/geometrically_exact_beam_2d_test.py`
   - 45-degree 2D geometrically exact beam with 16 elements, diagonal tip force, negative tip torque, visible nodes, and source tip-y target.
   - Diagnostics: elements, nodes, EA, EI, GA, force, torque, tip, bodies, and links.

5. `pychrono_demos/ports/geometrically_exact_beam_3d_test.py`
   - 3D geometrically exact beam torque replay with eight elements, fixed root, twisted centerline, torque arc, and tip-z response.
   - Diagnostics: elements, nodes, L, E, radius, torque, tip, path length, bodies, and links.

6. `pychrono_demos/ports/geometrically_exact_beam_test.py`
   - Five-case static/load benchmark including linear cantilever, large cantilever, general bending, and two Princeton beam loads.
   - Diagnostics: case count, reference sum, case tip displacements, path length, bodies, and links.

7. `pychrono_demos/ports/grid_geom_exact_beam_2d.py`
   - 16 by 4 geometrically exact beam grid with 64 nodes, 72 beam elements, fixed left column, vertical tie columns, and four downward tip loads.
   - Diagnostics: grid dimensions, node count, horizontal/vertical element counts, total elements, tip, bodies, and links.

8. `pychrono_demos/ports/l_shape_geom_exact_beam_2d.py`
   - Eight-element L-shaped beam with fixed root, horizontal tip load, visible corner nodes, L reference, and source tip-y check.
   - Diagnostics: elements, nodes, EA, EI, GA, tip load, tip, bodies, and links.

9. `pychrono_demos/ports/pendulum_geom_exact_beam_2d.py`
   - Explicit-node flexible beam pendulum with 10 beam elements, root revolute cue, gravity arrow, tip trace, and beam-length diagnostic.
   - Diagnostics: elements, nodes, theta, EA, EI, GA, tip, path length, bodies, and links.

10. `pychrono_demos/ports/pendulum_geom_exact_beam_2d_simple.py`
    - Generated straight-beam pendulum variant with root x/y fixed, free rotation cue, generated node path, and short-run tip state.
    - Diagnostics: elements, nodes, generated-beam flag, theta, EA, EI, tip, path length, bodies, and links.

11. `pychrono_demos/ports/kinematic_tree_test.py`
    - Five-link rotated-axis kinematic tree with source joint transforms, RevoluteZ joint cues, gravity, sum-q diagnostic, and joint-gap check.
    - Diagnostics: link count, length, gravity, joint count, q sum, tip, path length, bodies, and links.

12. `pychrono_demos/ports/kinematic_tree_and_mbs.py`
    - Paired KT T66 and KT cpp five-link chains using the same rotated joint frames, offset side by side for formulation comparison.
    - Diagnostics: link count, length, joint count, q sum, case angle delta, tip, path length, bodies, and links.

13. `pychrono_demos/ports/kinematic_tree_and_mbs_test.py`
    - Three paired MBS/kinematic-tree mechanisms: 3D mechanism, inverted pendulum, and tree structure with cart and tip comparison cues.
    - Diagnostics: case count, link length, joint count, q sum, sensor sum, tip, path length, bodies, and links.

14. `pychrono_demos/ports/kinematic_tree_constraint_test.py`
    - Two cart-chain variants with prismatic cart control, four RevoluteZ links, and a y-only tip constraint analogue.
    - Diagnostics: link count, length, P/D control constants, joint count, q sum, tip, bodies, and links.

15. `pychrono_demos/ports/inverse_kinematics_numerical_example.py`
    - UR5 numerical inverse-kinematics target solve with target pose, solved joint vector, target frame, iteration path, and pose-error checks.
    - Diagnostics: target position, joint count, q sum, position error, rotation error, iterations, tip, bodies, and links.

16. `pychrono_demos/ports/human_robot_interaction.py`
    - Human arm and PUMA proximity replay with human chain, robot chain, hand/TCP contact spheres, and gap diagnostic.
    - Diagnostics: human joint count, robot joint count, contact spheres, hand pose, TCP pose, gap, tip, bodies, and links.

17. `pychrono_demos/ports/legged_robot.py`
    - Rolling-foot legged robot replay with foot disc, lower leg, femoral link, torso, knee/hip target indicators, and torque proxy.
    - Diagnostics: foot radius, leg/femoral lengths, leg/body angles, torque proxy, tip, bodies, and links.

18. `pychrono_demos/ports/serial_robot_test.py`
    - Six-axis PUMA redundant-coordinate torque replay with joint trajectory, static torque compensation cue, damping path, and TCP position.
    - Diagnostics: joint count, q sum, qd norm, torque scaled sum, max damping path, TCP, tip, bodies, and links.

19. `pychrono_demos/ports/serial_robot_tsd.py`
    - Six-axis PUMA torsional spring-damper replay with joint damping demands and six visible `ChVisualShapeRotSpring` torsional coils.
    - Diagnostics: joint count, q sum, qd norm, max TSD damping, TCP, tip, bodies, and links.

20. `pychrono_demos/ports/serial_robot_kinematic_tree_digging.py`
    - PUMA digging-cycle replay with cup tool, particle-bin visuals, sampled particle bed, cyclic joint trajectory, and cup/TCP checks.
    - Diagnostics: cycle time, joint count, q sum, qd norm, TCP, cup position, bed-particle count, tip, bodies, and links.

Final validation evidence:

- Partial quality command: `conda run -n chrono python codex/sft_data/manual_review/check_batch_019_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_019_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_019_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `conda run -n chrono python codex/sft_data/manual_review/finalize_batch_019_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_019_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_019_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no old provenance keyword hits in the final JSONL, summary, writer, quality checker, finalizer, generated scripts, or review.

Running totals:

- Finalized batches only: 19 batches, 384 demos, 2688 records, 768 runnable code records
- Current active corpus state: 19 finalized batches, no partial batch currently open

Next work:

- Start batch 020 from the remaining uncovered PyChrono examples.
- Continue prioritizing meaningful mechanisms over helper/test-runner files, especially robotics, control, contact, particles, sensors, and vehicle examples.
