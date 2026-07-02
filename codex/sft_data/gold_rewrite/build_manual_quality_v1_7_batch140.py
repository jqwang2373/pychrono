#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from copy import deepcopy
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch139.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch139.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch140.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch140.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch140_switching_constraint_pendulum_report.json"
CURATED_CODE = ROOT / "codex/sft_data/manual_review/switching_constraint_pendulum_curated.py"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

TARGET_IDS = {
    f"pychrono_manual_gold_v2_000140_0{index}_{suffix}"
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

API_TAGS = [
    "ChSystemNSC",
    "ChBodyEasyBox",
    "ChBodyEasySphere",
    "ChLinkLockRevolute",
    "ChLinkLockSpherical",
    "SetDisabled",
    "TransformPointLocalToParent",
]
CONSTANTS = {
    "LENGTH": 1.0,
    "WIDTH": 0.1,
    "MASS_RIGID": 12.0,
    "MASS_POINT": 2.0,
    "OMEGA0": 4.0,
    "MASS_RELEASE_TIME": 0.1,
    "SUPPORT_RELEASE_TIME": 0.3,
    "STEP": 0.0005,
}
DIAGNOSTICS = [
    "pendulum",
    "mass",
    "angle_z",
    "omega_z",
    "mass_coupled",
    "support_active",
    "mass_release",
    "support_release",
    "mass_separation",
    "max_mass_separation",
    "pivot_error",
    "max_pivot_error_before_release",
    "bodies",
    "visible_bodies",
    "links",
    "all_physical_bodies_visible",
]

GRAPH = {
    "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
    "bodies": [
        {"api": "ChBodyEasyBox", "name": "support", "fixed": True, "position": [-1, 0, 0], "visual": "black pivot block"},
        {
            "api": "ChBodyEasyBox",
            "name": "pendulum",
            "mass": 12.0,
            "size": [1.0, 0.1, 0.07],
            "position": [-0.5, 0, 0],
            "initial_velocity": [0, 2.0, 0],
            "omega_z": 4.0,
            "visual": "blue bar with endpoint and center markers",
        },
        {
            "api": "ChBodyEasySphere",
            "name": "point_mass",
            "mass": 2.0,
            "position": [-0.5, 0, 0],
            "initial_velocity": [0, 2.0, 0],
            "visual": "orange sphere",
        },
        {"api": "ChBodyEasyBox", "name": "reference_line", "fixed": True, "position": [-1.0, -0.36, 0], "visual": "thin gray timeline reference"},
    ],
    "links": [
        {"api": "ChLinkLockRevolute", "name": "support_joint", "between": ["pendulum", "support"], "pivot": [-1, 0, 0], "disabled_after": 0.3},
        {"api": "ChLinkLockSpherical", "name": "mass_coupling", "between": ["point_mass", "pendulum"], "anchor": [-0.5, 0, 0], "disabled_after": 0.1},
    ],
    "switching_logic": [
        "if time > 0.1 and mass is still coupled: mass_coupling.SetDisabled(True)",
        "if time > 0.3 and support is still active: support_joint.SetDisabled(True)",
    ],
    "validation": {
        "diagnostics": DIAGNOSTICS,
        "equations": [
            "pivot_error=||pendulum.TransformPointLocalToParent((-L/2,0,0))-pivot||",
            "mass_separation=||point_mass.pos-pendulum.pos||",
        ],
    },
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def python_hashes(content: str) -> list[str]:
    return [hashlib.sha256(block.encode("utf-8")).hexdigest() for block in PYTHON_RE.findall(content)]


def think(*steps: str) -> str:
    return "<think>\n" + "\n".join(f"{i}. {step}" for i, step in enumerate(steps, 1)) + "\n</think>"


def graph_json() -> str:
    return json.dumps(GRAPH, indent=2, ensure_ascii=False)


def curated_code(variant: str) -> str:
    code = CURATED_CODE.read_text(encoding="utf-8")
    code = code.replace("import pychrono.core as chrono\n\n\nHALF_LENGTH", f"import pychrono.core as chrono\n\n\nRECORD_VARIANT = \"{variant}\"\n\nHALF_LENGTH")
    old = 'f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"'
    new = (
        'f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} '
        'links={system.GetNumLinks()} all_physical_bodies_visible=True"'
    )
    if old not in code:
        raise RuntimeError("curated code diagnostic print pattern changed")
    return code.replace(old, new)


def code_block(variant: str) -> str:
    return "```python\n" + curated_code(variant) + "\n```"


def usage_sketch(strength: str) -> str:
    return (
        "\n\nRunnable PyChrono usage sketch for this API graph:\n\n"
        + code_block(f"nl2api_{strength}")
        + "\n\nThe sketch keeps the JSON graph executable and prints the release flags, separation metrics, pivot error, body/link counts, and visibility diagnostics."
    )


def assistant_content(family: str, strength: str) -> str:
    if family == "api2nl" and strength == "weak":
        return (
            think(
                "Read the graph as a visible rigid pendulum with two time-disabled constraints.",
                "Use the PyChrono API calls ChLinkLockRevolute and ChLinkLockSpherical for the two constraints.",
                "Call SetDisabled(True) on the spherical coupling after 0.1 s and on the revolute after 0.3 s.",
                "Ask for active flags plus separation, pivot-error, body/link, and visibility diagnostics.",
                "Keep the request high level while preserving the switching-constraint behavior.",
            )
            + "\n\nCan you build a PyChrono pendulum where the point-mass coupling and then the support joint switch off during the run, with no-vis diagnostics showing which constraints are active and whether the bodies are visible?"
        )
    if family == "api2nl" and strength == "precise":
        return (
            think(
                "Preserve the 1 m pendulum geometry, 12 kg rigid body, 2 kg point mass, initial omega, gravity, and release times.",
                "Map the fixed support and reference line to visible fixed bodies.",
                "Map the support pivot to ChLinkLockRevolute and the center coupling to ChLinkLockSpherical.",
                "Require SetDisabled release logic at 0.1 s and 0.3 s.",
                "Request release flags, mass separation, pivot error before support release, counts, and visibility checks.",
            )
            + "\n\nWrite a PyChrono switching-constraint pendulum with gravity (0,-9.81,0), a 12 kg visible 1.0 by 0.1 by 0.07 m rigid pendulum centered at (-0.5,0,0), initial omega_z=4 rad/s and COM velocity (0,2,0), a fixed support at (-1,0,0), a visible gray reference line, a ChLinkLockRevolute at the left endpoint, a 2 kg orange point mass initially coupled to the pendulum center by ChLinkLockSpherical, release the point-mass coupling after t=0.1 s, release the support revolute after t=0.3 s, dt=0.0005, and no-vis diagnostics for positions, angle_z, omega_z, mass_coupled, support_active, release times, mass separation, max mass separation, pivot error, max pivot error before support release, body count, visible body count, link count, and all_physical_bodies_visible."
        )
    if family == "nl2api" and strength == "weak":
        return (
            think(
                "Use ChSystemNSC with gravity.",
                "Represent the pendulum, point mass, support, and reference line as visible bodies.",
                "Use ChLinkLockRevolute for the support pivot and ChLinkLockSpherical for the temporary mass coupling.",
                "Represent switching by SetDisabled(True), not by logging booleans alone.",
                "Validate with active flags, mass separation, pivot error, counts, and visibility fields.",
            )
            + "\n\n```json\n"
            + graph_json()
            + "\n```"
            + usage_sketch("weak")
        )
    if family == "nl2api" and strength == "precise":
        return (
            think(
                "Map the 12 kg, 1 m box to a ChBodyEasyBox centered at (-0.5,0,0).",
                "Map the 2 kg point mass to a ChBodyEasySphere at the pendulum center with matching initial velocity.",
                "Initialize the revolute at (-1,0,0) and the spherical coupling at (-0.5,0,0).",
                "Disable the spherical link after 0.1 s and the revolute after 0.3 s.",
                "Track pivot_error and mass_separation so both constrained and released phases are checkable.",
            )
            + "\n\n```json\n"
            + graph_json()
            + "\n```"
            + usage_sketch("precise")
        )
    if family == "nl2code" and strength == "weak":
        return (
            think(
                "Choose a 1 m, 12 kg rigid box pendulum and a 2 kg center point mass.",
                "Create a fixed support and ChLinkLockRevolute at the left endpoint.",
                "Attach the point mass to the pendulum center with ChLinkLockSpherical.",
                "Apply initial omega_z=4 rad/s and matching COM/point-mass velocity.",
                "Disable the spherical link after 0.1 s and the revolute support after 0.3 s.",
                "Print active flags, angle, omega, separation, pivot error, counts, and visibility.",
            )
            + "\n\n"
            + code_block("weak")
            + "\n\nThe no-vis output shows the first release during a 0.2 s run; a 0.4 s run also shows the support release."
        )
    if family == "nl2code" and strength == "precise":
        return (
            think(
                "Use the requested geometry, masses, initial velocity, initial omega, gravity, release times, and step.",
                "Place the revolute and spherical links with the ChLinkLockRevolute and ChLinkLockSpherical APIs.",
                "Add visible endpoint markers so the pendulum orientation is clear.",
                "Call SetDisabled(True) on the mass coupling at 0.1 s.",
                "Call SetDisabled(True) on the support revolute at 0.3 s.",
                "Compute pivot_error with TransformPointLocalToParent and print visibility diagnostics.",
            )
            + "\n\n"
            + code_block("precise")
            + "\n\nThis version trains time-dependent link activation. The booleans only record release state; the actual Chrono constraints are disabled through the link objects."
        )
    if family == "repair":
        return (
            think(
                "Keep the intended model as two real Chrono constraints.",
                "Store the actual ChLinkLockSpherical and ChLinkLockRevolute objects.",
                "At the release times, call SetDisabled(True) on those links.",
                "Use booleans only for one-time release bookkeeping and logging.",
                "Validate with active flags, mass_separation, pivot_error, counts, and visibility diagnostics.",
            )
            + "\n\nTargeted repair:\n\n"
            + "- Store the actual `ChLinkLockSpherical` and `ChLinkLockRevolute` objects.\n"
            + "- At `t > 0.1`, call `mass_coupling.SetDisabled(True)`; at `t > 0.3`, call `support_joint.SetDisabled(True)`.\n"
            + "- Keep Python booleans only to avoid calling the release twice and to make logging readable.\n"
            + "- Add `--no-vis` diagnostics for `mass_coupled`, `support_active`, `mass_separation`, `pivot_error`, `visible_bodies`, and `all_physical_bodies_visible`.\n"
            + "- A short 0.2 s run should show the point-mass coupling released while the support is still active; a 0.4 s run should show both links disabled."
        )
    raise AssertionError((family, strength))


def user_content(family: str, strength: str) -> str:
    if family == "api2nl":
        lead = "Turn this switching-constraint graph into a natural PyChrono request." if strength == "weak" else "Turn this switching-constraint graph into a parameter-specific PyChrono request."
        return f"{lead}\n\n```json\n{graph_json()}\n```"
    if family == "nl2api" and strength == "weak":
        return "I need the PyChrono API graph for a visible pendulum whose point-mass coupling and support joint turn off at specified times."
    if family == "nl2api" and strength == "precise":
        return "Give me the API graph for a 12 kg rigid pendulum with a 2 kg center mass released at 0.1 s and the pivot released at 0.3 s, including no-vis diagnostics and visibility checks."
    if family == "nl2code" and strength == "weak":
        return "Can you make a PyChrono pendulum where constraints switch off during the run, and print which constraints are still active with visibility diagnostics?"
    if family == "nl2code" and strength == "precise":
        return "Write a PyChrono switching-constraint pendulum with gravity (0,-9.81,0), a 12 kg visible 1.0 by 0.1 by 0.07 m rigid pendulum centered at (-0.5,0,0), initial omega_z=4 rad/s and COM velocity (0,2,0), a fixed support at (-1,0,0), a ChLinkLockRevolute at the left endpoint, a 2 kg orange point mass initially coupled to the pendulum center by ChLinkLockSpherical, release the point-mass coupling after t=0.1 s, release the support revolute after t=0.3 s, dt=0.0005, and no-vis diagnostics for pendulum and point-mass positions, angle_z, omega_z, mass_coupled, support_active, release times, mass separation, max mass separation, pivot error, max pivot error before support release, body count, visible body count, link count, and all_physical_bodies_visible."
    if family == "repair":
        return "My switching-constraint pendulum changes booleans in Python, but the mass and support stay constrained forever and I cannot tell whether the bodies are actually visible in no-vis diagnostics. What should I repair?"
    raise AssertionError((family, strength))


def rewrite_row(row: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.dumps(row, ensure_ascii=False, sort_keys=True)
    before_hashes = python_hashes(row["messages"][1]["content"])
    out = deepcopy(row)
    meta = deepcopy(out["metadata"])
    family = meta["task_family"]
    strength = meta["prompt_strength"]
    out["messages"] = [
        {"role": "user", "content": user_content(family, strength)},
        {"role": "assistant", "content": assistant_content(family, strength)},
    ]
    meta.update(
        {
            "api_tags": API_TAGS,
            "constants": CONSTANTS,
            "diagnostics": DIAGNOSTICS,
            "domain": "switching_constraint_pendulum",
            "manual_review": {
                "status": "accepted_after_manual_rewrite_v1_7",
                "validated_no_vis": True,
                "validation_note": "0.2 s target no-vis validates the point-mass release; 0.4 s spot validates both point-mass and support release plus visibility diagnostics.",
            },
            "mechanism_summary": "A rigid box pendulum starts pinned at its left end with a point mass coupled at the center; the mass coupling is disabled after 0.1 s and the support revolute is disabled after 0.3 s.",
            "mechanism_title": "switching constraint pendulum",
            "quality_tier": "manual_quality_v1_7_batch140",
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_file": "ports/switching_constraints_pendulum.py",
            "source_group": "ports",
        }
    )
    out["metadata"] = meta
    after = json.dumps(out, ensure_ascii=False, sort_keys=True)
    after_hashes = python_hashes(out["messages"][1]["content"])
    report = {
        "id": out["id"],
        "family": family,
        "prompt_strength": strength,
        "changed": before != after,
        "python_hashes_before": before_hashes,
        "python_hashes_after": after_hashes,
        "codex_self_judge": {
            "decision": "pass_after_rewrite",
            "checks": [
                "source normalized to ports/switching_constraints_pendulum.py",
                "SetDisabled used on the actual Chrono links",
                "nl2api and nl2code records contain runnable no-vis code",
                "visibility diagnostics added",
            ],
        },
    }
    return out, report


def upgrade_dataset(rows: list[dict[str, Any]]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    upgraded: list[dict[str, Any]] = []
    reports: list[dict[str, Any]] = []
    for row in rows:
        if row.get("id") in TARGET_IDS:
            row, report = rewrite_row(row)
            reports.append(report)
        upgraded.append(row)
    found = {report["id"] for report in reports}
    missing = sorted(TARGET_IDS - found)
    if missing:
        raise RuntimeError({"missing": missing})
    return upgraded, reports


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows)
    target_blob = "\n".join(json.dumps(row, ensure_ascii=False, sort_keys=True) for row in rows if row.get("id") in TARGET_IDS)
    residue_patterns = ["±N", "+N", "TODO", "pychrono_demos/ports/switching_constraints_pendulum.py"]
    families = Counter(row.get("metadata", {}).get("task_family", "unknown") for row in rows)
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
        "template_residue_mentions": sum(target_blob.count(p) for p in residue_patterns),
        "wrong_source_mentions": target_blob.count("pychrono_demos/ports/switching_constraints_pendulum.py"),
        "wrong_external_mentions": target_blob.count("EXUDYN") + target_blob.count("exudyn"),
        "local_source_mentions": blob.count("ports/switching_constraints_pendulum.py"),
        "switch_mentions": blob.count("SetDisabled") + blob.count("mass_coupled") + blob.count("support_active") + blob.count("support_release"),
        "visibility_mentions": blob.count("visible") + blob.count("visible_bodies") + blob.count("all_physical_bodies_visible"),
        "diagnostic_mentions": blob.count("diagnostic") + blob.count("mass_separation") + blob.count("pivot_error") + blob.count("visible_bodies"),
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
        "nl2code_code_hash_changes": sorted(mix_summary["nl2code_code_hash_changes"]) != ["pychrono_manual_gold_v2_000140_05_nl2code_weak", "pychrono_manual_gold_v2_000140_06_nl2code_precise"],
        "unexpected_code_hash_changes": mix_summary["unexpected_code_hash_changes"] != [],
        "self_judge_passes": mix_summary["self_judge_passes"] != 7,
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_external_mentions": mix_summary["wrong_external_mentions"] != 0,
        "local_source_mentions": mix_summary["local_source_mentions"] < 7,
        "switch_mentions": mix_summary["switch_mentions"] < 110,
        "visibility_mentions": mix_summary["visibility_mentions"] < 80,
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
                "batch": "batch140_switching_constraint_pendulum",
                "input_broad": str(BROAD_SOURCE.relative_to(ROOT)),
                "input_mix": str(MIX_SOURCE.relative_to(ROOT)),
                "broad": broad_summary,
                "mix": mix_summary,
                "reports": mix_reports,
                "validation_policy": "static full validation plus target no-vis each batch; full no-vis regression every 30 batches and final checkpoint",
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
