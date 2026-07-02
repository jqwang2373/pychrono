#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch035.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch035.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch036.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch036.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch036_nsc_collision_mixer_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000036_0{index}_{suffix}"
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
            "title": "deterministic NSC collision mixer",
            "summary": (
                "a Bullet NSC container with fixed floor and walls holds deterministic falling spheres, "
                "boxes, and cylinders while a collision-enabled paddle rotates under a speed motor."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -9.81, 0.0],
            "solver": "ChSolver.Type_PSOR",
            "solver_iterations": 20,
        },
        "constants": {
            "STEP": 0.01,
            "MIXER_SPEED": "pi/4 rad/s",
            "ITEM_COUNT": 9,
            "SPHERES": 3,
            "BOXES": 3,
            "CYLINDERS": 3,
            "FLOOR_SIZE": [12.0, 1.0, 12.0],
            "MIXER_SIZE": [6.0, 1.2, 0.7],
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "fixed_container_floor",
                "fixed": True,
                "collision": True,
                "size": [12.0, 1.0, 12.0],
                "position": [0.0, -5.0, 0.0],
                "material": "ChContactMaterialNSC friction 0.5",
                "visual": "gray floor",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "container_walls",
                "fixed": True,
                "collision": True,
                "count": 4,
                "visual": "gray side walls",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "rotating_mixer_paddle",
                "fixed": False,
                "collision": True,
                "size": [6.0, 1.2, 0.7],
                "position": [0.0, -1.6, 0.0],
                "material": "ChContactMaterialNSC friction 0.4",
                "visual": "orange motorized paddle",
            },
            {
                "api": "ChBodyEasySphere",
                "name": "falling_sphere[i]",
                "count": 3,
                "collision": True,
                "radius": 0.65,
                "material": "ChContactMaterialNSC friction 0.2",
                "visual": "blue falling spheres",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "falling_box[i]",
                "count": 3,
                "collision": True,
                "material": "ChContactMaterialNSC friction 0.45",
                "visual": "purple falling boxes",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "falling_cylinder[i]",
                "count": 3,
                "collision": True,
                "axis": "ChAxis_Y",
                "material": "ChContactMaterialNSC friction 0.35",
                "visual": "orange falling cylinders",
            },
        ],
        "links": [
            {
                "api": "ChLinkMotorRotationSpeed",
                "name": "mixer_speed_motor",
                "between": ["rotating_mixer_paddle", "fixed_container_floor"],
                "frame": "ChFramed((0,0,0), QuatFromAngleAxis(pi/2,VECT_X))",
                "speed_function": "ChFunctionConst(pi/4)",
            }
        ],
        "visualization": {
            "required": "show colliding floor/walls, orange mixer paddle, and colored falling spheres/boxes/cylinders",
            "camera": "view the whole container and mixer from above/front",
            "label": "Bullet NSC container with rotating mixer",
        },
        "validation": {
            "diagnostics": [
                "item_count",
                "contact_count",
                "max_contacts",
                "mixer_angle",
                "mixer_speed",
                "mixer_contact_force",
                "min_item_y",
                "avg_item_speed",
                "solver_iterations",
            ],
            "equations": [
                "mixer_angle approximately MIXER_SPEED*t",
                "max_contacts=max(system.GetNumContacts()) over the run",
                "avg_item_speed=mean(item.GetPosDt().Length())",
            ],
        },
        "simulation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.01,
            "short_validation_duration": 0.2,
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000036_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a deterministic NSC collision mixer. Write the user request it represents, preserving Bullet collision, PSOR settings, gravity, collision-enabled bodies, the motorized paddle, deterministic falling items, and no-vis contact diagnostics."
        if precise
        else "I have this PyChrono graph for a compact NSC collision mixer with falling shapes and a rotating paddle. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving Bullet collision, gravity `(0,-9.81,0)`, PSOR 20 iterations, `MIXER_SPEED=pi/4`, 3 spheres, 3 boxes, 3 cylinders, `dt=0.01`, and contact diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible NSC collision mixer with a motorized paddle and headless contact/motion checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the container, mixer motor, falling items, Bullet/PSOR settings, visualization, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair weak examples by restoring gravity, Bullet collision, enabled collision shapes, the mixer speed motor, and contact/motion diagnostics."
    else:
        action = "Return complete runnable code while preserving the same NSC collision mixer in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC`, set gravity to `(0,-9.81,0)`, enable `ChCollisionSystem.Type_BULLET`, and use PSOR with 20 iterations.",
        "Build a fixed colliding floor and four fixed colliding walls with `ChBodyEasyBox` and `ChContactMaterialNSC`.",
        "Create the orange collision-enabled mixer paddle as `ChBodyEasyBox` and drive it with `ChLinkMotorRotationSpeed` plus `ChFunctionConst(pi/4)`.",
        "Add deterministic falling items: three `ChBodyEasySphere`, three `ChBodyEasyBox`, and three `ChBodyEasyCylinder` bodies, all with visualization and collision enabled.",
        "Keep body colors and camera framing readable so the container, paddle, and each falling shape family are distinguishable.",
        "Track contact physics through `system.GetNumContacts()` each step and keep `max_contacts` rather than relying only on a final contact count.",
        "In `--no-vis`, print `item_count`, `contact_count`, `max_contacts`, `mixer_angle`, `mixer_speed`, `mixer_contact_force`, `min_item_y`, `avg_item_speed`, and `solver_iterations`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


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
            "Write a deterministic PyChrono NSC collision mixer with `ChSystemNSC`, gravity `(0,-9.81,0)`, Bullet collision, `ChSolver.Type_PSOR` with 20 iterations, a fixed colliding floor and four walls, and a collision-enabled orange mixer paddle driven by `ChLinkMotorRotationSpeed` at `pi/4` rad/s. Add 3 visible spheres, 3 visible boxes, and 3 visible cylinders at deterministic positions, all with collision enabled and separate NSC contact materials. Support `--no-vis --duration --step` with `dt=0.01`, and print `item_count`, `contact_count`, `max_contacts`, `mixer_angle`, `mixer_speed`, `mixer_contact_force`, `min_item_y`, `avg_item_speed`, and `solver_iterations`."
            if strength == "precise"
            else "Can you make a compact PyChrono NSC collision mixer with a fixed box container, a motorized collision paddle, and a few falling spheres, boxes, and cylinders? I want the shapes to be visible and colliding, use `ChSolver.Type_PSOR`, and I need a no-vis report for contacts, mixer speed, item motion, and solver settings."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe critical modeling distinction is that every container part, falling item, and the mixer paddle must have collision enabled. The headless path should prove both contacts and motion, not only that visual bodies exist."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script uses NSC contact through Bullet and drives a real collision-enabled paddle with a speed motor. The no-vis output checks both contact creation and item motion through contact counts, mixer state, minimum item height, and average item speed."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono collision mixer shows the container, paddle, and falling shapes, but a headless run reports no contacts and the items barely move. What should I repair and verify?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Call `system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))` and `system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)`.\n"
            + "- Use `ChSystemNSC`, `ChContactMaterialNSC`, and collision-enabled `ChBodyEasyBox`/`ChBodyEasySphere`/`ChBodyEasyCylinder` constructors for the floor, walls, paddle, and falling items.\n"
            + "- Do not leave the falling items fixed, collision-disabled, or visual-only; no-vis contact diagnostics must come from real collision shapes.\n"
            + "- Drive the paddle with `ChLinkMotorRotationSpeed` and `ChFunctionConst(chrono.CH_PI/4.0)` instead of manually keyframing the visual body.\n"
            + "- Set the solver to `ChSolver.Type_PSOR` and `SetMaxIterations(20)` so the run matches the intended NSC example.\n"
            + "- Track `max_contacts` during the stepping loop and print `item_count`, `contact_count`, `max_contacts`, `mixer_angle`, `mixer_speed`, `mixer_contact_force`, `min_item_y`, `avg_item_speed`, and `solver_iterations`.\n"
            + "- Reject the repair if the viewer looks populated but `--no-vis` still cannot show falling motion or contact creation."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "nsc_collision_mixer"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/collisionNSC.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch036"
    meta["manual_quality_v1_7"] = {
        "batch": "batch036_nsc_collision_mixer",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count and generic contact/motor wording",
            "NL2API records used placeholder graph code instead of runnable NSC collision mixer setup",
            "records did not clearly require real collision-enabled bodies for the items and mixer",
            "repair guidance needed to reject visual-only or collision-disabled bodies and require headless contact/motion diagnostics",
            "source path and reasoning bucket needed to match the local NSC collision mixer demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChSystemNSC`, Bullet collision, PSOR solver, gravity, colliding container, motorized mixer paddle, deterministic items, and no-vis contact diagnostics",
            "cleaned NL2API graphs to identify floor, walls, mixer, falling spheres/boxes/cylinders, materials, motor, constants, visualization, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject visual-only bodies, fixed falling items, collision-disabled shapes, and manually keyframed mixer motion",
            "preserved the two NL2Code runnable Python code hashes",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 2 more",
                "plus 3 more",
                "plus 4 more",
                "driver position, speed, and follow error",
                "contact count, rebound speed, height",
                "body_from_graph",
                "fixed_reference",
                "visible_sphere_from_graph",
                "motor_driver_from_graph",
                "contact_material_note",
                "choose ChContactMaterialNSC",
            ]
        ),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/collisionNSC.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/collisionNSC.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "psor_mentions": blob.count("Type_PSOR") + blob.count("PSOR"),
        "gravity_mentions": blob.count("SetGravitationalAcceleration") + blob.count("gravity"),
        "material_mentions": blob.count("ChContactMaterialNSC"),
        "collision_enabled_mentions": blob.count("collision enabled") + blob.count("collision-enabled") + blob.count('"collision": true'),
        "body_shape_mentions": blob.count("ChBodyEasyBox") + blob.count("ChBodyEasySphere") + blob.count("ChBodyEasyCylinder"),
        "motor_mentions": blob.count("ChLinkMotorRotationSpeed") + blob.count("ChFunctionConst"),
        "diagnostic_mentions": sum(blob.count(name) for name in ["item_count", "contact_count", "max_contacts", "mixer_angle", "mixer_speed", "mixer_contact_force", "min_item_y", "avg_item_speed", "solver_iterations"]),
        "visual_only_rejection_mentions": blob.count("visual-only") + blob.count("viewer looks populated"),
        "collision_disabled_rejection_mentions": blob.count("collision-disabled") + blob.count("collision-disabled shapes") + blob.count("collision enabled"),
        "fixed_item_rejection_mentions": blob.count("falling items fixed") + blob.count("fixed falling items"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "system_mentions": mix_summary["system_mentions"] < 20,
        "bullet_mentions": mix_summary["bullet_mentions"] < 12,
        "psor_mentions": mix_summary["psor_mentions"] < 12,
        "gravity_mentions": mix_summary["gravity_mentions"] < 16,
        "material_mentions": mix_summary["material_mentions"] < 34,
        "collision_enabled_mentions": mix_summary["collision_enabled_mentions"] < 18,
        "body_shape_mentions": mix_summary["body_shape_mentions"] < 55,
        "motor_mentions": mix_summary["motor_mentions"] < 20,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
        "visual_only_rejection_mentions": mix_summary["visual_only_rejection_mentions"] < 3,
        "collision_disabled_rejection_mentions": mix_summary["collision_disabled_rejection_mentions"] < 4,
        "fixed_item_rejection_mentions": mix_summary["fixed_item_rejection_mentions"] < 2,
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
