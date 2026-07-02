# Genesis Source Card: tutorials__entity_name

- Source: `external/genesis-world/examples/tutorials/entity_name.py`
- Category: `tutorials`
- Source hash: `82a1942367c4`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/tutorials/entity_name.py builds a Genesis tutorials example using Box, Plane, Sphere, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Box, Plane, Sphere, URDF`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
