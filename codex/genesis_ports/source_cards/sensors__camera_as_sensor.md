# Genesis Source Card: sensors__camera_as_sensor

- Source: `external/genesis-world/examples/sensors/camera_as_sensor.py`
- Category: `sensors`
- Source hash: `80edbddb9e26`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/camera_as_sensor.py builds a Genesis sensors example using Box, Plane, Sphere. Asset references: no external asset refs. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, Plane, Sphere`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `Emission, Rough, Smooth`
- Renderers: `Rasterizer, RayTracer`
- Flags: `batched_envs, camera_or_rendering, gpu_or_multi_env, sensor_model`

## Asset References

- None.

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
