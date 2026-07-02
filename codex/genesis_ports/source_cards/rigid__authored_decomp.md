# Genesis Source Card: rigid__authored_decomp

- Source: `external/genesis-world/examples/rigid/authored_decomp.py`
- Category: `rigid`
- Source hash: `bc4fe2e9cc37`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/authored_decomp.py builds a Genesis rigid example using Plane, URDF. Asset references: tower/ball.urdf, tower/base_pole.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `gs.materials.Rigid`
- Options: `RigidOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `urdf_asset, urdf_file_ref`

## Asset References

- `tower/ball.urdf`
- `tower/base_pole.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
