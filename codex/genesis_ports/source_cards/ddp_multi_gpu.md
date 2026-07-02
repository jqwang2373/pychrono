# Genesis Source Card: ddp_multi_gpu

- Source: `external/genesis-world/examples/ddp_multi_gpu.py`
- Category: `root`
- Source hash: `82bcce35caaf`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/ddp_multi_gpu.py builds a Genesis root example using MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, gpu_or_multi_env, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
