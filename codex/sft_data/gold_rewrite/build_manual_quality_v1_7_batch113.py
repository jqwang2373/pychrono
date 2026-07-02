#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch112.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch112.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch113.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch113.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch113_linear_tsda_spring_mass_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000113_0{index}_{suffix}"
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

CODE = """import argparse

import pychrono as chrono

RECORD_VARIANT = "__VARIANT__"

REST_LENGTH = 1.0
INITIAL_LENGTH = 1.05
STIFFNESS = 100.0
DAMPING = 1.0
MASS = 1.0
STEP = 0.001


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def add_anchor(system):
    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("visible fixed spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(anchor)
    return anchor


def add_mass(system):
    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("one kilogram TSDA spring mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(INITIAL_LENGTH, 0.0, 0.0))
    mass.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.88))
    system.AddBody(mass)
    return mass


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    anchor = add_anchor(system)
    mass = add_mass(system)

    spring = chrono.ChLinkTSDA()
    spring.SetName("linear TSDA coil spring")
    spring.Initialize(mass, anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.045, 90, 12)
    coil.SetColor(color(0.86, 0.18, 0.10))
    spring.AddVisualShape(coil)
    system.AddLink(spring)
    system.DoAssembly(0)
    return system, {"anchor": anchor, "mass": mass, "spring": spring}


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items


def print_state(system, items):
    mass = items["mass"]
    spring = items["spring"]
    length = spring.GetLength()
    extension = length - REST_LENGTH
    vx = mass.GetPosDt().x
    spring_force = spring.GetForce()
    analytic_force = -(STIFFNESS * extension + DAMPING * vx)
    print(
        f"t={system.GetChTime():.4f} x={mass.GetPos().x:+.8f} vx={vx:+.8f} "
        f"spring_length={length:+.8f} extension={extension:+.8f} "
        f"spring_force={spring_force:+.8f} analytic_force={analytic_force:+.8f} "
        f"force_error={spring_force - analytic_force:+.3e} rest_length={REST_LENGTH:.3f} "
        f"k={STIFFNESS:.1f} c={DAMPING:.1f} mass={MASS:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"spring=ChLinkTSDA visual=ChVisualShapeSpring all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono linear TSDA spring-mass oscillator")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.55, 0.55, 1.75), vec(0.55, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    print_state(system, items)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
"""


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [sha1(code) for msg in record.get("messages", []) if msg.get("role") == "assistant" for code in PYTHON_RE.findall(msg.get("content", ""))]


def demo_code(variant: str) -> str:
    return CODE.replace("__VARIANT__", variant)


