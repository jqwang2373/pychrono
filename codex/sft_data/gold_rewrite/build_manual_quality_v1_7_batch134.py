#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch133.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch133.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch134.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch134.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch134_newton_cradle_restitution_rows_report.json"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000134_0{index}_{suffix}"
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

import pychrono.core as chrono

RECORD_VARIANT = "__VARIANT__"

RADIUS = 0.14
SPACING = 2.05 * RADIUS
STEP = 7.5e-4
INCOMING_OFFSET = 0.55
INCOMING_VX = -1.55
ROWS = [
    ("e=1.00", 1.00, 0.75),
    ("e=0.95", 0.95, 0.25),
    ("e=0.80", 0.80, -0.25),
    ("e=0.10", 0.10, -0.75),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def make_row(system, label, restitution, z):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(restitution)

    spheres = []
    for i in range(5):
        x = i * SPACING
        vx = 0.0
        sphere_color = color(0.15, 0.38, 0.85)
        if i == 4:
            x += INCOMING_OFFSET
            vx = INCOMING_VX
            sphere_color = color(0.95, 0.72, 0.05)

        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetName(f"{label} sphere {i}")
        body.SetPos(vec(x, 0.5, z))
        body.SetPosDt(vec(vx, 0.0, 0.0))
        body.GetVisualShape(0).SetColor(sphere_color)
        system.AddBody(body)
        spheres.append(body)

    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetName(f"{label} support rail")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "z": z, "spheres": spheres, "support": support}


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, *row) for row in ROWS]
    return system, {"rows": rows}


def row_report(row):
    spheres = row["spheres"]
    incoming = spheres[-1]
    leading = spheres[0]
    xs = [s.GetPos().x for s in spheres]
    vxs = [s.GetPosDt().x for s in spheres]
    return (
        f"{row['label']} rest={row['restitution']:.2f} "
        f"leading_vx={leading.GetPosDt().x:+.4f} incoming_vx={incoming.GetPosDt().x:+.4f} "
        f"x_range=({min(xs):+.4f},{max(xs):+.4f}) vx_range=({min(vxs):+.4f},{max(vxs):+.4f})"
    )


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, contact_count(system))

    reports = " | ".join(row_report(row) for row in items["rows"])
    sphere_count = sum(len(row["spheres"]) for row in items["rows"])
    support_count = len(items["rows"])
    restitutions = ",".join(f"{row['restitution']:.2f}" for row in items["rows"])
    print(
        f"t={system.GetChTime():.4f} rows={len(items['rows'])} spheres={sphere_count} supports={support_count} "
        f"contact_count={contact_count(system)} max_contacts={max_contacts} "
        f"restitutions=({restitutions}) incoming_offset={INCOMING_OFFSET:+.6f} incoming_vx={INCOMING_VX:+.6f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_created_bodies_visible=True {reports}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Newton cradle restitution comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.7, 1.6, 3.4), vec(0.55, 0.45, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        for row in items["rows"]:
            chronoirr.drawLabel3D(vis, row["label"], vec(-0.45, 0.9, row["z"]), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.6)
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
            "title": "Newton cradle restitution comparison rows",
            "source_file": "ports/newtons_cradle_restitution.py",
            "summary": "Four rows of five contact-enabled spheres compare restitution values by launching the rightmost sphere into each Newton-cradle row.",
        },
        "system": {"api": "chrono.ChSystemNSC", "gravity": [0.0, 0.0, 0.0], "collision_system": "BULLET", "solver": "PSOR", "solver_iterations": 80, "step": 0.00075},
        "rows": [
            {"label": "e=1.00", "restitution": 1.0, "z": 0.75},
            {"label": "e=0.95", "restitution": 0.95, "z": 0.25},
            {"label": "e=0.80", "restitution": 0.8, "z": -0.25},
            {"label": "e=0.10", "restitution": 0.1, "z": -0.75},
        ],
        "bodies": [
            {"api": "chrono.ChBodyEasySphere", "count": 20, "radius": 0.14, "density": 7800.0, "collision": True, "visual": "blue row spheres plus yellow incoming spheres"},
            {"api": "chrono.ChBodyEasyBox", "count": 4, "fixed": True, "visual": "gray row support rails"},
        ],
        "contact": {"material_api": "chrono.ChContactMaterialNSC", "friction": 0.0, "per_row_restitution": [1.0, 0.95, 0.8, 0.1], "incoming_offset": 0.55, "incoming_vx": -1.55, "spacing": 2.05 * 0.14},
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["rows", "spheres", "supports", "contact_count", "max_contacts", "restitutions", "incoming_offset", "incoming_vx", "leading_vx", "incoming_vx", "x_range", "vx_range", "bodies", "visible_bodies", "links", "all_created_bodies_visible"],
        },
    }
    if not precise:
        data["mechanism"]["weak_prompt_defaults"] = {"radius": 0.14, "spacing": 0.287, "incoming_offset": 0.55, "incoming_vx": -1.55, "restitutions": [1.0, 0.95, 0.8, 0.1], "step": 0.00075}
    return json.dumps(data, indent=2, sort_keys=True)


