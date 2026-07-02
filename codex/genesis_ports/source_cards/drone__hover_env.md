# Genesis Source Card: drone__hover_env

- Source: `external/genesis-world/examples/drone/hover_env.py`
- Category: `drone`
- Source hash: `f7e837fb307b`
- Portability: `partial`
- Conversion action: `drone_force_dynamics_port`
- Verification gate: `static_plus_headless_dynamics_gate`

## Source Semantics

examples/drone/hover_env.py builds a Genesis drone example using Drone, Mesh, Plane. Asset references: meshes/sphere.obj, urdf/drones/cf2x.urdf. Portability is `partial` via `drone_force_dynamics_port`.

## Genesis API Surface

- Morphs: `Drone, Mesh, Plane`
- Materials: `none`
- Options: `RigidOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Rough`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, drone_asset, mesh_or_stage_asset, rl_or_training_harness, urdf_file_ref`

## Asset References

- `meshes/sphere.obj`
- `urdf/drones/cf2x.urdf`

## PyChrono Strategy

Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.
