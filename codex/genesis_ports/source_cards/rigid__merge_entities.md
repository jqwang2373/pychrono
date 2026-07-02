# Genesis Source Card: rigid__merge_entities

- Source: `external/genesis-world/examples/rigid/merge_entities.py`
- Category: `rigid`
- Source hash: `61856169a02f`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/merge_entities.py builds a Genesis rigid example using MJCF, Plane, URDF. Asset references: urdf/panda_bullet/hand.urdf, urdf/panda_bullet/panda_nohand.urdf, xml/franka_emika_panda/hand.xml, xml/franka_emika_panda/panda_nohand.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane, URDF`
- Materials: `none`
- Options: `SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `mjcf_asset, mjcf_file_ref, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/panda_bullet/hand.urdf`
- `urdf/panda_bullet/panda_nohand.urdf`
- `xml/franka_emika_panda/hand.xml`
- `xml/franka_emika_panda/panda_nohand.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
