from __future__ import annotations

import argparse
import ctypes
import gc
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont


REPO_ROOT = Path(__file__).resolve().parents[2]
EXUDYN_TOOLS = REPO_ROOT / "codex/exudyn_ports/tools"
SELECTED_FILE = (
    REPO_ROOT
    / "codex/exudyn_ports/visual_gallery/slide_mosaics/final_best_5x5"
    / "exudyn_validation_best_non_stock_5x5_selected_examples_v2.txt"
)
OUT_DIR = REPO_ROOT / "paper/chrono-agentic-simbench-ieeeaccess/figures/transfer_videos"

VIDEO_DURATION_OVERRIDES = {
    "shape_optimization": 2.3,
    "ngsolve_ffrf": 2.0,
    "crane_reeving_system": 1.0,
    "ancf_sliding_and_ale_joint_test": 1.4,
    "hydraulic_actuator_simple_test": 1.5,
    "fixed_fixed_ancf_ale_discrete_masses": 1.8,
    "spot_model": 2.0,
    "hydraulics_user_function": 1.5,
    "object_ffrf_reduced_order_show_modes": 1.5,
    "cam_follower_example": 1.2,
    "reeving_system_open": 1.0,
    "ale_ancf_pipe": 1.2,
}

sys.path.insert(0, str(EXUDYN_TOOLS))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import capture_visual_ports as capture  # noqa: E402
import pychrono.irrlicht as chronoirr  # noqa: E402
from build_transfer_mosaic_videos import save_mjpeg_avi  # noqa: E402


@dataclass(frozen=True)
class PortTile:
    name: str
    label: str


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


FONT_TITLE = font(44, True)
FONT_SUBTITLE = font(22)
FONT_LABEL = font(20)
FONT_LABEL_SMALL = font(16)


def read_selected_ports() -> list[PortTile]:
    tiles: list[PortTile] = []
    for line in SELECTED_FILE.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, label = line.split("\t", 1)
        tiles.append(PortTile(name, label))
    if len(tiles) != 25:
        raise RuntimeError(f"expected 25 selected EXUDYN ports, got {len(tiles)}")
    return tiles


def choose_tiles(all_tiles: list[PortTile], ports: list[str] | None, limit: int | None) -> list[PortTile]:
    if ports:
        label_by_name = {tile.name: tile.label for tile in all_tiles}
        unknown = [name for name in ports if name not in label_by_name]
        if unknown:
            raise RuntimeError(f"unknown selected port(s): {', '.join(unknown)}")
        selected = [PortTile(name, label_by_name[name]) for name in ports]
    else:
        selected = list(all_tiles)
    if limit is not None:
        selected = selected[:limit]
    return selected


def grid_shape(n: int) -> tuple[int, int]:
    if n == 25:
        return 5, 5
    if n == 9:
        return 3, 3
    cols = math.ceil(math.sqrt(n))
    rows = math.ceil(n / cols)
    return rows, cols


def ensure_port_configs(tiles: list[PortTile]) -> None:
    missing = [tile.name for tile in tiles if tile.name not in capture.PORTS]
    if missing:
        raise RuntimeError(f"missing capture configs: {', '.join(missing)}")


