# Genesis Source Card: rendering__speed_test

- Source: `external/genesis-world/examples/rendering/speed_test.py`
- Category: `rendering`
- Source hash: `918315b82475`
- Portability: `partial`
- Conversion action: `visual_scene_port`
- Verification gate: `static_plus_headless_visual_gate`

## Source Semantics

examples/rendering/speed_test.py builds a Genesis rendering example using Box, Plane. Asset references: no external asset refs. Portability is `partial` via `visual_scene_port`.

## Genesis API Surface

- Morphs: `Box, Plane`
- Materials: `none`
- Options: `RigidOptions, VisOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `camera_or_rendering, gpu_or_multi_env`

## Asset References

- None.

## PyChrono Strategy

Port the rigid scene and replace camera/rendering calls with Irrlicht visualization and capture hooks.

## Known Limitations

- Rendering API is not a physics requirement; verify via visual capture only after the physics gate passes.
