# Genesis Source Card: collision__pyramid

- Source: `external/genesis-world/examples/collision/pyramid.py`
- Category: `collision`
- Source hash: `7dd60d55651e`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/collision/pyramid.py builds a Genesis collision example using Box, Plane. Asset references: no external asset refs. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `none`
- Options: `SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env`

## Asset References

- None.

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
