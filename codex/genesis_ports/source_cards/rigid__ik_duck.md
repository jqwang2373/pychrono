# Genesis Source Card: rigid__ik_duck

- Source: `external/genesis-world/examples/rigid/ik_duck.py`
- Category: `rigid`
- Source hash: `232619b72d22`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/ik_duck.py builds a Genesis rigid example using Mesh. Asset references: meshes/axis.obj, meshes/duck.obj. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Mesh`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `mesh_or_stage_asset`

## Asset References

- `meshes/axis.obj`
- `meshes/duck.obj`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
