from __future__ import annotations

import json
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[4]
ASSET_ROOT = Path(__file__).resolve().parents[1]
MENAGERIE = REPO_ROOT / "external" / "mujoco_menagerie"
OUT = ASSET_ROOT / "curated" / "mujoco_menagerie"

ROBOTS = {
    "boston_dynamics_spot": "quadruped robot dog with optional arm; strong candidate for warehouse/dock inspection scenes",
    "unitree_go2": "compact quadruped robot dog; strong candidate for indoor/outdoor robot demos",
    "unitree_go1": "compact quadruped robot dog; related but useful as Go2 comparison",
    "anybotics_anymal_c": "industrial quadruped inspection robot",
    "google_barkour_vb": "quadruped agility robot",
    "franka_emika_panda": "tabletop manipulator for kitchen/lab/warehouse manipulation",
    "kuka_iiwa_14": "industrial manipulator for warehouse/factory demos",
    "universal_robots_ur5e": "industrial cobot for pick-and-place demos",
    "skydio_x2": "drone mesh/model for inspection scenes",
    "agility_cassie": "biped robot for locomotion demos",
    "robotis_op3": "humanoid robot for indoor scenes",
    "hello_robot_stretch": "mobile manipulator for service/kitchen scenes",
}


def count_files(root: Path, suffixes: tuple[str, ...]) -> int:
    return sum(1 for p in root.rglob("*") if p.is_file() and p.suffix.lower() in suffixes)


def first_line(path: Path) -> str | None:
    if not path.exists():
        return None
    try:
        for line in path.read_text(errors="ignore").splitlines():
            line = line.strip()
            if line:
                return line
    except Exception:
        return None
    return None


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    entries = {}
    for name, note in ROBOTS.items():
        root = MENAGERIE / name
        if not root.exists():
            entries[name] = {"available": False, "note": note}
            continue
        license_path = root / "LICENSE"
        readme_path = root / "README.md"
        entries[name] = {
            "available": True,
            "note": note,
            "root": str(root.relative_to(REPO_ROOT)),
            "license_file": str(license_path.relative_to(REPO_ROOT)) if license_path.exists() else None,
            "license_first_line": first_line(license_path),
            "readme": str(readme_path.relative_to(REPO_ROOT)) if readme_path.exists() else None,
            "mjcf_files": [str(p.relative_to(REPO_ROOT)) for p in sorted(root.glob("*.xml"))],
            "mesh_counts": {
                "obj": count_files(root, (".obj",)),
                "stl": count_files(root, (".stl",)),
                "dae": count_files(root, (".dae",)),
            },
            "preview_images": [str(p.relative_to(REPO_ROOT)) for p in sorted(root.glob("*.png"))],
        }

    manifest = {
        "source": "external/mujoco_menagerie",
        "upstream": "https://github.com/google-deepmind/mujoco_menagerie",
        "policy": "Use each robot's local LICENSE file; do not assume a single license for the entire collection.",
        "robots": entries,
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(OUT / "manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
