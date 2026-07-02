# Batch 004 Manual Review

Status: partial batch in progress.

Current accepted partial:

- 4 demos
- 28 records
- Per-demo mix: 2 `api2nl`, 2 `nl2api`, 2 `nl2code`, 1 `repair`
- Code records include complete fenced Python with `--no-vis`

## Demo 065: HMMWV constant-radius path steering controller

Source file: `vehicle/hmmwv/hmmwv_circle.py`
Draft source label: `pychrono_demos/vehicle/hmmwv/hmmwv_circle.py`

### Source Mechanism Read

- The source demonstrates a full HMMWV in a constant-radius turn.
- It uses `HMMWV_Full` with SMC contact, shafts engine/transmission, RWD, Pitman-arm steering, and TMeasy tires.
- It builds a `RigidTerrain` SMC patch with friction, restitution, and Young modulus from `ChContactMaterialData`.
- It creates a `CirclePath` and feeds it to `ChPathSteeringController`.
- The controller uses lookahead distance 5 and gains `(0.8, 0, 0)`.
- The original visualization adds sentinel and target marker spheres; useful no-vis validation should report steering output and sentinel-target distance, not only vehicle pose.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_circle_steering_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_circle_steering_records.jsonl`.
- Records 001-007 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 path=CirclePath radius=20.0 turns=40.0 points=42 pos=(-74.999573,+0.000087,+0.604360) speed=+0.012446 max_speed=+0.017010 steering=-0.000110 max_abs_steering=+0.000182 throttle=+0.300000 sentinel_target_gap=+0.014465 max_sentinel_target_gap=+0.100312 lookahead=5.0 gains=(0.8,0,0)`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `RigidTerrain`, `CirclePath`, `ChPathSteeringController`, `SetLookAheadDistance`, `SetGains`, and `DriverInputs`.
- Prompts must describe closed-loop path steering, not a generic HMMWV drive.
- Code records must report path point count, pose, speed, steering output, max steering, sentinel-target gap, lookahead, gains, and throttle.
- Repair record targets demos where the path is drawn but the controller output is not used or not validated.

## Demo 066: JSON Sedan with UltraTow trailer

Source file: `vehicle/trailer/trailer.py`
Draft source label: `pychrono_demos/vehicle/trailer/trailer.py`

### Source Mechanism Read

