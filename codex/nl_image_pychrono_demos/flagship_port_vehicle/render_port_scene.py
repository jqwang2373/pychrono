from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default()


class Camera:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.cx = width * 0.50
        self.cy = height * 0.61
        self.scale = 34.0
        self.yaw = math.radians(-15)

    def project(self, x: float, y: float, z: float = 0.0) -> tuple[float, float]:
        # Oblique dock-view projection. X is lane direction, Y is dock width, Z is up.
        xr = x * math.cos(self.yaw) - y * math.sin(self.yaw)
        yr = x * math.sin(self.yaw) + y * math.cos(self.yaw)
        sx = self.cx + xr * self.scale
        sy = self.cy + (yr * 0.56 - x * 0.18 - z * 1.55) * self.scale
        return sx, sy


def poly(draw: ImageDraw.ImageDraw, pts, fill, outline=None, width=1):
    draw.polygon([(int(x), int(y)) for x, y in pts], fill=fill, outline=outline)
    if outline and width > 1:
        draw.line([(int(x), int(y)) for x, y in pts] + [(int(pts[0][0]), int(pts[0][1]))], fill=outline, width=width)


def cuboid(draw: ImageDraw.ImageDraw, cam: Camera, center, size, color, outline=(35, 35, 35), label: str | None = None):
    x, y, z = center
    lx, ly, lz = size
    corners = {
        "000": cam.project(x - lx / 2, y - ly / 2, z),
        "100": cam.project(x + lx / 2, y - ly / 2, z),
        "110": cam.project(x + lx / 2, y + ly / 2, z),
        "010": cam.project(x - lx / 2, y + ly / 2, z),
        "001": cam.project(x - lx / 2, y - ly / 2, z + lz),
        "101": cam.project(x + lx / 2, y - ly / 2, z + lz),
        "111": cam.project(x + lx / 2, y + ly / 2, z + lz),
        "011": cam.project(x - lx / 2, y + ly / 2, z + lz),
    }
    top = [corners[k] for k in ("001", "101", "111", "011")]
    side1 = [corners[k] for k in ("100", "110", "111", "101")]
    side2 = [corners[k] for k in ("010", "110", "111", "011")]
    front = [corners[k] for k in ("000", "100", "101", "001")]
    shade = tuple(max(0, int(c * 0.70)) for c in color)
    shade2 = tuple(max(0, int(c * 0.86)) for c in color)
    light = tuple(min(255, int(c * 1.12)) for c in color)
    poly(draw, side2, shade, outline)
    poly(draw, side1, shade2, outline)
    poly(draw, front, color, outline)
    poly(draw, top, light, outline)
    if label:
        tx, ty = cam.project(x, y, z + lz + 0.1)
        draw.text((tx - 24, ty - 12), label, fill=(25, 25, 25), font=font(13, True))


def draw_ground(draw: ImageDraw.ImageDraw, img: Image.Image, cam: Camera):
    dock = [cam.project(-18, -7, 0), cam.project(34, -7, 0), cam.project(34, 7, 0), cam.project(-18, 7, 0)]
    poly(draw, dock, (180, 188, 187), (85, 90, 90), 2)
    texture = Image.new("RGBA", img.size, (0, 0, 0, 0))
    td = ImageDraw.Draw(texture)
    for i in range(850):
        x = (i * 73) % img.size[0]
        y = (i * 191) % img.size[1]
        shade = 125 + (i * 17) % 55
        td.ellipse((x, y, x + 2 + i % 7, y + 1 + i % 5), fill=(shade, shade, shade, 20))
    texture = texture.filter(ImageFilter.GaussianBlur(0.6))
    img.alpha_composite(texture)
    water = [cam.project(-18, 7, -0.05), cam.project(34, 7, -0.05), (img.size[0] + 50, img.size[1] + 60), (-50, img.size[1] + 60)]
    poly(draw, water, (35, 83, 107), (16, 50, 67), 2)
    for j in range(14):
        y = img.size[1] - 230 + j * 20
        draw.arc((900 - j * 10, y, 1900 + j * 20, y + 40), 180, 350, fill=(93, 145, 165, 90), width=2)
    edge1 = cam.project(-18, 7, 0.04)
    edge2 = cam.project(34, 7, 0.04)
    draw.line((edge1, edge2), fill=(235, 214, 78), width=5)
    for yy in [-3.2, -0.2, 2.8]:
        p1 = cam.project(-14, yy, 0.02)
        p2 = cam.project(29, yy, 0.02)
        draw.line((p1, p2), fill=(244, 222, 74), width=4)


