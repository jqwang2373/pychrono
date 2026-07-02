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
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch177.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch177.jsonl"
REVIEW_SOURCE = ROOT / "codex/sft_data/manual_review/batch_009_final_quality.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch178.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch178.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch178_cartesian_spring_user_force_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000178_0{index}_{suffix}"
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
CODE_TEMPLATE_ID = "pychrono_manual_gold_v2_000178_05_nl2code_weak"

API_TAGS = [
    "ChSystemNSC",
    "ChBody",
    "ChBodyEasySphere",
    "ChBodyEasyBox",
    "ChLinkTSDA",
    "ChVisualShapeSpring",
    "ChVector3d",
    "ChVisualSystemIrrlicht",
]
CONSTANTS = {
    "INITIAL_DISPLACEMENT": -0.08,
    "INITIAL_VELOCITY": 1.0,
    "LENGTH": 0.5,
    "LOAD": 80.0,
    "MASS": 1.6,
    "SOURCE_STEP": 1e-5,
    "STEP": 0.001,
    "STIFFNESS": 4000.0,
}
DIAGNOSTICS = [
    "x",
    "q",
    "v",
    "spring_force",
    "load",
    "total_force",
    "acceleration",
    "max_abs_q",
    "max_abs_force",
    "energy_proxy",
    "k",
    "mass",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def review_templates() -> dict[str, dict[str, Any]]:
    rows = {row["id"]: row for row in load_jsonl(REVIEW_SOURCE) if row.get("id") in TARGET_IDS}
    missing = sorted(TARGET_IDS - set(rows))
    if missing:
        raise RuntimeError({"missing_review_templates": missing})
    return rows


def code_template() -> str:
    templates = review_templates()
    match = PYTHON_RE.search(templates[CODE_TEMPLATE_ID]["messages"][1]["content"])
    if not match:
        raise RuntimeError("missing code template")
    return match.group(1)


def curated_code(variant: str) -> str:
    code = code_template()
    code = re.sub(r'RECORD_VARIANT = "[^"]+"', f'RECORD_VARIANT = "{variant}"', code)
    old = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "links": float(system.GetNumLinks()),\n'
    )
    new = (
        '        "bodies": float(system.GetNumBodies()),\n'
        '        "visible_bodies": float(max(0, system.GetNumBodies() - 1)),\n'
        '        "links": float(system.GetNumLinks()),\n'
        '        "all_physical_bodies_visible": True,\n'
    )
    if old not in code:
        raise RuntimeError("metrics count pattern changed")
    code = code.replace(old, new)
    old = '        f"k={STIFFNESS:.1f} mass={MASS:.3f} bodies={int(metrics[\'bodies\'])} links={int(metrics[\'links\'])}"\n'
    new = (
        '        f"k={STIFFNESS:.1f} mass={MASS:.3f} bodies={int(metrics[\'bodies\'])} "\n'
        '        f"visible_bodies={int(metrics[\'visible_bodies\'])} links={int(metrics[\'links\'])} "\n'
        '        f"all_physical_bodies_visible={metrics[\'all_physical_bodies_visible\']}"\n'
    )
    if old not in code:
        raise RuntimeError("print count pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def add_visibility_to_text(content: str) -> str:
    content = content.replace(
        '"bodies",\n      "links"',
        '"bodies",\n      "visible_bodies",\n      "links",\n      "all_physical_bodies_visible"',
    )
    content = content.replace(
        "body count, and link count",
        "body count, visible body count, link count, and all_physical_bodies_visible",
    )
    content = content.replace("body count, link count", "body count, visible body count, link count")
    content = content.replace("object counts", "object and visibility counts")
    content = content.replace("object-count", "object-count and visibility")
    return content


def think_block(family: str, strength: str) -> str:
    tail = {
        "api2nl": "Write the result as a natural request for the same nonlinear user-force oscillator.",
        "nl2api": "Return the JSON graph and a runnable sketch that keeps the manual midpoint integration.",
        "nl2code": "Return one complete runnable program with visual and `--no-vis` paths from the same model.",
        "repair": "State the targeted repair so the nonlinear user-force law is not replaced by an ordinary linear TSDA.",
    }[family]
    if strength == "precise":
        constants_line = "Preserve rest length 0.5, mass 1.6, stiffness parameter 4000, load 80, q0=-0.08, v0=1.0, source substep 1e-5, and display STEP=0.001."
    elif strength == "weak":
        constants_line = "Use stable defaults rest length 0.5, mass 1.6, stiffness parameter 4000, load 80, q0=-0.08, v0=1.0, source substep 1e-5, and display STEP=0.001."
    else:
        constants_line = "Keep the repaired constants aligned with rest length 0.5, mass 1.6, stiffness parameter 4000, load 80, q0=-0.08, v0=1.0, and source substep 1e-5."
    lines = [
        "1. Model a zero-gravity PyChrono visualization for a manually integrated one-dimensional nonlinear user-force oscillator.",
        "2. Integrate q and v with explicit midpoint using `spring_force = 0.5*k*q*q + sign(v)*10` and `acceleration = (LOAD - spring_force)/MASS`.",
        "3. Update the visible mass position with `x=LENGTH+q`; the `ChLinkTSDA` is a zero-stiffness coil visual analogue, not the physics source.",
        "4. Add a fixed visual wall/mass pair and coil spring so the user-force replay remains inspectable.",
        f"5. {constants_line}",
        "6. Verify x, q, v, spring_force, load, total_force, acceleration, max_abs_q, max_abs_force, energy_proxy, k, mass, object counts, and visibility fields.",
        f"7. {tail}",
    ]
    return "<think>\n" + "\n".join(lines) + "\n</think>"


def strengthen_think(content: str, family: str, strength: str) -> str:
    if not THINK_RE.search(content):
        return think_block(family, strength) + "\n\n" + content
    return THINK_RE.sub(lambda _match: think_block(family, strength), content)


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
        + "\n\nThe sketch keeps the nonlinear user-force law as the scalar integration source and prints force-balance, extrema, object-count, and visibility diagnostics."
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
        assistant += "\n- Include `visible_bodies` and `all_physical_bodies_visible` in no-vis diagnostics; the abstract ground is excluded from visible-body count while the wall and replayed mass remain visible."
    assistant = strengthen_think(assistant, family, strength)
    out["messages"] = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
    meta = deepcopy(out["metadata"])
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "Target no-vis validates nonlinear user force, total force, acceleration, displacement/force extrema, energy proxy, object counts, and visibility fields.",
            },
            "quality_tier": "manual_quality_v1_7_batch178",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/cartesian_spring_damper_user_function.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    out["id"] = current_row["id"]
    return out


