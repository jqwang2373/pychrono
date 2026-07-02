# Manual Review - Batch 002

Batch 002 starts from non-ports PyChrono examples so the corpus is not limited to one source folder. Records are accepted only after reading each demo source, writing a mechanism-specific runnable version, reading the generated JSONL entries, and running validator.

Current accepted partial file: `codex/sft_data/manual_review/batch_002_accepted_partial.jsonl`

- Reviewed demos: 20.
- Records: 140.
- Families: 40 `api2nl`, 40 `nl2api`, 40 `nl2code`, 20 `repair`.
- Validator passed: 140 valid, 40 code records compiled, 40 no-vis runs passed, 0 failures.
- Provenance leak check: 0 hits.
- Diversity check: 140 unique user prompts, 140 unique assistant messages, 140 unique think blocks, 40 unique code blocks for 40 code records.
- Manual line review: records 1-140 were read after serialization; the writer script is used only to preserve accepted hand-written records and not as an automatic corpus generator.

## Line-by-Line Acceptance Checklist

| Line | Family | Demo | Acceptance note |
| --- | --- | --- | --- |
| 1 | `api2nl` weak | TSDA pair | Converts the graph into a natural request for comparing built-in and ForceFunctor spring laws. |
| 2 | `api2nl` precise | TSDA pair | Preserves `L0=1.5`, `k=50`, `c=1`, mass 1, zero gravity, and coil visualization. |
| 3 | `nl2api` weak | TSDA pair | API graph includes two bodies, ground anchors, built-in TSDA, ForceFunctor TSDA, and force comparison. |
| 4 | `nl2api` precise | TSDA pair | Parameterized graph exposes lengths, velocities, forces, and `force_delta`. |
| 5 | `nl2code` weak | TSDA pair | Runnable code has `--no-vis`, two visible bodies, two coil springs, and equality diagnostics. |
| 6 | `nl2code` precise | TSDA pair | Runnable code keeps the requested constants and validates force equivalence. |
| 7 | `repair` | TSDA pair | Repair target is realistic: mismatched force formulas or spring drawn as a rod. |
| 8 | `api2nl` weak | Seismic isolation | Converts the graph into a human request about stiff versus isolated structures. |
| 9 | `api2nl` precise | Seismic isolation | Preserves base sine motion, masses, rest length, stiffness/damping values, and diagnostics. |
| 10 | `nl2api` weak | Seismic isolation | API graph includes moving bases, structures, TSDA isolators, and drift validation. |
| 11 | `nl2api` precise | Seismic isolation | Parameterized graph includes `x=A*sin(omega*t)` and velocity derivative. |
| 12 | `nl2code` weak | Seismic isolation | Runnable code updates base position and velocity and reports drift/force. |
| 13 | `nl2code` precise | Seismic isolation | Runnable code keeps exact base input and isolator constants. |
| 14 | `repair` | Seismic isolation | Repair target is base animation without velocity and missing drift checks. |
| 15 | `api2nl` weak | Tuned mass damper | Converts the graph into a natural request for plain tower versus TMD tower. |
| 16 | `api2nl` precise | Tuned mass damper | Preserves tower/absorber masses, initial offset, all TSDA constants, and force diagnostics. |
| 17 | `nl2api` weak | Tuned mass damper | API graph includes anchors, two tower bodies, real absorber body, and three TSDA links. |
| 18 | `nl2api` precise | Tuned mass damper | Parameterized graph exposes tower positions, absorber position, peaks, and forces. |
| 19 | `nl2code` weak | Tuned mass damper | Runnable code has real absorber dynamics, three coil springs, and `--no-vis` diagnostics. |
| 20 | `nl2code` precise | Tuned mass damper | Runnable code keeps exact masses, offsets, stiffness, damping, and rest lengths. |
| 21 | `repair` | Tuned mass damper | Repair target is a visual-only absorber with no tuned spring or force diagnostic. |
| 22 | `api2nl` weak | Momentum transfer | Converts the graph into a natural request for a near-elastic contact row. |
| 23 | `api2nl` precise | Momentum transfer | Preserves radius, spacing, incoming velocity, restitution, friction, solver, and diagnostics. |
| 24 | `nl2api` weak | Momentum transfer | API graph includes Bullet contact, restitution material, seven spheres, and validation metrics. |
| 25 | `nl2api` precise | Momentum transfer | Parameterized graph exposes velocity list, `x_range`, `contact_count`, and `momentum_delta`. |
| 26 | `nl2code` weak | Momentum transfer | Runnable code uses collision-enabled spheres and no-vis velocity/momentum diagnostics. |
| 27 | `nl2code` precise | Momentum transfer | Runnable code keeps exact row geometry, contact constants, and time step. |
| 28 | `repair` | Momentum transfer | Repair target is disabled collision and an immobile last sphere. |
| 29 | `api2nl` weak | Prismatic force | Converts the graph into a human request for joint-force versus body-force sliders. |
| 30 | `api2nl` precise | Prismatic force | Preserves mass, start position, sine force, rail orientation, and analytic diagnostics. |
| 31 | `nl2api` weak | Prismatic force | API graph includes ground rails, two sliders, two prismatic joints, ForceZ, and ChForce. |
| 32 | `nl2api` precise | Prismatic force | Parameterized graph exposes same-force path, x/v deltas, and analytic residuals. |
| 33 | `nl2code` weak | Prismatic force | Runnable code compares link actuator and body force with `--no-vis` x/v checks. |
| 34 | `nl2code` precise | Prismatic force | Runnable code keeps exact force, mass, start position, and time-step constants. |
| 35 | `repair` | Prismatic force | Repair target is inactive joint ForceZ and missing proof that both sliders match. |
| 36 | `api2nl` weak | Slider crank | Converts the graph into a natural request for a visible crank-rod-piston demo. |
| 37 | `api2nl` precise | Slider crank | Preserves crank center, radius, rod length, motor speed, joints, and no-vis residual. |
| 38 | `nl2api` weak | Slider crank | API graph includes truss, crank, rod, piston, speed motor, revolutes, and prismatic guide. |
| 39 | `nl2api` precise | Slider crank | Parameterized graph exposes theta, piston x/v, travel range, and analytic residual. |
| 40 | `nl2code` weak | Slider crank | Runnable code has visible linkage bodies and a headless piston travel check. |
| 41 | `nl2code` precise | Slider crank | Runnable code keeps requested geometry, speed, constraints, and diagnostic equation. |
| 42 | `repair` | Slider crank | Repair target is a missing piston prismatic guide in an otherwise motorized linkage. |
| 43 | `api2nl` weak | Universal joint | Converts the graph into a natural request for bent-shaft speed transfer. |
| 44 | `api2nl` precise | Universal joint | Preserves shaft half-length, bend angle, ramp motor speed, and speed-ratio diagnostics. |
| 45 | `nl2api` weak | Universal joint | API graph includes input motor, output cylindrical support, and central universal joint. |
| 46 | `nl2api` precise | Universal joint | Parameterized graph exposes local shaft angular velocities and output/input ratio. |
| 47 | `nl2code` weak | Universal joint | Runnable code uses real `ChLinkUniversal` and no-vis ratio diagnostics. |
| 48 | `nl2code` precise | Universal joint | Runnable code keeps exact bend angle, shaft length, ramp speed, and support links. |
| 49 | `repair` | Universal joint | Repair target is visual-only bent shafts with no universal joint or speed check. |
| 50 | `api2nl` weak | Planar spring | Converts the graph into a natural request for planar constraint plus real TSDA spring. |
| 51 | `api2nl` precise | Planar spring | Preserves body pose, planar constraint, spring anchor, k/c/L0, and coil visual. |
| 52 | `nl2api` weak | Planar spring | API graph includes fixed plate, dynamic box, planar link, TSDA, and diagnostics. |
| 53 | `nl2api` precise | Planar spring | Parameterized graph exposes plane error, spring length/force, xy speed, and omega. |
| 54 | `nl2code` weak | Planar spring | Runnable code uses real `ChLinkLockPlanar`, real `ChLinkTSDA`, and coil visual. |
| 55 | `nl2code` precise | Planar spring | Runnable code keeps exact geometry, spring constants, and no-vis plane/spring checks. |
| 56 | `repair` | Planar spring | Repair target is visual-only spring line and missing xy-plane constraint. |
| 57 | `api2nl` weak | Rotational spring | Converts the graph into a natural request for tilted-axis RSDA behavior. |
| 58 | `api2nl` precise | Rotational spring | Preserves k/c/rest angle, tilted joint frame, initial speed, and torque residual checks. |
| 59 | `nl2api` weak | Rotational spring | API graph includes revolute axis, `ChLinkRSDA`, `TorqueFunctor`, and rot-spring visual. |
| 60 | `nl2api` precise | Rotational spring | Parameterized graph exposes RSDA angle, relative speed, torque, expected torque, and peaks. |
| 61 | `nl2code` weak | Rotational spring | Runnable code keeps the Python torque functor alive and validates `torque_error`. |
| 62 | `nl2code` precise | Rotational spring | Runnable code keeps exact joint frame, k/c/rest constants, and initial angular velocity. |
| 63 | `repair` | Rotational spring | Repair target is decorative spring or garbage-collected torque functor causing bad RSDA behavior. |
| 64 | `api2nl` weak | Revolute limits | Converts the graph into a natural request for a pendulum stopped by revolute angle limits. |
| 65 | `api2nl` precise | Revolute limits | Preserves gravity, 1 kg pendulum, x=1.5 start, and Rz bounds 0 to 0.75*pi. |
| 66 | `nl2api` weak | Revolute limits | API graph includes `ChLinkLockRevolute`, active `LimitRz`, stop rays, and violation metrics. |
| 67 | `nl2api` precise | Revolute limits | Parameterized graph exposes angle, angular speed, margins, observed range, and violation. |
| 68 | `nl2code` weak | Revolute limits | Runnable code uses real active Rz limits and reports no-vis angle bounds. |
| 69 | `nl2code` precise | Revolute limits | Runnable code keeps exact gravity, angle limits, time step, and stop-ray visualization. |
| 70 | `repair` | Revolute limits | Repair target is drawn stop lines without active `LimitRz` constraints. |
| 71 | `api2nl` weak | Single pendulum | Converts the graph into a natural request for one visible rod pinned to ground. |
| 72 | `api2nl` precise | Single pendulum | Preserves gravity, rod mass/length, COM, pivot frame, and endpoint pivot diagnostics. |
| 73 | `nl2api` weak | Single pendulum | API graph includes ground, one `ChBody` rod, cylinder visual, and ground revolute. |
| 74 | `nl2api` precise | Single pendulum | Parameterized graph exposes angle, omega, COM state, pivot error, and y range. |
| 75 | `nl2code` weak | Single pendulum | Runnable code validates the local rod endpoint against the ground pivot. |
| 76 | `nl2code` precise | Single pendulum | Runnable code keeps exact geometry, gravity, time step, and no-vis pivot checks. |
| 77 | `repair` | Single pendulum | Repair target is missing endpoint-based pivot constraint validation. |
| 78 | `api2nl` weak | Double pendulum | Converts the graph into a natural request for two visible rods and two revolute joints. |
| 79 | `api2nl` precise | Double pendulum | Preserves two COMs, two pivots, rod lengths, gravity, and endpoint-error checks. |
| 80 | `nl2api` weak | Double pendulum | API graph includes ground, upper/lower rods, and two `ChLinkLockRevolute` constraints. |
| 81 | `nl2api` precise | Double pendulum | Parameterized graph exposes two angles, angular velocities, two joint errors, and lower travel. |
| 82 | `nl2code` weak | Double pendulum | Runnable code validates both ground and inter-rod revolute endpoint errors. |
| 83 | `nl2code` precise | Double pendulum | Runnable code keeps exact masses, COMs, pivots, rod visuals, and time step. |
| 84 | `repair` | Double pendulum | Repair target is a second rod visually placed but not actually pinned to the first rod. |
| 85 | `api2nl` weak | Bushing load | Converts the graph into a natural request for a flexible bushing loaded by a hanging block. |
| 86 | `api2nl` precise | Bushing load | Preserves 50 kg load, bushing frame, 6x6 stiffness/damping matrices, and diagnostics. |
| 87 | `nl2api` weak | Bushing load | API graph includes support, cylinder, hanging weight, `ChLinkDistance`, and `ChLinkBushing`. |
| 88 | `nl2api` precise | Bushing load | Parameterized graph exposes link error, bushing force, cylinder deflection, and static scale. |
| 89 | `nl2code` weak | Bushing load | Runnable code fills `ChMatrix66d`, updates line visual, and prints no-vis bushing checks. |
| 90 | `nl2code` precise | Bushing load | Runnable code keeps exact k/c values, 50 kg mass, bushing frame, and dt=0.005. |
| 91 | `repair` | Bushing load | Repair target is visual-only tether or unfilled bushing stiffness/damping matrices. |
| 92 | `api2nl` weak | Friction rows | Converts the graph into a natural request for rolling and spinning friction comparison rows. |
| 93 | `api2nl` precise | Friction rows | Preserves sphere count, radius, coefficient ranges, initial speeds, Bullet/APGD, and diagnostics. |
| 94 | `nl2api` weak | Friction rows | API graph includes fixed floor, rolling row, spinning row, and per-sphere materials. |
| 95 | `nl2api` precise | Friction rows | Parameterized graph exposes first/last row speeds, x range, average drops, and coefficient ranges. |
| 96 | `nl2code` weak | Friction rows | Runnable code assigns distinct rolling/spinning friction coefficients per sphere. |
| 97 | `nl2code` precise | Friction rows | Runnable code keeps exact material formulas, initial velocities, solver, and no-vis speed drops. |
| 98 | `repair` | Friction rows | Repair target is all spheres sharing one material so coefficients do not vary. |
| 99 | `api2nl` weak | Gear constraints | Converts the graph into a natural request for motorized epicyclic and bevel gear constraints. |
| 100 | `api2nl` precise | Gear constraints | Preserves radii, motor speed, gear ratios, epicyclic setting, and no-vis residual diagnostics. |
| 101 | `nl2api` weak | Gear constraints | API graph includes truss, carrier, visible gears, motor, revolutes, and gear links. |
| 102 | `nl2api` precise | Gear constraints | Parameterized graph exposes A/B, B/C, and A/D ratios plus angular-speed diagnostics. |
| 103 | `nl2code` weak | Gear constraints | Runnable code uses stable `ChLinkLockGear` constraints instead of tooth collision. |
| 104 | `nl2code` precise | Gear constraints | Runnable code keeps exact radii, ratios, motor speed, timestep, and constraint norms. |
| 105 | `repair` | Gear constraints | Repair target is visual gears or tooth collision without real gear-ratio constraints. |
| 106 | `api2nl` weak | NSC collision mixer | Converts the graph into a natural request for a rotating-paddle collision container. |
| 107 | `api2nl` precise | NSC collision mixer | Preserves Bullet NSC contact, gravity, PSOR iterations, item count, motor speed, and diagnostics. |
| 108 | `nl2api` weak | NSC collision mixer | API graph includes fixed container, motorized mixer, deterministic falling items, and contact checks. |
| 109 | `nl2api` precise | NSC collision mixer | Parameterized graph exposes material friction, item count, `max_contacts`, height, and speed checks. |
| 110 | `nl2code` weak | NSC collision mixer | Runnable code sets gravity and collision so items actually move and contact. |
| 111 | `nl2code` precise | NSC collision mixer | Runnable code keeps exact solver, motor, gravity, item counts, and no-vis diagnostics. |
| 112 | `repair` | NSC collision mixer | Repair target is visible bodies with missing gravity/collision or no reliable contact diagnostics. |
| 113 | `api2nl` weak | AuxRef pendulum | Converts the graph into a natural request for comparing ChBody and ChBodyAuxRef pendulums. |
| 114 | `api2nl` precise | AuxRef pendulum | Preserves rod length, mass, inertia, COM offset, pivots, gravity, and diagnostics. |
| 115 | `nl2api` weak | AuxRef pendulum | API graph includes ground, ordinary body, auxiliary-reference body, and revolute joints. |
| 116 | `nl2api` precise | AuxRef pendulum | Parameterized graph exposes FrameCOMToRef, FrameRefToAbs, pivot errors, and COM delta. |
| 117 | `nl2code` weak | AuxRef pendulum | Runnable code demonstrates reference-frame-at-pin behavior with no-vis checks. |
| 118 | `nl2code` precise | AuxRef pendulum | Runnable code keeps exact pivots, mass, inertia, and timestep. |
| 119 | `repair` | AuxRef pendulum | Repair target is treating ChBodyAuxRef `SetPos` like a centroidal ChBody. |
| 120 | `api2nl` weak | Imposed motion | Converts the graph into a natural request for prescribed body motion and streamed setpoints. |
| 121 | `api2nl` precise | Imposed motion | Preserves XYZ sine functions, axis rotation, B-spline path, circular setpoint, and residual checks. |
| 122 | `nl2api` weak | Imposed motion | API graph includes three `ChLinkMotionImposed` bodies and their function types. |
| 123 | `nl2api` precise | Imposed motion | Parameterized graph exposes command samples, setpoint update order, and constraint residuals. |
| 124 | `nl2code` weak | Imposed motion | Runnable code validates imposed motion with link residuals instead of naive COM errors. |
| 125 | `nl2code` precise | Imposed motion | Runnable code keeps exact amplitudes, setpoint formula, timestep, and path visual. |
| 126 | `repair` | Imposed motion | Repair target is start-up jumps and wrong `base+function` COM validation. |
| 127 | `api2nl` weak | Motor gallery | Converts the graph into a natural request for comparing prescribed motor APIs. |
| 128 | `api2nl` precise | Motor gallery | Preserves four motor classes, command functions, linear frame orientation, and state checks. |
| 129 | `nl2api` weak | Motor gallery | API graph includes rotational and linear mini-mechanisms with state/function diagnostics. |
| 130 | `nl2api` precise | Motor gallery | Parameterized graph exposes speed, angle, position, velocity, and maximum errors. |
| 131 | `nl2code` weak | Motor gallery | Runnable code compares motor internal states against ChFunction values. |
| 132 | `nl2code` precise | Motor gallery | Runnable code keeps exact functions, axes, and timestep. |
| 133 | `repair` | Motor gallery | Repair target is wrong linear motor axis and weak body-position-only checks. |
| 134 | `api2nl` weak | Shaking table | Converts the graph into a natural request for a brick stack on an imposed-motion table. |
| 135 | `api2nl` precise | Shaking table | Preserves brick count/sizes, sine motion, contact settings, solver iterations, and diagnostics. |
| 136 | `nl2api` weak | Shaking table | API graph includes floor, table, bricks, `ChLinkLockLock`, and sine motion functions. |
| 137 | `nl2api` precise | Shaking table | Parameterized graph exposes table command, contacts, top-brick motion, and max table displacement. |
| 138 | `nl2code` weak | Shaking table | Runnable code uses a physical constrained table, not a visual-only animation. |
| 139 | `nl2code` precise | Shaking table | Runnable code keeps exact sizes, amplitudes, frequency, solver iterations, and timestep. |
| 140 | `repair` | Shaking table | Repair target is animated table visuals that do not drive contact physics. |