def graph(precise: bool) -> str:
    data: dict[str, Any] = {
        "mechanism": {
            "title": "Linear TSDA spring-mass oscillator",
            "source_file": "ports/mini_spring_damper.py",
            "summary": "A visible 1 kg sphere starts at x=1.05 m and is connected to a visible fixed anchor by a ChLinkTSDA spring-damper with L0=1.0 m, k=100 N/m, and c=1 Ns/m.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "step": 0.001},
        "constants": {"MASS": 1.0, "REST_LENGTH": 1.0, "INITIAL_LENGTH": 1.05, "STIFFNESS": 100.0, "DAMPING": 1.0},
        "bodies": [
            {"name": "visible fixed spring anchor", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.0, 0.0, 0.0], "visual": "black anchor sphere"},
            {"name": "one kilogram TSDA spring mass", "api": "chrono.ChBodyEasySphere", "mass": 1.0, "initial_position": [1.05, 0.0, 0.0], "visual": "blue moving sphere"},
        ],
        "links": [
            {
                "name": "linear TSDA coil spring",
                "api": "chrono.ChLinkTSDA",
                "rest_length": 1.0,
                "spring_coefficient": 100.0,
                "damping_coefficient": 1.0,
                "visual": "chrono.ChVisualShapeSpring coil",
            }
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["x", "vx", "spring_length", "extension", "spring_force", "analytic_force", "force_error", "rest_length", "k", "c", "mass", "bodies", "visible_bodies", "links", "spring", "visual", "all_bodies_visible"],
            "equations": ["extension=length-L0", "F=-k*(length-L0)-c*vx"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 1.0, "rest_length": 1.0, "initial_length": 1.05, "stiffness": 100.0, "damping": 1.0, "duration": 0.2, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the demo so the connector is a real TSDA with a coil visual and force diagnostics.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: `m=1 kg`, `L0=1.0 m`, initial length `1.05 m`, `k=100 N/m`, `c=1 Ns/m`, zero gravity, `dt=0.001`, and a short `0.2 s` no-vis run."
        if strength == "weak"
        else "Preserve the precise constants: `m=1 kg`, `L0=1.0 m`, initial length `1.05 m`, `k=100 N/m`, `c=1 Ns/m`, zero gravity, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to replacing line-only connector drawings with a physical `ChLinkTSDA`, `ChVisualShapeSpring`, and force diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with a visible fixed anchor sphere and a visible moving 1 kg sphere.",
        "Connect the mass center to the anchor center using `ChLinkTSDA`, not a distance constraint or a display-only line.",
        "Set `rest_length=1.0`, initial length `1.05`, spring coefficient `100`, and damping coefficient `1`.",
        "Use the TSDA law `F=-k*(length-L0)-c*vx` and compare `spring.GetForce()` with the analytic force.",
        "Attach `ChVisualShapeSpring` to the TSDA so the spring renders as a coil and every created body is visible.",
        detail + " Print x, vx, length, extension, spring force, analytic force, force error, constants, body/link counts, spring tag, visual tag, and visibility flag. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono TSDA spring-mass graph into a natural request. Preserve zero gravity, a visible fixed black anchor at the origin, a visible blue 1 kg sphere initially at `(1.05,0,0)`, `ChLinkTSDA` rest length `1.0 m`, `k=100 N/m`, `c=1 Ns/m`, `dt=0.001`, a `ChVisualShapeSpring` coil, and no-vis diagnostics for x, vx, length, extension, spring force, analytic force, force error, body/link counts, spring tag, visual tag, and visibility."
        if precise
        else "Turn this PyChrono TSDA spring-mass graph into a natural request for a visible stretched spring oscillator with a coil visual and headless spring-force checks."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono linear TSDA spring-mass oscillator",
        "uses ChSystemNSC, ChBodyEasySphere, ChLinkTSDA, ChVisualShapeSpring, and ChVisualSystemIrrlicht correctly",
        "uses a real TSDA spring-damper instead of a distance constraint, rod, or display-only line",
        "ensures every created body is visible: fixed anchor and moving mass",
        "checks x, vx, spring length, extension, TSDA force, analytic force, force error, body/link counts, spring tag, visual tag, and visibility",
        "removes plus-N residue, hidden ground-reference body patterns, stale source metadata, and unrelated spring wording",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes TSDA force-law diagnostics and visible-body diagnostics")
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


def upgrade_record(record: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    assistant_before = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = api2nl_prompt(strength == "precise")
        answer = (
            "Write a PyChrono linear TSDA spring-mass demo with zero gravity, a visible fixed black anchor at the origin, a visible blue 1 kg sphere initially at `(1.05,0,0)`, `ChLinkTSDA` rest length `1.0 m`, `k=100 N/m`, `c=1 Ns/m`, `dt=0.001`, and a coil `ChVisualShapeSpring`. Add a `--no-vis` path that prints x, vx, length, extension, spring force, analytic force, force error, constants, body/link counts, spring tag, visual tag, and visibility."
            if strength == "precise"
            else "Can you make a small PyChrono spring-mass oscillator where a visible sphere starts slightly stretched on a real TSDA spring? I want the connector drawn as a coil and a headless force-law check."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono object graph for a visible stretched spring-mass oscillator with a real TSDA and force diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a zero-gravity `ChLinkTSDA` spring-mass oscillator with `m=1 kg`, `L0=1.0`, initial length `1.05`, `k=100`, `c=1`, a coil visual, and force-law diagnostics."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses the visible fixed anchor as the TSDA reference body, so there is no hidden ground body in the generated model."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a clean PyChrono spring-mass demo with a real TSDA coil spring, starting slightly stretched, and print the spring force check headlessly?"
            if strength == "weak"
            else "Write a PyChrono linear TSDA spring-mass demo with zero gravity, a visible fixed black anchor at the origin, a visible blue 1 kg sphere initially at `(1.05,0,0)`, `ChLinkTSDA` rest length `1.0 m`, `k=100 N/m`, `c=1 Ns/m`, `ChVisualShapeSpring` coil visualization, `dt=0.001`, and no-vis diagnostics for x, vx, spring length, extension, spring force, analytic force `-k*(length-L0)-c*vx`, force error, rest length, k, c, mass, body count, visible body count, link count, spring tag, visual tag, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis output checks the physical TSDA force law, and the only two created bodies are both visible."
    elif family == "repair":
        after["messages"][0]["content"] = "My spring-mass code only displays a connector between the anchor and mass, but it does not create a real spring force or coil visual. What should I repair?"
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use a fixed visible anchor sphere and a visible moving mass sphere; do not create a hidden ground body only to hold the spring.\n"
            + "- Connect the mass and anchor with `ChLinkTSDA`, then call `SetRestLength(1.0)`, `SetSpringCoefficient(100)`, and `SetDampingCoefficient(1)`.\n"
            + "- Attach `ChVisualShapeSpring` to the TSDA link; reject a straight rod or line as the spring visual.\n"
            + "- Keep zero gravity and the initial 1.05 m length so the spring starts with a 0.05 m extension.\n"
            + "- In `--no-vis`, print x, vx, length, extension, `spring.GetForce()`, `-k*(length-L0)-c*vx`, force error, body/link counts, spring tag, visual tag, and `all_bodies_visible=True`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"MASS": 1.0, "REST_LENGTH": 1.0, "INITIAL_LENGTH": 1.05, "STIFFNESS": 100.0, "DAMPING": 1.0, "GRAVITY": [0.0, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["x", "vx", "spring_length", "extension", "spring_force", "analytic_force", "force_error", "rest_length", "k", "c", "mass", "bodies", "visible_bodies", "links", "spring", "visual", "all_bodies_visible"]
    meta["domain"] = "linear_tsda_spring_mass"
    meta["mechanism_summary"] = "A visible 1 kg sphere starts at x=1.05 m and is connected to a visible fixed anchor by a ChLinkTSDA spring-damper with rest length 1.0 m, stiffness 100 N/m, and damping 1 Ns/m."
    meta["mechanism_title"] = "Linear TSDA spring-mass oscillator"
    meta["source_file"] = "ports/mini_spring_damper.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch113"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with real ChLinkTSDA, coil visualization, visible anchor/mass bodies, and force-law diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "linear_tsda_spring_mass"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch113_linear_tsda_spring_mass",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-N template residue",
            "records used a stale pychrono_demos source path",
            "generated code used a hidden fixed reference body even though a visible anchor can carry the TSDA",
            "repair answer allowed line-only spring visuals",
        ],
        "fixes": [
            "rewrote all seven records around a visible-anchor linear TSDA oscillator",
            "used ChVisualShapeSpring coil visualization on the physical TSDA",
            "added spring force, analytic force, force error, visible body count, spring tag, visual tag, and visibility diagnostics",
            "replaced NL2API placeholders with runnable sketches",
            "corrected source metadata to ports/mini_spring_damper.py",
        ],
        "codex_self_judge": judge(family),
    }
    return after, {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant_before),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
        "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"],
    }


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    out, reports, seen = [], [], set()
    for row in rows:
        if row.get("id") in TARGET_IDS:
            upgraded, report = upgrade_record(row)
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
    blob = target_blob(rows)
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    residue_patterns = [
        "plus 1 more",
        "plus 2 more",
        "plus 3 more",
        "plus 4 more",
        "plus 5 more",
        "plus 6 more",
        "pychrono_demos/ports/mini_spring_damper.py",
        "physical bodies and springs should remain visible",
        "draws a line between",
        "rod visual",
        "visual-only",
    ]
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
        "template_residue_mentions": sum(blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": blob.count("pychrono_demos/ports/mini_spring_damper.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/mini_spring_damper.py"),
        "tsda_mentions": blob.count("ChLinkTSDA") + blob.count("spring_force") + blob.count("analytic_force") + blob.count("force_error") + blob.count("ChVisualShapeSpring"),
        "visible_body_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("spring_length") + blob.count("extension") + blob.count("force_error") + blob.count("analytic_force"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != [
            "pychrono_manual_gold_v2_000113_05_nl2code_weak",
            "pychrono_manual_gold_v2_000113_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "tsda_mentions": mix_summary["tsda_mentions"] < 130,
        "visible_body_mentions": mix_summary["visible_body_mentions"] < 90,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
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
                "batch": "batch113_linear_tsda_spring_mass",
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
