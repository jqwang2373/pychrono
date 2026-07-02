from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
MENAGERIE = REPO_ROOT / "external/mujoco_menagerie"
DEFAULT_OUT = REPO_ROOT / "codex/cross_sim_ports/mujoco_menagerie_pychrono_demos"
PORT_DIR = REPO_ROOT / "codex/cross_sim_ports/ports"
sys.path.insert(0, str(PORT_DIR))

from mujoco_menagerie_auto_demo import build_demo_system  # noqa: E402


SKIP_DIRS = {".git", ".github", "assets", "test"}
SKIP_STEMS = {
    "filtered_cartesian_actuators",
    "joint_position_actuators",
    "keyframe_ctrl",
    "keyframe_no_act",
    "keyframes",
}
SKIP_SUFFIXES = (
    "_mjx",
    "_motor",
    "_position",
    "_velocity",
    "_pos",
)


def slugify(value: str) -> str:
    slug = re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_").lower()
    return re.sub(r"_+", "_", slug)


def is_candidate_xml(path: Path) -> bool:
    stem = path.stem
    if stem.startswith("scene"):
        return False
    if stem.startswith("mjx") or any(stem.endswith(suffix) for suffix in SKIP_SUFFIXES):
        return False
    if stem in SKIP_STEMS:
        return False
    return True


def iter_candidate_xmls():
    for model_dir in sorted(p for p in MENAGERIE.iterdir() if p.is_dir() and p.name not in SKIP_DIRS):
        for xml_path in sorted(model_dir.glob("*.xml")):
            if is_candidate_xml(xml_path):
                yield xml_path


def read_license_name(model_dir: Path) -> str:
    license_path = model_dir / "LICENSE"
    if not license_path.exists():
        return "unknown"
    text = license_path.read_text(errors="replace")
    for line in text.splitlines():
        clean = line.strip()
        if clean:
            return clean[:96]
    return "unknown"


def count_features(xml_path: Path) -> dict[str, int]:
    try:
        root = ET.parse(xml_path).getroot()
    except ET.ParseError:
        return {}
    feature_tags = [
        "include",
        "joint",
        "actuator",
        "motor",
        "position",
        "velocity",
        "general",
        "tendon",
        "equality",
        "sensor",
        "camera",
        "texture",
        "material",
        "mesh",
        "geom",
    ]
    counts = {tag: 0 for tag in feature_tags}
    for element in root.iter():
        if element.tag in counts:
            counts[element.tag] += 1
    return counts


def make_wrapper(slug: str, xml_rel: str, display_name: str, demos_dir: Path) -> Path:
    wrapper = demos_dir / f"{slug}.py"
    wrapper.write_text(
        "\n".join(
            [
                "from pathlib import Path",
                "import sys",
                "",
                "REPO_ROOT = Path(__file__).resolve().parents[4]",
                "sys.path.insert(0, str(REPO_ROOT / 'codex/cross_sim_ports/ports'))",
                "from mujoco_menagerie_auto_demo import main",
                "",
                "",
                "if __name__ == '__main__':",
                f"    raise SystemExit(main(REPO_ROOT / {xml_rel!r}, {display_name!r}))",
                "",
            ]
        )
    )
    return wrapper


def validate_xml_inprocess(xml_path: Path, duration: float) -> tuple[bool, dict, str]:
    started = time.time()
    try:
        system, stats = build_demo_system(xml_path)
        while system.GetChTime() < duration:
            system.DoStepDynamics(1.0e-3)
        stats_dict = {
            "model": stats.model,
            "mesh_assets": stats.mesh_assets,
            "materials": stats.materials,
            "mjcf_bodies": stats.bodies,
            "geoms": stats.geoms,
            "mesh_geoms": stats.mesh_geoms,
            "primitive_geoms": stats.primitive_geoms,
            "skipped_collision_geoms": stats.skipped_geoms,
            "chrono_bodies": stats.chrono_bodies,
            "missing_assets": stats.missing_assets,
            "unsupported_geoms": stats.unsupported_geoms,
            "system_bodies": system.GetNumBodies(),
            "runtime_s": round(time.time() - started, 3),
        }
        portable = (
            stats.missing_assets == 0
            and stats.unsupported_geoms == 0
            and stats.chrono_bodies > 0
            and (stats.mesh_geoms + stats.primitive_geoms) > 0
        )
        reason = "passed visual-asset import gate" if portable else "failed stats gate"
        return portable, stats_dict, reason
    except Exception as exc:  # noqa: BLE001
        return False, {"runtime_s": round(time.time() - started, 3)}, f"{type(exc).__name__}: {exc}"


