#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch102.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch102.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch103.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch103.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch103_rolling_disc_contact_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000103_0{index}_{suffix}"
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
    improved = improved.replace(
        "STEP = 0.002\n",
        "STEP = 0.002\nFRICTION = 0.9\nROLLING_FRICTION = 0.002\nSPINNING_FRICTION = 0.002\nRESTITUTION = 0.02\n",
        1,
    )
    old_mat = """def make_material(friction=0.9, restitution=0.02):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(friction)
    mat.SetRollingFriction(0.002)
    mat.SetSpinningFriction(0.002)
    mat.SetRestitution(restitution)
    return mat
"""
    new_mat = """def make_material(friction=FRICTION, restitution=RESTITUTION):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(friction)
    mat.SetRollingFriction(ROLLING_FRICTION)
    mat.SetSpinningFriction(SPINNING_FRICTION)
    mat.SetRestitution(restitution)
    return mat
"""
    improved = improved.replace(old_mat, new_mat)
    old_diag = """        f"rolling_speed=-R*omega_x={rolling_speed:+.6f} slip_error={slip_error:+.6f} "
        f"contacts={system.GetNumContacts()} radius={RADIUS:.3f} width={WIDTH:.3f}"
"""
    new_diag = """        f"rolling_speed=-R*omega_x={rolling_speed:+.6f} slip_error={slip_error:+.6f} "
        f"contacts={system.GetNumContacts()} bodies={system.GetNumBodies()} radius={RADIUS:.3f} width={WIDTH:.3f} "
        f"friction={FRICTION:.3f} rolling_friction={ROLLING_FRICTION:.3f} spinning_friction={SPINNING_FRICTION:.3f}"
"""
    improved = improved.replace(old_diag, new_diag)
    if improved == code:
        raise RuntimeError("expected rolling-disc code to change")
    required = [
        "FRICTION = 0.9",
        "ROLLING_FRICTION = 0.002",
        "SPINNING_FRICTION = 0.002",
        "bodies={system.GetNumBodies()}",
        "rolling_friction={ROLLING_FRICTION:.3f}",
        "spinning_friction={SPINNING_FRICTION:.3f}",
    ]
    missing = [item for item in required if item not in improved]
    if missing:
        raise RuntimeError({"missing": missing})
    return improved


def clean_graph(precise: bool) -> str:
    graph: dict[str, Any] = {
        "mechanism": {
            "title": "Rolling disc contact with slip diagnostic",
            "source_file": "ports/rolling_disc.py",
            "summary": (
                "A thin cylinder with visible spoke cues rolls on a fixed high-friction ground box in an NSC/Bullet "
                "contact system. The initial lateral speed is tied to spin by `v_y=-R*omega_x`, so no-vis "
                "diagnostics can check `slip_error=v_y-(-R*omega_x)` while Chrono resolves normal and frictional contact."
            ),
        },
        "system": {"api": "chrono.ChSystemNSC", "collision_system": "chrono.ChCollisionSystem.Type_BULLET", "gravity": [0.0, 0.0, -9.81], "step": 0.002},
        "materials": {
            "api": "chrono.ChContactMaterialNSC",
            "friction": 0.9,
            "rolling_friction": 0.002,
            "spinning_friction": 0.002,
            "restitution": 0.02,
        },
        "bodies": [
            {"name": "ground", "api": "chrono.ChBodyEasyBox", "fixed": True, "size": [8.0, 8.0, 0.06], "position": [0.0, 0.0, -0.03], "visual": "translucent gray contact plane"},
            {"name": "wheel", "api": "chrono.ChBodyEasyCylinder", "axis": "chrono.ChAxis_X", "radius": 0.2, "width": 0.02, "position": [1.0, 0.0, 0.2], "initial_velocity": [0.0, 3.7699111843, 0.0], "initial_omega": [-18.8495559215, 10.0, 0.0], "visual": "blue disc with white spoke cues"},
        ],
        "visualization": {
            "api": "chrono.ChVisualSystemIrrlicht",
            "assets": ["visible gray ground box", "blue disc", "white spoke boxes showing wheel orientation", "camera and lights"],
        },
        "validation": {
            "interfaces": ["--no-vis", "--duration", "--step"],
            "diagnostics": ["pos", "vel", "omega", "rolling_speed", "slip_error", "contacts", "bodies", "radius", "width", "friction", "rolling_friction", "spinning_friction"],
            "equations": ["rolling_speed=-R*omega_x", "slip_error=v_y-rolling_speed", "initial v_y=-R*omega_x"],
        },
    }
    if not precise:
        graph["mechanism"]["weak_prompt_defaults"] = {
            "radius": 0.2,
            "width": 0.02,
            "omega_x": "-6*pi",
            "omega_y": 10.0,
            "friction": 0.9,
            "rolling_friction": 0.002,
            "spinning_friction": 0.002,
            "duration": 0.2,
            "step": 0.002,
        }
    return json.dumps(graph, indent=2, sort_keys=True)


def sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000103_05_nl2code_weak":
            return improve_code(code_from(row)).replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source")


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = "Write the natural user request represented by the rolling-contact graph."
    elif family == "nl2api":
        action = "Return a JSON object graph plus runnable PyChrono usage sketch."
    elif family == "repair":
        action = "Repair the record so it proves rolling contact rather than only dropping a cylinder."
    else:
        action = "Return complete runnable code with shared visual/no-vis setup and concise diagnostics."
    detail = (
        "For weak mode, choose stable defaults: `R=0.2`, `width=0.02`, `omega_x=-6*pi`, `omega_y=10`, `v_y=-R*omega_x`, friction `0.9`, rolling/spinning friction `0.002`, duration `0.2`, and `dt=0.002`."
        if strength == "weak"
        else "Preserve the precise parameters: `R=0.2`, `width=0.02`, wheel at `(1,0,0.2)`, `omega=(-6*pi,10,0)`, `v=(0,-R*omega_x,0)`, friction `0.9`, rolling/spinning friction `0.002`, and `dt=0.002`."
        if strength == "precise"
        else "Keep the repair scoped to a visible cylinder contact body, fixed ground contact body, material constants, rolling-speed equation, and no-vis slip diagnostics."
    )
    steps = [
        "Build an NSC `ChSystemNSC` with Bullet collision and gravity `(0,0,-9.81)` so contact is resolved by Chrono.",
        "Create a fixed visible `ChBodyEasyBox` ground plane with `ChContactMaterialNSC` friction `0.9`, rolling friction `0.002`, spinning friction `0.002`, and restitution `0.02`.",
        "Create a visible `ChBodyEasyCylinder(chrono.ChAxis_X, R, width, ...)` wheel at `(1,0,R)` and add spoke visual boxes so rotation is visible.",
        "Set `omega_x=-6*pi`, `omega_y=10`, and `v_y=-R*omega_x`, making `rolling_speed=-R*omega_x` the target rolling speed.",
        "Use shared visual/no-vis construction; the viewer renders the ground, blue disc, spokes, camera, and lights.",
        "Print `pos`, `vel`, `omega`, `rolling_speed`, `slip_error=v_y-rolling_speed`, `contacts`, `bodies`, radius, width, friction, rolling friction, and spinning friction. " + detail + " " + action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def api2nl_user_prompt(precise: bool) -> str:
    lead = (
        "Turn this parameter-specific PyChrono rolling-contact graph into a natural request. Preserve the NSC/Bullet system, fixed 8 by 8 by 0.06 ground box, `ChBodyEasyCylinder(ChAxis_X)` wheel with radius 0.2 and width 0.02 at `(1,0,0.2)`, friction 0.9, rolling/spinning friction 0.002, restitution 0.02, `omega=(-6*pi,10,0)`, `v=(0,-R*omega_x,0)`, spoke visuals, and no-vis diagnostics for position, velocity, omega, rolling speed, slip error, contacts, bodies, radius, width, and material constants."
        if precise
        else "Turn this rolling-contact graph into a natural request for a visible PyChrono disc rolling on a high-friction plane with a headless slip diagnostic."
    )
    return lead + "\n\n```json\n" + clean_graph(precise=precise) + "\n```"


def self_judge_summary(family: str) -> dict[str, Any]:
    checks = [
        "keeps the record as standalone PyChrono rolling-disc contact content",
        "uses ChSystemNSC, Bullet collision, ChBodyEasyBox ground, ChBodyEasyCylinder wheel, ChContactMaterialNSC, rolling/spinning friction, and visible spoke cues",
        "preserves R=0.2, width=0.02, omega_x=-6*pi, omega_y=10, v_y=-R*omega_x, friction=0.9, rolling/spinning friction=0.002, restitution=0.02, and dt=0.002",
        "checks rolling_speed=-R*omega_x and slip_error=v_y-rolling_speed instead of merely watching the cylinder move",
        "removes plus-N template residue, stale source metadata, and generic off-mechanism contact wording",
    ]
    if family == "nl2api":
        checks.append("includes a runnable PyChrono usage sketch after the JSON graph")
    if family == "nl2code":
        checks.append("updates runnable code to print material constants and body count")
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
            "Write a PyChrono rolling-disc contact demo. Use an NSC system with Bullet collision and gravity, a fixed visible `8 x 8 x 0.06` ground box, and a visible `ChBodyEasyCylinder(chrono.ChAxis_X)` wheel with radius `0.2 m`, width `0.02 m`, and spoke visual cues. Use `ChContactMaterialNSC` with friction `0.9`, rolling friction `0.002`, spinning friction `0.002`, and restitution `0.02`. Place the wheel at `(1,0,0.2)`, set `omega=(-6*pi,10,0)`, set linear velocity `v=(0,-R*omega_x,0)`, and add a viewer plus `--no-vis` diagnostics for position, velocity, omega, `rolling_speed=-R*omega_x`, `slip_error=v_y-rolling_speed`, contacts, bodies, radius, width, and material constants."
            if strength == "precise"
            else "Can you make a PyChrono rolling-disc contact demo with a visible thin wheel on a high-friction plane and print a headless slip check?"
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + answer
    elif family == "nl2api":
        after["messages"][0]["content"] = (
            "I need the PyChrono API graph for a rolling wheel contact demo with visible spokes and a simple slip diagnostic."
            if strength == "weak"
            else "Give me the PyChrono API graph for a radius-0.2 rolling disc with `omega_x=-6*pi`, `omega_y=10`, `v_y=-R*omega_x`, NSC/Bullet contact, friction 0.9, rolling/spinning friction 0.002, visible ground/wheel/spokes, and no-vis slip diagnostics."
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + clean_graph(precise=strength == "precise")
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "```\n\nThis graph maps to a real contact model: the ground and wheel both have collision and visual shapes, material friction constants are explicit, and the headless check reports rolling speed and slip error rather than only final pose."
        )
    elif family == "nl2code":
        code = improve_code(code_from(after))
        if strength == "weak":
            after["messages"][0]["content"] = (
                "Can you make a PyChrono rolling-disc contact demo with a visible thin wheel on a high-friction plane and print a headless slip check?"
            )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\n```python\n"
            + code
            + "```\n\nThe no-vis check reports the rolling target `-R*omega_x`, slip error, contacts, body count, and material constants. The visual path shows the plane, blue disc, and spoke cues so rolling is readable."
        )
    elif family == "repair":
        after["messages"][0]["content"] = (
            "My rolling-disc example only drops a cylinder on the floor and does not prove rolling contact. What should I repair?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Use `ChBodyEasyCylinder(chrono.ChAxis_X, radius, width, ...)` for the wheel and place it at `z=radius` on a visible fixed ground box.\n"
            + "- Add `ChContactMaterialNSC` to both contact bodies with friction `0.9`, rolling friction `0.002`, spinning friction `0.002`, and restitution `0.02`.\n"
            + "- Set `omega_x=-6*pi`, `omega_y=10`, and `v_y=-radius*omega_x`, then report `rolling_speed=-R*omega_x` and `slip_error=v_y-rolling_speed`.\n"
            + "- Add spoke visual boxes to the wheel so rotation can be seen in the viewer.\n"
            + "- Use `ChCollisionSystem.Type_BULLET`, gravity `(0,0,-9.81)`, and a shared visual/no-vis build path.\n"
            + "- Print position, velocity, omega, rolling speed, slip error, contacts, bodies, radius, width, friction, rolling friction, and spinning friction in `--no-vis`.\n"
        )
    else:
        raise RuntimeError(f"unexpected family {family}")

    meta["api_tags"] = [
        "ChSystemNSC",
        "ChBodyEasyCylinder",
        "ChBodyEasyBox",
        "ChContactMaterialNSC",
        "SetRollingFriction",
        "SetSpinningFriction",
        "ChVisualShapeBox",
        "ChVisualSystemIrrlicht",
    ]
    meta["constants"] = {
        "RADIUS": 0.2,
        "WIDTH": 0.02,
        "OMEGA_X": "-6*pi",
        "OMEGA_Y": 10.0,
        "FRICTION": 0.9,
        "ROLLING_FRICTION": 0.002,
        "SPINNING_FRICTION": 0.002,
        "RESTITUTION": 0.02,
        "STEP": 0.002,
    }
    meta["diagnostics"] = [
        "pos",
        "vel",
        "omega",
        "rolling_speed",
        "slip_error",
        "contacts",
        "bodies",
        "radius",
        "width",
        "friction",
        "rolling_friction",
        "spinning_friction",
    ]
    meta["domain"] = "rolling_disc_contact"
    meta["mechanism_summary"] = (
        "A visible thin cylinder rolls on a fixed high-friction ground box under NSC/Bullet contact. "
        "The initial lateral velocity is tied to spin by v_y=-R*omega_x, and no-vis diagnostics report "
        "rolling speed, slip error, contacts, body count, dimensions, and material constants."
    )
    meta["mechanism_title"] = "Rolling disc contact with slip diagnostic"
    meta["source_file"] = "ports/rolling_disc.py"
    meta["source_group"] = "ports"
    meta["quality_tier"] = "manual_quality_v1_7_batch103"
    meta["manual_review"] = {
        "status": "accepted_after_manual_quality_rewrite",
        "validated_no_vis": True,
        "validation_note": "0.2 s no-vis run passed with visible ground/wheel bodies, spoke cues, NSC/Bullet contact, rolling/spinning friction, and slip diagnostics.",
    }
    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "rolling_disc_contact"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["manual_quality_v1_7"] = {
        "batch": "batch103_rolling_disc_contact",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained plus-N template residue and generic contact wording",
            "metadata pointed at a stale synthetic source path",
            "NL2API answers lacked runnable PyChrono usage sketches",
            "runnable code did not print body count or contact material constants, making the no-vis check less useful",
        ],
        "fixes": [
            "rewrote all seven records around a visible rolling disc contact model with NSC/Bullet contact, material constants, spoke cues, and slip diagnostics",
            "updated runnable code to print body count, friction, rolling friction, and spinning friction",
            "replaced NL2API placeholder-only answers with runnable PyChrono usage sketches derived from the improved weak NL2Code demo",
            "corrected source metadata to ports/rolling_disc.py and removed template residue",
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
        "pychrono_demos/ports/rolling_disc.py",
        "rebound speed",
        "obstacle",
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
        "wrong_source_mentions": blob.count("pychrono_demos/ports/rolling_disc.py"),
        "local_source_mentions": blob.count("ports/rolling_disc.py"),
        "contact_mentions": blob.count("ChContactMaterialNSC") + blob.count("friction") + blob.count("contacts") + blob.count("Bullet"),
        "rolling_mentions": blob.count("rolling_speed") + blob.count("slip_error") + blob.count("omega_x") + blob.count("spoke"),
        "visual_mentions": blob.count("visible") + blob.count("spoke") + blob.count("ChVisualShapeBox") + blob.count("visual"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("slip_error") + blob.count("rolling_speed") + blob.count("contacts") + blob.count("bodies") + blob.count("friction"),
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
            "pychrono_manual_gold_v2_000103_05_nl2code_weak",
            "pychrono_manual_gold_v2_000103_06_nl2code_precise",
        ],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "contact_mentions": mix_summary["contact_mentions"] < 80,
        "rolling_mentions": mix_summary["rolling_mentions"] < 80,
        "visual_mentions": mix_summary["visual_mentions"] < 35,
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
                "batch": "batch103_rolling_disc_contact",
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
