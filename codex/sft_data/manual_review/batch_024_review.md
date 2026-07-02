# Batch 024 Review

Status: finalized.

Batch 024 contains 29 manually reviewed standalone PyChrono demos:

- Records: 203
- Runnable code records: 58
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 203/203 records OK, 58/58 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 29/29 demos have exactly 7 accepted records
- Visualization rule: generated scripts keep bodies and mechanism cues visible; TSDA and cable mechanisms use `ChVisualShapeSpring` coil visuals

Final batch files:

- `batch_024_final_quality.jsonl`
- `batch_024_final_quality_summary.json`
- `finalize_batch_024_quality.py`
- `validation_batch_024_final_quality/validation_report.jsonl`
- `batch_024_accepted_partial.jsonl`
- `batch_024_partial_quality_summary.json`
- `check_batch_024_partial_quality.py`
- `validation_batch_024_partial/validation_report.jsonl`
- `write_batch024_initial_records.py`

Curated runnable scripts:

- `lie_group_integration_unit_tests_catalog_curated.py`
- `mini_ancf_thin_plate_placeholder_curated.py`
- `mini_examples_file_list_board_curated.py`
- `model_unit_tests_catalog_curated.py`
- `mpi_parameter_variation_workflow_curated.py`
- `ten_distance_pendulums_curated.py`
- `ros_legacy_mass_point_replay_curated.py`
- `ros_legacy_turtle_replay_curated.py`
- `run_performance_tests_catalog_curated.py`
- `run_test_examples_catalog_curated.py`
- `run_test_suite_catalog_curated.py`
- `test_suite_reference_bank_curated.py`
- `run_unit_tests_catalog_curated.py`
- `cantilever_solution_stack_viewer_curated.py`
- `hundred_link_solution_viewer_chain_curated.py`
- `symbolic_operation_summary_curated.py`
- `taskmanager_case_sweep_curated.py`
- `tcp_client_packet_replay_curated.py`
- `tcp_matlab_double_pendulum_replay_curated.py`
- `tcp_server_packet_replay_curated.py`
- `gym_cartpole_environment_curated.py`
- `gym_cartpole_slow_environment_curated.py`
- `gym_double_pendulum_environment_curated.py`
- `hdf5_roundtrip_summary_curated.py`
- `neural_cable_robot_correction_curated.py`
- `config_special_forced_mass_curated.py`
- `ros_custom_integer_handler_box_curated.py`
- `ros_sensor_manager_rig_curated.py`
- `ros_hmmwv_vehicle_state_curated.py`

Accepted demos:

1. `pychrono_demos/ports/lie_group_integration_unit_tests.py`
   - Lie group integration unit-test replay with visible test cards for ComposeRotationVector, ComputeStep, and TSO3Inv, 10 subtests, and errorBound=1e-10 diagnostics.

2. `pychrono_demos/ports/mini_ancf_thin_plate.py`
   - Honest placeholder replay for an unfinished ANCF thin-plate mini example, with a translucent plate outline, corner nodes, reference axes, and explicit status diagnostics.

3. `pychrono_demos/ports/mini_examples_file_list.py`
   - Static catalog board for 23 mini-example filenames, including one visible marker per file and first/last/count checks.

4. `pychrono_demos/ports/model_unit_tests.py`
   - Model unit-test catalog with nine visible test groups, runner/reference metadata, and a coil thumbnail for spring connector checks.

5. `pychrono_demos/ports/mpi4py_example.py`
   - MPI-style parameter variation workflow replay with eight worker blocks, 640-case stiffness sweep metadata, result min/max/sum, and visible sampled parameter markers.

6. `pychrono_demos/ports/pytest_example.py`
   - Ten distance-constrained pendulums with visible anchors, red masses, distance-link cues, length/range diagnostics, L=0.8, mass=2.5, and omegaInit=2.

7. `pychrono_demos/ports/ros_example_mass_point.py`
   - ROS-style 3D mass-point replay with visible mass, command wrench arrow, topic bars, and a native `ChLinkTSDA` coil spring for the spring-damper diagnostic.

8. `pychrono_demos/ports/ros_example_turtle.py`
   - ROS-style turtle command replay with body box, heading nose, saved track, cmd_vel arrow, velocity coil, theta, desired linear/angular commands, and topic diagnostics.

9. `pychrono_demos/ports/run_performance_tests.py`
   - Performance-test runner catalog with visible test cards, runner/reference output, and coil thumbnail when connector tests are included.

10. `pychrono_demos/ports/run_test_examples.py`
    - Test-example runner replay with five visible test groups, reference-solution cue, and a no-vis suite summary.

11. `pychrono_demos/ports/run_test_suite.py`
    - Full test-suite runner replay with five suite groups, disabled/default reference metadata, and visible runner cards.

