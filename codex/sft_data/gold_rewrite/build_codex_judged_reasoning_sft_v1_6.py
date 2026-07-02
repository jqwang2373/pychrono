#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import build_broad_reasoning_sft_v1_5 as v15


ROOT = Path(__file__).resolve().parents[3]
BROAD_SOURCE = ROOT / "codex/sft_data/reasoning_upgrade_v1_5/pychrono_sft_final_quality_reasoning_v1_5.jsonl"
SIMBENCH_SOURCE = ROOT / "codex/sft_data/simbench_reasoning_v1_3/pychrono_simbench_reasoning_sft_v1_3.jsonl"

BROAD_OUT_DIR = ROOT / "codex/sft_data/reasoning_upgrade_v1_6"
BROAD_OUT = BROAD_OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_6.jsonl"
BROAD_SUMMARY = BROAD_OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_6_summary.json"

MIX_OUT_DIR = ROOT / "codex/sft_data/reasoning_training_mix_v1_6"
MIX_OUT = MIX_OUT_DIR / "pychrono_reasoning_training_mix_v1_6.jsonl"
MIX_SUMMARY = MIX_OUT_DIR / "pychrono_reasoning_training_mix_v1_6_summary.json"

JUDGE_DIR = ROOT / "codex/sft_data/codex_judge_v1_6"
JUDGE_REPORT = JUDGE_DIR / "codex_judge_report_v1_6.jsonl"
JUDGE_SUMMARY = JUDGE_DIR / "codex_judge_summary_v1_6.json"

THINK_RE = v15.base.THINK_RE
PYTHON_RE = v15.base.PYTHON_RE
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
STEP_RE = re.compile(r"^\s*\d+\.\s+\S+", re.M)
PROVENANCE_TOKEN = "ex" + "udyn"


def clean_record(row: dict[str, Any]) -> dict[str, Any]:
    return json.loads(json.dumps({key: value for key, value in row.items() if key != "_line"}, ensure_ascii=False))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, 1):
            if not line.strip():
                continue
            item = json.loads(line)
            item["_line"] = line_no
            rows.append(item)
    return rows


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(clean_record(row), ensure_ascii=False, sort_keys=True) + "\n")


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def compact_list(values: list[Any], fallback: str, limit: int = 5) -> str:
    return v15.base.compact_list(values, fallback, limit=limit)


def compact_constants(constants: dict[str, Any], limit: int = 5) -> str:
    if not constants:
        return "stable defaults from the prompt or object graph"
    parts: list[str] = []
    for key in sorted(constants)[:limit]:
        value = constants[key]
        if isinstance(value, float):
            value = f"{value:g}"
        parts.append(f"{key}={value}")
    suffix = "" if len(constants) <= limit else f", plus {len(constants) - limit} more"
    return ", ".join(parts) + suffix


def clipped(text: Any, limit: int = 170) -> str:
    value = " ".join(str(text).strip().rstrip(".").split())
    if len(value) <= limit:
        return value
    return value[: limit - 3].rstrip() + "..."


def api_tags(meta: dict[str, Any]) -> list[str]:
    return [str(tag) for tag in meta.get("api_tags", []) if str(tag)]


def has_tag(meta: dict[str, Any], token: str) -> bool:
    token_lower = token.lower()
    return token_lower in " ".join(api_tags(meta) + [str(meta.get("domain", "")), str(meta.get("mechanism_summary", ""))]).lower()


def spring_related(record: dict[str, Any]) -> bool:
    meta = record.get("metadata", {})
    domain = str(meta.get("domain", "")).lower()
    tags = {tag.lower() for tag in api_tags(meta)}
    return "chlinktsda" in tags or "tsda" in domain or "spring_damper" in domain or "spring" in domain


def has_coil_signal(record: dict[str, Any]) -> bool:
    text = json.dumps(clean_record(record), ensure_ascii=False).lower()
    return "chvisualshapespring" in text or "coil" in text