## Demo 021: paired TSDA built-in versus ForceFunctor demo

Source file: `mbs/misc/spring.py`
Draft source label: `pychrono_demos/mbs/misc/tsda_builtin_vs_force_functor.py`

### Source Mechanism Read

- Two bodies are suspended side by side from fixed ground anchor points.
- Both bodies are in zero gravity and start at y = -3.
- The left link is a `ChLinkTSDA` using built-in spring and damping coefficients.
- The right link is a `ChLinkTSDA` using a custom `ForceFunctor`.
- Both use the same linear law `F = -k*(length-L0) - c*v`.
- `REST_LENGTH = 1.5`, `SPRING_COEF = 50`, `DAMPING_COEF = 1`, and body mass is 1.
- Both springs must be visible as coils, not rods.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/stock_tsda_pair_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/stock_tsda_pair_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- No-vis output confirmed equal lengths, velocities, and forces with `force_delta=+0.000e+00`.

### Replacement Requirements

- API graph must distinguish built-in TSDA coefficients from the custom `ForceFunctor` path.
- Prompts must mention that both force laws are intentionally equivalent.
- Code records must keep coil visuals on both springs.
- Repair record targets mismatched formulas or rod-like spring visualization.

## Demo 022: seismic isolation stiffness-damping comparison

