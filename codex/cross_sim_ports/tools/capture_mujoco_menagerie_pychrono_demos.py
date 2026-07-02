from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw


REPO_ROOT = Path(__file__).resolve().parents[3]
DEMO_ROOT = REPO_ROOT / "codex/cross_sim_ports/mujoco_menagerie_pychrono_demos"
CATALOG = DEMO_ROOT / "catalog/portable_catalog.json"
CHRONO_LOGO = Path("/home/jingquanw/miniforge3/envs/chrono/share/chrono/data/logo_chrono_alpha.png")
sys.path.append(str(REPO_ROOT / "codex/exudyn_ports/tools"))
from capture_visual_ports import X11  # noqa: E402


def load_entries(catalog_path: Path, selected: set[str] | None, limit: int | None):
    entries = [entry for entry in json.loads(catalog_path.read_text()) if entry.get("portable")]
    if selected:
        entries = [entry for entry in entries if entry["slug"] in selected or entry["display_name"] in selected]
    if limit is not None:
        entries = entries[:limit]
    return entries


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


def capture_entry(entry: dict, screenshots_dir: Path, timeout: float, duration: float, motion: str) -> dict:
    demo_path = REPO_ROOT / entry["demo"]
    title = f"PyChrono Menagerie port: {entry['display_name']}"
    out_path = screenshots_dir / f"{entry['slug']}.png"
    proc = subprocess.Popen(
        [sys.executable, str(demo_path), "--duration", str(duration), "--motion", motion],
        cwd=str(REPO_ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    x11 = X11()
    try:
        window_id = None
        deadline = time.time() + timeout
        while time.time() < deadline:
            window_id = x11.find_window(title)
            if window_id is not None:
                break
            if proc.poll() is not None:
                raise RuntimeError("process exited before an Irrlicht window appeared")
            time.sleep(0.20)
        if window_id is None:
            fallback = x11.largest_render_window()
            if fallback is None:
                raise RuntimeError("no Irrlicht/OpenGL window found")
            _, window_id, _, _, _ = fallback
        time.sleep(0.90)
        size = x11.capture(window_id, out_path)
        overlay_logo(out_path)
        print(f"PASS {entry['slug']}: {out_path} size={size[0]}x{size[1]}", flush=True)
        return {"slug": entry["slug"], "screenshot": out_path.relative_to(REPO_ROOT).as_posix(), "ok": True}
    except Exception as exc:  # noqa: BLE001
        print(f"FAIL {entry['slug']}: {type(exc).__name__}: {exc}", flush=True)
        return {"slug": entry["slug"], "ok": False, "error": f"{type(exc).__name__}: {exc}"}
    finally:
        x11.close()
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=3)
        time.sleep(0.20)


def make_contact_sheets(paths: list[Path], out_dir: Path, per_sheet: int) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    sheets = []
    for sheet_index, start in enumerate(range(0, len(paths), per_sheet), 1):
        chunk = paths[start : start + per_sheet]
        thumbs = []
        labels = []
        for path in chunk:
            image = Image.open(path).convert("RGB")
            image.thumbnail((360, 244))
            thumbs.append(image)
            labels.append(path.stem.replace("_", " "))
        cols = 3
        rows = max(1, (len(thumbs) + cols - 1) // cols)
        margin = 18
        label_h = 26
        cell_w = 360
        cell_h = 244 + label_h
        sheet = Image.new("RGB", (cols * cell_w + (cols + 1) * margin, rows * cell_h + (rows + 1) * margin), "white")
        draw = ImageDraw.Draw(sheet)
        for idx, image in enumerate(thumbs):
            row = idx // cols
            col = idx % cols
            x = margin + col * (cell_w + margin)
            y = margin + row * (cell_h + margin)
            sheet.paste(image, (x, y))
            draw.text((x, y + 248), labels[idx], fill=(18, 18, 22))
        out_path = out_dir / f"menagerie_pychrono_contact_sheet_{sheet_index:02d}.png"
        sheet.save(out_path)
        sheets.append(out_path)
        print(f"SHEET {out_path} size={sheet.width}x{sheet.height}", flush=True)
    return sheets


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("models", nargs="*")
    parser.add_argument("--catalog", default=str(CATALOG))
    parser.add_argument("--screenshots-dir", default=str(DEMO_ROOT / "screenshots"))
    parser.add_argument("--sheets-dir", default=str(DEMO_ROOT / "contact_sheets"))
    parser.add_argument("--timeout", type=float, default=18.0)
    parser.add_argument("--duration", type=float, default=1.4)
    parser.add_argument("--motion", choices=["none", "kinematic"], default="none")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--per-sheet", type=int, default=12)
    parser.add_argument("--no-sheet", action="store_true")
    args = parser.parse_args()

    catalog_path = Path(args.catalog)
    if not catalog_path.is_absolute():
        catalog_path = REPO_ROOT / catalog_path
    screenshots_dir = Path(args.screenshots_dir)
    if not screenshots_dir.is_absolute():
        screenshots_dir = REPO_ROOT / screenshots_dir
    sheets_dir = Path(args.sheets_dir)
    if not sheets_dir.is_absolute():
        sheets_dir = REPO_ROOT / sheets_dir
    screenshots_dir.mkdir(parents=True, exist_ok=True)
    entries = load_entries(catalog_path, set(args.models) if args.models else None, args.limit)
    results = [capture_entry(entry, screenshots_dir, args.timeout, args.duration, args.motion) for entry in entries]
    summary_path = screenshots_dir / "capture_summary.jsonl"
    summary_path.write_text("".join(json.dumps(result, sort_keys=True) + "\n" for result in results))
    if not args.no_sheet:
        ok_paths = [REPO_ROOT / result["screenshot"] for result in results if result.get("ok")]
        make_contact_sheets(ok_paths, sheets_dir, args.per_sheet)
    failed = [result for result in results if not result.get("ok")]
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
