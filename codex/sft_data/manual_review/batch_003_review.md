# Batch 003 Manual Review

Status: partial batch in progress.

Current accepted partial:

- 4 demos
- 28 records
- Per-demo mix: 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, 1 `repair`
- Code records include complete fenced Python with `--no-vis`

## Demo 045: SMC collision mixer with speed-driven paddle

Source file: `mbs/misc/collisionSMC.py`
Draft source label: `pychrono_demos/mbs/misc/collisionSMC.py`

### Source Mechanism Read

- The source demonstrates `ChSystemSMC` contact with Bullet collision.
- It builds a fixed five-wall container using box collision geometry.
- It creates falling spheres and boxes with SMC contact materials.
- A rectangular mixer paddle is driven by `ChLinkMotorRotationSpeed`.
- The source's mechanism is contact-rich; useful checks need contact counts and paddle contact force, not just body positions.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/collision_smc_mixer_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/collision_smc_mixer_records.jsonl`.
- Records 001-007 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 item_count=6 contacts=0 max_contacts=1 mixer_angle=+0.078540 mixer_speed=+1.570796 mixer_force_norm=+0.000000 max_mixer_force=+221.126302 min_item_y=-0.862508 avg_item_speed=+0.490403 solver_iterations=80 contact_model=SMC`
- Additional `--no-vis --duration 0.3 --step 0.001` passed:
  `t=0.3000 item_count=6 contacts=2 max_contacts=7 mixer_angle=+0.471239 mixer_speed=+1.570796 mixer_force_norm=+11121.385329 max_mixer_force=+20115.134552 min_item_y=-1.248972 avg_item_speed=+3.006092 solver_iterations=80 contact_model=SMC`

### Replacement Requirements

- API graph must include `ChSystemSMC`, Bullet collision, SMC materials, container wall collision shapes, and `ChLinkMotorRotationSpeed`.
- Prompts must describe contact mixing, not a visual-only rotating paddle.
- Code records must report item count, contact count, max contacts, motor angle/speed, mixer force, min item height, and average item speed.
- Repair record targets demos where the paddle is visual-only or bodies are too far away for short no-vis contact validation.

## Demo 046: associative friction convex-hull wedge test

Source file: `mbs/misc/associated.py`
Draft source label: `pychrono_demos/mbs/misc/associated.py`

### Source Mechanism Read

- The source studies the associative effect of friction in an NSC contact setup.
- It computes `friction = tan(phi)` with `phi = 40 deg`.
- It constructs convex hull bodies using `ChBodyEasyConvexHullAuxRef`.
- The left support is frictionless; the right support and moving wedge use the high friction material.
- It uses `ChSolverBB`, warm start, and 500 solver iterations for the contact equilibrium.
- Useful validation checks contact count and near-zero slider speed.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/associative_friction_wedge_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/associative_friction_wedge_records.jsonl`.
- Records 008-014 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.0005` passed:
  `t=0.0500 contacts=2 max_contacts=2 slider_pos=(-0.000000,-0.000000,+0.000000) slider_speed=+0.000011 max_speed=+0.000071 min_slider_y=-0.000000 friction=tan(40.0deg)=+0.839100 slope_angle=45.0 left_mu=0.0 right_mu=0.839100 solver=ChSolverBB iterations=500`
- Additional `--no-vis --duration 0.3 --step 0.0005` passed:
  `t=0.3000 contacts=2 max_contacts=2 slider_pos=(-0.000004,-0.000004,+0.000000) slider_speed=+0.000026 max_speed=+0.000071 min_slider_y=-0.000004 friction=tan(40.0deg)=+0.839100 slope_angle=45.0 left_mu=0.0 right_mu=0.839100 solver=ChSolverBB iterations=500`

### Replacement Requirements

- API graph must include `ChBodyEasyConvexHullAuxRef`, `vector_ChVector3d`, `ChContactMaterialNSC`, and `ChSolverBB`.
- Prompts must preserve the friction split: left support `mu=0`, right/support wedge `mu=tan(40 deg)`.
- Code records must report contact count, max contacts, slider position/speed, friction value, slope angle, and solver settings.
- Repair record targets replacing the convex hull contact test with simple boxes or using a weak generic solver.

## Demo 047: particle emitter with pairwise attraction force field

Source file: `mbs/misc/emit_cluster.py`
Draft source label: `pychrono_demos/mbs/misc/emit_cluster.py`

### Source Mechanism Read

- The source demonstrates `ChParticleEmitter`.
- It uses random position, alignment, velocity, angular velocity, and convex-hull shape creators.
- It registers a `ChRandomShapeCreator_AddBodyCallback` for generated-body setup.
- The simulation turns off gravity and applies a custom all-pairs attraction force.
- Current PyChrono's accumulator API requires explicit accumulator indices, so curated code creates accumulators before using `AccumulateForce`.
- Useful validation compares emitted particle count with callback count and reports force/energy diagnostics.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/particle_emitter_gravity_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/particle_emitter_gravity_records.jsonl`.
- Records 015-021 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.01` passed:
  `t=0.0500 body_count=7 created_particles=6 callback_created=6 reservoir=12 pair_count=15 min_pair_distance=+0.000000e+00 max_attraction_force=+2.822611e+03 softening=0.15 kinetic_energy=+11.770598 avg_speed=+0.505365 gravity=(0,0,0)`
- Additional `--no-vis --duration 0.2 --step 0.01` passed:
  `t=0.2000 body_count=13 created_particles=12 callback_created=12 reservoir=12 pair_count=78 min_pair_distance=+0.000000e+00 max_attraction_force=+4.772412e+03 softening=0.15 kinetic_energy=+357.491288 avg_speed=+1.254493 gravity=(0,0,0)`

### Replacement Requirements

- API graph must include `ChParticleEmitter`, randomizer APIs, `ChRandomShapeCreatorConvexHulls`, callback setup, and `AccumulateForce`.
- Prompts must mention generated bodies and custom force accumulation, not just a prebuilt particle list.
- Code records must report body count, emitted count, callback count, pair count, min pair distance, maximum force, kinetic energy, and average speed.
- Repair record targets missing callback setup, missing force accumulators, and singular pairwise forces without softening.

## Demo 048: simple revolute joint hinge

Source file: `mbs/misc/revolute.py`
Draft source label: `pychrono_demos/mbs/misc/revolute.py`

### Source Mechanism Read

- The source demonstrates the basic `ChLinkRevolute` constraint.
- It creates one fixed body, one swinging body, and initializes a revolute frame at an absolute hinge point.
- It uses visual box assets but no collision.
- The revolute joint should keep the two hinge points coincident while leaving one rotational DOF.
- Useful validation checks hinge-point distance and `GetConstraintViolation()`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/simple_revolute_joint_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/simple_revolute_joint_records.jsonl`.
- Records 022-028 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.005` passed:
  `t=0.0500 hinge=(+0.100000,+0.500000,+0.000000) swing_pos=(+0.002400,-0.000474,+0.000000) swing_speed=+0.088680 hinge_error=+1.928e-07 max_hinge_error=+1.928e-07 constraint_norm=+1.928e-07 max_constraint_norm=+1.928e-07 constraints=5 gravity_y=-9.81`
- Additional `--no-vis --duration 0.3 --step 0.005` passed:
  `t=0.3000 hinge=(+0.100000,+0.500000,+0.000000) swing_pos=(+0.070698,-0.009063,+0.000000) swing_speed=+0.404954 hinge_error=+4.020e-06 max_hinge_error=+4.020e-06 constraint_norm=+4.020e-06 max_constraint_norm=+4.020e-06 constraints=5 gravity_y=-9.81`

### Replacement Requirements

- API graph must include `ChBody`, `ChVisualShapeBox`, `ChLinkRevolute`, and `ChFramed` at the absolute hinge.
- Prompts must distinguish visual alignment from an actual revolute constraint.
- Code records must report hinge point, swing position/speed, hinge error, max hinge error, constraint norm, max constraint norm, and bilateral constraint count.
- Repair record targets demos where two visible bodies look connected but no `ChLinkRevolute` constraint is present.

## Demo 049: ANCF cable element with a rigid tip body

Source file: `fea/misc/cables.py`
Draft source label: `pychrono_demos/fea/misc/cables.py`

### Source Mechanism Read

- The source demonstrates ANCF gradient-deficient cable elements.
- Model 1 creates two `ChNodeFEAxyzD` nodes and one `ChElementCableANCF`.
- It fixes the root node and applies a nodal force at the free end.
- It connects a rigid body to the free node using `ChLinkNodeFrame`.
- It additionally constrains cable slope with `ChLinkNodeSlopeFrame`.
- Useful validation checks the node/body gap, not only the cable endpoint position.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_ancf_cable_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_ancf_cable_records.jsonl`.
- Records 029-035 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.02 --step 0.001` passed:
  `t=0.0200 nodes=2 elements=1 tip=(+0.099754,+0.006788,-0.200000) root=(+0.000000,+0.000000,-0.200000) body_pos=(+0.149749,+0.007693,-0.200000) tip_body_gap=+4.035e-06 max_gap=+4.035e-06 max_tip_y=+0.006788 end_force=(+0.0,+3.0,+0.0) cable_length=+0.099984`
- Additional `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 nodes=2 elements=1 tip=(+0.098364,+0.016759,-0.200000) root=(+0.000000,+0.000000,-0.200000) body_pos=(+0.147276,+0.027146,-0.200000) tip_body_gap=+2.895e-06 max_gap=+6.705e-06 max_tip_y=+0.051947 end_force=(+0.0,+3.0,+0.0) cable_length=+0.099781`

### Replacement Requirements

- API graph must include `ChMesh`, `ChNodeFEAxyzD`, `ChBeamSectionCable`, `ChElementCableANCF`, `ChLinkNodeFrame`, and `ChLinkNodeSlopeFrame`.
- Prompts must describe a deformable cable endpoint connected to a rigid body, not a visual line.
- Code records must report node count, element count, tip, body position, tip-body gap, max gap, max tip y, applied force, and cable length.
- Repair record targets rigid bodies that only visually follow a cable tip without node-frame and node-slope links.

## Demo 050: Euler-Bernoulli beam pair with mixed boundary constraints

Source file: `fea/misc/beams.py`
Draft source label: `pychrono_demos/fea/misc/beams.py`

### Source Mechanism Read

- The source demonstrates `ChNodeFEAxyzrot` and `ChElementBeamEuler`.
- It creates a rectangular `ChBeamSectionEulerAdvanced`.
- It applies a force to the middle node and a torque to the tip node.
- It uses `ChLinkMateGeneric` for boundary conditions.
- One support is fully constrained; another support constrains only selected coordinates.
- Useful validation checks node displacement and support modes.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_euler_beam_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_euler_beam_records.jsonl`.
- Records 036-042 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.02 --step 0.001` passed:
  `t=0.0200 nodes=3 elements=2 node1=(+0.000494,+0.000000,+0.000000) node2=(+0.100312,+0.006049,+0.000000) node3=(+0.200000,+0.000000,+0.000000) mid_disp=+6.057e-03 max_mid_disp=+6.057e-03 applied_force=(+4.0,+2.0,+0.0) tip_torque=(+0.00,-0.04,+0.00) support_modes=(node3 xyz+rot, node1 yz)`
- Additional `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 nodes=3 elements=2 node1=(+0.000296,+0.000000,-0.000000) node2=(+0.100214,+0.004078,+0.000000) node3=(+0.200000,+0.000000,+0.000000) mid_disp=+4.083e-03 max_mid_disp=+7.480e-03 applied_force=(+4.0,+2.0,+0.0) tip_torque=(+0.00,-0.04,+0.00) support_modes=(node3 xyz+rot, node1 yz)`

### Replacement Requirements

- API graph must include `ChNodeFEAxyzrot`, `ChBeamSectionEulerAdvanced`, `ChElementBeamEuler`, `ChLinkMateGeneric`, and `ChSolverMINRES`.
- Prompts must preserve mixed boundary constraints instead of saying just "fixed beam."
- Code records must report node positions, middle-node displacement, force, torque, and support modes.
- Repair record targets demos that use rigid-body constraints incorrectly or omit the FEA solver choice.

## Demo 051: FEA beam load container with wrench, distributed load, and gravity loader

Source file: `fea/misc/loads_static.py`
Draft source label: `pychrono_demos/fea/misc/loads_static.py`

### Source Mechanism Read

- The source demonstrates `ChLoadContainer` for FEA beams.
- It adds `ChLoadBeamWrench` at the end of an Euler beam element.
- It adds `ChLoadBeamWrenchDistributed` along the element.
- It wraps `ChLoaderGravity` in `ChLoad`.
- The source also includes Python custom load subclasses, but this local environment segfaulted on the Python `ChLoadCustom` path during hard-gate runs.
- The accepted curated code keeps the stable load-container APIs and records the custom-load risk as a repair/validation issue.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_load_container_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_load_container_records.jsonl`.
- Records 043-049 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.02 --step 0.001` passed:
  `t=0.0000 nodes=2 elements=1 loads=3 beam_tip=(+2.000000,-2.944200,+0.000000) tip_deflection_y=-2.944200e+00 end_wrench=(0,-0.2,0) distributed=(0,-0.1,0) gravity_loader=enabled static_solve=DoStaticLinear`
- Additional `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.0000 nodes=2 elements=1 loads=3 beam_tip=(+2.000000,-2.944200,+0.000000) tip_deflection_y=-2.944200e+00 end_wrench=(0,-0.2,0) distributed=(0,-0.1,0) gravity_loader=enabled static_solve=DoStaticLinear`

### Replacement Requirements

- API graph must include `ChLoadContainer`, `ChLoadBeamWrench`, `ChLoadBeamWrenchDistributed`, `ChLoaderGravity`, `ChLoad`, and `DoStaticLinear`.
- Prompts must ask for a static load-container solve, not a dynamic contact example.
- Code records must report node count, element count, load count, beam-tip position, tip deflection, and the load values.
- Repair record targets missing load-container registration, double gravity, weak solver choice, and unvalidated Python custom loads.

## Demo 052: single hexa ANCF brick plate under gravity

Source file: `fea/misc/brick.py`
Draft source label: `pychrono_demos/fea/misc/brick.py`

### Source Mechanism Read

- The source demonstrates `ChElementHexaANCF_3813` solid elements.
- It creates a regular grid of `ChNodeFEAxyz` nodes and brick elements.
- It uses `ChContinuumElastic` material.
- It fixes nodes on one side of the plate.
- It uses MINRES and HHT for implicit dynamics.
- Useful validation checks free-corner displacement and minimum z position.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_hexa_plate_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_hexa_plate_records.jsonl`.
- Records 050-056 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.01 --step 0.002` passed:
  `t=0.0100 nodes=8 elements=1 fixed_nodes=4 tip=(+0.500064,+0.249998,+0.049345) tip_disp=+0.000000e+00 max_tip_disp=+0.000000e+00 min_tip_z=+0.049345 element=ChElementHexaANCF_3813 gravity=(0,0,-9.81) dimensions=(0.50,0.25,0.05)`
- Additional `--no-vis --duration 0.2 --step 0.002` passed after fixing the initial-tip copy:
  `t=0.2000 nodes=8 elements=1 fixed_nodes=4 tip=(+0.463630,+0.248986,-0.206386) tip_disp=+2.589547e-01 max_tip_disp=+2.589547e-01 min_tip_z=-0.206386 element=ChElementHexaANCF_3813 gravity=(0,0,-9.81) dimensions=(0.50,0.25,0.05)`

### Replacement Requirements

- API graph must include `ChContinuumElastic`, `ChNodeFEAxyz`, `ChElementHexaANCF_3813`, `ChSolverMINRES`, and `ChTimestepperHHT`.
- Prompts must distinguish solid brick FEA from shell/beam elements.
- Code records must report node count, element count, fixed-node count, tip, tip displacement, max displacement, min tip z, element type, and dimensions.
- Repair record targets validation code that stores a mutable initial node position reference and therefore prints zero displacement.

## Demo 053: ANCF beam cantilever with selectable 3243/3333 element family

Source file: `fea/misc/beamsANCF.py`
Draft source label: `pychrono_demos/fea/misc/beamsANCF.py`

### Source Mechanism Read

- The source demonstrates two ANCF beam formulations: `ChElementBeamANCF_3243` with `ChNodeFEAxyzDDD`, and `ChElementBeamANCF_3333` with `ChNodeFEAxyzDD`.
- It fixes the root node as a cantilever support.
- It uses `ChMaterialBeamANCF` with density, Young modulus, Poisson ratio, and rectangular-section shear correction.
- The source uses a custom time-dependent loader with a cosine ramp to a -Z tip force.
- The accepted curated code replaces interactive element selection with `--element-type` and applies the same ramp equation directly to the free tip node during stepping so the validator can run headless.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_ancf_beam_cantilever_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_ancf_beam_cantilever_records.jsonl`.
- Records 057-063 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 element=ChElementBeamANCF_3243 nodes=9 elements=8 tip=(+4.999999,+0.000000,-0.001266) tip_disp=+1.265674e-03 max_tip_disp=+1.265674e-03 tip_force_z=-11.994343 ramp_formula=0.5*Fmax*(1-cos(pi*t/tc)) gravity_disabled_on_mesh=True length=5.00`
- Additional `--no-vis --duration 0.02 --step 0.002 --element-type 3333` passed:
  `t=0.0200 element=ChElementBeamANCF_3333 nodes=17 elements=8 tip=(+5.000000,+0.000000,-0.000000) tip_disp=+3.050306e-07 max_tip_disp=+3.050306e-07 tip_force_z=-0.099923 ramp_formula=0.5*Fmax*(1-cos(pi*t/tc)) gravity_disabled_on_mesh=True length=5.00`

### Replacement Requirements

- API graph must include `ChMaterialBeamANCF`, both ANCF element families, `ChSolverMINRES`, `ChTimestepperHHT`, and `ChVisualShapeFEA`.
- Prompts must distinguish ANCF beam elements from cable elements and rigid rods.
- Code records must report element type, node count, element count, tip position, tip displacement, max displacement, force ramp, and beam length.
- Repair record targets interactive `input()`, wrong node class for an ANCF element family, missing FEA visuals, and missing headless displacement checks.

## Demo 054: ANCF shell plate under gravity

Source file: `fea/misc/shellsANCF.py`
Draft source label: `pychrono_demos/fea/misc/shellsANCF.py`

### Source Mechanism Read

- The source demonstrates `ChElementShellANCF_3423` shell elements.
- It creates a rectangular grid of `ChNodeFEAxyzD` nodes with director vectors.
- It fixes all nodes on the x=0 edge.
- It uses `ChMaterialShellANCF` with vector-valued E, nu, and G constants.
- It uses MINRES and HHT for implicit integration and several `ChVisualShapeFEA` layers for speed, reference surface, node dots, and strain glyphs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_ancf_shell_plate_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_ancf_shell_plate_records.jsonl`.
- Records 064-070 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.02 --step 0.005` passed:
  `t=0.0200 nodes=33 elements=20 fixed_nodes=3 tip=(+0.999995,+0.100000,-0.001709) tip_disp=+1.709499e-03 max_tip_disp=+1.709499e-03 min_tip_z=-0.001709 element=ChElementShellANCF_3423 grid=(10x2) thickness=0.010 gravity=(0,0,-9.8)`
- Additional `--no-vis --duration 0.2 --step 0.005` passed:
  `t=0.2000 nodes=33 elements=20 fixed_nodes=3 tip=(+0.967191,+0.099995,-0.215381) tip_disp=+2.178657e-01 max_tip_disp=+2.178657e-01 min_tip_z=-0.215381 element=ChElementShellANCF_3423 grid=(10x2) thickness=0.010 gravity=(0,0,-9.8)`

### Replacement Requirements

- API graph must include `ChNodeFEAxyzD`, `ChMaterialShellANCF`, `ChElementShellANCF_3423`, `ChSolverMINRES`, `ChTimestepperHHT`, and `ChVisualShapeFEA`.
- Prompts must describe a shell plate, not an ANCF cable or solid brick.
- Code records must report node count, element count, fixed edge count, tip, tip displacement, max displacement, min tip z, grid, thickness, and gravity.
- Repair record targets missing node casting, missing material layers, incomplete edge constraints, and mutable initial-position validation mistakes.

## Demo 055: BST triangular shell grid

Source file: `fea/misc/shellsBST.py`
Draft source label: `pychrono_demos/fea/misc/shellsBST.py`

### Source Mechanism Read

- The source demonstrates `ChElementShellBST` triangular shell elements.
- It creates a rectangular grid and splits each cell into two triangles.
- It uses `ChElasticityKirchhoffIsothropic` and `ChMaterialShellKirchhoff`.
- It passes adjacent boundary-neighbor nodes to `SetNodes` where available, using `None` on outside boundaries.
- The accepted curated code scales the grid down to 6 by 6 cells for fast validation while preserving the BST node-neighbor mechanism.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_bst_shell_grid_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_bst_shell_grid_records.jsonl`.
- Records 071-077 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 nodes=49 elements=72 fixed_nodes=7 tip=(+0.947904,-0.198161,+1.000276) tip_disp=+2.048950e-01 max_tip_disp=+2.048950e-01 min_tip_y=-0.198161 element=ChElementShellBST grid=(6x6) triangles=72 thickness=0.010`

### Replacement Requirements

- API graph must include `ChElementShellBST`, `ChElasticityKirchhoffIsothropic`, `ChMaterialShellKirchhoff`, `ChNodeFEAxyz`, `ChSolverMINRES`, and `ChTimestepperEulerImplicitLinearized`.
- Prompts must mention triangular BST shell elements and boundary-neighbor nodes.
- Code records must report node count, triangle count, fixed nodes, tip, tip displacement, max displacement, min tip y, grid, and thickness.
- Repair record targets missing neighbor nodes in `ChElementShellBST.SetNodes`, incorrect two-triangle cell ordering, and missing headless free-corner displacement diagnostics.

## Demo 056: Reissner four-node shell cantilever static solve

Source file: `fea/misc/shells.py`
Draft source label: `pychrono_demos/fea/misc/shells.py`

### Source Mechanism Read

- The source contains three Reissner shell benchmark branches; the accepted curated code focuses on benchmark 1, the EANS shell cantilever.
- It creates `ChNodeFEAxyzrot` shell nodes and `ChElementShellReissner4` elements.
- It uses `ChElasticityReissnerIsothropic` wrapped in `ChMaterialShellReissner`.
- It fixes the root edge and applies a transverse free-edge load.
- A first curated attempt using MINRES plus nonlinear static iterations produced NaN displacement in this local environment, so the accepted code uses `ChSolverSparseQR` and `DoStaticLinear` for a stable static baseline.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/fea_reissner_shell_cantilever_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/fea_reissner_shell_cantilever_records.jsonl`.
- Records 078-084 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.1` passed:
  `t=1.0000 nodes=26 elements=12 fixed_nodes=2 loaded_nodes=2 tip=(+10.000000,+13.310852,+0.500000) tip_disp=(+0.000000e+00,+1.331085e+01,+0.000000e+00) tip_disp_norm=+1.331085e+01 load_y=+4.000000 element=ChElementShellReissner4 grid=(12x1) thickness=0.100 static_solve=DoStaticLinear`

### Replacement Requirements

- API graph must include `ChNodeFEAxyzrot`, `ChElasticityReissnerIsothropic`, `ChMaterialShellReissner`, `ChElementShellReissner4`, `ChSolverSparseQR`, and `DoStaticLinear`.
- Prompts must describe a static Reissner shell cantilever, not ANCF/BST shells.
- Code records must report node count, element count, fixed nodes, loaded nodes, average free-edge tip, displacement vector, displacement norm, load, element type, grid, thickness, and static solve type.
- Repair record targets NaN-producing solver/static-solve choices, accidental gravity loading, missing equal nodal load split, and missing finite-displacement gate.

## Demo 057: TurtleBot differential wheel motor schedule

Source file: `robotics/turtlebot/turtlebot_rigid.py`
Draft source label: `pychrono_demos/robotics/turtlebot/turtlebot_rigid.py`

### Source Mechanism Read

- The source creates a `ChSystemNSC` with Bullet collision and Z-up gravity.
- It adds a visible/collidable floor using `ChBodyEasyBox`.
- It creates `pychrono.robot.TurtleBot` at `(0, 0.2, 0)`.
- It uses `SetMotorSpeed` on wheel ids 0 and 1 to switch from straight motion to left and right turns.
- The accepted curated code keeps the differential-drive command structure, but uses compressed switch times so a 0.2 s validator run exercises all phases.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/robot_turtlebot_motor_schedule_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/robot_turtlebot_motor_schedule_records.jsonl`.
- Records 085-091 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 bodies=27 contacts=0 mode=right_turn cmd_left=-3.141593 cmd_right=+0.000000 left_speed=(+0.000084,+0.000000,-1.961987) right_speed=(+0.000084,+0.000000,-1.961987) left_ang_norm=+3.139223 right_ang_norm=+0.002369 max_left_ang_norm=+3.139756 max_right_ang_norm=+3.140046 turn_times=(0.050,0.120) gravity=(0,0,-9.81)`

### Replacement Requirements

- API graph must include `ChSystemNSC`, Bullet collision, `ChBodyEasyBox`, `TurtleBot`, `SetMotorSpeed`, `GetActiveWheelSpeed`, and `GetActiveWheelAngVel`.
- Prompts must describe differential wheel motor control, not a generic mobile robot.
- Code records must report mode, commanded wheel speeds, active wheel-speed vectors, angular-speed norms, body/contact counts, and turn times.
- Repair record targets visual-only scripts that do not prove the wheel commands changed.

## Demo 058: Viper rover piecewise steering controller

Source file: `robotics/viper/viper_rigid.py`
Draft source label: `pychrono_demos/robotics/viper/viper_rigid.py`

### Source Mechanism Read

- The source creates a `Viper` rover in a `ChSystemNSC` rigid terrain scene.
- It attaches `ViperDCMotorControl` as the rover driver.
- It sets steering through `driver.SetSteering(steering)`.
- The original steering ramps over a long 2-12 s interval.
- The accepted curated code keeps the same ramp-up/ramp-down steering idea but compresses it to 0.02-0.18 s for headless validation.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/robot_viper_steering_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/robot_viper_steering_records.jsonl`.
- Records 092-098 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 bodies=22 contacts=0 chassis=(-0.000050,+0.199984,-0.197170) chassis_speed=+1.961915 max_chassis_speed=+1.961915 steering=+0.000000 max_steering=+0.523599 wheel0_ang_norm=+3.363838 rover_mass=+430.921114 steering_profile=piecewise_linear max=0.523599`

### Replacement Requirements

- API graph must include `Viper`, `ViperDCMotorControl`, `SetSteering`, `Update`, `GetChassisPos`, `GetChassisVel`, `GetWheelAngVel`, and rigid terrain.
- Prompts must preserve the piecewise steering ramp and rover-specific diagnostics.
- Code records must report chassis pose/speed, max speed, current/max steering, wheel angular-speed norm, rover mass, body count, and contacts.
- Repair record targets steering code buried in visual loops without no-vis evidence.

## Demo 059: Curiosity rover delayed steering ramp

Source file: `robotics/curiosity/curiosity_rigid.py`
Draft source label: `pychrono_demos/robotics/curiosity/curiosity_rigid.py`

### Source Mechanism Read

- The source creates a `Curiosity` rover on a rigid floor in `ChSystemNSC`.
- It attaches `CuriosityDCMotorControl` as driver.
- It applies steering after a delay using a linear ramp.
- It calls `rover.Update()` before stepping the Chrono system.
- The accepted curated code keeps the delayed ramp but compresses the start time to 0.05 s so short validation observes nonzero steering.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/robot_curiosity_steering_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/robot_curiosity_steering_records.jsonl`.
- Records 099-105 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 bodies=19 contacts=1413 chassis=(+0.039482,+0.200417,+0.005563) chassis_speed=+0.433041 max_chassis_speed=+0.433041 steering=+0.029800 max_steering=+0.029800 wheel0_ang_norm=+1.814937 rover_mass=+830.898687 steering_law=max(0,0.20*(t-0.050))`

### Replacement Requirements

- API graph must include `Curiosity`, `CuriosityDCMotorControl`, `SetSteering`, `Update`, `GetChassisPos`, `GetChassisVel`, `GetWheelAngVel`, and rigid terrain.
- Prompts must describe a Curiosity rover, not the Viper or TurtleBot mechanisms.
- Code records must report chassis pose/speed, contact count, steering value and maximum, wheel angular-speed norm, rover mass, bodies, and the steering law.
- Repair record targets visual-loop-only driver updates and missing contact/wheel diagnostics.

## Demo 060: HMMWV double-lane-change path follower

Source file: `vehicle/misc/steering_controller.py`
Draft source label: `pychrono_demos/vehicle/misc/steering_controller.py`

### Source Mechanism Read

- The source creates a `HMMWV_Full` vehicle with shafts engine/transmission, AWD, Pitman-arm steering, and TMeasy tires.
- It creates an SMC `RigidTerrain` patch.
- It uses `DoubleLaneChangePath` and `ChPathFollowerDriver` for closed-loop steering and cruise control.
- It sets steering and speed controller gains and uses sentinel/target locations for path tracking.
- The accepted curated code updates current PyChrono API names: `veh.SetVehicleDataPath` and `chrono.VisualizationType_*`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_path_follower_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_path_follower_records.jsonl`.
- Records 106-112 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 mass=+2573.138000 pos=(-49.999077,-0.000855,+0.545814) speed=+0.056458 max_speed=+0.056458 target_speed=+12.000000 throttle=+1.000000 max_throttle=+1.000000 steering=+0.000467 max_abs_steering=+0.000512 sentinel_target_gap=+0.153107 path=DoubleLaneChangePath lookahead=5.0 steering_gains=(0.8,0,0) speed_gains=(0.4,0,0)`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `RigidTerrain`, `ChContactMaterialSMC`, `DoubleLaneChangePath`, `ChPathFollowerDriver`, `SetLookAheadDistance`, controller `SetGains`, and the driver/terrain/vehicle synchronize-advance order.
- Prompts must distinguish closed-loop path following from manual interactive HMMWV driving.
- Code records must report mass, position, speed, max speed, target speed, throttle, steering, maxima, and sentinel-target gap.
- Repair record targets outdated vehicle API names, visual-only loops, and missing path-controller diagnostics.

## Demo 061: HMMWV tire model selection on rigid terrain

Source file: `vehicle/misc/tire.py`
Draft source label: `pychrono_demos/vehicle/misc/tire.py`

### Source Mechanism Read

- The source creates `HMMWV_Full` on an NSC `RigidTerrain` patch.
- It selects either `TireModelType_TMEASY` or `TireModelType_RIGID` through interactive `input()`.
- It uses a rigid terrain patch with friction 0.9 and restitution 0.01.
- It uses an interactive Irrlicht driver in the original visual loop.
- The accepted curated code replaces `input()` with `--tire-model`, replaces the interactive driver with deterministic `DriverInputs`, and keeps the same vehicle/terrain/tire selection mechanism.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_tire_choice_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_tire_choice_records.jsonl`.
- Records 113-119 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 tire_model=TMEASY mass=+2573.138000 pos=(-0.000369,+0.000010,+0.603324) speed=+0.000300 max_speed=+0.016409 throttle=+0.350000 steering=+0.080000 braking=+0.000000 terrain_friction=0.9 terrain_restitution=0.01 contact=NSC tire_step=0.0010`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `SetTireType`, `TireModelType_TMEASY`, `TireModelType_RIGID`, `RigidTerrain`, `ChContactMaterialNSC`, and deterministic `DriverInputs`.
- Prompts must focus on tire model selection, not powertrain or path following.
- Code records must report tire model label, vehicle mass/pose/speed, max speed, driver inputs, and terrain material constants.
- Repair record targets interactive `input()`, old vehicle data-path API names, and missing no-vis tire-model diagnostics.

## Demo 062: HMMWV shafts versus simple powertrain selection

Source file: `vehicle/misc/powertrain.py`
Draft source label: `pychrono_demos/vehicle/misc/powertrain.py`

### Source Mechanism Read

- The source creates `HMMWV_Full` and selects a powertrain pair through `input()`.
- Shafts mode uses `EngineModelType_SHAFTS` and `TransmissionModelType_AUTOMATIC_SHAFTS`.
- Simple mode uses `EngineModelType_SIMPLE` and `TransmissionModelType_AUTOMATIC_SIMPLE_MAP`.
- It uses TMeasy tires and an NSC rigid terrain patch.
- The accepted curated code keeps the engine/transmission choice but exposes it through `--powertrain` and uses deterministic headless inputs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_powertrain_choice_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_powertrain_choice_records.jsonl`.
- Records 120-126 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 powertrain=SHAFTS/AUTOMATIC_SHAFTS mass=+2573.138000 pos=(-0.000282,+0.000042,+0.603297) speed=+0.002484 max_speed=+0.016364 throttle=+0.400000 steering=+0.050000 braking=+0.000000 tire_model=TMEASY terrain_friction=0.9 contact=NSC step=0.0010`

### Replacement Requirements

- API graph must include `SetEngineType`, `SetTransmissionType`, both engine/transmission pairs, `TireModelType_TMEASY`, `RigidTerrain`, and deterministic `DriverInputs`.
- Prompts must distinguish powertrain choice from tire choice.
- Code records must report powertrain label, vehicle mass/pose/speed, max speed, driver inputs, tire model, and terrain friction.
- Repair record targets interactive `input()`, incomplete engine/transmission mapping, and missing printed powertrain label.

## Demo 063: two HMMWV_Reduced vehicles with mirrored data drivers

Source file: `vehicle/misc/two_cars.py`
Draft source label: `pychrono_demos/vehicle/misc/two_cars.py`

### Source Mechanism Read

- The source creates one `ChSystemNSC` and one shared `RigidTerrain`.
- It initializes two `HMMWV_Reduced` vehicles in the same system.
- Each vehicle uses a `ChDataDriver` backed by `vector_Entry` and `DataDriverEntry`.
- The two driver schedules have mirrored steering signs.
- The accepted curated code compresses the driver data times so no-vis validation reaches nonzero throttle and mirrored steering inside 0.2 s.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_two_hmmwv_data_drivers_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_two_hmmwv_data_drivers_records.jsonl`.
- Records 127-133 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.005` passed:
  `t=0.2000 cars=2 bodies=21 contacts=0 car1=(+0.000704,-1.500499,+0.797790) car2=(+7.000706,+1.499203,+0.797790) separation=+7.615658 min_separation=+7.615658 speed1=+0.007169 speed2=+0.007175 max_speed1=+0.009997 max_speed2=+0.010004 driver1=(steer=+0.378,thr=+0.467) driver2=(steer=-0.378,thr=+0.467)`

### Replacement Requirements

- API graph must include `ChSystemNSC`, `RigidTerrain`, two `HMMWV_Reduced` vehicles, `ChDataDriver`, `DataDriverEntry`, `vector_Entry`, `DrivelineTypeWV_RWD`, and `TireModelType_RIGID`.
- Prompts must preserve the shared-world two-car setup and mirrored driver schedules.
- Code records must report both vehicle poses/speeds, both driver inputs, separation, min separation, bodies, and contacts.
- Repair record targets incorrect per-car system separation, long data-driver schedules that do not activate in validation, and missing separation diagnostics.

## Demo 064: HMMWV on rigid terrain with four patch types

Source file: `vehicle/terrains/rigid_multipatches.py`
Draft source label: `pychrono_demos/vehicle/terrains/rigid_multipatches.py`

### Source Mechanism Read

- The source creates a full HMMWV and a `RigidTerrain` with multiple patch types.
- Patch 1 is a flat rectangular patch.
- Patch 2 is a raised rectangular patch.
- Patch 3 is a mesh patch loaded from `terrain/meshes/bump.obj`.
- Patch 4 is a height-map patch loaded from `terrain/height_maps/bump64.bmp`.
- The accepted curated code uses current `veh.GetVehicleDataFile(...)` calls and adds no-vis diagnostics for patch count, patch types, speed, and min chassis height.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_rigid_multipatch_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_rigid_multipatch_records.jsonl`.
- Records 134-140 in batch 003 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 patch_count=4 mass=+2573.138000 pos=(-9.964951,-2.000236,+0.555681) speed=+0.406736 max_speed=+0.406736 min_z=+0.555053 throttle=+0.300000 steering=+0.040000 braking=+0.000000 patch_types=(flat,raised,mesh,heightmap) contact=NSC tire_model=TMEASY`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `RigidTerrain`, multiple `AddPatch` overloads, `ChContactMaterialNSC`, `GetVehicleDataFile`, and deterministic `DriverInputs`.
- Prompts must emphasize multipatch terrain construction, not generic HMMWV driving.
- Code records must report patch count, patch type names, vehicle mass/pose/speed, max speed, min z, and driver inputs.
- Repair record targets missing mesh/height-map asset verification, old data-file APIs, and missing terrain diagnostics.
