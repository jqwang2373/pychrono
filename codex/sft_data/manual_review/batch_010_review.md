# Batch 010 Review

Status: finalized.

Current scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Code validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Partial validator report: `codex/sft_data/manual_review/validation_batch_010_partial/validation_report.jsonl`.
- Final validator report: `codex/sft_data/manual_review/validation_batch_010_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/mbs/single_pendulum/SinglePendulum.py`
   - Mechanism: official-style rigid cylinder pendulum starts horizontal and swings under negative-y gravity through a z-axis `ChLinkLockRevolute` hinge at `[0,0,1]`.
   - Diagnostics: COM, velocity, angle, hinge gap, maximum hinge gap, tip position, minimum COM y, maximum speed, energy proxy, mass, length, body count, and link count.
2. `pychrono_demos/mbs/slider_crank/SliderCrank.py`
   - Mechanism: official-style slider-crank with a constant-speed crank motor, flywheel, connecting rod, piston, two revolute joints, and one x-axis prismatic piston guide.
   - Diagnostics: motor angle, expected angle, piston position and velocity, analytic piston position, position error, maximum position error, crank-pin gap, wrist-pin gap, maximum joint gap, geometry constants, body count, and link count.
3. `pychrono_demos/ports/basic_tutorial_2024.py`
   - Mechanism: 12 kg visible mass attached to a fixed anchor by a coil-rendered `ChLinkTSDA`, with negative-y gravity producing spring stretch and sag.
   - Diagnostics: mass position and velocity, spring length, extension, radial speed, Chrono and analytic spring forces, minimum y, maximum extension, maximum speed, mass, stiffness/damping, body count, and link count.
4. `pychrono_demos/ports/connector_gravity_system.py`
   - Mechanism: four light satellites orbit a massive central body under inverse-square Newtonian gravity, integrated with RK4 and rendered with scaled sphere positions.
   - Diagnostics: outer satellite position, outer speed, coordinate sum, exact circular-orbit error, maximum radius error, outer energy, satellite count, star mass, body count, and link count.
5. `pychrono_demos/ports/four_bar_iftomm.py`
   - Mechanism: IFToMM-style planar double four-bar with five visible rigid bars, three ground revolutes, four inter-bar revolutes, fixed pin markers, and endpoint markers.
   - Diagnostics: bar positions, bar0 angle, total energy, energy drift, maximum energy drift, seven joint closure gaps, maximum joint gap, joint count, bar count, mass, length, body count, and link count.
6. `pychrono_demos/ports/rigid_rotor_3d_basic_behaviour.py`
   - Mechanism: eccentric Laval rotor with a visible shaft/disk body, two fixed bearing supports, Cartesian `ChLinkBushing` stiffness/damping matrices, mode-dependent x spin, and visual-only coil bearing indicators.
   - Diagnostics: shaft point, left/right bearing deflection, maximum deflection, angular velocity vector, spin error, maximum spin error, critical speed, resonance ratio, eccentricity, damping, bushing count, visual-spring count, body count, and link count.
7. `pychrono_demos/ports/general_contact_friction_tests.py`
   - Mechanism: SMC friction/contact suite with floor/walls/stairs, free rolling sphere, critical midpoint sphere, pressure contact pair, rolling-friction pair, stair sphere, and sliding cube analogue.
   - Diagnostics: coordinate sum over tracked bodies, free sphere position, stair sphere position, cube position, cube speed, maximum cube speed, minimum stair height, contact count, maximum contact count, friction, contact stiffness/damping, tracked body count, body count, and link count.
8. `pychrono_demos/ports/contact_sphere_sphere_test.py`
   - Mechanism: zero-gravity SMC sphere-sphere bounce test with one moving sphere travelling between two fixed contact spheres using explicit restitution and stiffness settings.
   - Diagnostics: moving sphere y and vy, lower/upper signed gaps, minimum gaps, maximum overlap, contact count, maximum contacts, maximum speed, y kinetic energy, restitution, stiffness/damping, body count, and link count.
