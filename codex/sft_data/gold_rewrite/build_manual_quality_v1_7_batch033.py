#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch032.jsonl"
MIX_SOURCE = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch032.jsonl"
BROAD_OUT = ROOT / "codex/sft_data/reasoning_upgrade_v1_7/pychrono_sft_final_quality_reasoning_v1_7_batch033.jsonl"
MIX_OUT = ROOT / "codex/sft_data/reasoning_training_mix_v1_7/pychrono_reasoning_training_mix_v1_7_batch033.jsonl"
REPORT = ROOT / "codex/sft_data/manual_quality_v1_7/batch033_bushing_distance_load_report.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
TARGET_IDS = {
    f"pychrono_manual_gold_v2_000033_0{index}_{suffix}"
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
            "title": "elastic bushing with hanging distance-link load",
            "summary": (
                "a fixed black cube supports a blue cylinder through a six-degree-of-freedom ChLinkBushing, "
                "while a green 50 kg block hangs from the cylinder tip through a real ChLinkDistance."
            ),
        },
        "system": {
            "api": "ChSystemNSC",
            "gravity": [0, -9.81, 0],
        },
        "constants": {
            "BUSHING_FRAME": [0.0, 0.5, 0.0],
            "CUBE_SIZE": [0.5, 0.5, 0.5],
            "CYLINDER_AXIS": "ChAxis_Y",
            "CYLINDER_RADIUS": 0.2,
            "CYLINDER_LENGTH": 1.0,
            "DISTANCE_WEIGHT_POINT": [0.0, 0.0, 0.0],
            "DISTANCE_CYLINDER_POINT": [0.0, 0.0, 0.5],
            "ROTATIONAL_DAMPING": 20.0,
            "ROTATIONAL_STIFFNESS": 3000.0,
            "STEP": 0.005,
            "TRANSLATIONAL_DAMPING": 1000.0,
            "TRANSLATIONAL_STIFFNESS": 50000.0,
            "WEIGHT_INITIAL_POS": [0.0, -1.0, 0.5],
            "WEIGHT_MASS": 50.0,
        },
        "bodies": [
            {
                "api": "ChBodyEasyBox",
                "name": "fixed_cube_bushing_support",
                "fixed": True,
                "size": [0.5, 0.5, 0.5],
                "visual": "black fixed cube",
            },
            {
                "api": "ChBodyEasyCylinder",
                "name": "cylinder_carried_by_bushing",
                "fixed": False,
                "axis": "ChAxis_Y",
                "radius": 0.2,
                "length": 1.0,
                "visual": "blue cylinder whose deflection is controlled by the bushing",
            },
            {
                "api": "ChBodyEasyBox",
                "name": "green_hanging_weight",
                "fixed": False,
                "size": [0.2, 0.2, 0.2],
                "mass": 50.0,
                "initial_position": [0.0, -1.0, 0.5],
                "visual": "green hanging block",
            },
        ],
        "links": [
            {
                "api": "ChLinkDistance",
                "name": "distance_link_from_weight_to_cylinder_tip",
                "between": ["green_hanging_weight", "cylinder_carried_by_bushing"],
                "use_absolute_points": True,
                "weight_point": [0.0, 0.0, 0.0],
                "cylinder_point": [0.0, 0.0, 0.5],
                "visual": "green ChVisualShapeLine updated from GetEndPoint1Abs and GetEndPoint2Abs",
            },
            {
                "api": "ChLinkBushing",
                "name": "six_dof_elastic_bushing",
                "between": ["fixed_cube_bushing_support", "cylinder_carried_by_bushing"],
                "frame": "ChFramed((0,0.5,0), QUNIT)",
                "stiffness_matrix": "ChMatrix66d diagonal: rows 0-2 = 50000, rows 3-5 = 3000",
                "damping_matrix": "ChMatrix66d diagonal: rows 0-2 = 1000, rows 3-5 = 20",
            },
        ],
        "visualization": {
            "required": "show the black support cube, blue cylinder, green block, and green line visual for the real distance link",
            "camera": "oblique view of the cube, deflecting cylinder, hanging weight, and link line",
            "update": "refresh the line geometry each step from the distance-link endpoints",
        },
        "validation": {
            "diagnostics": [
                "cylinder_pos",
                "weight_y",
                "link_distance",
                "link_error",
                "max_link_error",
                "bushing_force",
                "max_deflection",
                "expected_static_y",
            ],
            "equations": [
                "link_error=distance_link.GetCurrentDistance()-distance_link.GetImposedDistance()",
                "expected_static_y=WEIGHT_MASS*9.81/TRANSLATIONAL_STIFFNESS",
                "max_deflection=max(norm(cylinder.GetPos()))",
            ],
        },
        "simulation": {
            "step": 0.005,
            "short_validation_duration": 0.2,
            "interfaces": ["--no-vis", "--duration", "--step"],
        },
    }
    return json.dumps(graph, indent=2, sort_keys=True)


