# Manual Review - Batch 001

This file tracks human review of draft SFT records before they can enter a final
gold dataset. The generated batch files are drafts only.

## Demo 001: ten distance-constrained pendulums

Source file: `codex/exudyn_ports/ports/pytest_example.py`
Draft source label: `pychrono_demos/ports/pytest_example.py`

### Source Mechanism Read

- 10 equal point-mass pendulums.
- Each pendulum has its own shifted fixed ground anchor.
- Each bob is constrained by `ChLinkDistance` with `LENGTH = 0.8`.
- `MASS = 2.5`, `GRAVITY = 9.81`, `OMEGA_INIT = 2.0`, `STEP = 1e-3`.
- Initial transverse bob velocity is `LENGTH * OMEGA_INIT`.
- Visualization must show anchors, red bob bodies, and a visible length guide for each distance constraint.
- Headless diagnostics should report count, distance range, max length error, y range, and at least one bob position.

### Draft Verdict

Rejected as final data.

- API graph incorrectly reduced the mechanism to one anchor and one mass.
- NL2CODE records generated a single pendulum instead of 10 shifted pendulums.
- The title `pytest example` is not user-friendly enough for final prompts.
- Several prompts are mechanically stitched and miss punctuation around the mechanism summary.
- The repair record is directionally correct but too generic because the code/API records underneath are wrong.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/pytest_example_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/pytest_example_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `count=10` and `max_length_error=2.729e-06`.
- SFT validator passed: 7 records valid, 2 code records compiled, 2 no-vis runs passed, 0 failures.

### Replacement Requirements

- Rewrite both API2NL records around "ten distance-constrained pendulums", not the file name.
- Rewrite both NL2API records with `count: 10`, arrays/repeated bodies, shifted anchors, and ten `ChLinkDistance` constraints.
- Replace both NL2CODE records with the curated code, using weak/precise prompt variants but the same correct 10-pendulum model.
- Rewrite repair to target the exact failure: single-pendulum collapse, missing per-pendulum guides, and missing aggregate distance diagnostics.

## Demo 002: tiny constant force on a mass point

Source file: `codex/exudyn_ports/ports/mass_point_force.py`
Draft source label: `pychrono_demos/ports/tiny_constant_force_mass_point.py`

### Source Mechanism Read

- One visible sphere represents a free mass point.
- `MASS = 10.0`, `FORCE_X = 0.001`, `STEP = 1e-3`.
- Gravity is disabled.
- The intended relation is `a = F/m`; the source visualizes `x = x0 + 0.5*a*t^2` and `vx = a*t`.
- A thin axis/rail is present only as a visual reference.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/mass_point_force_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/mass_point_force_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `x_error=+2.500e-09` and `vx_error` near zero.

### Replacement Requirements

- API graph must include the free sphere, fixed visual rail, `ChLoadContainer`, and `ChLoadBodyForce`.
- Prompts must say "tiny constant horizontal force" rather than generic rigid-body motion.
- Code records must report simulated and analytic `x/vx` plus errors.
- Repair record targets the common mistake of manually setting `x(t)` without a Chrono body force.

## Demo 003: stiff spring pendulum

Source file: `codex/exudyn_ports/ports/spring_pendulum.py`
Draft source label: `pychrono_demos/ports/stiff_spring_pendulum.py`

### Source Mechanism Read

- One dynamic bob of `MASS = 2.5` starts at `[LENGTH, 0, 0]`.
- A fixed ground anchor is connected to the bob by `ChLinkTSDA`.
- `LENGTH = 0.8`, `SPRING = 4000`, `DAMPING = 200`, `STEP = 1e-3`.
- Gravity is `[0, -9.81, 0]`.
- The spring must be rendered as a coil using `ChVisualShapeSpring`, not as a rod.
- Useful diagnostics are spring length, stretch, spring force, bob position, and speed.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/spring_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/spring_pendulum_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `length=0.800047`, `stretch=+4.671181e-05`, and `spring_force=-0.819422`.

### Replacement Requirements

