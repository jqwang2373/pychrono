# Genesis Source Card: sensors__imu_franka

- Source: `external/genesis-world/examples/sensors/imu_franka.py`
- Category: `sensors`
- Source hash: `275f9d459d3b`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/imu_franka.py builds a Genesis sensors example using MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane`
- Materials: `none`
- Options: `ProfilingOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `IMU`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, interactive_control, mjcf_asset, mjcf_file_ref, sensor_model`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