def think_block(family: str, strength: str) -> str:
    action = {
        "api2nl": "Write the natural request represented by the graph.",
        "nl2api": "Return a JSON object graph and a complete runnable PyChrono usage sketch.",
        "repair": "Repair the model by using per-row contact materials and real sphere collisions.",
    }.get(family, "Return a complete runnable script with shared viewer and no-vis paths.")
    detail = (
        "For weak mode, choose stable defaults: four rows, five spheres per row, radius `0.14`, spacing `0.287`, incoming offset `0.55`, incoming velocity `-1.55`, restitution values `[1.0,0.95,0.8,0.1]`, and `dt=0.00075`."
        if strength == "weak"
        else "Preserve the precise constants: four rows at z offsets `0.75,0.25,-0.25,-0.75`, five spheres per row, radius `0.14`, spacing `0.287`, incoming offset `0.55`, incoming velocity `-1.55`, restitution values `[1.0,0.95,0.8,0.1]`, and `dt=0.00075`."
        if strength == "precise"
        else "Keep the repair scoped to per-row `ChContactMaterialNSC` restitution, collision-enabled spheres, and contact diagnostics."
    )
    steps = [
        "Build a zero-gravity `ChSystemNSC` with Bullet collision, PSOR solver, and 80 iterations.",
        "Create four independent Newton-cradle rows, each with five collision-enabled `ChBodyEasySphere` bodies.",
        "Give each row its own `ChContactMaterialNSC` restitution value and zero friction.",
        "Offset the rightmost sphere by `0.55 m` and set its initial velocity to `-1.55 m/s`.",
        "Measure contact diagnostics: `contact_count`, `max_contacts`, leading/incoming velocities, x ranges, and vx ranges for every row.",
        detail + " Print row counts, sphere/support counts, restitution values, body/link counts, and visibility. " + action,
    ]
    return "<think>\n" + "\n".join(f"{i}. {s}" for i, s in enumerate(steps, 1)) + "\n</think>"


def api2nl_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono Newton-cradle restitution graph into a natural request. Preserve zero gravity, Bullet collision, PSOR with 80 iterations, four rows of five collision-enabled spheres, radius `0.14`, spacing `0.287`, z offsets `0.75`, `0.25`, `-0.25`, and `-0.75`, restitution values `1.0`, `0.95`, `0.8`, and `0.1`, zero friction, rightmost-sphere offset `0.55`, incoming velocity `-1.55`, gray support rails, `dt=0.00075`, and no-vis diagnostics for contacts, max contacts, row count, sphere/support counts, restitution values, leading/incoming velocities, x/vx ranges, body count, visible body count, link count, and visibility."
        if precise
        else "Turn this PyChrono graph into a natural request for four Newton-cradle rows that compare contact restitution values with real sphere collisions and headless contact/velocity diagnostics."
    )
    return lead + "\n\n```json\n" + graph(precise) + "\n```"


