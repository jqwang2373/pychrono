# Genesis Source Card: keyboard_teleop

- Source: `external/genesis-world/examples/keyboard_teleop.py`
- Category: `root`
- Source hash: `e10529de0490`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/keyboard_teleop.py builds a Genesis root example using Box, MJCF, Mesh, Plane. Asset references: meshes/axis.obj, xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Mesh, Plane`
- Materials: `gs.materials.Rigid`
- Options: `ProfilingOptions, RigidOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `interactive_control, mesh_or_stage_asset, mjcf_asset, mjcf_file_ref`

## Asset References

- `meshes/axis.obj`
- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
