# Genesis Source Card: sensors__temperature_grid

- Source: `external/genesis-world/examples/sensors/temperature_grid.py`
- Category: `sensors`
- Source hash: `5a9d806d49a4`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/temperature_grid.py builds a Genesis sensors example using Box, Cylinder, Plane, Sphere. Asset references: no external asset refs. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, Cylinder, Plane, Sphere`
- Materials: `gs.materials.Rigid`
- Options: `ProfilingOptions, ViewerOptions`
- Sensors: `TemperatureGrid, TemperatureProperties`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, interactive_control, sensor_model`

## Asset References

- None.

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
