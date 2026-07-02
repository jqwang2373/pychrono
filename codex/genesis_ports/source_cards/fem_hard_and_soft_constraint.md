# Genesis Source Card: fem_hard_and_soft_constraint

- Source: `external/genesis-world/examples/fem_hard_and_soft_constraint.py`
- Category: `root`
- Source hash: `7861f6106dd1`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/fem_hard_and_soft_constraint.py builds a Genesis root example using Box, Plane, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Plane, Sphere`
- Materials: `gs.materials.FEM.Elastic`
- Options: `FEMOptions, ProfilingOptions, SimOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, gpu_or_multi_env, interactive_control, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
