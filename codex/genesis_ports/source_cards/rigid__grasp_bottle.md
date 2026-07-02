# Genesis Source Card: rigid__grasp_bottle

- Source: `external/genesis-world/examples/rigid/grasp_bottle.py`
- Category: `rigid`
- Source hash: `f50bd421b9f1`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/grasp_bottle.py builds a Genesis rigid example using MJCF, URDF. Asset references: urdf/3763/mobility_vhacd.urdf, urdf/plane/plane.urdf, xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, URDF`
- Materials: `gs.materials.Rigid`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, mjcf_asset, mjcf_file_ref, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/3763/mobility_vhacd.urdf`
- `urdf/plane/plane.urdf`
- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
