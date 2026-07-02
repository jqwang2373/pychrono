# Genesis Source Card: manipulation__grasp_env

- Source: `external/genesis-world/examples/manipulation/grasp_env.py`
- Category: `manipulation`
- Source hash: `25ef8934c6f2`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/manipulation/grasp_env.py builds a Genesis manipulation example using Box, MJCF, Plane, URDF. Asset references: urdf/plane/plane.urdf, xml/franka_emika_panda/panda.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane, URDF`
- Materials: `gs.materials.Rigid`
- Options: `ProfilingOptions, RigidOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Rough`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, mjcf_asset, mjcf_file_ref, rl_or_training_harness, sensor_model, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/plane/plane.urdf`
- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Recreate the manipulator scene with MJCF asset import where possible, otherwise use a PyChrono serial-arm fallback.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis manipulation policy/data-loading harness is not ported; the robot/object scene is represented as a PyChrono semantic robot port.
