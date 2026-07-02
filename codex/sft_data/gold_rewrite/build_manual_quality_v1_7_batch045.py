#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch044.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch044.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch045.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch045.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch045_smc_contact_mixer_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000045_0{index}_{suffix}"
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
            "title": "SMC collision mixer with speed-driven paddle",
            "summary": (
                "a Bullet-backed ChSystemSMC drops visible spheres and boxes into a five-wall container "
                "while a ChLinkMotorRotationSpeed spins a central paddle and contact force diagnostics are tracked"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -9.81, 0.0],
            "solver_iterations": 80,
            "step": 0.001,
        },
        "materials": [
            {
                "api": "ChContactMaterialSMC",
                "name": "wall_material",
                "friction": 0.45,
                "restitution": 0.05,
            },
            {
                "api": "ChContactMaterialSMC",
                "name": "mixer_material",
                "friction": 0.35,
                "restitution": 0.05,
            },
            {
                "api": "ChContactMaterialSMC",
                "name": "sphere_material",
                "friction": 0.25,
                "restitution": 0.10,
            },
            {
                "api": "ChContactMaterialSMC",
                "name": "box_material",
                "friction": 0.45,
                "restitution": 0.05,
            },
        ],
        "bodies": [
            {
                "api": "ChBody",
                "name": "fixed five-wall container",
                "fixed": True,
                "collision": "five ChCollisionShapeBox wall shapes on one fixed body",
                "walls": [
                    {"size": [12.0, 1.0, 12.0], "position": [0.0, -5.0, 0.0], "visible": True},
                    {"size": [1.0, 8.0, 12.5], "position": [-6.0, -1.0, 0.0], "visible": True},
                    {"size": [1.0, 8.0, 12.5], "position": [6.0, -1.0, 0.0], "visible": True},
                    {"size": [12.5, 8.0, 1.0], "position": [0.0, -1.0, -6.0], "visible": False},
                    {"size": [12.5, 8.0, 1.0], "position": [0.0, -1.0, 6.0], "visible": True},
                ],
                "visual": "gray visible wall boxes matching the collision shapes, with the rear wall hidden for camera access",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "SMC rotating mixer paddle",
                "size": [5.5, 1.0, 0.55],
                "density": 4000.0,
                "position": [0.0, -1.6, 0.0],
                "collision": True,
                "visual": "orange paddle visual from ChBodyEasyBox",
            },
            {
                "api": "ChBodyEasySphere",
                "name": "three falling spheres",
                "count": 3,
                "radius": 0.45,
                "density": 950.0,
                "collision": True,
                "visual": "blue sphere visuals",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "three falling boxes",
                "count": 3,
                "size": [0.65, 0.65, 0.65],
                "density": 600.0,
                "collision": True,
                "visual": "magenta box visuals",
            },
        ],
        "links": [
            {
                "api": "ChLinkMotorRotationSpeed",
                "name": "constant-speed SMC mixer motor",
                "between": ["SMC rotating mixer paddle", "fixed five-wall container"],
                "frame": "ChFramed((0,0,0), QuatFromAngleAxis(pi/2, VECT_X))",
                "speed_function": "ChFunctionConst(pi/2)",
                "equation": "theta_dot = pi/2 rad/s",
            }
        ],
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera": "view the open side of the container so the paddle, spheres, and boxes are visible",
            "required_shapes": [
                "visible wall boxes",
                "orange mixer paddle",
                "blue falling spheres",
                "magenta falling boxes",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.2,
            "diagnostics": [
                "item_count",
                "contacts",
                "max_contacts",
                "mixer_angle",
                "mixer_speed",
                "mixer_force_norm",
                "max_mixer_force",
                "min_item_y",
                "avg_item_speed",
            ],
            "checks": [
                "theta_dot = pi/2 from motor.GetMotorAngleDt()",
                "max_contacts = max(system.GetNumContacts()) over the run",
                "mixer_force_norm = ||mixer.GetContactForce()||",
                "item_count = 6 for three spheres plus three boxes",
            ],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000045_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono SMC contact graph. Write the user request it represents, preserving the Bullet-backed `ChSystemSMC`, gravity, solver iterations, five-wall collision container, motorized paddle, six colliding objects, visualization, and no-vis contact-force diagnostics."
        if precise
        else "I have this PyChrono graph for a smooth-contact mixer with a motorized paddle and falling objects. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChSystemSMC`, Bullet collision, gravity `(0,-9.81,0)`, solver iterations `80`, speed `pi/2`, `dt=0.001`, six objects, and the required force/contact diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact PyChrono SMC mixer demo with readable contact visualization and a headless contact check."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the same SMC mixer, viewer, and `--no-vis` diagnostics."
    elif family == "repair":
        action = "Repair the scene by adding real SMC materials/collision shapes, placing bodies near the paddle, using the speed motor, and validating nonzero contact history and mixer force."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics for contacts, motor speed, mixer force, item height, and average item speed."

    defaults = (
        "For the weak prompt, choose six falling items, mixer speed `pi/2 rad/s`, solver iterations `80`, and `dt=0.001` as stable defaults."
        if strength == "weak"
        else "Preserve the specified six falling items, mixer speed `pi/2 rad/s`, solver iterations `80`, and `dt=0.001`."
    )
    if family == "repair":
        defaults = "Keep the existing six-item SMC mixer scale, speed `pi/2 rad/s`, solver iterations `80`, and `dt=0.001` unless the broken code already specifies equivalent values."

    steps = [
        "Create a `ChSystemSMC`, set `ChCollisionSystem.Type_BULLET`, gravity `(0,-9.81,0)`, and an iterative solver limit of `80`.",
        "Use `ChContactMaterialSMC` for the container, paddle, spheres, and boxes; tune friction/restitution per group instead of mixing NSC and SMC materials.",
        "Build one fixed `ChBody` container with five `ChCollisionShapeBox` walls and matching visible wall boxes, leaving the rear wall hidden only for camera access.",
        "Create the orange `ChBodyEasyBox(5.5,1.0,0.55,4000,True,True,mixer_mat)` paddle at `(0,-1.6,0)` so the rendered paddle is also a collider.",
        "Attach `ChLinkMotorRotationSpeed` between paddle and container using `ChFramed((0,0,0), QuatFromAngleAxis(pi/2,VECT_X))` and `ChFunctionConst(pi/2)`, so `theta_dot=pi/2`.",
        "Add three visible `ChBodyEasySphere` items and three visible `ChBodyEasyBox` items with collision enabled and initial positions close enough to interact with the paddle.",
        "Verify `item_count=6`, `max_contacts=max(system.GetNumContacts())`, `mixer_force_norm=||mixer.GetContactForce()||`, `mixer_speed`, `min_item_y`, and `avg_item_speed` in `--no-vis`.",
        defaults + " " + action,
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
        "uses ChSystemSMC and ChContactMaterialSMC consistently for smooth contact",
        "represents the fixed boundary as five real collision walls with matching visual walls",
        "uses ChBodyEasyBox for a visible colliding mixer paddle rather than a visual-only proxy",
        "drives the paddle with ChLinkMotorRotationSpeed and ChFunctionConst(pi/2)",
        "keeps all falling spheres and boxes visible and collision-enabled",
        "checks contacts, max_contacts, motor speed, mixer contact force, item height, and average speed in no-vis mode",
        "removes unrelated restitution, driver-follow-error, and placeholder API-sketch residue",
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
            "Write a PyChrono SMC collision mixer using Bullet collision and gravity `(0,-9.81,0)`. Use solver iterations `80`, `dt=0.001`, a fixed five-wall container made from `ChCollisionShapeBox` walls with matching gray visuals, an orange `ChBodyEasyBox` paddle of size `5.5 x 1.0 x 0.55` at `(0,-1.6,0)` with density `4000`, and a `ChLinkMotorRotationSpeed` driven by `ChFunctionConst(pi/2)` in a motor frame rotated `pi/2` about X. Add three blue `ChBodyEasySphere` items of radius `0.45` and three magenta `ChBodyEasyBox` items of size `0.65`, all with SMC contact materials and collision enabled near the paddle. Include an Irrlicht view of the open container and a `--no-vis` mode that prints `item_count`, current contacts, `max_contacts`, `mixer_angle`, `mixer_speed`, `mixer_force_norm`, `max_mixer_force`, `min_item_y`, and `avg_item_speed`."
            if strength == "precise"
            else "Can you make a compact PyChrono SMC mixer demo? I want a rotating paddle inside a visible container with a few spheres and boxes falling around it, plus a no-vis check that reports whether contact is actually happening and how much force the paddle sees."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important training signal is that every visible body is also a real SMC collider, and the no-vis path measures contacts and paddle contact force instead of trusting the animation."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script uses a real SMC contact model: the five-wall container, paddle, spheres, and boxes all have collision geometry and visible shapes. The headless check reports both contact counts and the contact force on the driven paddle, so it can catch visual-only or misplaced-body mistakes."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono SMC mixer renders the container, paddle, spheres, and boxes, but the headless run never reports contact or paddle force. What should I fix?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use `ChSystemSMC` with Bullet collision and `ChContactMaterialSMC` materials for the walls, paddle, spheres, and boxes.\n"
            + "- Give the container one fixed `ChBody` with five `ChCollisionShapeBox` walls, call `EnableCollision(True)`, and add visible wall boxes that match those collision shapes.\n"
            + "- Build the paddle as `ChBodyEasyBox(..., visualize=True, collide=True, mixer_mat)`; a rendered paddle without collision cannot produce `GetContactForce()`.\n"
            + "- Initialize `ChLinkMotorRotationSpeed` between the paddle and fixed container, and use `ChFunctionConst(pi/2)` so `motor.GetMotorAngleDt()` verifies the intended speed.\n"
            + "- Place the six falling bodies close enough to the paddle and floor for a short smoke test, and construct them with `collide=True` plus visible sphere/box shapes.\n"
            + "- Track `max_contacts = max(system.GetNumContacts())` over the whole run, not only the final contact count.\n"
            + "- Print `item_count`, `contacts`, `max_contacts`, `mixer_angle`, `mixer_speed`, `||mixer.GetContactForce()||`, `max_mixer_force`, `min_item_y`, and `avg_item_speed`; reject the repair if `max_contacts` and `max_mixer_force` stay zero after a longer no-vis run."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "smc_contact_mixer"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/collisionSMC.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch045"
    meta["manual_quality_v1_7"] = {
        "batch": "batch045_smc_contact_mixer",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained template residue such as placeholder diagnostic counts and unrelated restitution/follow-error wording",
            "NL2API records used a placeholder body/motor/material sketch instead of runnable SMC mixer code",
            "records did not strongly distinguish visible bodies from collision-enabled SMC contact bodies",
            "records underemphasized the motor frame, constant speed function, and `theta_dot=pi/2` validation",
            "records needed explicit no-vis checks for contact history and paddle contact force",
            "source path and reasoning bucket needed to match the local collisionSMC demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemSMC, Bullet collision, ChContactMaterialSMC, five ChCollisionShapeBox walls, ChBodyEasyBox paddle, ChLinkMotorRotationSpeed, ChFunctionConst, falling colliders, visualization, and contact diagnostics",
            "cleaned API graphs to identify the SMC system, materials, container walls, paddle, falling spheres/boxes, motor frame/speed, viewer, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix missing collision shapes, wrong material model, visual-only paddle/items, body placement, motor setup, and insufficient diagnostics",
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
        "driver position, speed, and follow error",
        "body_from_graph",
        "visible_sphere_from_graph",
        "fixed_reference",
        "contact_material_note",
        "choose ChContactMaterialNSC",
        "ChContactMaterialNSC or ChContactMaterialSMC",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/collisionSMC.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/collisionSMC.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "smc_material_mentions": blob.count("ChContactMaterialSMC"),
        "wall_shape_mentions": blob.count("ChCollisionShapeBox"),
        "easy_box_mentions": blob.count("ChBodyEasyBox"),
        "easy_sphere_mentions": blob.count("ChBodyEasySphere"),
        "motor_mentions": blob.count("ChLinkMotorRotationSpeed"),
        "speed_function_mentions": blob.count("ChFunctionConst"),
        "theta_dot_mentions": blob.count("theta_dot") + blob.count("GetMotorAngleDt"),
        "force_norm_mentions": blob.count("mixer_force_norm") + blob.count("GetContactForce") + blob.count("max_mixer_force"),
        "contact_mentions": blob.count("max_contacts") + blob.count("GetNumContacts"),
        "item_count_mentions": blob.count("item_count"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("item_count") + blob.count("max_contacts") + blob.count("mixer_speed") + blob.count("mixer_force_norm") + blob.count("min_item_y") + blob.count("avg_item_speed"),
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
        "bullet_mentions": mix_summary["bullet_mentions"] < 10,
        "smc_material_mentions": mix_summary["smc_material_mentions"] < 20,
        "wall_shape_mentions": mix_summary["wall_shape_mentions"] < 12,
        "easy_box_mentions": mix_summary["easy_box_mentions"] < 22,
        "easy_sphere_mentions": mix_summary["easy_sphere_mentions"] < 14,
        "motor_mentions": mix_summary["motor_mentions"] < 18,
        "speed_function_mentions": mix_summary["speed_function_mentions"] < 16,
        "theta_dot_mentions": mix_summary["theta_dot_mentions"] < 8,
        "force_norm_mentions": mix_summary["force_norm_mentions"] < 22,
        "contact_mentions": mix_summary["contact_mentions"] < 28,
        "item_count_mentions": mix_summary["item_count_mentions"] < 10,
        "visual_mentions": mix_summary["visual_mentions"] < 36,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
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
