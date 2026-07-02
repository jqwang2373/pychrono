# Genesis Source Card: coupling__cut_dragon

- Source: `external/genesis-world/examples/coupling/cut_dragon.py`
- Category: `coupling`
- Source hash: `cd3cad468d4f`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/cut_dragon.py builds a Genesis coupling example using Mesh, URDF. Asset references: meshes/cross_cutter.obj, meshes/dragon/dragon.obj, urdf/plane/plane.urdf. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh, URDF`
- Materials: `gs.materials.MPM.Elastic, gs.materials.Rigid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Iron, Rough`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, mesh_or_stage_asset, soft_fluid_or_deformable, urdf_asset, urdf_file_ref`

## Asset References

- `meshes/cross_cutter.obj`
- `meshes/dragon/dragon.obj`
- `urdf/plane/plane.urdf`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
