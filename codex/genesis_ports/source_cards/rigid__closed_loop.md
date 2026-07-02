# Genesis Source Card: rigid__closed_loop

- Source: `external/genesis-world/examples/rigid/closed_loop.py`
- Category: `rigid`
- Source hash: `74a35e43b62c`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/rigid/closed_loop.py builds a Genesis rigid example using MJCF. Asset references: xml/four_bar_linkage.xml, xml/four_bar_linkage_weld.xml. Portability is `partial` via `mjcf_semantic_robot_port`.

## Genesis API Surface

- Morphs: `MJCF`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `mjcf_asset, mjcf_file_ref`

## Asset References

- `xml/four_bar_linkage.xml`
- `xml/four_bar_linkage_weld.xml`

## PyChrono Strategy

Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.

## Known Limitations

- PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.
