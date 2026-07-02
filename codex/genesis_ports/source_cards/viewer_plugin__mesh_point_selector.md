# Genesis Source Card: viewer_plugin__mesh_point_selector

- Source: `external/genesis-world/examples/viewer_plugin/mesh_point_selector.py`
- Category: `viewer_plugin`
- Source hash: `39a263b1036a`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/viewer_plugin/mesh_point_selector.py builds a Genesis viewer_plugin example using URDF. Asset references: selected_points.csv, urdf/shadow_hand/shadow_hand.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `URDF`
- Materials: `none`
- Options: `ProfilingOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, gpu_or_multi_env, interactive_control, urdf_asset, urdf_file_ref`

## Asset References

- `selected_points.csv`
- `urdf/shadow_hand/shadow_hand.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
