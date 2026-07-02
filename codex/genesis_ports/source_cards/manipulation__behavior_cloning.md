# Genesis Source Card: manipulation__behavior_cloning

- Source: `external/genesis-world/examples/manipulation/behavior_cloning.py`
- Category: `manipulation`
- Source hash: `cd59e5845e0e`
- Portability: `partial`
- Conversion action: `mjcf_semantic_robot_port`
- Verification gate: `static_plus_headless_robot_gate`

## Source Semantics

examples/manipulation/behavior_cloning.py builds a Genesis manipulation example using Genesis scene. Asset references: no external asset refs. Portability is `partial` via `mjcf_semantic_robot_port`.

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

Recreate the manipulator scene with MJCF asset import where possible, otherwise use a PyChrono serial-arm fallback.

## Known Limitations

- RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.
- Genesis manipulation policy/data-loading harness is not ported; the robot/object scene is represented as a PyChrono semantic robot port.
