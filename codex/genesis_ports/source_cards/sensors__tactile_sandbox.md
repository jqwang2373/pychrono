# Genesis Source Card: sensors__tactile_sandbox

- Source: `external/genesis-world/examples/sensors/tactile_sandbox.py`
- Category: `sensors`
- Source hash: `15e3fae55b33`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/tactile_sandbox.py builds a Genesis sensors example using Box, Mesh, Plane, Sphere. Asset references: meshes/dragon/dragon.obj, meshes/duck.obj. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, Plane, Sphere`
- Materials: `gs.materials.Rigid`
- Options: `ProfilingOptions, SimOptions, ViewerOptions`
- Sensors: `ContactDepthProbe, ElastomerTaxel, KinematicTaxel, ProximityTaxel`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, interactive_control, mesh_or_stage_asset, sensor_model`

## Asset References

- `meshes/dragon/dragon.obj`
- `meshes/duck.obj`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