- API graph must include fixed ground, visible anchor marker, dynamic bob, one `ChLinkTSDA`, and coil visual.
- Prompts must distinguish this from a rigid distance-constraint pendulum.
- Code records must use `ChLinkTSDA.SetSpringCoefficient`, `SetDampingCoefficient`, and `ChVisualShapeSpring`.
- Repair record targets rod-like spring visualization and missing spring-force diagnostics.

## Partial Batch Validation

Current accepted partial file: `codex/sft_data/manual_review/batch_001_accepted_partial.jsonl`

- Reviewed demos: 20.
- Records: 140.
- Validator passed: 140 valid, 40 code records compiled, 40 no-vis runs passed, 0 failures.
- Provenance leak check: 0 hits.
- Diversity check: 140 unique user prompts, 138 unique assistant messages, 121 unique think blocks, 36 unique code blocks for 40 code records.
- Accepted-partial quality issue resolved in final export: the first four reviewed demos had weak/precise NL2CODE exact code duplicates. `batch_001_final_quality.jsonl` applies record-specific code variants and removes exact duplicate code blocks.
- Process note: helper scripts in this folder are only used to serialize manually reviewed records and run validation; records are accepted demo-by-demo after reading the source mechanism and the resulting JSONL entries.

## Batch 001 Final Quality Export

Final file: `codex/sft_data/manual_review/batch_001_final_quality.jsonl`

Summary file: `codex/sft_data/manual_review/batch_001_final_quality_summary.json`

- Demos: 20.
- Records: 140.
- Families: 40 `api2nl`, 40 `nl2api`, 40 `nl2code`, 20 `repair`.
- Code records: 40.
- Validator passed: 140 valid, 40 code records compiled, 40 no-vis runs passed, 0 failures.
- Provenance leak check: 0 hits.
- Final diversity check: 140 unique user prompts, 140 unique assistant messages, 140 unique think blocks, 40 unique code blocks for 40 code records.
- Quality filter applied: 4 code variants for early weak/precise NL2CODE exact duplicates and 19 mechanism-specific think-block variants.
- Final duplicate checks: 0 duplicate prompts, 0 duplicate assistant messages, 0 duplicate think blocks, 0 duplicate code blocks.

## Demo 004: Newton cradle restitution comparison

Source file: `codex/exudyn_ports/ports/newtons_cradle_restitution.py`
Draft source label: `pychrono_demos/ports/newton_cradle_restitution_comparison.py`

### Source Mechanism Read

