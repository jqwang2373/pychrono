#!/usr/bin/env python3
"""Build a Genesis examples inventory for semantic PyChrono porting."""

from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
GENESIS_ROOT = REPO_ROOT / "external" / "genesis-world"
EXAMPLES_ROOT = GENESIS_ROOT / "examples"
OUT_ROOT = REPO_ROOT / "codex" / "genesis_ports"
CATALOG_DIR = OUT_ROOT / "catalog"
SOURCE_CARD_DIR = OUT_ROOT / "source_cards"

MORPH_RE = re.compile(r"gs\.morphs\.([A-Za-z_][A-Za-z0-9_]*)")
MATERIAL_RE = re.compile(r"gs\.materials(?:\.[A-Za-z_][A-Za-z0-9_]*)*")
OPTION_RE = re.compile(r"gs\.options\.([A-Za-z_][A-Za-z0-9_]*)")
SENSOR_RE = re.compile(r"gs\.sensors\.([A-Za-z_][A-Za-z0-9_]*)")
SURFACE_RE = re.compile(r"gs\.surfaces\.([A-Za-z_][A-Za-z0-9_]*)")
RENDER_RE = re.compile(r"gs\.renderers\.([A-Za-z_][A-Za-z0-9_]*)")
FILE_REF_RE = re.compile(r"file\s*=\s*['\"]([^'\"]+)['\"]")
N_ENVS_RE = re.compile(r"n_envs\s*=\s*([A-Za-z0-9_]+|\d+)")


@dataclass
class ExampleRecord:
    example_id: str
    relative_path: str
    category: str
    stem: str
    sha256_12: str
    line_count: int
    imports: list[str]
    morphs: list[str]
    materials: list[str]
    options: list[str]
    sensors: list[str]
    surfaces: list[str]
    renderers: list[str]
    file_refs: list[str]
    flags: list[str]
    portability: str
    conversion_action: str
    pychrono_strategy: str
    verification_gate: str
    limitations: list[str]


def git_commit() -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(GENESIS_ROOT), "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def parse_imports(text: str) -> list[str]:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return []
    imports: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.add(alias.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module.split(".")[0])
    return sorted(imports)


def unique_matches(pattern: re.Pattern[str], text: str) -> list[str]:
    return sorted(set(pattern.findall(text)))


def make_id(relative_path: str) -> str:
    slug = relative_path[:-3].replace("/", "__").replace("-", "_")
    return slug


def category_for(relative_path: str) -> str:
    parts = relative_path.split("/")
    return parts[0] if len(parts) > 1 else "root"


def detect_flags(text: str, imports: list[str], morphs: list[str], file_refs: list[str]) -> list[str]:
    lowered = text.lower()
    flags: set[str] = set()
    rl_markers = (
        "onpolicyrunner",
        "rsl_rl",
        "train_cfg",
        "reward_cfg",
        "obs_cfg",
        "command_cfg",
        "runner.load",
        "get_inference_policy",
        "behavior_cloning",
        "logs/",
        "policy(",
    )
    if "rsl_rl" in imports or any(marker in lowered for marker in rl_markers):
        flags.add("rl_or_training_harness")
    if "gpu" in lowered or "multi_gpu" in lowered or "ddp" in lowered:
        flags.add("gpu_or_multi_env")
    if "keyboard" in lowered or "teleop" in lowered or "imgui" in lowered or "viewer_plugin" in lowered:
        flags.add("interactive_control")
    if "add_camera" in text or "render" in lowered or "Rasterizer" in text or "RayTracer" in text:
        flags.add("camera_or_rendering")
    if "add_sensor" in text or "gs.sensors" in text:
        flags.add("sensor_model")
    if any(m in morphs for m in ("MJCF",)):
        flags.add("mjcf_asset")
    if any(m in morphs for m in ("URDF",)):
        flags.add("urdf_asset")
    if any(m in morphs for m in ("Drone",)):
        flags.add("drone_asset")
    if any(m in morphs for m in ("Mesh", "Terrain", "USD")):
        flags.add("mesh_or_stage_asset")
    if any(token in text for token in ("materials.MPM", "materials.SPH", "materials.PBD", "materials.FEM", "Elastic", "Cloth")):
        flags.add("soft_fluid_or_deformable")
    if "requires_grad" in text or re.search(r"\bgrad\b", lowered) or "differentiable" in lowered:
        flags.add("differentiable")
    if "n_envs" in text or N_ENVS_RE.search(text):
        flags.add("batched_envs")
    if any(ref.endswith(".xml") or "/xml/" in ref or ref.startswith("xml/") for ref in file_refs):
        flags.add("mjcf_file_ref")
    if any(ref.endswith(".urdf") or "/urdf/" in ref or ref.startswith("urdf/") for ref in file_refs):
        flags.add("urdf_file_ref")
    return sorted(flags)