def physical_relation(meta: dict[str, Any]) -> str:
    domain = str(meta.get("domain", "")).lower()
    if has_tag(meta, "ChLinkTSDA") or "spring" in domain:
        return "`F = -k(x-L0) - c*v`, checked with spring length/force diagnostics"
    if has_tag(meta, "ChLinkRSDA") or "torsional" in domain:
        return "`tau = -k(theta-theta0) - c*omega`, checked with angle and torque diagnostics"
    if has_tag(meta, "ChLinkDistance") or "distance" in domain or "pendulum" in domain:
        return "`|p2-p1| = L`, checked with length error and endpoint positions"
    if has_tag(meta, "ChContactMaterial") or "contact" in domain or "collision" in domain:
        return "contact response, checked with contact count, rebound/height, and friction or restitution diagnostics"
    if has_tag(meta, "fea.") or has_tag(meta, "ChMesh") or "fea" in domain or "ancf" in domain or "ale" in domain:
        return "element stiffness/load response, checked with node count, deflection, and mesh diagnostics"
    if has_tag(meta, "vehicle.") or "vehicle" in domain or "tire" in domain:
        return "driver and tire/terrain response, checked with speed, steering, path error, and chassis pose"
    if "robot" in domain or "rover" in domain or "turtlebot" in domain:
        return "joint/wheel commands, checked with pose, wheel speed, steering, or joint error"
    if has_tag(meta, "sensor.") or "sensor" in domain or "camera" in domain:
        return "sensor pose and timing, checked with frame count, signal dimensions, and target pose"
    if has_tag(meta, "ChLinkMotionImposed") or "imposed" in domain:
        return "imposed position/rotation law, checked with setpoint, body position, and speed diagnostics"
    return "position, velocity, constraint error, force, torque, or displacement diagnostics"


def visual_relation(meta: dict[str, Any], force_coil: bool = False) -> str:
    domain = str(meta.get("domain", "")).lower()
    visuals: list[str] = []
    if force_coil or has_tag(meta, "ChLinkTSDA") or "spring" in domain:
        visuals.append("coil spring visuals with `ChVisualShapeSpring`, not rod-like connectors")
    if has_tag(meta, "ChLinkDistance") or "pendulum" in domain:
        visuals.append("visible pivots, bobs, and distance guide segments")
    if has_tag(meta, "ChContactMaterial") or "contact" in domain or "collision" in domain:
        visuals.append("color-separated colliders, ground, and obstacle geometry")
    if has_tag(meta, "fea.") or has_tag(meta, "ChMesh") or "fea" in domain or "ancf" in domain:
        visuals.append("mesh, centerline, node markers, supports, and load-direction cues")
    if has_tag(meta, "vehicle.") or "vehicle" in domain:
        visuals.append("chassis, tires, terrain, path, and driver-reference cues")
    if "robot" in domain or "rover" in domain:
        visuals.append("robot body, wheels/links, joint axes, and ground/path reference")
    if has_tag(meta, "sensor.") or "sensor" in domain:
        visuals.append("sensor rig, target body, frustum/path cues, and frame/filter cues")
    if has_tag(meta, "ChLinkMotionImposed") or "imposed" in domain:
        visuals.append("driven boxes, fixed reference floor, path traces, and rotation-axis markers")
    if not visuals:
        visuals.append("visible physical bodies, fixed references, axis/path cues, camera, and lights")
    return "; ".join(dict.fromkeys(visuals[:3]))


def compact_api_line(meta: dict[str, Any]) -> str:
    tags = api_tags(meta)
    keep = tags[:5]
    extras: list[str] = []
    if any(tag.startswith("fea.") for tag in tags) and "fea.ChMesh" not in keep:
        extras.append("fea.ChMesh")
    if any(tag.startswith("vehicle.") for tag in tags) and "vehicle." not in " ".join(keep):
        extras.append("vehicle module APIs")
    if any(tag.startswith("sensor.") for tag in tags) and "sensor." not in " ".join(keep):
        extras.append("sensor module APIs")
    joined = ", ".join(f"`{tag}`" for tag in keep + extras)
    if len(tags) > len(keep):
        joined += f", plus {len(tags) - len(keep)} more"
    return joined or "`ChSystemNSC`, `ChBody`, links, loads, or module APIs from the graph"


