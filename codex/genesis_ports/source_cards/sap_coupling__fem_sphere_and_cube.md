# Genesis Source Card: sap_coupling__fem_sphere_and_cube

- Source: `external/genesis-world/examples/sap_coupling/fem_sphere_and_cube.py`
- Category: `sap_coupling`
- Source hash: `dcefa978f076`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/sap_coupling/fem_sphere_and_cube.py builds a Genesis sap_coupling example using Mesh, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh, Sphere`
- Materials: `gs.materials.FEM.Elastic`
- Options: `FEMOptions, SAPCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
