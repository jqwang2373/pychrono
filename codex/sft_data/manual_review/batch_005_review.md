# Batch 005 Review

Status: finalized.

Current scope: 20 manually reviewed demos, 140 records, 40 runnable code records.

Validation:
- Quality screen: passed, no duplicate user prompts, assistant answers, think blocks, or code blocks.
- Provenance leak check: 0 hits.
- Partial validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Final-quality validator: 140/140 records ok, 40/40 code blocks compile, 40/40 no-vis runs pass at duration 0.2 s.
- Partial validator report: `codex/sft_data/manual_review/validation_batch_005_partial/validation_report.jsonl`.
- Final validator report: `codex/sft_data/manual_review/validation_batch_005_final_quality/validation_report.jsonl`.

Accepted demos:
1. `pychrono_demos/fea/misc/beams_constr.py`
   - Mechanism: cubic IGA horizontal beam tied to vertical/crank Euler beams and a rigid crank body through three `ChLinkMateGeneric` constraints.
   - Code note: Python references to FEA builders, sections, and node vectors are retained to avoid dangling SWIG wrappers.
   - Diagnostics: motor angle, command angle, tip/top gap, bottom/crank gap, max tip deflection, max constraint norm, node and element counts.
2. `pychrono_demos/fea/misc/beamsIGA.py`
   - Mechanism: hollow IGA Cosserat shaft with an offset midpoint flywheel, far-end bearing, and `ChLinkMotorRotationSpeed` spin-up law.
   - Diagnostics: motor speed, command speed, midpoint displacement, flywheel attachment gap, bearing violation, shaft length, node and element counts.
3. `pychrono_demos/fea/misc/loads_dynamic.py`
   - Mechanism: clamped Euler beam plus a separate `ChNodeFEAxyz` acted on by a stiff `ChLoadCustom` spring-damper force law.
   - Code note: no-vis path suppresses native SWIG callback noise after diagnostics so validator output stays clean.
   - Diagnostics: custom force vector, force norm, max force norm, load-node position/velocity, max node speed, beam tip, node and element counts.
4. `pychrono_demos/fea/misc/contacts.py`
   - Mechanism: SMC Bullet contact with rigid falling bodies, TetGen boundary-face `ChContactSurfaceMesh`, and ANCF cable `ChContactSurfaceNodeCloud`.
   - Diagnostics: current/max contacts, cube/sphere positions and minimum heights, TetGen node/element counts, cable node/element counts, sweep and node-cloud radius.
5. `pychrono_demos/fea/misc/demo_FEA_cables.py`
   - Mechanism: Model3 multi-chain ANCF cable system with six chains, asymmetric cable element counts, intermediate/end boxes, and `ChLinkNodeFrame` plus `ChLinkNodeSlopeFrame` attachments.
   - Diagnostics: chain count, node/element counts, left/right element totals, last end-body pose, root gap, and maximum node-body attachment gap.
6. `pychrono_demos/robotics/robosimian/robosimian_rigid.py`
   - Mechanism: RoboSimian initialized with a walking `RS_Driver`, phase callback, compressed phase offsets, rigid SMC terrain created from wheel height, and `robot.DoStepDynamics`.
   - Diagnostics: mode, body/contact counts, chassis pose/speed, max chassis speed, front-right wheel pose, wheel height range, and terrain height.
7. `pychrono_demos/vehicle/terrains/scm.py`
   - Mechanism: HMMWV_Full on `SCMTerrain` with Bekker/Mohr/Janosi soil parameters, sinkage plotting, deterministic inputs, and guarded moving-patch capability.
   - Diagnostics: mass, pose, speed, max speed, min chassis z, driver inputs, SCM grid, soil constants, plot mode, and moving-patch availability.
8. `pychrono_demos/vehicle/models/Kraz.py`
   - Mechanism: Kraz vehicle model on NSC rigid terrain with subsystem mesh visualization and deterministic driver inputs replacing the interactive driver for validation.
   - Diagnostics: Kraz mass, tractor pose, speed, max speed, body/contact counts, driver inputs, and terrain material constants.
9. `pychrono_demos/vehicle/models/Sedan.py`
   - Mechanism: BMW_E90 sedan vehicle model with TMeasy tires, NSC rigid terrain, mesh subsystem visualization, and deterministic driver inputs for no-vis.
   - Diagnostics: model label, mass, pose, speed, max speed, body/contact counts, tire type, driver inputs, and terrain constants.
10. `pychrono_demos/vehicle/models/HMMWV.py`
   - Mechanism: standalone HMMWV_Full model wrapper with TMeasy tires and primitive visualization on all major subsystems.
   - Diagnostics: model label, mass, pose, speed, max speed, body/contact counts, tire type, primitive visualization mode, and terrain constants.
11. `pychrono_demos/vehicle/models/M113.py`
   - Mechanism: M113 tracked vehicle with SMC contact, single-pin shoes, BDS driveline, shafts engine/transmission, simple brakes, and tracked-vehicle visualization.
   - Diagnostics: mass, pose, speed, max speed, body/contact counts, track shoe type, driveline, powertrain, brake type, and driver inputs.
