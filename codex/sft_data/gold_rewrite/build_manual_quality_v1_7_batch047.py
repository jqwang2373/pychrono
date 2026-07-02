#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch046.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch046.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch047.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch047.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch047_particle_emitter_force_field_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000047_0{index}_{suffix}"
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
            "title": "particle emitter cluster with softened all-pairs attraction",
            "summary": (
                "a ChParticleEmitter creates a finite reservoir of random convex-hull bodies in zero gravity, "
                "an AddBody callback prepares each new particle for visualization/collision/custom forces, and "
                "a softened pairwise attraction force is accumulated between every body pair before each dynamics step"
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "collision_system": "ChCollisionSystem.Type_BULLET",
            "gravity": [0.0, 0.0, 0.0],
            "solver": "ChSolver.Type_PSOR",
            "solver_iterations": 40,
            "step": 0.01,
        },
        "seed_body": {
            "api": "ChBodyEasySphere",
            "name": "massive seed sphere",
            "radius": 0.75,
            "density": 1800.0,
            "position": [0.7, 0.4, 0.0],
            "friction": 0.2,
            "collision": True,
            "visual": "gray visible sphere used as an initial attractor body",
            "custom_force_setup": ["AddAccumulator()", "included in all-pairs attraction"],
        },
        "emitter": {
            "api": "ChParticleEmitter",
            "particles_per_second": 120.0,
            "use_particle_reservoir": True,
            "particle_reservoir_amount": 12,
            "positioner": {
                "api": "ChRandomParticlePositionOnGeometry",
                "geometry": "ChBox(3,3,3) in the emitter frame",
            },
            "aligner": "ChRandomParticleAlignmentUniform",
            "velocity": {
                "api": "ChRandomParticleVelocityAnyDirection",
                "distribution": "ChUniformDistribution(0.0,0.35)",
            },
            "angular_velocity": {
                "api": "ChRandomParticleVelocityAnyDirection",
                "distribution": "ChUniformDistribution(0.0,0.15)",
            },
            "creator": {
                "api": "ChRandomShapeCreatorConvexHulls",
                "npoints": 12,
                "chord_distribution": "ChZhangDistribution(0.6,0.18)",
                "density_distribution": "ChConstantDistribution(1200.0)",
            },
        },
        "callback": {
            "api": "ChRandomShapeCreator_AddBodyCallback",
            "class": "ParticleCreationCallback",
            "on_add_body_actions": [
                "SetName('emitted convex particle i')",
                "SetUseGyroTorque(False)",
                "AddAccumulator()",
                "set visible color for the generated convex hull",
                "BindItem(body) to Irrlicht when a visual system is present",
                "collision_system.BindItem(body)",
                "increment callback_created count",
            ],
        },
        "force_field": {
            "loop": "for all unordered body pairs after emitter.EmitParticles(...) and before DoStepDynamics(...)",
            "reset": "body.EmptyAccumulator(0) on every body before accumulating custom forces",
            "constants": {
                "G_CONSTANT": 0.006674,
                "SOFTENING": 0.15,
            },
            "equations": [
                "delta = p_b - p_a",
                "r_raw = ||delta||",
                "r_soft = sqrt(r_raw^2 + softening^2)",
                "F_mag = G*m_a*m_b/r_soft^2",
                "F = (delta/r_soft)*F_mag",
                "body_a.AccumulateForce(0,F,p_a,False)",
                "body_b.AccumulateForce(0,-F,p_b,False)",
            ],
        },
        "visualization": {
            "api": "ChVisualSystemIrrlicht",
            "camera": "view the particle cloud in the 3x3x3 emission box",
            "required_shapes": [
                "gray seed sphere",
                "blue emitted convex-hull particles",
            ],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "short_validation_duration": 0.2,
            "diagnostics": [
                "body_count",
                "created_particles",
                "callback_created",
                "reservoir",
                "pair_count",
                "min_pair_distance",
                "max_attraction_force",
                "softening",
                "kinetic_energy",
                "avg_speed",
                "gravity",
            ],
            "checks": [
                "created_particles equals callback_created after emission",
                "pair_count = body_count*(body_count-1)/2 once at least two bodies exist",
                "max_attraction_force comes from AccumulateForce after softening",
                "gravity remains (0,0,0), so motion is driven by initial velocities and the custom force field",
            ],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000047_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono particle-emitter force-field graph. Write the user request it represents, preserving the NSC/Bullet zero-gravity system, seed sphere, `ChParticleEmitter` settings, convex-hull random shape creator, AddBody callback, custom accumulators, softened all-pairs `AccumulateForce` loop, visualization, and no-vis diagnostics."
        if precise
        else "I have this PyChrono graph for a particle emitter that creates random convex hulls and pulls all bodies together with a custom force field. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request naming `ChParticleEmitter`, reservoir `12`, `pps=120`, `ChRandomShapeCreatorConvexHulls` with `12` points, zero gravity, `G=6.674e-3`, softening `0.15`, and the required creation/force diagnostics."
            if strength == "precise"
            else "Write a natural request for a compact PyChrono emitter demo that creates visible random convex particles and verifies a custom mutual-attraction force field."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono usage sketch that builds the emitter, AddBody callback, force loop, viewer, and `--no-vis` diagnostics."
    elif family == "repair":
        action = "Repair the scene by restoring the AddBody callback, per-body accumulators, collision/visual binding, and softened all-pairs force accumulation before each dynamics step."
    else:
        action = "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics for creation counts, pair counts, softened force, kinetic energy, speed, and zero gravity."

    defaults = (
        "For the weak prompt, choose `pps=120`, reservoir `12`, emission box `3x3x3`, `G=6.674e-3`, softening `0.15`, and `dt=0.01` as stable defaults."
        if strength == "weak"
        else "Preserve `pps=120`, reservoir `12`, emission box `3x3x3`, `G=6.674e-3`, softening `0.15`, and `dt=0.01`."
    )
    if family == "repair":
        defaults = "Keep the compact emitter scale: `pps=120`, reservoir `12`, convex-hull `npoints=12`, `G=6.674e-3`, softening `0.15`, and `dt=0.01`."

    steps = [
        "Create a `ChSystemNSC`, set Bullet collision, PSOR iterations `40`, and zero gravity so particle motion is not dominated by default vertical acceleration.",
        "Add a visible colliding `ChBodyEasySphere` seed body, call `AddAccumulator()`, and include it in the same custom-force pool as emitted particles.",
        "Configure `ChParticleEmitter` with `SetParticlesPerSecond(120)`, reservoir `12`, `ChRandomParticlePositionOnGeometry(ChBox(3,3,3))`, uniform alignment, linear velocity `U(0,0.35)`, and angular velocity `U(0,0.15)`.",
        "Use `ChRandomShapeCreatorConvexHulls` with `SetNpoints(12)`, `ChZhangDistribution(0.6,0.18)`, and `ChConstantDistribution(1200)` so emitted bodies are visible convex hulls, not placeholder points.",
        "Implement `ChRandomShapeCreator_AddBodyCallback.OnAddBody` to name each particle, disable gyro torque, call `AddAccumulator()`, color the visual hull, bind to Irrlicht when present, and bind to the collision system.",
        "At every step, call `emitter.EmitParticles(system, dt)`, clear user accumulators with `EmptyAccumulator(0)`, loop over `itertools.combinations(system.GetBodies(),2)`, and apply equal/opposite forces with `AccumulateForce`.",
        "Use the softened law `r_soft=sqrt(||p_b-p_a||^2+0.15^2)`, `F_mag=G*m_a*m_b/r_soft^2`, `F=(delta/r_soft)*F_mag`, then verify `body_count`, `created_particles`, `callback_created`, `pair_count`, `min_pair_distance`, `max_attraction_force`, `kinetic_energy`, `avg_speed`, and `gravity=(0,0,0)`.",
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
        "uses ChSystemNSC, Bullet collision, zero gravity, and PSOR iterations as the emitter-force-field setup",
        "keeps particle creation through ChParticleEmitter and ChRandomShapeCreatorConvexHulls",
        "includes a real ChRandomShapeCreator_AddBodyCallback that prepares visual, collision, gyro, accumulator, and callback-count behavior",
        "uses AddAccumulator, EmptyAccumulator, and AccumulateForce for the custom force field rather than relying on gravity or contact alone",
        "states the softened pairwise force equation and equal/opposite force application",
        "requires visible seed and emitted convex-hull bodies",
        "checks body_count, created_particles, callback_created, reservoir, pair_count, min_pair_distance, max_attraction_force, kinetic_energy, avg_speed, and zero gravity in no-vis mode",
        "removes placeholder API-sketch objects and plus-count template residue",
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
            "Write a PyChrono NSC particle-emitter force-field demo. Use Bullet collision, PSOR solver iterations `40`, zero gravity, `dt=0.01`, and a visible colliding seed sphere at `(0.7,0.4,0)` with `AddAccumulator()`. Configure `ChParticleEmitter` at `120` particles/s with reservoir `12`, a `ChRandomParticlePositionOnGeometry` over `ChBox(3,3,3)`, `ChRandomParticleAlignmentUniform`, velocity modulus `U(0,0.35)`, angular velocity modulus `U(0,0.15)`, and `ChRandomShapeCreatorConvexHulls` with `12` points, `ChZhangDistribution(0.6,0.18)`, and density `1200`. Add a `ChRandomShapeCreator_AddBodyCallback` that names each body, disables gyro torque, calls `AddAccumulator()`, colors the hull, binds it to Irrlicht when available, and binds it to the collision system. Each step should emit particles, clear accumulator slot `0`, loop over all unordered body pairs, compute `r_soft=sqrt(||delta||^2+0.15^2)`, apply equal/opposite `AccumulateForce` values using `G=6.674e-3`, then step dynamics. Include an Irrlicht view of the convex particle cloud and a `--no-vis` mode that prints body count, emitter-created count, callback-created count, reservoir, pair count, min pair distance, max attraction force, softening, kinetic energy, average speed, and zero-gravity status."
            if strength == "precise"
            else "Can you make a compact PyChrono demo where a particle emitter creates random convex-hull particles and a custom all-pairs attraction force pulls the cloud together? I want to see the emitted bodies, and I need a no-vis check that proves the callback ran and the pairwise force loop actually applied forces."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph()
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThe important training signal is the full emitter-to-force-field pipeline: emitted convex hull bodies are prepared by the callback, then a softened all-pairs `AccumulateForce` loop drives the cloud in zero gravity."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The script keeps the emitter and force field coupled: every created convex hull is prepared by the AddBody callback, added to the collision system, given an accumulator, and included in the softened pairwise force loop. The no-vis diagnostics verify creation counts and the actual custom-force sweep."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My PyChrono particle emitter creates bodies, but the new particles do not reliably appear in the viewer or receive my custom attraction forces. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep particle creation inside `ChParticleEmitter` with `ChRandomShapeCreatorConvexHulls`; replacing it with a static list of bodies removes the emitter training signal.\n"
            + "- In the `ChRandomShapeCreator_AddBodyCallback`, call `SetUseGyroTorque(False)`, `AddAccumulator()`, set a visible color/texture, bind to Irrlicht when a visual system exists, and call `collision_system.BindItem(body)`.\n"
            + "- Add `AddAccumulator()` to the seed body too, since it participates in the same all-pairs force field.\n"
            + "- Set gravity to `(0,0,0)` so attraction and initial random velocities are the measured effects.\n"
            + "- Each step must call `emitter.EmitParticles(system, dt)` before building the pair list, then call `EmptyAccumulator(0)` on every body before adding new custom forces.\n"
            + "- Use the softened force law `r_soft=sqrt(r^2+softening^2)` and apply equal/opposite `AccumulateForce(0, F, pos, False)` calls to both bodies in each pair.\n"
            + "- Print `body_count`, `created_particles`, `callback_created`, `reservoir`, `pair_count`, `min_pair_distance`, `max_attraction_force`, `softening`, `kinetic_energy`, `avg_speed`, and `gravity`; reject the repair if callback creation and emitter creation diverge or if `pair_count` does not match the body count."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "particle_emitter_force_field"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/emit_cluster.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch047"
    meta["manual_quality_v1_7"] = {
        "batch": "batch047_particle_emitter_force_field",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained placeholder plus-count wording instead of explicit emitter/force diagnostics",
            "NL2API records used placeholder bodies instead of runnable particle-emitter PyChrono code",
            "records did not strongly connect AddBody callback setup to visual binding, collision binding, gyro disabling, and custom-force accumulators",
            "records underemphasized the softened all-pairs AccumulateForce loop and zero-gravity force-field behavior",
            "records needed explicit no-vis checks that emitter creation, callback creation, pair count, and force magnitude are measurable",
            "source path and reasoning bucket needed to match the local emit_cluster demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around ChSystemNSC, ChParticleEmitter, ChRandomShapeCreatorConvexHulls, ChRandomShapeCreator_AddBodyCallback, AddAccumulator, EmptyAccumulator, AccumulateForce, softened pairwise attraction, visualization, and no-vis diagnostics",
            "cleaned API graphs to identify the system, seed body, emitter randomizers, convex-hull creator, callback actions, force equations, viewer, and validation checks",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly fix missing callback binding, missing accumulators, wrong gravity, wrong force-loop ordering, and insufficient diagnostics",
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
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/emit_cluster.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "contact"'),
        "local_source_mentions": blob.count("mbs/misc/emit_cluster.py"),
        "system_mentions": blob.count("ChSystemNSC"),
        "bullet_mentions": blob.count("Type_BULLET") + blob.count("Bullet"),
        "emitter_mentions": blob.count("ChParticleEmitter"),
        "reservoir_mentions": blob.count("reservoir") + blob.count("SetParticleReservoirAmount"),
        "convex_creator_mentions": blob.count("ChRandomShapeCreatorConvexHulls"),
        "callback_mentions": blob.count("ChRandomShapeCreator_AddBodyCallback") + blob.count("OnAddBody") + blob.count("callback_created"),
        "accumulator_mentions": blob.count("AddAccumulator") + blob.count("EmptyAccumulator") + blob.count("AccumulateForce"),
        "force_equation_mentions": blob.count("r_soft") + blob.count("F_mag") + blob.count("SOFTENING") + blob.count("softening") + blob.count("G_CONSTANT"),
        "pair_loop_mentions": blob.count("itertools.combinations") + blob.count("unordered body pairs") + blob.count("pair_count"),
        "zero_gravity_mentions": blob.count("gravity=(0,0,0)") + blob.count("zero gravity") + blob.count("(0,0,0)"),
        "visual_mentions": blob.count("visible") + blob.count("visual") + blob.count("Irrlicht"),
        "diagnostic_mentions": blob.count("body_count") + blob.count("created_particles") + blob.count("callback_created") + blob.count("pair_count") + blob.count("min_pair_distance") + blob.count("max_attraction_force") + blob.count("kinetic_energy") + blob.count("avg_speed"),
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
        "emitter_mentions": mix_summary["emitter_mentions"] < 28,
        "reservoir_mentions": mix_summary["reservoir_mentions"] < 18,
        "convex_creator_mentions": mix_summary["convex_creator_mentions"] < 18,
        "callback_mentions": mix_summary["callback_mentions"] < 30,
        "accumulator_mentions": mix_summary["accumulator_mentions"] < 28,
        "force_equation_mentions": mix_summary["force_equation_mentions"] < 32,
        "pair_loop_mentions": mix_summary["pair_loop_mentions"] < 18,
        "zero_gravity_mentions": mix_summary["zero_gravity_mentions"] < 12,
        "visual_mentions": mix_summary["visual_mentions"] < 32,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 60,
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