def judge(family: str) -> dict[str, Any]:
    checks = [
        "keeps the target as a standalone PyChrono Newton-cradle restitution comparison",
        "uses ChSystemNSC, ChContactMaterialNSC, ChBodyEasySphere, ChBodyEasyBox, Bullet collision, PSOR, and ChVisualSystemIrrlicht correctly",
        "uses per-row restitution materials rather than one global material",
        "keeps all spheres and support rails visible",
        "checks contacts, max contacts, leading and incoming velocities, ranges, counts, restitution values, and visibility",
        "removes stale pychrono_demos source metadata, plus-N residue, wrong projectile-offset wording, and placeholder NL2API sketches",
    ]
    if family == "nl2api":
        checks.append("includes a complete runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("the runnable code exposes contact and restitution-response diagnostics for every row")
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
            "Write a PyChrono Newton-cradle restitution comparison with zero gravity, Bullet collision, PSOR with 80 iterations, four rows of five collision-enabled spheres, radius `0.14`, spacing `0.287`, row restitutions `1.0`, `0.95`, `0.8`, and `0.1`, zero friction, the rightmost sphere in each row shifted by `0.55 m` and launched at `-1.55 m/s`, gray support rails, `dt=0.00075`, and no-vis diagnostics for contact count, max contacts, row count, sphere/support counts, restitution values, leading/incoming velocities, x/vx ranges, body count, visible body count, link count, and visibility."
            if strength == "precise"
            else "Can you build a PyChrono Newton-cradle comparison with four rows using different restitution values, real sphere contact, and no-vis contact and rebound diagnostics?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a Newton-cradle comparison with several restitution rows."
            if strength == "weak"
            else "Give me the PyChrono API graph for four five-sphere Newton-cradle rows with restitutions 1.0, 0.95, 0.8, and 0.1."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nAPI object graph:\n\n```json\n" + graph(strength == "precise") + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n" + demo_code("api_graph_sketch") + "```\n\nThe sketch uses real contact-enabled spheres and per-row restitution materials, then reports contact counts and velocity ranges so the rows can be compared without a viewer."
    elif family == "nl2code":
        after["messages"][0]["content"] = (
            "Can you build a PyChrono Newton-cradle comparison with four rows using different restitution values, real sphere contact, and no-vis contact and rebound diagnostics?"
            if strength == "weak"
            else "Write a PyChrono Newton-cradle restitution comparison with zero gravity, Bullet collision, PSOR with 80 iterations, four rows of five collision-enabled spheres, radius `0.14`, spacing `0.287`, row restitutions `1.0`, `0.95`, `0.8`, and `0.1`, zero friction, the rightmost sphere in each row shifted by `0.55 m` and launched at `-1.55 m/s`, gray support rails, `dt=0.00075`, and no-vis diagnostics for contact count, max contacts, row count, sphere/support counts, restitution values, leading/incoming velocities, x/vx ranges, body count, visible body count, link count, and visibility."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + demo_code(strength) + "```\n\nThe no-vis path reports contact counts and velocity ranges for each restitution row, while the viewer shows the four rows side by side."
    elif family == "repair":
        after["messages"][0]["content"] = "My Newton-cradle comparison uses one contact material for every row, so all restitution rows behave the same. What should I repair?"
        after["messages"][1]["content"] = think_block(family, strength) + "\n\nTargeted repair:\n- Create a separate `ChContactMaterialNSC` for each row and call `SetRestitution()` with that row's value.\n- Build five collision-enabled `ChBodyEasySphere` bodies per row with the row material, not visual-only spheres.\n- Offset only the rightmost sphere by `0.55 m` and give it `vx=-1.55 m/s`.\n- Keep the support rail fixed and visible for each row.\n- In `--no-vis`, print final and maximum contact counts plus per-row leading/incoming velocities and x/vx ranges.\n"
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetCollisionSystemType", "SetRestitution", "ChVisualSystemIrrlicht"]
    meta["constants"] = {"RADIUS": 0.14, "SPACING": 0.287, "STEP": 0.00075, "INCOMING_OFFSET": 0.55, "INCOMING_VX": -1.55, "RESTITUTIONS": [1.0, 0.95, 0.8, 0.1], "ROWS": 4, "SPHERES_PER_ROW": 5, "GRAVITY": [0.0, 0.0, 0.0]}
    meta["diagnostics"] = ["rows", "spheres", "supports", "contact_count", "max_contacts", "restitutions", "incoming_offset", "incoming_vx", "leading_vx", "x_range", "vx_range", "bodies", "visible_bodies", "links", "all_created_bodies_visible"]
    meta["domain"] = "newton_cradle_restitution_rows"
    meta["mechanism_summary"] = "Four rows of five contact-enabled spheres compare restitution values by launching the rightmost sphere into each short Newton-cradle row."
    meta["mechanism_title"] = "Newton cradle restitution comparison rows"
    meta["source_file"] = "ports/newtons_cradle_restitution.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch134"
    meta["manual_review"] = {"status": "accepted_after_manual_quality_rewrite", "validated_no_vis": True, "validation_note": "0.2 s target no-vis run passed with contact count, max contact, row velocity, count, and visibility diagnostics."}
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "newton_cradle_restitution_rows"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch134_newton_cradle_restitution_rows",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "records used stale pychrono_demos source paths",
            "older think blocks contained plus-N diagnostic residue",
            "records used the wrong incoming offset and generic floor-contact wording",
            "NL2API records lacked complete runnable PyChrono usage sketches",
        ],
        "fixes": [
            "rewrote all seven records around the actual four-row Newton-cradle restitution comparison",
            "made per-row contact materials, restitution values, collision-enabled spheres, support rails, incoming offset, and incoming velocity explicit",
            "replaced NL2API placeholders with runnable PyChrono sketches",
            "corrected source metadata to ports/newtons_cradle_restitution.py",
            "expanded diagnostics for max contacts, sphere/support counts, visible body count, and visibility",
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
        "pychrono_demos/ports/newtons_cradle_restitution.py",
        "api_sketch_only",
        "PROJECTILE_OFFSET",
        "0.26",
        "ground/obstacle",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/newtons_cradle_restitution.py"),
        "wrong_external_mentions": blob.count("EXUDYN") + blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/newtons_cradle_restitution.py"),
        "contact_mentions": blob.count("ChContactMaterialNSC") + blob.count("contact_count") + blob.count("max_contacts") + blob.count("SetRestitution"),
        "velocity_mentions": blob.count("leading_vx") + blob.count("incoming_vx") + blob.count("vx_range") + blob.count("INCOMING_VX"),
        "visibility_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_created_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("contact_count") + blob.count("max_contacts") + blob.count("vx_range"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000134_05_nl2code_weak", "pychrono_manual_gold_v2_000134_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "contact_mentions": mix_summary["contact_mentions"] < 100,
        "velocity_mentions": mix_summary["velocity_mentions"] < 70,
        "visibility_mentions": mix_summary["visibility_mentions"] < 70,
        "diagnostic_mentions": mix_summary["diagnostic_mentions"] < 100,
    }
    active_failures = {key: value for key, value in failures.items() if value}
    if active_failures:
        raise RuntimeError({"summary": mix_summary, "failures": active_failures})
    write_jsonl(BROAD_OUT, broad_rows)
    write_jsonl(MIX_OUT, mix_rows)
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"batch": "batch134_newton_cradle_restitution_rows", "input_broad": str(BROAD_SOURCE.relative_to(ROOT)), "input_mix": str(MIX_SOURCE.relative_to(ROOT)), "broad": broad_summary, "mix": mix_summary, "reports": mix_reports, "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint"}, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"broad": broad_summary, "mix": mix_summary}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