- The source creates a `WheeledVehicle` from `sedan/vehicle/Sedan_Vehicle.json`.
- It initializes Sedan TMeasy tires on all vehicle wheels.
- It reads a JSON engine and transmission, wraps them in `ChPowertrainAssembly`, and initializes the vehicle powertrain.
- It creates a `WheeledTrailer` from `ultra_tow/UT_Trailer.json` and initializes it on `vehicle.GetChassis()`.
- It initializes UltraTow TMeasy tires on trailer wheels.
- It uses JSON `RigidTerrain`; useful validation checks sedan and trailer positions plus hitch distance.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_sedan_trailer_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_sedan_trailer_records.jsonl`.
- Records 008-014 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed after updating current Python bindings to `GetPos()` and `GetSpeed()`:
  `t=0.2000 vehicle=Sedan trailer=UltraTow axles=2+1 sedan=(+0.001615,-0.001180,+0.301722) trailer=(-4.153068,-0.000126,+0.372433) hitch_distance=+4.155285 max_hitch_distance=+4.160048 speed=+0.082866 max_speed=+0.082866 throttle=+0.250000 steering=+0.030000 braking=+0.000000`

### Replacement Requirements

- API graph must include `WheeledVehicle`, `WheeledTrailer`, `TMeasyTire`, `ReadEngineJSON`, `ReadTransmissionJSON`, `ChPowertrainAssembly`, `RigidTerrain`, and `DriverInputs`.
- Prompts must preserve the trailer hitch mechanism, not just two nearby vehicle meshes.
- Code records must report sedan pose, trailer pose, sedan/trailer axle counts, hitch distance, max hitch distance, speed, max speed, and deterministic inputs.
- Repair record targets missing `trailer.Initialize(vehicle.GetChassis())`, missing tire initialization, old getter names, or no hitch-distance diagnostic.

## Demo 067: SCM single wheel with split soil callback

Source file: `vehicle/terrains/scm_singlewheel.py`
Draft source label: `pychrono_demos/vehicle/terrains/scm_singlewheel.py`

### Source Mechanism Read

- The source creates a `ChSystemSMC` and a rigid wheel body with triangle-mesh visualization and collision.
- It loads `models/tractor_wheel/tractor_wheel.obj` through `ChTriangleMeshConnected`.
- It drives wheel rotation with `ChLinkMotorRotationAngle` and `ChFunctionRamp`.
- It creates an `SCMTerrain` patch and registers a `SoilParametersCallback` that changes Bekker/Mohr/Janosi parameters by location.
- The source tries to rotate the SCM plane with `SCMTerrain.SetPlane`, but this current Python binding does not expose that method.
- The accepted curated code keeps the SCM wheel mechanism in the default Z-up terrain frame and validates motor command, wheel state, and soil callback setup.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_scm_single_wheel_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_scm_single_wheel_records.jsonl`.
- Records 015-021 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 variable_soil=True wheel=(+0.000000,+0.000000,+1.050000) disp=+0.000000e+00 sinkage_proxy=-2.500000e-01 min_z=+1.050000 max_speed=+0.000000 motor_angle=+0.157080 command_angle=+0.157080 motor_angle_dt=+0.785398 motor_torque=+0.000000 ramp_rate=+0.785398 terrain=SCMTerrain size=(2.0,6.0) spacing=0.04 plot=pressure wheel_mesh=tractor_wheel.obj`

### Replacement Requirements

- API graph must include `ChSystemSMC`, `ChTriangleMeshConnected`, `ChCollisionShapeTriangleMesh`, `ChLinkMotorRotationAngle`, `ChFunctionRamp`, `SCMTerrain`, `SoilParametersCallback`, and `SetPlotType`.
- Prompts must mention a mesh wheel over SCM soil with variable soil parameters, not a rigid plane tire demo.
- Code records must report variable-soil status, wheel position, displacement, sinkage proxy, motor angle, motor angular rate, motor torque, terrain size/spacing, plot type, and mesh name.
- Repair record targets stale examples that call unavailable `SCMTerrain.SetPlane`; current code should either stay in the default terrain frame or guard the API.

## Demo 068: JSON HMMWV assembly and component export

Source file: `vehicle/misc/wheeled_json.py`
Draft source label: `pychrono_demos/vehicle/misc/wheeled_json.py`

### Source Mechanism Read

- The source creates a generic `WheeledVehicle` from `hmmwv/vehicle/HMMWV_Vehicle.json`.
- It initializes chassis, rear chassis, suspension, steering, wheel, and tire visualization modes.
- It reads engine and transmission JSON and uses `ChPowertrainAssembly`.
- It loops over vehicle axles and wheels, creating tires with `ReadTireJSON`.
- It exports the vehicle component list to JSON; this is useful as a structural diagnostic in generated data.
- Useful no-vis validation should report vehicle pose/speed, component JSON length/count, tire count, and deterministic driver inputs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_wheeled_json_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_wheeled_json_records.jsonl`.
- Records 022-028 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed after updating current Python bindings to `GetPos()` and `GetSpeed()`:
  `t=0.2000 vehicle_json=HMMWV_Vehicle.json tires=4 component_json_len=175359 component_count=8 pos=(+0.000348,+0.000053,+0.613825) speed=+0.015366 max_speed=+0.017791 throttle=+0.250000 steering=+0.040000 braking=+0.000000 engine_json=HMMWV_EngineShafts transmission_json=HMMWV_AutomaticTransmissionShafts tire_json=HMMWV_Pac02Tire`

### Replacement Requirements

- API graph must include `WheeledVehicle`, `ReadEngineJSON`, `ReadTransmissionJSON`, `ChPowertrainAssembly`, `ReadTireJSON`, `RigidTerrain`, `ExportComponentList`, and `DriverInputs`.
- Prompts must focus on JSON vehicle assembly and exported component structure, not a hard-coded HMMWV class.
- Code records must report tire count, exported component JSON length/count, pose, speed, max speed, engine/transmission/tire JSON choices, and deterministic inputs.
- Repair record targets interactive-only JSON demos that do not expose component export or no-vis validation.

## Demo 069: HMMWV full subsystem setup

Source file: `vehicle/hmmwv/hmmwv.py`
Draft source label: `pychrono_demos/vehicle/hmmwv/hmmwv.py`

### Source Mechanism Read

- The source is the main `HMMWV_Full` vehicle driver.
- It sets SMC contact, no chassis collision, shafts engine, automatic shafts transmission, AWD driveline, Pitman-arm steering, and TMeasy tires.
- It uses a 100x100 rigid terrain patch with SMC material parameters.
- It configures mesh/primitives visualization for chassis, suspension, steering, wheels, and tires.
- It originally uses `ChInteractiveDriverIRR`; the curated version replaces this with deterministic `DriverInputs` for no-vis validation.
- The source has optional debug tire-force printing, but short headless settling produced unstable early tire-force values, so accepted diagnostics use pose, speed, height, and contact counts.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_full_demo_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_full_demo_records.jsonl`.
- Records 029-035 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.003` passed:
  `t=0.2000 model=HMMWV_Full mass=+2573.138000 pos=(-0.000808,-0.000105,+1.423620) speed=+0.000550 max_speed=+0.017673 min_z=+1.423620 contacts=0 max_contacts=0 throttle=+0.250000 steering=+0.050000 braking=+0.000000 contact=SMC drive=AWD engine=SHAFTS transmission=AUTOMATIC_SHAFTS steering_type=PITMAN_ARM tire=TMEASY tire_step=0.0010`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `RigidTerrain`, `ChContactMaterialSMC`, `DriverInputs`, `SetEngineType`, `SetTransmissionType`, `SetDriveType`, and `SetSteeringType`.
