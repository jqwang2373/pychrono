# Genesis Source Card: sap_coupling__franka_grasp_fem_sphere

- Source: `external/genesis-world/examples/sap_coupling/franka_grasp_fem_sphere.py`
- Category: `sap_coupling`
- Source hash: `07b3cabc1d25`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/sap_coupling/franka_grasp_fem_sphere.py builds a Genesis sap_coupling example using MJCF, Sphere. Asset references: xml/franka_emika_panda/panda.xml. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `MJCF, Sphere`
- Materials: `gs.materials.FEM.Elastic, gs.materials.Rigid`
- Options: `FEMOptions, RigidOptions, SAPCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env, mjcf_asset, mjcf_file_ref, soft_fluid_or_deformable`

## Asset References

- `xml/franka_emika_panda/panda.xml`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
