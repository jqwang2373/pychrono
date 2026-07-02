# Genesis Source Card: viewer_plugin__mouse_interaction

- Source: `external/genesis-world/examples/viewer_plugin/mouse_interaction.py`
- Category: `viewer_plugin`
- Source hash: `bd24276debd3`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/viewer_plugin/mouse_interaction.py builds a Genesis viewer_plugin example using Box, Plane, Sphere. Asset references: no external asset refs. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Box, Plane, Sphere`
- Materials: `none`
- Options: `ProfilingOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, interactive_control`

## Asset References

- None.

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
