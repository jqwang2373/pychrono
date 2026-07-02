# Batch 015 Review

Status: finalized.

Batch 015 contains 20 manually reviewed PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed
- Code validation: passed for both partial and final-quality artifacts; final-quality has 140/140 records OK and 40/40 code records compiled and ran with `--no-vis --duration 0.2`

Current batch files:

- `batch_015_accepted_partial.jsonl`
- `batch_015_final_quality.jsonl`
- `batch_015_partial_quality_summary.json`
- `batch_015_final_quality_summary.json`
- `check_batch_015_partial_quality.py`
- `finalize_batch_015_quality.py`
- `write_batch015_initial_records.py`
- `write_batch015_more_records_02.py`
- `write_batch015_more_records_03.py`
- `write_batch015_more_records_04.py`
- `write_batch015_more_records_05.py`
- `validation_batch_015_partial/validation_report.jsonl`
- `validation_batch_015_final_quality/validation_report.jsonl`
- `delete_items_chain_curated.py`
- `explicit_spring_damper_perf_curated.py`
- `rigid_pendulum_perf_curated.py`
- `pickle_copy_mbs_curated.py`
- `rigid_chain_perf_replay_curated.py`
- `ffrf_reduced_rotor_perf_curated.py`
- `rolling_cylinder_smc_contact_curated.py`
- `dense_particle_contact_curated.py`
- `falling_top_quad_contact_curated.py`
- `post_newton_contact_switch_curated.py`
- `long_curve_contact_chain_curated.py`
- `sphere_triangle_solver_compare_curated.py`
- `timestepper_pendulum_compare_curated.py`
- `ancf_cable_circle_contact_replay_curated.py`
- `ancf_friction_roll_contact_curated.py`
- `ancf_general_contact_belt_curated.py`
- `dense_ancf_circle_contact_curated.py`
- `finite_segment_beam_curated.py`
- `genetic_optimization_spring_mass_curated.py`
- `rigid_body_imu_curated.py`
- `delete_items_chain_records.jsonl`
- `explicit_spring_damper_perf_records.jsonl`
- `rigid_pendulum_perf_records.jsonl`
- `pickle_copy_mbs_records.jsonl`
- `rigid_chain_perf_replay_records.jsonl`
- `ffrf_reduced_rotor_perf_records.jsonl`
- `rolling_cylinder_smc_contact_records.jsonl`
- `dense_particle_contact_records.jsonl`
- `falling_top_quad_contact_records.jsonl`
- `post_newton_contact_switch_records.jsonl`
- `long_curve_contact_chain_records.jsonl`
- `sphere_triangle_solver_compare_records.jsonl`
- `timestepper_pendulum_compare_records.jsonl`
- `ancf_cable_circle_contact_replay_records.jsonl`
- `ancf_friction_roll_contact_records.jsonl`
- `ancf_general_contact_belt_records.jsonl`
- `dense_ancf_circle_contact_records.jsonl`
- `finite_segment_beam_records.jsonl`
- `genetic_optimization_spring_mass_records.jsonl`
- `rigid_body_imu_records.jsonl`

Accepted demos:

1. `pychrono_demos/ports/delete_items_test.py`
   - Delete-items distance-chain replay with three visible mass spheres, fixed anchor frame, three restored `ChLinkDistance` constraints, mutable constraint guide segments, and a deletion cross marker.
   - Diagnostics: mass positions, distance lengths, residuals, maximum residual, result/reference error, mass count, deleted object count, restored-distance flag, mass/length/gravity constants, body count, and link count.

2. `pychrono_demos/ports/perf_spring_damper_explicit.py`
   - Explicit-Euler linear spring-damper benchmark with `L=0.5`, `m=1.6`, `k=4000`, `d=8`, constant load 80, initial displacement `-0.08`, initial velocity `1`, visible fixed marker, mass sphere, guide, load arrow, and coil spring.
   - Diagnostics: x, displacement, velocity, load, spring force, total force, acceleration, max displacement, max force, reference/error, constants, solver label, visible coil count, body count, and link count.

