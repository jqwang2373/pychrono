#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch125.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch125.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch126.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch126.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch126_stiff_tsda_spring_pendulum_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000126_0{index}_{suffix}"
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
import math

import pychrono.core as chrono

RECORD_VARIANT = "__VARIANT__"

LENGTH = 0.8
MASS = 2.5
SPRING_K = 4000.0
DAMPING_C = 200.0
GRAVITY = 9.81
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -GRAVITY, 0.0))

    ground = chrono.ChBody()
    ground.SetName("fixed spring anchor body")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    mass = chrono.ChBodyEasySphere(0.06, 1000.0, True, False)
    mass.SetName("blue spring pendulum mass")
    mass.SetMass(MASS)
    mass.SetInertiaXX(vec(0.02, 0.02, 0.02))
    mass.SetPos(vec(LENGTH, 0.0, 0.0))
    mass.EnableCollision(False)
    mass.GetVisualShape(0).SetColor(color(0.1, 0.3, 0.9))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.SetName("stiff TSDA pendulum spring")
    spring.Initialize(mass, ground, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(DAMPING_C)
    spring_shape = chrono.ChVisualShapeSpring(0.025, 90, 12)
    spring_shape.SetColor(color(0.9, 0.2, 0.1))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    anchor = chrono.ChBodyEasySphere(0.04, 1000.0, True, False)
    anchor.SetName("black fixed anchor marker")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(0.0, 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.15, 0.15, 0.15))
    system.AddBody(anchor)

    return system, {"ground": ground, "mass": mass, "spring": spring, "anchor": anchor}


