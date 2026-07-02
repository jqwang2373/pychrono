from __future__ import annotations

import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "downloads" / "kenney"
OUT = ROOT / "curated" / "kenney"

PACKS = {
    "factory-kit": {
        "source_page": "https://kenney.nl/assets/factory-kit",
        "download_url": "https://kenney.nl/media/pages/assets/factory-kit/edaac9d4f6-1777639602/kenney_factory-kit_3.0.zip",
        "recommended_for": ["warehouse", "factory", "airport baggage", "port crane", "robotic workcell"],
        "models": [
            "box-large",
            "box-small",
            "box-wide",
            "cone",
            "conveyor",
            "conveyor-long",
            "conveyor-corner",
            "conveyor-stripe",
            "crane",
            "crane-lift",
            "crane-magnet",
            "machine",
            "pipe-large-long",
            "robot-arm-a",
            "robot-arm-b",
            "scanner-high",
            "screen-flat",
        ],
    },
    "furniture-kit": {
        "source_page": "https://kenney.nl/assets/furniture-kit",
        "download_url": "https://kenney.nl/media/pages/assets/furniture-kit/440e0608a4-1677580847/kenney_furniture-kit.zip",
        "recommended_for": ["kitchen", "restaurant", "hospital room", "library", "office", "lab"],
        "models": [
            "bookcaseOpen",
            "books",
            "cardboardBoxClosed",
            "chair",
            "computerScreen",
            "desk",
            "kitchenBar",
            "kitchenBlender",
            "kitchenCabinet",
            "kitchenCabinetDrawer",
            "kitchenCabinetUpper",
            "kitchenCoffeeMachine",
            "kitchenFridgeLarge",
            "kitchenMicrowave",
            "kitchenSink",
            "kitchenStove",
            "plantSmall1",
            "pottedPlant",
            "table",
            "toaster",
            "trashcan",
        ],
    },
    "food-kit": {
        "source_page": "https://kenney.nl/assets/food-kit",
        "download_url": "https://kenney.nl/media/pages/assets/food-kit/83086fa91c-1719418518/kenney_food-kit.zip",
        "recommended_for": ["kitchen", "restaurant", "supermarket", "bakery"],
        "models": [
            "apple",
            "banana",
            "barrel",
            "bread",
            "carrot",
            "carton",
            "carton-small",
            "cheese",
            "croissant",
            "donut",
            "maki-vegetable",
            "pizza",
            "pizza-box",
            "skewer-vegetables",
        ],
    },
    "car-kit": {
        "source_page": "https://kenney.nl/assets/car-kit",
        "download_url": "https://kenney.nl/media/pages/assets/car-kit/1a312ec241-1775131960/kenney_car-kit.zip",
        "recommended_for": ["parking garage", "city intersection", "warehouse yard", "airport ground vehicles"],
        "models": [
            "ambulance",
            "box",
            "delivery",
            "delivery-flat",
            "firetruck",
            "garbage-truck",
            "sedan",
            "sedan-sports",
            "suv",
            "taxi",
            "truck",
            "truck-flat",
            "van",
            "wheel-default",
            "wheel-truck",
        ],
    },
    "modular-space-kit": {
        "source_page": "https://kenney.nl/assets/modular-space-kit",
        "download_url": "https://kenney.nl/media/pages/assets/modular-space-kit/8261428a47-1771146076/kenney_modular-space-kit_1.0.zip",
        "recommended_for": ["space station", "cargo bay", "rover base"],
        "models": [
            "cables",
            "corridor",
            "corridor-corner",
            "corridor-wide",
            "gate",
            "gate-door",
            "room-large",
            "room-small",
            "room-wide",
            "stairs",
            "template-floor",
            "template-floor-big",
            "template-wall",
            "template-wall-corner",
            "template-wall-half",
        ],
    },
    "pirate-kit": {
        "source_page": "https://kenney.nl/assets/pirate-kit",
        "download_url": "https://kenney.nl/media/pages/assets/pirate-kit/e6d4bb1525-1771333093/kenney_pirate-kit.zip",
        "recommended_for": ["dock", "ship deck", "marine lab", "harbor"],
        "models": [
            "barrel",
            "boat-row-large",
            "crate",
            "crate-bottles",
            "structure-platform-dock",
            "structure-platform-dock-small",
            "ship-large",
            "ship-medium",
            "ship-small",
            "ship-wreck",
        ],
    },
}


def copy_model(pack: str, model: str) -> dict[str, str | None]:
    pack_src = SRC / pack / "Models"
    dst_dir = OUT / pack / model
    dst_dir.mkdir(parents=True, exist_ok=True)

    record: dict[str, str | None] = {"obj": None, "mtl": None, "glb": None}
    obj = pack_src / "OBJ format" / f"{model}.obj"
    mtl = pack_src / "OBJ format" / f"{model}.mtl"
    glb = pack_src / "GLB format" / f"{model}.glb"

    if obj.exists():
        shutil.copy2(obj, dst_dir / f"{model}.obj")
        record["obj"] = str((dst_dir / f"{model}.obj").relative_to(ROOT))
    if mtl.exists():
        shutil.copy2(mtl, dst_dir / f"{model}.mtl")
        record["mtl"] = str((dst_dir / f"{model}.mtl").relative_to(ROOT))
    if glb.exists():
        shutil.copy2(glb, dst_dir / f"{model}.glb")
        record["glb"] = str((dst_dir / f"{model}.glb").relative_to(ROOT))

    tex_src = pack_src / "OBJ format" / "Textures"
    if tex_src.exists():
        tex_dst = dst_dir / "Textures"
        if tex_dst.exists():
            shutil.rmtree(tex_dst)
        shutil.copytree(tex_src, tex_dst)
        record["texture_dir"] = str(tex_dst.relative_to(ROOT))

    return record


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "root": str(ROOT),
        "license_policy": "Kenney packages are Creative Commons Zero (CC0); retain License.txt copies for provenance.",
        "packs": {},
    }
    for pack, spec in PACKS.items():
        pack_out = OUT / pack
        pack_out.mkdir(parents=True, exist_ok=True)
        license_src = SRC / pack / "License.txt"
        if license_src.exists():
            shutil.copy2(license_src, pack_out / "License.txt")
        entries = {}
        missing = []
        for model in spec["models"]:
            record = copy_model(pack, model)
            if any(record.get(k) for k in ("obj", "glb")):
                entries[model] = record
            else:
                missing.append(model)
        manifest["packs"][pack] = {
            "source_page": spec["source_page"],
            "download_url": spec["download_url"],
            "license": "Creative Commons Zero (CC0)",
            "license_file": str((pack_out / "License.txt").relative_to(ROOT)) if (pack_out / "License.txt").exists() else None,
            "recommended_for": spec["recommended_for"],
            "models": entries,
            "missing_requested_models": missing,
        }

    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(OUT / "manifest.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
