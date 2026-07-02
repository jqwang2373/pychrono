# Genesis Source Card: sensors__lidar_teleop

- Source: `external/genesis-world/examples/sensors/lidar_teleop.py`
- Category: `sensors`
- Source hash: `575b6b6e4f0f`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/lidar_teleop.py builds a Genesis sensors example using Box, Cylinder, Plane, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, Cylinder, Plane, URDF`
- Materials: `none`
- Options: `ProfilingOptions, SimOptions, ViewerOptions`
- Sensors: `DepthCamera, DepthCameraPattern, GridPattern, Lidar, SphericalPattern`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, interactive_control, sensor_model, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
