# Genesis Source Card: sap_coupling__fem_fixed_constraint

- Source: `external/genesis-world/examples/sap_coupling/fem_fixed_constraint.py`
- Category: `sap_coupling`
- Source hash: `efd9125b726a`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/sap_coupling/fem_fixed_constraint.py builds a Genesis sap_coupling example using Mesh. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Mesh`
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
