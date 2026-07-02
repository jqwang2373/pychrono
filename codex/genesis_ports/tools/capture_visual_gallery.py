#!/usr/bin/env python3
"""Capture Genesis semantic PyChrono ports as X11 screenshots."""

from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import json
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageStat


REPO_ROOT = Path(__file__).resolve().parents[3]
PORT_DIR = REPO_ROOT / "codex" / "genesis_ports" / "ports"
OUT_DIR = REPO_ROOT / "codex" / "genesis_ports" / "visual_gallery"
ALL_OUT_DIR = REPO_ROOT / "codex" / "genesis_ports" / "visual_gallery_all"
INVENTORY = REPO_ROOT / "codex" / "genesis_ports" / "catalog" / "genesis_examples_inventory.json"
EXUDYN_TOOL_DIR = REPO_ROOT / "codex" / "exudyn_ports" / "tools"

if str(EXUDYN_TOOL_DIR) not in sys.path:
    sys.path.insert(0, str(EXUDYN_TOOL_DIR))

from capture_visual_ports import X11  # noqa: E402


_X_ERROR_HANDLER = None


def install_x11_error_handler() -> None:
    """Prevent transient BadWindow errors from aborting long gallery captures."""
    global _X_ERROR_HANDLER
    lib_path = ctypes.util.find_library("X11")
    if not lib_path:
        return
    lib = ctypes.CDLL(lib_path)
    handler_type = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p)

    def _ignore_x_error(_display, _event):
        return 0

    _X_ERROR_HANDLER = handler_type(_ignore_x_error)
    lib.XSetErrorHandler.argtypes = [handler_type]
    lib.XSetErrorHandler.restype = handler_type
    lib.XSetErrorHandler(_X_ERROR_HANDLER)


PORTS = {
    "collision__pyramid": {
        "file": "collision__pyramid.py",
        "caption": "Rigid contact pyramid translated from Genesis collision/pyramid.py",
        "settle": 1.1,
        "duration": 2.0,
    },
    "rigid__single_franka": {
        "file": "rigid__single_franka.py",
        "caption": "Genesis MJCF Franka asset imported into a PyChrono visual scene",
        "settle": 1.5,
        "duration": 2.0,
    },
    "drone__fly": {
        "file": "drone__fly.py",
        "caption": "Quadrotor force-dynamics surrogate for Genesis drone/fly.py",
        "settle": 1.0,
        "duration": 2.0,
    },
    "kinematic__go2_kinematic": {
        "file": "kinematic__go2_kinematic.py",
        "caption": "Quadruped semantic dynamics surrogate for Genesis Go2 URDF scene",
        "settle": 1.0,
        "duration": 2.0,
    },
    "tutorials__sph_liquid": {
        "file": "tutorials__sph_liquid.py",
        "caption": "Soft/fluid semantic particle surrogate for Genesis SPH tutorial",
        "settle": 1.0,
        "duration": 2.0,
    },
}


def load_inventory() -> list[dict]:
    payload = json.loads(INVENTORY.read_text(encoding="utf-8"))
    return sorted(payload["records"], key=lambda item: item["relative_path"])


def caption_from_record(record: dict) -> str:
    return (
        f"{record['conversion_action']} for Genesis `{record['relative_path']}` "
        f"({record['portability']}, gate `{record['verification_gate']}`)."
    )


def timing_for_action(action: str) -> tuple[float, float]:
    if action == "mjcf_semantic_robot_port":
        return 1.4, 2.0
    if action == "drone_force_dynamics_port":
        return 0.9, 2.0
    if action == "urdf_import_or_semantic_port":
        return 0.9, 2.0
    if action == "semantic_surrogate_port":
        return 0.8, 1.8
    if action == "rigid_contact_dynamics_port":
        return 0.8, 1.8
    return 0.8, 1.8


def all_port_configs() -> dict[str, dict]:
    configs = {}
    for record in load_inventory():
        settle, duration = timing_for_action(record["conversion_action"])
        configs[record["example_id"]] = {
            "file": f"{record['example_id']}.py",
            "caption": caption_from_record(record),
            "settle": settle,
            "duration": duration,
            "source": record["relative_path"],
            "action": record["conversion_action"],
            "portability": record["portability"],
        }
    return configs


def image_stats(path: Path) -> dict:
    img = Image.open(path).convert("RGB")
    stat = ImageStat.Stat(img)
    return {
        "width": img.width,
        "height": img.height,
        "mean_rgb": [round(v, 2) for v in stat.mean],
        "stddev_rgb": [round(v, 2) for v in stat.stddev],
        "bbox": img.getbbox(),
    }


