# Genesis Source Card: IPC_Solver__ipc_objects_falling

- Source: `external/genesis-world/examples/IPC_Solver/ipc_objects_falling.py`
- Category: `IPC_Solver`
- Source hash: `a9c0bf803f93`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/IPC_Solver/ipc_objects_falling.py builds a Genesis IPC_Solver example using Box, Mesh, Plane, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Mesh, Plane, Sphere`
- Materials: `gs.materials.FEM.Cloth, gs.materials.FEM.Elastic, gs.materials.Rigid`
- Options: `IPCCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Plastic`
- Renderers: `none`
- Flags: `batched_envs, mesh_or_stage_asset, soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
