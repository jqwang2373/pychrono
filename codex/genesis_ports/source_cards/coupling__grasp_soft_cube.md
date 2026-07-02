# Genesis Source Card: coupling__grasp_soft_cube

- Source: `external/genesis-world/examples/coupling/grasp_soft_cube.py`
- Category: `coupling`
- Source hash: `9e3a76a90828`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/grasp_soft_cube.py builds a Genesis coupling example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `gs.materials.MPM.Elastic, gs.materials.Rigid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mjcf_asset, mjcf_file_ref, soft_fluid_or_deformable`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
