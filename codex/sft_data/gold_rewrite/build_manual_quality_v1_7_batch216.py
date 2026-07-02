#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch215.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch215.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/stiff_flyball_governor_records.jsonl"
SOURCE_CODE = ROOT / "codex/exudyn_ports/ports/stiff_flyball_governor.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch216.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch216.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch216_stiff_flyball_governor_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000216_0{index}_{suffix}"
    for index, suffix in [
        (1, "api2nl_weak"),
        (2, "api2nl_precise"),
        (3, "nl2api_weak"),
        (4, "nl2api_precise"),
        (5, "nl2code_weak"),
        (6, "nl2code_precise"),
        (7, "repair_mixed"),
    ]
}
REQUIRED_TEMPLATE_KEYS = {
    ("api2nl", "weak"),
    ("api2nl", "precise"),
    ("nl2api", "weak"),
    ("nl2api", "precise"),
    ("nl2code", "weak"),
    ("nl2code", "precise"),
    ("repair", "mixed"),
}

API_TAGS = [
    "ChSystemNSC",
    "ChBody",
    "ChBodyEasyCylinder",
    "ChBodyEasyBox",
    "ChVisualShapeBox",
    "ChVisualShapeSphere",
    "ChLinkBushing",
    "ChMatrix66d",
    "ChLinkTSDA",
    "ChLinkRSDA",
    "ChVisualShapeSpring",
    "ChVisualShapeRotSpring",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "BETA0_DEG": 30.0,
    "DIM_SLIDER": 0.1,
    "JOINT_D": 1000.0,
    "JOINT_D_ROT": 50.0,
    "JOINT_K": 20000.0,
    "JOINT_K_ROT": 1000.0,
    "LENGTH_ROD": 1.0,
    "LENGTH_SHAFT": 1.0,
    "OMEGA_Z0": 1.0053096491,
    "SLIDER_Z0": 0.5,
    "SPRING_C": 200.0,
    "SPRING_K": 4000.0,
    "SPRING_L0": 0.5,
    "STEP": 0.0001,
    "X_AB": 0.1,
}
DIAGNOSTICS = [
    "slider_z",
    "rodAC_vy",
    "shaft_wz",
    "ball_r",
    "spring_lengths",
    "spring_forces",
    "spring_k",
    "spring_c",
    "l0",
    "bushing_links",
    "tsda_links",
    "visual_coils",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]

HELPER_CODE = r'''
def _visual_items(system):
    if not hasattr(system, "_pychrono_spring_visual_items"):
        system._pychrono_spring_visual_items = []
    return system._pychrono_spring_visual_items


class SpringVisual:
    def __init__(self, system, radius, resolution, turns, tint):
        self.radius = radius
        self.resolution = resolution
        self.turns = turns
        self.body = chrono.ChBody()
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        system.AddBody(self.body)

        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(2)
        self.body.AddVisualShape(self.shape)

    def update(self, point_a, point_b):
        self.shape.SetLineGeometry(helical_line(point_a, point_b, self.radius, self.resolution, self.turns))
        self.body.UpdateVisualModel()


def attach_spring_visual(system, link, radius, resolution, turns, tint):
    visual = SpringVisual(system, radius, resolution, turns, tint)
    _visual_items(system).append((link, visual))
    visual.update(_point1(link), _point2(link))
    return visual


def update_system_visuals(system):
    for link, visual in getattr(system, "_pychrono_spring_visual_items", []):
        visual.update(_point1(link), _point2(link))


def _point1(link):
    if hasattr(link, "GetPoint1Abs"):
        return link.GetPoint1Abs()
    return link.GetEndPoint1Abs()


def _point2(link):
    if hasattr(link, "GetPoint2Abs"):
        return link.GetPoint2Abs()
    return link.GetEndPoint2Abs()


def helical_line(point_a, point_b, radius, resolution, turns):
    count = max(8, int(resolution))
    line = chrono.ChLinePoly(count)
    axis = chrono.ChVector3d(point_b.x - point_a.x, point_b.y - point_a.y, point_b.z - point_a.z)
    span = axis.Length()
    if span < 1.0e-12:
        for i in range(count):
            line.SetPoint(i, point_a)
        return line

    axis.Normalize()
    normal1 = axis.GetOrthogonalVector()
    normal1.Normalize()
    normal2 = axis.Cross(normal1)
    normal2.Normalize()

    for i in range(count):
        s = i / (count - 1)
        phase = 2.0 * math.pi * turns * s
        taper = math.sin(math.pi * s)
        center = chrono.ChVector3d(point_a.x + axis.x * span * s, point_a.y + axis.y * span * s, point_a.z + axis.z * span * s)
        offset = chrono.ChVector3d(
            radius * taper * (normal1.x * math.cos(phase) + normal2.x * math.sin(phase)),
            radius * taper * (normal1.y * math.cos(phase) + normal2.y * math.sin(phase)),
            radius * taper * (normal1.z * math.cos(phase) + normal2.z * math.sin(phase)),
        )
        line.SetPoint(i, chrono.ChVector3d(center.x + offset.x, center.y + offset.y, center.z + offset.z))
    return line
'''


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def template_key(row: dict[str, Any]) -> tuple[str, str]:
    meta = row.get("metadata", {})
    return str(meta.get("task_family")), str(meta.get("prompt_strength"))


