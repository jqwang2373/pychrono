# Genesis Source Card: differentiable_push

- Source: `external/genesis-world/examples/differentiable_push.py`
- Category: `root`
- Source hash: `e22929c6054e`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/differentiable_push.py builds a Genesis root example using Box, Mesh, URDF. Asset references: meshes/duck.obj, meshes/stirrer.obj, urdf/plane/plane.urdf. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, URDF`
- Materials: `gs.materials.MPM.Elastic, gs.materials.Tool`
- Options: `MPMOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, differentiable, mesh_or_stage_asset, soft_fluid_or_deformable, urdf_asset, urdf_file_ref`

## Asset References

- `meshes/duck.obj`
- `meshes/stirrer.obj`
- `urdf/plane/plane.urdf`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
