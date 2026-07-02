from __future__ import annotations

import math
import struct
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "paper/chrono-agentic-simbench-ieeeaccess/figures/transfer_videos"

CANVAS = (1920, 1080)
FPS = 10
DURATION_SECONDS = 9.0
FRAME_COUNT = int(FPS * DURATION_SECONDS)


@dataclass(frozen=True)
class Tile:
    image: Path
    label: str
    tag: str = ""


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


FONT_TITLE = font(48, True)
FONT_SUBTITLE = font(24)
FONT_LABEL = font(22)
FONT_LABEL_SMALL = font(16)
FONT_TAG = font(15, True)


def read_exudyn_tiles() -> list[Tile]:
    selected = REPO_ROOT / "codex/exudyn_ports/visual_gallery/slide_mosaics/final_best_5x5/exudyn_validation_best_non_stock_5x5_selected_examples_v2.txt"
    thumbs = REPO_ROOT / "codex/exudyn_ports/visual_gallery/thumbs"
    tiles: list[Tile] = []
    for line in selected.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        slug, label = line.split("\t", 1)
        tiles.append(Tile(thumbs / f"{slug}.jpg", label))
    if len(tiles) != 25:
        raise RuntimeError(f"Expected 25 EXUDYN tiles, got {len(tiles)}")
    return tiles


def read_robot_tiles() -> list[Tile]:
    base = REPO_ROOT / "codex/cross_sim_ports/visual_captures"
    return [
        Tile(base / "robot_dynamics/robot_2r_arm_dynamics.png", "2R torque arm", "DYN"),
        Tile(base / "robot_dynamics/robot_skid_steer_dynamics.png", "Skid-steer contact", "DYN"),
        Tile(base / "robot_dynamics/robot_quadruped_leg_dynamics.png", "Quadruped stance", "DYN"),
        Tile(base / "robot_dynamics/robot_quadruped_compliant_dynamics.png", "Compliant quadruped", "DYN"),
        Tile(base / "robot_zoo/robot_dog_trot_replay.png", "Robot dog trot", "REPLAY"),
        Tile(base / "robot_zoo/humanoid_balance_walk.png", "Humanoid balance", "REPLAY"),
        Tile(base / "menagerie/menagerie_spot.png", "Menagerie Spot", "MJCF"),
        Tile(base / "menagerie/menagerie_go2.png", "Menagerie Go2", "MJCF"),
        Tile(base / "menagerie/menagerie_panda.png", "Menagerie Panda", "MJCF"),
    ]


def check_tiles(tiles: list[Tile]) -> None:
    missing = [str(tile.image) for tile in tiles if not tile.image.exists()]
    if missing:
        raise FileNotFoundError("\n".join(missing))


def cover_crop(image: Image.Image, size: tuple[int, int], phase: float, tile_index: int) -> Image.Image:
    src = image.convert("RGB")
    w, h = src.size
    target_w, target_h = size
    base_scale = max(target_w / w, target_h / h)
    # Small per-tile zoom and pan so the mosaic is a video while keeping each
    # validation capture recognizable.
    zoom = 1.045 + 0.030 * math.sin(2 * math.pi * phase + tile_index * 0.37)
    scale = base_scale * zoom
    resized = src.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
    rw, rh = resized.size
    max_x = max(0, rw - target_w)
    max_y = max(0, rh - target_h)
    px = 0.5 + 0.28 * math.sin(2 * math.pi * phase + tile_index * 0.71)
    py = 0.5 + 0.24 * math.cos(2 * math.pi * phase + tile_index * 0.53)
    left = int(max_x * min(1.0, max(0.0, px)))
    top = int(max_y * min(1.0, max(0.0, py)))
    return resized.crop((left, top, left + target_w, top + target_h))