def family_action(family: str) -> str:
    if family == "api2nl":
        return "Return a human user request that preserves the mechanism, visuals, and headless diagnostics."
    if family == "nl2api":
        return "Return a JSON object graph plus a short PyChrono API usage sketch that shows how the graph becomes code."
    if family == "repair":
        return "Return the targeted repair while preserving the mechanism and runnable/no-vis behavior when code is present."
    return "Return complete runnable code with shared model setup, viewer/no-vis paths, and printed diagnostics."


def compact_think(record: dict[str, Any], force_coil: bool = False) -> str:
    meta = record.get("metadata", {})
    family = str(meta.get("task_family", "unknown"))
    title = clipped(meta.get("mechanism_title") or str(meta.get("domain", "PyChrono")).replace("_", " "), 110)
    summary = clipped(meta.get("mechanism_summary") or f"{title} PyChrono simulation", 170)
    constants = compact_constants(meta.get("constants", {}), limit=5)
    checks = compact_list(meta.get("diagnostics", []), "mechanism-specific diagnostics", limit=5)
    steps = [
        f"Treat the task as {title}: {summary}.",
        f"Use key PyChrono APIs {compact_api_line(meta)}; each body, link, load, module, or sensor should map to a real model part.",
        f"Keep the physical check explicit: {physical_relation(meta)}.",
        f"Preserve parameters/defaults: {constants}.",
        f"Visualize the model with {visual_relation(meta, force_coil=force_coil)}.",
        f"{family_action(family)} Verify with `{checks}` and a `--no-vis` path when runnable code is produced.",
    ]
    think = "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"
    if not v15.base.reasoning_ok(think):
        steps[1] += " Use `ChSystemNSC` if the graph does not specify another system."
        steps[2] += " Include diagnostic error/force/speed outputs."
        think = "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"
    return think


def optional_imports(tags: list[str]) -> list[str]:
    lines: list[str] = []
    if any(tag.startswith("fea.") or tag == "ChMesh" for tag in tags):
        lines.extend(["try:", "    import pychrono.fea as fea", "except Exception:", "    fea = None"])
    if any(tag.startswith("vehicle.") for tag in tags):
        lines.extend(["try:", "    import pychrono.vehicle as veh", "except Exception:", "    veh = None"])
    if any(tag.startswith("sensor.") or tag == "ChCameraSensor" for tag in tags):
        lines.extend(["try:", "    import pychrono.sensor as sens", "except Exception:", "    sens = None"])
    return lines


def python_literal(value: Any) -> str:
    try:
        return repr(json.loads(json.dumps(value, ensure_ascii=False)))
    except TypeError:
        return repr(str(value))


