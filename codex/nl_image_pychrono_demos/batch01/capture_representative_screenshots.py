from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

from capture_x11_window import capture_window


ROOT = Path(__file__).resolve().parent
CASES = [
    ("01_kitchen_island_chain_reaction", "kitchen", "visual_evidence/01_kitchen_x11.png"),
    ("02_warehouse_forklift_pallet_storm", "warehouse", "visual_evidence/02_warehouse_x11.png"),
    ("03_container_port_crane_swing", "container port", "visual_evidence/03_port_x11.png"),
    ("05_airport_baggage_sorter", "airport", "visual_evidence/05_airport_x11.png"),
    ("30_space_station_cargo_bay", "space station", "visual_evidence/30_space_x11.png"),
]


def run_case(demo: str, title_part: str, output: str) -> None:
    proc = subprocess.Popen(
        [sys.executable, str(ROOT / "demos" / f"{demo}.py"), "--duration", "12.0"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        time.sleep(1.2)
        capture_window(title_part, ROOT / output, delay=0.0)
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
        if proc.stdout:
            lines = proc.stdout.read().splitlines()
            if lines:
                print(f"{demo}: {lines[-1]}")


def main() -> int:
    for demo, title_part, output in CASES:
        print(f"capturing {demo}")
        run_case(demo, title_part, output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
