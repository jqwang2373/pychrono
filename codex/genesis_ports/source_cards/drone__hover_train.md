# Genesis Source Card: drone__hover_train

- Source: `external/genesis-world/examples/drone/hover_train.py`
- Category: `drone`
- Source hash: `e2c2165addbd`
- Portability: `partial`
- Conversion action: `drone_force_dynamics_port`
- Verification gate: `static_plus_headless_dynamics_gate`

## Source Semantics

examples/drone/hover_train.py builds a Genesis drone example using Genesis scene. Asset references: no external asset refs. Portability is `partial` via `drone_force_dynamics_port`.

## Genesis API Surface

- Morphs: `none`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, rl_or_training_harness`

## Asset References

- None.

## PyChrono Strategy

Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.
