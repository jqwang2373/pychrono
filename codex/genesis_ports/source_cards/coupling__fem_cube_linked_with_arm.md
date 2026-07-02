# Genesis Source Card: coupling__fem_cube_linked_with_arm

- Source: `external/genesis-world/examples/coupling/fem_cube_linked_with_arm.py`
- Category: `coupling`
- Source hash: `6c3e4ba34b62`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/fem_cube_linked_with_arm.py builds a Genesis coupling example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `gs.materials.FEM.Elastic`
- Options: `FEMOptions, ProfilingOptions, SimOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, gpu_or_multi_env, interactive_control, mjcf_asset, mjcf_file_ref, soft_fluid_or_deformable`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
