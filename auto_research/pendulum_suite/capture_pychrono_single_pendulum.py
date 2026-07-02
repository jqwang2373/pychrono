#!/usr/bin/env python3
"""Capture an official-style PyChrono single-pendulum screenshot.

This script follows the Project Chrono/PyChrono single-pendulum example style:
`ChBody` pendulum, `ChLinkLockRevolute`, red cylinder geometry, Irrlicht skybox,
camera, and PyChrono logo. It uses X11 window capture instead of trusting
`WriteImageToFile`, then writes a state trace and nonblack visual gate report.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from pathlib import Path

from PIL import Image, ImageStat
import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


REPO_ROOT = Path(__file__).resolve().parents[2]
TOOLS_DIR = REPO_ROOT / "codex" / "exudyn_ports" / "tools"
sys.path.append(str(TOOLS_DIR))
from capture_visual_ports import X11  # noqa: E402


DEFAULT_OUT = REPO_ROOT / "paper/chrono-agentic-simbench-latex/figures/auto_research_pychrono_single_pendulum.png"
DEFAULT_STATE = REPO_ROOT / "auto_research/pendulum_suite/results/pychrono_single_pendulum_capture_state.csv"
DEFAULT_REPORT = REPO_ROOT / "auto_research/pendulum_suite/results/pychrono_single_pendulum_capture_report.json"


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(x, y, z)


def chrono_logo_path() -> Path:
    candidates = [
        Path(chrono.GetChronoDataFile("logo_pychrono_alpha.png")),
        Path(chrono.GetChronoDataFile("logo_chrono_alpha.png")),
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise FileNotFoundError("No Chrono/PyChrono logo PNG found in Chrono data directory")


def overlay_logo(image_path: Path, logo_path: Path) -> None:
    image = Image.open(image_path).convert("RGBA")
    logo = Image.open(logo_path).convert("RGBA")
    target_w = min(210, max(145, image.width // 6))
    target_h = max(1, int(logo.height * target_w / logo.width))
    logo = logo.resize((target_w, target_h), Image.Resampling.LANCZOS)
    alpha = logo.getchannel("A").point(lambda value: int(value * 0.84))
    logo.putalpha(alpha)
    margin = 18
    image.alpha_composite(logo, (image.width - logo.width - margin, image.height - logo.height - margin))
    image.convert("RGB").save(image_path)


def build_official_style_single_pendulum():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    system.Add(ground)
    ground.SetFixed(True)
    ground.EnableCollision(False)

    pivot = chrono.ChVisualShapeCylinder(0.2, 0.4)
    pivot.SetColor(chrono.ChColor(0.28, 0.30, 0.34))
    ground.AddVisualShape(pivot, chrono.ChFramed(vec(0.0, 0.0, 1.0)))

    pendulum = chrono.ChBody()
    system.AddBody(pendulum)
    pendulum.SetFixed(False)
    pendulum.EnableCollision(False)
    pendulum.SetMass(1.0)
    pendulum.SetInertiaXX(vec(0.2, 1.0, 1.0))

    rod = chrono.ChVisualShapeCylinder(0.2, 2.0)
    rod.SetColor(chrono.ChColor(0.6, 0.0, 0.0))
    pendulum.AddVisualShape(
        rod,
        chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)),
    )
    pendulum.SetPos(vec(1.0, 0.0, 1.0))

    revolute = chrono.ChLinkLockRevolute()
    revolute.Initialize(
        ground,
        pendulum,
        chrono.ChFramed(vec(0.0, 0.0, 1.0), chrono.ChQuaterniond(1.0, 0.0, 0.0, 0.0)),
    )
    system.AddLink(revolute)
    return system, ground, pendulum, revolute


def x11_capture(title: str, out_path: Path, timeout: float = 6.0) -> tuple[int, int, str]:
    x11 = X11()
    try:
        deadline = time.time() + timeout
        window_id = None
        fallback = None
        while time.time() < deadline:
            window_id = x11.find_window(title)
            if window_id is not None:
                break
            fallback = x11.largest_render_window()
            time.sleep(0.05)
        if window_id is None:
            if fallback is None:
                raise RuntimeError(f"no Irrlicht/OpenGL window found for title {title!r}")
            _, window_id, _, _, window_name = fallback
        else:
            window_name = title
        width, height = x11.capture(window_id, out_path)
        return width, height, window_name
    finally:
        x11.close()


def image_gate(path: Path) -> dict:
    image = Image.open(path).convert("RGB")
    stat = ImageStat.Stat(image)
    mean_rgb = [float(v) for v in stat.mean]
    extrema = image.getextrema()
    small = image.resize((96, 96))
    colors = small.getcolors(maxcolors=96 * 96 + 1)
    unique_sample_colors = len(colors or [])
    mean_intensity = sum(mean_rgb) / 3.0
    dynamic_range = max(channel[1] for channel in extrema) - min(channel[0] for channel in extrema)
    return {
        "path": str(path.relative_to(REPO_ROOT)),
        "width": image.width,
        "height": image.height,
        "mean_rgb": mean_rgb,
        "mean_intensity": mean_intensity,
        "dynamic_range": dynamic_range,
        "unique_sample_colors_96px": unique_sample_colors,
        "passes_nonblack_gate": mean_intensity > 20.0 and dynamic_range > 50 and unique_sample_colors > 40,
    }


def write_state_rows(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def pendulum_angle_from_down(pendulum) -> float:
    pos = pendulum.GetPos()
    rel_x = pos.x
    rel_y = pos.y
    return math.atan2(rel_x, -rel_y)


def run_capture(args: argparse.Namespace) -> dict:
    system, _ground, pendulum, revolute = build_official_style_single_pendulum()
    logo_path = chrono_logo_path()

    title = "Chrono Agentic auto research: official single pendulum"
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(args.width, args.height)
    vis.SetWindowTitle(title)
    vis.Initialize()
    for method in ("ShowExplorer", "ShowProfiler", "ShowInfoPanel"):
        if hasattr(vis, method):
            getattr(vis, method)(False)
    vis.AddLogo(str(logo_path))
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 2.35, 4.70))
    vis.AddTypicalLights()
    time.sleep(0.25)

    rows: list[dict] = []
    captured = False
    capture_info = None
    n_steps = int(math.ceil(args.duration / args.step))

    for step_index in range(n_steps):
        if not vis.Run():
            break

        vis.BeginScene()
        vis.Render()
        vis.EndScene()

        time_value = system.GetChTime()
        pos = pendulum.GetPos()
        vel = pendulum.GetPosDt()
        rows.append(
            {
                "step": step_index,
                "time": time_value,
                "x": pos.x,
                "y": pos.y,
                "z": pos.z,
                "theta_from_down": pendulum_angle_from_down(pendulum),
                "speed": math.sqrt(vel.x * vel.x + vel.y * vel.y + vel.z * vel.z),
                "revolute_reaction_force_x": revolute.GetReaction1().force.x,
                "revolute_reaction_force_y": revolute.GetReaction1().force.y,
            }
        )

        if not captured and time_value >= args.capture_time:
            time.sleep(args.settle)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            capture_info = x11_capture(title, args.output, timeout=args.timeout)
            if args.overlay_logo:
                overlay_logo(args.output, logo_path)
            captured = True

        system.DoStepDynamics(args.step)

    if not captured:
        raise RuntimeError("visualization loop ended before capture_time")

    del vis
    write_state_rows(args.state_csv, rows)
    gate = image_gate(args.output)
    report = {
        "kind": "PyChrono Irrlicht X11 capture",
        "source_style": "Project Chrono PyChrono single_pendulum/SinglePendulum.py",
        "title": title,
        "capture_window": {
            "width": capture_info[0],
            "height": capture_info[1],
            "window_name": capture_info[2],
        },
        "model": {
            "system": "ChSystemNSC",
            "body": "ChBody pendulum",
            "joint": "ChLinkLockRevolute",
            "visuals": "pivot cylinder + red rod cylinder + Chrono/PyChrono logo",
            "gravity": [0.0, -9.81, 0.0],
            "initial_center_of_mass": [1.0, 0.0, 1.0],
            "mass": 1.0,
            "inertia_xx": [0.2, 1.0, 1.0],
        },
        "duration": args.duration,
        "step": args.step,
        "capture_time": args.capture_time,
        "logo_file": str(logo_path),
        "post_capture_logo_overlay": args.overlay_logo,
        "state_csv": str(args.state_csv.relative_to(REPO_ROOT)),
        "visual_gate": gate,
    }
    args.report_json.parent.mkdir(parents=True, exist_ok=True)
    args.report_json.write_text(json.dumps(report, indent=2), encoding="utf-8")
    if not gate["passes_nonblack_gate"]:
        raise RuntimeError(f"capture failed nonblack gate: {gate}")
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--state-csv", type=Path, default=DEFAULT_STATE)
    parser.add_argument("--report-json", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--duration", type=float, default=1.5)
    parser.add_argument("--step", type=float, default=1.0e-3)
    parser.add_argument("--capture-time", type=float, default=0.72)
    parser.add_argument("--settle", type=float, default=0.15)
    parser.add_argument("--timeout", type=float, default=6.0)
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--height", type=int, default=768)
    parser.add_argument("--overlay-logo", action="store_true")
    args = parser.parse_args()

    for attr in ("output", "state_csv", "report_json"):
        value = getattr(args, attr)
        if not value.is_absolute():
            setattr(args, attr, REPO_ROOT / value)

    report = run_capture(args)
    gate = report["visual_gate"]
    print(
        "captured "
        f"{gate['path']} size={gate['width']}x{gate['height']} "
        f"mean={gate['mean_intensity']:.1f} colors={gate['unique_sample_colors_96px']} "
        f"state={report['state_csv']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
