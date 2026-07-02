# Genesis Source Card: collision__tower

- Source: `external/genesis-world/examples/collision/tower.py`
- Category: `collision`
- Source hash: `74a78e005c4d`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/collision/tower.py builds a Genesis collision example using Box, Cylinder, Mesh, Plane, Sphere. Asset references: meshes/duck.obj. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Box, Cylinder, Mesh, Plane, Sphere`
- Materials: `none`
- Options: `RigidOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `mesh_or_stage_asset`

## Asset References

- `meshes/duck.obj`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
