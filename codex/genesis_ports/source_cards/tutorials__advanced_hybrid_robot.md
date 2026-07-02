# Genesis Source Card: tutorials__advanced_hybrid_robot

- Source: `external/genesis-world/examples/tutorials/advanced_hybrid_robot.py`
- Category: `tutorials`
- Source hash: `58c3307c3953`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/tutorials/advanced_hybrid_robot.py builds a Genesis tutorials example using Plane, Sphere, URDF. Asset references: urdf/simple/two_link_arm.urdf. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Plane, Sphere, URDF`
- Materials: `gs.materials.Hybrid, gs.materials.MPM.Muscle, gs.materials.Rigid`
- Options: `MPMOptions, RigidOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `soft_fluid_or_deformable, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/simple/two_link_arm.urdf`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
