from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DL = ROOT / "downloads" / "polyhaven"
OUT = ROOT / "curated" / "high_quality" / "polyhaven"

ASSETS = [
    "modular_factory_facade",
    "hand_truck",
    "plastic_crate_01",
    "old_military_crate",
    "concrete_road_barrier",
    "street_lamp_01",
    "modular_wooden_pier",
    "wooden_barrels_01",
    "metal_jerrycan_green",
    "modular_industrial_pipes_01",
    "dutch_ship_medium",
]


def curl(url: str, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["curl", "-L", url, "-o", str(output)], check=True)


def files_json(asset: str) -> dict:
    path = DL / f"files_{asset}.json"
    return json.loads(path.read_text(encoding="utf-8"))


def metadata_json() -> dict:
    return json.loads((DL / "models.json").read_text(encoding="utf-8"))


def download_gltf_1k(asset: str, entry: dict) -> dict:
    target = OUT / asset
    target.mkdir(parents=True, exist_ok=True)
    gltf = entry["gltf"]["1k"]["gltf"]

    gltf_name = Path(gltf["url"]).name
    curl(gltf["url"], target / gltf_name)
    files = {"gltf": str((target / gltf_name).relative_to(ROOT))}

    for rel, info in gltf.get("include", {}).items():
        dest = target / rel
        curl(info["url"], dest)
        files[rel] = str(dest.relative_to(ROOT))
    return files


def download_thumbnail(asset: str, meta: dict) -> str | None:
    thumb = meta.get(asset, {}).get("thumbnail_url")
    if not thumb:
        return None
    dest = OUT / asset / f"{asset}_thumbnail.png"
    curl(thumb.replace("width=256&height=256", "width=768&height=768"), dest)
    return str(dest.relative_to(ROOT))


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    meta = metadata_json()
    manifest = {
        "source": "https://polyhaven.com/models",
        "license": "CC0; Poly Haven license page saved at downloads/polyhaven/LICENSE_page.html",
        "assets": {},
    }
    for asset in ASSETS:
        print(f"downloading {asset}")
        fjson = files_json(asset)
        files = download_gltf_1k(asset, fjson)
        thumb = download_thumbnail(asset, meta)
        m = meta.get(asset, {})
        manifest["assets"][asset] = {
            "name": m.get("name", asset),
            "description": m.get("description"),
            "categories": m.get("categories", []),
            "tags": m.get("tags", []),
            "polycount": m.get("polycount"),
            "dimensions": m.get("dimensions"),
            "thumbnail": thumb,
            "files": files,
        }

    license_src = DL / "LICENSE_page.html"
    if license_src.exists():
        shutil.copy2(license_src, OUT / "LICENSE_page.html")
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(OUT / "manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
