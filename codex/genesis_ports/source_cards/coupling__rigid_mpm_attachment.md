# Genesis Source Card: coupling__rigid_mpm_attachment

- Source: `external/genesis-world/examples/coupling/rigid_mpm_attachment.py`
- Category: `coupling`
- Source hash: `9713935079f8`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/rigid_mpm_attachment.py builds a Genesis coupling example using Box, Plane. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `gs.materials.MPM.Elastic`
- Options: `MPMOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
