# Batch 011 Review

Status: finalized.

Batch 011 contains 20 manually reviewed PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`

Final batch files:

- `batch_011_accepted_partial.jsonl`
- `batch_011_partial_quality_summary.json`
- `batch_011_final_quality.jsonl`
- `batch_011_final_quality_summary.json`
- `check_batch_011_partial_quality.py`
- `finalize_batch_011_quality.py`
- `write_batch011_initial_records.py`
- `write_batch011_more_records_02.py`
- `write_batch011_more_records_03.py`
- `write_batch011_more_records_04.py`
- `write_batch011_more_records_05.py`
- `validation_batch_011_partial/validation_report.jsonl`
- `validation_batch_011_final_quality/validation_report.jsonl`
- `four_wheel_steered_car_curated.py`
- `cylinder_on_sphere_bed_curated.py`
- `coordinate_vector_distance_pendulum_curated.py`
- `coordinate_spring_ext_curated.py`
- `contact_coordinate_stop_curated.py`
- `preloaded_sliding_sphere_contact_curated.py`
- `contact_curve_slot_bucket_curated.py`
- `rigid_body_bushing_rows_curated.py`
- `lugre_friction_ode1_curated.py`
- `visual_ball_bearing_curated.py`
- `visual_roller_bearing_curated.py`
- `stiff_flyball_governor_curated.py`
- `interactive_stribeck_friction_mass_curated.py`
- `laval_rotor_runup_curated.py`
- `six_sphere_triangle_patch_contact_curated.py`
- `reeving_nine_pulley_path_curated.py`
- `circular_curve_pin_curated.py`
- `analytic_distance_sensor_curated.py`
- `serial_robot_dh_tree_curated.py`
- `puma_inverse_kinematics_curated.py`
- `four_wheel_steered_car_records.jsonl`
- `cylinder_on_sphere_bed_records.jsonl`
- `coordinate_vector_distance_pendulum_records.jsonl`
- `coordinate_spring_ext_records.jsonl`
- `contact_coordinate_stop_records.jsonl`
- `preloaded_sliding_sphere_contact_records.jsonl`
- `contact_curve_slot_bucket_records.jsonl`
- `rigid_body_bushing_rows_records.jsonl`
- `lugre_friction_ode1_records.jsonl`
- `visual_ball_bearing_records.jsonl`
- `visual_roller_bearing_records.jsonl`
- `stiff_flyball_governor_records.jsonl`
- `interactive_stribeck_friction_mass_records.jsonl`
- `laval_rotor_runup_records.jsonl`
- `six_sphere_triangle_patch_contact_records.jsonl`
- `reeving_nine_pulley_path_records.jsonl`
- `circular_curve_pin_records.jsonl`
- `analytic_distance_sensor_records.jsonl`
- `serial_robot_dh_tree_records.jsonl`
- `puma_inverse_kinematics_records.jsonl`

Accepted demos:

1. `pychrono_demos/ports/car_rolling_disc_test.py`
   - Four-wheel steered rolling-disc car with SMC contact, front steering angles, rear drive torques, four revolute wheel axles, and body/wheel visualization.
   - Diagnostics: chassis pose, velocity, speed, yaw, drive/all wheel angular rates, steering angles, drive torque, contact counts, axle gaps, mass, body count, and link count.

2. `pychrono_demos/ports/general_contact_cylinder_trigs.py`
   - Rolling cylinder on a bed of fixed contact spheres with SMC material settings and visible cylinder/sphere geometry.
   - Diagnostics: cylinder pose, velocity, `omega_y`, rolling speed, slip, max slip, contacts, max contacts, 217 contact spheres, minimum height, max angular speed, `qnorm`, radius, width, body count, and link count.

3. `pychrono_demos/ports/coordinate_vector_constraint.py`
   - Two-mass distance-constrained double pendulum using point masses, distance links, mutable segment visuals, and anchor markers.
   - Diagnostics: both mass positions, summed first-mass position, two distance errors, max distance error, speeds, max speed, minimum height, energy proxy, mass, length, body count, and link count.

4. `pychrono_demos/ports/coordinate_spring_damper_ext.py`
   - Three-row extended coordinate connector suite with regularized friction, bristle-like friction, limit stops, and a geared rotational case.
   - Diagnostics: row positions, velocities, connector forces, bristle state, gear speeds, gear-ratio error, spring lengths, max absolute displacement, max absolute force, max limit violation, limit, gear ratio, body count, and link count.

5. `pychrono_demos/ports/contact_coordinate_test.py`
   - Stiff one-dimensional SMC contact stop with a radius-0.05, mass-0.25 sphere falling along y onto a fixed floor, visible height guide ticks, and explicit penalty-contact scale.
   - Diagnostics: y, vy, penetration, max penetration, approximate normal force, contacts, max contacts, max speed, radius, mass, stiffness, damping, body count, and link count.

6. `pychrono_demos/ports/general_contact_implicit_2.py`
   - Preloaded sliding SMC sphere contact with radius 0.05, mass 0.025, floor preload `z=R-m*g/(0.5*kn)`, initial x velocity, friction 0.1, a visible guide rail, and a spin stripe.
   - Diagnostics: pose, velocity, angular velocity, tangential speed, roll speed, slip, max absolute slip, x travel, minimum z, penetration, max penetration, contacts, max contacts, friction, stiffness, damping, body count, and link count.

7. `pychrono_demos/ports/contact_curve_example.py`
   - Slot and bucket contact-curve visualization with two kinematically driven lever/pin scenes, polyline curves, closest-point markers, and mutable normal segments.
   - Diagnostics: slot pin/contact/error/max error, bucket pin/contact/error/max error, slot offset, bucket angle, solution norm-like metric, stiffness, damping, body count, and link count.

8. `pychrono_demos/ports/rigid_body_2d_test.py`
   - Three-row rigid-body bushing pendulum comparison with explicit gravity loads, XY `ChLinkBushing` supports, COM/reference markers, mutable centerline/bead visuals, and zero-force TSDA coil visuals.
   - Diagnostics: three yaw angles, three COM positions, coil extensions, max absolute yaw, min COM y, max speed, max spring extension, metric, stiffness, damping, mass, bushing count, visual spring count, body count, and link count.

9. `pychrono_demos/ports/lugre_friction_ode1.py`
   - LuGre ODE1 spring-mass friction benchmark with a moving drive point, visible sliding mass, zero-force TSDA coil spring visual, RK4 integration of x/v/z, and spring/friction force arrows.
   - Diagnostics: x, v, z, z_dot, drive, spring force, friction, Stribeck `g(v)`, max friction, max spring force, max |z|, optional 25 s reference error, LuGre constants, body count, and link count.

10. `pychrono_demos/ports/ball_bearing_model.py`
   - Visual two-ball-bearing shaft with fixed outer rings, spinning shaft/inner rings, two cages, and 28 individual ball bodies with orbit and spin kinematics.
   - Diagnostics: shaft angle, cage angle, shaft angular speed, ball spin, sample ball position/speed, max sample speed, load/torque schedules, bearing count, balls per bearing, total balls, radii, body count, and link count.

11. `pychrono_demos/ports/roller_bearing_model.py`
   - Visual roller-bearing kinematics with fixed beaded outer race, rotating inner race, cage, and eight cylindrical rollers constrained by explicit cage-radius motion.
   - Diagnostics: inner angle, cage angle, inner angular speed, roller spin, sample roller position/speed, max sample speed, radial error, roller count, radii, cage speed ratio, body count, and link count.

12. `pychrono_demos/ports/stiff_flyball_governor.py`
   - Stiff flyball governor layout with spinning shaft, slider, two flyball rods, four compliant `ChLinkBushing` supports, and two real slider-to-rod TSDA coil springs.
   - Diagnostics: slider z/range, shaft phase, two ball radii, max ball radius, spring lengths, spring forces, max spring force, omega, beta0, spring constants, bushing count, spring count, body count, and link count.

13. `pychrono_demos/ports/mass_spring_friction_interactive.py`
   - Interactive Stribeck friction mass with a moving belt visual, blue mass block, fixed anchor, zero-force TSDA coil spring, and mutable friction/load arrows driven by scheduled parameters.
   - Diagnostics: band speed, dynamic friction, static offset, stiffness, relative damping, displacement, velocity, friction, add-force state, spring length, max spring length, max displacement, max friction, max band speed, body count, and link count.

14. `pychrono_demos/ports/rigid_rotor_3d_runup.py`
   - Torque-driven Laval rotor runup with eccentric shaft geometry, body-fixed torque, two Cartesian `ChLinkBushing` bearing supports, and two zero-force TSDA bearing coil visuals.
   - Diagnostics: shaft marker position, angular velocity, omega_x in Hz, max omega_x, max shaft radius, coil extensions, max extension, torque, eccentricity, natural frequency, stiffness, damping, bushing count, visual spring count, body count, and link count.

15. `pychrono_demos/ports/sphere_triangle_test.py`
   - Six-sphere SMC contact over a square patch drawn as two visible triangle meshes with edge markers, checker tiles, radial initial velocities, friction, and restitution.
   - Diagnostics: sphere count, avg/min/max z, min avg z, avg/max speed, max speed seen, position norm, contacts, max contacts, radius, mass, friction, restitution, stiffness, damping, patch size, body count, and link count.

16. `pychrono_demos/ports/reeving_system.py`
   - Nine-pulley reeving path visualization with a closed shortest-arc rope path, radius-scaled pulley rotations, and 44 moving rope marker spheres sampled along the path.
   - Diagnostics: drive angle, drive omega, rope offset, rope speed, max rope speed, first pulley angular speed, sample marker position, max marker z, path length, pulley count, tracer count, marker radius, body count, and link count.

17. `pychrono_demos/ports/contact_curve_polynomial.py`
   - Semicircular guide-pin contact analogue with a blue pin on the inward offset arc, visible guide curve, endpoints, active contact marker, contact normal segment, and scalar phi dynamics.
   - Diagnostics: phi, phi_dt, pin position, speed, contact point, radial gap, max speed, max absolute phi, endpoint bounces, stiffness, damping, body count, and link count.

18. `pychrono_demos/ports/distance_sensor.py`
   - Analytic distance-sensor scene with a moving sphere, rotating table marker, sagging cable visual, five color-coded ray sensors, start markers, and hit markers.
   - Diagnostics: sphere position, cable tip, per-ray distance, velocity contribution and hit flag, sphere velocity, combined result metric, table omega, sphere velocity, stiffness, body count, and link count.

19. `pychrono_demos/ports/serial_robot_kinematic_tree.py`
   - Six-axis serial robot trajectory replay using standard DH transforms, constant-acceleration joint waypoint interpolation, visible joints, local axes, link spans, COM arms, and tool/TCP graphics.
   - Diagnostics: joint coordinates, q sum, qd norm, TCP position, max TCP speed, segment count, trajectory point count, segment time, total mass, body count, and link count.

20. `pychrono_demos/ports/serial_robot_inverse_kinematics.py`
   - PUMA-style inverse-kinematics replay with damped-least-squares pose solving, duration-limited sampled path precompute, target trace, reference frames, actual/target TCP markers, joint axes, COM markers, and gripper.
   - Diagnostics: solved q, q sum, actual TCP, target TCP, position error, rotation error, max path error, path success flag, max iterations, sample count, tool z offset, body count, and link count.

Running totals:

- Finalized batches only: 11 batches, 224 demos, 1568 records, 448 runnable code records

Remaining work:

- Batch 011 is complete.
- Continue with the next manually reviewed batch from unused PyChrono demos.
