# Genesis Source Card: rigid__diffik_controller

- Source: `external/genesis-world/examples/rigid/diffik_controller.py`
- Category: `rigid`
- Source hash: `3c0bb0f9f7ec`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/diffik_controller.py builds a Genesis rigid example using MJCF, Mesh, Plane. Asset references: meshes/axis.obj. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Mesh, Plane`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset, mjcf_asset`

## Asset References

- `meshes/axis.obj`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
