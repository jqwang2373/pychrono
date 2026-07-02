# Genesis Source Card: coupling__sand_wheel

- Source: `external/genesis-world/examples/coupling/sand_wheel.py`
- Category: `coupling`
- Source hash: `afe8f5e00f26`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/coupling/sand_wheel.py builds a Genesis coupling example using URDF. Asset references: urdf/plane/plane.urdf, urdf/wheel/wheel.urdf. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `URDF`
- Materials: `gs.materials.MPM.Sand, gs.materials.Rigid`
- Options: `MPMOptions, SimOptions, ViewerOptions, VisOptions`
- Sensors: `none`
- Surfaces: `Rough`
- Renderers: `none`
- Flags: `batched_envs, camera_or_rendering, soft_fluid_or_deformable, urdf_asset, urdf_file_ref`

## Asset References

- `urdf/plane/plane.urdf`
- `urdf/wheel/wheel.urdf`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
