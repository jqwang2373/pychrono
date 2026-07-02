# Genesis Source Card: IPC_Solver__ipc_robot_cloth_teleop

- Source: `external/genesis-world/examples/IPC_Solver/ipc_robot_cloth_teleop.py`
- Category: `IPC_Solver`
- Source hash: `2b35e71162f2`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/IPC_Solver/ipc_robot_cloth_teleop.py builds a Genesis IPC_Solver example using Box, MJCF, Mesh, Plane. Asset references: xml/franka_emika_panda/panda_non_overlap.xml. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, MJCF, Mesh, Plane`
- Materials: `gs.materials.FEM.Cloth, gs.materials.Rigid`
- Options: `IPCCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Plastic`
- Renderers: `none`
- Flags: `interactive_control, mesh_or_stage_asset, mjcf_asset, mjcf_file_ref, soft_fluid_or_deformable`

## Asset References

- `xml/franka_emika_panda/panda_non_overlap.xml`

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