def validate_xml(xml_path: Path, duration: float, timeout: float) -> tuple[bool, dict, str]:
    command = [
        sys.executable,
        str(Path(__file__).resolve()),
        "--validate-one",
        str(xml_path),
        "--duration",
        str(duration),
    ]
    try:
        completed = subprocess.run(command, check=False, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, {"runtime_s": timeout}, f"TimeoutExpired: validation exceeded {timeout:.1f}s"
    if completed.returncode != 0:
        message = (completed.stderr or completed.stdout or "").strip().splitlines()
        detail = message[-1] if message else f"validator exited with code {completed.returncode}"
        return False, {}, detail
    try:
        payload = json.loads(completed.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError) as exc:
        return False, {}, f"invalid validator output: {exc}"
    return payload["portable"], payload["stats"], payload["reason"]


def build(out_dir: Path, duration: float, timeout: float, limit: int | None = None) -> list[dict]:
    demos_dir = out_dir / "demos"
    catalog_dir = out_dir / "catalog"
    screenshots_dir = out_dir / "screenshots"
    sheets_dir = out_dir / "contact_sheets"
    for directory in (demos_dir, catalog_dir, screenshots_dir, sheets_dir):
        directory.mkdir(parents=True, exist_ok=True)

    entries = []
    candidates = list(iter_candidate_xmls())
    if limit is not None:
        candidates = candidates[:limit]

    for index, xml_path in enumerate(candidates, 1):
        xml_rel = xml_path.relative_to(REPO_ROOT).as_posix()
        slug = slugify(f"{xml_path.parent.name}__{xml_path.stem}")
        display_name = f"{xml_path.parent.name}/{xml_path.stem}"
        features = count_features(xml_path)
        portable, stats, reason = validate_xml(xml_path, duration, timeout)
        wrapper_rel = None
        if portable:
            wrapper = make_wrapper(slug, xml_rel, display_name, demos_dir)
            wrapper_rel = wrapper.relative_to(REPO_ROOT).as_posix()
        entry = {
            "slug": slug,
            "display_name": display_name,
            "xml": xml_rel,
            "demo": wrapper_rel,
            "portable": portable,
            "reason": reason,
            "license_hint": read_license_name(xml_path.parent),
            "features": features,
            "stats": stats,
        }
        entries.append(entry)
        status = "PASS" if portable else "SKIP"
        print(f"[{index:03d}/{len(candidates):03d}] {status} {display_name}: {reason}", flush=True)

    catalog_path = catalog_dir / "portable_catalog.json"
    catalog_path.write_text(json.dumps(entries, indent=2, sort_keys=True))
    jsonl_path = catalog_dir / "validation_summary.jsonl"
    jsonl_path.write_text("".join(json.dumps(entry, sort_keys=True) + "\n" for entry in entries))
    write_readme(out_dir, entries)
    return entries


def write_readme(out_dir: Path, entries: list[dict]) -> None:
    portable = [entry for entry in entries if entry["portable"]]
    skipped = [entry for entry in entries if not entry["portable"]]
    jointed = [entry for entry in portable if entry.get("features", {}).get("joint", 0) > 0]
    joint_count = sum(entry.get("features", {}).get("joint", 0) for entry in portable)
    lines = [
        "# MuJoCo Menagerie to PyChrono Demo Ports",
        "",
        "This folder is generated from the local `external/mujoco_menagerie` checkout.",
        "Each portable entry is a visual/asset import demo: MJCF hierarchy, mesh assets,",
        "materials, poses, and common visual primitives are loaded into PyChrono.",
        "The demos intentionally do not claim full MuJoCo dynamics equivalence for",
        "actuators, tendons, contacts, or sensors.",
        "",
        "Motion support is split into two levels. `--motion kinematic` applies a",
        "PyChrono-side forward-kinematics preview over parsed MJCF hinge/slide joints",
        "so articulated meshes visibly move in the Irrlicht scene. Full dynamics",
        "requires a separate mapping of MJCF inertials, joints, constraints, actuators,",
        "contacts, and controllers into Chrono bodies, links, motors, and contact",
        "materials; these visual-import demos do not claim that equivalence.",
        "",
        f"- Portable demos: {len(portable)}",
        f"- Portable demos with MJCF joints for kinematic preview: {len(jointed)}",
        f"- MJCF joint declarations in portable demos: {joint_count}",
        f"- Skipped candidates: {len(skipped)}",
        "- Catalog: `catalog/portable_catalog.json`",
        "- Screenshots: `screenshots/`",
        "- Contact sheets: `contact_sheets/`",
        "",
        "Run one demo:",
        "",
        "```bash",
        "conda run -n chrono python codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py --no-vis --duration 0.05",
        "conda run -n chrono python codex/cross_sim_ports/mujoco_menagerie_pychrono_demos/demos/unitree_go2_go2.py --motion kinematic --duration 1.2",
        "```",
        "",
        "Capture the portable set:",
        "",
        "```bash",
        "conda run -n chrono python codex/cross_sim_ports/tools/capture_mujoco_menagerie_pychrono_demos.py",
        "conda run -n chrono python codex/cross_sim_ports/tools/capture_mujoco_menagerie_pychrono_demos.py --motion kinematic",
        "```",
        "",
        "## Portable Demos",
        "",
        "| Demo | Source XML | Mesh geoms | Primitive geoms |",
        "|---|---|---:|---:|",
    ]
    for entry in portable:
        stats = entry["stats"]
        lines.append(
            f"| `{entry['demo']}` | `{entry['xml']}` | {stats.get('mesh_geoms', 0)} | "
            f"{stats.get('primitive_geoms', 0)} |"
        )
    if skipped:
        lines.extend(["", "## Skipped Candidates", "", "| Source XML | Reason |", "|---|---|"])
        for entry in skipped:
            lines.append(f"| `{entry['xml']}` | {entry['reason']} |")
    (out_dir / "README.md").write_text("\n".join(lines) + "\n")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    parser.add_argument("--duration", type=float, default=0.02)
    parser.add_argument("--timeout", type=float, default=75.0)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--validate-one")
    args = parser.parse_args()
    if args.validate_one:
        portable, stats, reason = validate_xml_inprocess(Path(args.validate_one), args.duration)
        print(json.dumps({"portable": portable, "stats": stats, "reason": reason}, sort_keys=True))
        return 0
    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = REPO_ROOT / out_dir
    build(out_dir, args.duration, args.timeout, args.limit)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