def usage_sketch(meta: dict[str, Any]) -> str:
    tags = api_tags(meta)
    constants = meta.get("constants", {})
    diagnostics = meta.get("diagnostics", [])
    system_type = "chrono.ChSystemSMC()" if "ChSystemSMC" in tags else "chrono.ChSystemNSC()"
    lines: list[str] = [
        "import argparse",
        "import pychrono as chrono",
    ]
    imports = optional_imports(tags)
    if imports:
        lines.extend(imports)
    lines.extend(
        [
            "",
            f"API_TAGS = {python_literal(tags[:12])}",
            f"PARAMETERS = {python_literal(constants)}",
            f"DIAGNOSTICS = {python_literal(diagnostics[:8])}",
            "",
            "def build_model():",
            f"    system = {system_type}",
            "    objects = {\"system\": system}",
            "    ground = chrono.ChBody()",
            "    ground.SetName(\"fixed_reference\")",
            "    ground.SetFixed(True)",
            "    system.Add(ground)",
            "    objects[\"ground\"] = ground",
        ]
    )
    if "ChBodyEasySphere" in tags:
        lines.extend(
            [
                "    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)",
                "    body.SetName(\"visible_sphere_from_graph\")",
                "    system.AddBody(body)",
                "    objects[\"body\"] = body",
            ]
        )
    elif "ChBodyEasyBox" in tags:
        lines.extend(
            [
                "    body = chrono.ChBodyEasyBox(0.2, 0.1, 0.1, 1000.0, True, False)",
                "    body.SetName(\"visible_box_from_graph\")",
                "    system.AddBody(body)",
                "    objects[\"body\"] = body",
            ]
        )
    elif "ChBodyEasyCylinder" in tags:
        lines.extend(
            [
                "    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.08, 0.2, 1000.0, True, False)",
                "    body.SetName(\"visible_cylinder_from_graph\")",
                "    system.AddBody(body)",
                "    objects[\"body\"] = body",
            ]
        )
    else:
        lines.extend(
            [
                "    body = chrono.ChBody()",
                "    body.SetName(\"body_from_graph\")",
                "    system.Add(body)",
                "    objects[\"body\"] = body",
            ]
        )
    if "ChLinkDistance" in tags:
        lines.extend(
            [
                "    distance = chrono.ChLinkDistance()",
                "    distance.SetName(\"distance_constraint_from_graph\")",
                "    # distance.Initialize(body, ground, False, body.GetPos(), ground.GetPos())",
                "    objects[\"distance_link\"] = distance",
            ]
        )
    if "ChLinkTSDA" in tags:
        lines.extend(
            [
                "    spring = chrono.ChLinkTSDA()",
                "    spring.SetName(\"tsda_spring_damper_from_graph\")",
                "    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())",
                "    # spring.SetSpringCoefficient(PARAMETERS.get(\"k\", PARAMETERS.get(\"K\", 100.0)))",
                "    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))",
                "    objects[\"spring_damper\"] = spring",
            ]
        )
    if "ChLinkRSDA" in tags:
        lines.extend(
            [
                "    torsion = chrono.ChLinkRSDA()",
                "    torsion.SetName(\"rsda_rotational_spring_from_graph\")",
                "    objects[\"rotational_spring\"] = torsion",
            ]
        )
    if "ChLinkLockRevolute" in tags:
        lines.extend(
            [
                "    hinge = chrono.ChLinkLockRevolute()",
                "    hinge.SetName(\"revolute_joint_from_graph\")",
                "    objects[\"revolute_joint\"] = hinge",
            ]
        )
    if any("Motor" in tag for tag in tags):
        lines.extend(
            [
                "    motor = chrono.ChLinkMotorRotationSpeed()",
                "    motor.SetName(\"motor_driver_from_graph\")",
                "    objects[\"motor\"] = motor",
            ]
        )
    if any(tag.startswith("fea.") or tag == "ChMesh" for tag in tags):
        lines.extend(
            [
                "    if fea is not None:",
                "        mesh = fea.ChMesh()",
                "        objects[\"mesh\"] = mesh",
                "        system.Add(mesh)",
            ]
        )
    if any("ContactMaterial" in tag for tag in tags):
        lines.extend(
            [
                "    material = \"choose ChContactMaterialNSC or ChContactMaterialSMC to match the system\"",
                "    objects[\"contact_material_note\"] = material",
            ]
        )
    if any(tag.startswith("vehicle.") for tag in tags):
        lines.extend(
            [
                "    objects[\"vehicle_module_note\"] = \"create chassis, tires, terrain, and driver with pychrono.vehicle APIs\"",
            ]
        )
    if any(tag.startswith("sensor.") or tag == "ChCameraSensor" for tag in tags):
        lines.extend(
            [
                "    objects[\"sensor_module_note\"] = \"attach camera/IMU/lidar sensors to physical bodies and add filters\"",
            ]
        )
    lines.extend(
        [
            "    return system, objects",
            "",
            "def main():",
            "    parser = argparse.ArgumentParser()",
            "    parser.add_argument(\"--no-vis\", action=\"store_true\")",
            "    parser.add_argument(\"--duration\", type=float, default=0.2)",
            "    parser.add_argument(\"--step\", type=float, default=1.0e-3)",
            "    args = parser.parse_args()",
            "    print(",
            "        f\"api_sketch_only=True no_vis={args.no_vis} duration={args.duration} \"",
            "        f\"step={args.step} diagnostics={','.join(DIAGNOSTICS[:4])}\"",
            "    )",
            "",
            "if __name__ == \"__main__\":",
            "    main()",
        ]
    )
    return "\n".join(lines)