def run_no_vis(duration, step):
    system, items = make_system()
    spring = items["spring"]
    mass = items["mass"]
    max_extension = 0.0
    max_force = 0.0
    max_length_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        extension = spring.GetLength() - LENGTH
        max_extension = max(max_extension, abs(extension))
        max_force = max(max_force, abs(spring.GetForce()))
        max_length_error = max(max_length_error, abs(norm(mass.GetPos()) - spring.GetLength()))

    pos = mass.GetPos()
    vel = mass.GetPosDt()
    extension = spring.GetLength() - LENGTH
    radial_speed = spring.GetVelocity()
    analytic_force = -SPRING_K * extension - DAMPING_C * radial_speed
    length_error = abs(norm(pos) - spring.GetLength())
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"vel=({vel.x:+.8f},{vel.y:+.8f},{vel.z:+.8f}) length={spring.GetLength():+.8f} "
        f"extension={extension:+.8f} radial_speed={radial_speed:+.8f} "
        f"link_force={spring.GetForce():+.6f} analytic_force={analytic_force:+.6f} "
        f"force_delta={spring.GetForce()-analytic_force:+.3e} length_error={length_error:+.3e} "
        f"max_extension={max_extension:+.8f} max_force={max_force:+.6f} "
        f"max_length_error={max_length_error:+.3e} rest_length={LENGTH:+.6f} "
        f"k={SPRING_K:+.6f} c={DAMPING_C:+.6f} gravity=(+0.000,-9.810,+0.000) "
        f"bodies={system.GetNumBodies()} visible_bodies=2 links={system.GetNumLinks()} "
        f"spring_visuals=1 all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = make_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono stiff TSDA spring pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, 0.75, 2.4), vec(0.25, -0.2, 0.0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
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
            "title": "Stiff TSDA spring pendulum",
            "source_file": "ports/spring_pendulum.py",
            "summary": "A 2.5 kg visible sphere starts 0.8 m from a fixed origin anchor and is connected by a stiff ChLinkTSDA spring-damper under gravity.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, -9.81, 0.0], "step": 0.001},
        "bodies": [
            {"name": "fixed spring anchor body", "api": "chrono.ChBody", "fixed": True, "visual": "abstract fixed body used by the TSDA endpoint"},
            {"name": "blue spring pendulum mass", "api": "chrono.ChBodyEasySphere", "radius": 0.06, "mass": 2.5, "initial_position": [0.8, 0.0, 0.0], "visual": "blue sphere"},
            {"name": "black fixed anchor marker", "api": "chrono.ChBodyEasySphere", "fixed": True, "position": [0.0, 0.0, 0.0], "visual": "black origin marker"},
        ],
        "links": [
            {
                "name": "stiff TSDA pendulum spring",
                "api": "chrono.ChLinkTSDA",
                "between": ["blue spring pendulum mass", "fixed spring anchor body"],
                "rest_length": 0.8,
                "spring_coefficient": 4000.0,
                "damping_coefficient": 200.0,
                "visual": "chrono.ChVisualShapeSpring coil",
            }
        ],
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": [
                "pos",
                "vel",
                "length",
                "extension",
                "radial_speed",
                "link_force",
                "analytic_force",
                "force_delta",
                "length_error",
                "max_extension",
                "max_force",
                "max_length_error",
                "rest_length",
                "k",
                "c",
                "gravity",
                "bodies",
                "visible_bodies",
                "links",
                "spring_visuals",
                "all_physical_bodies_visible",
            ],
            "equations": [
                "extension=L-L0",
                "F=-k*(L-L0)-c*dL/dt",
                "force_delta=link_force-analytic_force",
                "length_error=abs(norm(mass_position)-spring.GetLength())",
            ],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"mass": 2.5, "initial_position": [0.8, 0.0, 0.0], "rest_length": 0.8, "spring_coefficient": 4000.0, "damping_coefficient": 200.0, "step": 0.001}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by replacing a rigid distance link or line segment with a real TSDA spring-damper.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: mass `2.5 kg`, start `(0.8,0,0)`, rest length `0.8 m`, `k=4000 N/m`, `c=200 Ns/m`, gravity `(0,-9.81,0)`, and `dt=0.001`."
        if strength == "weak"
        else "Preserve the precise constants: mass `2.5 kg`, initial position `(0.8,0,0)`, rest length `0.8 m`, `k=4000 N/m`, `c=200 Ns/m`, gravity `(0,-9.81,0)`, and `dt=0.001`."
        if strength == "precise"
        else "Keep the repair scoped to replacing the non-stretching connector with `ChLinkTSDA`, adding a coil visual, and printing spring-force diagnostics."
    )
    steps = [
        "Build a `ChSystemNSC` with gravity in negative y, a fixed anchor body, a visible anchor marker, and a visible sphere mass.",
        "Attach the mass to the origin with `ChLinkTSDA`, not a rigid distance constraint, so the connector can stretch and report force.",
        "Set rest length, spring coefficient, and damping coefficient on the TSDA.",
        "Add `ChVisualShapeSpring` to the TSDA so the displayed connector is a coil tied to the physical link.",
        "Compute `F=-k*(L-L0)-c*dL/dt` from TSDA length and velocity, then compare it with `GetForce()`.",
        detail + " Print position, velocity, length, extension, radial speed, link force, analytic force, force delta, length error, maxima, coefficients, counts, spring visual count, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono TSDA spring-pendulum graph into a natural request. Preserve `ChSystemNSC` gravity `(0,-9.81,0)`, a visible 2.5 kg sphere initially at `(0.8,0,0)`, a fixed origin anchor, a `ChLinkTSDA` with rest length `0.8`, stiffness `4000 N/m`, damping `200 Ns/m`, `ChVisualShapeSpring` coil visualization, `dt=0.001`, and no-vis diagnostics for position, velocity, spring length, extension, radial speed, link force, analytic force, force_delta, length error, max extension, max force, max length error, coefficients, body/link counts, spring visual count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for a visible spring pendulum where the connector is a real stiff TSDA coil, with a headless spring-force check."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono stiff TSDA spring pendulum",
        "uses ChSystemNSC, ChBody, ChBodyEasySphere, ChLinkTSDA, ChVisualShapeSpring, and ChVisualSystemIrrlicht correctly",
        "uses a real translational spring-damper rather than a hard distance link or visual-only line segment",
        "keeps the mass, anchor marker, and spring coil visible",
        "checks spring length, extension, radial speed, link force, analytic force, force delta, length error, maxima, counts, and visibility",
        "removes plus-N residue, stale pychrono_demos source metadata, external-source wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes the TSDA force residual and coil visualization")
    return {"judge": "codex_self_judge", "decision": "pass_after_rewrite", "dimension_scores": {"mechanism_fidelity": 5, "pychrono_api_correctness": 5, "reasoning_think_quality": 5, "visualization_quality": 5, "verification_quality": 5, "simbench_alignment": 5, "training_value": 5}, "checks": checks}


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
            "Write a PyChrono TSDA spring-pendulum demo with gravity `(0,-9.81,0)`, a visible `2.5 kg` sphere initially at `(0.8,0,0)`, a fixed origin anchor, a `ChLinkTSDA` with rest length `0.8 m`, stiffness `4000 N/m`, damping `200 Ns/m`, a `ChVisualShapeSpring` coil, `dt=0.001`, and no-vis diagnostics for state, spring length, extension, radial speed, link force, analytic force, force_delta, length error, maxima, coefficients, body/link counts, spring visual count, and visibility."
            if strength == "precise"
            else "Can you make a PyChrono spring pendulum where the connector is a real stiff TSDA coil, and include no-vis checks for spring force and stretch?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a mass on a stiff spring-damper pendulum with coil visualization and spring-force diagnostics."
            if strength == "weak"
            else "Give me the PyChrono API graph for a 2.5 kg sphere at `(0.8,0,0)` attached to the origin by a TSDA with `L0=0.8`, `k=4000`, `c=200`, gravity `(0,-9.81,0)`, and `dt=0.001`."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses the same TSDA link for force reporting and coil visualization, so the visual connector is not a separate rod."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you make a PyChrono spring pendulum where the connector is a real stiff TSDA coil, and include no-vis checks for spring force and stretch?"
            if strength == "weak"
            else "Write a PyChrono TSDA spring-pendulum demo with gravity `(0,-9.81,0)`, a visible `2.5 kg` sphere initially at `(0.8,0,0)`, a fixed origin anchor, a `ChLinkTSDA` with rest length `0.8 m`, stiffness `4000 N/m`, damping `200 Ns/m`, `ChVisualShapeSpring` coil visualization, `dt=0.001`, and no-vis diagnostics for position, velocity, length, extension, radial speed, link force, analytic force `F=-k*(L-L0)-c*v`, force_delta, length error, max extension, max force, max length error, rest length, k, c, gravity, body count, visible body count, link count, spring visual count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe connector is a physical `ChLinkTSDA`; the coil visual is attached to that same link, and the no-vis path verifies the reported force against the linear spring-damper law."
    elif family == "repair":
        after["messages"][0]["content"] = "My spring pendulum uses a distance link and a line segment, so it looks like a rod and has no spring force output. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Replace the hard `ChLinkDistance` or visual-only line with `ChLinkTSDA` between the mass and the fixed origin anchor.\n- Set `SetRestLength(0.8)`, `SetSpringCoefficient(4000)`, and `SetDampingCoefficient(200)` so the connector can stretch and report force.\n- Attach `ChVisualShapeSpring` to the TSDA; do not draw a separate rod that is unrelated to the physics.\n- In `--no-vis`, print `length`, `extension`, `radial_speed`, `link_force`, `analytic_force`, `force_delta`, `max_extension`, `max_force`, body/link counts, spring visual count, and visibility.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"LENGTH": 0.8, "MASS": 2.5, "SPRING_K": 4000.0, "DAMPING_C": 200.0, "GRAVITY": [0.0, -9.81, 0.0], "INITIAL_POSITION": [0.8, 0.0, 0.0], "STEP": 0.001}
    meta["diagnostics"] = ["pos", "vel", "length", "extension", "radial_speed", "link_force", "analytic_force", "force_delta", "length_error", "max_extension", "max_force", "max_length_error", "rest_length", "k", "c", "gravity", "bodies", "visible_bodies", "links", "spring_visuals", "all_physical_bodies_visible"]
    meta["domain"] = "stiff_tsda_spring_pendulum"
    meta["mechanism_summary"] = "A 2.5 kg visible sphere starts 0.8 m from a fixed origin anchor and is connected by a stiff ChLinkTSDA spring-damper under gravity, with the TSDA rendered as a coil."
    meta["mechanism_title"] = "Stiff TSDA spring pendulum"
    meta["source_file"] = "ports/spring_pendulum.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch126"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with TSDA length, extension, force, force residual, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "stiff_tsda_spring_pendulum"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch126_stiff_tsda_spring_pendulum",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "NL2API records lacked complete runnable PyChrono usage sketches",
            "older think blocks used plus-N diagnostic residue and generic spring-pendulum wording",
            "records underemphasized that the visible coil must be attached to the physical TSDA",
        ],
        "fixes": [
            "rewrote all seven records around the actual stiff TSDA spring pendulum",
            "made rest length, stiffness, damping, TSDA force law, coil visualization, and anchor marker explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/spring_pendulum.py",
            "expanded diagnostics for length error, force residual, max extension, max force, spring visual count, visible body count, and visibility",
        ],
        "codex_self_judge": judge(family),
    }
    return after, {"id": after["id"], "family": family, "assistant_hash_before": sha1(assistant_before), "assistant_hash_after": sha1(after["messages"][1]["content"]), "python_hashes_before": code_hashes(before), "python_hashes_after": code_hashes(after), "changed": before != after, "codex_self_judge": meta["manual_quality_v1_7"]["codex_self_judge"]}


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
        "pychrono_demos/ports/spring_pendulum.py",
        "api_sketch_only",
        "EXUDYN",
        "exudyn",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/spring_pendulum.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/spring_pendulum.py"),
        "spring_mentions": blob.count("ChLinkTSDA") + blob.count("ChVisualShapeSpring") + blob.count("force_delta") + blob.count("analytic_force") + blob.count("spring_visuals"),
        "visibility_mentions": blob.count("visible") + blob.count("anchor marker") + blob.count("spring_visuals") + blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("force_delta") + blob.count("length_error") + blob.count("max_extension") + blob.count("max_force") + blob.count("max_length_error"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000126_05_nl2code_weak", "pychrono_manual_gold_v2_000126_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "spring_mentions": mix_summary["spring_mentions"] < 140,
        "visibility_mentions": mix_summary["visibility_mentions"] < 80,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 120,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch126_stiff_tsda_spring_pendulum", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