9. `pychrono_demos/ports/generic_joint_user_function_test.py`
   - Mechanism: five visible fixed links replay time-varying x/z joint-offset rotations, with endpoint markers, body axes, joint markers, and mutable visual axes for driven and free joint directions.
   - Diagnostics: ramp value, phi_x, phi_z, offset magnitude, maximum offset, final body position, final right-joint position, chain span, solution scalar, body count, joint-marker count, total body count, and link count.
10. `pychrono_demos/ports/convex_contact_test.py`
   - Mechanism: tilted convex roller contact demo using a stable SMC cylindrical contact proxy with a polynomial solid-of-revolution triangle-mesh visual and checkerboard ground.
   - Diagnostics: roller position, angular velocity vector, angular speed norm, maximum angular speed, contact count, maximum contacts, minimum z, mass, collision radius, tilt angle, profile sample count, body count, and link count.
11. `pychrono_demos/ports/create_sphere_quad_contact.py`
   - Mechanism: side-by-side SMC sphere contact comparison with a two-triangle patch visual on one support and a quad-style patch visual on the other, using identical sphere groups and material constants.
   - Diagnostics: total average z, triangle-side average z, quad-side average z, average-height delta, position norm, maximum position norm, minimum average z, left/right speed sums, contact count, maximum contacts, sphere count, patch count, material constants, body count, and link count.
12. `pychrono_demos/ports/contact_sphere_sphere_eapm.py`
   - Mechanism: adhesive SMC sphere-sphere contact where a physical `ChLinkTSDA` loading spring drives one sphere into a fixed sphere and a separate zero-force coil spring shows the loading direction.
   - Diagnostics: moving sphere y and vy, current spring length, contact gap, target distance, target error, maximum target error, spring force, visual spring length, minimum gap, maximum compression, contacts, maximum contacts, adhesion, drive stiffness/damping, contact stiffness, body count, and link count.
13. `pychrono_demos/ports/drive_train_test.py`
   - Mechanism: four-piston drivetrain replay with visible crank throws, four rods, four pistons, pin markers, gear-ratio rotors, a flywheel, torque arrow, and two `ChLinkTSDA` support springs rendered as coils.
   - Diagnostics: crank/flywheel angles, solution delta, crank speed, gear angles, four piston strokes, stroke span, average stroke, support spring extensions, maximum support extension, body count, and link count.
14. `pychrono_demos/ports/mecanum_wheel_rolling_disc_test.py`
   - Mechanism: SMC mecanum chassis with a 500 kg body, four contact wheel cylinders, revolute axle joints, torque loads, chassis drive force, and 12 diagonal roller visuals on every wheel.
   - Diagnostics: chassis pose and velocity, desired velocity, target wheel speeds, actual wheel x speeds, wheel errors, maximum wheel error, maximum chassis speed error, contacts, maximum contacts, friction angles, chassis mass, body count, and link count.
15. `pychrono_demos/ports/involute_gear_graphics.py`
   - Mechanism: zero-gravity involute gear/rack visual drive with explicit tooth-ring visuals, an orange toothed rack, rack-pinion kinematics, and two coil-rendered TSDA spring-dampers for rack drive and gear compliance.
   - Diagnostics: rack position, rack offset, target offset, rack velocity, both shaft angles and angular speeds, wrapped gear-ratio error, maximum offset error, maximum ratio error, spring lengths, tooth counts, module, body count, and link count.
16. `pychrono_demos/ports/piston_engine.py`
   - Mechanism: kinematic four-cylinder boxer engine with a crankshaft, four phased crank throws, four blue connecting rods, four opposed piston cylinders, and a transparent housing.
   - Diagnostics: crank angle, four piston x positions, piston position sum, mean, span, maximum absolute balance sum, maximum span, conrod angles, drive speed, piston count, body count, and link count.
