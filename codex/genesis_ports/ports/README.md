# Genesis Semantic PyChrono Ports

Each file in this directory is a thin wrapper around `genesis_semantic_port_common.py`.
The wrappers are generated from `catalog/genesis_examples_inventory.json` and keep a one-to-one artifact for every Genesis example scanned.

Validation command pattern:

```bash
conda run -n chrono python codex/genesis_ports/ports/<example_id>.py --no-vis --duration 0.05
```

Port classes are semantic, not all exact. `metadata_only` entries document Genesis examples that require training logs, policies, interactive viewers, or runtime APIs outside the current PyChrono port surface.

Generated wrappers: `116`
