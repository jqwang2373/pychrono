# Genesis Source Card: collision__contype

- Source: `external/genesis-world/examples/collision/contype.py`
- Category: `collision`
- Source hash: `a62926ec55a9`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/collision/contype.py builds a Genesis collision example using Box, Mesh, Plane. Asset references: meshes/dragon/dragon.obj. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, Plane`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `mesh_or_stage_asset`

## Asset References

- `meshes/dragon/dragon.obj`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
