# Genesis Source Card: tutorials__pbd_cloth

- Source: `external/genesis-world/examples/tutorials/pbd_cloth.py`
- Category: `tutorials`
- Source hash: `69bb4c7e6e21`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/pbd_cloth.py builds a Genesis tutorials example using Mesh, Plane. Asset references: meshes/cloth.obj. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh, Plane`
- Materials: `gs.materials.PBD.Cloth`
- Options: `SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- `meshes/cloth.obj`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
