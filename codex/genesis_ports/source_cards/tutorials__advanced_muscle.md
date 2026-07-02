# Genesis Source Card: tutorials__advanced_muscle

- Source: `external/genesis-world/examples/tutorials/advanced_muscle.py`
- Category: `tutorials`
- Source hash: `603268aa4501`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/advanced_muscle.py builds a Genesis tutorials example using Plane, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Plane, Sphere`
- Materials: `gs.materials.FEM.Muscle, gs.materials.MPM.Muscle`
- Options: `FEMOptions, MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
