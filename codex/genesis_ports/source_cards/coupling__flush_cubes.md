# Genesis Source Card: coupling__flush_cubes

- Source: `external/genesis-world/examples/coupling/flush_cubes.py`
- Category: `coupling`
- Source hash: `ef328a865fde`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/flush_cubes.py builds a Genesis coupling example using Box, Cylinder, Plane, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Cylinder, Plane, Sphere`
- Materials: `gs.materials.MPM.Elastic, gs.materials.MPM.Liquid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Rough`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
