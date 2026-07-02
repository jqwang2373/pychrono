# Genesis Source Card: tutorials__advanced_worm

- Source: `external/genesis-world/examples/tutorials/advanced_worm.py`
- Category: `tutorials`
- Source hash: `82874b6af4d4`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/advanced_worm.py builds a Genesis tutorials example using Mesh, Plane. Asset references: meshes/worm/worm.obj. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh, Plane`
- Materials: `gs.materials.FEM.Muscle, gs.materials.MPM.Muscle, gs.materials.Rigid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- `meshes/worm/worm.obj`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
