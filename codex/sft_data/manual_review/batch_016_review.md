# Batch 016 Review

Status: finalized.

Batch 016 contains 20 manually reviewed standalone PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed, with no duplicate user prompts, assistant answers, think blocks, or code blocks
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`
- Source coverage: 20/20 demos have exactly 7 accepted records

Final batch files:

- `batch_016_final_quality.jsonl`
- `batch_016_final_quality_summary.json`
- `finalize_batch_016_quality.py`
- `validation_batch_016_final_quality/validation_report.jsonl`
- `batch_016_accepted_partial.jsonl`
- `check_batch_016_partial_quality.py`
- `validation_batch_016_partial/validation_report.jsonl`

Curated runnable scripts and per-demo record files:

- `sensor_camera_orbit_curated.py`
- `sensor_lidar_orbit_curated.py`
- `sensor_vehicle_gator_rig_curated.py`
- `ancf_beam_five_case_curated.py`
- `single_ball_bearing_test_curated.py`
- `ancf_belt_drive_roll_curated.py`
- `beam_tutorial_dual_replay_curated.py`
- `ancf_cantilever_static_curated.py`
- `tsda_tutorial_forced_oscillator_curated.py`
- `spring_mass_grid_6x4_curated.py`
- `sparse_spring_lattice_curated.py`
- `hydraulic_user_function_arm_curated.py`
- `high_order_duffing_sweep_curated.py`
- `open_reeving_ancf_replay_curated.py`
- `spatial_slider_crank_3d_benchmark_curated.py`
- `slider_crank_fixed_floating_curated.py`
- `slider_crank_belt_drive_replay_curated.py`
- `slider_crank_belt_controller_replay_curated.py`
- `cms_acme_publication_slider_crank_curated.py`
- `genetic_slider_crank_optimizer_curated.py`
- `sensor_camera_orbit_records.jsonl`
- `sensor_lidar_orbit_records.jsonl`
- `sensor_vehicle_gator_rig_records.jsonl`
- `ancf_beam_five_case_records.jsonl`
- `single_ball_bearing_test_records.jsonl`
- `ancf_belt_drive_roll_records.jsonl`
- `beam_tutorial_dual_replay_records.jsonl`
- `ancf_cantilever_static_records.jsonl`
- `tsda_tutorial_forced_oscillator_records.jsonl`
- `spring_mass_grid_6x4_records.jsonl`
- `sparse_spring_lattice_records.jsonl`
- `hydraulic_user_function_arm_records.jsonl`
- `high_order_duffing_sweep_records.jsonl`
- `open_reeving_ancf_replay_records.jsonl`
- `spatial_slider_crank_3d_benchmark_records.jsonl`
- `slider_crank_fixed_floating_records.jsonl`
- `slider_crank_belt_drive_replay_records.jsonl`
- `slider_crank_belt_controller_replay_records.jsonl`
- `cms_acme_publication_slider_crank_records.jsonl`
- `genetic_slider_crank_optimizer_records.jsonl`

Accepted demos:

1. `pychrono_demos/sensor/models/camera.py`
   - Orbiting camera sensor filter-chain replay with a fixed HMMWV chassis target, sensor-manager lighting in the visual path, camera noise, RGBA access, grayscale conversion, resize, and R8 access.
   - Diagnostics: camera pose, orbit angle, update rate, expected frames, resolution/resized resolution, FOV, noise model, filter count, light count, target visual type, body count, and sensor count.

2. `pychrono_demos/sensor/models/lidar.py`
   - Orbiting lidar sensor point-cloud replay with a fixed chassis target, 800 by 300 scan grid, 360-degree horizontal FOV, vertical scan limits, strongest-return mode, DI access, point-cloud conversion, and XYZI access.
   - Diagnostics: lidar pose, orbit angle, update rate, expected scans, sample grid, points per scan, horizontal/vertical FOVs, range, sample radius, divergence, filter count, target visual type, body count, and sensor count.

3. `pychrono_demos/sensor/misc/vehicle_sens.py`
   - Vehicle camera/depth sensor rig with a Gator-style visible chassis proxy, wheel and terrain bodies, first-person camera, orbiting third-person camera, and depth camera layout.
   - Diagnostics: chassis pose, orbit camera pose, orbit angle, sensor/camera/depth counts, expected frames, resolution, FOV, max depth, terrain size label, track point, body count, and link count.

4. `pychrono_demos/ports/ancf_beam_test.py`
   - Five-case ANCF beam benchmark replay with root clamps, reference/deformed centerlines, 45 node markers, force cue lines, a torque arc for the general bending case, and per-case section stiffness summaries.
   - Diagnostics: case count, elements/nodes per case, total nodes, load/torque case counts, max tip norm, reference scalar, beta, tip displacements, loads, torques, EA, GAy, GAz, GJ, EIy, EIz, rhoA, cross-section factor, body count, and link count.

5. `pychrono_demos/ports/ball_bearing_test.py`
   - Single ball-bearing kinematic replay with a fixed outer ring, rotating inner shaft, cage markers, 14 visible balls, and spin marker dots.
   - Diagnostics: shaft angle, cage angle, shaft angular speed, ball spin, sample ball position/speed, max sample speed, axial force, torque, ball/ring/cage radii, body count, and link count.

6. `pychrono_demos/ports/ancf_belt_drive.py`
   - ANCF-style belt-drive replay with two 0.5 m pulleys, a 0.1 m spring-mounted measurement roll, closed belt loop, moving belt patches, contact markers, force bars, and a coil TSDA spring visual.
   - Diagnostics: element/node/section counts, contact segments, drive speed, belt speed, roll center, roll spring k/damping/offset, friction/contact constants, EA, EI, axial damping, prestretch, prestretch force, patch count, marker count, visible coil count, body count, and link count.

7. `pychrono_demos/ports/beam_tutorial.py`
   - Dual beam tutorial replay comparing a geometrically exact beam centerline and an ANCF cable centerline, with visible nodes, free-tip markers, and smooth-step moving-base motion.
   - Diagnostics: source time, element/node counts, GE tip, ANCF base x, ANCF base phi, ANCF tip, EA, EI, GA, rhoA, rhoI, time scale, body count, and link count.

8. `pychrono_demos/ports/ancf_cantilever_test.py`
   - Static ANCF cable cantilever using `ChBuilderCableANCF`, `ChBeamSectionCable`, `ChSolverSparseQR`, and `DoStaticNonlinear(40)`, with FEA beam visualization, visible node markers, clamp, reference beam, tip marker, and load arrow.
   - Diagnostics: node/element counts, tip load, tip position, displacement, 32-element reference displacement, reference error, EA, EI, rhoA, visible node-marker count, arrow segment count, body count, and link count.

9. `pychrono_demos/ports/spring_damper_tutorial_new.py`
   - Forced one-dimensional TSDA tutorial oscillator with a visible mass, anchor marker, x-axis prismatic guide, constant x-load cue, and coil-rendered spring-damper.
   - Diagnostics: displacement, exact damped forced-oscillator displacement, error, spring length, rest length, spring force, load, k, c, mass, damping ratio, natural frequency, visible coil count, body count, and link count.

10. `pychrono_demos/ports/spring_damper_masspoint_grid.py`
    - 6 by 4 spring-mass grid with fixed left/right columns and horizontal, vertical, and diagonal TSDA spring families; every connector is a coil spring.
    - Diagnostics: center node position, average/min free-node z, max free-node speed, node/fixed/free counts, horizontal/vertical/diagonal spring counts, k, c, rest length, visible coil count, body count, and link count.

11. `pychrono_demos/ports/sparse_matrix_spring_damper_test.py`
    - Large 72 by 6 sparse spring-damper lattice with 432 visible marker bodies, 426 small y-loads, one prismatic guide near the fixed edge, and 1141 coil-rendered TSDA links.
    - Diagnostics: tip and center positions, center y, average y-shift, max free speed, row/column counts, marker/fixed/loaded counts, spring-family counts, load, k, c, guide-link count, visible coil count, body count, and link count.

12. `pychrono_demos/ports/hydraulics_user_function.py`
    - Hydraulic user-function actuator arm with visible ground, revolute hinge, rigid arm, TSDA actuator using a pressure-state force functor, coil actuator visual, and pressure/force gauge segments.
    - Diagnostics: arm angle, actuator distance, target, target error, connector/user force, chamber pressures, pressure delta, pressure rates, valve commands, pressure constants, piston area, damping, visible coil count, gauge segment count, body count, and link count.

13. `pychrono_demos/ports/spring_damper_user_function_numba_jit.py`
    - High-order swept-load Duffing-style spring oscillator with a user-function force law, regular and JIT-like force paths, a visible mass, anchor marker, prismatic guide, force cue, and coil TSDA visual.
    - Diagnostics: displacement, velocity, load, spring force, reference displacement, reference error, path delta, k, c, mass, excitation frequency, polynomial term count, visible coil count, body count, and link count.

14. `pychrono_demos/ports/reeving_system_open.py`
    - Open reeving replay with an ANCF-style cable path through five guide circles, three contact pulleys, moving cable markers, two end weights, and driven endpoint motion.
    - Diagnostics: ANCF node count, contact pulley count, guide circle count, path length, drive displacement/velocity/acceleration, mass load, rhoA, EA, EI, contact stiffness/damping, friction, trace marker count, sample marker, body count, and link count.

15. `pychrono_demos/ports/slider_crank_3d_benchmark.py`
    - Spatial 3D slider-crank benchmark with visible ground support, crank AB, connecting rod BC, slider, revolute/cylindrical/spherical/prismatic joint layout, and A/B/C geometry diagnostics.
    - Diagnostics: slider x, crank angular speed, connecting-rod norm, A/B/C marker positions, AB length, BC length, body masses, joint count, body count, and link count.

16. `pychrono_demos/ports/slider_crank_floating_test.py`
    - Fixed versus floating slider-crank comparison with two mechanisms in one scene, a compliant floating support, and visible x/y coil springs on the floating base.
    - Diagnostics: fixed slider x, floating slider x, sum, source reference sum, delta, floating base position, applied torque, support stiffness/damping, visible coil count, body count, and link count.

17. `pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive.py`
    - ANCF-style belt-driven 3D slider-crank replay with unequal pulleys, moving belt patches, node markers, contact/bearing constants, slider linkage, and bearing coil springs.
    - Diagnostics: belt element count, loop length, pulley radii, target speed, controller gain, friction, contact stiffness/damping, preload, rhoA, EA, EI, bearing stiffness/damping, slider x, patch count, node marker count, visible coil count, body count, and link count.

18. `pychrono_demos/ports/slider_crank_3d_with_ancf_belt_drive2.py`
    - High-gain belt-controller slider-crank replay with 50 belt elements, a 100 rad/s target, gain 30, 1e4 preload, contact/bearing constants, slider linkage, and bearing coil springs.
    - Diagnostics: belt element count, loop length, pulley radii, omega target, controller gain, friction, contact stiffness/damping, preload, rhoA, EA, EI, bearing stiffness/damping, slider x, patch count, node marker count, visible coil count, body count, and link count.

19. `pychrono_demos/ports/publication_slider_crank_cms_acme.py`
    - CMS ACME flexible slider-crank replay with modal body proxies, visible crank and slider geometry, 42 mesh nodes, a 33-point deflection line, stiffness/mass scales, and Rayleigh damping constants.
    - Diagnostics: CMS mode count, end time, applied torque, stiffness scale, mass scale, Rayleigh coefficients, crank pin position, slider x, mesh node count, mode-line point count, body count, and link count.

20. `pychrono_demos/ports/genetic_optimization_slider_crank.py`
    - Deterministic genetic optimization replay over two center-of-mass offsets, with visible slider-crank mechanism, COM markers, optimum markers, and objective-value diagnostics.
    - Diagnostics: generation count, population count, evaluation count, stiffness, best s1/s2, best objective, optimum s1/s2, expected optimum objective, link lengths, masses, torque, angular speed, body count, and link count.

Final validation evidence:

- Final quality command: `conda run -n chrono python codex/sft_data/manual_review/finalize_batch_016_quality.py`
- Final validator command: `conda run -n chrono python /home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py codex/sft_data/manual_review/batch_016_final_quality.jsonl --out-dir codex/sft_data/manual_review/validation_batch_016_final_quality --python /home/jingquanw/miniforge3/envs/chrono/bin/python --run --duration 0.2 --timeout 45`
- Validator result: 140 records OK, 40 code records compiled, 40 run attempts, 40 run OK, 0 failed, 0 skipped.
- Final text screen: no old provenance keyword hits in the final JSONL, summary, or finalizer.

Running totals:

- Finalized batches only: 16 batches, 324 demos, 2268 records, 648 runnable code records
- Current active corpus state: 16 finalized batches, no partial batch currently open

Next work:

- Start batch 017 with another 20 to 30 demos from the remaining PyChrono example folders.
- Keep the same manual bar: inspect each demo, write mechanism-specific prompts/graphs/code/repair records, run no-vis validation, then finalize only after duplicate and quality screening.
