# Genesis Source Card: sensors__surface_distance_shadowhand

- Source: `external/genesis-world/examples/sensors/surface_distance_shadowhand.py`
- Category: `sensors`
- Source hash: `20dd684d3574`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/surface_distance_shadowhand.py builds a Genesis sensors example using Box, Mesh, URDF. Asset references: meshes/duck.obj, urdf/shadow_hand/shadow_hand.urdf. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, URDF`
- Materials: `gs.materials.Rigid`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `SurfaceDistanceProbe`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, interactive_control, mesh_or_stage_asset, sensor_model, urdf_asset, urdf_file_ref`

## Asset References

- `meshes/duck.obj`
- `urdf/shadow_hand/shadow_hand.urdf`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
