# Genesis Source Card: tutorials__IK_motion_planning_grasp

- Source: `external/genesis-world/examples/tutorials/IK_motion_planning_grasp.py`
- Category: `tutorials`
- Source hash: `87408e4ecf43`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/tutorials/IK_motion_planning_grasp.py builds a Genesis tutorials example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `none`
- Options: `SimOptions, ViewerOptions`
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
