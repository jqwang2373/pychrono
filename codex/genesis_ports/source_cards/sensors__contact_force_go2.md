# Genesis Source Card: sensors__contact_force_go2

- Source: `external/genesis-world/examples/sensors/contact_force_go2.py`
- Category: `sensors`
- Source hash: `76f378bbf862`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/contact_force_go2.py builds a Genesis sensors example using Plane, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `none`
- Options: `ProfilingOptions, RigidOptions, SimOptions, VisOptions`
- Sensors: `Contact, ContactForce`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, interactive_control, sensor_model, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
