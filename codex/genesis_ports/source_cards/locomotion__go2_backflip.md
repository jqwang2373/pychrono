# Genesis Source Card: locomotion__go2_backflip

- Source: `external/genesis-world/examples/locomotion/go2_backflip.py`
- Category: `locomotion`
- Source hash: `3cf87e899f0b`
- Portability: `partial`
- Conversion action: `urdf_import_or_semantic_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/locomotion/go2_backflip.py builds a Genesis locomotion example using Genesis scene. Asset references: no external asset refs. Portability is `partial` via `urdf_import_or_semantic_port`.

## Genesis API Surface

- Morphs: `none`
- Materials: `none`
- Options: `none`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `rl_or_training_harness`

## Asset References

- None.

## PyChrono Strategy

Reproduce the quadruped scene with PyChrono primitives and gait/contact diagnostics; use URDF import only when runtime support is available.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis locomotion policy execution is not ported; the robot body and gait proxy are represented in PyChrono.
