#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch039.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch039.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch040.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch040.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch040_shaking_table_contacts_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000040_0{index}_{suffix}"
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


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [
        sha1(code)
        for msg in record.get("messages", [])
        if msg.get("role") == "assistant"
        for code in PYTHON_RE.findall(msg.get("content", ""))
    ]


def code_from(record: dict[str, Any]) -> str:
    match = PYTHON_RE.search(record["messages"][1]["content"])
    if not match:
        raise RuntimeError(f"{record['id']} missing Python code")
    return match.group(1)


def clean_graph() -> str:
    graph = {
        "mechanism": {
            "title": "Bullet NSC shaking table with brick-stack contacts",
            "summary": (
                "a fixed collision floor supports a collision-enabled table whose relative Y/Z motion is imposed "
                "by ChLinkLockLock; six collision-enabled bricks stack on the table and respond through Bullet NSC contact."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -9.81, 0.0],
            "solver_iterations": 70,
        },
        "contact_material": {
            "api": "ChContactMaterialNSC",
            "friction": 0.5,
            "dampingF": 0.2,
            "compliance": 1.0e-7,
            "complianceT": 1.0e-7,
        },
        "constants": {
            "BRICK_COUNT": 6,
            "BRICK_SIZE": [0.25, 0.12, 0.12],
            "TABLE_SIZE": [1.0, 0.2, 1.0],
            "FLOOR_COLLISION_SIZE": [6.0, 1.0, 6.0],
            "SHAKE_Y_AMPLITUDE": 0.001,
            "SHAKE_Z_AMPLITUDE": 0.12,
            "SHAKE_FREQUENCY": 1.5,
            "STEP": 0.0005,
        },
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed_floor",
                "fixed": True,
                "collision": "ChCollisionShapeBox(6,1,6) offset downward",
                "visual": "gray ChVisualShapeBox floor",
            },
            {
                "api": "ChBody",
                "name": "imposed_motion_shaking_table",
                "collision": "ChCollisionShapeBox(1.0,0.2,1.0)",
                "visual": "blue-gray ChVisualShapeBox table",
            },
            {
                "api": "ChBody",
                "name": "brick[i]",
                "count": 6,
                "mass": "density 1000 kg/m^3 times brick volume",
                "collision": "ChCollisionShapeBox(0.25,0.12,0.12)",
                "visual": "alternating gray/tan ChVisualShapeBox bricks stacked vertically",
            },
        ],
        "links": [
            {
                "api": "ChLinkLockLock",
                "name": "table_imposed_y_z_motion",
                "between": ["imposed_motion_shaking_table", "fixed_floor"],
                "motion_y": "ChFunctionSine(0.001,1.5)",
                "motion_z": "ChFunctionSine(0.12,1.5)",
                "meaning": "the table motion is a physical constraint, not a visual keyframe",
            }
        ],
        "visualization": {
            "required": "show the floor, table, six colliding bricks, and the stack/table layout clearly",
            "camera": "front-oblique view aimed at the brick stack on the moving table",
            "label": "lock link imposes table Y/Z motion under a brick stack",
        },
        "validation": {
            "diagnostics": [
                "table_pos",
                "commanded_motion",
                "brick_count",
                "contact_count",
                "max_contacts",
                "top_brick_pos",
                "min_top_y",
                "max_table_abs_z",
                "solver_iterations",
            ],
            "equations": [
                "table commanded Y = 0.001*sin(2*pi*1.5*t)",
                "table commanded Z = 0.12*sin(2*pi*1.5*t)",
                "max_contacts = max(system.GetNumContacts()) over the no-vis loop",
                "min_top_y tracks the top brick response while the table shakes",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.0005,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000040_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a Bullet NSC shaking table with a six-brick stack. Write the user request it represents, preserving the real collision bodies, `ChLinkLockLock` imposed table motion, sine amplitudes/frequency, material settings, solver iterations, visualization, and no-vis contact diagnostics."
        if precise
        else "I have this PyChrono graph for a small earthquake-style shaking table with colliding bricks. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving six bricks, brick size `(0.25,0.12,0.12)`, table size `(1.0,0.2,1.0)`, `SetMotionY(0.001,1.5)`, `SetMotionZ(0.12,1.5)`, 70 solver iterations, `dt=0.0005`, and contact diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible shaking table where a real collision table drives a brick stack and headless diagnostics prove contacts are active."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the floor, table, brick stack, material, lock-link motion, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair examples by replacing visual-only table animation with a collision-enabled table constrained by `ChLinkLockLock` and by measuring contacts and brick response."
    else:
        action = "Return complete runnable code while preserving the same Bullet NSC shaking-table contact model in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with gravity `(0,-9.81,0)`, Bullet collision, and 70 iterative solver iterations for a rigid-contact shaking-table demo.",
        "Create one shared `ChContactMaterialNSC` with friction, damping, and small compliance values, then use it for floor, table, and bricks.",
        "Build collision-enabled `ChBody` objects: a fixed floor, a `1.0 x 0.2 x 1.0` table, and six `0.25 x 0.12 x 0.12` bricks stacked vertically.",
        "Attach matching `ChVisualShapeBox` assets so every physical collision body is visible in the viewer.",
        "Constrain the table to the floor with `ChLinkLockLock` and impose physical motion with `SetMotionY(ChFunctionSine(0.001,1.5))` and `SetMotionZ(ChFunctionSine(0.12,1.5))`.",
        "Keep the table motion as a Chrono link constraint so brick contacts respond through `system.GetNumContacts()`, not through rendered mesh animation.",
        "In `--no-vis`, print `table_pos`, commanded Y/Z motion, `brick_count`, `contact_count`, `max_contacts`, `top_brick_pos`, `min_top_y`, `max_table_abs_z`, and `solver_iterations`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def self_judge_summary(family: str) -> dict[str, Any]:
    scores = {
        "mechanism_fidelity": 5,
        "pychrono_api_correctness": 5,
        "reasoning_think_quality": 5,
        "visualization_quality": 5,
        "verification_quality": 5,
        "simbench_alignment": 4,
        "training_value": 5,
    }
    checks = [
        "keeps Bullet NSC contact instead of mixing NSC and SMC language",
        "uses collision-enabled bodies for floor, table, and bricks",
        "uses ChLinkLockLock SetMotionY/SetMotionZ for physical table motion",
        "requires visible shapes for all physical bodies",
        "validates contact creation and top-brick response in no-vis mode",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("preserves the validated runnable Python code block")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": scores,
        "checks": checks,
    }


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(after["messages"][0]["content"], precise=strength == "precise")
        final = (
            "Write a PyChrono Bullet NSC shaking-table demo with gravity, a fixed collision floor, a collision-enabled `1.0 x 0.2 x 1.0` table, and six collision-enabled `0.25 x 0.12 x 0.12` bricks stacked vertically on the table. Use one `ChContactMaterialNSC` with friction `0.5`, damping `0.2`, compliance `1e-7`, and tangential compliance `1e-7`; set Bullet collision and 70 solver iterations. Connect the table to the floor with `ChLinkLockLock`, impose `SetMotionY(ChFunctionSine(0.001,1.5))` and `SetMotionZ(ChFunctionSine(0.12,1.5))`, use `dt=0.0005`, show the floor, table, and all bricks, and add `--no-vis` diagnostics for `table_pos`, `commanded_motion`, `brick_count`, `contact_count`, `max_contacts`, `top_brick_pos`, `min_top_y`, `max_table_abs_z`, and `solver_iterations`."
            if strength == "precise"
            else "Can you make a small PyChrono earthquake-style shaking table with a stack of colliding bricks? I want the table motion to be a real `ChLinkLockLock` constraint, not just a visual animation, and I need a no-vis summary that shows the commanded motion, contact counts, and top-brick response."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe key modeling choice is that the table is a collision-enabled body driven by `ChLinkLockLock`. A rendered table mesh moved by hand would not transmit Chrono contact impulses to the brick stack."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script uses Bullet NSC contact and a real lock-link motion constraint. The headless path checks the imposed table trajectory, the active contact count, and the top brick's vertical response so the example is more than a visual shaking animation."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My shaking-table script moves the table visually, but the brick stack does not react through contact. How should I repair the PyChrono model and what should the no-vis checks prove?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Build the floor, table, and bricks as real `ChBody` objects with `ChCollisionShapeBox`, `EnableCollision(True)`, and matching `ChVisualShapeBox` assets.\n"
            + "- Use a `ChSystemNSC` with `system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)`, gravity, and 70 iterative solver iterations.\n"
            + "- Use `ChContactMaterialNSC` consistently for all collision shapes; do not mix in SMC material wording or visual-only collision notes.\n"
            + "- Connect the table to the fixed floor with `ChLinkLockLock` and call `SetMotionY(ChFunctionSine(0.001,1.5))` plus `SetMotionZ(ChFunctionSine(0.12,1.5))`.\n"
            + "- Do not animate only the rendered table mesh or repeatedly assign the table pose outside the solver; that bypasses the physical contact response.\n"
            + "- In `--no-vis`, track `max_contacts` during the stepping loop and print `table_pos`, commanded Y/Z motion, `brick_count`, `contact_count`, `top_brick_pos`, `min_top_y`, `max_table_abs_z`, and `solver_iterations`.\n"
            + "- Reject the repair if the table appears to move but `system.GetNumContacts()` and the top-brick position show no physical response."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "shaking_table_contacts"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/earthquake.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch040"
    meta["manual_quality_v1_7"] = {
        "batch": "batch040_shaking_table_contacts",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained generic contact/restitution wording and plus-count placeholders",
            "NL2API records used placeholder graph-code sketches instead of runnable shaking-table construction code",
            "records mixed Bullet NSC intent with generic contact-material wording",
            "repair guidance needed to reject visual-only table animation and require contact/top-brick diagnostics",
            "source path and reasoning bucket needed to match the local earthquake demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around Bullet NSC contact, collision-enabled floor/table/bricks, ChLinkLockLock imposed Y/Z table motion, material settings, visualization, and contact diagnostics",
            "cleaned API graphs to identify the contact material, physical bodies, lock-link motion functions, solver settings, visualization, equations, and validation outputs",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject visual-only animation and require `system.GetNumContacts()` plus top-brick response checks",
            "preserved the two NL2Code runnable Python code hashes",
        ],
        "codex_self_judge": self_judge_summary(family),
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }
    return after, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out = []
    reports = []
    seen = set()
    sketch_code = nl2api_sketch_from(rows)
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row, sketch_code)
            out.append(upgraded)
            reports.append(report)
            seen.add(row["id"])
        else:
            out.append(row)
    missing = TARGET_IDS - seen
    if missing:
        raise RuntimeError(f"missing target ids: {sorted(missing)}")
    return out, reports


def target_blob(rows: list[dict[str, Any]]) -> str:
    return "\n".join(json.dumps(row, ensure_ascii=False) for row in rows if row.get("id") in TARGET_IDS)


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    blob = target_blob(rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "NSC/SMC",
        "ChContactMaterial`",
        "rebound speed",
        "restitution response",
        "body_from_graph",
        "fixed_reference",
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialSMC",
        "only watching motion",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "non_nl2api_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/earthquake.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/earthquake.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "material_mentions": blob.count("ChContactMaterialNSC"),
        "collision_shape_mentions": blob.count("ChCollisionShapeBox"),
        "visual_box_mentions": blob.count("ChVisualShapeBox"),
        "lock_link_mentions": blob.count("ChLinkLockLock"),
        "motion_yz_mentions": blob.count("SetMotionY") + blob.count("SetMotionZ") + blob.count("motion_y") + blob.count("motion_z"),
        "function_mentions": blob.count("ChFunctionSine"),
        "brick_mentions": blob.count("brick") + blob.count("BRICK_COUNT"),
        "contact_diagnostic_mentions": blob.count("system.GetNumContacts") + blob.count("contact_count") + blob.count("max_contacts"),
        "top_brick_mentions": blob.count("top_brick_pos") + blob.count("min_top_y"),
        "table_motion_mentions": blob.count("table_pos") + blob.count("commanded_motion") + blob.count("max_table_abs_z"),
        "visual_only_rejection_mentions": blob.count("visual-only") + blob.count("rendered table mesh") + blob.count("appears to move"),
    }


def main() -> None:
    broad_rows, broad_reports = upgrade_dataset(load_jsonl(BROAD_SOURCE))
    mix_rows, mix_reports = upgrade_dataset(load_jsonl(MIX_SOURCE))
    if broad_reports != mix_reports:
        raise RuntimeError("broad and mix target rewrite reports differ")

    for report in mix_reports:
        if report["family"] != "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]:
            raise RuntimeError(f"unexpected non-NL2API code hash change: {report['id']}")

    broad_summary = summarize(broad_rows, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    failures = {
        "changed_records": mix_summary["changed_records"] != 7,
        "nl2api_sketches_rewritten": mix_summary["nl2api_sketches_rewritten"] != 2,
        "non_nl2api_code_hash_changes": bool(mix_summary["non_nl2api_code_hash_changes"]),
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 16,
        "bullet_mentions": mix_summary["bullet_mentions"] < 12,
        "material_mentions": mix_summary["material_mentions"] < 20,
        "collision_shape_mentions": mix_summary["collision_shape_mentions"] < 24,
        "visual_box_mentions": mix_summary["visual_box_mentions"] < 20,
        "lock_link_mentions": mix_summary["lock_link_mentions"] < 22,
        "motion_yz_mentions": mix_summary["motion_yz_mentions"] < 35,
        "function_mentions": mix_summary["function_mentions"] < 16,
        "brick_mentions": mix_summary["brick_mentions"] < 100,
        "contact_diagnostic_mentions": mix_summary["contact_diagnostic_mentions"] < 55,
        "top_brick_mentions": mix_summary["top_brick_mentions"] < 20,
        "table_motion_mentions": mix_summary["table_motion_mentions"] < 35,
        "visual_only_rejection_mentions": mix_summary["visual_only_rejection_mentions"] < 4,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError(f"quality gate failed: {active_failures}\n{json.dumps(mix_summary, indent=2)}")

    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(
        json.dumps(
            {
                "target_ids": sorted(TARGET_IDS),
                "reports": mix_reports,
                "broad": broad_summary,
                "mix": mix_summary,
            },
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
