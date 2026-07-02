# Genesis Source Card: kinematic__go2_kinematic

- Source: `external/genesis-world/examples/kinematic/go2_kinematic.py`
- Category: `kinematic`
- Source hash: `5faa9874a985`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/kinematic/go2_kinematic.py builds a Genesis kinematic example using Plane, URDF. Asset references: urdf/go2/urdf/go2.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `gs.materials.Kinematic`
- Options: `none`
- Sensors: `none`
- Surfaces: `Default`
- Renderers: `none`
- Flags: `urdf_asset, urdf_file_ref`

## Asset References

- `urdf/go2/urdf/go2.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
