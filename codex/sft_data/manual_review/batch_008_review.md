# Batch 008 Review

Status: finalized.

Current scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Code validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Partial validator report: `codex/sft_data/manual_review/validation_batch_008_partial/validation_report.jsonl`.
- Final validator report: `codex/sft_data/manual_review/validation_batch_008_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/ports/rigid_body_spring_damper_intrinsic.py`
   - Mechanism: three six-DOF rigid-body connector cases compare body-ground, reversed-order, and free-pair `ChLinkBushing` compliance with diagonal translational/rotational stiffness and zero-force coil `ChLinkTSDA` visuals.
   - Diagnostics: p1/p2 displacement norms, maximum displacement norms, free-pair gap, maximum pair gap, third-case angular velocity, angular-velocity norm, result metric, stiffness diagonal, bushing count, visual spring count, body count, and link count.
2. `pychrono_demos/ports/rotating_table_rolling_disc.py`
   - Mechanism: a torque-driven collision-enabled wheel rolls on a high-friction table that can rotate about a vertical `ChLinkLockRevolute` bearing, with a `ChLinkDistance` tether to a fixed support and a `ChLoadBodyTorque` drive.
   - Diagnostics: wheel position, wheel velocity, wheel angular velocity, table angular velocity, current and maximum contacts, minimum wheel y, tether error, maximum tether error, maximum wheel speed, torque, radius, frame length, body count, and link count.
3. `pychrono_demos/ports/relative_rotation_translation_mechanism.py`
   - Mechanism: four fixed visual links and four joint-axis markers replay coupled relative coordinates `q0`, `q1=2*pi*q0`, `q2=-(q1+q0)`, and `q3=q2/(3*2*pi)` with explicit axis rotations/translations.
   - Diagnostics: q values, coordinate residuals, maximum absolute residual, last-link position, path norm, link count, marker count, body count, and link count.
4. `pychrono_demos/ports/rigid_3d_spring_chain.py`
   - Mechanism: 20 visible rigid boxes connected in a 3D chain by Cartesian `ChLinkBushing` spring-dampers, with a zero-force coil-rendered `ChLinkTSDA` visual at each connector under gravity.
   - Diagnostics: chain count, tip position, last-body position, minimum tip y, maximum tip speed, maximum visual spring extension, mass, stiffness, damping, bushing count, visual spring count, body count, and link count.
5. `pychrono_demos/ports/slider_crank.py`
   - Mechanism: constant-speed motorized slider-crank with a visible crank disc, connecting rod, and prismatic piston constrained by two revolute joints, one motor link, and one x-axis prismatic guide.
   - Diagnostics: motor angle, expected angle, piston position and velocity, analytic piston position, position error, maximum position error, crank-pin gap, wrist-pin gap, maximum gaps, rod distance, piston lateral drift, crank radius, rod length, body count, and link count.
6. `pychrono_demos/ports/slidercrank_with_mass_spring.py`
   - Mechanism: torque-driven planar slider-crank with a primary prismatic slider connected by a coil-rendered `ChLinkTSDA` spring to a secondary prismatic mass.
   - Diagnostics: slider and spring-mass x positions and velocities, spring length, extension, spring velocity, Chrono spring force, analytic spring force, maximum extension, maximum force, slider/mass drift, crank torque, stiffness, damping, body count, and link count.
7. `pychrono_demos/ports/scissor_prismatic_revolute_2d.py`
   - Mechanism: three-stage scissor comparison with an ideal revolute-marker case and a Cartesian spring-damper connector case, using visible bars, joint markers, coil connector visuals, and smooth static load interpolation.
   - Diagnostics: load factor, revolute-case and Cartesian-case top displacements, source reference displacements, current errors, maximum path errors, revolute marker count, Cartesian spring count, source iteration counts, body count, and link count.
