# Genesis Source Card: gui__imgui_joint_control

- Source: `external/genesis-world/examples/gui/imgui_joint_control.py`
- Category: `gui`
- Source hash: `2818e7e2e051`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/gui/imgui_joint_control.py builds a Genesis gui example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, interactive_control, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
