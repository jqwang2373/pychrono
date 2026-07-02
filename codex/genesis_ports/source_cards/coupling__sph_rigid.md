# Genesis Source Card: coupling__sph_rigid

- Source: `external/genesis-world/examples/coupling/sph_rigid.py`
- Category: `coupling`
- Source hash: `5d80a05e579c`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/sph_rigid.py builds a Genesis coupling example using Box, Plane. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `gs.materials.Rigid, gs.materials.SPH.Liquid`
- Options: `SPHOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `camera_or_rendering, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