8. `pychrono_demos/ports/spherical_joint_test.py`
   - Mechanism: four visible rigid boxes form a 3D chain under gravity with a point-line support at the first body and three `ChLinkLockSpherical` joints between neighboring bodies.
   - Diagnostics: first and last body positions, minimum last-body y, support lateral gap, maximum support lateral gap, per-joint spherical gaps, maximum spherical gap, chain metric, body count, joint count, Chrono body count, and link count.
9. `pychrono_demos/ports/rigid_body_tutorial_2.py`
   - Mechanism: two dense visible 3D rigid links under gravity, with an x-axis first link pinned to ground about global z and a z-axis second link pinned to the elbow about global x.
   - Diagnostics: tip position, link positions, z/x joint angles, root and elbow closure gaps, maximum gaps, minimum tip y, maximum tip speed, density, per-link masses, body count, and link count.
10. `pychrono_demos/ports/rigid_body_tutorial_3.py`
   - Mechanism: loaded variant of the two-link 3D revolute chain, adding a `ChLoadBodyForce` at the second-link tip and a `ChLoadBodyTorque` about x while preserving the root and elbow revolute constraints.
   - Diagnostics: loaded tip position, second-link velocity, joint angles, root and elbow gaps, maximum gaps, minimum tip y, maximum tip speed, force, torque, force-moment scale, body count, and link count.
11. `pychrono_demos/ports/four_bar_point_mechanism.py`
   - Mechanism: point-distance four-bar with two fixed anchors, two moving 3 kg point masses, initial tangential velocities from `omega0=2`, and three exact `ChLinkDistance` constraints of lengths 2, 5, and 5.
   - Diagnostics: moving point positions and velocities, all three link lengths, all three distance errors, maximum distance error, point1 y displacement, minimum point1 y, kinetic-energy proxy, maximum point2 speed, mass, omega0, body count, and link count.
12. `pychrono_demos/ports/simple_four_link_pendulum.py`
   - Mechanism: four visible unit rigid bars start horizontal and swing under gravity through one root `ChLinkLockRevolute` and three internal revolute joints, with endpoint sphere visuals and a fixed reference line.
   - Diagnostics: chain tip position, four link angles, four joint closure gaps, maximum joint gap, minimum tip y, maximum tip speed, link count, joint count, mass, length, Chrono body count, and link count.
13. `pychrono_demos/ports/cam_follower_example.py`
   - Mechanism: two-circle cam follower with a kinematic cam profile, visible two-cylinder cam and slider, active contact marker, and a coil-rendered `ChLinkTSDA` return spring.
   - Diagnostics: cam phase, active base/lobe branch, profile/contact coordinates, follower position and velocity, spring length, extension, velocity, force, minimum spring length, maximum force, maximum follower travel, branch counts, omega, stiffness, damping, body count, and link count.
14. `pychrono_demos/ports/rolling_disc_penalty_two_wheeler.py`
   - Mechanism: SMC contact two-wheeler with a rigid board carried by two high-friction cylinder wheels, each attached to the board by a `ChLinkLockRevolute` axle and initialized with `v_x=R*omega_y`.
   - Diagnostics: board pose and speed, wheel positions, wheel angular speeds, rolling speeds, slip values, maximum slip, axle closure gaps, maximum axle gap, current and maximum contacts, minimum wheel height, radius, drive omega, body count, and link count.
15. `pychrono_demos/ports/bricard_mechanism.py`
   - Mechanism: closed-loop Bricard-style spatial linkage with five moving rectangular links and six `ChLinkLockRevolute` joints whose axes follow the Y/Z/X/Y/Z/X sequence around a 3D loop.
   - Diagnostics: last-link position, loop norm, all six closure gaps, maximum closure gap, minimum last-link y, maximum body speed, axis sequence, link count, joint count, density, body count, and link count.
16. `pychrono_demos/ports/hydraulic_actuator_simple_test.py`
   - Mechanism: one-arm hydraulic actuator analogue with a 120 kg hinged arm, a `ChLinkTSDA` actuator using a custom `ForceFunctor`, and mutable barrel/rod/target-guide visuals.
   - Diagnostics: arm angle and angle range, actuator length, target length, length error, maximum length error, actuator force, maximum force, chamber pressures, valve commands, hinge gap, maximum hinge gap, arm mass, piston area, body count, and link count.
