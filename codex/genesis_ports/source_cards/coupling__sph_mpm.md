# Genesis Source Card: coupling__sph_mpm

- Source: `external/genesis-world/examples/coupling/sph_mpm.py`
- Category: `coupling`
- Source hash: `3c7eff3440be`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/sph_mpm.py builds a Genesis coupling example using Box, Mesh. Asset references: meshes/duck.obj. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Mesh`
- Materials: `gs.materials.MPM.Elastic, gs.materials.SPH.Liquid`
- Options: `MPMOptions, SPHOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- `meshes/duck.obj`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