def draw_label_bar(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], label: str, tag: str = "") -> None:
    x0, y0, x1, y1 = box
    draw.rectangle((x0, y0, x1, y1), fill=(13, 24, 42))
    label_x = x0 + 12
    if tag:
        tag_colors = {
            "DYN": (13, 120, 76),
            "REPLAY": (169, 104, 20),
            "MJCF": (33, 96, 168),
        }
        tw = 66 if tag == "REPLAY" else 48
        draw.rounded_rectangle((x0 + 12, y0 + 7, x0 + 12 + tw, y1 - 7), radius=5, fill=tag_colors.get(tag, (80, 80, 80)))
        draw.text((x0 + 20, y0 + 8), tag, font=FONT_TAG, fill=(255, 255, 255))
        label_x = x0 + 26 + tw
    fnt = FONT_LABEL_SMALL if len(label) > 24 else FONT_LABEL
    draw.text((label_x, y0 + 7), label, font=fnt, fill=(245, 248, 252))


def render_frame(
    tiles: list[Tile],
    rows: int,
    cols: int,
    title: str,
    subtitle: str,
    frame_index: int,
) -> Image.Image:
    phase = frame_index / max(1, FRAME_COUNT - 1)
    canvas = Image.new("RGB", CANVAS, (245, 247, 250))
    draw = ImageDraw.Draw(canvas)

    title_bbox = draw.textbbox((0, 0), title, font=FONT_TITLE)
    title_w = title_bbox[2] - title_bbox[0]
    draw.text(((CANVAS[0] - title_w) // 2, 24), title, font=FONT_TITLE, fill=(16, 24, 42))
    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=FONT_SUBTITLE)
    subtitle_w = subtitle_bbox[2] - subtitle_bbox[0]
    draw.text(((CANVAS[0] - subtitle_w) // 2, 84), subtitle, font=FONT_SUBTITLE, fill=(82, 96, 115))

    margin_x = 64
    top = 132
    bottom = 34
    gap = 13 if cols == 5 else 18
    label_h = 32
    grid_w = CANVAS[0] - 2 * margin_x
    tile_w = (grid_w - gap * (cols - 1)) // cols
    tile_h = (CANVAS[1] - top - bottom - gap * (rows - 1)) // rows
    image_h = tile_h - label_h

    active = int(phase * len(tiles) * 1.2) % len(tiles)
    loaded = [Image.open(tile.image) for tile in tiles]
    try:
        for idx, tile in enumerate(tiles):
            row = idx // cols
            col = idx % cols
            x = margin_x + col * (tile_w + gap)
            y = top + row * (tile_h + gap)
            crop = cover_crop(loaded[idx], (tile_w, image_h), phase, idx)
            canvas.paste(crop, (x, y))
            draw_label_bar(draw, (x, y + image_h, x + tile_w, y + tile_h), tile.label, tile.tag)
            outline = (32, 82, 142) if idx == active else (220, 226, 234)
            width = 5 if idx == active else 2
            draw.rectangle((x, y, x + tile_w, y + tile_h), outline=outline, width=width)
    finally:
        for image in loaded:
            image.close()

    progress_w = int((CANVAS[0] - 2 * margin_x) * phase)
    draw.rounded_rectangle((margin_x, CANVAS[1] - 18, CANVAS[0] - margin_x, CANVAS[1] - 12), radius=3, fill=(217, 224, 233))
    draw.rounded_rectangle((margin_x, CANVAS[1] - 18, margin_x + progress_w, CANVAS[1] - 12), radius=3, fill=(32, 82, 142))
    return canvas


def make_frames(tiles: list[Tile], rows: int, cols: int, title: str, subtitle: str) -> list[Image.Image]:
    return [render_frame(tiles, rows, cols, title, subtitle, i) for i in range(FRAME_COUNT)]


def save_gif(frames: list[Image.Image], path: Path) -> None:
    preview = [frame.resize((1280, 720), Image.Resampling.LANCZOS).convert("P", palette=Image.Palette.ADAPTIVE, colors=192) for frame in frames]
    preview[0].save(
        path,
        save_all=True,
        append_images=preview[1:],
        duration=int(1000 / FPS),
        loop=0,
        optimize=True,
    )


def make_chunk(chunk_id: bytes, payload: bytes) -> bytes:
    pad = b"\0" if len(payload) % 2 else b""
    return chunk_id + struct.pack("<I", len(payload)) + payload + pad


def make_list(list_type: bytes, payload: bytes) -> bytes:
    return b"LIST" + struct.pack("<I", len(payload) + 4) + list_type + payload + (b"\0" if len(payload) % 2 else b"")


def save_mjpeg_avi(frames: list[Image.Image], path: Path, fps: int = FPS) -> None:
    width, height = frames[0].size
    jpeg_chunks: list[bytes] = []
    for frame in frames:
        buf = BytesIO()
        frame.save(buf, format="JPEG", quality=86, optimize=True)
        jpeg_chunks.append(buf.getvalue())

    us_per_frame = int(1_000_000 / fps)
    max_chunk = max(len(chunk) for chunk in jpeg_chunks)

    avih = struct.pack(
        "<IIIIIIIIIIIIII",
        us_per_frame,
        max_chunk * fps,
        0,
        0x10,
        len(jpeg_chunks),
        0,
        1,
        max_chunk,
        width,
        height,
        0,
        0,
        0,
        0,
    )
    strh = struct.pack(
        "<4s4sIHHIIIIIIIIhhhh",
        b"vids",
        b"MJPG",
        0,
        0,
        0,
        0,
        1,
        fps,
        0,
        len(jpeg_chunks),
        max_chunk,
        0xFFFFFFFF,
        0,
        0,
        0,
        width,
        height,
    )
    strf = struct.pack(
        "<IiiHH4sIiiII",
        40,
        width,
        height,
        1,
        24,
        b"MJPG",
        max_chunk,
        0,
        0,
        0,
        0,
    )
    hdrl = make_list(b"hdrl", make_chunk(b"avih", avih) + make_list(b"strl", make_chunk(b"strh", strh) + make_chunk(b"strf", strf)))

    movi_payload = bytearray()
    index_entries = []
    for chunk in jpeg_chunks:
        offset = 4 + len(movi_payload)
        movi_payload.extend(b"00dc")
        movi_payload.extend(struct.pack("<I", len(chunk)))
        movi_payload.extend(chunk)
        if len(chunk) % 2:
            movi_payload.extend(b"\0")
        index_entries.append((b"00dc", 0x10, offset, len(chunk)))
    movi = make_list(b"movi", bytes(movi_payload))
    idx_payload = b"".join(struct.pack("<4sIII", *entry) for entry in index_entries)
    idx1 = make_chunk(b"idx1", idx_payload)
    riff_payload = b"AVI " + hdrl + movi + idx1
    path.write_bytes(b"RIFF" + struct.pack("<I", len(riff_payload)) + riff_payload)


def build_one(name: str, tiles: list[Tile], rows: int, cols: int, title: str, subtitle: str) -> None:
    check_tiles(tiles)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    frames = make_frames(tiles, rows, cols, title, subtitle)
    save_mjpeg_avi(frames, OUT_DIR / f"{name}.avi")
    save_gif(frames, OUT_DIR / f"{name}_preview.gif")
    frames[0].save(OUT_DIR / f"{name}_poster.png")
    print(f"wrote {OUT_DIR / f'{name}.avi'}")
    print(f"wrote {OUT_DIR / f'{name}_preview.gif'}")
    print(f"wrote {OUT_DIR / f'{name}_poster.png'}")


def main() -> int:
    build_one(
        "exudyn_validation_5x5_mosaic_video",
        read_exudyn_tiles(),
        5,
        5,
        "EXUDYN-to-PyChrono Validation Gallery",
        "25 selected non-stock PyChrono coverage cases",
    )
    build_one(
        "pychrono_robot_3x3_mosaic_video",
        read_robot_tiles(),
        3,
        3,
        "PyChrono Robot Examples",
        "9 selected robot cases from dynamics, replay, and MuJoCo/Menagerie import demos",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
