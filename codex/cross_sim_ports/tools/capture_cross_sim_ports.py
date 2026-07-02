from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw


REPO_ROOT = Path(__file__).resolve().parents[3]
PORT_DIR = REPO_ROOT / "codex/cross_sim_ports/ports"
CHRONO_LOGO = Path("/home/jingquanw/miniforge3/envs/chrono/share/chrono/data/logo_chrono_alpha.png")
sys.path.append(str(REPO_ROOT / "codex/exudyn_ports/tools"))
from capture_visual_ports import X11  # noqa: E402


PORTS = {
    "mujoco_asset_import_demo": {
        "file": "mujoco_asset_import_demo.py",
        "title": "Cross-sim port: MJCF asset import demo",
        "duration": 2.0,
        "settle": 0.85,
    },
    "mujoco_cartpole_swingup": {
        "file": "mujoco_cartpole_swingup.py",
        "title": "Cross-sim port: MuJoCo-style cartpole swing-up",
        "duration": 4.0,
        "settle": 1.15,
    },
    "mujoco_hopper_balance": {
        "file": "mujoco_hopper_balance.py",
        "title": "Cross-sim port: MuJoCo-style hopper balance",
        "duration": 4.0,
        "settle": 1.20,
    },
    "menagerie_go1": {
        "file": "mujoco_menagerie_import_demo.py",
        "title": "Cross-sim port: MuJoCo Menagerie Unitree Go1",
        "args": ["--model", "go1"],
        "duration": 2.0,
        "settle": 0.95,
    },
    "menagerie_go2": {
        "file": "mujoco_menagerie_import_demo.py",
        "title": "Cross-sim port: MuJoCo Menagerie Unitree Go2",
        "args": ["--model", "go2"],
        "duration": 2.0,
        "settle": 0.95,
    },
    "menagerie_spot": {
        "file": "mujoco_menagerie_import_demo.py",
        "title": "Cross-sim port: MuJoCo Menagerie Spot",
        "args": ["--model", "spot"],
        "duration": 2.0,
        "settle": 0.95,
    },
    "menagerie_panda": {
        "file": "mujoco_menagerie_import_demo.py",
        "title": "Cross-sim port: MuJoCo Menagerie Franka Panda",
        "args": ["--model", "panda"],
        "duration": 2.0,
        "settle": 0.95,
    },
    "mujoco_robot_dog_asset_demo": {
        "file": "mujoco_robot_dog_asset_demo.py",
        "title": "Cross-sim port: MJCF robot dog asset import",
        "duration": 2.0,
        "settle": 0.95,
    },
    "pybullet_kuka_pick_place": {
        "file": "pybullet_kuka_pick_place.py",
        "title": "Cross-sim port: PyBullet-style KUKA pick-place",
        "duration": 4.0,
        "settle": 1.25,
    },
    "robot_2r_arm_dynamics": {
        "file": "robot_2r_arm_dynamics.py",
        "title": "Robot dynamics: Dynamixel 2R arm",
        "duration": 2.0,
        "settle": 0.95,
    },
    "robot_skid_steer_dynamics": {
        "file": "robot_skid_steer_dynamics.py",
        "title": "Robot dynamics: skid-steer mobile base",
        "duration": 2.2,
        "settle": 0.95,
    },
    "robot_quadruped_leg_dynamics": {
        "file": "robot_quadruped_leg_dynamics.py",
        "title": "Robot dynamics: quadruped stance legs",
        "duration": 1.8,
        "settle": 0.95,
    },
    "robot_quadruped_compliant_dynamics": {
        "file": "robot_quadruped_compliant_dynamics.py",
        "title": "Robot dynamics: compliant quadruped body",
        "duration": 0.8,
        "settle": 0.55,
    },
    "robot_dog_trot_replay": {
        "file": "robot_dog_trot_replay.py",
        "title": "Cross-sim port: robot dog trot replay",
        "duration": 4.0,
        "settle": 1.20,
    },
    "urdf_robot_dog_parser_demo": {
        "file": "urdf_robot_dog_parser_demo.py",
        "title": "Cross-sim port: ChParserURDF robot dog",
        "duration": 2.0,
        "settle": 0.95,
        "env": {
            "LD_LIBRARY_PATH": "/tmp/chrono_urdf_compat:/home/jingquanw/miniforge3/envs/chrono/lib",
            "LD_PRELOAD": "/home/jingquanw/miniforge3/envs/chrono/lib/libatomic.so.1",
        },
    },
    "humanoid_balance_walk": {
        "file": "humanoid_balance_walk.py",
        "title": "Cross-sim port: humanoid balance walk",
        "duration": 4.0,
        "settle": 1.20,
    },
    "quadrotor_inspection_replay": {
        "file": "quadrotor_inspection_replay.py",
        "title": "Cross-sim port: quadrotor inspection replay",
        "duration": 4.0,
        "settle": 1.20,
    },
}