Source file: `codex/meaningful_demos/seismic_isolation.py`
Draft source label: `pychrono_demos/meaningful/seismic_isolation.py`

### Source Mechanism Read

- Two structure rows receive identical sinusoidal base motion.
- Base motion is `x_base = AMP*sin(2*pi*FREQ*t)`.
- `AMP = 0.35`, `FREQ = 1.15`, `ANCHOR_LENGTH = 0.75`, `STEP = 1e-3`.
- Both structures have mass 10.
- The stiff row uses `k=700`, `c=7`.
- The isolated row uses `k=75`, `c=18`.
- Both isolators are `ChLinkTSDA` coil springs between moving base and structure.
- Correct base motion must set both position and velocity before stepping.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/seismic_isolation_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/seismic_isolation_records.jsonl`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed.
- Additional `--no-vis --duration 0.5 --step 0.001` check showed lower isolated peak drift than stiff peak drift: `peak_drift=(0.533253,0.359313)`.

### Replacement Requirements

- API graph must include the sinusoidal base equation and its velocity derivative.
- Prompts must distinguish stiff force transfer from softer damped isolation.
- Code records must report current drift, peak drift, spring lengths, and spring forces.
- Repair record targets visual-only base animation without velocity and missing drift diagnostics.

## Demo 023: tuned mass damper comparison

Source file: `codex/meaningful_demos/tuned_mass_damper.py`
Draft source label: `pychrono_demos/meaningful/tuned_mass_damper.py`

### Source Mechanism Read

- Two tower bodies start from the same horizontal displacement, `x = 0.65`.
- The plain tower and TMD tower each have mass 20.
- The absorber is a real dynamic body with mass 2, not only a visual marker.
- Fixed anchors are placed at x = -0.9 with z offsets for the two rows.
- Both tower-anchor links use `ChLinkTSDA` with `k=85`, `c=0.9`, and `L0=0.9`.
- The absorber-to-tower tuned link uses `ChLinkTSDA` with `k=8.5`, `c=1.6`, and `L0=0.40`.
- Gravity is disabled for a horizontal vibration comparison.
- All three spring-damper links must be visible as coil springs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/tuned_mass_damper_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/tuned_mass_damper_records.jsonl`.
- Records 15-21 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 plain_x=+0.646484 tmd_tower_x=+0.646488 absorber_x=+0.649952 peak=(0.650000,0.650000,0.650000) anchor_forces=(-54.827148,-54.827809) tmd_force=-0.236556`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 plain_x=+0.335937 tmd_tower_x=+0.340746 absorber_x=+0.598955 peak=(0.650000,0.650000,0.650000) anchor_forces=(-27.531755,-27.964342) tmd_force=-1.977977`

### Replacement Requirements

- API graph must include two anchor TSDA links plus the absorber-to-tower TSDA link.
- Prompts must distinguish the plain tower from the tower with a real absorber mass.
- Code records must report `plain_x`, `tmd_tower_x`, `absorber_x`, peaks, anchor spring forces, and `tmd_force`.
- Repair record targets a visual-only absorber box or a missing absorber force diagnostic.

## Demo 024: nearly elastic momentum transfer row

Source file: `codex/meaningful_demos/momentum_transfer.py`
Draft source label: `pychrono_demos/meaningful/momentum_transfer.py`

### Source Mechanism Read

- One incoming sphere starts at `x=-2.4` with `vx=4.0`.
- Six target spheres start at rest in a row.
- Sphere radius is `R=0.35` and spacing is `2.02*R`.
- The shared `ChContactMaterialNSC` uses restitution `0.92` and friction `0`.
- Bullet collision and PSOR solver settings are part of the stable contact setup.
- Gravity is disabled so the row demonstrates horizontal contact momentum transfer.
- The rail is fixed visual reference geometry only; the spheres must provide the physical collision.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/momentum_transfer_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/momentum_transfer_records.jsonl`.
- Records 22-28 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.0008` passed:
  `t=0.0500 sphere_count=7 contact_count=5 restitution=0.92 vx=(+4.0000,+0.0000,+0.0000,+0.0000,+0.0000,+0.0000,+0.0000) x_range=(-2.2000,+3.5350) incoming_vx=+4.0000 last_vx=+0.0000 momentum_delta=-8.8818e-16`
- Additional `--no-vis --duration 1.2 --step 0.0008` passed:
  `t=1.2000 sphere_count=7 contact_count=5 restitution=0.92 vx=(+0.1600,+0.1536,+0.1475,+0.1416,+0.1359,+0.1305,+3.1310) x_range=(-0.5768,+5.9371) incoming_vx=+0.1600 last_vx=+3.1310 momentum_delta=-1.3323e-15`

### Replacement Requirements

- API graph must include collision-enabled spheres, a shared contact material, Bullet collision, and PSOR solver settings.
- Prompts must mention near-elastic momentum transfer to the far sphere.
- Code records must report velocity list, `contact_count`, `last_vx`, `x_range`, and `momentum_delta`.
- Repair record targets disabled collision or an immobile last sphere despite visual contact geometry.

## Demo 025: prismatic slider force-actuation comparison

Source file: `mbs/misc/prismatic_force.py`
Draft source label: `pychrono_demos/mbs/misc/prismatic_force.py`

### Source Mechanism Read