- Prompts must preserve the HMMWV subsystem choices, not just ask for a generic car.
- Code records must report mass, pose, speed, max speed, minimum z, contact count, max contacts, deterministic inputs, and subsystem labels.
- Repair record targets interactive-only HMMWV examples and unstable early tire-force diagnostics.

## Demo 070: Gator utility vehicle

Source file: `vehicle/gator/demo_VEH_Gator.py`
Draft source label: `pychrono_demos/vehicle/gator/demo_VEH_Gator.py`

### Source Mechanism Read

- The source demonstrates the `Gator` vehicle wrapper.
- It uses NSC contact, shafts brakes, TMeasy tires, zero initial forward velocity, and Bullet collision.
- It prints vehicle mass plus driveline, brake, and tire template names.
- It creates a 200x200 rigid terrain patch with NSC material.
- It originally uses an interactive Irrlicht driver; the curated version uses deterministic no-vis inputs.
- Current `ChWheeledVehicle` bindings do not expose `GetPosDt()`, so the accepted diagnostics use `GetSpeed()` and template names.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_gator_demo_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_gator_demo_records.jsonl`.
- Records 036-042 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=Gator mass=+906.200000 pos=(+0.013977,+0.000133,+0.235802) speed=+0.310707 max_speed=+0.310707 min_z=+0.235802 contacts=0 max_contacts=0 speed_norm=+0.310707 throttle=+0.300000 steering=+0.040000 braking=+0.000000 contact=NSC brake=BrakeShafts tire=TMeasyTire driveline=GatorCustomDriveline`

### Replacement Requirements

- API graph must include `Gator`, `RigidTerrain`, `ChContactMaterialNSC`, `BrakeType_SHAFTS`, `TireModelType_TMEASY`, and `DriverInputs`.
- Prompts must identify this as a Gator utility vehicle rather than a full-size HMMWV or generic JSON vehicle.
- Code records must report mass, pose, speed, max speed, minimum z, contacts, max contacts, brake/tire/driveline template names, and deterministic inputs.
- Repair record targets generic-vehicle substitutions and stale velocity getter usage.

## Demo 071: CityBus full vehicle

Source file: `vehicle/citybus/citybus.py`
Draft source label: `pychrono_demos/vehicle/citybus/citybus.py`

### Source Mechanism Read

- The source demonstrates the `CityBus` wrapper.
- It uses SMC contact, no chassis collision, TMeasy tires, and a 200x200 rigid terrain patch.
- It configures large-vehicle mesh/primitives visualization and a chase camera distance of 15.
- It prints the vehicle mass before running the interactive driver loop.
- Useful no-vis validation should keep the CityBus-specific mass and terrain/contact diagnostics.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_citybus_demo_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_citybus_demo_records.jsonl`.
- Records 043-049 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.003` passed:
  `t=0.2000 model=CityBus mass=+14974.167000 pos=(+0.001720,-0.000128,+0.331139) speed=-0.001476 max_speed=+0.056251 min_z=+0.331139 contacts=0 max_contacts=0 throttle=+0.200000 steering=+0.030000 braking=+0.000000 contact=SMC terrain=(200x200) tire=TMEASY tire_step=0.0030`

### Replacement Requirements

- API graph must include `CityBus`, `RigidTerrain`, `ChContactMaterialSMC`, `TireModelType_TMEASY`, `DriverInputs`, and `ChWheeledVehicleVisualSystemIrrlicht`.
- Prompts must preserve the large CityBus model and mass, not collapse it into a car example.
- Code records must report mass, pose, speed, max speed, min z, contacts, max contacts, terrain size, tire type, and deterministic inputs.
- Repair record targets interactive-only CityBus demos and generic vehicle substitutions.

## Demo 072: HMMWV on rigid highway triangle-mesh terrain

Source file: `vehicle/terrains/rigid_highway.py`
Draft source label: `pychrono_demos/vehicle/terrains/rigid_highway.py`

### Source Mechanism Read

- The source initializes an `HMMWV_Full` at `(6, -70, 0.5)` with yaw `1.57`.
- It uses NSC contact, no chassis collision, TMeasy tires, and a tire step of 0.001.
- It creates a `RigidTerrain` patch from a highway collision OBJ.
- It separately loads `Highway_vis.obj` into `ChTriangleMeshConnected` and adds it as `ChVisualShapeTriangleMesh` on the ground body.
- In this environment, the installed Chrono data directory does not include the highway mesh files, but the examples repository has them under `vehicle/terrains/meshes/`; curated code uses those repo-local paths.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_rigid_highway_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_rigid_highway_records.jsonl`.
- Records 050-056 in batch 004 were manually written after reading the source and curated run output.
- Initial run failed because the installed Chrono data path lacked `vehicle/terrain/meshes/Highway_col.obj`; this caused an OBJ load error and segfault.
- Curated code was fixed to use repo-local `vehicle/terrains/meshes/Highway_col.obj` and `Highway_vis.obj`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 terrain=Highway_mesh contact_mesh=Highway_col.obj visual_mesh=Highway_vis.obj mass=+2573.138000 pos=(+5.998582,-70.000687,+0.608800) speed=-0.003093 max_speed=+0.017177 min_z=+0.500000 travel_xy=+0.002574 contacts=0 max_contacts=0 throttle=+0.250000 steering=+0.020000 braking=+0.000000 contact=NSC tire=TMEASY init_yaw=1.57`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `RigidTerrain.AddPatch`, `ChTriangleMeshConnected`, `ChVisualShapeTriangleMesh`, `ChContactMaterialNSC`, and `DriverInputs`.
- Prompts must mention separate collision and visual highway OBJ meshes.
- Code records must report collision mesh, visual mesh, mass, pose, speed, max speed, min z, XY travel, contacts, max contacts, deterministic inputs, contact method, tire type, and yaw.
- Repair record targets demos that assume missing installed data-path meshes instead of resolving available local assets.

