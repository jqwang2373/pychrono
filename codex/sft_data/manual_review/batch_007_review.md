# Batch 007 Review

Status: finalized.

Final scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Final quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Code validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Final validator report: `codex/sft_data/manual_review/validation_batch_007_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/ports/rigid_pendulum.py`
   - Mechanism: 12 kg, 1 m rectangular rigid body with initial z angular speed, falling under gravity around a left-end `ChLinkLockRevolute` support.
   - Diagnostics: COM position, tip position, z angle, z angular speed, pivot error, maximum pivot error, pivot inertia, energy delta, mass, body count, and link count.
2. `pychrono_demos/ports/spring_pendulum.py`
   - Mechanism: 2.5 kg sphere attached to a fixed origin by a stiff `ChLinkTSDA` with rest length 0.8 m, k=4000 N/m, c=200 Ns/m, rendered as a coil under gravity.
   - Diagnostics: position, velocity, spring length, extension, radial speed, link force, independently recomputed analytic force, force delta, maximum extension, maximum force, length consistency error, rest length, stiffness, damping, body count, and link count.
3. `pychrono_demos/ports/rolling_coin.py`
   - Mechanism: thin tilted coin represented by a visible x-axis cylinder and orange spokes, advanced on the ideal rolling path with `phi0=pi/180` and `omega_z=10*pi`.
   - Diagnostics: position, velocity, angular velocity, expected y position, y error, center error, maximum center error, rolling speed, height error, tilt angle, radius, and body count.
4. `pychrono_demos/ports/universal_joint.py`
   - Mechanism: two angled visible shafts connected by `ChLinkUniversal`, input driven by `ChLinkMotorRotationSpeed`, output supported by `ChLinkLockCylindrical`, with 45 degree bend angle.
   - Diagnostics: input local angular velocity, output local angular velocity, absolute output z speed, analytical universal-joint output speed, speed error, maximum speed error, bend angle, input speed, body count, and link count.
5. `pychrono_demos/ports/n_mass_oscillator.py`
   - Mechanism: base-driven 12-mass oscillator: 1 kg spheres connected by coil-rendered `ChLinkTSDA` springs and driven by a fixed harmonic base body with `x=0.12*sin(3.55*t)`.
   - Diagnostics: mass count, driver displacement and velocity, first/middle/last mass displacement, maximum displacement, end-spring length and force, maximum spring force, rest length, stiffness, damping, body count, and link count.
6. `pychrono_demos/ports/revolute_joint_chain.py`
   - Mechanism: four visible box links connected under gravity by `ChLinkLockRevolute` joints whose axes are specified in global coordinates, including the diagonal `(1,1,1)` axis.
   - Diagnostics: last link position, chain tip position, per-joint closure gaps, maximum joint gap, link count, joint count, body count, and Chrono link count.
7. `pychrono_demos/ports/prismatic_joint_chain.py`
   - Mechanism: four visible box links connected by `ChLinkLockPrismatic` joints with global slider axes; lateral constraint error is separated from allowed axial slide.
   - Diagnostics: last link position, per-joint lateral errors, per-joint axial slides, maximum lateral error, maximum slide magnitude, link count, joint count, body count, and Chrono link count.
8. `pychrono_demos/ports/bungee_jump.py`
   - Mechanism: 90 kg visible rigid-body jumper attached to a bridge anchor by a 34-node rope represented as coil-rendered `ChLinkTSDA` spring-damper segments under gravity.
   - Diagnostics: jumper position and velocity, minimum jumper y, first and last rope segment lengths, maximum rope stretch, maximum rope force, rope node count, spring count, jumper mass, stiffness, damping, body count, and link count.
9. `pychrono_demos/ports/mass_point_force.py`
   - Mechanism: 10 kg visible sphere moving in zero gravity under a tiny constant +0.001 N x force applied with `ChForce`, checked against exact constant-acceleration kinematics.
   - Diagnostics: x position, x velocity, exact x, exact velocity, x/vx errors, maximum errors, force, mass, acceleration, body count, and link count.
10. `pychrono_demos/ports/newtons_cradle_restitution.py`
   - Mechanism: four Newton-cradle contact rows with different `ChContactMaterialNSC` restitution values, each launching a rightmost sphere into four neighboring spheres.
   - Diagnostics: current and maximum contacts, row count, sphere count, restitution values, first-sphere velocity, projectile velocity, and per-row kinetic energy.
11. `pychrono_demos/ports/rolling_coin_penalty.py`
   - Mechanism: very thin tilted `ChBodyEasyCylinder` coin rolling on a collision ground plane with NSC friction, rolling friction, spinning friction, and restitution.
   - Diagnostics: position, velocity, angular velocity, current and maximum contact counts, minimum coin height, rolling slip proxy, maximum slip proxy, radius, width, friction values, and body count.
12. `pychrono_demos/ports/spring_with_constraints.py`
   - Mechanism: 1 kg sphere constrained to x motion by `ChLinkLockPrismatic`, pulled by +10 N, and resisted by a coil-rendered `ChLinkTSDA` with k=1000 N/m and c=80 Ns/m.
   - Diagnostics: x position, x velocity, displacement, static reference `F/k`, spring length and velocity, Chrono spring force, analytic force, force delta, maximum force delta, lateral drift, maximum drift, load, stiffness, damping, body count, and link count.
13. `pychrono_demos/ports/spring_damper_tutorial.py`
   - Mechanism: 1.6 kg visible sphere constrained to x motion, initialized with u=-0.08 m and vx=1.0 m/s, connected to ground by a coil-rendered `ChLinkTSDA` with L0=0.5 m, k=4000 N/m, c=8 Ns/m, and pulled by a +80 N `ChForce`.
   - Diagnostics: displacement, velocity, exact underdamped forced-oscillator displacement and velocity, displacement and velocity errors, maximum displacement error, spring length, spring velocity, Chrono spring force, analytic force, maximum force delta, static displacement `F/k`, damping ratio, damped frequency, body count, and link count.