17. `pychrono_demos/ports/chain_drive_example.py`
   - Mechanism: visual chain drive with two toothed sprockets, 30 individual chain-link bodies sampled along a closed path, visible joint markers, a coil-rendered vertical support spring-damper, and a torsional damper visual.
   - Diagnostics: drive angle, drive omega, link0 position and speed, chain path length, per-link spacing, pitch error, maximum pitch error, support spring length, extension, force, support stiffness/damping, torsional damping, maximum link speed, chain-link count, marker count, tooth count, body count, and link count.
18. `pychrono_demos/ports/hydraulic_actuator_2arms.py`
   - Mechanism: two hinged 120 kg arms driven by two `ChLinkTSDA` hydraulic actuator analogues with custom `ForceFunctor` servo laws and barrel/rod/target-guide visuals.
   - Diagnostics: arm angles, actuator lengths, target lengths, length errors, maximum length errors, actuator forces, maximum forces, chamber pressures, valve commands, ground hinge gap, elbow gap, maximum gaps, arm mass, piston area, body count, and link count.
19. `pychrono_demos/ports/tippe_top.py`
   - Mechanism: compound contact tippe top built as a single `ChBody` with a main sphere and stem sphere as both visual and collision shapes, spinning on an SMC frictional floor with a visible stripe.
   - Diagnostics: body position, angular velocity, main/stem world centers, tilt, maximum tilt, spin energy, maximum spin, main-sphere clearance, minimum clearance, contact count, maximum contacts, mass, radius, body count, and link count.
20. `pychrono_demos/ports/particles_silo.py`
   - Mechanism: NSC contact particle silo with four side walls, a split floor leaving a central outlet, a catch tray, and 144 visible contact spheres falling under z gravity.
   - Diagnostics: particle count, below-outlet count, maximum below-outlet count, average height, minimum height, average speed, maximum speed, contact count, maximum contacts, particle radius, particle mass, outlet width, wall count, body count, and link count.

Current batch008 files:
- `batch_008_accepted_partial.jsonl`
- `batch_008_final_quality.jsonl`
- `batch_008_final_quality_summary.json`
- `batch_008_partial_quality_summary.json`
- `check_batch_008_partial_quality.py`
- `finalize_batch_008_quality.py`
- `write_batch008_initial_records.py`
- `write_batch008_more_records_02.py`
- `write_batch008_more_records_03.py`
- `write_batch008_more_records_04.py`
- `write_batch008_more_records_05.py`
- `validation_batch_008_partial/validation_report.jsonl`
- `validation_batch_008_final_quality/validation_report.jsonl`
- `bushing_intrinsic_cases_curated.py`
- `rotating_table_rolling_disc_curated.py`
- `relative_coordinate_chain_curated.py`
- `rigid_3d_bushing_spring_chain_curated.py`
- `motorized_slider_crank_curated.py`
- `slider_crank_mass_spring_curated.py`
- `scissor_joint_comparison_curated.py`
- `spherical_joint_chain_curated.py`
- `two_link_rigid_tutorial2_curated.py`
- `two_link_rigid_tutorial3_loads_curated.py`
- `point_distance_four_bar_curated.py`
- `four_link_revolute_pendulum_curated.py`
- `cam_follower_two_circle_curated.py`
- `contact_two_wheeler_curated.py`
- `bricard_closed_loop_curated.py`
- `hydraulic_actuator_arm_curated.py`
- `chain_drive_visual_curated.py`
- `hydraulic_two_arm_curated.py`
- `tippe_top_contact_curated.py`
- `particle_silo_contact_curated.py`
- per-demo records JSONL for the twenty accepted demos.

Running total:
- Finalized batches only: 164 demos, 1148 records, 328 runnable code records.

Next work:
- Start batch009 with new unused demos.
- Keep the same gate: manual source read, mechanism-specific records, quality screen, extract/compile/no-vis validator.
