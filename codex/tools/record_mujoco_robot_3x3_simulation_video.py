from __future__ import annotations

import argparse
import gc
import importlib.util
import json
import math
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


REPO_ROOT = Path(__file__).resolve().parents[2]
PORT_DIR = REPO_ROOT / "codex/cross_sim_ports/ports"
OUT_DIR = REPO_ROOT / "paper/chrono-agentic-simbench-ieeeaccess/figures/transfer_videos"

sys.path.insert(0, str(PORT_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import pychrono.core as chrono  # noqa: E402
import pychrono.irrlicht as chronoirr  # noqa: E402
from mjcf_asset_importer import add as chrono_add, vec as chrono_vec  # noqa: E402
from build_transfer_mosaic_videos import save_mjpeg_avi  # noqa: E402
from record_exudyn_5x5_simulation_video import (  # noqa: E402
    capture_x11_image,
    cover_crop,
    orbit_camera,
    wait_for_window,
)

sys.path.insert(0, str(REPO_ROOT / "codex/exudyn_ports/tools"))
from capture_visual_ports import X11  # noqa: E402


@dataclass(frozen=True)
class RobotTile:
    key: str
    label: str
    tag: str
    module_file: str
    camera: tuple[tuple[float, float, float], tuple[float, float, float]]
    duration: float
    model: str | None = None
    visual_only: bool = False


TILES = [
    RobotTile(
        "robot_2r_arm_dynamics",
        "2R torque arm",
        "DYN",
        "robot_2r_arm_dynamics.py",
        ((1.05, -1.65, 1.02), (0.38, 0.0, 0.42)),
        2.0,
    ),
    RobotTile(
        "robot_skid_steer_dynamics",
        "Skid-steer contact",
        "DYN",
        "robot_skid_steer_dynamics.py",
        ((1.45, -2.15, 0.95), (0.22, 0.0, 0.18)),
        1.45,
    ),
    RobotTile(
        "robot_quadruped_leg_dynamics",
        "Quadruped stance",
        "DYN",
        "robot_quadruped_leg_dynamics.py",
        ((1.10, -1.75, 0.95), (0.02, 0.0, 0.36)),
        1.8,
    ),
    RobotTile(
        "robot_quadruped_compliant_dynamics",
        "Compliant quadruped",
        "DYN",
        "robot_quadruped_compliant_dynamics.py",
        ((1.05, -1.65, 0.88), (0.0, 0.0, 0.30)),
        0.82,
    ),
    RobotTile(
        "robot_dog_trot_replay",
        "Robot dog trot",
        "REPLAY",
        "robot_dog_trot_replay.py",
        ((1.35, -2.85, 1.22), (0.03, 0.0, 0.38)),
        3.2,
    ),
    RobotTile(
        "humanoid_balance_walk",
        "Humanoid balance",
        "REPLAY",
        "humanoid_balance_walk.py",
        ((1.35, -2.85, 1.45), (0.0, 0.0, 0.70)),
        3.0,
    ),
    RobotTile(
        "menagerie_spot",
        "Menagerie Spot",
        "MJCF",
        "mujoco_menagerie_import_demo.py",
        ((1.35, -2.55, 1.28), (0.05, 0.0, 0.38)),
        1.8,
        model="spot",
        visual_only=True,
    ),
    RobotTile(
        "menagerie_go2",
        "Menagerie Go2",
        "MJCF",
        "mujoco_menagerie_import_demo.py",
        ((1.05, -1.85, 0.92), (0.03, 0.0, 0.23)),
        1.8,
        model="go2",
        visual_only=True,
    ),
    RobotTile(
        "menagerie_go1",
        "Menagerie Go1",
        "MJCF",
        "mujoco_menagerie_import_demo.py",
        ((1.05, -1.85, 0.92), (0.03, 0.0, 0.23)),
        1.8,
        model="go1",
        visual_only=True,
    ),
    RobotTile(
        "menagerie_panda",
        "Menagerie Panda",
        "MJCF",
        "mujoco_menagerie_import_demo.py",
        ((1.20, -2.35, 1.10), (0.10, 0.0, 0.45)),
        1.8,
        model="panda",
        visual_only=True,
    ),
]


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
FONT_LABEL = font(21)
FONT_LABEL_SMALL = font(17)
FONT_TAG = font(15, True)


def choose_tiles(keys: list[str] | None, limit: int | None) -> list[RobotTile]:
    by_key = {tile.key: tile for tile in TILES}
    if keys:
        missing = [key for key in keys if key not in by_key]
        if missing:
            raise RuntimeError(f"unknown tile key(s): {', '.join(missing)}")
        tiles = [by_key[key] for key in keys]
    else:
        tiles = list(TILES)
    if limit is not None:
        tiles = tiles[:limit]
    return tiles


def load_module(tile: RobotTile):
    path = PORT_DIR / tile.module_file
    module_name = f"record_robot_{tile.key}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"could not load {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_system(tile: RobotTile):
    module = load_module(tile)
    if tile.model is None:
        system_data = module.build_system()
    else:
        system_data = module.build_system(tile.model)
    system = system_data[0] if isinstance(system_data, tuple) else system_data
    return module, system, system_data


def quat_from_axis(angle: float, axis: tuple[float, float, float]) -> chrono.ChQuaterniond:
    return chrono.QuatFromAngleAxis(float(angle), chrono.ChVector3d(axis[0], axis[1], axis[2]))


def quat_z(angle: float) -> chrono.ChQuaterniond:
    return chrono.QuatFromAngleZ(float(angle))


def quat_y(angle: float) -> chrono.ChQuaterniond:
    return chrono.QuatFromAngleY(float(angle))


class MjcfAnimator:
    def __init__(self, system: chrono.ChSystemNSC, model: str):
        self.model = model
        self.body_records = {record.path: record for record in getattr(system, "_mjcf_body_records", [])}
        self.geom_records = list(getattr(system, "_mjcf_geom_records", []))
        if not self.body_records or not self.geom_records:
            raise RuntimeError(f"{model}: MJCF importer did not expose body/geom records")
        self.root_paths = [path for path, record in self.body_records.items() if record.parent_path is None]
        self.ordered_paths = list(self.body_records)

    def update(self, time_s: float) -> None:
        poses: dict[str, tuple[chrono.ChVector3d, chrono.ChQuaterniond]] = {}
        for path in self.ordered_paths:
            record = self.body_records[path]
            joint = self.joint_rotation(path, time_s)
            if record.parent_path is None:
                pos, rot = self.root_pose(record, time_s)
                poses[path] = pos, rot * joint
            else:
                parent_pos, parent_rot = poses[record.parent_path]
                pos = chrono_add(parent_pos, parent_rot.Rotate(record.local_pos))
                rot = parent_rot * record.local_rot * joint
                poses[path] = pos, rot

        for geom in self.geom_records:
            if geom.body_path not in poses:
                continue
            body_pos, body_rot = poses[geom.body_path]
            geom.body.SetPos(chrono_add(body_pos, body_rot.Rotate(geom.local_pos)))
            geom.body.SetRot(body_rot * geom.local_rot)
            geom.body.UpdateVisualModel()

    def root_pose(self, record, time_s: float) -> tuple[chrono.ChVector3d, chrono.ChQuaterniond]:
        phase = 2.0 * math.pi * time_s / 0.82
        if self.model in {"go1", "go2", "spot"}:
            stride = 0.055 * math.sin(0.5 * phase)
            bob = 0.018 * math.sin(phase)
            pitch = 0.055 * math.sin(phase + 0.35)
            yaw = 0.035 * math.sin(0.5 * phase)
            pos = chrono_vec(record.local_pos.x + stride, record.local_pos.y, record.local_pos.z + bob)
            return pos, record.local_rot * quat_z(yaw) * quat_y(pitch)
        return record.local_pos, record.local_rot

    def joint_rotation(self, path: str, time_s: float) -> chrono.ChQuaterniond:
        if self.model in {"go1", "go2"}:
            return self.go2_joint(path, time_s)
        if self.model == "spot":
            return self.spot_joint(path, time_s)
        if self.model == "panda":
            return self.panda_joint(path, time_s)
        return chrono.QUNIT

    def go2_joint(self, path: str, time_s: float) -> chrono.ChQuaterniond:
        leg = next((name for name in ("FL", "FR", "RL", "RR") if f"/{name}_" in f"/{path}"), None)
        if leg is None:
            return chrono.QUNIT
        offset = 0.0 if leg in {"FL", "RR"} else math.pi
        phase = 2.0 * math.pi * time_s / 0.72 + offset
        side = 1.0 if leg in {"FL", "RL"} else -1.0
        if path.endswith("_hip"):
            return quat_from_axis(0.10 * side * math.sin(phase), (1.0, 0.0, 0.0))
        if path.endswith("_thigh"):
            return quat_from_axis(0.52 * math.sin(phase) - 0.12, (0.0, 1.0, 0.0))
        if path.endswith("_calf"):
            return quat_from_axis(-0.74 * math.sin(phase + 0.55) + 0.20, (0.0, 1.0, 0.0))
        return chrono.QUNIT

    def spot_joint(self, path: str, time_s: float) -> chrono.ChQuaterniond:
        leg = next((name for name in ("fl", "fr", "hl", "hr") if f"/{name}_" in f"/{path}"), None)
        if leg is None:
            return chrono.QUNIT
        offset = 0.0 if leg in {"fl", "hr"} else math.pi
        phase = 2.0 * math.pi * time_s / 0.76 + offset
        side = 1.0 if leg in {"fl", "hl"} else -1.0
        record = self.body_records[path]
        if path.endswith("_hip"):
            return quat_from_axis(0.13 * side * math.sin(phase), (record.joint_axis.x, record.joint_axis.y, record.joint_axis.z))
        if path.endswith("_uleg"):
            return quat_from_axis(0.48 * math.sin(phase) - 0.10, (record.joint_axis.x, record.joint_axis.y, record.joint_axis.z))
        if path.endswith("_lleg"):
            return quat_from_axis(-0.68 * math.sin(phase + 0.55) - 0.18, (record.joint_axis.x, record.joint_axis.y, record.joint_axis.z))
        return chrono.QUNIT

    def panda_joint(self, path: str, time_s: float) -> chrono.ChQuaterniond:
        phase = 2.0 * math.pi * time_s / 2.3
        if path.endswith("/link1"):
            return quat_z(0.35 * math.sin(phase))
        if path.endswith("/link2"):
            return quat_z(-0.45 * math.sin(phase + 0.7))
        if path.endswith("/link3"):
            return quat_z(0.28 * math.sin(phase + 1.4))
        if path.endswith("/link4"):
            return quat_z(0.52 * math.sin(phase + 0.2))
        if path.endswith("/link5"):
            return quat_z(-0.34 * math.sin(phase + 1.1))
        if path.endswith("/link6"):
            return quat_z(0.50 * math.sin(phase + 1.9))
        if path.endswith("/link7"):
            return quat_z(0.22 * math.sin(phase + 0.4))
        if path.endswith("/left_finger"):
            return quat_z(0.18 * (0.5 + 0.5 * math.sin(phase)))
        if path.endswith("/right_finger"):
            return quat_z(-0.18 * (0.5 + 0.5 * math.sin(phase)))
        return chrono.QUNIT


def update_tile_visuals(module, system: chrono.ChSystemNSC, animator: MjcfAnimator | None) -> None:
    if animator is not None:
        animator.update(system.GetChTime())
    if hasattr(module, "update_visuals"):
        module.update_visuals(system)


def grid_shape(count: int) -> tuple[int, int]:
    cols = math.ceil(math.sqrt(count))
    rows = math.ceil(count / cols)
    return rows, cols


def tile_layout(canvas_size: tuple[int, int], rows: int, cols: int) -> tuple[int, int, int, int, int, int]:
    margin_x = 54
    top = 128
    bottom = 34
    gap = 16
    label_h = 34
    grid_w = canvas_size[0] - 2 * margin_x
    tile_w = (grid_w - gap * (cols - 1)) // cols
    tile_h = (canvas_size[1] - top - bottom - gap * (rows - 1)) // rows
    image_h = tile_h - label_h
    return margin_x, top, gap, tile_w, tile_h, image_h


def frames_complete(tile_dir: Path, frame_count: int) -> bool:
    return all((tile_dir / f"frame_{index:04d}.jpg").exists() for index in range(frame_count))


def hide_irrlicht_overlays(vis: chronoirr.ChVisualSystemIrrlicht) -> None:
    for panel_method in ("ShowExplorer", "ShowProfiler", "ShowInfoPanel"):
        if hasattr(vis, panel_method):
            getattr(vis, panel_method)(False)
    if hasattr(vis, "SetInfoTab"):
        try:
            vis.SetInfoTab(0)
        except TypeError:
            pass


def record_tile(
    tile: RobotTile,
    frame_count: int,
    step: float,
    duration_scale: float,
    max_duration: float,
    camera_orbit_degrees: float,
    window_size: tuple[int, int],
    tile_size: tuple[int, int],
    tile_dir: Path,
    force: bool,
) -> dict[str, object]:
    if frames_complete(tile_dir, frame_count) and not force:
        return {"key": tile.key, "label": tile.label, "tag": tile.tag, "status": "reused", "frames": frame_count}

    tile_dir.mkdir(parents=True, exist_ok=True)
    module, system, system_data = build_system(tile)
    if hasattr(system, "Setup"):
        system.Setup()
    animator = MjcfAnimator(system, tile.model) if tile.visual_only and tile.model is not None else None
    camera_pos, target = tile.camera
    title = f"MuJoCo robot true video: {tile.key}"

    vis = chronoirr.ChVisualSystemIrrlicht()
    x11 = None
    try:
        vis.AttachSystem(system)
        vis.SetWindowSize(window_size[0], window_size[1])
        vis.SetWindowTitle(title)
        try:
            vis.SetBackgroundColor(chrono.ChColor(0.94, 0.96, 0.98))
        except TypeError:
            pass
        vis.Initialize()
        hide_irrlicht_overlays(vis)
        vis.AddSkyBox()
        vis.AddCamera(chrono.ChVector3d(*camera_pos), chrono.ChVector3d(*target))
        vis.AddTypicalLights()
        hide_irrlicht_overlays(vis)
        time.sleep(0.15)

        for _ in range(3):
            if not vis.Run():
                raise RuntimeError(f"{tile.key}: visualization closed during warmup")
            hide_irrlicht_overlays(vis)
            update_tile_visuals(module, system, animator)
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            time.sleep(0.02)

        x11 = X11()
        window_id = wait_for_window(x11, title)
        duration = min(max(tile.duration * duration_scale, tile.duration), max_duration)
        targets = [duration * index / max(1, frame_count - 1) for index in range(frame_count)]

        for frame_index, target_time in enumerate(targets):
            while system.GetChTime() + 0.5 * step < target_time:
                update_tile_visuals(module, system, animator)
                system.DoStepDynamics(step)
            if not vis.Run():
                raise RuntimeError(f"{tile.key}: visualization closed before frame {frame_index}")
            hide_irrlicht_overlays(vis)
            phase = frame_index / max(1, frame_count - 1)
            camera_frame_pos, camera_frame_target = orbit_camera(camera_pos, target, phase, camera_orbit_degrees)
            vis.UpdateCamera(chrono.ChVector3d(*camera_frame_pos), chrono.ChVector3d(*camera_frame_target))
            update_tile_visuals(module, system, animator)
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            image = capture_x11_image(x11, window_id)
            tile_image = cover_crop(image, tile_size)
            tile_image.save(tile_dir / f"frame_{frame_index:04d}.jpg", quality=88, optimize=True)
            if frame_index == 0 or frame_index == frame_count - 1 or (frame_index + 1) % 16 == 0:
                print(
                    f"{tile.key}: frame {frame_index + 1:03d}/{frame_count} "
                    f"t={system.GetChTime():.4f}/{duration:.4f}",
                    flush=True,
                )
        return {
            "key": tile.key,
            "label": tile.label,
            "tag": tile.tag,
            "status": "recorded",
            "frames": frame_count,
            "duration": duration,
            "source": str(PORT_DIR / tile.module_file),
            "model": tile.model,
            "visual_only": tile.visual_only,
            "frame_dir": str(tile_dir),
        }
    finally:
        if x11 is not None:
            x11.close()
        del vis
        del system_data
        gc.collect()
        time.sleep(0.12)


def draw_centered(draw: ImageDraw.ImageDraw, y: int, text: str, fnt: ImageFont.ImageFont, fill: tuple[int, int, int], width: int) -> None:
    bbox = draw.textbbox((0, 0), text, font=fnt)
    draw.text(((width - (bbox[2] - bbox[0])) // 2, y), text, font=fnt, fill=fill)


def draw_label(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, tag: str) -> None:
    x0, y0, x1, y1 = box
    draw.rectangle((x0, y0, x1, y1), fill=(13, 24, 42))
    tag_colors = {
        "DYN": (13, 120, 76),
        "REPLAY": (169, 104, 20),
        "MJCF": (33, 96, 168),
    }
    tag_w = 68 if tag == "REPLAY" else 52
    draw.rounded_rectangle((x0 + 12, y0 + 8, x0 + 12 + tag_w, y1 - 8), radius=5, fill=tag_colors[tag])
    draw.text((x0 + 20, y0 + 9), tag, font=FONT_TAG, fill=(255, 255, 255))
    fnt = FONT_LABEL_SMALL if len(label) > 23 else FONT_LABEL
    draw.text((x0 + 26 + tag_w, y0 + 7), label, font=fnt, fill=(245, 248, 252))


def render_mosaic_frame(
    tiles: list[RobotTile],
    frame_dirs: dict[str, Path],
    frame_index: int,
    frame_count: int,
    rows: int,
    cols: int,
    canvas_size: tuple[int, int],
) -> Image.Image:
    canvas = Image.new("RGB", canvas_size, (244, 247, 250))
    draw = ImageDraw.Draw(canvas)
    draw_centered(draw, 22, "MuJoCo/Menagerie and PyChrono Robot Runs", FONT_TITLE, (16, 24, 42), canvas_size[0])
    draw_centered(
        draw,
        82,
        "3x3 live captures: PyChrono dynamics, scripted robot replay, and MuJoCo/Menagerie MJCF imports",
        FONT_SUBTITLE,
        (82, 96, 115),
        canvas_size[0],
    )

    margin_x, top, gap, tile_w, tile_h, image_h = tile_layout(canvas_size, rows, cols)
    for index, tile in enumerate(tiles):
        row = index // cols
        col = index % cols
        x = margin_x + col * (tile_w + gap)
        y = top + row * (tile_h + gap)
        frame_path = frame_dirs[tile.key] / f"frame_{frame_index:04d}.jpg"
        with Image.open(frame_path) as frame:
            canvas.paste(frame.convert("RGB"), (x, y))
        draw_label(draw, (x, y + image_h, x + tile_w, y + tile_h), tile.label, tile.tag)
        draw.rectangle((x, y, x + tile_w, y + tile_h), outline=(216, 224, 233), width=2)

    progress = frame_index / max(1, frame_count - 1)
    bar_x0 = margin_x
    bar_y0 = canvas_size[1] - 18
    bar_x1 = canvas_size[0] - margin_x
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x1, bar_y0 + 6), radius=3, fill=(215, 224, 234))
    draw.rounded_rectangle((bar_x0, bar_y0, bar_x0 + int((bar_x1 - bar_x0) * progress), bar_y0 + 6), radius=3, fill=(32, 82, 142))
    return canvas


def compose_video(
    tiles: list[RobotTile],
    frame_dirs: dict[str, Path],
    frame_count: int,
    fps: int,
    canvas_size: tuple[int, int],
    out_path: Path,
    poster_path: Path,
) -> None:
    rows, cols = grid_shape(len(tiles))
    frames = []
    for frame_index in range(frame_count):
        frames.append(render_mosaic_frame(tiles, frame_dirs, frame_index, frame_count, rows, cols, canvas_size))
        if frame_index == 0 or frame_index == frame_count - 1 or (frame_index + 1) % 16 == 0:
            print(f"compose: frame {frame_index + 1:03d}/{frame_count}", flush=True)
    save_mjpeg_avi(frames, out_path, fps=fps)
    frames[0].save(poster_path)


def main() -> int:
    parser = argparse.ArgumentParser(description="Record the MuJoCo/robot 3x3 gallery as live PyChrono simulation video.")
    parser.add_argument("--tiles", nargs="*", help="Tile keys to record instead of all 9.")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--frames", type=int, default=64)
    parser.add_argument("--fps", type=int, default=8)
    parser.add_argument("--step", type=float, default=0.002)
    parser.add_argument("--duration-scale", type=float, default=1.0)
    parser.add_argument("--max-duration", type=float, default=3.6)
    parser.add_argument("--camera-orbit-degrees", type=float, default=18.0)
    parser.add_argument("--window-width", type=int, default=720)
    parser.add_argument("--window-height", type=int, default=520)
    parser.add_argument("--canvas-width", type=int, default=1920)
    parser.add_argument("--canvas-height", type=int, default=1080)
    parser.add_argument("--output-name", default="mujoco_robot_3x3_true_simulation_mosaic_motion_v1")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--skip-record", action="store_true")
    args = parser.parse_args()

    tiles = choose_tiles(args.tiles, args.limit)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows, cols = grid_shape(len(tiles))
    _, _, _, tile_w, _, image_h = tile_layout((args.canvas_width, args.canvas_height), rows, cols)
    tile_size = (tile_w, image_h)
    frame_root = OUT_DIR / f"{args.output_name}_tiles"
    frame_root.mkdir(parents=True, exist_ok=True)
    frame_dirs = {tile.key: frame_root / tile.key for tile in tiles}

    report: dict[str, object] = {
        "output_name": args.output_name,
        "frames": args.frames,
        "fps": args.fps,
        "step": args.step,
        "duration_scale": args.duration_scale,
        "camera_orbit_degrees": args.camera_orbit_degrees,
        "tile_size": tile_size,
        "tiles": [],
    }

    if not args.skip_record:
        for index, tile in enumerate(tiles, start=1):
            print(f"record {index:02d}/{len(tiles)}: {tile.key} ({tile.label})", flush=True)
            result = record_tile(
                tile=tile,
                frame_count=args.frames,
                step=args.step,
                duration_scale=args.duration_scale,
                max_duration=args.max_duration,
                camera_orbit_degrees=args.camera_orbit_degrees,
                window_size=(args.window_width, args.window_height),
                tile_size=tile_size,
                tile_dir=frame_dirs[tile.key],
                force=args.force,
            )
            report["tiles"].append(result)

    for tile in tiles:
        if not frames_complete(frame_dirs[tile.key], args.frames):
            raise RuntimeError(f"missing cached frames for {tile.key}: {frame_dirs[tile.key]}")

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