12. `pychrono_demos/vehicle/models/MAN10t.py`
   - Mechanism: MAN_10t heavy wheeled vehicle model with TMeasy tires, NSC rigid terrain, mesh subsystem visualization, and deterministic driver inputs.
   - Diagnostics: model label, mass, pose, speed, max speed, body/contact counts, tire type, driver inputs, and terrain constants.
13. `pychrono_demos/vehicle/models/ART.py`
   - Mechanism: ARTcar vehicle model with source-specific electric motor voltage ratio, stall torque, and tire rolling resistance set before initialization.
   - Diagnostics: model label, mass, pose, speed, max speed, motor voltage ratio, stall torque, rolling resistance, body/contact counts, tire type, driver inputs, and terrain constants.
14. `pychrono_demos/vehicle/models/Citybus.py`
   - Mechanism: CityBus vehicle model with mixed subsystem visualization: mesh chassis/wheels/tires and primitive suspension/steering on NSC rigid terrain.
   - Diagnostics: model label, mass, pose, speed, max speed, visualization tuple, body/contact counts, tire type, driver inputs, and terrain constants.
15. `pychrono_demos/vehicle/models/FEDA.py`
   - Mechanism: FEDA vehicle model with TMeasy tires, mesh visualization, and native FSD/ride-height initialization behavior; no-vis records suppress verbose native logs after preserving the signal.
   - Diagnostics: model label, mass, pose, speed, max speed, native_init_logs=suppressed, body/contact counts, tire type, driver inputs, and terrain constants.
16. `pychrono_demos/vehicle/models/Gator.py`
   - Mechanism: compact Gator utility vehicle model with TMeasy tires, mesh subsystem visualization, deterministic controls, and NSC rigid terrain.
   - Diagnostics: model label, mass, pose, speed, max speed, body/contact counts, tire type, driver inputs, and terrain constants.
17. `pychrono_demos/vehicle/models/UAZBUS.py`
   - Mechanism: UAZBUS vehicle model with TMeasy tires, mesh subsystem visualization, deterministic controls, and NSC rigid terrain.
   - Code note: an unavailable texture helper from the interactive source was removed for validation; the terrain patch keeps visual color and physical material.
   - Diagnostics: model label, mass, pose, speed, max speed, driver inputs, body/contact counts, tire type, and terrain constants.
18. `pychrono_demos/ports/mini_linear_spring_damper.py`
   - Mechanism: 1 kg prismatic x-slider loaded by a constant 1 N force and resisted by a `ChLinkTSDA` with k=2000 N/m, c=20 Ns/m, and coil visualization.
   - Diagnostics: displacement, velocity, spring length, spring force, `static_x=F/k`, body count, and link count.
19. `pychrono_demos/ports/rolling_disc.py`
   - Mechanism: thin `ChBodyEasyCylinder` wheel rolling on a high-friction NSC contact plane, with initial `v_y=-R*omega_x` rolling kinematics.
   - Diagnostics: position, velocity, angular velocity, `rolling_speed=-R*omega_x`, slip error, contact count, radius, and width.
20. `pychrono_demos/ports/four_bar_mechanism_3d.py`
   - Mechanism: closed 3D four-bar linkage with three moving box links, one fixed ground side, four `ChLinkLockRevolute` pins, and visible pin markers.
   - Diagnostics: top-link position, link/joint counts, maximum pin closure gap, selected joint gaps, and body count.

Current batch005 files:
- `batch_005_accepted_partial.jsonl`
- `batch_005_final_quality.jsonl`
- `batch_005_partial_quality_summary.json`
- `batch_005_final_quality_summary.json`
- `check_batch_005_partial_quality.py`
- `finalize_batch_005_quality.py`
- `validation_batch_005_partial/validation_report.jsonl`
- `validation_batch_005_final_quality/validation_report.jsonl`
- `fea_beams_constr_iga_euler_curated.py`
- `fea_iga_jeffcott_rotor_curated.py`
- `fea_dynamic_custom_load_curated.py`
- `fea_contact_surfaces_curated.py`
- `fea_cable_multichain_model3_curated.py`
- `robot_robosimian_rigid_curated.py`
- `vehicle_hmmwv_scm_patch_curated.py`
- `vehicle_kraz_demo_curated.py`
- `vehicle_sedan_bmw_e90_curated.py`
- `vehicle_model_hmmwv_full_curated.py`
- `vehicle_m113_model_curated.py`
- `vehicle_man10t_model_curated.py`
- `vehicle_artcar_model_curated.py`
- `vehicle_citybus_model_curated.py`
- `vehicle_feda_model_curated.py`
- `vehicle_gator_model_curated.py`
- `vehicle_uazbus_model_curated.py`
- `prismatic_linear_spring_damper_curated.py`
- `rolling_disc_contact_curated.py`
- `four_bar_linkage_3d_curated.py`
- per-demo records JSONL for the twenty accepted demos.

Running total after finalizing batch005:
- Finalized batches: 104 demos, 728 records, 208 runnable code records.

Next work:
- Start batch006 with the same 20-30 demo target.
- Keep the same gate: manual source read, mechanism-specific records, quality screen, extract/compile/no-vis validator.
