# Batch 009 Review

Status: finalized.

Current scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Code validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Partial validator report: `codex/sft_data/manual_review/validation_batch_009_partial/validation_report.jsonl`.
- Final validator report: `codex/sft_data/manual_review/validation_batch_009_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/ports/particles_bowl.py`
   - Mechanism: NSC contact particle bowl with 160 visible spheres falling under negative-y gravity into a five-wall trough made from fixed collision boxes.
   - Diagnostics: particle count, average/minimum y, average/max speed, current and maximum x spread, current and maximum contacts, radius, mass, wall count, body count, and link count.
2. `pychrono_demos/ports/general_contact_spheres.py`
   - Mechanism: SMC sphere cloud benchmark with 128 visible falling particles moving initially at -20 m/s in y between five large fixed spherical boundary bodies, using stiffness/damping contact parameters.
   - Diagnostics: tracked particle position, tracked coordinate sum, tracked speed, maximum tracked speed, average/minimum y, contacts, maximum contacts, kn, gn, boundary count/radius, body count, and link count.
3. `pychrono_demos/ports/particles_3d_box.py`
   - Mechanism: NSC 3D particle box with 192 visible spheres falling through a five-wall transparent contact container.
   - Diagnostics: particle count, average/minimum y, x spread, z spread, maximum z spread, average speed, contacts, maximum contacts, radius, mass, wall count, body count, and link count.
4. `pychrono_demos/ports/particle_clusters.py`
   - Mechanism: compound rigid particles built as single `ChBody` objects with multiple sphere collision/visual shapes, plus one larger box-and-corner-sphere compound body in a five-wall contact container.
   - Diagnostics: cluster count, sample cluster position/speed, maximum sample speed, large cluster position, average/minimum y, contacts, maximum contacts, cluster radius, base mass, wall count, body count, and link count.
5. `pychrono_demos/ports/distance_constraint_pendulum.py`
   - Mechanism: visible point-mass pendulum constrained to a fixed ground anchor by `ChLinkDistance`, with gravity driving the swing.
   - Diagnostics: bob position, speed, angle, current distance, length error, maximum length error, minimum y, maximum speed, energy proxy, length, mass, body count, and link count.
6. `pychrono_demos/ports/double_pendulum_2d.py`
   - Mechanism: two visible rigid bars joined by a root `ChLinkLockRevolute` to ground and an elbow `ChLinkLockRevolute` between the bars.
   - Diagnostics: upper/lower bar positions, tip position, bar angles, root and elbow closure gaps, maximum gaps, minimum tip y, maximum tip speed, length, mass, body count, and link count.
7. `pychrono_demos/ports/contact_sphere_sphere_test.py`
   - Mechanism: SMC restitution benchmark where a moving contact sphere bounces between two fixed contact spheres in zero gravity.
   - Diagnostics: moving sphere y/velocity/speed, lower and upper contact gaps, minimum gap, current and maximum contacts, maximum speed, kinetic energy, kn, gn, restitution, radius, mass, body count, and link count.
8. `pychrono_demos/ports/gyro_stability.py`
   - Mechanism: three identical free rigid bodies spin about their minimum, intermediate, and maximum principal inertia axes with small transverse disturbances and gyroscopic torque enabled.
   - Diagnostics: local angular velocity vectors, transverse ratios, maximum middle-axis transverse ratio, kinetic energies, maximum angular speed norm, inertia values, body count, and link count.
9. `pychrono_demos/ports/heavy_top.py`
   - Mechanism: heavy spinning rigid body pinned at a fixed world point by `ChLinkLockSpherical`, with gyroscopic torque enabled and gravity producing precession.
   - Diagnostics: COM, local angular velocity, spin norm, maximum spin norm, pivot gap, maximum pivot gap, tilt from z, rotational energy, minimum COM z, mass, length, body count, and link count.
10. `pychrono_demos/ports/rolling_coin.py`
   - Mechanism: thin visible coin following an ideal tilted rolling trajectory with kinematic center and rotation updates plus spoke visuals.
   - Diagnostics: coin position, y velocity, omega_z, rolling speed, height error, path error, maximum path error, tilt, radius, mass, body count, and link count.
11. `pychrono_demos/ports/general_contact_cylinder.py`
   - Mechanism: SMC contact cylinder with visible spokes rolling on a fixed contact ground using friction, stiffness, and damping material parameters.
   - Diagnostics: cylinder position, vx, speed, omega_y, roll speed, slip, maximum slip, current and maximum contacts, minimum height, qnorm, friction, kn, gn, radius, body count, and link count.
12. `pychrono_demos/ports/rigid_body_com_test.py`
   - Mechanism: two equivalent two-link rigid chains compare centered COM graphics and offset reference-point graphics while preserving identical COM dynamics.
   - Diagnostics: centered/offset displacement norms, difference norm, maximum difference norm, root and elbow gaps for both rows, maximum joint gap, solution metric, mass, body count, and link count.
