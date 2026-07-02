# Genesis Source Card: rigid__terrain_subterrain

- Source: `external/genesis-world/examples/rigid/terrain_subterrain.py`
- Category: `rigid`
- Source hash: `221094546543`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/terrain_subterrain.py builds a Genesis rigid example using Sphere, Terrain. Asset references: no external asset refs. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Sphere, Terrain`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, mesh_or_stage_asset`

## Asset References

- None.

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
