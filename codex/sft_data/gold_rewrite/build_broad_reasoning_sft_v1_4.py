#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "codex/sft_data/pychrono_sft_final_quality.jsonl"
OUT_DIR = ROOT / "codex/sft_data/reasoning_upgrade_v1_4"
OUT_JSONL = OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_4.jsonl"
SUMMARY = OUT_DIR / "pychrono_sft_final_quality_reasoning_v1_4_summary.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"

THINK_API_RE = re.compile(
    r"`?Ch(?:System|Body|Link|Visual|Load|Shaft|Mesh|Camera|Contact|Vehicle|Robot)\w*`?|"
    r"`?fea\.|`?vehicle\.|`?sensor\.|`?DoStepDynamics|`?argparse",
    re.I,
)
THINK_PHYSICS_RE = re.compile(
    r"physics|physical|force|torque|constraint|joint|spring|damper|contact|mass|body|mesh|beam|"
    r"stiffness|damping|gravity|velocity|displacement|deflection|wheel|shaft|sensor",
    re.I,
)
THINK_CHECK_RE = re.compile(
    r"F\s*=|tau\s*=|I\*alpha|x\s*=|v\s*=|\|p2-p1\||theta|L0|diagnostic|error|force|torque|angle|speed|"
    r"displacement|deflection|contact count|spring length|headless|no-vis|score",
    re.I,
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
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


def code_hashes(record: dict[str, Any]) -> list[str]:
    hashes = []
    for msg in record.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        for code in PYTHON_RE.findall(msg.get("content", "")):
            hashes.append(hashlib.sha1(code.encode("utf-8")).hexdigest())
    return hashes


def reasoning_ok(think: str) -> bool:
    return bool(THINK_API_RE.search(think) and THINK_PHYSICS_RE.search(think) and THINK_CHECK_RE.search(think))


def compact_constants(constants: dict[str, Any]) -> str:
    if not constants:
        return "the constants requested by the prompt or stable defaults when the prompt is weak"
    parts = []
    for key in sorted(constants)[:6]:
        value = constants[key]
        if isinstance(value, float):
            value = f"{value:g}"
        parts.append(f"{key}={value}")
    suffix = "" if len(constants) <= 6 else f", plus {len(constants) - 6} more"
    return ", ".join(parts) + suffix


def compact_list(values: list[Any], fallback: str, limit: int = 5) -> str:
    cleaned = [str(value) for value in values if str(value)]
    if not cleaned:
        return fallback
    suffix = "" if len(cleaned) <= limit else f", plus {len(cleaned) - limit} more"
    return ", ".join(cleaned[:limit]) + suffix


def clean_sentence(text: str) -> str:
    return " ".join(str(text).strip().rstrip(".").split())


def base_visual_profile(domain: str, haystack_lower: str, has) -> str:
    visual_parts: list[str] = []

    if any(word in haystack_lower for word in ["slider-crank", "slider crank", "piston", "crank"]):
        visual_parts.append("colored crank, rod, piston, pin markers, and a guide rail")
    if "gear" in domain or "gear" in haystack_lower:
        visual_parts.append("colored gear cylinders/discs, carrier arms, shafts, and axis cues")
    if "shaft" in domain or "shaft" in haystack_lower:
        visual_parts.append("slender shaft cylinders, flywheel/disc markers, and rotation-axis cues")
    if "gyro" in domain or "rotor" in domain or "spinning" in domain or "gyro" in haystack_lower or "rotor" in haystack_lower:
        visual_parts.append("colored spinning body with axis triads and angular-rate reference markers")
    if "mass point" in haystack_lower or "free mass" in haystack_lower or domain in {"rigid_body", "planar_mass_point_2d", "prismatic_mass_1d"}:
        visual_parts.append("colored mass markers with rails, axes, or fixed reference geometry")
    if "prismatic" in domain or "slider" in haystack_lower:
        visual_parts.append("slider blocks, guide rails, travel stops, and actuator/force direction cues")
    if "joint_limits" in domain or "limit" in haystack_lower:
        visual_parts.append("joint bodies with visible limit stops and angle/position reference markers")
    if "coordinate" in domain:
        visual_parts.append("coordinate-axis markers and gauge-like cues for the driven coordinate")
    if "earthquake" in domain or "shaker" in domain or "brick" in domain or "stack" in haystack_lower:
        visual_parts.append("stacked blocks or bricks on a moving base with shake-direction and displacement cues")
    if "pendulum" in domain or "pendulum" in haystack_lower:
        visual_parts.append("visible pivots, bobs, links, and motion-plane reference cues")
    if "bushing" in domain or "bushing" in haystack_lower:
        visual_parts.append("separate frame/body markers with offset axes showing bushing deflection")
    if "vehicle" in domain or "vehicle" in haystack_lower or has("vehicle."):
        visual_parts.append("vehicle chassis, tire, terrain, path, and driver-reference cues")
    if "robot" in domain or "robot" in haystack_lower:
        visual_parts.append("robot chassis, wheels or links, joint/steering cues, and ground reference")
    if "sensor" in domain or "camera" in haystack_lower or has("sensor.") or has("ChCameraSensor"):
        visual_parts.append("sensor/camera rig, target body, path, and frame/filter cues")
    if "contact" in domain or has("ChContactMaterial"):
        visual_parts.append("colored colliding shapes and readable ground/obstacle geometry")
    if "fea" in domain or "ancf" in domain or "ale" in domain or has("fea.") or has("ChMesh"):
        visual_parts.append("mesh or centerline assets that show the deformable shape")
    if "test_suite" in domain or "catalog" in haystack_lower:
        visual_parts.append("compact reference bodies and labels that make the catalog/check scene readable")
    if "force" in domain or "load" in domain or has("ChLoad"):
        visual_parts.append("loaded body markers plus axis or force-direction reference geometry")
    if has("ChVisualShapeLine") or has("ChVisualShapeSegment"):
        visual_parts.append("line/segment traces for paths, guides, constraints, or centerlines")
    if has("ChBodyEasyCylinder") and not any("cylinder" in part or "disc" in part for part in visual_parts):
        visual_parts.append("colored cylinders/discs with clear axis orientation")
    if has("ChBodyEasySphere") and has("ChBodyEasyBox") and not visual_parts:
        visual_parts.append("colored spheres with box/rail/base references for scale and motion")
    if has("ChBodyEasyBox") and not visual_parts:
        visual_parts.append("colored box bodies with fixed base or axis references")

    return "; ".join(dict.fromkeys(visual_parts))


def api_profile(meta: dict[str, Any], text: str) -> tuple[str, str, str, str]:
    domain = str(meta.get("domain", "")).lower()
    tags = [str(tag) for tag in meta.get("api_tags", [])]
    haystack = " ".join(tags + [domain, text])
    haystack_lower = haystack.lower()

    api_bits: list[str] = []
    equations: list[str] = []
    diagnostics: list[str] = []
    visuals: list[str] = []

    def has(name: str) -> bool:
        return name.lower() in haystack_lower

    base_visual = base_visual_profile(domain, haystack_lower, has)
    if base_visual:
        visuals.extend(base_visual.split("; "))

    for tag in tags:
        if tag.startswith("Ch") and len(api_bits) < 4:
            api_bits.append(f"`{tag}`")
        elif tag.startswith("fea.") and len(api_bits) < 4:
            api_bits.append(f"`{tag}`")
        elif tag.startswith("vehicle.") and len(api_bits) < 4:
            api_bits.append(f"`{tag}`")
        elif tag.startswith("sensor.") and len(api_bits) < 4:
            api_bits.append(f"`{tag}`")

    if has("ChLinkTSDA") or "spring_damper" in domain or "tsda" in domain:
        api_bits.append("`ChLinkTSDA` for translational spring-damper force")
        equations.append("`F = -k(x-L0) - c*v`")
        diagnostics.append("spring length, stretch, and spring_force")
        visuals.append("a `ChVisualShapeSpring` coil rather than a rod")
    if has("ChLinkRSDA") or "torsional" in domain or "rotational_spring" in domain:
        api_bits.append("`ChLinkRSDA` or a rotational spring link")
        equations.append("`tau = -k(theta-theta0) - c*omega`")
        diagnostics.append("joint angle, angular speed, and torque")
        visuals.append("visible arms or hubs so angular motion is readable")
    if has("ChLinkDistance") or "distance" in domain:
        api_bits.append("`ChLinkDistance` for fixed-length constraints")
        equations.append("`|p2-p1| = L`")
        diagnostics.append("distance error and distance_range")
        if has("ChBodyEasySphere") or has("ChVisualShapeSegment"):
            visuals.append("visible anchor markers, bobs, and distance guide segments")
    if has("ChLinkLockRevolute") or "revolute" in domain:
        api_bits.append("`ChLinkLockRevolute` for hinge constraints")
        equations.append("hinge motion is checked through `theta` or endpoint trajectory")
        diagnostics.append("joint angle, endpoint position, or length error")
        visuals.append("hinge-axis markers at each revolute joint")
    if has("ChLinkMotor") or "motor" in domain or "driver" in haystack_lower:
        api_bits.append("`ChLinkMotor` with a Chrono function object")
        equations.append("prescribed driver position/speed is the reference trajectory")
        diagnostics.append("driver position, speed, and follow error")
    if "fea" in domain or "ancf" in domain or "ale" in domain or has("fea.") or has("ChMesh"):
        api_bits.append("`fea.ChMesh` with beam/cable/shell elements")
        equations.append("element stiffness maps nodal displacement to internal force")
        diagnostics.append("tip displacement, nodal deflection, or element count")
        visuals.append("mesh assets that show the deformable shape")
    if "ale" in domain:
        api_bits.append("Chrono bodies and line/segment visuals for ALE replay state")
        equations.append("ALE material-coordinate phase is checked through marker position and replay diagnostics")
        diagnostics.append("phase, node/element counts, material coordinate, and replay error")
        visuals.append("visible cable/beam path markers and material-flow cues")
    if "vehicle" in domain or has("vehicle."):
        api_bits.append("`vehicle.` APIs for chassis, tires, terrain, and driver")
        equations.append("vehicle state follows tire/terrain forces and driver inputs")
        diagnostics.append("speed, steering, path error, tire choice, or chassis pose")
    if "robot" in domain or "robot" in haystack_lower:
        api_bits.append("`ChBody`/robot assembly APIs for links, wheels, and actuators")
        equations.append("wheel or joint commands produce robot pose and velocity changes")
        diagnostics.append("robot pose, wheel speed, steering, or joint command")
    if "sensor" in domain or has("sensor.") or has("ChCameraSensor"):
        api_bits.append("`sensor.` APIs and `ChCameraSensor`-style pipelines")
        equations.append("sensor frame output follows camera pose and filter timing")
        diagnostics.append("frame count, camera pose, or filter output dimensions")
    if "contact" in domain or has("ChContactMaterial"):
        api_bits.append("`ChContactMaterial` and collision shapes")
        equations.append("normal/friction impulses come from Chrono contact resolution")
        diagnostics.append("contact count, rebound speed, height, or restitution response")
        visuals.append("colored colliding shapes and readable ground/obstacle geometry")
    if has("ChShaft") or "shaft" in domain:
        api_bits.append("`ChShaft` and shaft-link APIs")
        equations.append("`I*alpha = tau` for 1D rotational dynamics")
        diagnostics.append("shaft angle, angular speed, and torque")
    if has("ChLoad") or "force" in domain or "load" in domain:
        api_bits.append("`ChLoadContainer`/`ChLoadBodyForce` for applied loads")
        equations.append("`F = m*a` or applied load versus displacement")
        diagnostics.append("applied force, acceleration, displacement, and error")

    if not api_bits:
        api_bits.append("`ChSystemNSC`/`ChSystemSMC`, `ChBody`, links, loads, or module APIs selected by the object graph")
    if not equations:
        equations.append("state is verified through position, velocity, constraint error, force, torque, or displacement diagnostics")
    if not diagnostics:
        diagnostics.append(compact_list(meta.get("diagnostics", []), "model-specific headless diagnostics"))
    if not visuals:
        if has("ChVisualShapeSpring"):
            visuals.append("coil spring visuals plus colored body shapes")
        elif has("ChVisual") or "visual" in haystack_lower:
            visuals.append("colored bodies with fixed reference geometry and camera/lights for inspection")
        else:
            visuals.append("body visualization, camera framing, and lights when a viewer is present")

    diagnostics_from_meta = compact_list(meta.get("diagnostics", []), "")
    if diagnostics_from_meta:
        diagnostics.insert(0, diagnostics_from_meta)

    apis = "; ".join(dict.fromkeys(api_bits))
    relation = "; ".join(dict.fromkeys(equations))
    checks = "; ".join(dict.fromkeys(diagnostics))
    visual = "; ".join(list(dict.fromkeys(visuals))[:3])
    return apis, relation, checks, visual


def build_steps(record: dict[str, Any], assistant_content: str) -> list[str]:
    meta = record.get("metadata", {})
    family = str(meta.get("task_family", "unknown"))
    strength = str(meta.get("prompt_strength", "mixed"))
    domain = str(meta.get("domain", "PyChrono")).replace("_", " ")
    title = clean_sentence(meta.get("mechanism_title") or domain)
    summary = clean_sentence(meta.get("mechanism_summary") or f"a {domain} PyChrono simulation")
    constants = compact_constants(meta.get("constants", {}))
    profile_text = " ".join(
        [
            title,
            summary,
            domain,
            compact_list(meta.get("diagnostics", []), ""),
            " ".join(str(tag) for tag in meta.get("api_tags", [])),
        ]
    )
    apis, relation, checks, visual = api_profile(meta, profile_text)

    if family == "api2nl":
        return [
            f"Read the API/object graph as {title}: {summary}.",
            f"Use the API evidence {apis} to infer the user-facing mechanism while hiding implementation-only scaffolding.",
            f"Preserve the physical relation/check: {relation}; the request should ask for the same mechanism, not a generic animation.",
            f"Carry over important constants or assumptions: {constants}.",
            f"Ask for visualization that matches the model: {visual}.",
            f"Ask for headless diagnostics such as {checks} so the generated code can be scored without opening a viewer.",
        ]
    if family == "nl2api":
        if strength == "weak":
            parameter_step = f"Because this is a weak request, make stable assumptions explicit in the graph: {constants}."
        elif strength == "precise":
            parameter_step = f"Because this is a precise request, preserve the specified parameter values in the graph: {constants}."
        else:
            parameter_step = f"Use the mixed repair/specification context to keep parameters aligned: {constants}."
        return [
            f"Parse the user request as {title}: {summary}.",
            f"Map the request to a PyChrono object graph around {apis}; graph nodes should correspond to simulated bodies, links, loads, modules, or sensors.",
            f"Encode the governing relation/check as {relation}.",
            parameter_step,
            f"Include visualization requirements in the graph: {visual}.",
            f"Include a verification plan with {checks}, plus `--no-vis` style diagnostics when runnable code is later generated.",
        ]
    if family == "repair":
        return [
            f"Identify the intended target as {title}: {summary}.",
            f"Repair the record by preserving or restoring PyChrono APIs such as {apis}; keep the simulated mechanism rather than replacing it with manual motion or visual-only geometry.",
            f"Use the physical relation/check {relation} to decide whether the repair is correct.",
            f"Keep constants and requested parameters aligned: {constants}.",
            f"Restore useful visualization: {visual}; physical bodies and springs should remain visible.",
            f"Verify the repaired record with diagnostics such as {checks}, ideally through compile plus a short `--no-vis` run for code records.",
        ]
    return [
        f"Translate the prompt into {title}: {summary}.",
        f"Assemble `build_system` around {apis}, with each body, link, load, module, or sensor matching a real part of the requested mechanism.",
        f"Encode or check the governing relation {relation} so the script has a physics target.",
        f"Use constants or explicit defaults: {constants}.",
        f"Attach visualization that explains the mechanism: {visual}.",
        f"Run viewer and headless paths from the same model with `system.DoStepDynamics(step)`, `argparse`, `--no-vis`, `--duration`, and `--step` when applicable.",
        f"Print diagnostics such as {checks} so automated scoring checks behavior, not just execution.",
    ]


def replace_think(record: dict[str, Any]) -> dict[str, Any]:
    upgraded = json.loads(json.dumps(record, ensure_ascii=False))
    for msg in upgraded.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = msg.get("content", "")
        matches = THINK_RE.findall(content)
        if len(matches) != 1:
            raise RuntimeError(f"{record.get('id')} expected one think block, found {len(matches)}")
        steps = build_steps(record, content)
        think = "<think>\n" + "\n".join(f"{index}. {step}" for index, step in enumerate(steps, 1)) + "\n</think>"
        if not reasoning_ok(think):
            raise RuntimeError(f"{record.get('id')} generated weak reasoning: {think}")
        msg["content"] = THINK_RE.sub(think, content, count=1)
    meta = upgraded.setdefault("metadata", {})
    meta["quality_tier"] = "manual_gold_v2_reasoning_v1_4"
    meta["reasoning_sft"] = {
        "think_style": "compact_simulation_construction_reasoning",
        "requires_api_choice": True,
        "requires_physics_relation": True,
        "requires_visualization_reasoning": True,
        "requires_headless_verification": True,
    }
    text = json.dumps(upgraded, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record.get('id')}")
    return upgraded


def summarize(before: list[dict[str, Any]], after: list[dict[str, Any]]) -> dict[str, Any]:
    families = Counter(row.get("metadata", {}).get("task_family") for row in after)
    strengths = Counter(row.get("metadata", {}).get("prompt_strength") for row in after)
    domains = Counter(row.get("metadata", {}).get("domain") for row in after)
    before_hashes = [hash_value for row in before for hash_value in code_hashes(row)]
    after_hashes = [hash_value for row in after for hash_value in code_hashes(row)]
    think_blocks = []
    reasoning_ok_count = 0
    for row in after:
        for msg in row.get("messages", []):
            if msg.get("role") != "assistant":
                continue
            matches = THINK_RE.findall(msg.get("content", ""))
            think_blocks.extend(matches)
            if len(matches) == 1 and reasoning_ok(matches[0]):
                reasoning_ok_count += 1
    users = [msg.get("content", "") for row in after for msg in row.get("messages", []) if msg.get("role") == "user"]
    assistants = [msg.get("content", "") for row in after for msg in row.get("messages", []) if msg.get("role") == "assistant"]
    return {
        "input": str(SOURCE.relative_to(ROOT)),
        "output": str(OUT_JSONL.relative_to(ROOT)),
        "input_records": len(before),
        "output_records": len(after),
        "families": dict(families),
        "strengths": dict(strengths),
        "domains": len(domains),
        "assistant_turns": len(assistants),
        "reasoning_ok": reasoning_ok_count,
        "think_blocks": len(think_blocks),
        "avg_think_chars": round(sum(len(think) for think in think_blocks) / len(think_blocks), 1),
        "code_blocks_before": len(before_hashes),
        "code_blocks_after": len(after_hashes),
        "python_code_hashes_preserved": before_hashes == after_hashes,
        "unique_code_blocks_after": len(set(after_hashes)),
        "unique_think_blocks_after": len(set(hashlib.sha1(think.encode("utf-8")).hexdigest() for think in think_blocks)),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistant_messages": len(assistants) - len(set(assistants)),
    }


def main() -> int:
    before = load_jsonl(SOURCE)
    after = [replace_think(row) for row in before]
    write_jsonl(OUT_JSONL, after)
    summary = summarize(before, after)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["reasoning_ok"] != summary["assistant_turns"]:
        raise RuntimeError("not all assistant turns pass reasoning check")
    if not summary["python_code_hashes_preserved"]:
        raise RuntimeError("Python code changed during reasoning upgrade")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
