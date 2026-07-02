# Genesis Source Card: rigid__apply_external_force_torque

- Source: `external/genesis-world/examples/rigid/apply_external_force_torque.py`
- Category: `rigid`
- Source hash: `ba5563e4b974`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/apply_external_force_torque.py builds a Genesis rigid example using Box, Plane. Asset references: no external asset refs. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `none`
- Options: `SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env`

## Asset References

- None.

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
