# Genesis Source Card: sap_coupling__franka_grasp_rigid_cube

- Source: `external/genesis-world/examples/sap_coupling/franka_grasp_rigid_cube.py`
- Category: `sap_coupling`
- Source hash: `859fd90567e7`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/sap_coupling/franka_grasp_rigid_cube.py builds a Genesis sap_coupling example using Box, MJCF. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF`
- Materials: `gs.materials.Rigid`
- Options: `RigidOptions, SAPCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
