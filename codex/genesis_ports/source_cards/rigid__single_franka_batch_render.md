# Genesis Source Card: rigid__single_franka_batch_render

- Source: `external/genesis-world/examples/rigid/single_franka_batch_render.py`
- Category: `rigid`
- Source hash: `c28c85a2c3b0`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/single_franka_batch_render.py builds a Genesis rigid example using MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane`
- Materials: `none`
- Options: `VisOptions, renderers`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, gpu_or_multi_env, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
