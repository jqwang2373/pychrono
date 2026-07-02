# Genesis Source Card: rigid__suction_cup

- Source: `external/genesis-world/examples/rigid/suction_cup.py`
- Category: `rigid`
- Source hash: `6d0c3e441c1d`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/suction_cup.py builds a Genesis rigid example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `none`
- Options: `RigidOptions, SimOptions`
- Sensors: `none`
- Surfaces: `Plastic`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
