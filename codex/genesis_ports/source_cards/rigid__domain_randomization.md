# Genesis Source Card: rigid__domain_randomization

- Source: `external/genesis-world/examples/rigid/domain_randomization.py`
- Category: `rigid`
- Source hash: `f1019b14898c`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/domain_randomization.py builds a Genesis rigid example using Plane, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