## Demo 073: UAZBUS leafspring suspension and kingpin diagnostics

Source file: `vehicle/uazbus/uazbus.py`
Draft source label: `pychrono_demos/vehicle/uazbus/uazbus.py`

### Source Mechanism Read

- The source demonstrates the `UAZBUS` vehicle wrapper.
- It uses NSC contact, PAC02 tires, zero initial forward velocity, and a 200x200 rigid terrain patch.
- It casts the front suspension to `ChToeBarLeafspringAxle` and the rear suspension to `ChLeafspringAxle`.
- It reads front/rear spring and shock rest lengths.
- It monitors left and right kingpin angles, with a source comment noting a max allowed UAZ angle of 27 degrees.
- The curated no-vis path preserves those suspension diagnostics with deterministic inputs.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_uazbus_leafspring_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_uazbus_leafspring_records.jsonl`.
- Records 057-063 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=UAZBUS mass=+2786.625000 pos=(+0.019972,-0.000559,+0.332150) speed=+0.221796 max_speed=+0.221796 min_z=+0.332150 kingpin_deg=(+1.163457,+1.156532) max_kingpin_deg=+1.509846 spring_rest=(front +0.262123, rear +0.262123) shock_rest=(front +0.000000, rear +0.000000) contacts=0 max_contacts=0 throttle=+0.250000 steering=+0.050000 braking=+0.000000 contact=NSC tire=PAC02 terrain=(200x200)`

### Replacement Requirements

- API graph must include `UAZBUS`, `CastToChToeBarLeafspringAxle`, `CastToChLeafspringAxle`, `RigidTerrain`, `ChContactMaterialNSC`, `TireModelType_PAC02`, and `DriverInputs`.
- Prompts must preserve suspension inspection, not just UAZ bus motion.
- Code records must report kingpin angles, max kingpin angle, front/rear spring and shock rest lengths, pose, speed, min z, contacts, and deterministic inputs.
- Repair record targets examples that drop the suspension casts or use a generic bus.

## Demo 074: MAN 10t 8WD truck

Source file: `vehicle/man10t/demo_VEH_MAN_10t.py`
Draft source label: `pychrono_demos/vehicle/man10t/demo_VEH_MAN_10t.py`

### Source Mechanism Read

- The source demonstrates `MAN_10t`, a heavy 10-ton truck model.
- It uses SMC contact, no chassis collision, TMeasy tires, and a 200x200 rigid terrain patch.
- It explicitly calls `SetDriveline8WD(True)` before initialization.
- It configures mesh/primitives visualization and a chase camera suitable for the truck scale.
- Useful generated records must expose the 8WD choice rather than treating this as a generic wheeled vehicle.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_man10t_8wd_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_man10t_8wd_records.jsonl`.
- Records 064-070 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=MAN_10t mass=+15904.734000 pos=(-0.007973,-0.000115,+0.561619) speed=-0.097773 max_speed=+0.101165 min_z=+0.561619 contacts=0 max_contacts=0 throttle=+0.220000 steering=+0.040000 braking=+0.000000 contact=SMC tire=TMEASY driveline_8wd=True terrain=(200x200) tire_step=0.0010`

### Replacement Requirements

- API graph must include `MAN_10t`, `SetDriveline8WD`, `RigidTerrain`, `ChContactMaterialSMC`, `TireModelType_TMEASY`, and `DriverInputs`.
- Prompts must mention the heavy truck and 8WD setting.
- Code records must report mass, pose, speed, max speed, min z, contacts, max contacts, driveline_8wd, terrain, tire, and deterministic inputs.
- Repair record targets records that omit `SetDriveline8WD(True)` or do not prove it in no-vis output.

## Demo 075: M113 tracked vehicle with single-pin shoes

Source file: `vehicle/m113/m113.py`
Draft source label: `pychrono_demos/vehicle/m113/m113.py`

### Source Mechanism Read