- Four parallel rows compare contact restitution values.
- Each row has five collision-enabled spheres.
- `RADIUS = 0.14`, `SPACING = 2.05 * RADIUS`, `STEP = 7.5e-4`.
- Restitution values are `1.00`, `0.95`, `0.80`, and `0.10`; friction is zero.
- The fifth sphere in every row is offset by `0.55` and launched with `vx = -1.55`.
- Gravity is disabled; PyChrono direct sphere contact is the physics model.
- Useful diagnostics are row count, contact count, leading-sphere velocity, incoming-sphere velocity, and row-wise x/vx ranges.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/newtons_cradle_restitution_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/newtons_cradle_restitution_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.00075` passed for validator compatibility.
- Additional `--no-vis --duration 0.45 --step 0.00075` run confirmed restitution-dependent velocity transfer:
  `e=1.00` leading velocity near `-1.55`, while `e=0.10` shows strongly dissipated/shared velocities.

### Replacement Requirements

- API graph must include four row-specific `ChContactMaterialNSC` objects, not one global material.
- Prompts must describe contact restitution comparison, not a generic particle/contact demo.
- Code records must use Bullet collision, PSOR solver settings, collision-enabled spheres, row labels, and per-row material restitution.
- Repair record targets the common error of reusing one global contact material so all rows behave the same.

## Demo 005: 12-mass base-driven oscillator chain

Source file: `codex/exudyn_ports/ports/n_mass_oscillator.py`
Draft source label: `pychrono_demos/ports/base_driven_n_mass_oscillator.py`

### Source Mechanism Read

- A chain of `N = 12` masses connected in series by spring-dampers.
- `MASS = 1.0`, `K = 800`, `D = 2`, `REST = 0.22`, `STEP = 1e-3`.
- Gravity is disabled.
- Left end is anchored through the first spring.
- Right end is driven by a fixed body with `driver = A*sin(freq*t)`, where `A = 0.12` and `freq = 3.55`.
- There are 13 TSDA spring-dampers total: one ground-to-first, 11 internal, and one last-mass-to-driver.
- Every spring-damper must render as a coil.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/n_mass_oscillator_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/n_mass_oscillator_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `masses=12`, `springs=13`, driver displacement/velocity, first/last displacement, spring length range, and force range.

### Replacement Requirements

- API graph must include 12 repeated mass bodies, 13 `ChLinkTSDA` links, a fixed sinusoidal driver, and coil visuals.
- Prompts must say base-driven mass-spring chain, not a generic spring oscillator.
- Code records must update both driver position and velocity each step.
- Repair record targets rod-like spring visuals and missing driver velocity updates.

## Demo 006: motorized slider crank

Source file: `codex/exudyn_ports/ports/slider_crank.py`
Draft source label: `pychrono_demos/ports/motorized_slider_crank.py`

### Source Mechanism Read

- Zero-gravity slider-crank mechanism.
- Crank radius is `0.4`, crank thickness is `0.1`, rod length is `1.5`, step is `1e-3`.
- `ChLinkMotorRotationSpeed` drives the crank at `pi rad/s`.
- Two `ChLinkLockRevolute` joints close crank-to-rod and rod-to-piston pins.
- One `ChLinkLockPrismatic` constrains the piston to slide.
- Useful diagnostics are motor angle, piston x/vx, rod x, and joint count.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/slider_crank_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/slider_crank_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `motor_angle=+0.157080`, `piston_x=+0.893772`, `piston_vx=-0.245952`, and `joint_count=4`.

### Replacement Requirements

- API graph must include motor, two revolute joints, and one prismatic guide.
- Prompts must describe a slider-crank mechanism, not a generic joint chain.
- Code records must not manually animate the piston; piston motion must come from constraints and motor.
- Repair record targets missing prismatic guide or manual piston `SetPos` animation.

## Demo 007: planar revolute double pendulum

Source file: `codex/exudyn_ports/ports/double_pendulum_2d.py`
Draft source label: `pychrono_demos/ports/planar_revolute_double_pendulum.py`

### Source Mechanism Read

- Two rigid bars connected by planar revolute joints.
- `LENGTH = 1.0`, `WIDTH = 0.06`, `MASS = 1.0`, `STEP = 1e-3`.
- Gravity is `[0, -9.81, 0]`.
- First `ChLinkLockRevolute` connects the upper bar to ground at the left endpoint.
- Second `ChLinkLockRevolute` connects the lower bar to the upper bar at the shared endpoint.
- Useful diagnostics are joint count, pivot gap, mid-joint gap, upper/lower positions, and tip position.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/double_pendulum_2d_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/double_pendulum_2d_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `joint_count=2`, `pivot_gap=2.419e-08`, and `mid_gap=2.548e-08`.

### Replacement Requirements

- API graph must include two rigid bar bodies and two `ChLinkLockRevolute` constraints.
- Prompts must describe a two-bar revolute double pendulum, not a point-mass pendulum.
- Code records must compute joint gaps from transformed local endpoints.
- Repair record targets missing middle revolute joint or invisible joint points.

## Demo 008: four-link global-axis revolute joint chain

Source file: `codex/exudyn_ports/ports/revolute_joint_chain.py`
Draft source label: `pychrono_demos/ports/revolute_global_axis_joint_chain.py`

### Source Mechanism Read

- Four-link 3D rigid-body chain under gravity.
- `LENGTH = 0.4`, `WIDTH = 0.1`, `STEP = 1e-3`.
- Each link is connected by `ChLinkLockRevolute`.
- Joint frames are constructed from global axes: `[0,0,1]`, `[1,1,1]`, `[1,0,0]`, `[0,0,1]`.
- Link rotations and directions define a bent 3D chain, not a planar chain.
- Useful diagnostics are joint type, joint count, last body position, tip position, and body angles.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/revolute_joint_chain_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/revolute_joint_chain_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `joint_type=revolute`, `joint_count=4`, last position, tip position, and first/last z angles.

### Replacement Requirements

- API graph must preserve four `ChLinkLockRevolute` joints and the exact global-axis list.
- Prompts must mention global-axis joint-frame construction.
- Code records must include `joint_frame_at(point, axis)` logic, not default-aligned joints.
- Repair record targets missing or incorrectly oriented global-axis joint frames.

## Demo 009: four-link global-axis prismatic joint chain

Source file: `codex/exudyn_ports/ports/prismatic_joint_chain.py`
Draft source label: `pychrono_demos/ports/prismatic_global_axis_joint_chain.py`

### Source Mechanism Read

- Same four-link 3D rigid-body chain geometry as the revolute case.
- Each connection is a `ChLinkLockPrismatic` slide constraint rather than a revolute constraint.
- `LENGTH = 0.4`, `WIDTH = 0.1`, `STEP = 1e-3`.
- Joint frames are constructed from the same global axis list: `[0,0,1]`, `[1,1,1]`, `[1,0,0]`, `[0,0,1]`.
- Gravity is `[0, -9.81, 0]`.
- Useful diagnostics are joint type, joint count, last body position, tip position, and body y-range.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/prismatic_joint_chain_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/prismatic_joint_chain_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `joint_type=prismatic`, `joint_count=4`, last position, tip position, and body y-range.

### Replacement Requirements

- API graph must preserve four `ChLinkLockPrismatic` joints and the exact global-axis list.
- Prompts must distinguish this from the revolute chain.
- Code records must orient prismatic joint frames from global axes.
- Repair record targets accidental use of revolute joints or default-axis prismatic joints.

## Demo 010: Cartesian spring-damper analytic oscillator

Source file: `codex/exudyn_ports/ports/cartesian_spring_damper.py`
Draft source label: `pychrono_demos/ports/cartesian_spring_damper_analytic_oscillator.py`

### Source Mechanism Read

- A one-dimensional mass-spring-damper oscillator with a visible sphere body.
- `LENGTH = 0.5`, `MASS = 1.6`, `STIFFNESS = 4000`, damping ratio `0.05`, `STEP = 1e-3`.
- Initial displacement is `-0.08`, initial velocity is `1.0`.
- A constant +X force of `80` acts on the body.
- `ChLinkLockPrismatic` constrains transverse coordinates; `ChLinkTSDA` supplies the spring-damper.
- The source includes an underdamped analytic displacement reference.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/cartesian_spring_damper_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/cartesian_spring_damper_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed sphere body shape, displacement, analytic reference, error, velocity, spring length, and spring force.

### Replacement Requirements

- API graph must include the sphere mass, prismatic guide, TSDA spring with coil visual, constant force, and analytic reference.
- Prompts must describe a Cartesian/sphere oscillator and not collapse it with the coordinate/box variant.
- Code records must compute the underdamped exact displacement and report numerical error.
- Repair record targets rod-like spring visualization and missing analytic-error diagnostics.

## Demo 011: coordinate spring-damper slider oscillator

Source file: `codex/exudyn_ports/ports/coordinate_spring_damper.py`
Draft source label: `pychrono_demos/ports/coordinate_spring_damper_analytic_oscillator.py`

### Source Mechanism Read

- Same 1D oscillator constants and analytic reference as the Cartesian case.
- The moving body is a box, representing the coordinate oscillator variant.
- `ChLinkLockPrismatic` locks transverse motion.
- `ChLinkTSDA` models the spring-damper and must render as a coil.
- Constant +X force of `80` is applied with `ChForce`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/coordinate_spring_damper_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/coordinate_spring_damper_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed box body shape, displacement, analytic reference, error, velocity, spring length, and spring force.

### Replacement Requirements

- API graph must distinguish the box body and coordinate/slider interpretation from the Cartesian sphere case.
- Prompts must mention coordinate/1D slider oscillator behavior.
- Code records must keep the exact same analytic reference equation while preserving the box visual.
- Repair record targets confusing this demo with the Cartesian sphere variant or omitting the analytic check.

## Demo 012: three anchors with distance constraint and two springs

Source file: `codex/exudyn_ports/ports/three_springs_distance.py`
Draft source label: `pychrono_demos/ports/three_anchor_distance_plus_springs.py`

### Source Mechanism Read

- One small mass connected to three fixed anchor points.
- Anchor positions are `[0,0,0]`, `[L,L,0]`, and `[0,L,L]`, with `L = 0.1`.
- The connection to anchor 0 is an exact `ChLinkDistance` of length `L`.
- The other two connections are `ChLinkTSDA` spring-dampers with `STIFFNESS = 4000` and `DAMPING = 20`.
- A constant +X force of `10` acts on the mass.
- Distance constraint visual should be a segment; the two springs should be coil visuals.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/three_springs_distance_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/three_springs_distance_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `distance_error=+2.822e-08` and two spring force values.

### Replacement Requirements

- API graph must preserve one `ChLinkDistance` and two `ChLinkTSDA` links; all-spring or all-distance simplifications are wrong.
- Prompts must mention the mixed exact-distance plus spring-damper mechanism.
- Code records must visualize the distance link differently from the coil springs.
- Repair record targets replacing the exact distance constraint with a spring or rendering springs as plain rods.

## Demo 013: constrained spring with constant x load

Source file: `codex/exudyn_ports/ports/spring_with_constraints.py`
Draft source label: `pychrono_demos/ports/spring_with_constraints.py`

### Source Mechanism Read

- One dynamic mass starts at `x = LENGTH = 1.0`.
- Gravity is disabled.
- A `ChLinkLockPrismatic` constrains the mass to slide only along x.
- A `ChLinkTSDA` connects the mass to ground with `STIFFNESS = 1000` and `DAMPING = 80`.
- A constant `FORCE = 10` pulls the mass in +x.
- The spring must be rendered as a coil; the rail is only a visual guide.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/spring_with_constraints_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/spring_with_constraints_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed displacement, `static_ref=F/k`, spring length/force, transverse lock, and x velocity.

### Replacement Requirements

- API graph must include the dynamic sphere, fixed anchor marker, visual rail, `ChLinkLockPrismatic`, and `ChLinkTSDA`.
- Prompts must distinguish the physical prismatic constraint from the rail visual.
- Code records must report transverse coordinates so missing constraints are caught.
- Repair record targets free y/z motion and rod-like spring visualization.

## Demo 014: 6 by 4 mass-point spring-damper grid

Source file: `codex/exudyn_ports/ports/spring_damper_masspoint_grid.py`
Draft source label: `pychrono_demos/ports/spring_damper_masspoint_grid.py`

### Source Mechanism Read

- A `6 x 4` grid creates 24 visible mass-point sphere bodies.
- Left and right columns are fixed boundary nodes.
- Gravity is `[0, 0, -9.81]`.
- `MASS = 0.5`, `REST = 1.0`, `STIFFNESS = 1000`, `DAMPING = 5`, and `STEP = 1e-3`.
- The connector families are horizontal, vertical, and both diagonals.
- Expected spring count is `20 + 18 + 30 = 68`; every spring-damper should have a coil visual.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/spring_damper_masspoint_grid_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/spring_damper_masspoint_grid_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed 24 nodes, 8 fixed nodes, 16 free nodes, 68 springs, center position, sag range, length range, and force range.

### Replacement Requirements

- API graph must preserve all four connector families and the 68-spring count.
- Prompts must mention fixed side columns and diagonal bracing.
- Code records must use `sqrt(2) * REST` for diagonal rest length.
- Repair record targets missing diagonal springs or missing coil visuals.

## Demo 015: symbolic spring-force mass lattice replay

Source file: `codex/exudyn_ports/ports/symbolic_user_function_masses.py`
Draft source label: `pychrono_demos/ports/symbolic_user_function_masses.py`

### Source Mechanism Read

- A tapered `25 x 4 x 4` mass lattice creates 400 visible nodes.
- The first x-slice is fixed, leaving 384 mass nodes.
- Connector topology is deterministic and includes x, y, z, and diagonal families.
- The symbolic force law is `force=(d*delta_l_t+k*delta_l)` only when `delta_l < 0.005`; otherwise it is zero.
- `STIFFNESS = 200`, `DAMPING = 0.1`, `GRAVITY_Y = -9.81`, `STEP_SIZE = 5e-4`, and seed `20231128`.
- Visualization is a replay/statistics demo with visible nodes and a bounded set of helical coil-line connectors.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/symbolic_user_function_masses_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/symbolic_user_function_masses_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.001 --step 0.0005` passed directly.
- Batch validator also passed this code under `--duration 0.05`.
- No-vis output confirmed 400 nodes, 16 fixed nodes, 384 mass nodes, 420 visible coils, 2544 connectors, active count, delta range, force statistics, tip sag, and family counts.

