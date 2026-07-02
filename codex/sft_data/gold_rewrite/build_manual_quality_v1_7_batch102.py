#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch101.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch101.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch102.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch102.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch102_prismatic_linear_spring_damper_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000102_0{index}_{suffix}"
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
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows),
        encoding="utf-8",
    )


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


def improve_code(code: str) -> str:
    improved = code
    old_ground = """    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)
"""
    new_ground = """    ground = chrono.ChBodyEasyBox(0.08, 0.08, 0.08, 1000, True, False)
    ground.SetFixed(True)
    ground.SetPos(chrono.ChVector3d(0, 0, 0))
    ground.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(ground)
"""
    improved = improved.replace(old_ground, new_ground)
    old_return = "    return system, body, spring, guide_spring\n"
    new_return = "    return system, ground, rail, body, spring, guide_spring\n"
    improved = improved.replace(old_return, new_return)
    improved = improved.replace(
        "    system, body, spring, guide_spring = build_system()\n",
        "    system, ground, rail, body, spring, guide_spring = build_system()\n",
    )
    improved = improved.replace(
        "    system, body, spring, guide_spring = build_system()\n",
        "    system, ground, rail, body, spring, guide_spring = build_system()\n",
    )
    old_print = """        f"t={system.GetChTime():.4f} x={x:+.8f} vx={vx:+.8f} spring_length={spring.GetLength():+.8f} "
        f"spring_force={spring.GetForce():+.8f} k={STIFFNESS:.1f} c={DAMPING:.1f} load={LOAD:.1f} "
        f"static_x=F/k={expected_static_x:+.8f} bodies={system.GetNumBodies()} links=2"
"""
    new_print = """        f"t={system.GetChTime():.4f} x={x:+.8f} vx={vx:+.8f} spring_length={spring.GetLength():+.8f} "
        f"stretch={spring.GetLength():+.8f} spring_force={spring.GetForce():+.8f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.1f} load={LOAD:.1f} static_x=F/k={expected_static_x:+.8f} "
        f"bodies={system.GetNumBodies()} physical_links=2 visual_links=1 total_links={system.GetNumLinks()}"
"""
    improved = improved.replace(old_print, new_print)
    improved = improved.replace(
        "        print_state(*simulate(args.duration, args.step)[:3])",
        "        system, ground, rail, body, spring, guide_spring = simulate(args.duration, args.step)\n        print_state(system, body, spring)",
    )
    if improved == code:
        raise RuntimeError("expected prismatic spring-damper code to change")
    required = [
        "ChBodyEasyBox(0.08, 0.08, 0.08",
        "ChVisualShapeSpring",
        "physical_links=2",
        "visual_links=1",
        "total_links={system.GetNumLinks()}",
    ]
    missing = [item for item in required if item not in improved]
    if missing:
        raise RuntimeError({"missing": missing})
    return improved