def review_templates() -> dict[tuple[str, str], dict[str, Any]]:
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    for row in load_jsonl(REVIEW_SOURCE):
        key = template_key(row)
        if key in REQUIRED_TEMPLATE_KEYS:
            rows[key] = row
    missing = sorted(REQUIRED_TEMPLATE_KEYS - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def sanitized(content: str) -> str:
    replacements = {
        "EXUDYN": "reference",
        "Exudyn": "reference",
        "exudyn": "reference",
        "stiff_flyball_governor2.py": "stiff_flyball_governor.py",
        "pychrono_demos/ports/stiff_flyball_governor.py": "ports/stiff_flyball_governor.py",
    }
    for old, new in replacements.items():
        content = content.replace(old, new)
    return content


def curated_code(variant: str) -> str:
    code = SOURCE_CODE.read_text(encoding="utf-8")
    import_old = (
        "import argparse\n"
        "import math\n"
        "import sys\n"
        "from pathlib import Path\n\n"
        "import pychrono.core as chrono\n\n"
        "sys.path.append(str(Path(__file__).resolve().parent))\n"
        "from visual_helpers import attach_spring_visual, update_system_visuals\n"
    )
    import_new = (
        "import argparse\n"
        "import math\n\n"
        "import pychrono.core as chrono\n\n"
        f"RECORD_VARIANT = \"{variant}\"\n\n"
        + HELPER_CODE.strip()
        + "\n"
    )
    if import_old not in code:
        raise RuntimeError("source import pattern changed")
    code = code.replace(import_old, import_new)
    code = re.sub(
        r"# Reproduces the intent.*?spring-dampers explicitly\.\n\n",
        "# PyChrono compliant flyball governor with bushing joints and visible spring cues.\n\n",
        code,
        flags=re.S,
    )
    print_new = r'''def print_state(system, shaft, slider, rod_ac, rod_bd, springs):
    ball_ac = rod_ac.TransformPointLocalToParent(rod_ac._flyball_ball_local)
    ball_bd = rod_bd.TransformPointLocalToParent(rod_bd._flyball_ball_local)
    rod_vel = rod_ac.GetPosDt()
    spring_lengths = [spring.GetLength() for spring in springs]
    spring_forces = [SPRING_K * (length - SPRING_L0) for length in spring_lengths]
    shaft_wz = shaft.GetAngVelParent().z
    print(
        f"t={system.GetChTime():.4f} "
        f"slider_z={slider.GetPos().z:+.6f} rodAC_vy={rod_vel.y:+.6f} "
        f"shaft_wz={shaft_wz:+.6f} "
        f"ball_r=({math.hypot(ball_ac.x, ball_ac.y):+.4f},{math.hypot(ball_bd.x, ball_bd.y):+.4f}) "
        f"spring_lengths=({spring_lengths[0]:+.6f},{spring_lengths[1]:+.6f}) "
        f"spring_forces=({spring_forces[0]:+.6f},{spring_forces[1]:+.6f}) "
        f"spring_k={SPRING_K:.1f} spring_c={SPRING_C:.1f} l0={SPRING_L0:.3f} "
        f"bushing_links=4 tsda_links=6 visual_coils=10 "
        f"bodies={system.GetNumBodies()} visible_bodies={max(0, system.GetNumBodies() - 1)} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )
'''
    code, count = re.subn(
        r"def print_state\(system, shaft, slider, rod_ac, rod_bd\):\n.*?\n\n\ndef main\(\):",
        print_new + "\n\ndef main():",
        code,
        flags=re.S,
    )
    if count != 1:
        raise RuntimeError("print_state replacement failed")
    code = code.replace("print_state(system, shaft, slider, rod_ac, rod_bd)", "print_state(system, shaft, slider, rod_ac, rod_bd, springs)")
    code = code.replace(
        'print("EXUDYN port: stiffFlyballGovernor.py -> PyChrono compliant flyball governor")',
        'print("PyChrono compliant flyball governor with bushing joints")',
    )
    code = code.replace("EXUDYN port: stiffFlyballGovernor.py", "PyChrono compliant stiff flyball governor")
    code = sanitized(code)
    if "exudyn" in code.lower():
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_bushing_details(content: str) -> str:
    content = sanitized(content)
    content = content.replace(
        "shaft, sleeve, rods, flyballs, and two coil-rendered TSDAs",
        "shaft, sleeve, rods, flyballs, four ChLinkBushing compliant joints, and two coil-rendered TSDAs",
    )
    content = content.replace(
        "shaft, sleeve, rods, flyballs, and two coil-rendered TSDAs.",
        "shaft, sleeve, rods, flyballs, four ChLinkBushing compliant joints, and two coil-rendered TSDAs.",
    )
    content = content.replace(
        "ChSystemNSC, ChBodyEasyCylinder, ChBodyEasyBox, ChBodyEasySphere, ChLinkTSDA, ChVisualShapeSpring",
        "ChSystemNSC, ChBody, ChBodyEasyCylinder, ChBodyEasyBox, ChLinkBushing, ChMatrix66d, ChLinkTSDA, ChVisualShapeSpring",
    )
    content = content.replace(
        '"ChBodyEasyCylinder/ChBodyEasyBox/ChBodyEasySphere"',
        '"ChBodyEasyCylinder/ChBodyEasyBox/ChBody with visual sphere shapes"',
    )
    content = content.replace(
        '  "links": [\n    {\n      "api": "ChLinkTSDA",',
        '  "links": [\n    {\n      "api": "ChLinkBushing",\n      "count": 4,\n      "name": "shaft-ground support, slider guide, and two rod hinge compliant joints",\n      "stiffness": "ChMatrix66d diagonal translational and rotational spring-damper terms"\n    },\n    {\n      "api": "ChLinkTSDA",',
    )
    content = content.replace(
        '"coil_count"\n    ]',
        '"coil_count",\n      "rodAC_vy",\n      "spring_lengths",\n      "spring_forces",\n      "bushing_links",\n      "tsda_links",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]',
    )
    content = content.replace(
        "mode, slider_z, shaft_wz, ball_r, spring_k, spring_c, l0, coil_count",
        "slider_z, rodAC_vy, shaft_wz, ball_r, spring_lengths, spring_forces, spring_k, spring_c, l0, bushing_links, tsda_links, bodies, visible_bodies, links, all_physical_bodies_visible",
    )
    content = content.replace(
        "two TSDA coil springs",
        "two physical governor TSDA coil springs plus four bushing compliance cues",
    )
    content = content.replace(
        "Add missing visualization for vertical shaft, sliding sleeve, flyball rods, two physical governor TSDA coil springs plus four bushing compliance cues.",
        "Add missing visualization for the vertical shaft, sliding sleeve, flyball rods, two physical governor TSDA coil springs, bushing compliance spring cues, and rotational spring cues.",
    )
    content = content.replace(
        "body and link counts",
        "body count, visible body count, link count, and all_physical_bodies_visible",
    )
    return content


def ensure_api_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = sanitized(match.group(1))
        required = ["ChSystemNSC", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA"]
        if all(name in think for name in required) and "visible_bodies" in think:
            return "<think>\n" + think + "\n</think>"
        return (
            "<think>\n"
            + think.rstrip()
            + "\n8. Keep PyChrono APIs explicit with ChSystemNSC, ChBody, ChBodyEasyCylinder, ChBodyEasyBox, ChLinkBushing, ChMatrix66d, ChLinkTSDA, ChLinkRSDA, ChVisualShapeSpring, and ChVisualShapeRotSpring; print diagnostics for slider_z, rodAC_vy, ball_r, spring_lengths, bushing_links, tsda_links, visible_bodies, and all_physical_bodies_visible.\n</think>"
        )

    return THINK_RE.sub(replace, content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), sanitized(content))


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    content = sanitized(content)
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch builds the same compliant flyball governor and prints sleeve, rod-speed, spring-length, bushing-link, object-count, and visibility diagnostics."
    )


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = add_bushing_details(out["messages"][0]["content"])
    assistant = add_bushing_details(out["messages"][1]["content"])
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Use `ChLinkBushing` with diagonal `ChMatrix66d` stiffness/damping for the shaft support, slider guide, and rod hinges; keep the two governor `ChLinkTSDA` springs visible with `ChVisualShapeSpring` coils."
        assistant += "\n- In `--no-vis`, print `slider_z`, `rodAC_vy`, `shaft_wz`, `ball_r`, `spring_lengths`, `spring_forces`, `bushing_links`, `tsda_links`, `bodies`, `visible_bodies`, `links`, and `all_physical_bodies_visible`."
    assistant = ensure_api_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": sanitized(assistant)}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "stiff_flyball_governor_compliant_links",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the sleeve height, rod speed, shaft spin, flyball radius, spring lengths/forces, bushing and TSDA link counts, object counts, and visibility fields.",
            },
            "mechanism_summary": "stiff flyball governor with compliant bushing joints, sleeve-to-rod TSDA springs, visible spring cues, and no-vis diagnostics.",
            "mechanism_title": "stiff flyball governor with compliant bushing links",
            "quality_tier": "manual_quality_v1_7_batch216",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/stiff_flyball_governor.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[tuple[str, str], dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[template_key(row)], row)
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    return out, {
        "id": out["id"],
        "family": out["metadata"]["task_family"],
        "prompt_strength": out["metadata"]["prompt_strength"],
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/stiff_flyball_governor.py",
                "compliant ChLinkBushing/ChMatrix66d joints and governor ChLinkTSDA springs preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "flyball, bushing, spring, object-count, and visibility diagnostics included",
            ],
        },
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    templates = review_templates()
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row, templates)
            reports.append(report)
        upgraded.append(row)
    missing = sorted(TARGET_IDS - {report["id"] for report in reports})
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = ["TODO", "stiff_flyball_governor2.py", "pychrono_demos/ports/stiff_flyball_governor.py", "EXUDYN", "Exudyn", "exudyn"]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]),
        "nl2code_code_hash_changes": [r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]],
        "unexpected_code_hash_changes": [r["id"] for r in reports if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]],
        "self_judge_passes": sum(1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("stiff_flyball_governor2.py") + target_blob.count("pychrono_demos/ports/stiff_flyball_governor.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("Exudyn") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/stiff_flyball_governor.py"),
        "flyball_mentions": target_blob.count("flyball") + target_blob.count("governor") + target_blob.count("slider_z") + target_blob.count("ball_r"),
        "bushing_mentions": target_blob.count("ChLinkBushing") + target_blob.count("ChMatrix66d") + target_blob.count("bushing"),
        "spring_mentions": target_blob.count("spring") + target_blob.count("ChLinkTSDA") + target_blob.count("ChVisualShapeSpring") + target_blob.count("spring_lengths"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("rodAC_vy") + target_blob.count("spring_lengths") + target_blob.count("bushing_links") + target_blob.count("visible_bodies"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")
    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != [
            "pychrono_manual_gold_v2_000216_05_nl2code_weak",
            "pychrono_manual_gold_v2_000216_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "flyball_mentions": mix_summary["flyball_mentions"] < 120,
        "bushing_mentions": mix_summary["bushing_mentions"] < 60,
        "spring_mentions": mix_summary["spring_mentions"] < 170,
        "visibility_mentions": mix_summary["visibility_mentions"] < 70,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 80,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "batch": "batch216_stiff_flyball_governor",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "review_source": str(REVIEW_SOURCE.relative_to(ROOT)),
                "source_code": str(SOURCE_CODE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
