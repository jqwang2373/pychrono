# Batch 006 Review

Status: finalized.

Current scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Partial validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Final-quality validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Partial validator report: `codex/sft_data/manual_review/validation_batch_006_partial/validation_report.jsonl`.
- Final validator report: `codex/sft_data/manual_review/validation_batch_006_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/ports/mini_distance_constraint.py`
   - Mechanism: 50 kg visible sphere constrained to a fixed anchor by `ChLinkDistance` under gravity, behaving like a fixed-length pendulum.
   - Diagnostics: position, velocity, current distance, length error, radius, target length, mass, body count, and link count.
2. `pychrono_demos/ports/mini_coordinate_constraint.py`
   - Mechanism: 5 kg visible sphere driven along x by `ChLinkMotorLinearPosition` using an interpolated half-cosine offset command.
   - Diagnostics: actual coordinate, command value, tracking error, offset amplitude, mass, body count, and link count.
3. `pychrono_demos/ports/mini_torsional_spring_damper.py`
   - Mechanism: rigid arm on a z-axis revolute joint loaded by 1 N m torque and resisted by `ChLinkRSDA` with k=2000 N m/rad and c=20 N m s/rad.
   - Diagnostics: z angle, angular velocity, spring torque, applied torque, `static_angle=T/k`, stiffness, damping, body count, and link count.
4. `pychrono_demos/ports/mini_gravity_orbit.py`
   - Mechanism: Newtonian inverse-square orbit integrated from a physical state vector, with PyChrono visual bodies for center, satellite, and orbit guide.
   - Diagnostics: position, velocity, radius, radius error, `y_over_R`, energy drift, gravitational constant, and visual body count.
5. `pychrono_demos/ports/mini_cartesian_spring_damper.py`
   - Mechanism: 5 kg visible sphere connected to ground by a translational `ChLinkBushing` with 5000 N/m x/y/z stiffness, y-only damping, and a -5 N y load; a zero-force TSDA gives coil visualization.
   - Diagnostics: displacement vector, velocity vector, `static_y=F/k`, bushing force vector, stiffness tuple, y damping, load, visual spring length, body count, and link count.
6. `pychrono_demos/ports/mini_coordinate_spring_damper.py`
   - Mechanism: 5 kg x-slider constrained by `ChLinkLockPrismatic` and resisted by a `ChLinkTSDA` custom `ForceFunctor` with `F=-(0.1*k*x+k*x^3+c*vx)`.
   - Diagnostics: coordinate, velocity, spring length, link force, independently recomputed analytic force, load, linear/cubic stiffness constants, damping, visual spring length, body count, and link count.
7. `pychrono_demos/ports/mini_mass_point.py`
   - Mechanism: free 1 kg sphere in zero gravity with initial position `(1.5,1,0)` and velocity `(0.5,0,0)`, plus a fixed visual rail.
   - Diagnostics: position, velocity, exact `x=1.5+0.5*t`, x error, speed, mass, body count, and link count.
8. `pychrono_demos/ports/mini_revolute_z.py`
   - Mechanism: rigid visual arm constrained by `ChLinkLockRevolute` about z and driven by a constant 1 N m `ForceRz` torque.
   - Diagnostics: z angle, z angular velocity, torque, expected constant-acceleration angle/omega, angle error, omega error, body count, and link count.
9. `pychrono_demos/ports/mini_spring_damper.py`
   - Mechanism: 1 kg visible sphere attached to ground by a physical `ChLinkTSDA` with rest length 1.0 m, initial length 1.05 m, k=100 N/m, and c=1 Ns/m.
   - Diagnostics: position, velocity, spring length, extension, link force, independently computed analytic force, rest length, stiffness, damping, body count, and link count.
10. `pychrono_demos/ports/mini_rigid_body_spring_damper.py`
   - Mechanism: 1 kg visible box launched with vy=1000 m/s and attached to ground through a translational `ChLinkBushing` with 500 N/m stiffness and 5 Ns/m y damping.
   - Diagnostics: y position, y velocity, y bushing force, energy proxy, stiffness, damping, initial velocity, visual spring length, body count, and link count.
11. `pychrono_demos/ports/mini_mass_1d.py`
   - Mechanism: 1 kg visible box constrained to x by `ChLinkLockPrismatic`, moving in zero gravity from x=1.5 with vx=0.5.
   - Diagnostics: x position, x velocity, exact `x=1.5+0.5*t`, x error, y/z drift, mass, body count, and link count.
12. `pychrono_demos/ports/mini_rotational_mass_1d.py`
   - Mechanism: scalar `ChShaft` rotational inertia with angle 1.5 rad and angular speed 0.5 rad/s, driving a fixed rotor visual.
   - Diagnostics: shaft angle, angular velocity, exact angle, angle error, wrapped angle, inertia, shaft count, and visual body count.
13. `pychrono_demos/ports/mini_load_mass_proportional.py`
   - Mechanism: 2 kg visible sphere under mass-proportional z acceleration through system gravity, equivalent to `Fz=m*a`.
   - Diagnostics: position, velocity, exact z position, z error, exact z velocity, z-velocity error, mass, acceleration, force, and body count.
