# Genesis Source Card: IPC_Solver__ipc_momentum

- Source: `external/genesis-world/examples/IPC_Solver/ipc_momentum.py`
- Category: `IPC_Solver`
- Source hash: `d23311046154`
- Portability: `surrogate`
- Conversion action: `semantic_surrogate_port`
- Verification gate: `static_plus_headless_surrogate_gate`

## Source Semantics

examples/IPC_Solver/ipc_momentum.py builds a Genesis IPC_Solver example using Box, Sphere. Asset references: no external asset refs. Portability is `surrogate` via `semantic_surrogate_port`.

## Genesis API Surface

- Morphs: `Box, Sphere`
- Materials: `gs.materials.FEM.Elastic, gs.materials.Rigid`
- Options: `IPCCouplerOptions, SimOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Plastic`
- Renderers: `none`
- Flags: `soft_fluid_or_deformable`

## Asset References

- None.

## PyChrono Strategy

Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.

## Known Limitations

- Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.