def draw_containers(draw: ImageDraw.ImageDraw, cam: Camera):
    colors = [(196, 67, 42), (36, 92, 130), (222, 153, 45), (58, 124, 86), (150, 44, 48)]
    for row, y in enumerate([-6.0, -4.5]):
        for i, x in enumerate([-10, -4.0, 2.0, 8.0, 14.0, 20.0]):
            c = colors[(i + row) % len(colors)]
            cuboid(draw, cam, (x, y, 0.05 + 1.05 * row), (5.5, 1.1, 1.0), c, outline=(45, 45, 45))
            sx, sy = cam.project(x, y, 1.05 + 1.05 * row)
            draw.line((sx - 70, sy + 5, sx + 70, sy + 5), fill=(40, 40, 40), width=2)


def draw_crane(draw: ImageDraw.ImageDraw, cam: Camera):
    base = cam.project(19, 5.4, 0)
    top = cam.project(19, 5.4, 7.0)
    draw.line((base, top), fill=(38, 43, 48), width=10)
    boom1 = cam.project(8, 5.4, 6.4)
    boom2 = cam.project(30, 5.4, 6.4)
    draw.line((boom1, boom2), fill=(210, 168, 52), width=12)
    for x in [12, 16, 20, 24, 28]:
        p = cam.project(x, 5.4, 6.25)
        q = cam.project(x - 2.0, 5.4, 4.7)
        draw.line((p, q), fill=(45, 45, 45), width=3)
    hook_top = cam.project(25.5, 5.4, 6.25)
    hook_bot = cam.project(25.5, 5.4, 3.6)
    draw.line((hook_top, hook_bot), fill=(25, 25, 25), width=3)
    hx, hy = hook_bot
    draw.arc((hx - 12, hy - 4, hx + 12, hy + 22), 15, 290, fill=(25, 25, 25), width=4)


def vehicle_pose(sample):
    p = sample["vehicle"]["pos"]
    return p[0], p[1], p[2]


def cargo_distance_to_proxy(sample) -> float:
    p = sample["vehicle"]["front_proxy_pos"]
    best = 1e9
    for state in sample["cargo"].values():
        c = state["pos"]
        best = min(best, math.dist(p[:2], c[:2]))
    return best


def draw_vehicle(draw: ImageDraw.ImageDraw, cam: Camera, sample):
    x, y, z = vehicle_pose(sample)
    speed = sample["vehicle"]["speed"]
    cuboid(draw, cam, (x, y, 0.30), (4.6, 2.15, 1.15), (43, 76, 78), outline=(20, 34, 36))
    cuboid(draw, cam, (x + 0.25, y, 1.28), (2.45, 1.75, 0.65), (55, 95, 98), outline=(20, 34, 36))
    for wx in [-1.55, 1.55]:
        for wy in [-1.15, 1.15]:
            sx, sy = cam.project(x + wx, y + wy, 0.25)
            draw.ellipse((sx - 18, sy - 11, sx + 18, sy + 11), fill=(20, 22, 23), outline=(5, 5, 5), width=2)
            draw.ellipse((sx - 7, sy - 5, sx + 7, sy + 5), fill=(120, 125, 124))
    fx, fy = cam.project(x + 2.55, y, 0.55)
    draw.ellipse((fx - 28, fy - 13, fx + 28, fy + 13), fill=(255, 230, 122, 110))
    draw.text((fx - 44, fy - 42), f"{speed:.1f} m/s", fill=(20, 35, 36), font=font(16, True))


