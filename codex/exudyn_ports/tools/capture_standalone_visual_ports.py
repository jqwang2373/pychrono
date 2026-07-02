from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

from capture_visual_ports import X11


REPO_ROOT = Path(__file__).resolve().parents[3]
PORT_DIR = REPO_ROOT / "codex/exudyn_ports/ports"

PORTS = {
    "mass_point_force": {
        "file": "mass_point_force.py",
        "title": "EXUDYN port: mass point with tiny force",
        "settle": 1.0,
    },
    "spring_pendulum": {
        "file": "spring_pendulum.py",
        "title": "EXUDYN port: stiff spring pendulum",
        "settle": 1.2,
    },
    "newtons_cradle_restitution": {
        "file": "newtons_cradle_restitution.py",
        "title": "EXUDYN port: Newton cradle restitution comparison",
        "settle": 1.2,
    },
    "n_mass_oscillator": {
        "file": "n_mass_oscillator.py",
        "title": "EXUDYN port: n-mass oscillator",
        "settle": 1.2,
    },
    "slider_crank": {
        "file": "slider_crank.py",
        "title": "EXUDYN port: slider crank",
        "settle": 1.2,
    },
}


def capture_port(name: str, out_dir: Path, timeout: float) -> None:
    config = PORTS[name]
    proc = subprocess.Popen(
        [sys.executable, str(PORT_DIR / config["file"])],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    x11 = X11()
    try:
        window_id = None
        deadline = time.time() + timeout
        while time.time() < deadline:
            window_id = x11.find_window(config["title"])
            if window_id is not None:
                break
            time.sleep(0.2)

        if window_id is None:
            fallback = x11.largest_render_window()
            if fallback is None:
                raise RuntimeError(f"{name}: no Irrlicht/OpenGL window found")
            _, window_id, width, height, window_name = fallback
            print(
                f"{name}: title lookup failed; using viewable window "
                f"{window_id:#x} {width}x{height} {window_name!r}",
                flush=True,
            )

        time.sleep(config["settle"])
        out_path = out_dir / f"{name}.png"
        size = x11.capture(window_id, out_path)
        print(f"{name}: captured {out_path} size={size[0]}x{size[1]}", flush=True)
    finally:
        x11.close()
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
        time.sleep(0.3)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ports", nargs="*", choices=sorted(PORTS))
    parser.add_argument("--out-dir", default="/tmp/exudyn_standalone_captures")
    parser.add_argument("--timeout", type=float, default=10.0)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for port in args.ports or sorted(PORTS):
        capture_port(port, out_dir, args.timeout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
