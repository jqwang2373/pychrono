# Genesis Source Card: rigid__bolt_nut_self_screw

- Source: `external/genesis-world/examples/rigid/bolt_nut_self_screw.py`
- Category: `rigid`
- Source hash: `49890a82f99e`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/bolt_nut_self_screw.py builds a Genesis rigid example using Mesh, Plane. Asset references: meshes/bolt_nut/bolt.stl, meshes/bolt_nut/nut.stl. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Mesh, Plane`
- Materials: `gs.materials.Rigid`
- Options: `RigidOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset`

## Asset References

- `meshes/bolt_nut/bolt.stl`
- `meshes/bolt_nut/nut.stl`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