def draw_cargo(draw: ImageDraw.ImageDraw, cam: Camera, sample):
    cargo = sample["cargo"]
    colors = {
        "crate_A": (154, 45, 37),
        "crate_B": (170, 53, 42),
        "crate_C": (134, 35, 34),
        "crate_D": (184, 72, 43),
        "crate_E": (146, 42, 34),
        "pallet_1": (158, 105, 55),
        "pallet_2": (154, 98, 48),
    }
    proxy = sample["vehicle"]["front_proxy_pos"]
    for name, state in cargo.items():
        p = state["pos"]
        if name.startswith("pallet"):
            size = (1.45, 0.95, 0.28)
        else:
            size = (0.80, 0.76, 0.75)
        cuboid(draw, cam, (p[0], p[1], 0.02), size, colors.get(name, (160, 65, 44)), outline=(55, 35, 28))
        sx, sy = cam.project(p[0], p[1], 0.85)
        if math.dist(proxy[:2], p[:2]) < 1.25:
            draw.ellipse((sx - 42, sy - 20, sx + 42, sy + 22), outline=(255, 226, 84, 190), width=5)
        if name.startswith("crate"):
            draw.text((sx - 18, sy - 10), "CARGO", fill=(240, 216, 180), font=font(10, True))


def draw_trail(draw: ImageDraw.ImageDraw, cam: Camera, samples):
    pts = [cam.project(*vehicle_pose(s)) for s in samples[::3]]
    for i in range(1, len(pts)):
        a = int(40 + 180 * i / max(1, len(pts)))
        draw.line((pts[i - 1], pts[i]), fill=(255, 198, 38, a), width=4)
    for s in samples[::18]:
        x, y, _ = vehicle_pose(s)
        sx, sy = cam.project(x, y, 0.05)
        draw.ellipse((sx - 4, sy - 4, sx + 4, sy + 4), fill=(255, 235, 122))


def draw_annotations(draw: ImageDraw.ImageDraw, data):
    val = data["validation"]["gates"]
    title = "PyChrono Vehicle Dynamics at a Port Dock"
    subtitle = (
        f"HMMWV traveled {val['vehicle_travel_distance_m']:.1f} m | "
        f"max speed {val['max_vehicle_speed_mps']:.1f} m/s | "
        f"cargo bodies moved {int(val['cargo_bodies_moved'])}"
    )
    draw.rounded_rectangle((40, 34, 830, 124), radius=18, fill=(16, 22, 26, 215), outline=(240, 210, 96), width=2)
    draw.text((64, 52), title, fill=(248, 248, 244), font=font(30, True))
    draw.text((64, 91), subtitle, fill=(218, 227, 226), font=font(17))
    draw.rounded_rectangle((1580, 46, 1848, 112), radius=12, fill=(250, 250, 245, 215), outline=(54, 60, 64), width=2)
    draw.text((1604, 59), "Chrono trajectory", fill=(28, 34, 38), font=font(18, True))
    draw.text((1604, 84), "rendered as dock scene", fill=(54, 62, 66), font=font(14))


def render(data, output: Path) -> Path:
    w, h = 1920, 1080
    img = Image.new("RGBA", (w, h), (200, 218, 231, 255))
    sky = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sky, "RGBA")
    for y in range(h):
        t = y / h
        color = (int(180 + 40 * t), int(210 + 25 * t), int(232 + 15 * t), 255)
        sd.line((0, y, w, y), fill=color)
    img.alpha_composite(sky)
    draw = ImageDraw.Draw(img, "RGBA")
    cam = Camera(w, h)

    draw_ground(draw, img, cam)
    draw_containers(draw, cam)
    draw_crane(draw, cam)
    samples = data["samples"]
    final_sample = min(samples, key=cargo_distance_to_proxy)
    draw_trail(draw, cam, samples)
    draw_cargo(draw, cam, final_sample)
    draw_vehicle(draw, cam, final_sample)
    for x in [-2.0, 5.0, 11.5]:
        cuboid(draw, cam, (x, 4.8, 0.02), (2.8, 0.45, 0.75), (176, 160, 131), outline=(70, 64, 54))
    draw_annotations(draw, data)

    vignette = Image.new("L", (w, h), 0)
    vd = ImageDraw.Draw(vignette)
    vd.ellipse((-280, -180, w + 280, h + 230), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(130))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 85))
    img = Image.composite(img, Image.alpha_composite(img, dark), vignette)
    output.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(output, quality=95)
    return output


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--trajectory", default=str(OUT / "trajectory.json"))
    parser.add_argument("--output", default=str(OUT / "port_dock_vehicle_final.png"))
    args = parser.parse_args()
    data = json.loads(Path(args.trajectory).read_text(encoding="utf-8"))
    out = render(data, Path(args.output))
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