- The source demonstrates a tracked `M113`, not a wheeled vehicle.
- It uses SMC contact, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, shafts engine, automatic shafts transmission, and simple brakes.
- It configures tracked-vehicle visual parts: sprockets, idlers, road wheels, suspension, and track shoes.
- It uses `ChTrackedVehicleVisualSystemIrrlicht` and sets the solver to `ChSolver.Type_BARZILAIBORWEIN`.
- Useful no-vis validation should emphasize track contact count and tracked subsystem labels.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_m113_tracked_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_m113_tracked_records.jsonl`.
- Records 071-077 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.0005` passed:
  `t=0.2000 model=M113 mass=+11342.860000 pos=(+0.008837,+0.004233,+0.912122) speed=-0.016315 max_speed=+0.398579 min_z=+0.912122 contacts=145 max_contacts=186 throttle=+0.180000 steering=+0.060000 braking=+0.000000 track_shoe=SINGLE_PIN driveline=BDS engine=SHAFTS transmission=AUTOMATIC_SHAFTS brake=SIMPLE solver=BARZILAIBORWEIN contact=SMC`

### Replacement Requirements

- API graph must include `M113`, `TrackShoeType_SINGLE_PIN`, `DrivelineTypeTV_BDS`, `ChTrackedVehicleVisualSystemIrrlicht`, `RigidTerrain`, `ChContactMaterialSMC`, `ChSolver.Type_BARZILAIBORWEIN`, and `DriverInputs`.
- Prompts must identify tracked-vehicle behavior, not a wheeled vehicle.
- Code records must report track shoe type, driveline, engine, transmission, brake, solver, pose, speed, min z, contacts, max contacts, and deterministic inputs.
- Repair record targets using wheeled visualization or omitting track-contact diagnostics.

## Demo 076: HMMWV over SCM deformable terrain

Source file: `vehicle/hmmwv/hmmwv_defsoil.py`
Draft source label: `pychrono_demos/vehicle/hmmwv/hmmwv_defsoil.py`

### Source Mechanism Read

- The source demonstrates `HMMWV_Full` over `SCMTerrain`.
- It uses SMC contact, shafts engine, automatic shafts transmission, AWD, and rigid tires.
- It defines a custom `ChDriver` subclass with a 0.5 s delay, throttle ramp, and later sinusoidal steering.
- It sets Bekker/Mohr/Janosi SCM soil parameters and sinkage plot mode.
- It requests a moving SCM patch around the chassis via `AddMovingPatch`.
- Current Python bindings in this environment do not expose `SCMTerrain.AddMovingPatch`, so curated code guards that call and reports `moving_patch_enabled=False`.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_deformable_soil_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_deformable_soil_records.jsonl`.
- Records 078-084 in batch 004 were manually written after reading the source and curated run output.
- Initial run failed on missing `SCMTerrain.AddMovingPatch`; curated code was fixed with an API guard.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.002` passed:
  `t=0.2000 model=HMMWV_Full terrain=SCMTerrain moving_patch_requested=True pos=(-5.000271,-2.000020,+0.507511) speed=+0.010095 max_speed=+0.017338 min_z=+0.507511 sinkage_proxy=+9.248907e-02 throttle=+0.000000 max_throttle=+0.000000 steering=+0.000000 max_abs_steering=+0.000000 delay=+0.500 moving_patch_enabled=False soil=(Kphi=2e6,Kc=0,n=1.1,coh=0,mu=30,shear=0.01,K=2e8,R=3e4) grid=(16.0x8.0,delta=0.05) tire=RIGID`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `SCMTerrain`, `SetSoilParameters`, `SetPlotType`, `ChDriver`, `TireModelType_RIGID`, and `DriverInputs`.
- Prompts must preserve deformable SCM soil, not replace it with rigid terrain.
- Code records must report soil constants, grid, sinkage proxy, delayed driver state, max throttle, max steering, moving patch availability, pose, speed, and min z.
- Repair record targets unguarded `AddMovingPatch` calls in bindings where it is unavailable.

## Demo 077: ARTcar motor settings with ChDataDriver

Source file: `vehicle/art/art.py`
Draft source label: `pychrono_demos/vehicle/art/art.py`

### Source Mechanism Read

- The source demonstrates `ARTcar`, not a generic vehicle wrapper.
- It uses NSC contact, TMeasy tires, and a 100x100 rigid terrain patch.
- It sets ARTcar-specific motor parameters: max motor voltage ratio `0.16`, stall torque `0.3`, and tire rolling resistance `0.06`.
- It drives the vehicle with a `ChDataDriver` built from three `DataDriverEntry` rows.
- Useful generated records must preserve the data-driver schedule and motor constants.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_artcar_motor_driver_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_artcar_motor_driver_records.jsonl`.
- Records 085-091 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=ARTcar mass=+6.844363 pos=(-0.000011,-0.000571,+0.304581) speed=-0.004406 max_speed=+0.004406 min_z=+0.304581 throttle=+0.171500 max_throttle=+0.171500 steering=+1.000000 max_abs_steering=+1.000000 braking=+0.000000 contacts=0 max_contacts=0 data_driver_entries=3 max_motor_voltage_ratio=+0.160000 stall_torque=+0.300000 rolling_resistance=+0.060000 contact=NSC tire=TMEASY terrain=(100x100)`