### Replacement Requirements

- API graph must not replace the symbolic force gate with ordinary TSDA behavior.
- Prompts must describe a large tapered lattice and connector-family diagnostics.
- Code records must preserve deterministic connector topology and bounded visible coil replay.
- Repair record targets losing the force gate, random seed, family counts, or visible coil replay.

## Demo 016: single distance-constrained pendulum

Source file: `codex/exudyn_ports/ports/distance_constraint_pendulum.py`
Draft source label: `pychrono_demos/ports/single_distance_constraint_pendulum.py`

### Source Mechanism Read

- One visible bob of `MASS = 2.5` starts at `[LENGTH, 0, 0]`.
- `LENGTH = 0.8`, `STEP = 1e-3`, and gravity is `[0, -9.81, 0]`.
- A `ChLinkDistance` enforces the exact bob-anchor distance.
- The line between anchor and bob is a visual guide; it is not a spring or rod force.
- Useful diagnostics are computed distance, link distance, length error, bob position, velocity, and speed.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/distance_constraint_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/distance_constraint_pendulum_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed `length_error=+1.504e-07` plus bob position and velocity.

### Replacement Requirements

- API graph must use `ChLinkDistance`, not `ChLinkTSDA`.
- Prompts must describe exact fixed-length pendulum behavior.
- Code records must keep visible anchor, bob, and mutable length segment.
- Repair record targets incorrectly using a stiff spring and spring-force diagnostics for an exact-distance pendulum.

