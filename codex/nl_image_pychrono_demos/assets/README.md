# NL/Image-to-PyChrono Asset Library

This folder stores downloaded and curated assets for richer PyChrono scene demos.

## Downloaded Asset Sources

### Kenney CC0 3D Kits

Downloaded packages:

- `factory-kit`
- `furniture-kit`
- `food-kit`
- `car-kit`
- `modular-space-kit`
- `pirate-kit`

License: Creative Commons Zero (CC0). Each extracted package includes its original `License.txt`.

Curated manifest:

- `curated/kenney/manifest.json`

The curated folder copies selected `.obj`, `.mtl`, `.glb`, and texture files into stable paths without spaces. Use the `.obj` paths first for PyChrono/Irrlicht via `chrono.ChVisualShapeModelFile`.

### ambientCG CC0 PBR Textures

Downloaded 1K JPG packages:

- `Concrete019`
- `WoodFloor041`
- `Metal032`
- `Road012A`
- `Tiles074`
- `Cardboard002`

License: Creative Commons CC0 1.0 Universal. Source license page was saved under `downloads/ambientcg/LICENSE_page.html`.

Curated manifest:

- `curated/textures/ambientcg/manifest.json`

Use `*_Color.jpg` as the first pass for Irrlicht textures. Normal, roughness, displacement, ambient occlusion, and metalness channels are retained for later renderer/conversion workflows.

### MuJoCo Menagerie Robot Assets

The repository already contains `external/mujoco_menagerie`, with high-quality robot meshes and MJCF files. Licenses vary by robot, so use the per-robot `LICENSE` file.

Curated manifest:

- `curated/mujoco_menagerie/manifest.json`

Recommended first robot assets for PyChrono import/conversion demos:

- `boston_dynamics_spot`
- `unitree_go2`
- `anybotics_anymal_c`
- `franka_emika_panda`
- `kuka_iiwa_14`
- `universal_robots_ur5e`
- `skydio_x2`
- `hello_robot_stretch`

## PyChrono Smoke Test

Run:

```bash
conda run -n chrono python codex/nl_image_pychrono_demos/assets/tools/pychrono_asset_smoke.py --limit 20
```

This loads curated Kenney OBJ models through `chrono.ChVisualShapeModelFile` and advances one Chrono step.

## Notes

- `downloads/` keeps original upstream archives and pages for provenance.
- `curated/` is the stable path for generated demos.
- Meshes are visual assets first; collision geometry should still be simple Chrono primitives or simplified convex/trimesh proxies.