### Replacement Requirements

- API graph must include `ARTcar`, `ChDataDriver`, `DataDriverEntry`, `SetMaxMotorVoltageRatio`, `SetStallTorque`, `SetTireRollingResistance`, `RigidTerrain`, and `ChContactMaterialNSC`.
- Prompts must mention ARTcar motor tuning and the driver schedule.
- Code records must report interpolated inputs, max throttle, max steering, data-driver entry count, motor constants, pose, speed, min z, and contacts.
- Repair record targets ARTcar examples that lose motor parameters or replace `ChDataDriver` with unrelated fixed input.

## Demo 078: FEDA SimpleMap powertrain

Source file: `vehicle/feda/demo_VEH_FEDA.py`
Draft source label: `pychrono_demos/vehicle/feda/demo_VEH_FEDA.py`

### Source Mechanism Read

- The source demonstrates the `FEDA` vehicle wrapper.
- It uses SMC contact, no chassis collision, SimpleMap engine, automatic SimpleMap transmission, and PAC02 tires.
- It creates a 100x100 SMC rigid terrain patch.
- The original driver is interactive; curated code uses deterministic inputs for validator-friendly runs.
- FEDA initialization prints expected suspension/damper information and PAC02 file-version warnings in this environment.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_feda_simplemap_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_feda_simplemap_records.jsonl`.
- Records 092-098 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=FEDA mass=+6386.396484 pos=(+0.028679,+0.000414,+0.485142) speed=+0.279229 max_speed=+0.279229 min_z=+0.481387 contacts=0 max_contacts=0 throttle=+0.240000 steering=+0.035000 braking=+0.000000 contact=SMC engine=SIMPLE_MAP transmission=AUTOMATIC_SIMPLE_MAP tire=PAC02 terrain=(100x100) tire_step=0.0010`

### Replacement Requirements

- API graph must include `FEDA`, `SetEngineType`, `SetTransmissionType`, `TireModelType_PAC02`, `RigidTerrain`, `ChContactMaterialSMC`, and `DriverInputs`.
- Prompts must identify SimpleMap powertrain and PAC02 tire choices.
- Code records must report engine, transmission, tire, mass, pose, speed, min z, contacts, max contacts, and deterministic inputs.
- Repair record targets generic vehicle substitutions and missing SimpleMap labels.

## Demo 079: HMMWV_Reduced in a Y-up world frame

Source file: `vehicle/hmmwv/hmmwv9_yup.py`
Draft source label: `pychrono_demos/vehicle/hmmwv/hmmwv9_yup.py`

### Source Mechanism Read

- The source demonstrates Chrono::Vehicle in a non-ISO Y-up world frame.
- It calls `veh.ChWorldFrame.SetYUP()` before vehicle construction.
- It uses `HMMWV_Reduced`, NSC contact, simple engine, automatic SimpleMap transmission, AWD, and TMeasy tires.
- It initializes orientation with `QuatFromAngleY`.
- It rotates the terrain patch by `QuatFromAngleX(-pi/2)` and sets Irrlicht camera vertical to Y.
- Useful diagnostics must use `min_y` rather than `min_z` for vertical motion.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_yup_frame_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_yup_frame_records.jsonl`.
- Records 099-105 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.003` passed:
  `t=0.2000 model=HMMWV_Reduced world_frame=YUP vertical_axis=Y pos=(+0.000377,+0.799889,+10.000439) speed=+0.004551 max_speed=+0.005248 min_y=+0.799889 contacts=0 max_contacts=0 throttle=+0.200000 steering=+0.030000 braking=+0.000000 terrain_frame=QuatFromAngleX(-pi/2) contact=NSC engine=SIMPLE transmission=AUTOMATIC_SIMPLE_MAP drive=AWD tire=TMEASY init=(0,1,10)`

### Replacement Requirements

- API graph must include `ChWorldFrame.SetYUP`, `HMMWV_Reduced`, `QuatFromAngleY`, `RigidTerrain`, `QuatFromAngleX`, `CameraVerticalDir_Y`, and `DriverInputs`.
- Prompts must describe Y-up world-frame behavior.
- Code records must report world frame, vertical axis, terrain frame, min_y, pose, speed, contacts, subsystem labels, and deterministic inputs.
- Repair record targets demos that validate height with z or forget to rotate the terrain frame.

## Demo 080: HMMWV on SCM height-map hill

Source file: `vehicle/terrains/scm_hill.py`
Draft source label: `pychrono_demos/vehicle/terrains/scm_hill.py`

### Source Mechanism Read