- Two slider bodies start at `x=-4` on two parallel rails at `z=-1` and `z=+1`.
- Both sliders have mass 1 and are constrained by `ChLinkLockPrismatic`.
- The prismatic frames use `QuatFromAngleY(pi/2)` so the joint local Z direction corresponds to global X motion.
- The red slider is actuated through `prismatic1.ForceZ()` with a sine modulation.
- The blue slider receives the same sine function through a body-level `ChForce`.
- Force input is `F(t)=4*sin(2*pi*1*t)`.
- Gravity is disabled in the source even though the header mentions negative-Y gravity.
- Useful validation is equality between the two force paths plus the analytic integral of the sine force.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/prismatic_force_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/prismatic_force_records.jsonl`.
- Records 29-35 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 force=+1.236068 link_x=-3.999479 body_x=-3.999479 x_delta=+0.000e+00 link_vx=+0.030540 body_vx=+0.030540 vx_delta=+0.000e+00 analytic_x=-3.999479 analytic_vx=+0.031158 analytic_error=(-2.077e-07,-6.181e-04)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 force=+0.000000 link_x=-3.681691 body_x=-3.681691 x_delta=+0.000e+00 link_vx=+1.273235 body_vx=+1.273235 vx_delta=+0.000e+00 analytic_x=-3.681690 analytic_vx=+1.273240 analytic_error=(-1.047e-06,-4.189e-06)`

### Replacement Requirements

- API graph must distinguish the joint-level `ForceZ` actuator from the body-level `ChForce` path.
- Prompts must mention that the point is an equivalent-force comparison, not two unrelated sliders.
- Code records must keep visible rail and slider bodies and print x/v deltas plus analytic x/v errors.
- Repair record targets inactive `ForceZ`, mismatched force functions, or missing no-vis equivalence checks.

## Demo 026: constant-speed slider-crank mechanism

Source file: `mbs/slider_crank/SliderCrank.py`
Draft source label: `pychrono_demos/mbs/slider_crank/slider_crank.py`

### Source Mechanism Read

- The mechanism has four rigid bodies: fixed truss, crank, connecting rod, and piston.
- Crank center is `(-1, 0.5, 0)`.
- Crank radius is `0.4`, crank thickness is `0.1`, and rod length is `1.5`.
- The crank is driven by `ChLinkMotorRotationSpeed` at `pi rad/s`.
- The crank pin and wrist pin are `ChLinkLockRevolute` joints.
- The piston is constrained to the truss by `ChLinkLockPrismatic`.
- The original demo stores motor angle, piston position, and piston speed for plotting.
- Useful no-vis validation is the closed-form slider-crank position:
  `x=xc+r*cos(theta)+sqrt(L^2-r^2*sin(theta)^2)`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/slider_crank_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/slider_crank_records.jsonl`.
- Records 36-42 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 crank_angle=+0.157080 piston_x=+0.893772 piston_vx=-0.245952 travel=(+0.893772,+0.900000) expected_x=+0.893770 kinematic_error=+2.452e-06 motor_speed=+3.141593`
- Additional `--no-vis --duration 1.0 --step 0.001` passed:
  `t=1.0000 crank_angle=+3.141593 piston_x=+0.099999 piston_vx=-0.001448 travel=(+0.099999,+0.900000) expected_x=+0.100000 kinematic_error=-1.448e-06 motor_speed=+3.141593`

### Replacement Requirements

- API graph must include the motorized crank, two revolute joints, and the piston prismatic guide.
- Prompts must ask for a real slider-crank mechanism, not a manually animated visual.
- Code records must report crank angle, piston x/v, travel range, expected x, kinematic error, and motor speed.
- Repair record targets a missing piston guide or a visual-only piston that is not constrained to slide.

## Demo 027: bent universal-joint shaft speed transfer

Source file: `mbs/universal_joint/universal_joint_simulation.py`
Draft source label: `pychrono_demos/mbs/universal_joint/universal_joint_simulation.py`

### Source Mechanism Read

