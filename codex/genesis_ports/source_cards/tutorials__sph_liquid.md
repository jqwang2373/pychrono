# Genesis Source Card: tutorials__sph_liquid

- Source: `external/genesis-world/examples/tutorials/sph_liquid.py`
- Category: `tutorials`
- Source hash: `03fccf00b7a5`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/sph_liquid.py builds a Genesis tutorials example using Box, Plane. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `gs.materials.SPH.Liquid`
- Options: `SPHOptions, SimOptions, VisOptions`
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
