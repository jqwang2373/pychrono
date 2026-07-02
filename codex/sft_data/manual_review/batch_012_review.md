# Batch 012 Review

Status: finalized.

Batch 012 contains 20 manually reviewed PyChrono demos:

- Records: 140
- Runnable code records: 40
- Per-demo mix: 7 records each, with 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, and 1 repair/verification record
- Quality screen: passed
- Code validation: passed, 140/140 records OK, 40/40 code records compiled and ran with `--no-vis --duration 0.2`

Final batch files:

- `batch_012_accepted_partial.jsonl`
- `batch_012_partial_quality_summary.json`
- `batch_012_final_quality.jsonl`
- `batch_012_final_quality_summary.json`
- `check_batch_012_partial_quality.py`
- `finalize_batch_012_quality.py`
- `write_batch012_initial_records.py`
- `write_batch012_more_records_02.py`
- `write_batch012_more_records_03.py`
- `write_batch012_more_records_04.py`
- `write_batch012_more_records_05.py`
- `validation_batch_012_partial/validation_report.jsonl`
- `validation_batch_012_final_quality/validation_report.jsonl`
- `limited_revolute_pendulum_curated.py`
- `prismatic_force_pair_curated.py`
- `tilted_rsda_pendulum_curated.py`
- `gear_pulley_constraint_train_curated.py`
- `dual_tsda_spring_pair_curated.py`
- `rolling_spinning_friction_rows_curated.py`
- `imposed_motion_gallery_curated.py`
- `bushing_hanging_weight_curated.py`
- `planar_spring_slider_curated.py`
- `auxref_pendulum_pair_curated.py`
- `earthquake_shaker_stack_curated.py`
- `trimesh_auxref_collision_curated.py`
- `momentum_transfer_row_curated.py`
- `seismic_isolation_pair_curated.py`
- `tuned_mass_damper_curated.py`
- `double_pendulum_chain_curated.py`
- `sensor_gps_imu_hmmwv_curated.py`
- `n_mass_eigenmode_chain_curated.py`
- `marker_two_link_chain_curated.py`
- `four_link_pendulum_chain_curated.py`
- `limited_revolute_pendulum_records.jsonl`
- `prismatic_force_pair_records.jsonl`
- `tilted_rsda_pendulum_records.jsonl`
- `gear_pulley_constraint_train_records.jsonl`
- `dual_tsda_spring_pair_records.jsonl`
- `rolling_spinning_friction_rows_records.jsonl`
- `imposed_motion_gallery_records.jsonl`
- `bushing_hanging_weight_records.jsonl`
- `planar_spring_slider_records.jsonl`
- `auxref_pendulum_pair_records.jsonl`
- `earthquake_shaker_stack_records.jsonl`
- `trimesh_auxref_collision_records.jsonl`
- `momentum_transfer_row_records.jsonl`
- `seismic_isolation_pair_records.jsonl`
- `tuned_mass_damper_records.jsonl`
- `double_pendulum_chain_records.jsonl`
- `sensor_gps_imu_hmmwv_records.jsonl`
- `n_mass_eigenmode_chain_records.jsonl`
- `marker_two_link_chain_records.jsonl`
- `four_link_pendulum_chain_records.jsonl`

Accepted demos:

1. `mbs/misc/rev_limits.py`
   - Revolute pendulum with active `ChLinkLockRevolute.LimitRz()` angular stops, visible limit rays, joint marker, and pendulum cylinder/tip marker.
   - Diagnostics: current angle, limit interval, seen angle range, instantaneous violation, maximum violation, COM position, speed, max speed, mass, length, body count, and link count.

2. `mbs/misc/prismatic_force.py`
   - Pair of prismatic sliders comparing a `ChLinkLockPrismatic.ForceZ()` actuator against a direct `ChForce.SetF_x()` body force using the same sine force.
   - Diagnostics: sine force, both slider positions/velocities, analytic expected x/v, errors, pair gap, max gap, max speed, amplitude, frequency, body count, and link count.

3. `mbs/misc/rot_spring.py`
   - Tilted-axis rotational spring-damper pendulum with a `ChLinkLockRevolute`, visible `ChLinkRSDA` rotary spring, and explicit torsional law `I*theta_ddot=-k*(theta-rest)-c*theta_dot`.
   - Diagnostics: body pose, linear velocity, parent/local angular velocity, angle, angle rate, torque, maximum absolute torque, maximum absolute angle, max speed, stiffness, damping, rest angle, inertia, body count, and link count.

4. `mbs/misc/gears.py`
   - Constraint-based gear and pulley train with a constant-speed gear A, epicyclic A-B-C gearing, side bevel gear, synchronous pulley belt, and mutable belt-span visuals.
   - Diagnostics: angular speeds, target ratios, carrier angle/speed, max carrier speed, belt span lengths, max belt speed, motor speed, body count, and link count.

5. `mbs/misc/spring.py`
   - Side-by-side translational spring-damper pair using two `ChLinkTSDA` connectors rendered as visible coil springs between fixed anchor markers and dynamic box bodies.
   - Diagnostics: rest length, stiffness, damping, spring lengths/rates/forces, expected linear force, max length error, max force, body symmetry gap, body count, and link count.

6. `mbs/misc/friction.py`
   - NSC contact friction comparison with ten rolling spheres using increasing rolling friction and ten in-place spinning spheres using increasing spinning friction inside a floor-and-wall bin.
   - Diagnostics: sample rolling positions/speeds, rolling friction endpoint values, sample spin rates, spinning friction endpoint values, current/max contacts, max rolling speed, max spin rate, sphere count, radius, body count, and link count.

