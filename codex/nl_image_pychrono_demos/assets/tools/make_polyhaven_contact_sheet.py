from __future__ import annotations

import json
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "curated" / "high_quality" / "polyhaven" / "manifest.json"
OUT = ROOT / "visual_evidence" / "polyhaven_high_quality_contact_sheet.png"


def load_font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def rel_to_abs(path: str) -> Path:
    return ROOT / path


def fit_image(path: Path, size: tuple[int, int]) -> Image.Image:
    image = Image.open(path).convert("RGB")
    image.thumbnail(size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", size, (232, 234, 236))
    canvas.paste(image, ((size[0] - image.width) // 2, (size[1] - image.height) // 2))
    return canvas


def rounded_box(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], fill: tuple[int, int, int], outline: tuple[int, int, int]) -> None:
    draw.rounded_rectangle(xy, radius=10, fill=fill, outline=outline, width=1)


def render_card(asset_id: str, item: dict, card_size: tuple[int, int]) -> Image.Image:
    w, h = card_size
    card = Image.new("RGB", card_size, (246, 247, 248))
    draw = ImageDraw.Draw(card)
    rounded_box(draw, (0, 0, w - 1, h - 1), (246, 247, 248), (203, 207, 212))

    image_h = 250
    thumb = item.get("thumbnail")
    if thumb:
        preview = fit_image(rel_to_abs(thumb), (w - 24, image_h))
        card.paste(preview, (12, 12))

    title_font = load_font(18, bold=True)
    meta_font = load_font(13)
    small_font = load_font(11)

    title = item.get("name") or asset_id.replace("_", " ").title()
    draw.text((16, image_h + 26), title, fill=(20, 24, 28), font=title_font)

    poly = item.get("polycount")
    dims = item.get("dimensions") or []
    if dims:
        dims_m = " x ".join(f"{v / 1000:.2f}" for v in dims[:3]) + " m"
    else:
        dims_m = "n/a"
    meta = f"polycount: {poly if poly is not None else 'n/a'}   dims: {dims_m}"
    draw.text((16, image_h + 54), meta, fill=(62, 69, 76), font=meta_font)

    desc = (item.get("description") or "").replace("\n", " ")
    wrapped = textwrap.wrap(desc, width=48)[:3]
    y = image_h + 80
    for line in wrapped:
        draw.text((16, y), line, fill=(64, 70, 78), font=small_font)
        y += 16

    tags = item.get("tags") or []
    tag_line = ", ".join(tags[:4])
    if tag_line:
        draw.text((16, h - 28), textwrap.shorten(tag_line, width=48, placeholder="..."), fill=(89, 96, 105), font=small_font)
    return card


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    items = list(manifest["assets"].items())
    card_w, card_h = 360, 410
    cols = 4
    rows = (len(items) + cols - 1) // cols
    margin = 28
    gap = 18
    header_h = 86
    width = margin * 2 + cols * card_w + (cols - 1) * gap
    height = margin * 2 + header_h + rows * card_h + (rows - 1) * gap

    out = Image.new("RGB", (width, height), (225, 228, 232))
    draw = ImageDraw.Draw(out)
    title_font = load_font(30, bold=True)
    body_font = load_font(15)

    draw.text((margin, margin - 2), "Poly Haven CC0 High-Quality Asset Candidates", fill=(19, 24, 30), font=title_font)
    subtitle = (
        "Downloaded glTF/PBR assets for fancy NL/image-to-PyChrono demos. "
        "These are visual-mesh candidates; Chrono scenes will use simplified collision proxies."
    )
    for i, line in enumerate(textwrap.wrap(subtitle, width=150)[:2]):
        draw.text((margin, margin + 42 + i * 20), line, fill=(59, 66, 74), font=body_font)

    for idx, (asset_id, item) in enumerate(items):
        x = margin + (idx % cols) * (card_w + gap)
        y = margin + header_h + (idx // cols) * (card_h + gap)
        out.paste(render_card(asset_id, item, (card_w, card_h)), (x, y))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.save(OUT)
    print(OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
