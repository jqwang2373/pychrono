# MuJoCo Menagerie to PyChrono Demo Ports

This folder is generated from the local `external/mujoco_menagerie` checkout.
Each portable entry is a visual/asset import demo: MJCF hierarchy, mesh assets,
materials, poses, and common visual primitives are loaded into PyChrono.
The demos intentionally do not claim full MuJoCo dynamics equivalence for
actuators, tendons, contacts, or sensors.

- Portable demos: 5
- Skipped candidates: 0
- Catalog: `catalog/portable_catalog.json`
- Screenshots: `screenshots/`
- Contact sheets: `contact_sheets/`

Run one demo:

```bash
conda run -n chrono python codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py --no-vis --duration 0.05
```

Capture the portable set:

```bash
conda run -n chrono python codex/cross_sim_ports/tools/capture_mujoco_menagerie_pychrono_demos.py
```

## Portable Demos

| Demo | Source XML | Mesh geoms | Primitive geoms |
|---|---|---:|---:|
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos_smoke/demos/agilex_piper_piper.py` | `external/mujoco_menagerie/agilex_piper/piper.xml` | 77 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos_smoke/demos/agility_cassie_cassie.py` | `external/mujoco_menagerie/agility_cassie/cassie.xml` | 25 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos_smoke/demos/aloha_aloha.py` | `external/mujoco_menagerie/aloha/aloha.xml` | 24 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos_smoke/demos/anybotics_anymal_b_anymal_b.py` | `external/mujoco_menagerie/anybotics_anymal_b/anymal_b.xml` | 92 | 0 |
| `codex/cross_sim_ports/mujoco_menagerie_pychrono_demos_smoke/demos/anybotics_anymal_c_anymal_c.py` | `external/mujoco_menagerie/anybotics_anymal_c/anymal_c.xml` | 50 | 0 |
