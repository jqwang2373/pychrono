from pathlib import Path

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1] / "visual_evidence"
ITEMS = [
    ("Kitchen + Food", "gallery_kitchen_food_colored_framed.png"),
    ("Warehouse + Factory", "gallery_warehouse_factory_colored.png"),
    ("Dock + Vehicles + Space", "gallery_dock_vehicle_space_colored.png"),
]

thumbs = []
for label, name in ITEMS:
    im = Image.open(ROOT / name).convert("RGB")
    im.thumbnail((640, 410))
    canvas = Image.new("RGB", (660, 460), (245, 246, 248))
    canvas.paste(im, ((660 - im.width) // 2, 38))
    ImageDraw.Draw(canvas).text((12, 12), label, fill=(20, 20, 20))
    thumbs.append(canvas)

out = Image.new("RGB", (1320, 920), (235, 237, 240))
for i, im in enumerate(thumbs):
    out.paste(im, ((i % 2) * 660, (i // 2) * 460))

path = ROOT / "asset_gallery_contact_sheet.png"
out.save(path)
print(path)
