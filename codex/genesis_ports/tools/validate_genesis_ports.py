#!/usr/bin/env python3
"""Batch-validate generated Genesis semantic PyChrono ports."""

from __future__ import annotations

import argparse
import json
import math
import sys
import traceback
from collections import Counter
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PORTS_DIR = REPO_ROOT / "codex" / "genesis_ports" / "ports"
VALIDATION_DIR = REPO_ROOT / "codex" / "genesis_ports" / "validation"

if str(PORTS_DIR) not in sys.path:
    sys.path.insert(0, str(PORTS_DIR))

import genesis_semantic_port_common as common  # noqa: E402


def finite_positions(system) -> bool:
    for body in system.GetBodies():
        pos = body.GetPos()
        if not (math.isfinite(pos.x) and math.isfinite(pos.y) and math.isfinite(pos.z)):
            return False
    return True


def validate_record(record: dict, duration: float, step: float) -> dict:
    result = {
        "example_id": record["example_id"],
        "source": record["relative_path"],
        "portability": record["portability"],
        "action": record["conversion_action"],
        "gate": record["verification_gate"],
        "status": "fail",
        "mode": None,
        "bodies": 0,
        "links": 0,
        "time": 0.0,
        "finite_positions": False,
        "message": "",
    }
    try:
        scene = common.build_scene(record)
        while scene.system.GetChTime() < duration:
            if scene.update is not None:
                scene.update(scene.system.GetChTime())
            scene.system.DoStepDynamics(step)
        result["mode"] = scene.mode
        result["bodies"] = scene.system.GetNumBodies()
        result["links"] = scene.system.GetNumLinks()
        result["time"] = scene.system.GetChTime()
        result["finite_positions"] = finite_positions(scene.system)
        min_bodies = 1 if record["conversion_action"] == "metadata_only" else 2
        if result["bodies"] >= min_bodies and result["finite_positions"]:
            result["status"] = "pass"
            result["message"] = "headless build/step gate passed"
        else:
            result["message"] = f"insufficient bodies or non-finite state: min_bodies={min_bodies}"
    except Exception as exc:  # noqa: BLE001
        result["message"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc(limit=8)
    return result


def write_markdown(results: list[dict], duration: float, step: float) -> None:
    status_counts = Counter(result["status"] for result in results)
    action_counts = Counter((result["action"], result["status"]) for result in results)
    lines = [
        "# Genesis Ports Validation Report",
        "",
        f"- Records validated: `{len(results)}`",
        f"- Duration per record: `{duration}`",
        f"- Step size: `{step}`",
        f"- Passed: `{status_counts.get('pass', 0)}`",
        f"- Failed: `{status_counts.get('fail', 0)}`",
        "",
        "## Status By Action",
        "",
        "| action | pass | fail |",
        "|---|---:|---:|",
    ]
    actions = sorted({result["action"] for result in results})
    for action in actions:
        lines.append(f"| `{action}` | {action_counts.get((action, 'pass'), 0)} | {action_counts.get((action, 'fail'), 0)} |")

    lines += [
        "",
        "## Record Results",
        "",
        "| id | source | action | mode | bodies | status | message |",
        "|---|---|---|---|---:|---|---|",
    ]
    for result in results:
        message = result["message"].replace("|", "/")
        lines.append(
            f"| `{result['example_id']}` | `{result['source']}` | `{result['action']}` | "
            f"`{result['mode']}` | {result['bodies']} | `{result['status']}` | {message} |"
        )
    (VALIDATION_DIR / "genesis_ports_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.01)
    parser.add_argument("--step", type=float, default=0.001)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    VALIDATION_DIR.mkdir(parents=True, exist_ok=True)
    records = list(common.load_inventory().values())
    records.sort(key=lambda item: item["relative_path"])
    if args.limit:
        records = records[: args.limit]
    results = [validate_record(record, args.duration, args.step) for record in records]
    payload = {
        "duration": args.duration,
        "step": args.step,
        "records": results,
        "summary": dict(Counter(result["status"] for result in results)),
    }
    (VALIDATION_DIR / "genesis_ports_validation.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(results, args.duration, args.step)
    failed = [result for result in results if result["status"] != "pass"]
    print(f"validated={len(results)} pass={len(results) - len(failed)} fail={len(failed)}")
    if failed:
        for result in failed[:10]:
            print(f"FAIL {result['example_id']}: {result['message']}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