- Two shafts have half-length `hl=2`.
- The output shaft is bent by `angle=pi/6` about the global X axis.
- Gravity is disabled.
- The input shaft is driven by `ChLinkMotorRotationAngle` with `ChFunctionRamp(0,1)`.
- The output shaft is held by `ChLinkLockCylindrical`.
- The two shafts meet at the center through `ChLinkUniversal`.
- The source prints local z angular velocities for both shafts.
- Useful no-vis validation is output/input local angular-speed ratio as the universal joint phase changes.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/universal_joint_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/universal_joint_records.jsonl`.
- Records 43-49 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 input_angle=+0.050000 bend_angle=+0.523599 omega1_z=-1.000000 omega2_z=-0.866556 ratio=+0.866556 expected_ratio=+0.866746 ratio_error=-1.909e-04`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 input_angle=+0.500000 bend_angle=+0.523599 omega1_z=-1.000000 omega2_z=-0.918720 ratio=+0.918720 expected_ratio=+0.932377 ratio_error=-1.366e-02`
- Additional `--no-vis --duration 1.0 --step 0.001` passed:
  `t=1.0000 input_angle=+1.000000 bend_angle=+0.523599 omega1_z=-1.000000 omega2_z=-1.052157 ratio=+1.052157 expected_ratio=+1.070429 ratio_error=-1.827e-02`

### Replacement Requirements

- API graph must include `ChLinkMotorRotationAngle`, `ChLinkLockCylindrical`, and `ChLinkUniversal`.
- Prompts must describe a bent shaft coupling, not a simple coaxial motor.
- Code records must report input angle, bend angle, local shaft angular velocities, speed ratio, expected ratio, and ratio error.
- Repair record targets visual-only shafts without an actual universal joint or speed-transfer diagnostic.

## Demo 028: planar-constrained body with TSDA spring

Source file: `mbs/sliding_body_plannar_constraints/sliding_body_plannar_constraint.py`
Draft source label: `pychrono_demos/mbs/sliding_body_plannar_constraints/sliding_body_plannar_constraint.py`

### Source Mechanism Read

- The system uses zero gravity.
- The ground is a fixed `ChBodyEasyBox` plate.
- The orange sliding body is a `0.5 x 0.5 x 0.5` box initially at `(-1.25, -0.75, 0.1)`.
- The body starts with local angular velocity `(0.1, 0.1, 0.1)`.
- `ChLinkLockPlanar` constrains the body to move and rotate in the x-y plane.
- `ChLinkTSDA` connects ground anchor `(0,0,2)` to the body center.
- Spring constants are `k=100`, `c=5`, and `L0=1.9`.
- The spring must be rendered with `ChVisualShapeSpring`, not as a rod or line-only visual.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/planar_spring_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/planar_spring_records.jsonl`.
- Records 50-56 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.005` passed:
  `t=0.0500 pos=(-1.222456,-0.733474,+0.100000) xy_speed=+1.146743 omega=(-0.000000,-0.000000,+0.100000) spring_length=+2.375370 spring_force=-44.095806 max_plane_error=+8.327e-17 max_spring_force=+49.075366`
- Additional `--no-vis --duration 0.5 --step 0.005` passed:
  `t=0.5000 pos=(+0.058199,+0.034919,+0.100007) xy_speed=+3.820676 omega=(+0.000000,+0.000000,+0.100000) spring_length=+1.901205 spring_force=-0.799211 max_plane_error=+7.875e-06 max_spring_force=+49.075366`
- Additional `--no-vis --duration 1.0 --step 0.005` passed:
  `t=1.0000 pos=(+1.054103,+0.632462,+0.101727) xy_speed=+0.914334 omega=(+0.000000,-0.000000,+0.100000) spring_length=+2.261544 spring_force=-33.691416 max_plane_error=+1.987e-03 max_spring_force=+49.075366`

### Replacement Requirements

- API graph must include the fixed plate, dynamic box, `ChLinkLockPlanar`, and real `ChLinkTSDA`.
- Prompts must make clear the spring is a physical spring-damper with a coil visual.
- Code records must report position, xy speed, local angular velocity, spring length, spring force, max plane error, and max spring force.
- Repair record targets missing planar constraint or a visual-only spring that is not a real `ChLinkTSDA`.

## Demo 029: tilted-axis rotational spring damper

Source file: `mbs/misc/rot_spring.py`
Draft source label: `pychrono_demos/mbs/misc/rot_spring.py`

### Source Mechanism Read

- The source demonstrates `ChLinkRSDA`.
- The rotational spring law is implemented with a Python `TorqueFunctor`.
- Constants are `spring_coef=40`, `damping_coef=2`, and `rest_angle=pi/6`.
- Gravity is disabled.
- The revolute joint frame is at `(1,0,0)` and tilted by `QuatFromAngleX(pi/6)`.
- The pendulum body COM is offset `1.5 m` from the joint.
- Initial angular speed is `5 rad/s` along the tilted joint axis, with matching COM velocity.
- The physical rotational spring-damper is visualized with `ChVisualShapeRotSpring`.
- Python functor lifetime matters: the registered torque functor must be retained while the simulation runs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/rot_spring_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/rot_spring_records.jsonl`.
- Records 57-63 were manually read after JSONL serialization.
- Initial run exposed a bug where the torque functor object was not retained and the script crashed; the curated code now keeps it alive in the build dictionary.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 angle=-0.236740 rest_angle=+0.523599 axis_speed=-4.458934 torque=+39.331405 expected_torque=+39.331405 torque_error=+0.000e+00 peak_angle=+0.236740 peak_torque=+39.331405 body_pos=(+2.458176,+0.304672,+0.175903)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 angle=-0.642543 rest_angle=+0.523599 axis_speed=+2.674809 torque=+41.296046 expected_torque=+41.296046 torque_error=+0.000e+00 peak_angle=+0.886605 peak_torque=+57.305087 body_pos=(+2.200866,+0.778429,+0.449426)`

### Replacement Requirements

- API graph must include `ChLinkLockRevolute`, `ChLinkRSDA`, `TorqueFunctor`, and `ChVisualShapeRotSpring`.
- Prompts must distinguish a rotational spring from a linear TSDA spring or decorative coil.
- Code records must retain the Python torque functor and report angle, RSDA velocity, torque, expected torque, torque error, peak angle, and peak torque.
- Repair record targets missing `ChLinkRSDA`, decorative-only spring visuals, or functor lifetime errors.

## Demo 030: revolute pendulum with Rz angle limits

Source file: `mbs/misc/rev_limits.py`
Draft source label: `pychrono_demos/mbs/misc/rev_limits.py`

### Source Mechanism Read

- The source demonstrates angle limits on `ChLinkLockRevolute`.
- A fixed ground support carries the revolute bearing visual.
- A 1 kg pendulum starts horizontal at `x=1.5`.
- The Rz limit is activated with `rev.LimitRz().SetActive(True)`.
- Lower and upper bounds are `min_angle=0` and `max_angle=0.75*pi`.
- Stop rays are drawn in visualization for inspection; they are not physical constraints by themselves.
- The curated version sets gravity explicitly to `(0,-9.81,0)` to make the pendulum hit the limited sector predictably.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/revolute_limits_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/revolute_limits_records.jsonl`.
- Records 64-70 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 angle=+0.005773 omega_z=-0.226384 limits=(+0.000000,+2.356194) margins=(+0.005773,+2.350422) range_seen=(-0.000000,+0.005773) pos=(+1.499975,-0.008659) limit_violation=+0.000e+00`
- Additional `--no-vis --duration 1.5 --step 0.001` passed:
  `t=1.5000 angle=+2.165087 omega_z=+1.324311 limits=(+0.000000,+2.356194) margins=(+2.165087,+0.191107) range_seen=(-0.000000,+2.356194) pos=(-0.839882,-1.242819) limit_violation=+3.908e-11`

### Replacement Requirements

- API graph must use `ChLinkLockRevolute` and active `LimitRz`; visual stop rays alone are not acceptable.
- Prompts must mention hard angular stops and no-vis violation checks.
- Code records must report angle, angular speed, margins to both limits, observed angle range, position, and limit violation.
- Repair record targets demos that draw stop lines but forget to activate `LimitRz`.

## Demo 031: single revolute pendulum

Source file: `mbs/single_pendulum/SinglePendulum.py`
Draft source label: `pychrono_demos/mbs/single_pendulum/single_pendulum.py`

### Source Mechanism Read

- The system uses gravity `(0,-9.81,0)`.
- Ground is fixed and has a bearing visual at `(0,0,1)`.
- The pendulum is a `ChBody` with mass 1 and inertia `(0.2,1,1)`.
- The rod COM starts at `(1,0,1)`, initially horizontal.
- The rod visual is a cylinder of length 2 rotated to align with local X.
- A `ChLinkLockRevolute` connects ground and the pendulum at `(0,0,1)`.
- Useful no-vis validation is endpoint based: transform the rod's local `(-L/2,0,0)` point and compare it with the pivot.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/single_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/single_pendulum_records.jsonl`.
- Records 71-77 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 angle=+0.006254 omega_z=-0.245249 pos=(+0.999980,-0.006254,+1.000000) vel=(-0.001502,-0.245244) pivot_error=+3.007e-08 max_pivot_error=+3.007e-08 y_range=(-0.006009,+0.000000) energy_proxy=-0.031276 energy_drift=-3.128e-02`
- Additional `--no-vis --duration 1.0 --step 0.001` passed:
  `t=1.0000 angle=+2.071449 omega_z=-2.934773 pos=(-0.480000,-0.877273,+1.000000) vel=(-2.576659,+1.404917) pivot_error=+4.306e-06 max_pivot_error=+4.905e-06 y_range=(-1.000004,+0.000000) energy_proxy=-4.299571 energy_drift=-4.300e+00`

### Replacement Requirements

- API graph must include fixed ground, a real `ChBody` rod, a cylinder visual attached to the body, and `ChLinkLockRevolute`.
- Prompts must request a rigid-body pendulum, not a point-mass plot.
- Code records must report angle, angular speed, COM position/velocity, pivot endpoint error, maximum pivot error, vertical range, and an energy proxy.
- Repair record targets scripts that do not validate the rod endpoint against the ground pivot.

## Demo 032: two-link double revolute pendulum

Source file: `mbs/double_pendulum/double-pendulum.py`
Draft source label: `pychrono_demos/mbs/double_pendulum/double_pendulum.py`

### Source Mechanism Read

- The system uses gravity `(0,-9.81,0)`.
- Ground is fixed and has a bearing visual at `(0,0,1)`.
- The upper pendulum is a 1 kg `ChBody` with COM at `(1,0,1)`.
- The lower pendulum is a 1 kg `ChBody` with COM at `(3,0,1)`.
- Both rods use length-2 cylinder visuals aligned with local X.
- The first `ChLinkLockRevolute` connects ground to the upper rod at `(0,0,1)`.
- The second `ChLinkLockRevolute` connects upper and lower rods at `(2,0,1)`.
- Useful no-vis validation checks both transformed endpoints: upper local `-L/2` to ground pivot, and upper local `+L/2` to lower local `-L/2`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/double_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/double_pendulum_records.jsonl`.
- Records 78-84 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 angle1=+0.006254 angle2=+0.000000 upper_pos=(+0.999980,-0.006254) lower_pos=(+2.999961,-0.012508) omega=(-0.245246,-0.000008) joint_errors=(+3.007e-08,+3.007e-08) max_joint_errors=(+3.007e-08,+3.007e-08) min_lower_y=-0.012017 energy_proxy=-0.033682 energy_drift=-3.368e-02`
- Additional `--no-vis --duration 1.0 --step 0.001` passed:
  `t=1.0000 angle1=+1.638810 angle2=+1.356037 upper_pos=(-0.067962,-0.997689) lower_pos=(+0.077191,-2.972416) omega=(-1.306073,-4.695926) joint_errors=(+8.529e-07,+1.185e-05) max_joint_errors=(+2.861e-06,+1.185e-05) min_lower_y=-2.971580 energy_proxy=-11.882506 energy_drift=-1.188e+01`

### Replacement Requirements

- API graph must include ground, two dynamic rod bodies, and two real `ChLinkLockRevolute` constraints.
- Prompts must distinguish the ground joint from the inter-rod joint.
- Code records must report two angles, COM states, angular velocities, both joint endpoint errors, max joint errors, lower-rod travel, and an energy proxy.
- Repair record targets scripts where the lower rod is visually placed but not actually pinned to the upper rod.

## Demo 033: elastic bushing with hanging load

Source file: `mbs/misc/link_bushing.py`
Draft source label: `pychrono_demos/mbs/misc/link_bushing.py`

### Source Mechanism Read

- The source creates a fixed cube support.
- A cylinder is connected to the cube by `ChLinkBushing`.
- A green weight is connected to the cylinder tip by `ChLinkDistance`.
- The weight mass is set to 50.
- The distance link endpoints are `(0,0,0)` on the weight and `(0,0,0.5)` on the cylinder.
- The bushing uses 6x6 stiffness and damping matrices.
- Translational stiffness/damping are `50000` and `1000`.
- Rotational stiffness/damping are `3000` and `20`.
- The bushing frame is at `(0,0.5,0)`.
- The line visual must be updated from the actual distance-link endpoints.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/bushing_load_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/bushing_load_records.jsonl`.
- Records 85-91 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.005` passed:
  `t=0.0500 cylinder_pos=(+0.000000,-0.007485,-0.002013) weight_y=-1.011499 link_distance=+1.000000 link_error=+2.156e-07 max_link_error=+2.156e-07 bushing_force=(+0.000000,-560.709983,+167.678076) max_deflection=+0.007750 expected_static_y=+0.009810`
- Additional `--no-vis --duration 0.5 --step 0.005` passed:
  `t=0.5000 cylinder_pos=(+0.000000,-0.009379,-0.006780) weight_y=-1.017166 link_distance=+1.000000 link_error=+1.083e-07 max_link_error=+5.597e-06 bushing_force=(+0.000000,-471.973789,+100.917474) max_deflection=+0.072843 expected_static_y=+0.009810`
- Additional `--no-vis --duration 1.0 --step 0.005` passed:
  `t=1.0000 cylinder_pos=(+0.000000,-0.010582,-0.016212) weight_y=-1.024584 link_distance=+1.000000 link_error=+1.362e-08 max_link_error=+5.597e-06 bushing_force=(+0.000000,-538.599727,+70.789339) max_deflection=+0.072843 expected_static_y=+0.009810`

### Replacement Requirements

- API graph must include `ChLinkBushing`, `ChMatrix66d`, and `ChLinkDistance`.
- Prompts must distinguish a bushing flexible joint from a plain revolute, TSDA, or visual tether.
- Code records must fill translational and rotational entries in the 6x6 matrices and report link distance error, bushing force, cylinder position, weight y, and max deflection.
- Repair record targets visual-only tethers or bushing matrices left at zero.

## Demo 034: rolling and spinning friction comparison rows

Source file: `mbs/misc/friction.py`
Draft source label: `pychrono_demos/mbs/misc/friction.py`

### Source Mechanism Read

- The source uses `ChSystemNSC` with Bullet collision.
- It creates 10 rolling spheres with increasing rolling friction.
- Base friction for rolling spheres is `0.4`.
- Rolling friction is `(i/10)*0.05`.
- Rolling spheres start with `wz=-10` and `vx=5` for radius `0.5`.
- It creates 10 spinning spheres with increasing spinning friction.
- Spinning friction is `(i/10)*0.02`.
- Spinning spheres start with `wy=20`.
- The floor/container contact material has high rolling/spinning friction so the sphere coefficient is the limiting value.
- The source uses APGD solver for the NSC contact case.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/friction_rows_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/friction_rows_records.jsonl`.
- Records 92-98 were manually read after JSONL serialization.
- Initial no-vis run exposed a diagnostics helper bug for generator averages; the curated code now materializes the sequence before averaging.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.005` passed:
  `t=0.0500 rolling_count=10 spinning_count=10 rolling_vx_first_last=(+5.000976,+4.968630) rolling_wz_first_last=(-10.015830,-9.936210) spinning_wy_first_last=(+20.000000,+20.000000) rolling_x_range=(-6.751569,-6.749997) avg_speed_drops=(+0.011961,-0.000000) friction_ranges=(rolling 0..0.045, spinning 0..0.018)`
- Additional `--no-vis --duration 0.5 --step 0.005` passed:
  `t=0.5000 rolling_count=10 spinning_count=10 rolling_vx_first_last=(+5.030970,+4.723127) rolling_wz_first_last=(-10.061942,-9.371563) spinning_wy_first_last=(+20.000000,+19.123724) rolling_x_range=(-4.568992,-4.487848) avg_speed_drops=(+0.131388,+0.431891) friction_ranges=(rolling 0..0.045, spinning 0..0.018)`
- Additional `--no-vis --duration 1.0 --step 0.005` passed:
  `t=1.0000 rolling_count=10 spinning_count=10 rolling_vx_first_last=(+5.070539,+4.421670) rolling_wz_first_last=(-10.140625,-8.796966) spinning_wy_first_last=(+20.000000,+18.254815) rolling_x_range=(-2.287409,-1.966702) avg_speed_drops=(+0.253744,+0.880195) friction_ranges=(rolling 0..0.045, spinning 0..0.018)`

### Replacement Requirements

- API graph must include a fixed collision floor, rolling sphere row, spinning sphere row, and per-sphere `ChContactMaterialNSC`.
- Prompts must mention rolling friction and spinning friction as separate mechanisms.
- Code records must report row counts, first/last rolling speeds, first/last spinning speeds, rolling x range, average speed drops, and coefficient ranges.
- Repair record targets demos where all spheres share one material, so coefficient variation is lost.

## Demo 035: constraint-based epicyclic and bevel gear train

Source file: `mbs/misc/gears.py`
Draft source label: `pychrono_demos/mbs/misc/gears.py`

### Source Mechanism Read

- The source demonstrates `ChLinkLockGear` as a gear-ratio constraint rather than a tooth-contact simulation.
- Gear A has radius 2 and is driven by `ChLinkMotorRotationSpeed` at 6 rad/s.
- Gear B has radius 4 and is carried by a rotating support.
- Gear A to B uses an external gear constraint with ratio `radA/radB = 0.5`.
- Gear B to the fixed ring C uses an internal epicyclic gear constraint with ratio `radB/radC = 0.4`.
- The side gear D is a bevel-style constraint from gear A with ratio 1.
- The source also contains a pulley section; manual validation found the core gear constraints stable, so accepted SFT records focus on the reliable gear-constraint mechanism and do not claim pulley dynamics.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/gear_pulley_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/gear_pulley_records.jsonl`.
- Records 99-105 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 motor_angle=+0.299988 omega_a=+6.004060 omega_carrier=+0.998632 omega_b=-1.497961 omega_d=+6.033525 bevel_error=+2.947e-02 constraint_norms=(AB 1.553e-05, BC 1.043e-15, AD 1.871e-15) ratios=(AB 0.500, BC 0.400, AD 1.000)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 motor_angle=+3.000000 omega_a=+5.999999 omega_carrier=+0.999983 omega_b=-1.499999 omega_d=+6.000000 bevel_error=+1.043e-06 constraint_norms=(AB 6.840e-10, BC 1.775e-15, AD 4.583e-14) ratios=(AB 0.500, BC 0.400, AD 1.000)`

### Replacement Requirements

- API graph must include `ChLinkLockGear`, `ChLinkLockRevolute`, and `ChLinkMotorRotationSpeed`.
- Prompts must describe gear constraints, not physical tooth collision.
- Code records must align shaft frames to the visible cylinder axes and report angular speeds, `bevel_error`, ratios, and constraint norms.
- Repair record targets visual-only gears or tooth-collision coupling without real transmission constraints.

## Demo 036: deterministic NSC collision mixer

Source file: `mbs/misc/collisionNSC.py`
Draft source label: `pychrono_demos/mbs/misc/collisionNSC.py`

### Source Mechanism Read

- The source uses `ChSystemNSC`, Bullet collision, and PSOR-style iterative contact solving.
- A fixed container is made from collision-enabled floor and wall boxes.
- A mixer paddle is collision-enabled and driven by `ChLinkMotorRotationSpeed`.
- The original demo emits mixed shapes randomly; curated records use deterministic positions so no-vis validation is repeatable.
- Accepted item set is 3 spheres, 3 boxes, and 3 cylinders.
- Gravity must be set explicitly to `(0,-9.81,0)`; otherwise the no-vis items do not fall.
- Useful validation tracks `max_contacts` during the run because the final instantaneous contact count can return to zero.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/collision_nsc_mixer_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/collision_nsc_mixer_records.jsonl`.
- Records 106-112 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.01` passed:
  `t=0.0500 item_count=9 contact_count=0 max_contacts=0 mixer_angle=+0.039270 mixer_speed=+0.785398 mixer_contact_force=(+0.000000,+0.000000,+0.000000) min_item_y=+0.985285 avg_item_speed=+0.490500 solver_iterations=20`
- Additional `--no-vis --duration 1.0 --step 0.01` passed:
  `t=1.0000 item_count=9 contact_count=0 max_contacts=6 mixer_angle=+0.785398 mixer_speed=+0.785398 mixer_contact_force=(+0.000000,+0.000000,+0.000000) min_item_y=-3.580549 avg_item_speed=+7.045815 solver_iterations=20`

### Replacement Requirements

- API graph must include Bullet collision, PSOR solver settings, gravity, fixed container bodies, a motorized mixer, and collision-enabled falling items.
- Prompts must ask for deterministic validation rather than random-only emission.
- Code records must report item count, current contacts, maximum contacts, mixer angle/speed, contact force, minimum item height, average item speed, and solver iterations.
- Repair record targets demos where bodies are visible but collision, gravity, motorization, or no-vis contact diagnostics are missing.

## Demo 037: ChBody versus ChBodyAuxRef pendulum comparison

Source file: `mbs/misc/aux_ref.py`
Draft source label: `pychrono_demos/mbs/misc/aux_ref.py`

### Source Mechanism Read

- The source compares a normal `ChBody` pendulum with a `ChBodyAuxRef` pendulum.
- The normal body uses its body/reference frame at the centroidal frame.
- The aux-ref body places the body reference frame at the pin and sets the COM relative to that frame.
- Both rods have mass 1 and inertia `(0.2,1,1)`.
- The key API is `SetFrameCOMToRef`, followed by `SetFrameRefToAbs`.
- A correct validation must distinguish `GetPos()` for the COM from `GetFrameRefToAbs().GetPos()` for the aux reference frame.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/aux_ref_pendulum_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/aux_ref_pendulum_records.jsonl`.
- Records 113-119 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 body_com=(+0.999980,-0.006254,+1.000000) aux_com=(+0.999980,-0.006254,-1.000000) aux_ref=(+0.000000,-0.000000,-1.000000) angles=(+0.006254,+0.006254) errors=(body_pivot 3.007e-08, aux_ref 3.007e-08, com_delta 0.000e+00) max_errors=(3.007e-08,3.007e-08,0.000e+00)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 body_com=(+0.821500,-0.570214,+1.000000) aux_com=(+0.821500,-0.570214,-1.000000) aux_ref=(+0.000002,-0.000002,-1.000000) angles=(+0.606764,+0.606764) errors=(body_pivot 2.792e-06, aux_ref 2.792e-06, com_delta 0.000e+00) max_errors=(2.792e-06,2.792e-06,0.000e+00)`

### Replacement Requirements

- API graph must include `ChBody`, `ChBodyAuxRef`, `SetFrameCOMToRef`, `SetFrameRefToAbs`, and two `ChLinkLockRevolute` pivots.
- Prompts must focus on reference-frame placement, not just a generic double-pendulum scene.
- Code records must report COM positions, aux reference position, angle pair, pivot/reference errors, and COM-relative delta.
- Repair record targets using `SetPos()` as if aux reference and COM were the same point.

## Demo 038: imposed motion functions and streamed setpoints

Source file: `mbs/misc/imposed_motion.py`
Draft source label: `pychrono_demos/mbs/misc/imposed_motion.py`

### Source Mechanism Read

- The source demonstrates `ChLinkMotionImposed` for prescribed position and rotation.
- It includes XYZ component functions, axis-angle rotation, B-spline path motion, setpoint functions, and multiple rotation interpolation styles.
- The curated mechanism keeps three representative paths: XYZ sine plus axis rotation, closed B-spline position, and streamed position setpoints.
- For setpoints, the setpoint value must be initialized before stepping and updated before `DoStepDynamics`.
- Naively comparing body COM to `base + function` is not generally the right validation because the imposed link uses frames.
- Reliable headless validation uses `link.GetConstraintViolation()` plus command samples.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/imposed_motion_functions_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/imposed_motion_functions_records.jsonl`.
- Records 120-126 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- Initial diagnostics used a naive COM expected-position formula; this was corrected to link constraint residuals before acceptance.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 xyz_pos=(-1.200000,+0.192021,+0.023345) xyz_command=(+0.000000,+0.042020,+0.023345) line_pos=(+0.627462,+0.197361,+0.012916) line_command=(+0.327036,+0.047094,+0.012844) setpoint_pos=(+1.781627,+0.274256,+0.000000) setpoint_command=(+0.181574,+0.124221,+0.000000) constraint_norms=(xyz 5.747e-07, line 5.083e-04, setpoint 3.168e-05) max_constraint_norms=(xyz 5.747e-07, line 5.299e-04, setpoint 2.640e-03) max_setpoint_speed=+3.240818`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 xyz_pos=(-1.200000,+0.277281,+0.070711) xyz_command=(+0.000000,+0.127279,+0.070711) line_pos=(+0.681406,+0.327286,+0.048146) line_command=(+0.381592,+0.176940,+0.048053) setpoint_pos=(+1.811298,+0.088510,+0.000000) setpoint_command=(+0.211237,-0.061471,+0.000000) constraint_norms=(xyz 2.008e-06, line 4.037e-04, setpoint 3.168e-05) max_constraint_norms=(xyz 2.578e-06, line 5.299e-04, setpoint 2.640e-03) max_setpoint_speed=+3.240818`