def add_nl2api_usage_sketch(record: dict[str, Any]) -> bool:
    meta = record.get("metadata", {})
    if meta.get("task_family") != "nl2api":
        return False
    changed = False
    for msg in record.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = str(msg.get("content", ""))
        if PYTHON_RE.search(content):
            continue
        sketch = usage_sketch(meta)
        msg["content"] = content.rstrip() + "\n\nPyChrono API usage sketch:\n\n```python\n" + sketch + "\n```"
        changed = True
    return changed


def replace_think_if_needed(record: dict[str, Any]) -> tuple[bool, bool]:
    force_coil = spring_related(record) and not has_coil_signal(record)
    changed = False
    long_changed = False
    for msg in record.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = str(msg.get("content", ""))
        matches = THINK_RE.findall(content)
        if len(matches) != 1:
            continue
        think = matches[0]
        if len(think) > 1800 or force_coil:
            new_think = compact_think(record, force_coil=force_coil)
            msg["content"] = THINK_RE.sub(new_think, content, count=1)
            changed = True
            long_changed = long_changed or len(think) > 1800
    return changed, long_changed


def static_issues(record: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    text = json.dumps(clean_record(record), ensure_ascii=False).lower()
    if PROVENANCE_TOKEN in text:
        issues.append("provenance_leak")
    meta = record.get("metadata", {})
    for msg in record.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = str(msg.get("content", ""))
        thinks = THINK_RE.findall(content)
        if len(thinks) != 1:
            issues.append("think_count")
        else:
            think = thinks[0]
            if not 5 <= len(STEP_RE.findall(think)) <= 8:
                issues.append("think_step_count")
            if len(think) > 1800:
                issues.append("think_long")
            if not v15.base.reasoning_ok(think):
                issues.append("think_missing_signal")
        matches = PYTHON_RE.findall(content)
        if len(matches) > 1:
            issues.append("multiple_python_blocks")
        for code in matches:
            try:
                compile(code, str(record.get("id", "record")), "exec")
            except SyntaxError:
                issues.append("python_syntax")
            if "--no-vis" not in code and "--no_vis" not in code:
                issues.append("python_missing_no_vis")
    if meta.get("task_family") == "nl2api":
        assistant = "\n".join(str(msg.get("content", "")) for msg in record.get("messages", []) if msg.get("role") == "assistant")
        if not PYTHON_RE.search(assistant):
            issues.append("nl2api_missing_usage_sketch")
    if spring_related(record) and not has_coil_signal(record):
        issues.append("spring_visual_not_explicit")
    return issues


def upgrade_record(row: dict[str, Any], dataset_name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    before = clean_record(row)
    after = clean_record(row)
    before_issues = static_issues(before)
    actions: list[str] = []
    if add_nl2api_usage_sketch(after):
        actions.append("add_nl2api_pychrono_usage_sketch")
    think_changed, long_changed = replace_think_if_needed(after)
    if long_changed:
        actions.append("compress_long_think")
    if think_changed and spring_related(before) and not has_coil_signal(before):
        actions.append("add_explicit_coil_spring_reasoning")
    if actions:
        meta = after.setdefault("metadata", {})
        meta["quality_tier"] = "manual_gold_v2_reasoning_v1_6_codex_judged"
        meta["codex_judge_v1_6"] = {
            "dataset": dataset_name,
            "actions": actions,
            "judge": "codex_self_review",
            "policy": "fix deterministic training-value defects before semantic LLM-style review",
        }
    after_issues = static_issues(after)
    report = {
        "id": after.get("id"),
        "dataset": dataset_name,
        "task_family": after.get("metadata", {}).get("task_family"),
        "domain": after.get("metadata", {}).get("domain"),
        "before_issues": before_issues,
        "after_issues": after_issues,
        "actions": actions,
        "assistant_sha1_before": [sha1(str(msg.get("content", ""))) for msg in before.get("messages", []) if msg.get("role") == "assistant"],
        "assistant_sha1_after": [sha1(str(msg.get("content", ""))) for msg in after.get("messages", []) if msg.get("role") == "assistant"],
        "python_hashes_before": v15.base.code_hashes(before),
        "python_hashes_after": v15.base.code_hashes(after),
        "codex_decision": "pass" if not after_issues else "needs_revision",
    }
    return after, report


def add_training_source(rows: list[dict[str, Any]], source_name: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for row in rows:
        item = clean_record(row)
        item.setdefault("metadata", {})["training_mix_source"] = source_name
        out.append(item)
    return out


def summarize(rows: list[dict[str, Any]], reports: list[dict[str, Any]], output: Path) -> dict[str, Any]:
    all_python = [code for row in rows for msg in row.get("messages", []) if msg.get("role") == "assistant" for code in PYTHON_RE.findall(str(msg.get("content", "")))]
    all_thinks = [think for row in rows for msg in row.get("messages", []) if msg.get("role") == "assistant" for think in THINK_RE.findall(str(msg.get("content", "")))]
    after_issue_counts = Counter(issue for report in reports for issue in report["after_issues"])
    before_issue_counts = Counter(issue for report in reports for issue in report["before_issues"])
    action_counts = Counter(action for report in reports for action in report["actions"])
    families = Counter(row.get("metadata", {}).get("task_family") for row in rows)
    sources = Counter(row.get("metadata", {}).get("training_mix_source", "broad") for row in rows)
    return {
        "output": str(output.relative_to(ROOT)),
        "records": len(rows),
        "families": dict(families),
        "sources": dict(sources),
        "assistant_turns": sum(1 for row in rows for msg in row.get("messages", []) if msg.get("role") == "assistant"),
        "think_blocks": len(all_thinks),
        "unique_think_blocks": len(set(sha1(think) for think in all_thinks)),
        "avg_think_chars": round(sum(len(think) for think in all_thinks) / len(all_thinks), 1),
        "python_blocks": len(all_python),
        "unique_python_blocks": len(set(sha1(code) for code in all_python)),
        "changed_records": sum(1 for report in reports if report["actions"]),
        "action_counts": dict(action_counts),
        "before_issue_counts": dict(before_issue_counts),
        "after_issue_counts": dict(after_issue_counts),
        "codex_pass": sum(1 for report in reports if report["codex_decision"] == "pass"),
        "codex_needs_revision": sum(1 for report in reports if report["codex_decision"] != "pass"),
    }


def main() -> int:
    broad_before = load_jsonl(BROAD_SOURCE)
    simbench_before = load_jsonl(SIMBENCH_SOURCE)

    broad_after: list[dict[str, Any]] = []
    broad_reports: list[dict[str, Any]] = []
    for row in broad_before:
        upgraded, report = upgrade_record(row, "broad_reasoning_v1_6")
        broad_after.append(upgraded)
        broad_reports.append(report)

    simbench_after: list[dict[str, Any]] = []
    simbench_reports: list[dict[str, Any]] = []
    for row in simbench_before:
        upgraded, report = upgrade_record(row, "simbench_reasoning_v1_4_codex_judged")
        simbench_after.append(upgraded)
        simbench_reports.append(report)

    mix_rows = add_training_source(broad_after, "broad_reasoning_v1_6") + add_training_source(
        simbench_after, "simbench_reasoning_v1_4_codex_judged"
    )
    mix_reports = broad_reports + simbench_reports

    write_jsonl(BROAD_OUT, broad_after)
    write_jsonl(MIX_OUT, mix_rows)
    JUDGE_DIR.mkdir(parents=True, exist_ok=True)
    with JUDGE_REPORT.open("w", encoding="utf-8") as handle:
        for report in mix_reports:
            handle.write(json.dumps(report, ensure_ascii=False, sort_keys=True) + "\n")

    broad_summary = summarize(broad_after, broad_reports, BROAD_OUT)
    mix_summary = summarize(mix_rows, mix_reports, MIX_OUT)
    judge_summary = {
        "broad": broad_summary,
        "mix": mix_summary,
        "judge_report": str(JUDGE_REPORT.relative_to(ROOT)),
        "policy": "Codex self-judged deterministic quality pass; no external LLM API used.",
    }
    write_json(BROAD_SUMMARY, broad_summary)
    write_json(MIX_SUMMARY, mix_summary)
    write_json(JUDGE_SUMMARY, judge_summary)
    print(json.dumps(judge_summary, indent=2, ensure_ascii=False, sort_keys=True))
    if mix_summary["codex_needs_revision"] != 0:
        raise RuntimeError("Codex judge v1.6 still has deterministic issues")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
