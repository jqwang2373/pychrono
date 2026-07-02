# Genesis Source Card: coupling__cloth_attached_to_rigid

- Source: `external/genesis-world/examples/coupling/cloth_attached_to_rigid.py`
- Category: `coupling`
- Source hash: `52255a090580`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/cloth_attached_to_rigid.py builds a Genesis coupling example using Box, Mesh, Plane. Asset references: meshes/cloth.obj. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, Plane`
- Materials: `gs.materials.PBD.Cloth, gs.materials.Rigid`
- Options: `PBDOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, gpu_or_multi_env, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- `meshes/cloth.obj`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