17. `pychrono_demos/ports/connector_rigid_body_spring_damper_test.py`
   - Mechanism: launched rigid box restrained to ground by a six-DOF `ChLinkBushing` with diagonal stiffness/damping matrices, plus an offset zero-force `ChLinkTSDA` rendered as a coil to show the compliant connection.
   - Diagnostics: body position, velocity, local angular velocity, marker sum, maximum marker sum, displacement to anchor, maximum y, maximum speed, visual spring length/extension, stiffness/damping constants, body count, and link count.
18. `pychrono_demos/ports/coordinate_spring_damper.py`
   - Mechanism: one-dimensional forced spring-mass slider constrained by a `ChLinkLockPrismatic`, connected to ground by a physical coil-rendered `ChLinkTSDA`, and driven by a constant x force.
   - Diagnostics: displacement, analytic damped-oscillator displacement, error, maximum absolute error, velocity, maximum speed, spring length, extension, spring force, displacement extrema, mass, stiffness, damping, force, body count, and link count.
19. `pychrono_demos/ports/kinematic_tree_pendulum.py`
   - Mechanism: one-link kinematic-tree pendulum analogue with a visible rigid bar, z-axis `ChLinkLockRevolute` support, endpoint/pivot markers, and scalar Euler/midpoint/RK4 comparison integration.
   - Diagnostics: Chrono generalized angle and angular speed, RK4 reference angle, RK4 delta, Euler delta, link midpoint, pivot error, maximum pivot error, minimum y, maximum angular speed, link mass, pivot inertia, body count, and link count.
20. `pychrono_demos/ports/double_pendulum_2d_control.py`
   - Mechanism: controlled planar double pendulum with two visible links driven by `ChLinkMotorRotationAngle` motors: one absolute sinusoidal target and one equal-opposite relative sinusoidal target.
   - Diagnostics: absolute angle, relative angle, desired angles, tracking errors, maximum errors, tip position, minimum tip y, maximum tip speed, target omega, link length, body count, and link count.

Current batch010 files:
- `batch_010_accepted_partial.jsonl`
- `batch_010_final_quality.jsonl`
- `batch_010_final_quality_summary.json`
- `batch_010_partial_quality_summary.json`
- `check_batch_010_partial_quality.py`
- `write_batch010_initial_records.py`
- `validation_batch_010_partial/validation_report.jsonl`
- `validation_batch_010_final_quality/validation_report.jsonl`
- `official_single_pendulum_curated.py`
- `official_slider_crank_curated.py`
- `basic_tsda_gravity_mass_curated.py`
- `newtonian_gravity_orbits_curated.py`
- `iftomm_double_four_bar_curated.py`
- `laval_rotor_bearing_curated.py`
- `smc_friction_contact_suite_curated.py`
- `smc_sphere_sphere_bounce_curated.py`
- `write_batch010_more_records_02.py`
- `generic_joint_offset_chain_curated.py`
- `convex_roll_contact_curated.py`
- `sphere_quad_patch_contact_curated.py`
- `adhesive_sphere_contact_curated.py`
- `write_batch010_more_records_03.py`
- `drivetrain_four_piston_curated.py`
- `mecanum_wheel_chassis_curated.py`
- `involute_gear_rack_curated.py`
- `piston_engine_boxer_curated.py`
- `write_batch010_more_records_04.py`
- `rigid_bushing_spring_damper_curated.py`
- `coordinate_spring_slider_curated.py`
- `kinematic_tree_pendulum_curated.py`
- `controlled_double_pendulum_curated.py`
- `write_batch010_more_records_05.py`
- per-demo records JSONL for the twenty accepted demos.

Running total:
- Finalized batches only: 204 demos, 1428 records, 408 runnable code records.

Next work:
- Start batch011 with the same manual-read, mechanism-specific record writing, quality screen, and extract/compile/no-vis validator gate.
- Prefer unused core-runnable demos; defer sensor/ROS examples until their imports can satisfy the same validator gate or a verified core-equivalent task is curated.
