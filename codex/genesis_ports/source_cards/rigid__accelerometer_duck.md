# Genesis Source Card: rigid__accelerometer_duck

- Source: `external/genesis-world/examples/rigid/accelerometer_duck.py`
- Category: `rigid`
- Source hash: `2ef867e1bfd2`
- Portability: `direct`
- Conversion action: `rigid_contact_dynamics_port`
- Verification gate: `static_plus_headless_contact_gate`

## Source Semantics

examples/rigid/accelerometer_duck.py builds a Genesis rigid example using Mesh, Plane. Asset references: meshes/duck.obj. Portability is `direct` via `rigid_contact_dynamics_port`.

## Genesis API Surface

- Morphs: `Mesh, Plane`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset`

## Asset References

- `meshes/duck.obj`

## PyChrono Strategy

Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.

## Known Limitations

- None recorded.
