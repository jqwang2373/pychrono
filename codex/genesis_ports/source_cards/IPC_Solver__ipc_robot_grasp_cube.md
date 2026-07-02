# Genesis Source Card: IPC_Solver__ipc_robot_grasp_cube

- Source: `external/genesis-world/examples/IPC_Solver/ipc_robot_grasp_cube.py`
- Category: `IPC_Solver`
- Source hash: `dca1f8545899`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/IPC_Solver/ipc_robot_grasp_cube.py builds a Genesis IPC_Solver example using Box, MJCF, Plane. Asset references: xml/franka_emika_panda/panda_non_overlap.xml. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Plane`
- Materials: `gs.materials.FEM.Elastic, gs.materials.Rigid`
- Options: `IPCCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Plastic`
- Renderers: `none`
- Flags: `mjcf_asset, mjcf_file_ref, soft_fluid_or_deformable`

## Asset References

- `xml/franka_emika_panda/panda_non_overlap.xml`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