3. `pychrono_demos/ports/perf_rigid_pendulum.py`
   - Rigid pendulum performance replay with a 12 kg rectangular body, real `ChLinkLockRevolute` at the left endpoint, gravity `(0,-9.81,0)`, visible pivot marker, floor reference, and gravity arrow.
   - Diagnostics: body position, tip position, angle, angular speed, pivot error, max pivot error, pivot inertia, energy delta, result/reference error, geometry/mass/gravity constants, body count, and link count.

4. `pychrono_demos/ports/pickle_copy_mbs.py`
   - Pickle/HDF5 MBS copy replay with a visible rail, prismatic base, revolute arm, hinge and tip markers, represented `ChLinkLockPrismatic`/`ChLinkLockRevolute` joints, and a save-load flow arrow.
   - Diagnostics: base, hinge, tip, arm angle, arm length, slider travel, guide error, result/reference error, pickle/HDF5 file labels, length constant, body count, and link count.

5. `pychrono_demos/ports/perf_3d_rigid_bodies.py`
   - Sampled 400-body rigid-chain performance replay with 80 mutable visible link segments, sampled revolute joint markers, and deterministic curved-chain motion.
   - Diagnostics: tip, span, average/min/max segment length, bend proxy, result/reference error, source body count, sampled body count, thread count, link length, diameter, body count, and link count.

6. `pychrono_demos/ports/perf_object_ffrf_reduced_order.py`
   - FFRF reduced-order rotor performance replay with 8-mode label, 50 Hz spinning unbalance disc, twisted shaft centerline, 36 modal node markers, support anchors, and two visible `ChLinkTSDA` coil springs.
   - Diagnostics: twist, disc position, average/max node radius, regression/reference error, mode count, spin frequency, support stiffness/damping, visible coil count, node count, body count, and link count.

7. `pychrono_demos/ports/general_contact_cylinder.py`
   - SMC rolling cylinder contact demo with Bullet collision, explicit SMC material constants, contact-enabled ground patch, blue cylinder, spoke visuals, and rolling/slip diagnostics.
   - Diagnostics: position, velocity, angular velocity, speed, rolling speed, slip, max slip, qnorm, current/max contacts, radius, width, friction, `kn`, `gn`, body count, and link count.

8. `pychrono_demos/ports/particles_3d_dense.py`
   - Dense 3D NSC particle contact pack with seeded layered sphere layout, five contact-enabled container walls, validation default of 240 particles, and source-size label 768.
   - Diagnostics: particle count, average/min/max height, x/z spread, average/max speed, current/max contacts, radius, mass, initial y velocity, source particle count, wall count, body count, and link count.

9. `pychrono_demos/ports/create_sphere_quad_contact2.py`
   - Falling top quad contact scene with five visible rolling SMC spheres between a fixed lower plate and a translucent upper quad plate, with sphere stripes and plate edge markers.
   - Diagnostics: sphere height/speed statistics, top plate z/velocity/angular velocity, plate-sphere gap, min gap, contact counts, material constants, body count, and link count.

10. `pychrono_demos/ports/post_newton_step_contact_test.py`
    - Post-step SMC contact switch with a small sphere starting just above a fixed floor, a zero-penetration marker, and a mutable height/penetration gauge.
    - Diagnostics: y, vy, speed, penetration/max penetration, estimated normal force/max force, contacts/max contacts, height error, initial state, material constants, body count, and link count.

11. `pychrono_demos/ports/contact_curve_with_long_curve.py`
    - Long contact-curve ball chain with a closed guide, offset rails, five driven visible balls, contact markers, normal segments, and four real `ChLinkTSDA` coil spring-dampers.
    - Diagnostics: lead ball pose, average speed, spring length range, max spacing error, path length, ball/coil count, rail width, contact/spring constants, body count, and link count.

12. `pychrono_demos/ports/sphere_triangle_test2.py`
    - Dual sphere-triangle SMC comparison with two side-by-side seven-sphere piles, two-triangle floor overlays, included-edge markers, group markers, and sphere rotation stripes.
    - Diagnostics: left/right average and minimum heights, height delta, speed/spin sums, position norm, min average height, contacts/max contacts, sphere/group counts, material constants, body count, and link count.

