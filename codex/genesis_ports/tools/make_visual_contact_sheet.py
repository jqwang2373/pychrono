#!/usr/bin/env python3
"""Build a contact sheet for the full Genesis visual gallery."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


REPO_ROOT = Path(__file__).resolve().parents[3]
GALLERY_DIR = REPO_ROOT / "codex" / "genesis_ports" / "visual_gallery_all"
MANIFEST = GALLERY_DIR / "manifest.json"


ACTION_COLORS = {
    "drone_force_dynamics_port": (26, 162, 190),
    "manual_source_card_first": (145, 145, 145),
    "mjcf_semantic_robot_port": (92, 108, 190),
    "rigid_contact_dynamics_port": (38, 137, 82),
    "semantic_surrogate_port": (185, 128, 35),
    "sensor_diagnostic_port": (174, 78, 148),
    "urdf_import_or_semantic_port": (45, 120, 185),
    "visual_scene_port": (110, 110, 110),
}


def load_font(size: int):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ):
        font_path = Path(path)
        if font_path.exists():
            return ImageFont.truetype(str(font_path), size)
    return ImageFont.load_default()


def fit_label(draw: ImageDraw.ImageDraw, text: str, font, width: int) -> str:
    if draw.textlength(text, font=font) <= width:
        return text
    ellipsis = "..."
    for count in range(len(text), 4, -1):
        candidate = text[: count - len(ellipsis)] + ellipsis
        if draw.textlength(candidate, font=font) <= width:
            return candidate
    return text[:4]


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gallery-dir", default=str(GALLERY_DIR))
    parser.add_argument("--cols", type=int, default=8)
    parser.add_argument("--thumb-w", type=int, default=220)
    parser.add_argument("--thumb-h", type=int, default=150)
    parser.add_argument("--label-h", type=int, default=46)
    parser.add_argument("--gap", type=int, default=14)
    parser.add_argument("--out", default="contact_sheet.png")
    args = parser.parse_args()

    gallery = Path(args.gallery_dir)
    manifest = json.loads((gallery / "manifest.json").read_text(encoding="utf-8"))
    captures = [item for item in manifest["captures"] if item.get("status") in {"captured", "skipped_existing"}]
    cols = args.cols
    rows = (len(captures) + cols - 1) // cols
    tile_w = args.thumb_w
    tile_h = args.thumb_h + args.label_h
    width = args.gap + cols * (tile_w + args.gap)
    height = args.gap + rows * (tile_h + args.gap)

    sheet = Image.new("RGB", (width, height), (242, 244, 247))
    draw = ImageDraw.Draw(sheet)
    font = load_font(13)
    small_font = load_font(11)

    for index, capture in enumerate(captures):
        row, col = divmod(index, cols)
        x = args.gap + col * (tile_w + args.gap)
        y = args.gap + row * (tile_h + args.gap)
        image_path = REPO_ROOT / capture["image"]
        img = Image.open(image_path).convert("RGB")
        img.thumbnail((args.thumb_w, args.thumb_h), Image.Resampling.LANCZOS)
        frame = Image.new("RGB", (args.thumb_w, args.thumb_h), (225, 229, 236))
        frame.paste(img, ((args.thumb_w - img.width) // 2, (args.thumb_h - img.height) // 2))
        sheet.paste(frame, (x, y))

        action = capture.get("action") or "unknown"
        accent = ACTION_COLORS.get(action, (80, 80, 80))
        draw.rectangle((x, y, x + tile_w - 1, y + tile_h - 1), outline=accent, width=3)
        label_y = y + args.thumb_h + 5
        name = fit_label(draw, capture["name"], font, tile_w - 10)
        source = fit_label(draw, capture.get("source") or "", small_font, tile_w - 10)
        draw.text((x + 5, label_y), name, fill=(28, 31, 35), font=font)
        draw.text((x + 5, label_y + 19), source, fill=(88, 92, 98), font=small_font)

    out_path = gallery / args.out
    sheet.save(out_path)
    print(f"wrote {out_path} captures={len(captures)} size={width}x{height}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