## Demo 017: angle-motor controlled double pendulum

Source file: `codex/exudyn_ports/ports/double_pendulum_2d_control.py`
Draft source label: `pychrono_demos/ports/angle_motor_controlled_double_pendulum.py`

### Source Mechanism Read

- Two visible rigid links form a planar controlled double pendulum.
- `LENGTH = 1.0`, `WIDTH = 0.055`, `MASS = 1.0`, `OMEGA = 0.5`, `STEP = 1e-3`.
- The base joint is a `ChLinkMotorRotationAngle` tracking `+0.5*pi*sin(0.5*pi*t)`.
- The middle joint is a second `ChLinkMotorRotationAngle` tracking `-0.5*pi*sin(0.5*pi*t)` as a relative angle.
- This is prescribed angle control, not passive revolute-joint dynamics.
- Useful diagnostics are motor count, absolute angle, relative angle, desired values, angle errors, and tip position.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/controlled_double_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/controlled_double_pendulum_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed two motors, target tracking errors around `1.5e-07`, and tip position.

### Replacement Requirements

- API graph must contain two `ChLinkMotorRotationAngle` links, not passive `ChLinkLockRevolute` joints.
- Prompts must mention absolute and relative sinusoidal motor targets.
- Code records must compute yaw and relative yaw errors against the target functions.
- Repair record targets replacing passive joints with angle motors and adding target-error diagnostics.