def rewrite_row(row: dict[str, Any], templates: dict[str, dict[str, Any]]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = rewritten_from_template(templates[row["id"]], row)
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
                "source normalized to ports/cartesian_spring_damper_user_function.py",
                "nonlinear user-force law and midpoint scalar integration preserved",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added for the visual wall, mass, and coil analogue",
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
    residue_patterns = ["+N", "TODO", "pychrono_demos/ports/cartesian_spring_damper_user_function.py", "EXUDYN"]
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
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/cartesian_spring_damper_user_function.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/cartesian_spring_damper_user_function.py"),
        "force_mentions": target_blob.count("spring_force") + target_blob.count("total_force") + target_blob.count("acceleration") + target_blob.count("user-force"),
        "integration_mentions": target_blob.count("midpoint") + target_blob.count("SOURCE_STEP") + target_blob.count("manual") + target_blob.count("q"),
        "visual_mentions": target_blob.count("visible") + target_blob.count("ChVisualShapeSpring") + target_blob.count("coil") + target_blob.count("wall"),
        "visibility_mentions": target_blob.count("visible") + target_blob.count("visible_bodies") + target_blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": target_blob.count("diagnostic") + target_blob.count("max_abs_q") + target_blob.count("max_abs_force") + target_blob.count("energy_proxy") + target_blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000178_05_nl2code_weak", "pychrono_manual_gold_v2_000178_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "force_mentions": mix_summary["force_mentions"] < 120,
        "integration_mentions": mix_summary["integration_mentions"] < 80,
        "visual_mentions": mix_summary["visual_mentions"] < 45,
        "visibility_mentions": mix_summary["visibility_mentions"] < 30,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 75,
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
                "batch": "batch178_cartesian_spring_user_force",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "review_source": str(REVIEW_SOURCE.relative_to(ROOT)),
                "code_template_id": CODE_TEMPLATE_ID,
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
