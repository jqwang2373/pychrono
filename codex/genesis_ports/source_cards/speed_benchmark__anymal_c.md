# Genesis Source Card: speed_benchmark__anymal_c

- Source: `external/genesis-world/examples/speed_benchmark/anymal_c.py`
- Category: `speed_benchmark`
- Source hash: `2737cfb820ad`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/speed_benchmark/anymal_c.py builds a Genesis speed_benchmark example using Plane, URDF. Asset references: urdf/anymal_c/urdf/anymal_c.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Plane, URDF`
- Materials: `none`
- Options: `RigidOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `batched_envs, gpu_or_multi_env, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/anymal_c/urdf/anymal_c.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