- The source demonstrates `HMMWV_Full` over `SCMTerrain` initialized from a height-map image.
- It uses rigid tires and the same Bekker/Mohr/Janosi soil constants as the deformable-soil demo.
- It requests `AddMovingPatch`, `PLOT_SINKAGE`, height-map initialization from `bump64.bmp`, and a dirt texture.
- Current Python bindings in this environment do not expose `SCMTerrain.AddMovingPatch`, so curated code guards the call and reports `moving_patch_enabled=False`.
- Useful records must preserve the height-map terrain rather than replacing it with a flat rigid plane.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/vehicle_hmmwv_scm_hill_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/vehicle_hmmwv_scm_hill_records.jsonl`.
- Records 106-112 in batch 004 were manually written after reading the source and curated run output.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 model=HMMWV_Full terrain=SCMTerrain heightmap=bump64.bmp texture=dirt.jpg pos=(-15.000807,-0.000067,+1.025580) speed=+0.000611 max_speed=+0.017226 min_z=+1.025580 sinkage_proxy=+1.744196e-01 contacts=0 max_contacts=0 throttle=+0.180000 steering=+0.020000 braking=+0.000000 moving_patch_enabled=False soil=(Kphi=2e6,Kc=0,n=1.1,coh=0,mu=30,shear=0.01,K=2e8,R=3e4) grid=(40x40,height=-1..1,delta=0.02) tire=RIGID`

### Replacement Requirements

- API graph must include `HMMWV_Full`, `SCMTerrain`, `SetSoilParameters`, `SetPlotType`, height-map `Initialize`, `SetTexture`, `TireModelType_RIGID`, and `DriverInputs`.
- Prompts must mention `bump64.bmp`, dirt texture, sinkage plot, and guarded moving patch.
- Code records must report heightmap, texture, soil constants, grid, moving_patch_enabled, sinkage proxy, pose, speed, min z, contacts, and deterministic inputs.
- Repair record targets missing `AddMovingPatch` guards and records that do not prove the height map loaded.

## Demo 081: planar joint with a TSDA coil spring

Source file: `mbs/misc/planar.py`
Draft source label: `pychrono_demos/mbs/misc/planar.py`

### Source Mechanism Read

- The source demonstrates a `ChLinkLockPlanar` plane-plane joint.
- A sliding orange box is constrained to a plane whose normal is the local z axis of the joint frame.
- Gravity is zero and the body starts with a local angular velocity.
- A `ChLinkTSDA` connects the body to a ground anchor with rest length `1.9`, stiffness `100`, and damping `5`.
- The spring is explicitly visualized using `ChVisualShapeSpring`; it should not be represented as a rigid rod.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/mbs_planar_spring_constraint_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/mbs_planar_spring_constraint_records.jsonl`.
- Records 113-119 in batch 004 were manually written after reading the source and curated run output.
- Initial no-vis code used `x/y/z` on `ChVectorDynamicd` returned by `GetConstraintViolation`; curated code was fixed to use dynamic-vector norm.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.005` passed:
  `t=0.2000 body_pos=(-0.906720,-0.544032,+0.100000) body_speed=+3.339485 planar_constraints=3 planar_violation=+1.354e-09 max_planar_violation=+1.354e-09 max_abs_z=+0.100000 spring_length=+2.174422 spring_velocity=-1.623971 spring_force=-19.322363 max_spring_force=+49.075366 rest_length=+1.900000 k=+100.000000 c=+5.000000 spring_visual=ChVisualShapeSpring`

### Replacement Requirements

- API graph must include `ChSystemNSC`, `ChBodyEasyBox`, `ChLinkLockPlanar`, `ChLinkTSDA`, `ChVisualShapeSpring`, and `ChVisualSystemIrrlicht`.
- Prompts must describe a real planar constraint plus a real TSDA spring.
- Code records must report body pose/speed, planar constraint count/violation, max abs z, spring length, velocity, force, max force, and coil-spring visual type.
- Repair record targets missing coil visualization and missing dynamic-vector constraint diagnostics.

## Demo 082: ChLinkTSDA default coefficients versus Python ForceFunctor

Source file: `mbs/misc/spring.py`
Draft source label: `pychrono_demos/mbs/misc/spring.py`

### Source Mechanism Read

- The source compares two `ChLinkTSDA` springs side by side.
- The first spring uses `SetSpringCoefficient` and `SetDampingCoefficient`.
- The second spring registers a Python `ForceFunctor` implementing the same linear law `F=-k*(L-L0)-c*v`.
- Both bodies are visible boxes and both springs use `ChVisualShapeSpring`.
- A generated no-vis version must keep a reference to the Python functor; otherwise callback lifetime can crash the process.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/mbs_tsda_functor_springs_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/mbs_tsda_functor_springs_records.jsonl`.
- Records 120-126 in batch 004 were manually written after reading the source and curated run output.
- Initial no-vis run segfaulted because the registered Python `ForceFunctor` was not retained; curated code was fixed by storing `force_functor` with the model items.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 body1=(-1.000000,-1.806172,+0.000000) body2=(+1.000000,-1.806172,+0.000000) lengths=(+1.806172,+1.806172) velocities=(-9.500769,-9.500769) forces=(-5.807839,-5.807839) force_delta=+0.000000e+00 max_force_delta=+0.000000e+00 length_delta=+0.000000e+00 max_length_delta=+0.000000e+00 law=F=-k*(L-L0)-c*v rest_length=+1.500000 k=+50.000000 c=+1.000000 spring_visuals=2xChVisualShapeSpring`