def classify(category: str, morphs: list[str], flags: list[str], text: str) -> tuple[str, str, str, str, list[str]]:
    flags_set = set(flags)
    limitations: list[str] = []
    rl_harness = "rl_or_training_harness" in flags_set
    if rl_harness:
        limitations.append("RL/training policy, logs, rewards, or batched harness are not ported; the underlying physical scene is converted as a PyChrono semantic port.")

    primitive_morphs = {"Plane", "Box", "Sphere", "Cylinder"}
    only_primitives = bool(morphs) and set(morphs).issubset(primitive_morphs | {"Mesh"})

    if category == "drone":
        limitations.append("Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.")
        return (
            "partial",
            "drone_force_dynamics_port",
            "Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.",
            "static_plus_headless_dynamics_gate",
            limitations,
        )

    if category == "locomotion":
        limitations.append("Genesis locomotion policy execution is not ported; the robot body and gait proxy are represented in PyChrono.")
        return (
            "partial",
            "urdf_import_or_semantic_port",
            "Reproduce the quadruped scene with PyChrono primitives and gait/contact diagnostics; use URDF import only when runtime support is available.",
            "static_plus_headless_robot_gate",
            limitations,
        )

    if category == "manipulation":
        limitations.append("Genesis manipulation policy/data-loading harness is not ported; the robot/object scene is represented as a PyChrono semantic robot port.")
        return (
            "partial",
            "mjcf_semantic_robot_port",
            "Recreate the manipulator scene with MJCF asset import where possible, otherwise use a PyChrono serial-arm fallback.",
            "static_plus_headless_robot_gate",
            limitations,
        )

    if "soft_fluid_or_deformable" in flags_set:
        limitations.append("Genesis soft/fluid/deformable solver semantics are not directly equivalent to core PyChrono rigid-body examples.")
        return (
            "surrogate",
            "semantic_surrogate_port",
            "Create a PyChrono surrogate with rigid particles, FEA markers, or contact proxies; preserve scene intent and diagnostics.",
            "static_plus_headless_surrogate_gate",
            limitations,
        )

    if "differentiable" in flags_set:
        limitations.append("Differentiable simulation gradients are Genesis-specific in these examples.")
        return (
            "partial",
            "forward_dynamics_port",
            "Port the forward PyChrono dynamics and log the missing gradient API as an explicit limitation.",
            "static_plus_headless_gate",
            limitations,
        )

    if "sensor_model" in flags_set:
        limitations.append("Genesis sensor APIs need PyChrono diagnostic or visualization probes rather than exact sensor parity.")
        return (
            "partial",
            "sensor_diagnostic_port",
            "Port the physical scene and emit PyChrono-derived proxy sensor diagnostics.",
            "static_plus_headless_sensor_gate",
            limitations,
        )

    if "drone_asset" in flags_set:
        limitations.append("Genesis drone propeller RPM API maps to PyChrono body forces/torques, not a native Drone morph.")
        return (
            "partial",
            "drone_force_dynamics_port",
            "Build a PyChrono multibody or single-body quadrotor surrogate with rotor thrust forces and trajectory diagnostics.",
            "static_plus_headless_dynamics_gate",
            limitations,
        )

    if "mjcf_asset" in flags_set or "mjcf_file_ref" in flags_set:
        limitations.append("PyChrono does not provide a direct MJCF scene loader in this environment; use semantic robot/rigid port.")
        return (
            "partial",
            "mjcf_semantic_robot_port",
            "Recreate the referenced robot or rigid scene with PyChrono bodies, joints, motors, and contact diagnostics.",
            "static_plus_headless_robot_gate",
            limitations,
        )

    if "urdf_asset" in flags_set or "urdf_file_ref" in flags_set:
        limitations.append("Use ChParserURDF when runtime libraries are available; keep a manual semantic fallback.")
        return (
            "direct_or_partial",
            "urdf_import_or_semantic_port",
            "Import URDF via pychrono.parsers where possible, otherwise reproduce the articulated robot with PyChrono primitives.",
            "static_plus_headless_robot_gate",
            limitations,
        )

    if "camera_or_rendering" in flags_set:
        limitations.append("Rendering API is not a physics requirement; verify via visual capture only after the physics gate passes.")
        return (
            "partial",
            "visual_scene_port",
            "Port the rigid scene and replace camera/rendering calls with Irrlicht visualization and capture hooks.",
            "static_plus_headless_visual_gate",
            limitations,
        )

    if only_primitives or category in {"collision", "rigid"}:
        return (
            "direct",
            "rigid_contact_dynamics_port",
            "Translate Genesis primitive rigid bodies, gravity, contact, joints, and forces into PyChrono NSC dynamics.",
            "static_plus_headless_contact_gate",
            limitations,
        )

    limitations.append("Needs manual review because the API pattern is not covered by the current rule set.")
    return (
        "review",
        "manual_source_card_first",
        "Write a source card, then decide between exact PyChrono dynamics, semantic surrogate, or metadata-only record.",
        "static_catalog_gate",
        limitations,
    )


