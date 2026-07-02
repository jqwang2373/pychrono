# Genesis Source Card: locomotion__go2_env

- Source: `external/genesis-world/examples/locomotion/go2_env.py`
- Category: `locomotion`
- Source hash: `d835249d1356`
- Portability: `partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/locomotion/go2_env.py builds a Genesis locomotion example using URDF. Asset references: urdf/go2/urdf/go2.urdf, urdf/plane/plane.urdf. Portability is `partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `URDF`
- Materials: `none`
- Options: `RigidOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, rl_or_training_harness, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`
- `urdf/plane/plane.urdf`

## PyChrono Strategy

Reproduce the quadruped scene with PyChrono primitives and gait/contact diagnostics; use URDF import only when runtime support is available.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis locomotion policy execution is not ported; the robot body and gait proxy are represented in PyChrono.