13. `pychrono_demos/ports/cartesian_spring_damper.py`
   - Mechanism: forced one-dimensional spring-mass oscillator with a visible mass constrained by `ChLinkLockPrismatic` and a coil-rendered physical `ChLinkTSDA`.
   - Diagnostics: x position, velocity, displacement, analytic displacement, error, maximum absolute error, TSDA length, extension, maximum extension, Chrono and analytic spring forces, load, stiffness/damping, body count, and link count.
14. `pychrono_demos/ports/cartesian_spring_damper_user_function.py`
   - Mechanism: manually integrated nonlinear Cartesian user-force oscillator, rendered as a mass connected to a coil TSDA visual with explicit force law `0.5*k*q^2 + sign(v)*10`.
   - Diagnostics: x, q, velocity, spring force, load, total force, acceleration, maximum displacement, maximum force, energy proxy, stiffness, mass, body count, and link count.
15. `pychrono_demos/ports/spring_damper_user_function_test.py`
   - Mechanism: Duffing spring oscillator with swept-frequency sinusoidal load, RK4 scalar integration, and coil-rendered connector visualization.
   - Diagnostics: x, q, velocity, swept load, nonlinear spring force, total force, acceleration, maximum displacement, maximum total force, current frequency, stiffness/damping, body count, and link count.
16. `pychrono_demos/ports/springs_deactivate_connectors.py`
   - Mechanism: 4 by 8 mass/support grid connected by 73 coil-rendered `ChLinkTSDA` springs that are disabled after each dynamic chunk when force exceeds a break threshold.
   - Diagnostics: monitored tip position, active and total spring counts, broken count, chunk count, maximum force, break threshold, applied load, body count, and link count.
17. `pychrono_demos/ports/pendulum_friction.py`
   - Mechanism: planar pendulum replay with RK4 angle integration, gravity torque, regularized Coulomb friction at the tip, and an offset coil-rendered connector visual.
   - Diagnostics: angle, angular velocity, COM, COM norm, tip speed, friction torque, gravity torque, maximum angular velocity, theta range, zero zone, friction force, body count, and link count.
18. `pychrono_demos/ports/newtons_cradle_restitution.py`
   - Mechanism: four zero-gravity Newton-cradle rows compare NSC contact restitution values 1.0, 0.95, 0.8, and 0.1 with one incoming sphere per row.
   - Diagnostics: first and incoming sphere x velocities per row, row kinetic energies, restitution values, current and maximum contacts, total energy, body count, and link count.
19. `pychrono_demos/ports/rolling_disc_tangential_forces.py`
   - Mechanism: large rolling contact disc at the end of a rigid arm, with a spherical support joint, a revolute axle joint, high-friction ground contact, and a tangential force-style state indicator.
   - Diagnostics: wheel position, y velocity, speed, angular velocity components, rolling indicator, force indicator, current and maximum contacts, pivot gap, axle gap, maximum axle gap, radius, mass, body count, and link count.
20. `pychrono_demos/ports/right_angle_frame.py`
   - Mechanism: static right-angle frame replay with 32 mutable segment visuals and 33 node markers updated from a smooth load factor and load-displacement reference.
   - Diagnostics: load factor, load x/z, elbow displacement and norm, tip displacement and norm, maximum tip z, critical load reference, z reference at critical load, node count, body count, and link count.

Current batch009 files:
- `batch_009_accepted_partial.jsonl`
- `batch_009_final_quality.jsonl`
- `batch_009_final_quality_summary.json`
- `batch_009_partial_quality_summary.json`
- `check_batch_009_partial_quality.py`
- `write_batch009_initial_records.py`
- `write_batch009_more_records_02.py`
- `write_batch009_more_records_03.py`
- `write_batch009_more_records_04.py`
- `write_batch009_more_records_05.py`
- `validation_batch_009_partial/validation_report.jsonl`
- `validation_batch_009_final_quality/validation_report.jsonl`
- `particle_bowl_nsc_curated.py`
- `smc_sphere_boundary_contact_curated.py`
- `particle_box_3d_curated.py`
- `rigid_sphere_clusters_curated.py`
- `distance_constraint_pendulum_curated.py`
- `planar_double_revolute_pendulum_curated.py`
- `smc_sphere_sphere_restitution_curated.py`
- `gyro_stability_axes_curated.py`
- `heavy_top_spherical_joint_curated.py`
- `ideal_rolling_coin_curated.py`
- `smc_rolling_cylinder_contact_curated.py`
- `rigid_body_comparison_curated.py`
- `linear_tsda_oscillator_curated.py`
- `cartesian_user_force_oscillator_curated.py`
- `duffing_swept_load_curated.py`
- `breakable_spring_grid_curated.py`
- `pendulum_dry_friction_curated.py`
- `newton_cradle_restitution_rows_curated.py`
- `articulated_rolling_disc_tangent_curated.py`
- `right_angle_frame_replay_curated.py`
- per-demo records JSONL for the twenty accepted demos.

Running total:
- Finalized batches only: 184 demos, 1288 records, 368 runnable code records.

Next work:
- Start batch010 with the same manual-read, mechanism-specific record writing, quality screen, and extract/compile/no-vis validator gate.