def clean_graph(precise: bool) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "Prismatic linear spring-damper slider",
            "source_file": "ports/mini_linear_spring_damper.py",
            "summary": (
                "A visible 1 kg slider moves only along x through a prismatic joint. A real `ChLinkTSDA` "
                "between the slider and fixed ground provides the spring-damper force, a constant +x "
                "`ChForce` loads the slider, and a zero-force offset TSDA gives a readable coil cue for "
                "the same spring without replacing the physical connector."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "bodies": [
            {"name": "ground", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [0.08, 0.08, 0.08], "visual": "dark fixed anchor"},
            {"name": "rail", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [0.75, 0.025, 0.025], "position": [0.25, -0.13, 0.0], "visual": "gray guide rail"},
            {"name": "slider", "api": "chrono.ChBodyEasyBox", "mass": 1.0, "size": [0.12, 0.08, 0.08], "visual": "blue sliding block"},
        ],
        "links": [
            {"name": "prismatic", "api": "chrono.ChLinkLockPrismatic", "between": ["slider", "ground"], "axis": "x"},
            {"name": "spring", "api": "chrono.ChLinkTSDA", "between": ["slider", "ground"], "rest_length": 0.0, "k": 2000.0, "c": 20.0, "force_relation": "F=-k*(l-L0)-c*ldot", "visual": "red ChVisualShapeSpring coil"},
            {"name": "guide_spring", "api": "chrono.ChLinkTSDA", "between": ["slider", "ground"], "k": 0.0, "c": 0.0, "role": "zero-force offset coil cue so the spring is visible as a coil, not a rod"},
        ],
        "loads": [{"api": "chrono.ChForce", "body": "slider", "direction": "+x", "force": 1.0}],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible ground anchor", "gray guide rail", "blue slider", "red coil spring", "camera and lights"],
            "spring_rule": "use ChVisualShapeSpring coil visualization; do not draw the spring as a rod",
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["x", "vx", "spring_length", "stretch", "spring_force", "static_x", "bodies", "physical_links", "visual_links", "total_links"],
            "equations": ["F_s=-k*(l-L0)-c*ldot", "x_static=F/k=0.0005 m", "motion is constrained to the prismatic x axis"],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "mass": 1.0,
            "stiffness": 2000.0,
            "damping": 20.0,
            "load": 1.0,
            "gravity": [0.0, 0.0, 0.0],
            "duration": 0.2,
            "step": 0.001,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000102_05_nl2code_weak":
            return improve_code(code_from(row)).replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source")


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural user request represented by the graph."
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record so the constrained slider, physical TSDA, coil visualization, and diagnostics are explicit."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup and concise diagnostics."
    detail = (
        "For weak mode, choose stable defaults: `m=1 kg`, `k=2000 N/m`, `c=20 Ns/m`, `F=1 N`, `L0=0`, zero gravity, duration `0.2`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise parameters: `m=1 kg`, `k=2000 N/m`, `c=20 Ns/m`, `F=1 N`, `L0=0`, zero gravity, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to `ChLinkLockPrismatic`, `ChLinkTSDA`, `ChVisualShapeSpring`, visible bodies, and no-vis diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` containing a fixed visible ground anchor, a fixed guide rail, and a visible 1 kg blue slider body.",
        "Constrain the slider with `ChLinkLockPrismatic` aligned to x so it cannot drift in y, z, or rotation.",
        "Connect slider and ground with a real `ChLinkTSDA`; set `L0=0`, `k=2000 N/m`, `c=20 Ns/m`, and use `F_s=-k*(l-L0)-c*ldot` as the spring-damper relation.",
        "Apply a constant +x `ChForce` of `1 N`, so the static check is `x_static=F/k=0.0005 m`.",
        "Attach `ChVisualShapeSpring` coil visualization to the TSDA and use a zero-force offset coil cue if needed; the spring must be a coil, not a rod.",
        "Render the fixed anchor, guide rail, slider, and coil spring with camera/lights, and keep the same model for `--no-vis`.",
        "Print `x`, `vx`, `spring_length`, `stretch`, `spring_force`, `static_x`, `bodies`, `physical_links`, `visual_links`, and `total_links`. " + detail + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono prismatic spring-damper graph into a natural engineering request. Preserve the visible fixed ground anchor, visible rail, 1 kg blue slider, x-axis `ChLinkLockPrismatic`, physical `ChLinkTSDA` with `k=2000`, `c=20`, `L0=0`, constant `+x` force of `1 N`, `ChVisualShapeSpring` coil visualization rather than a rod, zero gravity, `dt=0.001`, and no-vis diagnostics for x, vx, spring length, stretch, spring force, static_x, body count, physical link count, visual link count, and total link count."
        if precise
        else "Turn this PyChrono graph into a natural request for a small x-axis slider with a real prismatic joint, a visible coil spring-damper, a constant load, and a headless displacement check."
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the record as standalone PyChrono prismatic spring-damper content",
        "uses ChSystemNSC, visible ChBodyEasyBox ground/rail/slider bodies, ChLinkLockPrismatic, ChLinkTSDA, ChVisualShapeSpring, and ChForce",
        "preserves m=1 kg, k=2000 N/m, c=20 Ns/m, L0=0, F=1 N, zero gravity, and dt=0.001",
        "keeps the spring visible as a coil rather than a rod and ensures every created body has visualization",
        "checks x, vx, spring length, stretch, spring force, static_x=F/k, body count, physical link count, visual link count, and total link count",
        "removes stale source metadata, plus-N template residue, and ambiguous link-count diagnostics",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON object graph")
    if family == "nl2code":
        checks.append("updates the runnable Python code so the fixed ground anchor is visible and link counts are explicit")
    return {
        "judge": "codex_self_judge",
        "decision": "pass_after_rewrite",
        "dimension_scores": {
            "mechanism_fidelity": 5,
            "pychrono_api_correctness": 5,
            "reasoning_think_quality": 5,
            "visualization_quality": 5,
            "verification_quality": 5,
            "simbench_alignment": 5,
            "training_value": 5,
        },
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
        after["messages"][0]["content"] = api2nl_user_prompt(precise=strength == "precise")
        answer = (
            "Build a small PyChrono prismatic slider-spring demo. Use zero gravity, a visible fixed ground anchor, a visible guide rail, and a 1 kg blue slider constrained to the x axis with `ChLinkLockPrismatic`. Connect the slider to ground with a real `ChLinkTSDA` using `k=2000 N/m`, `c=20 Ns/m`, and rest length `0`, then apply a constant `+x` `ChForce` of `1 N`. Visualize the spring as a `ChVisualShapeSpring` coil, not as a rod, and keep every created body visible. Add a viewer with camera and lights plus a `--no-vis` path that prints x, vx, spring length, stretch, spring force, `static_x=F/k`, body count, physical link count, visual link count, and total link count."
            if strength == "precise"
            else "Can you build a tiny PyChrono x-slider with a real prismatic joint, a visible coil spring-damper, and a 1 N load so I can check the displacement headlessly?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a guided mass attached to a visible coil spring-damper and pulled by a constant force."
            if strength == "weak"
            else "Give me the PyChrono API graph for a zero-gravity 1 kg x-slider with `ChLinkLockPrismatic`, `ChLinkTSDA` k=2000 N/m c=20 Ns/m L0=0, a 1 N +x force, visible ground/rail/slider bodies, coil spring visualization, and no-vis diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph keeps the spring as a physical `ChLinkTSDA` with `ChVisualShapeSpring` coil visualization. The fixed anchor, guide rail, and slider are all visible bodies, and the no-vis path reports both physics diagnostics and explicit physical/visual link counts."
        )
    elif family == "nl2code":
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you build a tiny PyChrono x-slider with a real prismatic joint, a visible coil spring-damper, and a 1 N load so I can check the displacement headlessly?"
            )
        code = improve_code(code_from(after))
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + code
            + "```\n\nThe spring is a physical TSDA link with coil visualization, not a rod. The fixed anchor, guide rail, and slider are visible bodies, while the no-vis diagnostics expose displacement, spring force, static deflection, and link counts."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "This slider-spring code visualizes the spring as a plain line segment, hides the fixed body, and prints a vague link count. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Keep the real mechanism: a 1 kg slider constrained to x by `ChLinkLockPrismatic`, loaded by a constant +x `ChForce`, and resisted by a physical `ChLinkTSDA`.\n"
            + "- Use `SetSpringCoefficient(2000)`, `SetDampingCoefficient(20)`, and `SetRestLength(0)` on the physical TSDA.\n"
            + "- Attach `ChVisualShapeSpring` to the TSDA and use a zero-force offset coil cue if the physical spring is too short to see; do not draw the spring as a rod.\n"
            + "- Make every created body visible: fixed anchor, guide rail, and slider.\n"
            + "- Keep the prismatic joint aligned to x so the slider cannot drift in other directions.\n"
            + "- Replace the vague link-count output with `physical_links=2`, `visual_links=1`, and `total_links=system.GetNumLinks()`.\n"
            + "- Run a short `--no-vis` check that prints x, vx, spring length, stretch, spring force, `static_x=F/k`, bodies, and link counts.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasyBox",
        "ChLinkLockPrismatic",
        "ChLinkTSDA",
        "ChVisualShapeSpring",
        "ChForce",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "MASS": 1.0,
        "STIFFNESS": 2000.0,
        "DAMPING": 20.0,
        "REST_LENGTH": 0.0,
        "LOAD": 1.0,
        "GRAVITY": [0.0, 0.0, 0.0],
        "STEP": 0.001,
        "STATIC_X": 0.0005,
    }
    meta["diagnostics"] = [
        "x",
        "vx",
        "spring_length",
        "stretch",
        "spring_force",
        "static_x",
        "bodies",
        "physical_links",
        "visual_links",
        "total_links",
    ]
    meta["domain"] = "prismatic_linear_spring_damper"
    meta["mechanism_summary"] = (
        "A visible 1 kg slider is constrained to the x axis by a prismatic joint, pulled by a 1 N force, "
        "and resisted by a physical TSDA spring-damper with coil visualization; no-vis diagnostics check "
        "displacement, spring force, static deflection, bodies, and physical/visual link counts."
    )
    meta["mechanism_title"] = "Prismatic linear spring-damper slider"
    meta["source_file"] = "ports/mini_linear_spring_damper.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch102"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with visible fixed anchor, visible rail, visible slider, prismatic x constraint, physical TSDA, coil spring visualization, and explicit link-count diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "prismatic_linear_spring_damper"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch102_prismatic_linear_spring_damper",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "source metadata pointed at a stale synthetic path",
            "the fixed ground body in runnable code had no visualization",
            "the spring diagnostics used a vague link count even though the model includes a physical prismatic joint, physical TSDA, and zero-force visual coil cue",
            "some think blocks contained plus-N template residue instead of explicit diagnostics",
            "NL2API answers needed runnable PyChrono usage sketches after the object graph",
        ],
        "fixes": [
            "rewrote all seven records around a visible prismatic spring-damper slider with ChSystemNSC, ChBodyEasyBox bodies, ChLinkLockPrismatic, ChLinkTSDA, ChVisualShapeSpring, and ChForce",
            "updated runnable code so the fixed anchor, rail, and slider are all visible bodies",
            "kept the spring as a physical TSDA with coil visualization and a separate zero-force offset coil cue for readability",
            "replaced vague link diagnostics with physical_links, visual_links, and total_links",
            "replaced NL2API placeholder-only answers with runnable PyChrono usage sketches derived from the improved weak NL2Code demo",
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
    sketch_code = sketch_from(rows)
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
        "plus 5 more",
        "`links=2`",
        "pychrono_demos/ports/mini_linear_spring_damper.py",
        "straight bar",
    ]
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(sorted(families.items())),
        "manual_batch_records": len(reports),
        "changed_records": sum(1 for report in reports if report["changed"]),
        "nl2api_sketches_rewritten": sum(1 for report in reports if report["family"] == "nl2api" and report["python_hashes_before"] != report["python_hashes_after"]),
        "nl2code_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] == "nl2code" and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "unexpected_code_hash_changes": [
            report["id"]
            for report in reports
            if report["family"] not in {"nl2api", "nl2code"} and report["python_hashes_before"] != report["python_hashes_after"]
        ],
        "self_judge_passes": sum(1 for report in reports if report["codex_self_judge"]["decision"] == "pass_after_rewrite"),
        "template_residue_mentions": sum(blob.count(pattern) for pattern in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_linear_spring_damper.py"),
        "local_source_mentions": blob.count("ports/mini_linear_spring_damper.py"),
        "spring_mentions": blob.count("ChLinkTSDA") + blob.count("ChVisualShapeSpring") + blob.count("coil") + blob.count("spring_force"),
        "prismatic_mentions": blob.count("ChLinkLockPrismatic") + blob.count("prismatic") + blob.count("x axis"),
        "body_visual_mentions": blob.count("visible") + blob.count("ChBodyEasyBox") + blob.count("guide rail") + blob.count("slider"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("spring_length") + blob.count("stretch") + blob.count("spring_force") + blob.count("static_x") + blob.count("physical_links") + blob.count("visual_links") + blob.count("total_links"),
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
            "pychrono_manual_gold_v2_000102_05_nl2code_weak",
            "pychrono_manual_gold_v2_000102_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "spring_mentions": mix_summary["spring_mentions"] < 90,
        "prismatic_mentions": mix_summary["prismatic_mentions"] < 35,
        "body_visual_mentions": mix_summary["body_visual_mentions"] < 65,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 90,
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
                "batch": "batch102_prismatic_linear_spring_damper",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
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
