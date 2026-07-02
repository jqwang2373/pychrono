# Genesis-to-PyChrono Semantic Port Batch

This directory contains a one-to-one semantic PyChrono port batch for the Genesis examples cloned at:

- Source repo: `external/genesis-world`
- Source commit: `616b583ef222bb4eb7b95782126d3e4003dc9b70`
- Genesis example files scanned: `116`

The conversion is intentionally explicit about exact versus semantic coverage. Rigid/contact examples are mapped to PyChrono rigid dynamics. MJCF robot examples attempt Genesis MJCF asset import and fall back to a serial-arm semantic model when needed. URDF/quadruped examples use a PyChrono quadruped semantic dynamics model unless a direct parser path is added later. Drone examples use a body-force quadrotor surrogate. Soft, fluid, FEM, PBD, SPH, IPC, and differentiable examples are represented as bounded PyChrono surrogate scenes with limitations recorded in their source cards.

## Artifacts

- `catalog/genesis_examples_inventory.json`: machine-readable inventory and classification.
- `catalog/genesis_examples_inventory.md`: human-readable per-example conversion plan.
- `catalog/genesis_portability_matrix.md`: category-by-portability matrix.
- `source_cards/*.md`: one source card per Genesis example.
- `ports/*.py`: one runnable PyChrono wrapper per Genesis example.
- `ports/genesis_semantic_port_common.py`: shared PyChrono runtime and builders.
- `validation/genesis_ports_validation.json`: verifier output.
- `validation/genesis_ports_validation.md`: human-readable verifier report.

## Current Coverage

| conversion action | count | verifier status |
|---|---:|---|
| `drone_force_dynamics_port` | 7 | pass |
| `manual_source_card_first` | 2 | pass as review artifact |
| `mjcf_semantic_robot_port` | 39 | pass |
| `rigid_contact_dynamics_port` | 14 | pass |
| `semantic_surrogate_port` | 27 | pass |
| `sensor_diagnostic_port` | 9 | pass |
| `urdf_import_or_semantic_port` | 14 | pass |
| `visual_scene_port` | 4 | pass |

Full batch verifier result:

```bash
conda run -n chrono python codex/genesis_ports/tools/validate_genesis_ports.py --duration 0.01
```

Result: `validated=116 pass=116 fail=0`.

Single-port examples:

```bash
conda run -n chrono python codex/genesis_ports/ports/collision__pyramid.py --no-vis --duration 0.03
conda run -n chrono python codex/genesis_ports/ports/rigid__single_franka.py --no-vis --duration 0.03
conda run -n chrono python codex/genesis_ports/ports/drone__fly.py --no-vis --duration 0.03
conda run -n chrono python codex/genesis_ports/ports/kinematic__go2_kinematic.py --no-vis --duration 0.03
```

## Limitations

These are not all exact simulator-equivalence ports. Genesis-specific differentiability, RL policy training/evaluation harnesses, viewer plugins, soft/fluid solvers, tactile/lidar/camera sensor APIs, and USD stage import are represented by PyChrono semantic or diagnostic approximations. Each source card records the specific limitation and the verification gate used.
