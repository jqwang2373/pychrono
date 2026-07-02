from __future__ import annotations

import argparse
import json
from pathlib import Path

import pychrono.core as chrono


ROOT = Path(__file__).resolve().parents[1]


def mesh_body(name: str, obj_path: Path, x: float) -> chrono.ChBody:
    shape = chrono.ChVisualShapeModelFile()
    shape.SetFilename(str(obj_path))
    shape.SetScale(chrono.ChVector3d(1.0, 1.0, 1.0))

    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.SetPos(chrono.ChVector3d(x, 0.0, 0.0))
    body.AddVisualShape(shape)
    return body


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=str(ROOT / "curated" / "kenney" / "manifest.json"))
    parser.add_argument("--limit", type=int, default=12)
    args = parser.parse_args()

    manifest_path = Path(args.manifest)
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    sys = chrono.ChSystemNSC()
    loaded = []
    for pack, spec in manifest["packs"].items():
        for model, files in spec["models"].items():
            rel = files.get("obj")
            if not rel:
                continue
            obj = ROOT / rel
            body = mesh_body(f"{pack}:{model}", obj, len(loaded) * 1.4)
            sys.AddBody(body)
            loaded.append((pack, model, obj))
            if len(loaded) >= args.limit:
                break
        if len(loaded) >= args.limit:
            break

    sys.DoStepDynamics(1e-3)
    print(f"loaded_visual_meshes={len(loaded)}")
    for pack, model, obj in loaded:
        print(f"{pack}/{model}: {obj.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
