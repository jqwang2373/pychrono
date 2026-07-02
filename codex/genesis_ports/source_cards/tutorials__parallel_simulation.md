# Genesis Source Card: tutorials__parallel_simulation

- Source: `external/genesis-world/examples/tutorials/parallel_simulation.py`
- Category: `tutorials`
- Source hash: `3ea5374a1ba4`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/tutorials/parallel_simulation.py builds a Genesis tutorials example using MJCF, Plane. Asset references: xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF, Plane`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