## Demo 018: nonlinear user-force spring replay

Source file: `codex/exudyn_ports/ports/cartesian_spring_damper_user_function.py`
Draft source label: `pychrono_demos/ports/cartesian_spring_damper_user_force_replay.py`

### Source Mechanism Read

- One-dimensional replay of a mass point under a nonlinear user-defined force.
- `LENGTH = 0.5`, `MASS = 1.6`, `STIFFNESS = 4000`, `LOAD = 80`, `INITIAL_DISPLACEMENT = -0.08`, and `INITIAL_VELOCITY = 1.0`.
- The source force law is `F_user = 0.5*k*q^2 + 10*sign(v)`.
- The scalar equation is `a = (LOAD - F_user) / MASS`.
- The state is advanced with an explicit midpoint substep of `1e-5`; the PyChrono scene replays the state for visualization.
- The `ChLinkTSDA` is a zero-stiffness visual analogue with coil graphics, not the physical linear spring law.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/cartesian_spring_damper_user_function_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/cartesian_spring_damper_user_function_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed displacement, replayed x, velocity, nonlinear user force, load, total force, and acceleration.

### Replacement Requirements

- API graph must separate visual mechanism from the nonlinear user-force model.
- Prompts must not describe this as an ordinary linear TSDA oscillator.
- Code records must preserve the explicit midpoint scalar integration and visible coil/load/force indicators.
- Repair record targets losing the nonlinear force law, replacing it with ordinary TSDA stiffness, or omitting force-balance diagnostics.

