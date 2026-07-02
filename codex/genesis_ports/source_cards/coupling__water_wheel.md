# Genesis Source Card: coupling__water_wheel

- Source: `external/genesis-world/examples/coupling/water_wheel.py`
- Category: `coupling`
- Source hash: `b03b5c1093f8`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/coupling/water_wheel.py builds a Genesis coupling example using Plane, URDF. Asset references: urdf/wheel/fancy_wheel.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `gs.materials`
- Options: `MPMOptions, PBDOptions, SPHOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Glass`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/wheel/fancy_wheel.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
