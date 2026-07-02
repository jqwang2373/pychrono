from __future__ import annotations

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "downloads" / "ambientcg" / "extracted"
OUT = ROOT / "curated" / "textures" / "ambientcg"

TEXTURES = {
    "Concrete019": ["concrete floors", "warehouse slabs", "dock pavement"],
    "WoodFloor041": ["kitchen floors", "furniture surfaces", "library floors"],
    "Metal032": ["industrial panels", "robot props", "warehouse racks"],
    "Road012A": ["city roads", "parking garage", "airport service lane"],
    "Tiles074": ["kitchen tiles", "hospital floors", "lab floors"],
    "Cardboard002": ["cartons", "shipping boxes", "warehouse props"],
}

CHANNELS = {
    "Color": "color",
    "NormalGL": "normal_gl",
    "NormalDX": "normal_dx",
    "Roughness": "roughness",
    "Displacement": "displacement",
    "AmbientOcclusion": "ambient_occlusion",
    "Metalness": "metalness",
}


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "source": "https://ambientCG.com",
        "license": "Creative Commons CC0 1.0 Universal",
        "license_page": "https://ambientCG.com/license",
        "textures": {},
    }
    for asset, recommended_for in TEXTURES.items():
        src_dir = SRC / asset
        dst_dir = OUT / asset
        dst_dir.mkdir(parents=True, exist_ok=True)
        files = {}
        for src in src_dir.glob("*.jpg"):
            for marker, key in CHANNELS.items():
                if marker in src.name:
                    dst = dst_dir / src.name
                    shutil.copy2(src, dst)
                    files[key] = str(dst.relative_to(ROOT))
                    break
        preview = src_dir / f"{asset}.png"
        if preview.exists():
            shutil.copy2(preview, dst_dir / preview.name)
            files["preview"] = str((dst_dir / preview.name).relative_to(ROOT))
        manifest["textures"][asset] = {
            "recommended_for": recommended_for,
            "download_url": f"https://ambientCG.com/get?file={asset}_1K-JPG.zip",
            "files": files,
        }
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(OUT / "manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
