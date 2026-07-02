# Genesis Source Card: sensors__tactile_franka

- Source: `external/genesis-world/examples/sensors/tactile_franka.py`
- Category: `sensors`
- Source hash: `bd44320b7bba`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/tactile_franka.py builds a Genesis sensors example using Box, MJCF, Plane, Sphere. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane, Sphere`
- Materials: `gs.materials.Rigid`
- Options: `ProfilingOptions, RigidOptions, SimOptions, ViewerOptions`
- Sensors: `ContactDepthProbe, ElastomerTaxel, KinematicTaxel, ProximityTaxel`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, interactive_control, mjcf_asset, mjcf_file_ref, sensor_model`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