URDF_COMPAT_LINKS = {
    "libmkl_intel_lp64.so.2": "/home/jingquanw/miniforge3/envs/chrono/lib/libmkl_intel_lp64.so.3",
    "libmkl_intel_thread.so.2": "/home/jingquanw/miniforge3/envs/chrono/lib/libmkl_intel_thread.so.3",
    "libmkl_core.so.2": "/home/jingquanw/miniforge3/envs/chrono/lib/libmkl_core.so.3",
    "liburdfdom_model.so.5.1": "/home/jingquanw/miniforge3/envs/chrono/lib/liburdfdom_model.so.6.0.0",
}


def ensure_urdf_compat() -> None:
    compat_dir = Path("/tmp/chrono_urdf_compat")
    compat_dir.mkdir(parents=True, exist_ok=True)
    for link_name, source in URDF_COMPAT_LINKS.items():
        source_path = Path(source)
        if source_path.exists():
            link_path = compat_dir / link_name
            if link_path.exists() or link_path.is_symlink():
                link_path.unlink()
            link_path.symlink_to(source_path)


def overlay_logo(path: Path) -> None:
    if not CHRONO_LOGO.exists():
        return
    image = Image.open(path).convert("RGBA")
    logo = Image.open(CHRONO_LOGO).convert("RGBA")
    target_w = min(190, max(120, image.width // 6))
    target_h = max(1, int(logo.height * target_w / logo.width))
    logo = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda p: int(p * 0.78))
    logo.putalpha(alpha)
    margin = 18
    image.alpha_composite(logo, (image.width - logo.width - margin, image.height - logo.height - margin))
    image.convert("RGB").save(path)


def capture_port(name: str, out_dir: Path, timeout: float) -> Path:
    config = PORTS[name]
    if "env" in config:
        ensure_urdf_compat()
    proc = subprocess.Popen(
        [
            sys.executable,
            str(PORT_DIR / config["file"]),
            *config.get("args", []),
            "--duration",
            str(config["duration"]),
        ],
        cwd=str(REPO_ROOT),
        env={**os.environ, **config.get("env", {})},
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    x11 = X11()
    try:
        window_id = None
        deadline = time.time() + timeout
        while time.time() < deadline:
            window_id = x11.find_window(config["title"])
            if window_id is not None:
                break
            if proc.poll() is not None:
                raise RuntimeError(f"{name}: process exited before an Irrlicht window appeared")
            time.sleep(0.20)

        if window_id is None:
            fallback = x11.largest_render_window()
            if fallback is None:
                raise RuntimeError(f"{name}: no Irrlicht/OpenGL window found")
            _, window_id, width, height, window_name = fallback
            print(
                f"{name}: title lookup failed; using viewable window "
                f"{window_id:#x} {width}x{height} {window_name!r}",
                flush=True,
            )

        time.sleep(config["settle"])
        out_path = out_dir / f"{name}.png"
        size = x11.capture(window_id, out_path)
        overlay_logo(out_path)
        print(f"{name}: captured {out_path} size={size[0]}x{size[1]}", flush=True)
        return out_path
    finally:
        x11.close()
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
        time.sleep(0.25)


def make_contact_sheet(paths: list[Path], out_path: Path) -> None:
    thumbs = []
    labels = []
    for path in paths:
        image = Image.open(path).convert("RGB")
        image.thumbnail((520, 352))
        thumbs.append(image)
        labels.append(path.stem.replace("_", " "))

    margin = 18
    label_h = 30
    cols = 2
    rows = max(1, (len(thumbs) + cols - 1) // cols)
    width = cols * 520 + (cols + 1) * margin
    height = rows * (352 + label_h) + (rows + 1) * margin
    sheet = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(sheet)
    for idx, image in enumerate(thumbs):
        row = idx // cols
        col = idx % cols
        x = margin + col * (520 + margin)
        y = margin + row * (352 + label_h + margin)
        sheet.paste(image, (x, y))
        draw.text((x, y + 356), labels[idx], fill=(20, 20, 24))
    sheet.save(out_path)
    print(f"contact_sheet: captured {out_path} size={sheet.size[0]}x{sheet.size[1]}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("ports", nargs="*", choices=sorted(PORTS))
    parser.add_argument("--out-dir", default=str(REPO_ROOT / "codex/cross_sim_ports/visual_captures"))
    parser.add_argument("--timeout", type=float, default=10.0)
    parser.add_argument("--no-sheet", action="store_true")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    paths = []
    for name in args.ports or sorted(PORTS):
        paths.append(capture_port(name, out_dir, args.timeout))
    if paths and not args.no_sheet:
        make_contact_sheet(paths, out_dir / "cross_sim_contact_sheet.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
