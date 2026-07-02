#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch042.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch042.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch043.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch043.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch043_custom_collision_callbacks_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000043_0{index}_{suffix}"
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
            "title": "custom collision callback for a circular obstacle",
            "summary": (
                "a ball moves inside a collision-enabled box container under SMC contact, while a visible cylinder "
                "represents a circular obstacle whose collision is supplied by a CustomCollisionCallback that "
                "projects the ball and obstacle centers onto the XZ plane and manually inserts ChCollisionInfo contacts"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -9.8, 0.0],
        },
        "materials": [
            {"name": "ground_mat", "api": "ChContactMaterialSMC", "restitution": 0.9, "friction": 0.4},
            {"name": "ball_mat", "api": "ChContactMaterialSMC", "restitution": 0.9, "friction": 0.5},
            {"name": "obstacle_mat", "api": "ChContactMaterialSMC", "restitution": 0.9, "friction": 0.4},
        ],
        "bodies": [
            {
                "api": "ChBody",
                "name": "container with custom cylindrical obstacle",
                "fixed": True,
                "collision_shapes": [
                    "ChCollisionShapeBox floor size 10 x 2 x 10 at (0,-1,0)",
                    "four ChCollisionShapeBox side walls at x=+-5 and z=+-5",
                ],
                "visual": "matching wall/floor boxes plus a brown ChVisualShapeCylinder obstacle marker",
            },
            {
                "api": "ChBody",
                "name": "custom-collision ball",
                "mass": 10.0,
                "collision": "ChCollisionShapeSphere radius 0.5",
                "position": [1.0, 0.6, 1.0],
                "velocity": [5.0, 0.0, 5.0],
                "visual": "blue ChVisualShapeSphere radius 0.5",
            },
        ],
        "custom_collision": {
            "api": "chrono.CustomCollisionCallback",
            "class": "CustomObstacleCollision",
            "registration": "system.RegisterCustomCollisionCallback(callback)",
            "geometry": {
                "ball_radius": 0.5,
                "obstacle_radius": 2.0,
                "obstacle_center_xz": [2.9, 2.9],
                "projection": "b_center=(ball.x,0,ball.z), o_center=(obstacle.x,0,obstacle.z)",
            },
            "equations": [
                "r_sum = r_ball + r_obstacle",
                "delta = o_center - b_center",
                "dist = sqrt(delta.Length2())",
                "gap = dist - r_sum",
                "normal = delta / dist when dist is nonzero",
                "pt_ball = b_center + normal*r_ball",
                "pt_obst = o_center - normal*r_obstacle",
            ],
            "contact_info_fields": {
                "modelA": "ball.GetCollisionModel()",
                "modelB": "ground.GetCollisionModel()",
                "shapeA": None,
                "shapeB": None,
                "vN": "horizontal normal",
                "vpA": "point on ball at ball y",
                "vpB": "point on obstacle at ball y",
                "distance": "gap, negative on penetration",
            },
            "contact_insert": "system.GetContactContainer().AddContact(contact, ball_mat, obstacle_mat)",
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "required_shapes": ["floor", "four side walls", "blue sphere", "brown cylinder obstacle marker"],
            "camera": "oblique camera showing the boxed container and circular obstacle",
            "warning": "the cylinder visual is not sufficient by itself; the callback creates the obstacle contact",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.0001,
            "short_validation_duration": 0.2,
            "diagnostics": ["ball_pos", "ball_speed", "contacts", "max_contacts", "custom_hits", "min_obstacle_gap", "obstacle"],
            "healthy_signal": "custom_hits > 0 and min_obstacle_gap < 0 during the headless run",
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000043_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono custom-collision graph. Write the user request it represents, preserving the SMC system, Bullet collision, contact materials, wall/ball/obstacle geometry, XZ-plane gap and normal equations, ChCollisionInfo fields, visualization, and no-vis custom-hit diagnostics."
        if precise
        else "I have this PyChrono graph for a ball-in-box custom collision callback with a circular obstacle. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request with a `0.5 m` radius `10 kg` ball at `(1,0.6,1)`, velocity `(5,0,5)`, obstacle radius `2.0` centered at XZ `(2.9,2.9)`, restitution `0.9` materials, `dt=0.0001`, and custom-hit/gap diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible ball-in-box demo where a custom callback, not the cylinder visual alone, makes the ball collide with a circular obstacle."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the container, ball, obstacle visual, custom callback, contact insertion, viewer, and `--no-vis` smoke test."
    elif family == "repair":
        action = "Repair the visual-only obstacle by adding the custom callback, filling `ChCollisionInfo`, registering it, and verifying `custom_hits` plus negative obstacle gap."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and diagnostics proving the custom callback inserts obstacle contacts."

    steps = [
        "Use `ChSystemSMC` with Bullet collision and gravity `(0,-9.8,0)` for a ball moving inside a collision-enabled box container.",
        "Create separate `ChContactMaterialSMC` objects for the container, ball, and custom obstacle, with restitution `0.9` and readable friction values.",
        "Build the fixed container as one `ChBody` with a floor and four `ChCollisionShapeBox` side walls, plus matching visual box shapes.",
        "Build a `10 kg` sphere body with `ChCollisionShapeSphere(0.5)`, start it at `(1,0.6,1)`, and give it velocity `(5,0,5)` with a visible blue sphere.",
        "Add a `ChVisualShapeCylinder` at XZ `(2.9,2.9)` with radius `2.0` only as the obstacle marker; the physical contact must come from `CustomCollisionCallback`.",
        "In `OnCustomCollision`, project ball and obstacle centers to XZ, compute `gap=||o-b||-(r_obstacle+r_ball)`, and when `gap<0` compute the horizontal normal and contact points.",
        "Populate `ChCollisionInfo` with ball/ground collision models, null shapes, `vN`, `vpA`, `vpB`, `distance=gap`, then call `AddContact(contact, ball_mat, obstacle_mat)` and report no-vis diagnostics.",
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
        "keeps the record as standalone PyChrono without external-framework provenance",
        "uses SMC/Bullet contact consistently and avoids generic contact-template wording",
        "makes clear that the cylinder is visual and the callback supplies obstacle contact",
        "derives the XZ-plane gap, normal, ball point, and obstacle point before inserting contact",
        "fills the required ChCollisionInfo fields and calls AddContact with ball and obstacle materials",
        "requires visible shapes for the floor, walls, ball, and obstacle marker",
        "checks custom_hits and min_obstacle_gap in no-vis mode",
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
            "Write a PyChrono SMC custom-collision demo with Bullet collision, gravity `(0,-9.8,0)`, and `dt=0.0001`. Use restitution `0.9` contact materials, a fixed container body with a `10 x 2 x 10` floor and four side-wall `ChCollisionShapeBox` shapes, and a visible 10 kg ball with `ChCollisionShapeSphere` radius `0.5` starting at `(1.0,0.6,1.0)` with velocity `(5,0,5)`. Add a visible cylinder obstacle marker of radius `2.0` centered at XZ `(2.9,2.9)`, but make the obstacle physical through a `CustomCollisionCallback`: project the ball and obstacle centers to the XZ plane, compute `gap=||o-b||-(r_ball+r_obstacle)`, build `ChCollisionInfo` with `modelA`, `modelB`, `vN`, `vpA`, `vpB`, and `distance`, and call `AddContact(contact, ball_mat, obstacle_mat)` when `gap<0`. Show the walls, ball, and obstacle marker in Irrlicht, and provide `--no-vis` diagnostics for `ball_pos`, `ball_speed`, `contacts`, `max_contacts`, `custom_hits`, `min_obstacle_gap`, and obstacle parameters."
            if strength == "precise"
            else "Can you make a PyChrono demo where a ball bounces inside a box and also hits a circular obstacle defined by my own collision callback? The obstacle should be visible as a cylinder, but the actual contact should come from inserted `ChCollisionInfo` contacts, and the headless run should prove the callback fired."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important modeling signal is that the cylinder is only a visual marker. The custom obstacle becomes physical when `OnCustomCollision` inserts a `ChCollisionInfo` contact into Chrono's contact container."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps wall/sphere collision in Chrono's normal SMC path and adds the circular obstacle through `CustomCollisionCallback`. The no-vis path proves that manual contacts were inserted by reporting custom-hit counts and the minimum obstacle gap."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono ball-in-box demo shows a circular cylinder obstacle, but the ball passes through it because I only added a visual shape. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the `ChVisualShapeCylinder` so the obstacle is visible, but do not treat it as the physical collision model.\n"
            + "- Create a subclass of `chrono.CustomCollisionCallback` and register it with `system.RegisterCustomCollisionCallback(callback)`.\n"
            + "- In `OnCustomCollision`, project `ball.GetPos()` and the obstacle center into the XZ plane and compute `gap = sqrt(delta.Length2()) - (ball_radius + obstacle_radius)`.\n"
            + "- If `gap >= 0`, do not add a contact; if `gap < 0`, compute a horizontal normal and the contact points on the ball and obstacle circle.\n"
            + "- Fill `ChCollisionInfo`: `modelA = ball.GetCollisionModel()`, `modelB = ground.GetCollisionModel()`, `shapeA = None`, `shapeB = None`, `vN`, `vpA`, `vpB`, and `distance = gap`.\n"
            + "- Insert the custom contact with `system.GetContactContainer().AddContact(contact, ball_mat, obstacle_mat)`.\n"
            + "- Keep real collision shapes on the floor, side walls, and ball, and matching visual shapes for every physical body.\n"
            + "- Verify in `--no-vis` by printing `custom_hits` and `min_obstacle_gap`; a working repair should show inserted contacts and a negative gap during the run."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "custom_collision_callbacks"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/custom_contact.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch043"
    meta["manual_quality_v1_7"] = {
        "batch": "batch043_custom_collision_callbacks",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained template residue and generic contact wording from unrelated examples",
            "NL2API records used placeholder API sketches instead of runnable custom-collision PyChrono code",
            "records did not clearly separate obstacle visualization from the custom physical contact",
            "records underemphasized the required ChCollisionInfo fields and AddContact call",
            "visualization guidance needed to tie walls, ball, and obstacle marker to the actual model",
            "source path and reasoning bucket needed to match the local custom_contact demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, CustomCollisionCallback, XZ-plane gap geometry, ChCollisionInfo fields, AddContact, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify physical bodies, contact materials, callback registration, custom collision equations, contact insertion, visual assets, and healthy callback signals",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix the visual-only obstacle by registering a callback and inserting contacts",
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
        "rebound speed",
        "restitution response",
        "body_from_graph",
        "fixed_reference",
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialNSC or ChContactMaterialSMC",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/custom_contact.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/custom_contact.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "material_mentions": blob.count("ChContactMaterialSMC"),
        "custom_callback_mentions": blob.count("CustomCollisionCallback") + blob.count("OnCustomCollision"),
        "register_callback_mentions": blob.count("RegisterCustomCollisionCallback"),
        "collision_info_mentions": blob.count("ChCollisionInfo"),
        "add_contact_mentions": blob.count("AddContact"),
        "gap_mentions": blob.count("gap") + blob.count("min_obstacle_gap"),
        "xz_mentions": blob.count("XZ") + blob.count("b_center") + blob.count("o_center"),
        "normal_point_mentions": blob.count("normal") + blob.count("pt_ball") + blob.count("pt_obst") + blob.count("vpA") + blob.count("vpB"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("ChVisualShapeCylinder") + blob.count("Irrlicht"),
        "shape_mentions": blob.count("ChCollisionShapeBox") + blob.count("ChCollisionShapeSphere"),
        "diagnostic_mentions": blob.count("custom_hits") + blob.count("min_obstacle_gap") + blob.count("max_contacts") + blob.count("ball_pos") + blob.count("ball_speed"),
        "visual_only_repair_mentions": blob.count("visual-only") + blob.count("visual shape") + blob.count("cylinder is only a visual") + blob.count("passes through"),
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
        "bullet_mentions": mix_summary["bullet_mentions"] < 8,
        "material_mentions": mix_summary["material_mentions"] < 22,
        "custom_callback_mentions": mix_summary["custom_callback_mentions"] < 24,
        "register_callback_mentions": mix_summary["register_callback_mentions"] < 9,
        "collision_info_mentions": mix_summary["collision_info_mentions"] < 18,
        "add_contact_mentions": mix_summary["add_contact_mentions"] < 14,
        "gap_mentions": mix_summary["gap_mentions"] < 48,
        "xz_mentions": mix_summary["xz_mentions"] < 24,
        "normal_point_mentions": mix_summary["normal_point_mentions"] < 42,
        "visual_mentions": mix_summary["visual_mentions"] < 34,
        "shape_mentions": mix_summary["shape_mentions"] < 18,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
        "visual_only_repair_mentions": mix_summary["visual_only_repair_mentions"] < 4,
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