13. `pychrono_demos/ports/compare_full_modified_newton.py`
    - Implicit timestepper pendulum comparison with two independent NSC solves, a revolute rectangular pendulum, gravity-equivalent body load, visible pivot/tip markers, and linearized-vs-full implicit angle comparison.
    - Diagnostics: modified/full angles, angle difference, tip delta, tip coordinates, angular velocities, pivot errors, mass/length/gravity/step constants, body/link counts, joint count, and load count.

14. `pychrono_demos/ports/ancf_contact_circle.py`
    - ANCF-style cable-circle contact replay with an eight-element sagged cable centerline, nine visible nodes, clamped root, two circular obstacle outlines, active contact markers, and gap-normal segments.
    - Diagnostics: element/node/contact segment counts, large and small circle gaps, minimum absolute gap, tip coordinates, EA, EI, tip-load estimate, contact stiffness/damping, circle count, visual body count, and link count.

15. `pychrono_demos/ports/ancf_contact_friction_test.py`
    - Frictional cable-roll contact replay with visible deformed cable, rigid roll, contact sample markers, torque/friction cues, and two native `ChLinkTSDA` support springs rendered as coil springs.
    - Diagnostics: element/node/segment counts, visible contact sample count, tip/reference error, EA/EI/rhoA, contact/friction constants, roll mass/radius/inertia, support stiffness/damping, visible coil count, body count, and link count.

16. `pychrono_demos/ports/ancf_general_contact_circle.py`
    - General-contact belt replay with a closed belt around two wheels, 40 moving belt patches, 32 visible node markers, wheel-belt contact samples, and torque/friction/damping cue visuals.
    - Diagnostics: time, element/node/section counts, contact segment/sample counts, patch count, path length, source reference scalar, drive angle, torque/damping/material/contact constants, search cells, body count, and link count.

17. `pychrono_demos/ports/ancf_contact_circle_2.py`
    - Dense ANCF cable-circle contact replay with 32 elements, 33 visible node markers, 512 represented contact segments, two circular obstacle outlines, representative contact sample markers, gap-normal segments, and distributed nodal load cues.
    - Diagnostics: element/node/contact connector counts, segments per element, total contact segments, visible contact sample count, large and small obstacle gaps, min absolute gap, tip coordinates, polyline length, scaled EA, EI, rhoA, tip load, full node load, contact stiffness/damping, body count, and link count.

18. `pychrono_demos/ports/finite_segment_method.py`
    - Finite-segment flexible beam replay with 64 visible segment boxes, 65 joint markers, undeformed/deformed centerlines, tip trace, gravity cue, and 63 coil-shaped rotational spring visuals at interior joints.
    - Diagnostics: time, segment count, beam length, segment length, polyline length, average/min/max segment length, tip y, tip speed proxy, rhoA, mass, EI, rotational spring stiffness, gravity, visible rotational spring count, joint marker count, body count, and link count.

19. `pychrono_demos/ports/genetic_optimization_test.py`
    - Deterministic spring-mass-damper parameter-search replay with analytic reference oscillator, two generations of ten candidates, visible prismatic slider mass, native `ChLinkTSDA` coil spring, constant force arrow, candidate cloud, and best-per-generation markers.
    - Diagnostics: generation/population/evaluation counts, best mass/stiffness/force/error, expected optimum and parameter variation scalars, analytic variation, test-result analogue, reference constants, damping, initial displacement/velocity, candidate and best marker counts, visible coil count, body count, and link count.

20. `pychrono_demos/ports/rigid_body_imu_test.py`
    - Free rigid-body IMU-style replay with a translucent 2 kg cube, explicit inertia labels, local body axes, local sensor point marker, scheduled local torque loads, optional global force cue, torque arrow, and sensor trace.
    - Diagnostics: time, local angular velocity, omega norm/max, rotation vector, global sensor point, local acceleration and norm/max, current local torque, current global force, mass, inertia, sensor radius, trace point count, body count, link count, and load count.

Running totals:

- Finalized batches only: 15 batches, 304 demos, 2128 records, 608 runnable code records

Remaining work:

- Batch 015 is complete. Next continuation should start batch 016.
