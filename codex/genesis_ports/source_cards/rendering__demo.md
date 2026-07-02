# Genesis Source Card: rendering__demo

- Source: `external/genesis-world/examples/rendering/demo.py`
- Category: `rendering`
- Source hash: `4fa23c4a6e9e`
- Portability: `partial`
- Conversion action: `visual_scene_port`
- Verification gate: `static_plus_headless_visual_gate`

## Source Semantics

examples/rendering/demo.py builds a Genesis rendering example using Mesh, Plane. Asset references: meshes/sphere.obj, meshes/wooden_sphere_OBJ/wooden_sphere.obj. Portability is `partial` via `visual_scene_port`.

## Genesis API Surface

- Morphs: `Mesh, Plane`
- Materials: `none`
- Options: `RigidOptions, ViewerOptions`
- Sensors: `none`
- Surfaces: `Aluminium, Emission, Glass, Gold, Iron, Rough, Smooth`
- Renderers: `RayTracer`
- Flags: `camera_or_rendering, mesh_or_stage_asset`

## Asset References

- `meshes/sphere.obj`
- `meshes/wooden_sphere_OBJ/wooden_sphere.obj`

## PyChrono Strategy

Port the rigid scene and replace camera/rendering calls with Irrlicht visualization and capture hooks.

## Known Limitations

- Rendering API is not a physics requirement; verify via visual capture only after the physics gate passes.