def graph_text_from(record: dict[str, Any], source: str) -> str:
    if not (JSON_RE.search(source) or JSON_RE.search(record["messages"][0]["content"])):
        raise RuntimeError(f"{record['id']} missing JSON graph")
    return clean_graph()


def nl2api_sketch_from(rows: list[dict[str, Any]]) -> str:
    for row in rows:
        if row.get("id") == "pychrono_manual_gold_v2_000033_05_nl2code_weak":
            code = code_from(row)
            return code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "api_graph_sketch"', 1)
    raise RuntimeError("missing weak NL2Code source for NL2API sketch")


def replace_json_prompt_prefix(content: str, precise: bool) -> str:
    if not JSON_RE.search(content):
        raise RuntimeError("api2nl user prompt missing JSON graph")
    lead = (
        "I have this parameter-specific PyChrono graph for a bushing loaded by a hanging distance-linked weight. Write the user request it represents, preserving the 6x6 matrices, link visual, and no-vis force/deflection diagnostics."
        if precise
        else "I have this PyChrono graph for a cylinder on an elastic bushing loaded by a hanging block. What natural user request would lead to it?"
    )
    return lead + "\n\n```json\n" + clean_graph() + "\n```"


def think_block(family: str, strength: str) -> str:
    if family == "api2nl":
        action = (
            "Write a precise request preserving the fixed 0.5 m cube, blue cylinder, 50 kg green weight at `(0,-1,0.5)`, `ChLinkDistance`, bushing frame `(0,0.5,0)`, stiffness/damping constants, line visual, `dt=0.005`, and diagnostics."
            if strength == "precise"
            else "Write a natural request for a visible bushing-load demo with a real distance link and headless force/deflection checks."
        )
    elif family == "nl2api":
        action = "Return the JSON graph and a runnable PyChrono sketch that builds the cube, cylinder, weight, distance link, line visual, bushing matrices, and no-vis diagnostics."
    elif family == "repair":
        action = "Repair weak examples by restoring the real distance link, filled `ChMatrix66d` diagonals, line-visual updates, and bushing diagnostics."
    else:
        action = "Return complete runnable code while preserving the same bushing-distance-load model in viewer and `--no-vis` paths."

    steps = [
        "Use `ChSystemNSC` with gravity `(0,-9.81,0)` and create the fixed black support cube, dynamic blue cylinder, and 50 kg green hanging block.",
        "Connect the green block to the cylinder tip with a real `ChLinkDistance` initialized from the weight point `(0,0,0)` to cylinder point `(0,0,0.5)`.",
        "Attach a green `ChVisualShapeLine` and update it from `GetEndPoint1Abs()` and `GetEndPoint2Abs()` so the visual follows the real link.",
        "Create two `ChMatrix66d` matrices and fill diagonal rows 0-2 with translational `k=50000`, `c=1000`.",
        "Fill rows 3-5 with rotational `k=3000`, `c=20`, then initialize `ChLinkBushing` at frame `(0,0.5,0)`.",
        "Keep the visual bodies readable: black cube support, blue cylinder carried by the bushing, and green hanging load.",
        "In `--no-vis`, print `cylinder_pos`, `weight_y`, `link_distance`, `link_error`, `max_link_error`, `bushing_force`, `max_deflection`, and `expected_static_y`.",
        action,
    ]
    return "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"


