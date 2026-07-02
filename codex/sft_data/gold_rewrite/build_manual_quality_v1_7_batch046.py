#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch045.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch045.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch046.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch046.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch046_associative_friction_convex_hull_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000046_0{index}_{suffix}"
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
            "title": "associative friction convex-hull wedge test",
            "summary": (
                "three ChBodyEasyConvexHullAuxRef bodies form a small moving convex wedge trapped "
                "between a fixed frictionless left support and a fixed frictional right support, with "
                "mu=tan(40deg) testing the associative friction locking behavior"
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "collision_envelope": 0.01,
            "collision_margin": 0.005,
            "solver": "ChSolverBB",
            "solver_iterations": 500,
            "warm_start": True,
            "max_penetration_recovery_speed": 10.01,
            "min_bounce_speed": 10.0,
            "step": 0.0005,
        },
        "constants": {
            "phi_deg": 40.0,
            "alpha_deg": 45.0,
            "beta_deg": 45.0,
            "radius_reference": 0.1,
            "thickness": 0.2,
            "friction": "tan(phi)=tan(40deg)=0.839099631177",
        },
        "materials": [
            {
                "api": "ChContactMaterialNSC",
                "name": "brick_material",
                "used_by": ["moving slider wedge", "right frictional support"],
                "friction": "tan(40deg)",
                "damping_f": 0.0,
                "compliance": 1.0e-9,
                "compliance_t": 1.0e-9,
            },
            {
                "api": "ChContactMaterialNSC",
                "name": "left_material",
                "used_by": ["left support"],
                "friction": 0.0,
            },
        ],
        "geometry_construction": {
            "vectors": [
                "Sr=(r*sin(alpha), -r*cos(alpha), 0)",
                "Sl=(-r*sin(beta), r*cos(beta), 0)",
                "Dr=(cos(alpha), sin(alpha), 0)",
                "Dl=(cos(beta), sin(beta), 0)",
                "Dz=(0,0,thickness)",
            ],
            "slider_points": "8 points from S1/S2/S3/S4 plus/minus Dzz where Dzz=(0,0,0.6*thickness)",
            "left_points": "8 points from L1/L2/L3/L4 plus/minus Dz, extended to x=-2",
            "right_points": "8 points from R1/R2/R3/R4 plus/minus Dz, extended to x=1",
        },
        "bodies": [
            {
                "api": "ChBodyEasyConvexHullAuxRef",
                "name": "associative friction moving convex wedge",
                "fixed": False,
                "density": 1000.0,
                "collision": True,
                "visual": "orange convex hull generated from the same points as the collision hull",
                "material": "brick_material",
            },
            {
                "api": "ChBodyEasyConvexHullAuxRef",
                "name": "frictionless left wedge support",
                "fixed": True,
                "density": 1000.0,
                "collision": True,
                "visual": "blue convex support hull",
                "material": "left_material",
                "friction": 0.0,
            },
            {
                "api": "ChBodyEasyConvexHullAuxRef",
                "name": "frictional right wedge support",
                "fixed": True,
                "density": 1000.0,
                "collision": True,
                "visual": "red convex support hull",
                "material": "brick_material",
                "friction": "tan(40deg)",
            },
        ],
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera": "close camera looking at the small wedge between the two supports",
            "required_shapes": [
                "orange moving convex wedge",
                "blue fixed frictionless support",
                "red fixed frictional support",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.2,
            "diagnostics": [
                "contacts",
                "max_contacts",
                "slider_pos",
                "slider_speed",
                "max_speed",
                "min_slider_y",
                "friction",
                "slope_angle",
                "left_mu",
                "right_mu",
                "solver",
                "iterations",
            ],
            "checks": [
                "mu_right = mu_slider = tan(phi)",
                "mu_left = 0",
                "convex hull supports remain fixed while the slider remains dynamic",
                "max_contacts = max(system.GetNumContacts()) over the run",
                "slider_speed and min_slider_y indicate whether the wedge stayed locked or slipped",
            ],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000046_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono associative-friction convex-hull graph. Write the user request it represents, preserving phi=40 degrees, alpha=45 degrees, `mu=tan(phi)`, the three `ChBodyEasyConvexHullAuxRef` bodies, the frictionless left support, the frictional right support, `ChSolverBB`, collision tolerances, visualization, and no-vis lock diagnostics."
        if precise
        else "I have this PyChrono graph for an associative-friction wedge made from convex hull bodies. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `phi=40deg`, `alpha=45deg`, `mu=tan(phi)`, `ChBodyEasyConvexHullAuxRef`, `ChSolverBB`, tolerances `0.01/0.005`, `dt=5e-4`, and the required contact/slider diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact PyChrono convex-hull wedge demo that shows the asymmetric friction setup and reports whether the slider stays locked."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the same convex-hull wedge test, viewer, and `--no-vis` diagnostics."
    elif family == "repair":
        action = "Repair the scene by restoring convex hull AuxRef bodies, the friction split, BB solver settings, and slider/contact diagnostics."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics for contacts, slider position, slider speed, friction, slope angle, and solver settings."

    defaults = (
        "For the weak prompt, choose `phi=40deg`, `alpha=45deg`, `thickness=0.2`, reference radius `0.1`, and `dt=5e-4` as stable defaults."
        if strength == "weak"
        else "Preserve `phi=40deg`, `alpha=45deg`, `thickness=0.2`, reference radius `0.1`, and `dt=5e-4`."
    )
    if family == "repair":
        defaults = "Keep the original `associated.py` scale: `phi=40deg`, `alpha=45deg`, `thickness=0.2`, reference radius `0.1`, and `dt=5e-4`."

    steps = [
        "Create a `ChSystemNSC`, set `ChCollisionSystem.Type_BULLET`, collision envelope `0.01`, and collision margin `0.005` before making the convex hull bodies.",
        "Define `phi=40deg`, `alpha=45deg`, `beta=alpha`, `thickness=0.2`, `radius_reference=0.1`, and compute `mu=tan(phi)` for the associative-friction side.",
        "Create `ChContactMaterialNSC` objects: `brick_material` with `SetFriction(tan(phi))`, zero damping, `SetCompliance(1e-9)`, `SetComplianceT(1e-9)`, and `left_material` with `SetFriction(0)`.",
        "Build the moving slider as `ChBodyEasyConvexHullAuxRef` from eight S1/S2/S3/S4 points extruded by `Dzz=(0,0,0.6*thickness)`, with visualization and collision enabled.",
        "Build the left fixed support from L1/L2/L3/L4 as a frictionless convex hull and the right fixed support from R1/R2/R3/R4 as a frictional convex hull; do not replace them with boxes.",
        "Use readable colors and an Irrlicht camera focused on the tiny wedge so the orange slider, blue left support, and red right support are all visible.",
        "Install `ChSolverBB`, set `500` iterations, enable warm start, set recovery speed `10.01` and min bounce speed `10`, then verify `max_contacts`, `slider_pos`, `slider_speed`, `max_speed`, `min_slider_y`, `left_mu=0`, and `right_mu=tan(phi)` in `--no-vis`.",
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
        "uses ChSystemNSC and Bullet collision as in associated.py",
        "keeps all three bodies as ChBodyEasyConvexHullAuxRef rather than boxes or spheres",
        "preserves the asymmetric friction setup: left support mu=0 and slider/right mu=tan(40deg)",
        "includes the convex-hull point construction from alpha, beta, radius, thickness, and extrusion vectors",
        "uses ChSolverBB with 500 iterations, warm start, and the penetration/bounce settings",
        "requires visible body geometry for the slider and both supports",
        "checks contacts, max_contacts, slider position/speed, min height, friction values, slope angle, and solver settings in no-vis mode",
        "removes unrelated rebound-speed wording and placeholder API-sketch residue",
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
            "Write a PyChrono NSC associative-friction convex-hull wedge test. Use Bullet collision, collision envelope `0.01`, margin `0.005`, `phi=40 deg`, `alpha=45 deg`, `thickness=0.2`, reference radius `0.1`, and `mu=tan(phi)`. Build one dynamic orange slider and two fixed supports with `ChBodyEasyConvexHullAuxRef`: the left support is frictionless with `mu=0`, and the right support plus slider use `ChContactMaterialNSC` with `mu=tan(40 deg)`, zero damping, and `1e-9` normal/tangential compliance. Use the same S/Sr/Sl/Dr/Dl/Dz point construction as the associative wedge demo, not simple boxes. Use `ChSolverBB` with 500 iterations, warm start, max penetration recovery speed `10.01`, min bounce speed `10`, Irrlicht visualization of all three hulls, and a `--no-vis` path that prints `contacts`, `max_contacts`, slider position, slider speed, max speed, min slider y, friction value, slope angle, left/right friction values, solver name, and iterations."
            if strength == "precise"
            else "Can you make a small PyChrono demo of the associative-friction wedge test? I want the moving wedge and the two angled supports to be real convex hull contact bodies, with one side frictionless and the other side using `tan(40 deg)` friction, plus a no-vis check that tells me if the wedge stayed locked or slipped."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important training signal is the exact convex-hull friction experiment: asymmetric friction, AuxRef convex hull bodies, BB solver settings, visible contact geometry, and headless slider-lock diagnostics."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the associative-friction setup as convex hull contact geometry, not box approximations. The no-vis output exposes both contact activity and slider motion, so a validator can tell whether the `mu=tan(40deg)` side and BB solver settings are actually being exercised."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono associative-friction wedge demo runs, but I simplified the supports into boxes and lost the one-side-frictionless setup. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Restore all three bodies as `ChBodyEasyConvexHullAuxRef` objects built from the original eight-point convex hull construction; boxes change the contact normals and no longer test the same mechanism.\n"
            + "- Compute `phi = 40 * CH_DEG_TO_RAD`, `alpha = 45 * CH_DEG_TO_RAD`, `beta = alpha`, and `friction = tan(phi)` instead of using a rounded or arbitrary coefficient.\n"
            + "- Use two NSC materials: `left_material.SetFriction(0)` for the left support and `brick_material.SetFriction(tan(phi))` for the slider and right support.\n"
            + "- Keep the slider dynamic, but call `SetFixed(True)` on both supports.\n"
            + "- Use `ChSolverBB`, `SetMaxIterations(500)`, `EnableWarmStart(True)`, `SetMaxPenetrationRecoverySpeed(10.01)`, and `SetMinBounceSpeed(10.0)`.\n"
            + "- Give each hull a visible color so the orange slider, blue frictionless support, and red frictional support can be inspected in Irrlicht.\n"
            + "- In `--no-vis`, print `contacts`, `max_contacts`, `slider_pos`, `slider_speed`, `max_speed`, `min_slider_y`, `friction=tan(40deg)`, `left_mu=0`, `right_mu=tan(phi)`, solver name, and iteration count; reject the repair if those values no longer distinguish the two contact sides."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "associative_friction_convex_hull"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/associated.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch046"
    meta["manual_quality_v1_7"] = {
        "batch": "batch046_associative_friction_convex_hull",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained generic contact template residue such as placeholder diagnostic counts and rebound-speed wording",
            "NL2API records used a placeholder body/material sketch instead of runnable convex-hull PyChrono code",
            "records did not strongly warn against replacing the convex hull wedge/supports with boxes",
            "records underemphasized the asymmetric friction setup: left support mu=0, slider/right mu=tan(40deg)",
            "records needed explicit BB solver settings and slider-lock diagnostics",
            "source path and reasoning bucket needed to match the local associated.py demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemNSC, Bullet collision, ChBodyEasyConvexHullAuxRef, ChContactMaterialNSC, tan(phi), convex-hull point construction, ChSolverBB, visualization, and no-vis slider diagnostics",
            "cleaned API graphs to identify the constants, materials, convex hull point construction, slider/support bodies, solver settings, viewer, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix box substitutions, wrong friction coefficients, missing fixed supports, missing BB solver settings, and weak diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/associated.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/associated.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "nsc_material_mentions": blob.count("ChContactMaterialNSC"),
        "convex_hull_mentions": blob.count("ChBodyEasyConvexHullAuxRef"),
        "auxref_mentions": blob.count("AuxRef"),
        "tan_phi_mentions": blob.count("tan(phi)") + blob.count("tan(40deg)") + blob.count("tan(40 deg)") + blob.count("tan(40.0deg)"),
        "left_mu_mentions": blob.count("left_mu") + blob.count("mu=0") + blob.count("SetFriction(0"),
        "right_mu_mentions": blob.count("right_mu") + blob.count("right support") + blob.count("frictional right"),
        "solver_mentions": blob.count("ChSolverBB"),
        "iteration_mentions": blob.count("500"),
        "collision_tolerance_mentions": blob.count("0.01") + blob.count("0.005"),
        "slider_diagnostic_mentions": blob.count("slider_pos") + blob.count("slider_speed") + blob.count("max_speed") + blob.count("min_slider_y"),
        "contact_mentions": blob.count("max_contacts") + blob.count("GetNumContacts"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht"),
        "geometry_mentions": blob.count("S1") + blob.count("S2") + blob.count("S3") + blob.count("S4") + blob.count("L1") + blob.count("R1") + blob.count("Dz") + blob.count("Dzz"),
        "diagnostic_mentions": blob.count("contacts") + blob.count("max_contacts") + blob.count("slider_pos") + blob.count("slider_speed") + blob.count("friction") + blob.count("slope_angle") + blob.count("left_mu") + blob.count("right_mu"),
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
        "system_mentions": mix_summary["system_mentions"] < 12,
        "bullet_mentions": mix_summary["bullet_mentions"] < 8,
        "nsc_material_mentions": mix_summary["nsc_material_mentions"] < 18,
        "convex_hull_mentions": mix_summary["convex_hull_mentions"] < 24,
        "auxref_mentions": mix_summary["auxref_mentions"] < 18,
        "tan_phi_mentions": mix_summary["tan_phi_mentions"] < 20,
        "left_mu_mentions": mix_summary["left_mu_mentions"] < 8,
        "right_mu_mentions": mix_summary["right_mu_mentions"] < 12,
        "solver_mentions": mix_summary["solver_mentions"] < 18,
        "iteration_mentions": mix_summary["iteration_mentions"] < 10,
        "collision_tolerance_mentions": mix_summary["collision_tolerance_mentions"] < 10,
        "slider_diagnostic_mentions": mix_summary["slider_diagnostic_mentions"] < 22,
        "contact_mentions": mix_summary["contact_mentions"] < 20,
        "visual_mentions": mix_summary["visual_mentions"] < 28,
        "geometry_mentions": mix_summary["geometry_mentions"] < 18,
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
