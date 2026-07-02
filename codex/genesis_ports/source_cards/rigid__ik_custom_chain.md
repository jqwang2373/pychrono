# Genesis Source Card: rigid__ik_custom_chain

- Source: `external/genesis-world/examples/rigid/ik_custom_chain.py`
- Category: `rigid`
- Source hash: `52f064fefeef`
- Portability: `direct_or_partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/ik_custom_chain.py builds a Genesis rigid example using Mesh, URDF. Asset references: meshes/axis.obj, urdf/shadow_hand/shadow_hand.urdf. Portability is `direct_or_partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `Mesh, URDF`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Default, Reflective`
- Renderers: `none`
- Flags: `mesh_or_stage_asset, urdf_asset, urdf_file_ref`

## Asset References

- `meshes/axis.obj`
- `urdf/shadow_hand/shadow_hand.urdf`

## PyChrono Strategy

Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.

## Known Limitations

- Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.
