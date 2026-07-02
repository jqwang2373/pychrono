# Genesis Source Card: elastic_dragon

- Source: `external/genesis-world/examples/elastic_dragon.py`
- Category: `root`
- Source hash: `ede40df7323b`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/elastic_dragon.py builds a Genesis root example using Mesh. Asset references: meshes/dragon/dragon.obj. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh`
- Materials: `gs.materials.PBD.Elastic`
- Options: `SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- `meshes/dragon/dragon.obj`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
