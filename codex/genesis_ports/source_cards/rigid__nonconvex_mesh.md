# Genesis Source Card: rigid__nonconvex_mesh

- Source: `external/genesis-world/examples/rigid/nonconvex_mesh.py`
- Category: `rigid`
- Source hash: `0d0d3997dacd`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/nonconvex_mesh.py builds a Genesis rigid example using Mesh, Sphere. Asset references: meshes/tank.obj. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Mesh, Sphere`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset`

## Asset References

- `meshes/tank.obj`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