## Demo 019: coordinate spring-friction-limit extension

Source file: `codex/exudyn_ports/ports/coordinate_spring_damper_ext.py`
Draft source label: `pychrono_demos/ports/coordinate_spring_friction_limit_gears.py`

### Source Mechanism Read

- Three visible x-guided slider rows use `ChLinkLockPrismatic` constraints.
- `MASS = 0.5`, `STIFFNESS = 100`, `INITIAL_VELOCITY = 10`, and `STEP = 5e-4`.
- Row 1 applies a regularized friction force with spring and damping terms.
- Row 2 adds a bristle-like internal state with `z_dot = v - 25*abs(v)*z`.
- Row 3 is a symmetric limit-stop row with stops at `x = +/-0.95`.
- Coordinate forces are applied explicitly through `ChLoadBodyForce`.
- `ChLinkTSDA` links are zero-coefficient coil visual analogues, not the sole source of physics.
- Two gear visuals are driven by speed motors with ratio `-1/3`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/coordinate_spring_damper_ext_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/coordinate_spring_damper_ext_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.0005` passed.
- No-vis output confirmed 3 rows, x/v/fx values, bristle state, gear speeds, and `ratio_error` near zero.

### Replacement Requirements

- API graph must preserve all three row types and the gear ratio check.
- Prompts must not collapse the mechanism into a single linear spring-mass oscillator.
- Code records must use `ChLoadContainer` / `ChLoadBodyForce` for coordinate laws and visible coil analogues for readability.
- Repair record targets losing the friction variants, bristle state, limit stops, or gear-ratio diagnostics.

## Demo 020: Newtonian satellite connector-gravity system

Source file: `codex/exudyn_ports/ports/connector_gravity_system.py`
Draft source label: `pychrono_demos/ports/newtonian_satellite_gravity_system.py`

### Source Mechanism Read

- Four satellite states orbit a massive central body.
- `G = 6.6743e-11`, `MASS_STAR = 1e20`, `MASS_SATELLITE = 1e3`.
- Orbit radii are `[2e5, 4e5, 8e5, 1e6]`.
- The physical equation is `a = -G*M*r/|r|^3`; global Chrono gravity is disabled.
- Initial circular speed is `v = sqrt(G*M/r)`.
- The curated version uses RK4 with `STEP = 100` for stable long checks.
- Visible bodies replay the RK4 states with `VIS_SCALE = 1e-6` and orbit guide curves.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/connector_gravity_system_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/connector_gravity_system_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed for validator compatibility.
- Additional `--no-vis --duration 100000 --step 100` run confirmed outer exact error about `7.6e-04` and negative specific-energy range.

### Replacement Requirements

- API graph must describe central-body Newtonian gravity, not uniform `ChSystem` gravity.
- Prompts must mention four radii, RK4 state update, orbit guide curves, and visual scaling.
- Code records must compare the outer satellite against the exact circular solution.
- Repair record targets using uniform gravity or omitting circular-orbit diagnostics.