def summarize_text(text: str, record: ExampleRecord) -> str:
    subject = ", ".join(record.morphs[:5]) if record.morphs else "Genesis scene"
    if len(record.morphs) > 5:
        subject += ", ..."
    refs = ", ".join(record.file_refs[:4]) if record.file_refs else "no external asset refs"
    return (
        f"{record.relative_path} builds a Genesis {record.category} example using {subject}. "
        f"Asset references: {refs}. Portability is `{record.portability}` via `{record.conversion_action}`."
    )


def write_source_card(record: ExampleRecord) -> None:
    path = SOURCE_CARD_DIR / f"{record.example_id}.md"
    flags = ", ".join(record.flags) if record.flags else "none"
    limitations = "\n".join(f"- {item}" for item in record.limitations) if record.limitations else "- None recorded."
    file_refs = "\n".join(f"- `{item}`" for item in record.file_refs) if record.file_refs else "- None."
    text = f"""# Genesis Source Card: {record.example_id}

- Source: `external/genesis-world/{record.relative_path}`
- Category: `{record.category}`
- Source hash: `{record.sha256_12}`
- Portability: `{record.portability}`
- Conversion action: `{record.conversion_action}`
- Verification gate: `{record.verification_gate}`

## Source Semantics

{summarize_text('', record)}

## Genesis API Surface

- Morphs: `{', '.join(record.morphs) if record.morphs else 'none'}`
- Materials: `{', '.join(record.materials) if record.materials else 'none'}`
- Options: `{', '.join(record.options) if record.options else 'none'}`
- Sensors: `{', '.join(record.sensors) if record.sensors else 'none'}`
- Surfaces: `{', '.join(record.surfaces) if record.surfaces else 'none'}`
- Renderers: `{', '.join(record.renderers) if record.renderers else 'none'}`
- Flags: `{flags}`

## Asset References

{file_refs}

## PyChrono Strategy

{record.pychrono_strategy}

## Known Limitations

{limitations}
"""
    path.write_text(text, encoding="utf-8")


