# Batch 013 Review

Status: finalized.

Batch 013 contains 20 manually reviewed PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`

Final batch files:

- `batch_013_accepted_partial.jsonl`
- `batch_013_partial_quality_summary.json`
- `batch_013_final_quality.jsonl`
- `batch_013_final_quality_summary.json`
- `check_batch_013_partial_quality.py`
- `finalize_batch_013_quality.py`
- `write_batch013_initial_records.py`
- `write_batch013_more_records_02.py`
- `write_batch013_more_records_03.py`
- `write_batch013_more_records_04.py`
- `write_batch013_more_records_05.py`
- `validation_batch_013_partial/validation_report.jsonl`
- `validation_batch_013_final_quality/validation_report.jsonl`
- `four_bar_gravity_tree_curated.py`
- `four_bar_joint_control_curated.py`
- `hydraulic_static_actuator_curated.py`
- `two_pulley_belt_drive_curated.py`
- `smc_sphere_floor_contact_curated.py`
- `cartesian_bushing_spring_curated.py`
- `distance_constraint_pendulum_curated.py`
- `torsional_rsda_arm_curated.py`
- `prismatic_tsda_slider_curated.py`
- `revolute_z_torque_arm_curated.py`
- `newtonian_orbit_curated.py`
- `spatial_slider_crank_3d_curated.py`
- `nonlinear_coordinate_spring_curated.py`
- `coordinate_motor_offset_curated.py`
- `rigid_body_bushing_launch_curated.py`
- `rotational_shaft_inertia_curated.py`
- `tcp_locked_four_bar_user_torque_curated.py`
- `three_sheave_reeving_springs_curated.py`
- `tower_crane_reeving_replay_curated.py`
- `ancf_cable_static_sag_curated.py`
- `four_bar_gravity_tree_records.jsonl`
- `four_bar_joint_control_records.jsonl`
- `hydraulic_static_actuator_records.jsonl`
- `two_pulley_belt_drive_records.jsonl`
- `smc_sphere_floor_contact_records.jsonl`
- `cartesian_bushing_spring_records.jsonl`
- `distance_constraint_pendulum_records.jsonl`
- `torsional_rsda_arm_records.jsonl`
- `prismatic_tsda_slider_records.jsonl`
- `revolute_z_torque_arm_records.jsonl`
- `newtonian_orbit_records.jsonl`
- `spatial_slider_crank_3d_records.jsonl`
- `nonlinear_coordinate_spring_records.jsonl`
- `coordinate_motor_offset_records.jsonl`
- `rigid_body_bushing_launch_records.jsonl`
- `rotational_shaft_inertia_records.jsonl`
- `tcp_locked_four_bar_user_torque_records.jsonl`
- `three_sheave_reeving_springs_records.jsonl`
- `tower_crane_reeving_replay_records.jsonl`
- `ancf_cable_static_sag_records.jsonl`

Accepted demos:

1. `pychrono_demos/ports/four_bar_kinematic_tree_gravity.py`
   - Gravity-driven closed-loop four-bar with three visible rigid links, four `ChLinkLockRevolute` pin joints, endpoint markers, fixed ground hubs, and gravity `(0.5,-9.81,0)`.
   - Diagnostics: coupler midpoint, three link angles, four joint gaps, closing-loop error, maximum joint gap, link speeds, max speed, gravity vector, body count, and link count.

2. `pychrono_demos/ports/four_bar_kinematic_tree_joint_control.py`
   - D-controlled closed-loop four-bar whose base revolute applies `tau_z = D*(omega_target - omega_z)` through active `ForceRz()`, while the remaining revolute pins maintain the closed loop.
   - Diagnostics: driven crank angular speed, target speed, velocity error, control torque, max absolute torque, coupler midpoint, joint gaps, loop error, max joint gap, link speeds, max speed, D gain, body count, and link count.

3. `pychrono_demos/ports/hydraulic_actuator_static_initialization.py`
   - Hinged 120 kg arm supported by a static-preloaded hydraulic actuator analogue implemented as a `ChLinkTSDA` with a custom force functor and mutable barrel/rod/stroke visuals.
   - Diagnostics: arm angle, actuator length, target length, length error, current force, static preload force, max force, chamber pressures, valve commands, solution norm, max length error, max arm speed, piston area, body count, and link count.

4. `pychrono_demos/ports/belt_drive_reeving_system.py`
   - Two equal-radius pulleys with a ramped drive speed and a closed tangent-and-arc belt path, visualized by 32 moving patch bodies plus belt centerline segments.
   - Diagnostics: drive angle, drive angular speed, belt speed, max belt speed, sample belt-patch position, closed path length, patch count, pulley radius, pulley spacing, body count, and link count.

5. `pychrono_demos/ports/general_contact_implicit_1.py`
   - SMC sphere-floor contact setup with a 25 g red sphere falling under -z gravity toward a contact-enabled floor, explicit stiffness/damping/friction/restitution material constants, and height gauge visuals.
   - Diagnostics: sphere position, velocity, angular velocity, speed, max speed, penetration, max penetration, current/max contact counts, estimated time to impact, coordinate sum, material constants, body count, and link count.

6. `pychrono_demos/ports/mini_cartesian_spring_damper.py`
   - Cartesian spring-damper connector implemented as a diagonal `ChLinkBushing` between a 5 kg mass and ground, with a separate zero-force `ChLinkTSDA` carrying a visible coil spring.
   - Diagnostics: mass position/velocity, y displacement, static displacement `F/k`, y error, max error, bushing force vector, speed, max speed, visual spring length, stiffness/damping/load constants, mass, body count, and link count.

7. `pychrono_demos/ports/mini_distance_constraint.py`
   - Distance-constrained point-mass pendulum with a 50 kg sphere held one meter from a fixed anchor by `ChLinkDistance` and a mutable segment visual following the true constraint line.
   - Diagnostics: mass position/velocity, current distance, length error, max absolute error, pendulum angle, speed, max speed, max drop, length, mass, body count, and link count.

8. `pychrono_demos/ports/mini_torsional_spring_damper.py`
   - Revolute-Z arm driven by a unit `ForceRz()` torque and resisted by a colocated `ChLinkRSDA` torsional spring-damper rendered with a rotary spring and flat coil visual.
   - Diagnostics: angle, angle rate, RSDA torque, model torque `-k*theta-c*theta_dot`, actuator torque, max angle, max torque, tip position, tip speed, max tip speed, constants, body count, and link count.

9. `pychrono_demos/ports/mini_linear_spring_damper.py`
   - One-dimensional x-slider constrained by `ChLinkLockPrismatic`, pulled by a constant +x body force, and resisted by a physical `ChLinkTSDA` with visible coil spring.
   - Diagnostics: slider position/velocity, x and vx, spring length/rate/force, model force `-k*x-c*vx`, load, max displacement, max force, speed, max speed, guide error, spring constants, mass, body count, and link count.

10. `pychrono_demos/ports/mini_revolute_z.py`
    - Unit-inertia arm constrained by a revolute-Z joint and driven through active `ForceRz()` with a constant 1 N m torque.
    - Diagnostics: angle, angular speed, angular acceleration `tau/Izz`, expected angle/speed from constant acceleration, angle and speed errors, max angle error, tip position, tip speed, max tip speed, torque, inertia, body count, and link count.

11. `pychrono_demos/ports/mini_gravity_orbit.py`
    - Scaled Newtonian orbit visualizer with a fixed central mass, a blue satellite visual, a circular orbit guide, and explicit inverse-square state integration.
    - Diagnostics: physical position/velocity, radius, radius error, max radius error, speed, circular speed, speed error, energy error, max energy error, angular momentum z, `y/R`, mass constants, visual body count, system body count, and link count.

12. `pychrono_demos/ports/slider_crank_3d_test.py`
    - Spatial slider-crank with 3D crank AB, connecting rod BC, yellow slider block, revolute support at A, x-prismatic guide at C, and spherical joints at B and C.
    - Diagnostics: slider pose and speed, max slider speed, crank and conrod angular velocities, joint gaps at A/B/C, max joint gap, conrod norm, slider lateral error, link lengths, body count, and link count.

13. `pychrono_demos/ports/mini_coordinate_spring_damper.py`
    - Nonlinear coordinate spring-damper slider: 5 kg mass on an x-prismatic guide, +1 N x load, physical TSDA with custom force functor `F=-(0.1*k*u+k*u^3+c*v)`, and coil spring visualization.
    - Diagnostics: position, velocity, x coordinate, x speed, spring length, spring speed, spring force, model force, load, max displacement, max force, max speed, guide error, constants, body count, and link count.

14. `pychrono_demos/ports/mini_coordinate_constraint.py`
    - Linear position motor prescribes x motion through `ChLinkMotorLinearPosition` and `ChFunctionInterp` samples of cosine offset `0.5*(1-cos(0.5*pi*t))*0.1`.
    - Diagnostics: coordinate, offset, position error, velocity, offset velocity, speed error, max errors, pose, amplitude, body count, and link count.

15. `pychrono_demos/ports/mini_rigid_body_spring_damper.py`
    - 1 kg cube launched with `vy=1000` against a translational `ChLinkBushing` with stiffness `(500,500,500)`, y damping 5, and a large zero-force coil visual.
    - Diagnostics: position, velocity, y coordinate, y speed, bushing force, max displacement, max speed, max force, energy proxies, visual spring length, constants, body count, and link count.

16. `pychrono_demos/ports/mini_rotational_mass_1d.py`
    - Unit-inertia `ChShaft` initialized at `psi=1.5` and speed `0.5`, with a fixed visual rotor disk following `QuatFromAngleZ(shaft.GetPos())`.
    - Diagnostics: shaft angle, speed, exact angle, error, max error, wrapped angle, inertia, initial constants, visual body count, system body count, and link count.

17. `pychrono_demos/ports/four_bar_kinematic_tree_uf.py`
    - TCP-locked user-torque four-bar with three visible slender links, a transparent cube link, four revolute-Z joints, a real `ChLinkLockLock` closing the cube local TCP `(-1,-0.5,0)` back to ground, and feedback torque `tau_z=100*(-20-omega_z)`.
    - Diagnostics: base angular speed, target speed, velocity error, torque, max torque, cube pose, TCP position, loop error, joint gaps, max speed, gain, body count, and link count.

18. `pychrono_demos/ports/reeving_system_springs_test.py`
    - Three-sheave reeving system with fixed left/right sheaves, a free center sheave, two physical `ChLinkTSDA` support spring-dampers, native coil spring visuals, and a mutable rope path with a center half-wrap.
    - Diagnostics: center sheave position/velocity, rope length, reference length, length error, spring lengths/forces, max force, max drop, stiffness/damping constants, sheave count, body count, and link count.

19. `pychrono_demos/ports/crane_reeving_system.py`
    - Tower crane reeving replay with fixed tower/boom, moving carriage and hook blocks, 12 red sheaves, SmoothStep carriage/hoist offsets, mutable carriage and hook rope polylines, and a hook trace.
    - Diagnostics: replay time, drive time, carriage/hook offsets, carriage and hook positions, rope lengths, reference lengths, trace point count, sheave count, rope stiffness/damping, body count, and link count.

20. `pychrono_demos/ports/mini_object_ancf_cable_2d.py`
    - Static ANCF cable sag solve using `ChSystemSMC`, `ChMesh`, `ChBuilderCableANCF`, 32 cable elements, `ChBeamSectionCable`, first-node position and slope constraints, `ChSolverSparseQR`, and FEA bending/node visuals.
    - Diagnostics: node and element counts, free-end position, displacement, reference `ux`, reference error, `EA`, `EI`, `rhoA`, length, section area, draw radius, body count, link count, and mesh count.

Running totals:

- Finalized batches only: 13 batches, 264 demos, 1848 records, 528 runnable code records

Remaining work:

- Batch 013 is complete.
- Continue batch 014 from unused PyChrono demos.