def capture_x11_image(x11: capture.X11, window_id: int) -> Image.Image:
    attrs = x11.attributes(window_id)
    if attrs is None:
        raise RuntimeError(f"could not read attributes for window {window_id:#x}")

    x11.lib.XFlush(x11.display)
    zpixmap = 2
    all_planes = ctypes.c_ulong(-1).value
    ximg = x11.lib.XGetImage(
        x11.display,
        window_id,
        0,
        0,
        attrs.width,
        attrs.height,
        all_planes,
        zpixmap,
    )
    if not ximg:
        raise RuntimeError(f"XGetImage failed for window {window_id:#x}")

    try:
        img = ximg.contents
        raw = ctypes.string_at(ctypes.c_void_p(img.data), img.bytes_per_line * img.height)
        row_data = np.frombuffer(raw, dtype=np.uint8).reshape(img.height, img.bytes_per_line)
        bytes_per_pixel = max(1, img.bits_per_pixel // 8)
        pixels = row_data[:, : img.width * bytes_per_pixel].reshape(img.height, img.width, bytes_per_pixel)
        values = np.zeros((img.height, img.width), dtype=np.uint32)
        if img.byte_order == 0:
            for byte_index in range(bytes_per_pixel):
                values |= pixels[:, :, byte_index].astype(np.uint32) << (8 * byte_index)
        else:
            for byte_index in range(bytes_per_pixel):
                values |= pixels[:, :, byte_index].astype(np.uint32) << (8 * (bytes_per_pixel - byte_index - 1))
        rgb = np.empty((img.height, img.width, 3), dtype=np.uint8)
        for channel_index, mask in enumerate((img.red_mask, img.green_mask, img.blue_mask)):
            shift, max_value = capture.mask_to_shift_and_scale(mask)
            rgb[:, :, channel_index] = (((values & mask) >> shift) * 255 // max_value).astype(np.uint8)
        return Image.fromarray(rgb, "RGB")
    finally:
        x11.lib.XFree(ximg)


def wait_for_window(x11: capture.X11, title: str, timeout_s: float = 4.0) -> int:
    deadline = time.time() + timeout_s
    fallback = None
    while time.time() < deadline:
        window_id = x11.find_window(title)
        if window_id is not None:
            return window_id
        fallback = x11.largest_render_window()
        time.sleep(0.05)
    if fallback is not None:
        _, window_id, width, height, window_name = fallback
        print(
            f"{title}: title lookup failed; using largest viewable window "
            f"{window_id:#x} {width}x{height} {window_name!r}",
            flush=True,
        )
        return window_id
    raise RuntimeError(f"could not find visualization window titled {title!r}")


def cover_crop(image: Image.Image, size: tuple[int, int]) -> Image.Image:
    src = image.convert("RGB")
    target_w, target_h = size
    scale = max(target_w / src.width, target_h / src.height)
    resized = src.resize((max(1, int(src.width * scale)), max(1, int(src.height * scale))), Image.Resampling.LANCZOS)
    left = max(0, (resized.width - target_w) // 2)
    top = max(0, (resized.height - target_h) // 2)
    return resized.crop((left, top, left + target_w, top + target_h))


def orbit_camera(
    camera_pos: tuple[float, float, float],
    target: tuple[float, float, float],
    phase: float,
    sweep_degrees: float,
) -> tuple[tuple[float, float, float], tuple[float, float, float]]:
    if abs(sweep_degrees) < 1.0e-9:
        return camera_pos, target
    cx, cy, cz = camera_pos
    tx, ty, tz = target
    dx = cx - tx
    dy = cy - ty
    dz = cz - tz
    angle = math.radians(sweep_degrees) * (phase - 0.5)
    cos_a = math.cos(angle)
    sin_a = math.sin(angle)
    horizontal_radius = math.hypot(dx, dy)
    if horizontal_radius < max(1.0e-9, 0.05 * abs(dz)):
        rx = dx + abs(dz) * math.tan(angle)
        ry = dy + abs(dz) * math.tan(0.35 * angle)
    else:
        rx = dx * cos_a - dy * sin_a
        ry = dx * sin_a + dy * cos_a
    rz = dz * (1.0 + 0.04 * math.sin(math.pi * phase))
    return (tx + rx, ty + ry, tz + rz), target


def tile_frame_size(canvas: tuple[int, int], rows: int, cols: int) -> tuple[int, int, int, int, int, int]:
    margin_x = 52
    top = 126
    bottom = 34
    gap = 10 if cols >= 5 else 16
    label_h = 32
    grid_w = canvas[0] - 2 * margin_x
    tile_w = (grid_w - gap * (cols - 1)) // cols
    tile_h = (canvas[1] - top - bottom - gap * (rows - 1)) // rows
    image_h = tile_h - label_h
    return margin_x, top, gap, tile_w, tile_h, image_h


def frames_complete(tile_dir: Path, frame_count: int) -> bool:
    return all((tile_dir / f"frame_{index:04d}.jpg").exists() for index in range(frame_count))


def record_port(
    tile: PortTile,
    frame_count: int,
    step: float,
    min_duration: float,
    max_duration: float,
    duration_scale: float,
    camera_orbit_degrees: float,
    window_size: tuple[int, int],
    tile_size: tuple[int, int],
    tile_dir: Path,
    force: bool,
) -> dict[str, object]:
    if frames_complete(tile_dir, frame_count) and not force:
        return {"name": tile.name, "label": tile.label, "status": "reused", "frames": frame_count}

    tile_dir.mkdir(parents=True, exist_ok=True)
    config, module = capture.load_port(tile.name)
    configured_duration = float(config.get("duration", min_duration))
    base_duration = max(configured_duration * duration_scale, VIDEO_DURATION_OVERRIDES.get(tile.name, 0.0))
    duration = min(max(base_duration, min_duration), max_duration)
    system_data = module.build_system()
    sys_obj = system_data[0] if isinstance(system_data, tuple) else system_data
    camera_pos, target = config["camera"]
    title = f"EXUDYN true video: {tile.name}"

    vis = chronoirr.ChVisualSystemIrrlicht()
    x11 = None
    try:
        vis.AttachSystem(sys_obj)
        vis.SetWindowSize(window_size[0], window_size[1])
        vis.SetWindowTitle(title)
        vis.Initialize()
        for panel_method in ("ShowExplorer", "ShowProfiler", "ShowInfoPanel"):
            if hasattr(vis, panel_method):
                getattr(vis, panel_method)(False)
        vis.AddSkyBox()
        vis.AddCamera(capture.vector(camera_pos), capture.vector(target))
        vis.AddTypicalLights()
        time.sleep(0.15)

        for _ in range(3):
            if not vis.Run():
                raise RuntimeError(f"{tile.name}: visualization closed during warmup")
            vis.BeginScene()
            if hasattr(module, "update_visuals"):
                module.update_visuals(sys_obj)
            vis.Render()
            vis.EndScene()
            time.sleep(0.02)

        x11 = capture.X11()
        window_id = wait_for_window(x11, title)
        targets = [duration * index / max(1, frame_count - 1) for index in range(frame_count)]

        for frame_index, target_time in enumerate(targets):
            while sys_obj.GetChTime() + 0.5 * step < target_time:
                sys_obj.DoStepDynamics(step)
            if not vis.Run():
                raise RuntimeError(f"{tile.name}: visualization closed before frame {frame_index}")
            phase = frame_index / max(1, frame_count - 1)
            if camera_orbit_degrees:
                camera_frame_pos, camera_frame_target = orbit_camera(camera_pos, target, phase, camera_orbit_degrees)
                camera_frame_pos_vec = capture.vector(camera_frame_pos)
                camera_frame_target_vec = capture.vector(camera_frame_target)
                if hasattr(vis, "UpdateCamera"):
                    vis.UpdateCamera(camera_frame_pos_vec, camera_frame_target_vec)
                else:
                    vis.SetCameraPosition(camera_frame_pos_vec)
                    vis.SetCameraTarget(camera_frame_target_vec)
            vis.BeginScene()
            if hasattr(module, "update_visuals"):
                module.update_visuals(sys_obj)
            vis.Render()
            vis.EndScene()
            image = capture_x11_image(x11, window_id)
            tile_image = cover_crop(image, tile_size)
            tile_image.save(tile_dir / f"frame_{frame_index:04d}.jpg", quality=88, optimize=True)
            if frame_index == 0 or frame_index == frame_count - 1 or (frame_index + 1) % 12 == 0:
                print(
                    f"{tile.name}: frame {frame_index + 1:03d}/{frame_count} "
                    f"t={sys_obj.GetChTime():.4f}/{duration:.4f}",
                    flush=True,
                )
        return {
            "name": tile.name,
            "label": tile.label,
            "status": "recorded",
            "frames": frame_count,
            "duration": duration,
            "configured_duration": configured_duration,
            "frame_dir": str(tile_dir),
        }
    finally:
        if x11 is not None:
            x11.close()
        del vis
        gc.collect()
        time.sleep(0.12)


def draw_centered(draw: ImageDraw.ImageDraw, y: int, text: str, fnt: ImageFont.ImageFont, fill: tuple[int, int, int], width: int) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    draw.text(((width - (bbox[2] - bbox[0])) // 2, y), text, font=fnt, fill=fill)


def draw_label(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle((x0, y0, x1, y1), fill=(13, 24, 42))
    fnt = FONT_LABEL_SMALL if len(label) > 25 else FONT_LABEL
    draw.text((x0 + 10, y0 + 7), label, font=fnt, fill=(245, 248, 252))


def render_mosaic_frame(
    tiles: list[PortTile],
    frame_dirs: dict[str, Path],
    frame_index: int,
    frame_count: int,
    rows: int,
    cols: int,
    canvas_size: tuple[int, int],
) -> Image.Image:
    canvas = Image.new("RGB", canvas_size, (244, 247, 250))
    draw = ImageDraw.Draw(canvas)
    draw_centered(draw, 22, "EXUDYN-to-PyChrono True Simulation Runs", FONT_TITLE, (16, 24, 42), canvas_size[0])
    draw_centered(
        draw,
        82,
        f"{len(tiles)} selected ports recorded from live ChVisualSystemIrrlicht windows and replayed as a synchronized {rows}x{cols} mosaic",
        FONT_SUBTITLE,
        (82, 96, 115),
        canvas_size[0],
    )

    margin_x, top, gap, tile_w, tile_h, image_h = tile_frame_size(canvas_size, rows, cols)
    for index, tile in enumerate(tiles):
        row = index // cols
        col = index % cols
        x = margin_x + col * (tile_w + gap)
        y = top + row * (tile_h + gap)
        frame_path = frame_dirs[tile.name] / f"frame_{frame_index:04d}.jpg"
        with Image.open(frame_path) as frame:
            canvas.paste(frame.convert("RGB"), (x, y))
        draw_label(draw, (x, y + image_h, x + tile_w, y + tile_h), tile.label)
        draw.rectangle((x, y, x + tile_w, y + tile_h), outline=(216, 224, 233), width=2)

    progress = frame_index / max(1, frame_count - 1)
    bar_x0 = margin_x
    bar_y0 = canvas_size[1] - 18
    bar_x1 = canvas_size[0] - margin_x
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x1, bar_y0 + 6), radius=3, fill=(215, 224, 234))
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x0 + int((bar_x1 - bar_x0) * progress), bar_y0 + 6), radius=3, fill=(32, 82, 142))
    return canvas


def compose_video(
    tiles: list[PortTile],
    frame_dirs: dict[str, Path],
    frame_count: int,
    fps: int,
    canvas_size: tuple[int, int],
    out_path: Path,
    poster_path: Path,
) -> None:
    rows, cols = grid_shape(len(tiles))
    frames: list[Image.Image] = []
    for frame_index in range(frame_count):
        frames.append(render_mosaic_frame(tiles, frame_dirs, frame_index, frame_count, rows, cols, canvas_size))
        if frame_index == 0 or frame_index == frame_count - 1 or (frame_index + 1) % 12 == 0:
            print(f"compose: frame {frame_index + 1:03d}/{frame_count}", flush=True)
    save_mjpeg_avi(frames, out_path, fps=fps)
    frames[0].save(poster_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Record live EXUDYN-to-PyChrono port simulations and compose a 5x5 video.")
    parser.add_argument("--ports", nargs="*", help="Selected port names to record instead of the full 25-port set.")
    parser.add_argument("--limit", type=int, help="Record only the first N selected ports for smoke testing.")
    parser.add_argument("--frames", type=int, default=48)
    parser.add_argument("--fps", type=int, default=8)
    parser.add_argument("--step", type=float, default=0.002)
    parser.add_argument("--min-port-duration", type=float, default=0.35)
    parser.add_argument("--max-port-duration", type=float, default=1.2)
    parser.add_argument("--duration-scale", type=float, default=1.0)
    parser.add_argument("--camera-orbit-degrees", type=float, default=0.0)
    parser.add_argument("--window-width", type=int, default=640)
    parser.add_argument("--window-height", type=int, default=450)
    parser.add_argument("--canvas-width", type=int, default=1920)
    parser.add_argument("--canvas-height", type=int, default=1080)
    parser.add_argument("--force", action="store_true", help="Overwrite existing tile frame caches.")
    parser.add_argument("--skip-record", action="store_true", help="Only compose from existing tile frame caches.")
    parser.add_argument("--output-name", default="exudyn_validation_5x5_true_simulation_mosaic")
    args = parser.parse_args()

    all_tiles = read_selected_ports()
    tiles = choose_tiles(all_tiles, args.ports, args.limit)
    ensure_port_configs(tiles)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows, cols = grid_shape(len(tiles))
    _, _, _, tile_w, _, image_h = tile_frame_size((args.canvas_width, args.canvas_height), rows, cols)
    tile_size = (tile_w, image_h)
    frame_root = OUT_DIR / f"{args.output_name}_tiles"
    frame_root.mkdir(parents=True, exist_ok=True)
    frame_dirs = {tile.name: frame_root / tile.name for tile in tiles}

    report: dict[str, object] = {
        "output_name": args.output_name,
        "frames": args.frames,
        "fps": args.fps,
        "step": args.step,
        "duration_scale": args.duration_scale,
        "camera_orbit_degrees": args.camera_orbit_degrees,
        "tile_size": tile_size,
        "ports": [],
    }

    if not args.skip_record:
        for index, tile in enumerate(tiles, start=1):
            print(f"record {index:02d}/{len(tiles)}: {tile.name} ({tile.label})", flush=True)
            result = record_port(
                tile=tile,
                frame_count=args.frames,
                step=args.step,
                min_duration=args.min_port_duration,
                max_duration=args.max_port_duration,
                duration_scale=args.duration_scale,
                camera_orbit_degrees=args.camera_orbit_degrees,
                window_size=(args.window_width, args.window_height),
                tile_size=tile_size,
                tile_dir=frame_dirs[tile.name],
                force=args.force,
            )
            report["ports"].append(result)

    for tile in tiles:
        if not frames_complete(frame_dirs[tile.name], args.frames):
            raise RuntimeError(f"missing cached frames for {tile.name}: {frame_dirs[tile.name]}")

    out_path = OUT_DIR / f"{args.output_name}.avi"
    poster_path = OUT_DIR / f"{args.output_name}_poster.png"
    compose_video(
        tiles=tiles,
        frame_dirs=frame_dirs,
        frame_count=args.frames,
        fps=args.fps,
        canvas_size=(args.canvas_width, args.canvas_height),
        out_path=out_path,
        poster_path=poster_path,
    )
    report["video"] = str(out_path)
    report["poster"] = str(poster_path)
    report_path = OUT_DIR / f"{args.output_name}_report.json"
    report_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"wrote {out_path}", flush=True)
    print(f"wrote {poster_path}", flush=True)
    print(f"wrote {report_path}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
