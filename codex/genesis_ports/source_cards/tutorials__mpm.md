# Genesis Source Card: tutorials__mpm

- Source: `external/genesis-world/examples/tutorials/mpm.py`
- Category: `tutorials`
- Source hash: `27e67f333c41`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/mpm.py builds a Genesis tutorials example using Box, Plane, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Plane, Sphere`
- Materials: `gs.materials.MPM.Elastic, gs.materials.MPM.ElastoPlastic, gs.materials.MPM.Liquid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