def capture_one(name: str, config: dict, out_dir: Path, python_cmd: str, timeout: float, skip_existing: bool) -> dict:
    title = f"Genesis-to-PyChrono: {name}"
    out_path = out_dir / f"{name}.png"
    if skip_existing and out_path.exists():
        stats = image_stats(out_path)
        print(f"{name}: skipped existing {out_path} mean={stats['mean_rgb']}", flush=True)
        return {
            "name": name,
            "source_file": str(PORT_DIR / config["file"]),
            "source": config.get("source"),
            "action": config.get("action"),
            "portability": config.get("portability"),
            "caption": config["caption"],
            "image": str(out_path.relative_to(REPO_ROOT)),
            "captured_size": [stats["width"], stats["height"]],
            "stats": stats,
            "status": "skipped_existing",
        }
    proc = subprocess.Popen(
        [python_cmd, str(PORT_DIR / config["file"]), "--duration", str(config["duration"])],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    x11 = X11()
    try:
        window_id = None
        deadline = time.time() + timeout
        while time.time() < deadline:
            window_id = x11.find_window(title)
            if window_id is not None:
                break
            time.sleep(0.2)
        if window_id is None:
            fallback = x11.largest_render_window()
            if fallback is None:
                raise RuntimeError(f"{name}: no Irrlicht/OpenGL window found")
            _, window_id, width, height, window_name = fallback
            print(f"{name}: title lookup failed; using {window_id:#x} {width}x{height} {window_name!r}", flush=True)

        time.sleep(float(config["settle"]))
        width, height = x11.capture(window_id, out_path)
        stats = image_stats(out_path)
        result = {
            "name": name,
            "source_file": str(PORT_DIR / config["file"]),
            "source": config.get("source"),
            "action": config.get("action"),
            "portability": config.get("portability"),
            "caption": config["caption"],
            "image": str(out_path.relative_to(REPO_ROOT)),
            "captured_size": [width, height],
            "stats": stats,
            "status": "captured",
        }
        print(f"{name}: captured {out_path} size={width}x{height} mean={stats['mean_rgb']}", flush=True)
        return result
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
    install_x11_error_handler()
    parser = argparse.ArgumentParser()
    parser.add_argument("ports", nargs="*", help="Example IDs to capture. Defaults to representative set unless --all is used.")
    parser.add_argument("--all", action="store_true", help="Capture every record in the Genesis inventory.")
    parser.add_argument("--out-dir", default=None)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--skip-existing", action="store_true")
    args = parser.parse_args()

    configs = all_port_configs() if args.all else dict(PORTS)
    if args.ports:
        missing = sorted(set(args.ports) - set(configs))
        if missing:
            raise SystemExit(f"unknown port ids: {', '.join(missing)}")
        selected = args.ports
    else:
        selected = list(configs)

    out_dir = Path(args.out_dir) if args.out_dir else (ALL_OUT_DIR if args.all else OUT_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    results = []
    failures = []
    for index, name in enumerate(selected, 1):
        try:
            print(f"[{index}/{len(selected)}] {name}", flush=True)
            results.append(capture_one(name, configs[name], out_dir, args.python, args.timeout, args.skip_existing))
        except Exception as exc:  # noqa: BLE001
            failure = {
                "name": name,
                "source_file": str(PORT_DIR / configs[name]["file"]),
                "source": configs[name].get("source"),
                "action": configs[name].get("action"),
                "portability": configs[name].get("portability"),
                "caption": configs[name]["caption"],
                "status": "failed",
                "error": f"{type(exc).__name__}: {exc}",
            }
            failures.append(failure)
            results.append(failure)
            print(f"{name}: FAILED {failure['error']}", flush=True)

    captured = [result for result in results if result["status"] in {"captured", "skipped_existing"}]
    manifest = {
        "all_inventory": bool(args.all),
        "selected_count": len(selected),
        "captured_count": len(captured),
        "failed_count": len(failures),
        "captures": results,
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    lines = [
        "# Genesis Visual Gallery",
        "",
        f"- Selected ports: `{len(selected)}`",
        f"- Captured or reused images: `{len(captured)}`",
        f"- Failures: `{len(failures)}`",
        "",
    ]
    for result in results:
        lines.append(f"## {result['name']}")
        lines.append("")
        lines.append(result["caption"])
        lines.append("")
        if result["status"] in {"captured", "skipped_existing"}:
            lines.append(f"![{result['name']}]({Path(result['image']).name})")
            lines.append("")
            lines.append(
                f"`status={result['status']}` `source={result.get('source')}` "
                f"`action={result.get('action')}` `mean={result['stats']['mean_rgb']}` "
                f"`stddev={result['stats']['stddev_rgb']}`"
            )
        else:
            lines.append(f"`FAILED: {result['error']}`")
        lines.append("")
    (out_dir / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote manifest: {out_dir / 'manifest.json'}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
