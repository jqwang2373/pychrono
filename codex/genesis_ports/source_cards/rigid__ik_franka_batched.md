# Genesis Source Card: rigid__ik_franka_batched

- Source: `external/genesis-world/examples/rigid/ik_franka_batched.py`
- Category: `rigid`
- Source hash: `07889828e3a4`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/ik_franka_batched.py builds a Genesis rigid example using MJCF, Mesh, Plane. Asset references: meshes/axis.obj, xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Mesh, Plane`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, mesh_or_stage_asset, mjcf_asset, mjcf_file_ref`

## Asset References

- `meshes/axis.obj`
- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