### Replacement Requirements

- API graph must include `ChLinkMotionImposed`, `ChFunctionPositionXYZFunctions`, `ChFunctionRotationAxis`, `ChFunctionPositionLine`, `ChLineBSpline`, and `ChFunctionPositionSetpoint`.
- Prompts must mention initialization/update order for streamed setpoints.
- Code records must report body positions, command samples, final residuals, maximum residuals, and setpoint speed.
- Repair record targets start-up jumps and incorrect COM-based validation of imposed-motion links.

## Demo 039: prescribed motor control gallery

Source file: `mbs/misc/motors.py`
Draft source label: `pychrono_demos/mbs/misc/motors.py`

### Source Mechanism Read

- The source surveys many rotational and linear motor APIs.
- It demonstrates prescribed speed, prescribed angle/position, force/torque motors, setpoint callbacks, and 1D driveline motors.
- The curated mechanism keeps four stable prescribed-motion motor classes for focused SFT data.
- Rotational examples are `ChLinkMotorRotationSpeed` and `ChLinkMotorRotationAngle`.
- Linear examples are `ChLinkMotorLinearPosition` and `ChLinkMotorLinearSpeed`.
- The linear motor frame must be rotated with `Q_ROTATE_Z_TO_X` so the motor axis aligns with the guide.
- Useful validation compares motor internal states to the corresponding `ChFunction.GetVal(t)`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/motor_gallery_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/motor_gallery_records.jsonl`.
- Records 127-133 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.002` passed:
  `t=0.0500 rot_speed=(+1.570796,+1.570796) rot_angle=(+0.086041,+0.086039) lin_pos=(+0.086041,+0.086039) lin_speed=(+1.136950,+1.135842) max_errors=(speed 1.221e-14, angle 1.653e-06, pos 2.020e-06, vel 1.108e-03)`
