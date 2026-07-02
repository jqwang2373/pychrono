# Genesis Source Card: tutorials__hello_genesis

- Source: `external/genesis-world/examples/tutorials/hello_genesis.py`
- Category: `tutorials`
- Source hash: `5652ca236354`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/tutorials/hello_genesis.py builds a Genesis tutorials example using MJCF, Plane, URDF. Asset references: urdf/panda_bullet/panda.urdf, xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane, URDF`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `mjcf_asset, mjcf_file_ref, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/panda_bullet/panda.urdf`
- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
