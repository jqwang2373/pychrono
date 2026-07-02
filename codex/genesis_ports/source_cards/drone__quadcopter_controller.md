# Genesis Source Card: drone__quadcopter_controller

- Source: `external/genesis-world/examples/drone/quadcopter_controller.py`
- Category: `drone`
- Source hash: `b7523345453b`
- Portability: `partial`
- Conversion action: `drone_force_dynamics_port`
- Verification gate: `static_plus_headless_dynamics_gate`

## Source Semantics

examples/drone/quadcopter_controller.py builds a Genesis drone example using Genesis scene. Asset references: no external asset refs. Portability is `partial` via `drone_force_dynamics_port`.

## Genesis API Surface

- Morphs: `none`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `none`

## Asset References

- None.

## PyChrono Strategy

Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.

## Known Limitations

- Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.
