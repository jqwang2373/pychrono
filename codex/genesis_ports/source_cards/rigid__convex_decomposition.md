# Genesis Source Card: rigid__convex_decomposition

- Source: `external/genesis-world/examples/rigid/convex_decomposition.py`
- Category: `rigid`
- Source hash: `e5a2797d4507`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/convex_decomposition.py builds a Genesis rigid example using MJCF, Mesh. Asset references: meshes/tank.obj. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Mesh`
- Materials: `none`
- Options: `RigidOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset, mjcf_asset`

## Asset References

- `meshes/tank.obj`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
