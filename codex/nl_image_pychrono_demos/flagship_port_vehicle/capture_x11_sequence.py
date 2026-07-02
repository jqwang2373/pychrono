from __future__ import annotations

import argparse
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageStat
from Xlib import X, display


def window_name(win) -> str:
    try:
        return win.get_wm_name() or ""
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
    needle = title_part.lower()
    for win in walk_windows(root):
        if needle in window_name(win).lower():
            return disp, win
    disp.close()
    raise RuntimeError(f"no X11 window title contains {title_part!r}")


def frame_from_window(win) -> Image.Image:
    geom = win.get_geometry()
    width, height = int(geom.width), int(geom.height)
    raw = win.get_image(0, 0, width, height, X.ZPixmap, 0xFFFFFFFF)
    if raw.depth == 24 or raw.bits_per_pixel == 32:
        return Image.frombytes("RGB", (width, height), raw.data, "raw", "BGRX")
    if raw.bits_per_pixel == 24:
        return Image.frombytes("RGB", (width, height), raw.data, "raw", "BGR")
    raise RuntimeError(f"unsupported X image depth={raw.depth} bits_per_pixel={raw.bits_per_pixel}")


def resize_frame(img: Image.Image, width: int | None) -> Image.Image:
    if not width or img.width <= width:
        return img
    height = round(img.height * width / img.width)
    return img.resize((width, height), Image.Resampling.LANCZOS)


def add_timecode(img: Image.Image, t: float) -> Image.Image:
    out = img.convert("RGB")
    draw = ImageDraw.Draw(out)
    try:
        ft = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 18)
    except OSError:
        ft = ImageFont.load_default()
    text = f"PyChrono full simulation  t={t:05.2f}s"
    draw.rounded_rectangle((14, 12, 340, 48), radius=8, fill=(0, 0, 0), outline=(245, 214, 70), width=1)
    draw.text((25, 20), text, fill=(255, 255, 255), font=ft)
    return out


def save_gif(frames: list[Image.Image], path: Path, fps: float) -> None:
    if not frames:
        raise RuntimeError("no frames captured")
    duration_ms = round(1000 / fps)
    path.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--title", required=True)
    parser.add_argument("--frames-dir", required=True)
    parser.add_argument("--gif", required=True)
    parser.add_argument("--fps", type=float, default=8.0)
    parser.add_argument("--seconds", type=float, default=12.0)
    parser.add_argument("--delay", type=float, default=0.0)
    parser.add_argument("--resize-width", type=int, default=960)
    args = parser.parse_args()

    time.sleep(args.delay)
    frames_dir = Path(args.frames_dir)
    frames_dir.mkdir(parents=True, exist_ok=True)
    disp, win = find_window(args.title)
    try:
        win.map()
        win.raise_window()
        disp.sync()
    except Exception:
        pass

    total = max(1, int(round(args.seconds * args.fps)))
    period = 1.0 / args.fps
    frames: list[Image.Image] = []
    start = time.time()
    for i in range(total):
        target = start + i * period
        now = time.time()
        if target > now:
            time.sleep(target - now)
        img = resize_frame(frame_from_window(win), args.resize_width)
        img = add_timecode(img, i * period)
        frame_path = frames_dir / f"frame_{i:04d}.png"
        img.save(frame_path)
        frames.append(img)
    gif_path = Path(args.gif)
    save_gif(frames, gif_path, args.fps)
    mean = ImageStat.Stat(frames[len(frames) // 2]).mean
    print(f"frames={len(frames)} dir={frames_dir} gif={gif_path} mid_mean=({mean[0]:.1f},{mean[1]:.1f},{mean[2]:.1f})")
    disp.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
