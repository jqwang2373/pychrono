# Batch 014 Review

Status: finalized.

Batch 014 contains 20 manually reviewed PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`

Final batch files:

- `batch_014_accepted_partial.jsonl`
- `batch_014_partial_quality_summary.json`
- `batch_014_final_quality.jsonl`
- `batch_014_final_quality_summary.json`
- `check_batch_014_partial_quality.py`
- `finalize_batch_014_quality.py`
- `write_batch014_initial_records.py`
- `write_batch014_more_records_02.py`
- `write_batch014_more_records_03.py`
- `write_batch014_more_records_04.py`
- `write_batch014_more_records_05.py`
- `validation_batch_014_partial/validation_report.jsonl`
- `validation_batch_014_final_quality/validation_report.jsonl`
- `load_feedback_four_bar_curated.py`
- `flexible_pendulum_centerline_curated.py`
- `create_api_sampler_curated.py`
- `coordinate_vector_double_pendulum_curated.py`
- `constant_torque_robot_four_bar_curated.py`
- `two_tree_kinematic_replay_curated.py`
- `generic_ode2_matrix_curated.py`
- `two_node_generic_ode2_spring_curated.py`
- `generic_ode1_oscillator_curated.py`
- `reduced_rotor_sweep_curated.py`
- `lugre_friction_comparison_curated.py`
- `manual_explicit_cable_replay_curated.py`
- `flexible_rotor_3d_coils_curated.py`
- `laval_rotor_2d_curated.py`
- `n_mass_eigenmode_chain_curated.py`
- `rigid_rotor_fwbw_curated.py`
- `load_user_function_springs_curated.py`
- `linear_fem_block_replay_curated.py`
- `main_system_user_functions_curated.py`
- `duffing_user_spring_perf_curated.py`
- `load_feedback_four_bar_records.jsonl`
- `flexible_pendulum_centerline_records.jsonl`
- `create_api_sampler_records.jsonl`
- `coordinate_vector_double_pendulum_records.jsonl`
- `constant_torque_robot_four_bar_records.jsonl`
- `two_tree_kinematic_replay_records.jsonl`
- `generic_ode2_matrix_records.jsonl`
- `two_node_generic_ode2_spring_records.jsonl`
- `generic_ode1_oscillator_records.jsonl`
- `reduced_rotor_sweep_records.jsonl`
- `lugre_friction_comparison_records.jsonl`
- `manual_explicit_cable_replay_records.jsonl`
- `flexible_rotor_3d_coils_records.jsonl`
- `laval_rotor_2d_records.jsonl`
- `n_mass_eigenmode_chain_records.jsonl`
- `rigid_rotor_fwbw_records.jsonl`
- `load_user_function_springs_records.jsonl`
- `linear_fem_block_replay_records.jsonl`
- `main_system_user_functions_records.jsonl`
- `duffing_user_spring_perf_records.jsonl`

Accepted demos:

1. `pychrono_demos/ports/four_bar_kinematic_tree_load_dep.py`
   - Load-feedback closed-loop four-bar with three visible rigid links, four physical `ChLinkLockRevolute` joints, active base `ForceRz()`, and torque law `tau_z=100*(20-omega_z)`.
   - Diagnostics: angular speed, target, velocity error, torque, max torque, coupler midpoint, link angles, four joint gaps, loop error, max joint gap, link speeds, max speed, gain, gravity, body count, and link count.

2. `pychrono_demos/ports/flexible_pendulum_ancf.py`
   - Flexible pendulum centerline replay driven by a damped reduced pendulum equation, with 26 visible node markers, hinge/tip markers, mutable centerline, chord guide, gravity arrow, and material constants.
   - Diagnostics: node and element counts, tip position, tip speed, max tip speed, theta, omega, chord length, max bend, energy proxy, `EA`, `EI`, `rhoA`, body count, and link count.

3. `pychrono_demos/ports/create_functions_test.py`
   - Create-style API sampler scene using SMC contact, mass-point TSDA/distance/force, cylinder/block prismatic and revolute joints, `ChLinkRSDA`, Cartesian `ChLinkBushing`, spherical joint, load container forces/torque, and rolling contact discs.
   - Diagnostics: station positions, mass and disc speeds, spring length/force, distance length, torsion torque, bushing force, visual spring length, contact count, norm, load count, body count, and link count.

4. `pychrono_demos/ports/coordinate_vector_constraint_generic_ode2.py`
   - Coordinate-vector double-pendulum replay with RK4-integrated state `(theta0, omega0, theta1, omega1)`, visible point masses, mutable rod guides, radius guide, and trajectory lines.
   - Diagnostics: point positions and velocities, two length residuals `||p0||-L` and `||p1-p0||-L`, max residual, scalar reference `p0.x+p0.y`, reference error, angles/rates, speed, max speed, energy proxy, length, mass, body count, and link count.

5. `pychrono_demos/ports/four_bar_kinematic_tree_robot.py`
   - Constant-torque robot-style closed four-bar with a visible red crank, blue coupler/rocker links, four physical `ChLinkLockRevolute` joints, base `ForceRz=1.0`, gravity `(0,-9.81,0)`, torque indicator, and pin axes.
   - Diagnostics: base angular speed, torque, coupler midpoint, three link angles, four joint gaps, loop error, max joint gap, link speeds, max speed, gravity, body count, and link count.

6. `pychrono_demos/ports/create_kinematic_tree_test.py`
   - Two kinematic-tree replay: tree 0 is a two-link Rz/Ry chain with decaying coordinates; tree 1 is a seven-link branched Px/Rz/Rz/Rx/Rx/Rx/Rx tree with SmoothStep offsets, fixed visible links, and joint-axis cylinders.
   - Diagnostics: tree0/tree1 coordinate norms, tree1 offset norm, coordinate vectors, tip positions, link counts, body count, and link count.

7. `pychrono_demos/ports/generic_ode2_test.py`
   - Cartesian oscillator compared with a three-coordinate generic ODE2 oscillator, Newmark beta/gamma integration, `M=1.6`, `k=4000`, `c=8`, constant x load, swept z load, and coil spring visuals.
   - Diagnostics: Cartesian displacement/velocity, generic displacement/velocity vector, swept z load, regression result, reference value, reference error, visual positions, constants, body count, and link count.

8. `pychrono_demos/ports/object_generic_ode2.py`
   - Two-node coupled spring system with `m=0.5`, `k=5000`, `c=50`, load `10` on node 1, static targets `u0=F/k` and `u1=2F/k`, visible anchor/nodes, two coil spring visuals, and load arrow.
   - Diagnostics: `u0/u1`, `v0/v1`, loaded node x position, static targets, static error, spring-force estimates, constants, body count, and link count.

9. `pychrono_demos/ports/object_generic_ode1.py`
   - Generic ODE1 forced oscillator replay for `q0'=q1`, `q1'=-100*q0+1`, with RK4 state integration, exact harmonic reference, visible coordinate mass, phase-space marker, constant-force arrow, and coil spring visual.
   - Diagnostics: `q0/q1`, exact `q0/q1`, state error, equilibrium `F/k`, RHS force, spring residual, energy proxy, omega, stiffness, body count, and link count.

10. `pychrono_demos/ports/object_generic_ode2_test.py`
    - Reduced Generic ODE2 rotor sweep with five visible shaft nodes, first-mode reference 57.63178639764625 Hz, effective Jeffcott-style x/y equations, gyroscopic coupling, swept unbalance force, four bearing coil visuals, force arrow, and whirl trace.
    - Diagnostics: mid-node displacement/velocity, orbit radius, sweep frequency, unbalance force vector and magnitude, mode reference, frequency error, regression scalar, effective mass/stiffness/damping, visible body count, Chrono body count, and link count.

11. `pychrono_demos/ports/lugre_friction_test.py`
    - LuGre friction comparison with an ODE1 bristle model beside a position-level stick/slip approximation, driven slider tracks, visible drive/mass spheres, coil spring visuals, spring arrows, and friction arrows.
    - Diagnostics: drive position, ODE state `(x,v,z)`, ODE friction, position-level state, position friction, displacement and friction errors, spring force, Stribeck limit, reference error, sigma constants, visible body count, Chrono body count, and link count.

12. `pychrono_demos/ports/manual_explicit_integrator.py`
    - Manual explicit cable/beam replay with 4 elements, 5 nodes, 15 DOFs, assembled mass/stiffness matrices, `-1000 N` tip load, explicit Euler update, mutable centerline, node markers, load arrow, and eigenfrequency regression.
    - Diagnostics: tip position, mode-6 eigenfrequency/reference/error, linear tip y, replay scale, regression/reference/error, element/node/DOF counts, tip load, `EA`, `EI`, `rhoA`, body count, and link count.

13. `pychrono_demos/ports/flexible_rotor_3d_test.py`
    - Two-half flexible rotor with two visible rotor halves, two bearing Cartesian bushings, four perimeter internal Cartesian spring-dampers, x torque on the left half, and explicit coil visuals for all bearing/internal springs.
    - Diagnostics: center gap, average/min/max internal marker gaps, left/right x angular speed, x-speed mismatch, bearing/internal stiffness and damping, applied torque, internal spring count, bearing coil count, body count, and link count.

14. `pychrono_demos/ports/laval_rotor_2d_test.py`
    - Planar Laval rotor with eccentric shaft marker, Cartesian bearing bushing, selectable forward/backward lateral force law, visible support/disc/spoke/shaft marker, and offset bearing coil visual.
    - Diagnostics: shaft point, orbit radius, z angular speed, force vector and magnitude, natural frequency, initial spin, stiffness, damping, eccentricity, body count, and link count.

15. `pychrono_demos/ports/n_mass_oscillator_eigenmodes.py`
    - Twelve-mass spring-chain eigenmode replay using an assembled stiffness matrix, `numpy.linalg.eigh` modal solve, normalized mode shapes, visible mass spheres, fixed anchor, and 12 coil spring visuals.
    - Diagnostics: selected mode, omega, first six eigenfrequencies, modal phase, first/last mass x positions, max mode value, modal norm, max displacement, spring-energy proxy, constants, mass/spring counts, visible body count, Chrono body count, and link count.

16. `pychrono_demos/ports/rigid_rotor_3d_fwbw.py`
    - Forward/backward whirl Laval rotor with torque-driven x spin, two Cartesian bearing bushings, two bearing coil visuals, rotating lateral force `Fy=sign*cos(phi_x)`, `Fz=sin(phi_x)`, and force arrow.
    - Diagnostics: mode, rotor position, radial offset, x angular speed, rotating force vector and magnitude, torque, natural frequency, stiffness, damping, bearing count, coil count, body count, and link count.

17. `pychrono_demos/ports/load_user_function_test.py`
    - Two spring-mass point systems comparing a rotating Python load and a symbolic cosine load, both with RK4 point-mass equations, anchor/mass spheres, coil spring visuals, and load arrows.
    - Diagnostics: both positions and velocities, both load vectors, norms, result/reference error, mass/rest length/stiffness/damping/load/omega constants, body count, and link count.

18. `pychrono_demos/ports/linear_fem_generic_ode2_test.py`
    - Linear FEM GenericODE2 C3D8-style block replay with a 4 m block, fixed left plane, right-plane load `[0,-2e4,0]`, 81 visible nodes, tip marker, and mutable centerline/edge deformation.
    - Diagnostics: deformation factor, tip/current/source vectors, current/source/reference norms, reference error, load y, length, node count, element hint, body count, and link count.

19. `pychrono_demos/ports/main_system_user_functions_test.py`
    - MainSystem user-function suite replay with `SpringDamper`, `BreakSpring`, `StopMass`, and `ReplicateSpringDamper` cases, four visible support/mass/callback rows, and four coil spring visuals.
    - Diagnostics: per-case positions, extensions, velocities/forces, visible coil count, broken flag, stopped mass position, result/reference error, `L`, mass, stiffness, damping, body count, and link count.

20. `pychrono_demos/ports/perf_spring_damper_user_function.py`
    - Duffing user-function spring-damper performance replay with nonlinear force `0.1*k*u + k*u^3 + d*v`, swept harmonic load, visible fixed marker, mass, guide, load arrow, and coil spring.
    - Diagnostics: displacement, velocity, load, linear/cubic/damping/internal/total force terms, acceleration, max displacement, reference/error, constants, solver label, visible coil count, body count, and link count.

Running totals:

- Finalized batches: 14 batches, 284 demos, 1988 records, 568 runnable code records
- Remaining in batch 014: 0 demos