7. `mbs/misc/imposed_motion.py`
   - Imposed-motion function gallery with four visible bodies driven by `ChLinkMotionImposed`: XYZ sine plus axis rotation, closed B-spline position, streamed setpoint position, and ABC Cardan rotation.
   - Diagnostics: imposed link count, max radius, max speed, setpoint law, each body position and speed, body count, and link count.

8. `mbs/misc/link_bushing.py`
   - Bushing-supported cylinder with a fixed cube support, 6D diagonal `ChLinkBushing` stiffness/damping matrices, and a 50 kg hanging weight attached through a visible mutable `ChLinkDistance` line.
   - Diagnostics: cylinder pose, weight pose, current/rest distance, max distance error, max cylinder displacement, max weight speed, translational/rotational stiffness and damping, weight mass, body count, and link count.

9. `mbs/misc/planar.py`
   - Planar-constrained visible box using `ChLinkLockPlanar`, pulled from a fixed out-of-plane anchor by a `ChLinkTSDA` rendered as a coil spring.
   - Diagnostics: body position/velocity, planar z error, maximum absolute z error, TSDA length/rate/force, max spring force, max speed, stiffness, damping, rest length, body count, and link count.

10. `mbs/misc/aux_ref.py`
    - Side-by-side pendulum comparison between a centroidal `ChBody` and a `ChBodyAuxRef` whose reference frame is at the pivot with COM offset `(1,0,0)`.
    - Diagnostics: ordinary body COM, AuxRef COM, AuxRef reference frame, speeds, angles, angle gap, max angle gap, max length error, max reference-frame speed, body count, and link count.

11. `mbs/misc/earthquake.py`
    - NSC contact brick stack on an imposed-motion shaker table driven by `ChLinkLockLock` sine motion in Y and Z.
    - Diagnostics: table pose, target sine y/z, top brick position, average stack height/speed, min stack y, max absolute z, current/max contacts, brick count, amplitudes, frequency, body count, and link count.

12. `mbs/misc/collision_trimesh.py`
    - Triangle-mesh contact comparison between automatic `ChBodyEasyMesh` construction and a manual `ChBodyAuxRef` with `ChTriangleMeshConnected` visual and collision shapes.
    - Diagnostics: automatic mesh pose/mass, AuxRef COM/reference frames, AuxRef mass, min y, max speed, current/max contacts, mesh file, collision envelope/margin, body count, and link count.

13. `codex/meaningful_demos/momentum_transfer.py`
    - Nearly elastic NSC sphere row with one incoming ball transferring momentum through six target spheres, plus a visual alignment rail.
    - Diagnostics: all sphere velocities and x positions, total x momentum, momentum error, kinetic energy, energy ratio, last-sphere speed, max last-sphere speed, min gap, current/max contacts, sphere count, incoming position, radius, restitution, body count, and link count.

14. `codex/meaningful_demos/seismic_isolation.py`
    - Stiff-versus-isolated structural response comparison using two sinusoidally moved bases and two visible `ChLinkTSDA` coil isolators with different stiffness/damping.
    - Diagnostics: base displacement/velocity, stiff and isolated structure x positions, drifts relative to base, peak drifts, current/max spring forces, input amplitude/frequency, k/c constants, body count, and link count.

15. `codex/meaningful_demos/tuned_mass_damper.py`
    - Plain tower versus tower with a separate yellow absorber body connected by a tuned `ChLinkTSDA`; all support and absorber springs render as coils.
    - Diagnostics: tower x positions, absorber x, relative absorber motion, peak tower displacement, max absorber relative motion, support forces, absorber force/max force, masses, stiffness/damping constants, body count, and link count.

16. `mbs/double_pendulum/double-pendulum.py`
    - Two-link gravity double pendulum with visible red/blue cylindrical links and two `ChLinkLockRevolute` joints, including the second hinge as a body-to-body joint.
    - Diagnostics: both COM positions, moving second pivot estimate, link angles, link lengths, max length error, max angle gap, body speeds, max speed, mass, inertia, body count, and link count.

17. `sensor/models/gps_imu.py`
    - HMMWV sensor scene with an SCM terrain patch, driver inputs, GPS reference, and accelerometer/GPS sensor streams that run without OptiX-dependent camera or lidar assets.
    - Diagnostics: vehicle mass, pose, speed, max speed, accelerometer frame count, GPS frame count, last acceleration, last GPS fix, max acceleration norm, GPS reference, driver inputs, terrain size, body count, and contact count.

18. `standalone_pychrono_ports/n_mass_oscillator_eigenmodes.py`
    - Twelve-mass oscillator eigenmode chain represented with fixed helper bodies and `ChLinkTSDA` connectors, using modal initial displacements from the analytic sine eigenvector.
    - Diagnostics: selected mode, modal frequency list, modal shape sample, first mass positions, phase, max modal displacement, max spring extension, mass/stiffness/damping/rest constants, mass count, body count, and link count.

19. `standalone_pychrono_ports/rigid_body_marker_two_link.py`
    - Two rigid links connected through marker-style revolute constraints, with visible link boxes, hinge markers, and a moving tip marker.
    - Diagnostics: both link positions, tip and elbow positions, two joint gaps, max joint gap, body speeds, max speed, link length, width, density, body count, and link count.

20. `standalone_pychrono_ports/four_link_pendulum_chain.py`
    - Four-link gravity pendulum chain with visible rigid bars, revolute joints, hinge markers, and a tip marker.
    - Diagnostics: tip position, four joint angles, joint gaps, body speeds, max joint gap, max tip speed, max tip drop, link count, mass, inertia, body count, and link count.

Running totals:

- Finalized batches only: 12 batches, 244 demos, 1708 records, 488 runnable code records

Remaining work:

- Batch 012 is complete.
- Continue with batch 013 from unused PyChrono demos.