def upgrade_record(record: dict[str, Any], sketch_code: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = json.loads(json.dumps(record, ensure_ascii=False))
    after = json.loads(json.dumps(record, ensure_ascii=False))
    meta = after.setdefault("metadata", {})
    family = meta["task_family"]
    strength = meta.get("prompt_strength", "mixed")
    user = after["messages"][0]["content"]
    assistant = after["messages"][1]["content"]

    if family == "api2nl":
        after["messages"][0]["content"] = replace_json_prompt_prefix(user, precise=strength == "precise")
        final = (
            "Write a PyChrono bushing-load demo with a fixed black `ChBodyEasyBox` cube of size 0.5 m, a dynamic blue `ChBodyEasyCylinder`, and a 50 kg green block initially at `(0,-1,0.5)`. Connect the block to the cylinder tip with a real `ChLinkDistance`, show that link with a green `ChVisualShapeLine` updated from the link endpoints, and connect the cube to the cylinder with `ChLinkBushing` at frame `(0,0.5,0)`. Fill diagonal `ChMatrix66d` stiffness/damping matrices with translational `k=50000`, `c=1000` and rotational `k=3000`, `c=20`, use `dt=0.005`, and make `--no-vis` print `cylinder_pos`, `weight_y`, `link_distance`, `link_error`, `max_link_error`, `bushing_force`, `max_deflection`, and `expected_static_y`."
            if strength == "precise"
            else "Can you make a PyChrono demo where a cylinder is flexibly mounted to a fixed cube by a six-DOF bushing, and a green hanging block pulls on the cylinder through a real distance link? I need the link line visible and a no-vis report for link error, bushing force, and deflection."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n" + final
    elif family == "nl2api":
        graph = graph_text_from(after, assistant)
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nAPI object graph:\n\n```json\n"
            + graph
            + "\n```\n\nRunnable PyChrono usage sketch:\n\n```python\n"
            + sketch_code
            + "\n```\n\nThe critical modeling distinction is that the green line visual follows a real `ChLinkDistance`. The bushing also needs filled 6x6 stiffness and damping diagonals before `ChLinkBushing.Initialize()`."
        )
    elif family == "nl2code":
        code = code_from(after)
        explanation = (
            "The `link_error` and `bushing_force` diagnostics check the two physical parts of the model: the distance link holds the hanging block to the cylinder tip, and the bushing matrix produces the elastic reaction and deflection."
        )
        after["messages"][1]["content"] = think_block(family, strength) + "\n\n```python\n" + code + "```\n\n" + explanation
    elif family == "repair":
        after["messages"][0]["content"] = (
            "A bushing demo has the cube, cylinder, and green block, but the green tether is only a drawing and the bushing matrices are still empty. What should I repair and verify?"
        )
        after["messages"][1]["content"] = (
            think_block(family, strength)
            + "\n\nTargeted repair:\n"
            + "- Replace any decorative tether with a real `ChLinkDistance` between the green block and the cylinder tip.\n"
            + "- Create stiffness and damping `ChMatrix66d` objects, then fill rows 0-2 with translational `50000` and `1000`.\n"
            + "- Fill rows 3-5 with rotational `3000` and `20` before calling `ChLinkBushing.Initialize(cube, cylinder, frame, stiffness, damping)`.\n"
            + "- Keep the `ChVisualShapeLine`, but update it each step from `GetEndPoint1Abs()` and `GetEndPoint2Abs()` of the actual distance link.\n"
            + "- Add `--no-vis` diagnostics for `link_error`, `max_link_error`, `bushing_force`, `cylinder_pos`, `max_deflection`, `weight_y`, and `expected_static_y`.\n"
            + "- Reject the repair if the block is only visually connected, the bushing matrices remain zero, or deflection/force are never reported."
        )
    else:
        raise RuntimeError(f"unexpected family {family} for {after['id']}")

    reasoning = meta.setdefault("reasoning_sft", {})
    reasoning["targeted_domain_bucket_v1_5"] = "bushing_flexible_joint"
    reasoning["targeted_rewrite_v1_5"] = True
    meta["source_file"] = "mbs/misc/link_bushing.py"
    meta["quality_tier"] = "manual_quality_v1_7_batch033"
    meta["manual_quality_v1_7"] = {
        "batch": "batch033_bushing_distance_load",
        "reviewer": "codex_self_judge",
        "issues_found": [
            "think blocks contained count-residue and unrelated subsystem wording",
            "NL2API records used placeholder graph code instead of a runnable bushing-load setup",
            "records did not sufficiently distinguish a real `ChLinkDistance` from a drawn tether",
            "repair guidance needed explicit `ChMatrix66d` diagonal fill and line-visual endpoint updates",
            "source path and reasoning bucket needed to match the local bushing demo",
        ],
        "fixes": [
            "rewrote all seven think blocks around `ChLinkBushing`, `ChMatrix66d`, `ChLinkDistance`, line visualization, and no-vis bushing/link diagnostics",
            "cleaned NL2API graphs to identify all three bodies, the distance link, bushing matrices, visual line, constants, and validation equations",
            "replaced NL2API placeholder sketches with runnable PyChrono code derived from the validated NL2Code demo",
            "made the repair record explicitly reject decorative tethers and zero bushing matrices",
            "preserved the two NL2Code runnable Python code hashes",
        ],
    }
    report = {
        "id": after["id"],
        "family": family,
        "assistant_hash_before": sha1(assistant),
        "assistant_hash_after": sha1(after["messages"][1]["content"]),
        "python_hashes_before": code_hashes(before),
        "python_hashes_after": code_hashes(after),
        "changed": before != after,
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
        "template_residue_mentions": sum(
            blob.count(pattern)
            for pattern in [
                "plus 1 more",
                "plus 2 more",
                "plus 3 more",
                "graph nodes should correspond",
                "implementation-only scaffolding",
                "vehicle subsystem",
                "chassis",
                "tires",
                "terrain",
                "powertrain",
                "path-following",
                "distance_range",
                "visible_box_from_graph",
            ]
        ),
        "placeholder_sketch_mentions": blob.count("body_from_graph") + blob.count("fixed_reference") + blob.count("distance_constraint_from_graph"),
        "wrong_source_mentions": blob.count("pychrono_demos/mbs/misc/link_bushing.py"),
        "wrong_domain_bucket_mentions": blob.count('"targeted_domain_bucket_v1_5": "vehicle"'),
        "bushing_mentions": blob.count("ChLinkBushing") + blob.count("bushing"),
        "matrix_mentions": blob.count("ChMatrix66d"),
        "distance_mentions": blob.count("ChLinkDistance") + blob.count("distance link"),
        "line_visual_mentions": blob.count("ChVisualShapeLine") + blob.count("line visual"),
        "endpoint_update_mentions": blob.count("GetEndPoint1Abs") + blob.count("GetEndPoint2Abs"),
        "link_error_mentions": blob.count("link_error"),
        "max_link_error_mentions": blob.count("max_link_error"),
        "bushing_force_mentions": blob.count("bushing_force"),
        "max_deflection_mentions": blob.count("max_deflection"),
        "expected_static_mentions": blob.count("expected_static_y"),
        "diagonal_mentions": blob.count("diagonal"),
        "zero_matrix_rejection_mentions": blob.count("zero bushing matrices") + blob.count("matrices remain zero"),
        "decorative_rejection_mentions": blob.count("decorative tether") + blob.count("only visually connected"),
        "source_path_mentions": blob.count("mbs/misc/link_bushing.py"),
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
        "template_residue_mentions": mix_summary["template_residue_mentions"] != 0,
        "placeholder_sketch_mentions": mix_summary["placeholder_sketch_mentions"] != 0,
        "wrong_source_mentions": mix_summary["wrong_source_mentions"] != 0,
        "wrong_domain_bucket_mentions": mix_summary["wrong_domain_bucket_mentions"] != 0,
        "bushing_mentions": mix_summary["bushing_mentions"] < 95,
        "matrix_mentions": mix_summary["matrix_mentions"] < 22,
        "distance_mentions": mix_summary["distance_mentions"] < 50,
        "line_visual_mentions": mix_summary["line_visual_mentions"] < 22,
        "endpoint_update_mentions": mix_summary["endpoint_update_mentions"] < 12,
        "link_error_mentions": mix_summary["link_error_mentions"] < 35,
        "max_link_error_mentions": mix_summary["max_link_error_mentions"] < 24,
        "bushing_force_mentions": mix_summary["bushing_force_mentions"] < 22,
        "max_deflection_mentions": mix_summary["max_deflection_mentions"] < 22,
        "expected_static_mentions": mix_summary["expected_static_mentions"] < 18,
        "diagonal_mentions": mix_summary["diagonal_mentions"] < 16,
        "zero_matrix_rejection_mentions": mix_summary["zero_matrix_rejection_mentions"] < 3,
        "decorative_rejection_mentions": mix_summary["decorative_rejection_mentions"] < 4,
        "source_path_mentions": mix_summary["source_path_mentions"] < 7,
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
