from __future__ import annotations

import argparse
import time
from pathlib import Path

from PIL import Image, ImageStat
from Xlib import X, display


def window_name(win) -> str:
    try:
        name = win.get_wm_name()
        return name or ""
    except Exception:
        return ""


def walk_windows(win):
    yield win
    try:
        children = win.query_tree().children
    except Exception:
        return
    for child in children:
        yield from walk_windows(child)


def find_window(title_part: str):
    disp = display.Display()
    root = disp.screen().root
    title_lower = title_part.lower()
    for win in walk_windows(root):
        if title_lower in window_name(win).lower():
            return disp, win
    disp.close()
    raise RuntimeError(f"no X11 window title contains {title_part!r}")


def capture_window(title_part: str, output: Path, delay: float) -> None:
    time.sleep(delay)
    disp, win = find_window(title_part)
    try:
        win.map()
        win.raise_window()
        disp.sync()
    except Exception:
        pass

    geom = win.get_geometry()
    width, height = int(geom.width), int(geom.height)
    raw = win.get_image(0, 0, width, height, X.ZPixmap, 0xFFFFFFFF)
    data = raw.data
    if raw.depth == 24 or raw.bits_per_pixel == 32:
        img = Image.frombytes("RGB", (width, height), data, "raw", "BGRX")
    elif raw.bits_per_pixel == 24:
        img = Image.frombytes("RGB", (width, height), data, "raw", "BGR")
    else:
        raise RuntimeError(f"unsupported X image depth={raw.depth} bits_per_pixel={raw.bits_per_pixel}")

    output.parent.mkdir(parents=True, exist_ok=True)
    img.save(output)
    mean = ImageStat.Stat(img).mean
    print(f"captured={output} size={width}x{height} mean=({mean[0]:.2f},{mean[1]:.2f},{mean[2]:.2f}) bbox={img.getbbox()}")
    disp.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--delay", type=float, default=0.5)
    args = parser.parse_args()
    capture_window(args.title, Path(args.output), args.delay)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
