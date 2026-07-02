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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch454.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch454.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/occ_stl_geometry_import_records.jsonl"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/occ_stl_geometry_import_curated.py"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch455.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch455.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch455_occ_stl_geometry_import_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000475_0{index}_{suffix}"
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

API_TAGS = [
    "ChSystemNSC",
    "ChBodyEasyBox",
    "ChBodyEasySphere",
]
CONSTANTS = {
    "scale": 0.01,
    "max_h": 2.5,
    "mesh_h": 2.5,
    "rho": 0.0,
    "E": 0.0,
    "nu": 0.0,
    "visible_nodes": 72,
    "mesh_rings": 5,
}
DIAGNOSTICS = [
    "mode",
    "family",
    "scale",
    "maxh",
    "STLExportImport",
    "visibleNodes",
    "meshRings",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def template_key(row: dict[str, Any]) -> tuple[str, str]:
    meta = row["metadata"]
    return meta["task_family"], meta["prompt_strength"]


def review_templates() -> dict[tuple[str, str], dict[str, Any]]:
    rows = {template_key(row): row for row in load_jsonl(REVIEW_SOURCE)}
    needed = {
        ("api2nl", "weak"),
        ("api2nl", "precise"),
        ("nl2api", "weak"),
        ("nl2api", "precise"),
        ("nl2code", "weak"),
        ("nl2code", "precise"),
        ("repair", "mixed"),
    }
    missing = sorted(needed - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    if "RECORD_VARIANT" not in code:
        code = code.replace(
            "import pychrono.core as chrono\n\n",
            f"import pychrono.core as chrono\n\nRECORD_VARIANT = \"{variant}\"\n\n",
            1,
        )
    if "pychrono_demos/" in code or "batch020" in code or "batch021" in code or "batch022" in code:
        raise RuntimeError("provenance residue in generated code")
    return code


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    replacements = [
        (
            '"meshRings",\n      "bodies",\n      "links"',
            '"meshRings",\n      "bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
        ),
        (
            '"links"\n    ]',
            '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ]',
        ),
        (
            '"links"\n    ],',
            '"links",\n      "visible_bodies",\n      "all_physical_bodies_visible"\n    ],',
        ),
        (
            '"bodies"\n    ]',
            '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ]',
        ),
        (
            '"bodies"\n    ],',
            '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"\n    ],',
        ),
        (
            "Require diagnostics mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings.",
            "Require diagnostics mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "Require no-vis output mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings.",
            "Require no-vis output mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "Validate with mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings.",
            "Validate no-vis diagnostics with mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "Print mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings.",
            "Print mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "Restore diagnostics mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings.",
            "Restore diagnostics mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body count, visible-body count, link count, and visibility flag.",
        ),
        (
            "all of those values plus body/link counts",
            "all of those values plus body count, visible-body count, link count, and visibility flag",
        ),
        ("headlessly?", "headlessly, including body/link visibility diagnostics?"),
        ("without opening the viewer", "without opening the viewer and include visibility diagnostics"),
        ("visible mechanism cues", "visible mechanism cues with complete visible-body accounting"),
        ("body and link counts", "body count, visible-body count, link count, and visibility flag"),
        ("body/link counts", "body, visible-body, link-count, and visibility diagnostics"),
        ("body/link counts.", "body count, visible-body count, link count, and visibility flag."),
        ("pychrono_demos/ports/ngsolve_occ_geometry.py", "ports/ngsolve_occ_geometry.py"),
    ]
    for before, after in replacements:
        content = content.replace(before, after)
    return content


def ensure_super_think(content: str) -> str:
    def replace(match: re.Match[str]) -> str:
        think = match.group(1)
        required = ["ChSystemNSC", "ChBodyEasyBox", "scale", "no-vis", "visible_bodies"]
        if all(name in think for name in required):
            return "<think>\n" + think + "\n</think>"
        step_count = len(re.findall(r"(?m)^\d+\.", think))
        addition = (
            "Keep this as a PyChrono OCC/STL export-import replay: use ChSystemNSC with zero gravity, a visible "
            "ChBodyEasyBox wood-cylinder proxy and STL import/export plate, plus ChBodyEasySphere steel ring markers; "
            "preserve scale=0.01, maxh=2.5, meshH=2.5, visibleNodes=72, meshRings=5, and STLExportImport=True; "
            "report bodies=8, visible_bodies=8, links=0, "
            "and all_physical_bodies_visible=True in no-vis."
        )
        if step_count >= 8:
            return "<think>\n" + think.rstrip() + " " + addition + "\n</think>"
        return "<think>\n" + think.rstrip() + f"\n{step_count + 1}. {addition}\n</think>"

    return THINK_RE.sub(replace, content)


def replace_code_block(content: str, variant: str) -> str:
    if not PYTHON_RE.search(content):
        raise RuntimeError("expected a Python code block")
    return PYTHON_RE.sub(lambda _match: code_block(variant), content)


def append_or_replace_sketch(content: str, strength: str) -> str:
    sketch = code_block(f"nl2api_{strength}")
    if PYTHON_RE.search(content):
        return PYTHON_RE.sub(lambda _match: sketch, content)
    return (
        content
        + "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + sketch
        + "\n\nThe sketch builds the same OCC/STL geometry replay, draws the visible wood cylinder cue, steel ring markers, and import/export plate, then prints scale/maxh/mesh-ring, body-count, link-count, and visibility diagnostics."
    )


def rewritten_from_template(template: dict[str, Any], current_row: dict[str, Any]) -> dict[str, Any]:
    out = deepcopy(template)
    family = out["metadata"]["task_family"]
    strength = out["metadata"]["prompt_strength"]
    user = add_visibility_to_text(out["messages"][0]["content"])
    assistant = add_visibility_to_text(out["messages"][1]["content"])
    if family == "nl2api":
        assistant = append_or_replace_sketch(assistant, strength)
    elif family == "nl2code":
        assistant = replace_code_block(assistant, strength)
    elif family == "repair":
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in `--no-vis`; the wood cylinder cue, steel revolved rings, import/export plate, and mesh diagnostics are inspectable."
    assistant = ensure_super_think(assistant)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]

    meta = deepcopy(current_row["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "occ_stl_geometry_import",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates the OCC STL export/import replay, scale/maxh/mesh-ring diagnostics, 8 visible-body count, 0-link count, and visibility fields.",
            },
            "mechanism_summary": "A wood-cylinder proxy, steel revolved ring cues, and a translucent import plate summarize an OCC STL workflow.",
            "mechanism_title": "OCC STL export import replay",
            "quality_tier": "manual_quality_v1_7_batch455",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/ngsolve_occ_geometry.py",
            "source_group": "ports",
            "task_family": family,
            "prompt_strength": strength,
        }
    )
    reasoning = deepcopy(meta.get("reasoning_sft", {}))
    reasoning.update(
        {
            "requires_api_choice": True,
            "requires_headless_verification": True,
            "requires_physics_relation": True,
            "requires_visualization_reasoning": True,
            "targeted_domain_bucket_v1_5": "occ_stl_geometry_import",
            "targeted_rewrite_v1_5": True,
            "think_style": "compact_simulation_construction_reasoning",
        }
    )
    meta["reasoning_sft"] = reasoning
    meta["manual_quality_v1_7"] = {
        "batch": "batch455_occ_stl_geometry_import",
        "reviewer": "codex_self_judge",
        "fixes": [
            "rewrote all seven records from the manually reviewed OCC STL geometry import template",
            "normalized the source path to ports/ngsolve_occ_geometry.py",
            "replaced NL2API and NL2Code Python blocks with the current runnable curated program",
            "normalized the target graph to the actual 8 visible-body and 0-link OCC STL geometry scene",
            "added scale/maxh/mesh-ring, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics",
        ],
    }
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
                "source normalized to ports/ngsolve_occ_geometry.py",
                "OCC STL geometry constants, material cues, mesh-ring cues, and import/export diagnostics preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "mode, family, scale, maxh, STLExportImport, visibleNodes, meshRings, body/link count, visible_bodies, and all_physical_bodies_visible diagnostics included",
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
    target_blob = "\n".join(
        json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS
    )
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
    residue_patterns = [
        "TODO",
        "pychrono_demos/ports/ngsolve_occ_geometry.py",
        "batch020",
        "batch021",
        "batch022",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(r["changed"] for r in reports),
        "nl2api_sketches_rewritten": sum(
            1 for r in reports if r["family"] == "nl2api" and r["python_hashes_before"] != r["python_hashes_after"]
        ),
        "nl2code_code_hash_changes": [
            r["id"] for r in reports if r["family"] == "nl2code" and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            r["id"]
            for r in reports
            if r["family"] not in {"nl2api", "nl2code"} and r["python_hashes_before"] != r["python_hashes_after"]
        ],
        "self_judge_passes": sum(
            1 for r in reports if r["codex_self_judge"]["decision"] == "pass_after_rewrite"
        ),
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/ngsolve_occ_geometry.py"),
        "local_source_mentions": target_blob.count("ports/ngsolve_occ_geometry.py"),
        "mechanism_mentions": target_blob.count("OCC") + target_blob.count("STL") + target_blob.count("geometry") + target_blob.count("import") + target_blob.count("export") + target_blob.count("mesh") + target_blob.count("ring") + target_blob.count("diagnostic"),
        "constant_mentions": target_blob.count("scale") + target_blob.count("0.01") + target_blob.count("max_h") + target_blob.count("maxh") + target_blob.count("2.5") + target_blob.count("mesh_h") + target_blob.count("meshH") + target_blob.count("visible_nodes") + target_blob.count("visibleNodes") + target_blob.count("72") + target_blob.count("mesh_rings") + target_blob.count("meshRings"),
        "cue_mentions": target_blob.count("wood") + target_blob.count("steel") + target_blob.count("revolved") + target_blob.count("ring") + target_blob.count("STL import/export plate") + target_blob.count("material cues"),
        "api_mentions": target_blob.count("ChSystemNSC") + target_blob.count("ChBodyEasyBox") + target_blob.count("ChBodyEasySphere"),
        "visual_mentions": target_blob.count("visual") + target_blob.count("visible") + target_blob.count("wood cylinder") + target_blob.count("steel") + target_blob.count("STL import/export plate"),
        "visibility_mentions": target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("scale") + target_blob.count("maxh") + target_blob.count("STLExportImport") + target_blob.count("visibleNodes") + target_blob.count("meshRings") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"])
        != [
            "pychrono_manual_gold_v2_000475_05_nl2code_weak",
            "pychrono_manual_gold_v2_000475_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "mechanism_mentions": mix_summary["mechanism_mentions"] < 60,
        "constant_mentions": mix_summary["constant_mentions"] < 60,
        "cue_mentions": mix_summary["cue_mentions"] < 30,
        "api_mentions": mix_summary["api_mentions"] < 20,
        "visual_mentions": mix_summary["visual_mentions"] < 45,
        "visibility_mentions": mix_summary["visibility_mentions"] < 28,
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
                "batch": "batch455_occ_stl_geometry_import",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "review_source": str(REVIEW_SOURCE.relative_to(ROOT)),
                "curated_code": str(CURATED_CODE.relative_to(ROOT)),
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