14. `pychrono_demos/ports/spring_damper_mass_user_function.py`
   - Mechanism: 24 by 3 clamped spring grid using a distance-spring force law `F=k*(L-L0)*n` under a small downward load, solved for static equilibrium and rendered in PyChrono with visible node spheres and coil `ChLinkTSDA` spring visuals.
   - Diagnostics: point count, spring count, free and fixed point counts, static Newton iterations, residual, tip position, tip y error, tip dx/dy, maximum y displacement, maximum spring stretch, stiffness, load, body count, and link count.
15. `pychrono_demos/ports/springs_deactivate_connectors.py`
   - Mechanism: 4 by 8 spring-mass grid with fixed left-column supports, 10 kg free masses, -16 N y loads, horizontal/vertical/diagonal coil-rendered `ChLinkTSDA` springs, and chunked deactivation of springs whose force exceeds 400 N.
   - Diagnostics: tip y and y velocity, maximum tip speed, active/broken/total spring counts, completed chunk count, first break time, maximum force seen, break threshold, load, stiffness, damping, body count, and link count.
16. `pychrono_demos/ports/switching_constraints_pendulum.py`
   - Mechanism: 12 kg visible rigid pendulum pinned at its left endpoint by `ChLinkLockRevolute`, with a 2 kg point mass coupled at the pendulum center by `ChLinkLockSpherical`; the point-mass coupling is disabled at 0.1 s and the support revolute at 0.3 s.
   - Diagnostics: pendulum and point-mass positions, z angle, z angular velocity, mass-coupling and support-active flags, release times, current and maximum mass separation, pivot error, maximum pivot error before support release, body count, and link count.
17. `pychrono_demos/ports/rigid_body_tutorial.py`
   - Mechanism: 1 m visible rigid box link with density 5000 kg/m^3, pinned at the origin by a z-axis `ChLinkLockRevolute`, falling under gravity with visible endpoint and pivot markers.
   - Diagnostics: z angle, z angular velocity, tip position, COM position, pivot error, maximum pivot error, maximum angle, energy delta, mass, pivot inertia, body count, and link count.
18. `pychrono_demos/ports/rolling_disc_tangential_forces.py`
   - Mechanism: 30 kg, R=1.8 m collision-enabled rolling disc attached to a 3 m visible arm with a spherical root support and a revolute axle, rolling on a high-friction ground plane with Bullet collision.
   - Diagnostics: wheel position, velocity, angular velocity, current and maximum contacts, minimum height, height error, rolling slip proxy, maximum slip proxy, maximum speed, tangential force indicator, radius, arm length, body count, and link count.
19. `pychrono_demos/ports/revolute_prismatic_joint_test.py`
   - Mechanism: five visible rigid links connected by revolute joints except for a middle `ChLinkLockPrismatic`, with a `ChLinkBushing` spring-damper limiter and a coil-rendered `ChLinkTSDA` visual under a +20 N z tip load.
   - Diagnostics: last-link position and velocity, prismatic slide, lateral slider error, maximum slide, maximum lateral error, tip load, stiffness, damping, link body count, joint count, bushing count, body count, and Chrono link count.
20. `pychrono_demos/ports/right_angle_frame.py`
   - Mechanism: static load-path replay of a thin right-angle frame with two 0.24 m legs, 16 visual segments per leg, mutable segment visuals, node spheres, elbow/tip markers, and a load arrow.
   - Diagnostics: applied load, load ratio, elbow displacement, tip displacement, maximum elbow and tip z displacement, critical load reference, reference z displacement, tip z error against the reference curve, element count, and node count.

Current batch007 files:
- `batch_007_accepted_partial.jsonl`
- `batch_007_final_quality.jsonl`
- `batch_007_final_quality_summary.json`
- `batch_007_partial_quality_summary.json`
- `check_batch_007_partial_quality.py`
- `finalize_batch_007_quality.py`
- `write_batch007_initial_records.py`
- `write_batch007_more_records_02.py`
- `write_batch007_more_records_03.py`
- `write_batch007_more_records_04.py`
- `write_batch007_more_records_05.py`
- `validation_batch_007_partial/validation_report.jsonl`
- `validation_batch_007_final_quality/validation_report.jsonl`
- `rigid_pendulum_revolute_curated.py`
- `stiff_tsda_spring_pendulum_curated.py`
- `ideal_rolling_coin_curated.py`
- `universal_joint_speed_curated.py`
- `base_driven_n_mass_oscillator_curated.py`
- `revolute_joint_chain_curated.py`
- `prismatic_joint_chain_curated.py`
- `bungee_mass_spring_curated.py`
- `tiny_force_mass_point_curated.py`
- `newton_cradle_restitution_rows_curated.py`
- `rolling_coin_contact_curated.py`
- `constrained_tsda_slider_curated.py`
- `coordinate_spring_damper_tutorial_curated.py`
- `user_function_spring_grid_curated.py`
- `spring_deactivation_grid_curated.py`
- `switching_constraint_pendulum_curated.py`
- `rigid_body_revolute_tutorial_curated.py`
- `articulated_rolling_disc_tangential_curated.py`
- `revolute_prismatic_bushing_chain_curated.py`
- `right_angle_frame_static_curated.py`
- per-demo records JSONL for the twenty accepted demos.

Running total:
- Finalized batches through batch007: 144 demos, 1008 records, 288 runnable code records.

Next work:
- Start batch008 with the same 20-30 demo target.
- Keep the same gate: manual source read, mechanism-specific records, quality screen, extract/compile/no-vis validator.
