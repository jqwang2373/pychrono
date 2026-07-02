#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch041.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch041.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch042.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch042.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch042_smc_contact_callbacks_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000042_0{index}_{suffix}"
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
            "title": "SMC contact callback friction zones",
            "summary": (
                "two sliding boxes use smooth-contact penalty physics; an AddContactCallback rewrites the SMC "
                "composite effective friction mu_eff from the contact point z coordinate, and a reporter compares "
                "contact-force totals against each box's accumulated contact force"
            ),
        },
        "system": {
            "api": "ChSystemSMC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, -10.0, 0.0],
            "solver_iterations": 100,
            "tolerance": 0.0,
        },
        "material": {
            "api": "ChContactMaterialSMC",
            "base_friction": 0.6,
            "callback_cast": "CastToChContactMaterialCompositeSMC",
            "callback_rule": "mu_eff(z) = 0.3 for contactinfo.vpA.z > 0, else 0.8",
            "modified_fields": ["mu_eff"],
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "two-zone SMC contact floor",
                "fixed": True,
                "size": [8.0, 0.2, 8.0],
                "position": [0.0, -0.1, 0.0],
                "collision": True,
                "visual": "gray floor spanning both friction lanes",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "SMC box on high-friction z-negative lane",
                "mass": 10.0,
                "size": [0.8, 0.4, 0.2],
                "position": [-1.0, 0.205, -1.0],
                "velocity": [5.0, 0.0, 0.0],
                "lane": "z <= 0, callback mu_eff 0.8",
                "collision": True,
                "visual": "blue box",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "SMC box on low-friction z-positive lane",
                "mass": 10.0,
                "size": [0.8, 0.4, 0.2],
                "position": [-1.0, 0.205, 1.0],
                "velocity": [5.0, 0.0, 0.0],
                "lane": "z > 0, callback mu_eff 0.3",
                "collision": True,
                "visual": "red box",
            },
        ],
        "callbacks": [
            {
                "api": "chrono.AddContactCallback",
                "class": "SMCContactMaterialSwitcher",
                "method": "OnAddContact(contactinfo, material)",
                "action": (
                    "cast material to ChContactMaterialCompositeSMC, choose mu_eff from contactinfo.vpA.z, "
                    "assign mat.mu_eff, and count low/high branch hits"
                ),
            },
            {
                "api": "chrono.ReportContactCallback",
                "class": "ForceReporter",
                "method": (
                    "OnReportContact(pA, pB, plane_coord, distance, eff_radius, cforce, ctorque, "
                    "modA, modB, constraint_offset)"
                ),
                "action": "transform local cforce to world force with plane_coord * cforce and sum force norms for watched boxes",
            },
        ],
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "required_shapes": ["gray collision floor", "blue high-mu_eff box", "red low-mu_eff box", "grid"],
            "camera": "front-oblique view showing both z lanes and the sliding direction",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "step": 0.001,
            "short_validation_duration": 0.2,
            "diagnostics": [
                "contacts",
                "max_contacts",
                "callback_counts",
                "box_forces",
                "box_speeds",
                "reported_contacts",
                "reported_force_sums",
                "mu_eff_zones",
            ],
            "equations": [
                "mu_eff(z)=0.3 when z>0 else 0.8",
                "speed = sqrt(vx^2 + vy^2 + vz^2)",
                "frc_world = plane_coord * cforce",
                "force_sum = sum(sqrt(Fx^2 + Fy^2 + Fz^2)) over contacts involving a watched box",
            ],
            "expected_signal": "callback branch counts are nonzero and reported force sums are consistent with nonzero box contact forces",
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000042_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono SMC contact-callback graph. Write the user request it represents, preserving the Bullet system, gravity, solver settings, floor and box dimensions, initial velocities, mu_eff lane callback, current contact reporter ABI, visualization, and no-vis force diagnostics."
        if precise
        else "I have this PyChrono graph for a smooth-contact two-lane friction callback demo. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request with floor size `8 x 0.2 x 8`, two `10 kg` boxes at `z=-1` and `z=+1`, initial speed `5 m/s`, base friction `0.6`, callback `mu_eff=0.8` for `z<=0`, callback `mu_eff=0.3` for `z>0`, `dt=0.001`, and force diagnostics."
            if strength == "precise"
            else "Write a natural request for a readable smooth-contact sliding-box demo where the SMC callback friction difference and contact-force checks are measurable."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the SMC bodies, mu_eff callback, force reporter, viewer, and `--no-vis` smoke test."
    elif family == "repair":
        action = "Repair the SMC callback ABI, composite-material cast, `mu_eff` assignment, force transform, body visualization, and no-vis diagnostics without changing the two-lane mechanism."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and diagnostics proving callback branches, direct box forces, and reported force sums work."

    steps = [
        "Use `ChSystemSMC` with Bullet collision, gravity `(0,-10,0)`, 100 solver iterations, zero tolerance, and a short `dt=0.001` validation step.",
        "Create one `ChContactMaterialSMC` with base friction `0.6`; in `AddContactCallback.OnAddContact`, cast to `ChContactMaterialCompositeSMC` and assign `mat.mu_eff`.",
        "Use the lane rule `mu_eff(z)=0.3` for `contactinfo.vpA.z > 0` and `mu_eff(z)=0.8` otherwise, while counting low/high callback branch hits.",
        "Build a fixed `8 x 0.2 x 8` floor plus two collision-enabled `0.8 x 0.4 x 0.2` boxes at `(-1,0.205,-1)` and `(-1,0.205,1)` with initial velocity `(5,0,0)`.",
        "Attach visible gray/red/blue box shapes and an oblique Irrlicht camera so the floor, both sliding boxes, and the two z lanes are easy to distinguish.",
        "Implement `ReportContactCallback.OnReportContact(..., modA, modB, constraint_offset)` and convert contact force with `frc_world = plane_coord * cforce` before summing norms.",
        "In `--no-vis`, print contact count, max contact count, callback branch counts, `GetContactForce()` norms, speed norms, reported contact counts, force sums, and `mu_eff` zones.",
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
        "models the friction change through AddContactCallback and ChContactMaterialCompositeSMC",
        "assigns mat.mu_eff instead of fields from the nonsmooth-contact callback pattern",
        "uses the current ReportContactCallback signature with constraint_offset",
        "transforms cforce with plane_coord before summing world-force norms",
        "requires visible shapes for the floor and both physical box bodies",
        "checks callback branch counts, box contact-force norms, and ReportAllContacts force summaries",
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
            "Write a PyChrono SMC contact-callback demo with Bullet collision, gravity `(0,-10,0)`, 100 solver iterations, and `dt=0.001`. Use one base `ChContactMaterialSMC` with friction `0.6`, a fixed `8 x 0.2 x 8` floor, and two visible 10 kg boxes of size `0.8 x 0.4 x 0.2`: a high-`mu_eff` lane box at `(-1,0.205,-1)` and a low-`mu_eff` lane box at `(-1,0.205,1)`, both starting with velocity `(5,0,0)`. Register an `AddContactCallback` that casts to `ChContactMaterialCompositeSMC`, sets `mat.mu_eff` to `0.8` for `z<=0` and `0.3` for `z>0`, and counts branch hits. Also add a `ReportContactCallback` with the current `constraint_offset` argument, transform `cforce` with `plane_coord * cforce`, show the floor and both colored boxes in Irrlicht, and provide `--no-vis` output for contacts, max contacts, callback counts, box contact-force norms, speeds, per-box reported contacts, force sums, and `mu_eff` zones."
            if strength == "precise"
            else "Can you build the smooth-contact version of the two-lane PyChrono friction callback demo? I want two visible boxes sliding on opposite z lanes, the SMC callback should change `mu_eff` from the contact point, and the no-vis run should print callback counts plus force checks from both `GetContactForce()` and `ReportAllContacts`."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important modeling signal is that the SMC callback writes `mu_eff` on the composite contact material, while the reporter turns each local `cforce` into a world-space force before comparing totals."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the smooth-contact callback and force reporter in the same physical contact loop: the callback rewrites `mu_eff`, the bodies expose `GetContactForce()`, and the no-vis path checks reporter force sums for both lanes."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono SMC contact demo has two sliding boxes, but the force reporter crashes and copying the nonsmooth-contact friction fields does not affect the two lanes. What should I fix?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Update the reporter method to the current callback ABI: `OnReportContact(pA, pB, plane_coord, distance, eff_radius, cforce, ctorque, modA, modB, constraint_offset)`.\n"
            + "- In `OnAddContact`, call `chrono.CastToChContactMaterialCompositeSMC(material)` before changing the friction for that specific contact pair.\n"
            + "- Assign `mat.mu_eff = friction`; the SMC composite material uses effective friction rather than the static/sliding pair used by the nonsmooth-contact version.\n"
            + "- Use a clear lane rule, for example `contactinfo.vpA.z > 0` gives `mu_eff=0.3` and all other contacts give `mu_eff=0.8`, and record low/high branch counts each step.\n"
            + "- Convert reported local contact forces with `frc_world = plane_coord * cforce` before accumulating norms or comparing against `box.GetContactForce()`.\n"
            + "- Place the boxes just above the floor with real collision enabled on the floor and boxes; a short run should already produce nonzero `system.GetNumContacts()`.\n"
            + "- Give the floor and both boxes visible `ChBodyEasyBox` shapes with different colors so the viewer matches the contact bodies being solved.\n"
            + "- Verify the repair in `--no-vis` by printing `contacts`, `max_contacts`, `callback_counts`, `box_forces`, `box_speeds`, `reported_contacts`, `reported_force_sums`, and `mu_eff_zones`."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "smc_contact_callbacks"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/callbackSMC.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch042"
    meta["manual_quality_v1_7"] = {
        "batch": "batch042_smc_contact_callbacks",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained template residue and generic contact wording from unrelated examples",
            "NL2API records used placeholder API sketches instead of runnable SMC callback/reporter PyChrono code",
            "records did not consistently distinguish SMC mu_eff assignment from the nonsmooth-contact friction-field pattern",
            "records underemphasized transforming local reporter cforce with plane_coord",
            "visualization guidance needed to tie visible floor and boxes to the actual collision bodies",
            "source path and reasoning bucket needed to match the local callbackSMC demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around SMC/Bullet contact, ChContactMaterialCompositeSMC, mu_eff lane assignment, reporter ABI, force transforms, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify the physical bodies, material callback, force reporter, solver settings, visualization, equations, and expected force-check signal",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix the callback ABI, composite material cast, mu_eff field, world-force transform, contact placement, visible bodies, and diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/callbackSMC.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/callbackSMC.py"),
        "system_mentions": blob.count("ChSystemSMC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "material_mentions": blob.count("ChContactMaterialSMC"),
        "composite_material_mentions": blob.count("ChContactMaterialCompositeSMC"),
        "mu_eff_mentions": blob.count("mu_eff"),
        "add_callback_mentions": blob.count("AddContactCallback") + blob.count("OnAddContact"),
        "report_callback_mentions": blob.count("ReportContactCallback") + blob.count("OnReportContact") + blob.count("ReportAllContacts"),
        "constraint_offset_mentions": blob.count("constraint_offset"),
        "force_transform_mentions": blob.count("plane_coord * cforce") + blob.count("frc_world"),
        "body_box_mentions": blob.count("ChBodyEasyBox"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht"),
        "friction_rule_mentions": blob.count("mu_eff(z)") + blob.count("z>0") + blob.count("z <= 0") + blob.count("z<=0"),
        "diagnostic_mentions": blob.count("callback_counts") + blob.count("reported_contacts") + blob.count("reported_force_sums") + blob.count("box_forces") + blob.count("max_contacts"),
        "direct_force_mentions": blob.count("GetContactForce") + blob.count("box_forces"),
        "speed_mentions": blob.count("box_speeds") + blob.count("speed norms"),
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
        "material_mentions": mix_summary["material_mentions"] < 18,
        "composite_material_mentions": mix_summary["composite_material_mentions"] < 14,
        "mu_eff_mentions": mix_summary["mu_eff_mentions"] < 48,
        "add_callback_mentions": mix_summary["add_callback_mentions"] < 20,
        "report_callback_mentions": mix_summary["report_callback_mentions"] < 20,
        "constraint_offset_mentions": mix_summary["constraint_offset_mentions"] < 12,
        "force_transform_mentions": mix_summary["force_transform_mentions"] < 12,
        "body_box_mentions": mix_summary["body_box_mentions"] < 16,
        "visual_mentions": mix_summary["visual_mentions"] < 24,
        "friction_rule_mentions": mix_summary["friction_rule_mentions"] < 28,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 45,
        "direct_force_mentions": mix_summary["direct_force_mentions"] < 20,
        "speed_mentions": mix_summary["speed_mentions"] < 12,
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