12. `pychrono_demos/ports/run_test_suite_ref_sol.py`
    - Reference-solution bank with three visible count bars for 116, 23, and 6 stored values and totalReferenceValues=145.

13. `pychrono_demos/ports/run_unit_tests.py`
    - Unit-test wrapper replay with four visible runner cards and source-style reference to the model unit-test driver.

14. `pychrono_demos/ports/solution_viewer_multiple_simulations.py`
    - Cantilever solution-stack viewer with 25 solution curves, highlighted active step, load=1.035e6, tip marker, and EI diagnostic.

15. `pychrono_demos/ports/solution_viewer_test.py`
    - Sampled 100-link revolute solution-viewer chain with last-joint marker, reference trace, last_pos, disp_norm, and result-like diagnostic.

16. `pychrono_demos/ports/symbolic_module_test.py`
    - Symbolic operation summary with operation bars, wrong=0 result, u/source comparison, delta, and new/delete balance diagnostics.

17. `pychrono_demos/ports/taskmanager_test.py`
    - Task-manager case sweep with 120 visible/workflow cases summarized by ODE1, static, explicit, and constraint categories plus source-style result.

18. `pychrono_demos/ports/tcpip_client_test.py`
    - TCP client packet replay with visible packet fields, host/port metadata, struct format, checksum, serverAck, and ackOK diagnostics.

19. `pychrono_demos/ports/tcpip_pychrono_matlab.py`
    - TCP double-pendulum communication replay with send/receive sizes, big-endian sample timing, torque/angle diagnostics, and a spiral coordinate-damper visual cue.

20. `pychrono_demos/ports/tcpip_server_test.py`
    - TCP server packet replay matching the client packet contract, with packet size, ack size, checksum, and server acknowledgment diagnostics.

21. `pychrono_demos/ports/test_gym_cartpole_env.py`
    - Cart-pole Gym environment replay with cart, pole, pivot/tip markers, discrete action force arrow, reward/done output, and persistent solver diagnostic.

22. `pychrono_demos/ports/test_gym_cartpole_env_slow.py`
    - Slow cart-pole Gym variant preserving the per-step dynamic solve label while keeping the same visible cart/pole/force mechanism.

23. `pychrono_demos/ports/test_gym_double_pendulum_env.py`
    - Cart-mounted double-pendulum Gym replay with two visible pendulum links, joint/tip markers, force arrow, stateSize=6, reward, and done diagnostics.

24. `pychrono_demos/ports/test_hdf5_load_save.py`
    - HDF5 dictionary round-trip replay with hierarchy bars, success marker, recursive node/type counts, and byte-size diagnostics.

25. `pychrono_demos/ports/tutorial_neural_network.py`
    - Cable robot neural-correction replay with two towers, rigid body target, native coil-rendered cable springs, sample cloud, RMSE, prediction, and corrected-error diagnostics.

26. `pychrono_demos/ports/x_pychrono_config_special.py`
    - Minimal configuration sanity check with visible forced mass, constant-force arrow, displacement trace, and `x = 0.5*F*t^2/m` diagnostic.

27. `pychrono_demos/ros/ros_custom_handler.py`
    - ROS custom integer-handler replay with visible base_link floor, falling box, clock/body/TF/custom handler bars, 1 Hz tick, and box-z diagnostics.

28. `pychrono_demos/ros/ros_sensor.py`
    - ROS sensor manager rig replay with HMMWV chassis proxy, camera/lidar/GPS/accelerometer/gyroscope/magnetometer/IMU handler cues, sensor rates, and inventory diagnostics.

29. `pychrono_demos/ros/ros_vehicle.py`
    - ROS HMMWV vehicle-state replay with chassis, four tire visuals, terrain patch, driver input arrow, and handler/config diagnostics for engine, transmission, drive, steering, tire, and terrain friction.

Final validation evidence:

- Partial quality command: `python3 codex/sft_data/manual_review/check_batch_024_partial_quality.py`
- Partial validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_024_accepted_partial.jsonl --out-dir codex/sft_data/manual_review/validation_batch_024_partial --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Final quality command: `python3 codex/sft_data/manual_review/finalize_batch_024_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_024_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_024_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 203 records OK, 58 code records compiled, 58 run attempts, 58 run OK, 0 failed, 0 skipped.
- Final text screen: no prohibited source keyword hits in the final JSONL, summaries, writer, quality checker, finalizer, generated scripts, or review.

Running totals:

- Finalized batches only: 24 batches, 493 demo-record slots, 3451 records, 986 runnable code records
- Unique source labels in finalized JSONL: 475

Next work:

- Continue with the remaining uncovered candidate demos after a fresh repo-wide coverage check.
- Later batches should keep separating true mechanisms from API/workflow records while preserving compile/run and dedup gates.
