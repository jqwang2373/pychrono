# Genesis Source Card: drone__fly_route

- Source: `external/genesis-world/examples/drone/fly_route.py`
- Category: `drone`
- Source hash: `d5c7fea30114`
- Portability: `partial`
- Conversion action: `drone_force_dynamics_port`
- Verification gate: `static_plus_headless_dynamics_gate`

## Source Semantics

examples/drone/fly_route.py builds a Genesis drone example using Drone, Plane. Asset references: urdf/drones/cf2x.urdf. Portability is `partial` via `drone_force_dynamics_port`.

## Genesis API Surface

- Morphs: `Drone, Plane`
- Materials: `none`
- Options: `SimOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, drone_asset, gpu_or_multi_env, urdf_file_ref`

## Asset References

- `urdf/drones/cf2x.urdf`

## PyChrono Strategy

Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.

## Known Limitations

- Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.