### Replacement Requirements

- API graph must include `ChLinkTSDA`, `ForceFunctor`, `RegisterForceFunctor`, `ChVisualShapeSpring`, and `ChVisualShapeBox`.
- Prompts must ask for a comparison between built-in coefficients and a custom force functor.
- Code records must report both lengths, velocities, forces, force delta, length delta, the force equation, and two coil spring visuals.
- Repair record targets losing the functor reference or visualizing springs as rods.

## Demo 083: universal joint connecting bent shafts

Source file: `mbs/misc/ujoint.py`
Draft source label: `pychrono_demos/mbs/misc/ujoint.py`

### Source Mechanism Read

- The source demonstrates a `ChLinkUniversal` between two shafts at a bend angle of `pi/6`.
- The input shaft is driven by `ChLinkMotorRotationAngle` with `ChFunctionRamp(0,1)`.
- The output shaft is supported by `ChLinkLockCylindrical` to avoid redundant constraints.
- The universal joint is located at the global origin and enforces the cross orthogonality constraints.
- Visual shaft boxes and colored cross cylinders make the joint readable in Irrlicht.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/mbs_universal_joint_shaft_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/mbs_universal_joint_shaft_records.jsonl`.
- Records 127-133 in batch 004 were manually written after reading the source and curated run output.
- Initial no-vis code used `x/y/z` on dynamic constraint residuals; curated code was fixed to use `Size()`/`GetItem()`.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 bend_angle_deg=+30.000000 motor_angle=+0.200000 omega_local_z=(-1.000000,-0.874613) speed_delta=+1.253872e-01 max_speed_delta=+1.339746e-01 universal_constraints=4 universal_violation=+4.265e-08 max_universal_violation=+4.265e-08 cylindrical_violation=+5.643e-15 max_cylindrical_violation=+5.889e-15 links=(ChLinkMotorRotationAngle,ChLinkLockCylindrical,ChLinkUniversal) ramp_rate=1.0`

### Replacement Requirements

- API graph must include `ChLinkMotorRotationAngle`, `ChFunctionRamp`, `ChLinkLockCylindrical`, `ChLinkUniversal`, `ChVisualShapeCylinder`, and `ChVisualShapeBox`.
- Prompts must preserve the motor/cylindrical/universal joint topology.
- Code records must report bend angle, motor angle, local angular velocities, speed delta, universal and cylindrical violation norms, constraint count, and link types.
- Repair record targets demos that use visible shafts without a real `ChLinkUniversal` or without constraint diagnostics.

## Demo 084: slider-crank with plotting-style diagnostics

Source file: `mbs/misc/crank_plot.py`
Draft source label: `pychrono_demos/mbs/misc/crank_plot.py`

### Source Mechanism Read

- The source builds a slider-crank mechanism with a truss, crank, rod, and piston.
- A `ChLinkMotorRotationSpeed` drives the crank at `pi` rad/s.
- Two revolute joints connect crank-to-rod and rod-to-piston.
- A `ChLinkLockPrismatic` constrains the piston to slide along the x direction.
- The source stores arrays of motor angle, piston position, and piston speed for plotting; curated no-vis output preserves those sampled diagnostics without requiring Matplotlib.

### Manual Replacement Status

- Curated code created at `codex/sft_data/manual_review/mbs_slider_crank_plot_curated.py`.
- Curated 7-record JSONL created at `codex/sft_data/manual_review/mbs_slider_crank_plot_records.jsonl`.
- Records 134-140 in batch 004 were manually written after reading the source and curated run output.
- Initial no-vis code used `x/y/z` on dynamic prismatic residuals; curated code was fixed to use dynamic-vector norm.
- Compile check passed with the Chrono environment.
- `--no-vis --duration 0.2 --step 0.001` passed:
  `t=0.2000 motor_angle=+0.628319 motor_speed=+3.141593 piston_x=+0.805068 piston_vx=-0.898212 piston_travel=+0.094932 min_piston_x=+0.805068 max_piston_x=+0.900000 samples=200 plotted_samples=200 prismatic_violation=+4.669e-17 max_prismatic_violation=+8.668e-17 joints=(motor,revoluteA,revoluteB,prismaticC) crank_radius=+0.400000 rod_length=+1.500000`

### Replacement Requirements

- API graph must include `ChBodyEasyBox`, `ChBodyEasyCylinder`, `ChLinkMotorRotationSpeed`, `ChFunctionConst`, `ChLinkLockRevolute`, `ChLinkLockPrismatic`, and `ChVisualSystemIrrlicht`.
- Prompts must mention plotting-style angle/position/speed sampling, not just an animation.
- Code records must report motor angle, piston position/speed, piston travel, sample count, prismatic violation, joint topology, crank radius, and rod length.
- Repair record targets slider-crank demos that omit the sampled diagnostics or fail to verify the prismatic guide.