14. `pychrono_demos/ports/mini_mass_point_2d.py`
   - Mechanism: 1 kg visible mass point constrained to the xy plane by `ChLinkLockPlanar`, with constant x velocity.
   - Diagnostics: position, velocity, exact x position, x error, z-plane error, xy speed, mass, body count, and link count.
15. `pychrono_demos/ports/mini_rigid_body_2d.py`
   - Mechanism: planar rigid body with constant x translation and constant z spin, initialized at theta=pi/4 with omega_z=0.75*pi.
   - Diagnostics: position, velocity, exact x, x error, unwrapped theta, wrapped z angle, z angular velocity, wrapped-angle error, and body count.
16. `pychrono_demos/ports/mini_object_kinematic_tree.py`
   - Mechanism: one-link revolute tree analogue: a 1 m rigid link attached at base offset `(0.5,0,0)` by `ChLinkLockRevolute` and falling under -y gravity.
   - Diagnostics: Chrono angle, RK4 scalar reference angle, angle error, angular speed, reference angular speed, tip position, pivot error, link mass, pivot inertia, body count, and link count.
17. `pychrono_demos/ports/mini_object_ancf_cable.py`
   - Mechanism: static 32-element ANCF cable cantilever clamped at the root by `ChLinkNodeFrame` and `ChLinkNodeSlopeFrame`, solved under gravity with SparseQR.
   - Diagnostics: node count, element count, free-end position, `ux=end_x-L`, `uy`, tip deflection, reference displacement, reference error, section area, and Young modulus.
18. `pychrono_demos/ports/three_springs_distance.py`
   - Mechanism: 2.5 kg mass linked to one anchor by exact `ChLinkDistance`, connected to two other anchors by coil-rendered `ChLinkTSDA` springs, and pulled by a +10 N x force.
   - Diagnostics: position, velocity, current distance, distance error, maximum distance error, spring lengths, spring forces, maximum spring force, applied force, body count, and link count.
19. `pychrono_demos/ports/spring_mass_friction.py`
   - Mechanism: 1 kg spring-mass oscillator with a custom `ChLinkTSDA` `ForceFunctor` combining linear spring force and regularized Stribeck friction, driven by a 200 N then 40 N x load.
   - Diagnostics: x position, x velocity, extension, spring length, link velocity, load, friction, Chrono link force, independently recomputed analytic force, force delta, max extension, max speed, body count, and link count.
20. `pychrono_demos/ports/pendulum_friction.py`
   - Mechanism: 0.8 m rigid pendulum on a z-axis `ChLinkLockRevolute`, falling under gravity while a `ChLinkRSDA` `TorqueFunctor` applies regularized dry-friction torque at the tip.
   - Diagnostics: z angle, z angular velocity, tip position, tip speed, reported friction torque, functor torque, torque sign residual, gravity torque, maximum friction torque, pivot error, maximum pivot error, body count, and link count.

Current batch006 files:
- `batch_006_accepted_partial.jsonl`
- `batch_006_final_quality.jsonl`
- `batch_006_partial_quality_summary.json`
- `batch_006_final_quality_summary.json`
- `check_batch_006_partial_quality.py`
- `finalize_batch_006_quality.py`
- `write_batch006_initial_records.py`
- `write_batch006_more_records_02.py`
- `write_batch006_more_records_03.py`
- `write_batch006_more_records_04.py`
- `write_batch006_more_records_05.py`
- `validation_batch_006_partial/validation_report.jsonl`
- `validation_batch_006_final_quality/validation_report.jsonl`
- `distance_constraint_mass_curated.py`
- `coordinate_motor_offset_curated.py`
- `torsional_spring_damper_curated.py`
- `newtonian_gravity_orbit_curated.py`
- `cartesian_bushing_spring_damper_curated.py`
- `nonlinear_coordinate_spring_curated.py`
- `free_mass_point_motion_curated.py`
- `revolute_z_torque_curated.py`
- `linear_tsda_spring_mass_curated.py`
- `rigid_body_bushing_launch_curated.py`
- `prismatic_mass_1d_curated.py`
- `shaft_rotational_mass_1d_curated.py`
- `mass_proportional_gravity_load_curated.py`
- `planar_mass_point_2d_curated.py`
- `planar_rigid_body_2d_curated.py`
- `one_link_revolute_tree_curated.py`
- `ancf_cable_static_curated.py`
- `three_springs_distance_curated.py`
- `stribeck_spring_mass_curated.py`
- `frictional_revolute_pendulum_curated.py`
- per-demo records JSONL for the twenty accepted demos.

Running total after finalizing batch006:
- Finalized batches: 124 demos, 868 records, 248 runnable code records.

Next work:
- Start batch007 with the same 20-30 demo target.
- Keep the same gate: manual source read, mechanism-specific records, quality screen, extract/compile/no-vis validator.