- Additional `--no-vis --duration 0.5 --step 0.002` passed:
  `t=0.5000 rot_speed=(+1.570796,+1.570796) rot_angle=(+0.550011,+0.550000) lin_pos=(+0.550011,+0.550000) lin_speed=(+0.007226,+0.000000) max_errors=(speed 1.159e-13, angle 1.086e-05, pos 1.087e-05, vel 7.226e-03)`

### Replacement Requirements

- API graph must include the four motor classes and the exact command functions.
- Prompts must distinguish prescribed speed from prescribed displacement/angle.
- Code records must use visible stator/rotor and guide/slider bodies, correct linear motor frame orientation, and state/function error checks.
- Repair record targets wrong linear motor axes or diagnostics that only print body positions.

## Demo 040: imposed-motion shaking table with brick stack

Source file: `mbs/misc/earthquake.py`
Draft source label: `pychrono_demos/mbs/misc/earthquake.py`

### Source Mechanism Read

- The source builds a stack of six bricks on a shaking table.
- It uses `ChSystemNSC` with Bullet collision and iterative solver settings.
- Bricks are collision-enabled boxes stacked along the vertical axis.
- The table is constrained to a fixed floor with `ChLinkLockLock`.
- The table uses `SetMotionY` and `SetMotionZ` with sine functions.
- Contact material has friction, damping, and small compliance.
- Useful validation checks the commanded table motion and contact activity, not just visual shaking.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/shaker_stack_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/shaker_stack_records.jsonl`.
- Records 134-140 were manually read after JSONL serialization.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.0005` passed:
  `t=0.0500 table_pos=(+0.000000,-0.099546,+0.054479) commanded_motion=(y +0.000454, z +0.054479) brick_count=6 contact_count=20 max_contacts=20 top_brick_pos=(+0.000000,+0.747615,+0.000000) min_top_y=+0.747615 max_table_abs_z=+0.054479 solver_iterations=70`
- Additional `--no-vis --duration 0.5 --step 0.0005` passed:
  `t=0.5000 table_pos=(-0.000000,-0.101000,-0.120001) commanded_motion=(y -0.001000, z -0.120000) brick_count=6 contact_count=22 max_contacts=24 top_brick_pos=(+0.008133,+0.651061,+0.045599) min_top_y=+0.651061 max_table_abs_z=+0.120001 solver_iterations=70`

### Replacement Requirements