def record_for(path: Path) -> ExampleRecord:
    rel = path.relative_to(GENESIS_ROOT).as_posix()
    rel_examples = path.relative_to(EXAMPLES_ROOT).as_posix()
    text = path.read_text(encoding="utf-8")
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]
    imports = parse_imports(text)
    morphs = unique_matches(MORPH_RE, text)
    materials = unique_matches(MATERIAL_RE, text)
    options = unique_matches(OPTION_RE, text)
    sensors = unique_matches(SENSOR_RE, text)
    surfaces = unique_matches(SURFACE_RE, text)
    renderers = unique_matches(RENDER_RE, text)
    file_refs = sorted(set(FILE_REF_RE.findall(text)))
    category = category_for(rel_examples)
    flags = detect_flags(text, imports, morphs, file_refs)
    portability, action, strategy, gate, limitations = classify(category, morphs, flags, text)
    return ExampleRecord(
        example_id=make_id(rel_examples),
        relative_path=rel,
        category=category,
        stem=path.stem,
        sha256_12=digest,
        line_count=text.count("\n") + 1,
        imports=imports,
        morphs=morphs,
        materials=materials,
        options=options,
        sensors=sensors,
        surfaces=surfaces,
        renderers=renderers,
        file_refs=file_refs,
        flags=flags,
        portability=portability,
        conversion_action=action,
        pychrono_strategy=strategy,
        verification_gate=gate,
        limitations=limitations,
    )


def write_markdown(records: list[ExampleRecord], commit: str) -> None:
    by_category = Counter(record.category for record in records)
    by_portability = Counter(record.portability for record in records)
    by_action = Counter(record.conversion_action for record in records)

    lines = [
        "# Genesis-to-PyChrono Inventory",
        "",
        f"- Genesis repo: `external/genesis-world`",
        f"- Genesis commit: `{commit}`",
        f"- Example files scanned: `{len(records)}`",
        "",
        "## Category Counts",
        "",
        "| category | count |",
        "|---|---:|",
    ]
    for key, count in sorted(by_category.items()):
        lines.append(f"| `{key}` | {count} |")

    lines += [
        "",
        "## Portability Counts",
        "",
        "| portability | count |",
        "|---|---:|",
    ]
    for key, count in sorted(by_portability.items()):
        lines.append(f"| `{key}` | {count} |")

    lines += [
        "",
        "## Conversion Actions",
        "",
        "| action | count |",
        "|---|---:|",
    ]
    for key, count in sorted(by_action.items()):
        lines.append(f"| `{key}` | {count} |")

    lines += [
        "",
        "## Example-Level Plan",
        "",
        "| id | source | portability | action | gate |",
        "|---|---|---|---|---|",
    ]
    for record in sorted(records, key=lambda item: item.relative_path):
        lines.append(
            f"| `{record.example_id}` | `{record.relative_path}` | `{record.portability}` | "
            f"`{record.conversion_action}` | `{record.verification_gate}` |"
        )

    (CATALOG_DIR / "genesis_examples_inventory.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_category_matrix(records: list[ExampleRecord]) -> None:
    matrix: dict[str, Counter[str]] = defaultdict(Counter)
    for record in records:
        matrix[record.category][record.portability] += 1
    portabilities = sorted({record.portability for record in records})
    lines = [
        "# Genesis Portability Matrix",
        "",
        "| category | " + " | ".join(portabilities) + " |",
        "|---|" + "|".join("---:" for _ in portabilities) + "|",
    ]
    for category in sorted(matrix):
        row = [category] + [str(matrix[category].get(portability, 0)) for portability in portabilities]
        lines.append("| `" + row[0] + "` | " + " | ".join(row[1:]) + " |")
    (CATALOG_DIR / "genesis_portability_matrix.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    CATALOG_DIR.mkdir(parents=True, exist_ok=True)
    SOURCE_CARD_DIR.mkdir(parents=True, exist_ok=True)
    records = [record_for(path) for path in sorted(EXAMPLES_ROOT.rglob("*.py"))]
    commit = git_commit()
    payload = {
        "genesis_root": str(GENESIS_ROOT.relative_to(REPO_ROOT)),
        "genesis_commit": commit,
        "example_count": len(records),
        "records": [asdict(record) for record in records],
    }
    (CATALOG_DIR / "genesis_examples_inventory.json").write_text(json.dumps(payload, indent=2), encoding="utf-8")
    write_markdown(records, commit)
    write_category_matrix(records)
    for record in records:
        write_source_card(record)
    print(f"wrote {len(records)} records from Genesis commit {commit}")
    print(f"catalog: {CATALOG_DIR / 'genesis_examples_inventory.md'}")
    print(f"source_cards: {SOURCE_CARD_DIR}")


if __name__ == "__main__":
    main()
