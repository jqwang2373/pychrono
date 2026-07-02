# Genesis Source Card: sensors__depth_camera_custom_vverts

- Source: `external/genesis-world/examples/sensors/depth_camera_custom_vverts.py`
- Category: `sensors`
- Source hash: `2fe7649b475b`
- Portability: `partial`
- Conversion action: `sensor_diagnostic_port`
- Verification gate: `static_plus_headless_sensor_gate`

## Source Semantics

examples/sensors/depth_camera_custom_vverts.py builds a Genesis sensors example using MeshSet, Plane, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `partial` via `sensor_diagnostic_port`.

## Genesis API Surface

- Morphs: `MeshSet, Plane, URDF`
- Materials: `gs.materials.Kinematic`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `DepthCamera, DepthCameraPattern`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, interactive_control, sensor_model, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.

## Known Limitations

- Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.
