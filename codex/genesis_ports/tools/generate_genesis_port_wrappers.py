#!/usr/bin/env python3
"""Generate one thin PyChrono wrapper per Genesis example inventory record."""

from __future__ import annotations

import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
INVENTORY = REPO_ROOT / "codex" / "genesis_ports" / "catalog" / "genesis_examples_inventory.json"
PORTS_DIR = REPO_ROOT / "codex" / "genesis_ports" / "ports"
COMMON_NAME = "genesis_semantic_port_common.py"


def wrapper_text(example_id: str, source: str) -> str:
    return f'''"""Semantic PyChrono port wrapper for Genesis source `{source}`."""

from genesis_semantic_port_common import main_for_example


if __name__ == "__main__":
    main_for_example("{example_id}")
'''


def main() -> None:
    payload = json.loads(INVENTORY.read_text(encoding="utf-8"))
    PORTS_DIR.mkdir(parents=True, exist_ok=True)
    written = 0
    for record in payload["records"]:
        path = PORTS_DIR / f"{record['example_id']}.py"
        path.write_text(wrapper_text(record["example_id"], record["relative_path"]), encoding="utf-8")
        written += 1

    readme = [
        "# Genesis Semantic PyChrono Ports",
        "",
        "Each file in this directory is a thin wrapper around `genesis_semantic_port_common.py`.",
        "The wrappers are generated from `catalog/genesis_examples_inventory.json` and keep a one-to-one artifact for every Genesis example scanned.",
        "",
        "Validation command pattern:",
        "",
        "```bash",
        "conda run -n chrono python codex/genesis_ports/ports/<example_id>.py --no-vis --duration 0.05",
        "```",
        "",
        "Port classes are semantic, not all exact. `metadata_only` entries document Genesis examples that require training logs, policies, interactive viewers, or runtime APIs outside the current PyChrono port surface.",
        "",
        f"Generated wrappers: `{written}`",
    ]
    (PORTS_DIR / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    print(f"wrote {written} wrappers in {PORTS_DIR}")


if __name__ == "__main__":
    main()