- API graph must include collision-enabled floor, table, and bricks, plus `ChLinkLockLock` imposed Y/Z motion.
- Prompts must describe a physical contact response, not a rendered-only table animation.
- Code records must report table position, commanded motion, brick count, contact count, max contacts, top-brick position, min top y, max table Z, and solver iterations.
- Repair record targets demos where the table visual moves but collision bodies and bricks do not receive the imposed motion.

## Demo 041: NSC contact callback friction zones

Source file: `mbs/misc/callbackNSC.py`
Draft source label: `pychrono_demos/mbs/misc/callbackNSC.py`

### Source Mechanism Read

- The source demonstrates non-smooth contact callbacks.
- It uses `ChSystemNSC`, Bullet collision, a fixed floor, and two sliding boxes.
- `AddContactCallback` downcasts the composite NSC material and changes friction from the contact point z coordinate.
- The low-friction lane is z-positive; the high-friction lane is z-nonpositive.
- `ReportContactCallback` reports contacts for watched bodies.
- Current PyChrono's report callback includes a `constraint_offset` argument, so curated records must teach the modern signature.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/contact_callback_nsc_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/contact_callback_nsc_records.jsonl`.
- Records 141-147 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 contacts=8 max_contacts=8 callback_counts=(low_zpos 4, high_zneg 4) speeds=(high +4.605126, low +4.850270) x_positions=(high -0.759147, low -0.752762) reported_contacts=(high 4, low 4) reported_force_norms=(high +128.004685, low +104.346263) friction_zones=(z>0 0.3, z<=0 0.8)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 contacts=8 max_contacts=8 callback_counts=(low_zpos 4, high_zneg 4) speeds=(high +1.005139, low +3.500270) x_positions=(high +0.501357, low +1.125435) reported_contacts=(high 4, low 4) reported_force_norms=(high +128.121044, low +104.346262) friction_zones=(z>0 0.3, z<=0 0.8)`

### Replacement Requirements

- API graph must include `ChSystemNSC`, Bullet collision, `AddContactCallback`, `ReportContactCallback`, and `ChContactMaterialCompositeNSC`.
- Prompts must distinguish per-contact friction editing from simply assigning two body materials.
- Code records must include visible floor/boxes, close initial contact, callback branch counts, contact counts, speeds, x positions, and force summaries.
- Repair record targets stale callback signatures and NSC friction changes that do not write both static and sliding friction.

## Demo 042: SMC contact callback friction zones

Source file: `mbs/misc/callbackSMC.py`
Draft source label: `pychrono_demos/mbs/misc/callbackSMC.py`

### Source Mechanism Read

- The source is the smooth-contact counterpart of the NSC callback demo.
- It uses `ChSystemSMC`, Bullet collision, a shared SMC material, and two sliding boxes.
- `AddContactCallback` downcasts to `ChContactMaterialCompositeSMC`.
- The callback changes `mu_eff`; NSC static/sliding fields are not the correct target here.
- `ReportContactCallback` transforms the contact reaction vector with `plane_coord * cforce`.
- Useful diagnostics compare `GetContactForce()` with summed reported forces.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/contact_callback_smc_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/contact_callback_smc_records.jsonl`.
- Records 148-154 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.001` passed:
  `t=0.0500 contacts=7 max_contacts=8 callback_counts=(low_zpos 4, high_zneg 3) box_forces=(high +221.413033, low +235.196648) box_speeds=(high +4.843906, low +4.945643) reported_contacts=(high 3, low 4) reported_force_sums=(high +221.413038, low +235.196649) mu_eff_zones=(z>0 0.3, z<=0 0.8)`
- Additional `--no-vis --duration 0.5 --step 0.001` passed:
  `t=0.5000 contacts=7 max_contacts=8 callback_counts=(low_zpos 3, high_zneg 4) box_forces=(high +128.048278, low +112.323708) box_speeds=(high +1.000788, low +3.496775) reported_contacts=(high 4, low 3) reported_force_sums=(high +128.048396, low +112.323742) mu_eff_zones=(z>0 0.3, z<=0 0.8)`

### Replacement Requirements

- API graph must include `ChSystemSMC`, `ChContactMaterialSMC`, `ChContactMaterialCompositeSMC`, `AddContactCallback`, and `ReportContactCallback`.
- Prompts must not blur SMC and NSC material fields; SMC records should mention `mu_eff`.
- Code records must report callback counts, body contact forces, body speeds, reported contacts, and reported force sums.
- Repair record targets copying NSC friction-field code into an SMC callback and stale report callback signatures.

## Demo 043: custom collision callback for a circular obstacle

Source file: `mbs/misc/custom_contact.py`
Draft source label: `pychrono_demos/mbs/misc/custom_contact.py`

### Source Mechanism Read

- The source demonstrates `CustomCollisionCallback`.
- The obstacle is a visible cylinder, but its actual collision law is supplied by Python callback code.
- The callback projects ball and obstacle centers onto the horizontal XZ plane.
- It computes `gap = ||o_center - b_center|| - (r_ball + r_obstacle)`.
- When the gap is negative, it fills `ChCollisionInfo` and calls `AddContact`.
- Useful validation should count custom hits and minimum gap, not only render the cylinder.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/custom_collision_obstacle_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/custom_collision_obstacle_records.jsonl`.
- Records 155-161 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.0001` passed:
  `t=0.0500 ball_pos=(+1.235774,+0.587797,+1.235774) ball_speed=+4.306747 contacts=1 max_contacts=1 custom_hits=235 min_obstacle_gap=-0.146002 obstacle=(center +2.90,+2.90, radius 2.0)`
- Additional `--no-vis --duration 1.0 --step 0.0001` passed:
  `t=1.0000 ball_pos=(-2.870920,+0.484017,-2.870920) ball_speed=+5.972578 contacts=1 max_contacts=1 custom_hits=746 min_obstacle_gap=-0.176402 obstacle=(center +2.90,+2.90, radius 2.0)`

### Replacement Requirements

- API graph must include `CustomCollisionCallback`, `ChCollisionInfo`, `ChCollisionShapeSphere`, `ChCollisionShapeBox`, and contact materials.
- Prompts must make clear that the visible cylinder alone is not the collision model.
- Code records must report `custom_hits` and `min_obstacle_gap` so the custom callback is validated.
- Repair record targets demos where the obstacle is only a visual shape and no manual contact is inserted.

## Demo 044: automatic and manual triangle-mesh collision bodies

Source file: `mbs/misc/collision_trimesh.py`
Draft source label: `pychrono_demos/mbs/misc/collision_trimesh.py`

### Source Mechanism Read

- The source demonstrates two OBJ rigid-body construction paths.
- Method A uses `ChBodyEasyMesh` to create visual mesh, collision mesh, and mass properties from density.
- Method B uses `ChBodyAuxRef` with explicit mass, inertia, `FrameCOMToRef`, visual triangle mesh, and collision triangle mesh.
- The mesh is loaded from `models/bulldozer/shoe_view.obj` with `ChTriangleMeshConnected`.
- Global collision envelope and margin are set before creating mesh collision shapes.
- Useful validation checks masses, contacts, min y, speeds, mesh filename, and the configured AuxRef offset.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/trimesh_collision_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/trimesh_collision_records.jsonl`.
- Records 162-168 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.05 --step 0.002` passed:
  `t=0.0500 easy_pos=(+0.550000,+0.537247,+0.000000) aux_pos=(-0.130000,+0.537247,+0.000000) aux_ref_com_offset=(+0.120000,+0.000000,+0.000000) masses=(easy +26.796641, aux +16.000000) speeds=(easy +0.490500, aux +0.490500) contacts=0 max_contacts=0 min_y=(easy +0.537247, aux +0.537247) mesh='models/bulldozer/shoe_view.obj'`
- Additional `--no-vis --duration 0.4 --step 0.002` passed:
  `t=0.4000 easy_pos=(+0.550001,+0.042629,+0.000000) aux_pos=(-0.129999,+0.042641,-0.000000) aux_ref_com_offset=(+0.120000,+0.000000,+0.000000) masses=(easy +26.796641, aux +16.000000) speeds=(easy +0.765222, aux +0.765420) contacts=0 max_contacts=177 min_y=(easy -0.020353, aux -0.020353) mesh='models/bulldozer/shoe_view.obj'`

### Replacement Requirements

- API graph must include both `ChBodyEasyMesh` and manual `ChBodyAuxRef` mesh-body construction.
- Prompts must distinguish visible triangle meshes from collision triangle meshes.
- Code records must report masses, speeds, positions, `max_contacts`, `min_y`, mesh filename, and AuxRef COM offset.
- Repair record targets visible-only OBJ meshes and AuxRef bodies where the COM offset/reference frame relationship is unclear.
