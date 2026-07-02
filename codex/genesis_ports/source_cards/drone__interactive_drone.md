# Genesis Source Card: drone__interactive_drone

- Source: `external/genesis-world/examples/drone/interactive_drone.py`
- Category: `drone`
- Source hash: `051af02f4962`
- Portability: `partial`
- Conversion action: `drone_force_dynamics_port`
- Verification gate: `static_plus_headless_dynamics_gate`

## Source Semantics

examples/drone/interactive_drone.py builds a Genesis drone example using Drone, Plane. Asset references: urdf/drones/cf2x.urdf. Portability is `partial` via `drone_force_dynamics_port`.

## Genesis API Surface

- Morphs: `Drone, Plane`
- Materials: `none`
- Options: `SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `drone_asset, interactive_control, urdf_file_ref`

## Asset References

- `urdf/drones/cf2x.urdf`

## PyChrono Strategy

Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.

## Known Limitations

- Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.
