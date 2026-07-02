#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT / "codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1_1_all.jsonl"
OUT_DIR = ROOT / "codex/sft_data/simbench_reasoning_v1_3"
OUT_JSONL = OUT_DIR / "pychrono_simbench_reasoning_sft_v1_3.jsonl"
SUMMARY = OUT_DIR / "pychrono_simbench_reasoning_sft_v1_3_summary.json"
SCRIPTS_DIR = OUT_DIR / "scripts"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"

SYSTEM = (
    "You are a PyChrono expert. Generate or modify complete runnable PyChrono scripts. "
    "Use the <think> block as a compact simulation-construction reasoning plan: explain the model choice, "
    "physical relation, PyChrono APIs, visualization, and no-visualization validation before returning one complete Python program."
)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def extract_code(record: dict[str, Any]) -> str:
    content = record["messages"][1]["content"]
    matches = PYTHON_RE.findall(content)
    if len(matches) != 1:
        raise RuntimeError(f"expected one Python block in {record['id']}, found {len(matches)}")
    code = matches[0].strip() + "\n"
    compile(code, record["id"], "exec")
    return code


def fenced(code: str) -> str:
    return "```python\n" + code.rstrip() + "\n```"


def assistant_code(steps: list[str], code: str) -> str:
    think = "<think>\n" + "\n".join(f"{i + 1}. {step}" for i, step in enumerate(steps)) + "\n</think>"
    return f"{think}\n\n{fenced(code)}"


def code_hash(code: str) -> str:
    return hashlib.sha1(code.encode("utf-8")).hexdigest()[:12]


def source_key(record: dict[str, Any]) -> tuple[str, str]:
    meta = record["metadata"]
    return str(meta.get("source_file", "")), str(meta.get("domain", ""))


def modify_prompt(previous_code: str, new_request: str) -> str:
    return (
        "Modify the existing PyChrono script below to satisfy the new requirements. "
        "Treat the previous script as working baseline code: preserve its working features, update the model carefully, "
        "fix any PyChrono API issues you notice, and return one complete runnable Python script.\n\n"
        "Existing script:\n\n"
        f"```python\n{previous_code.rstrip()}\n```\n\n"
        "New requirements:\n\n"
        f"{new_request}"
    )


def standalone_modify_prompt(previous_code: str, new_request: str) -> str:
    return (
        "You are training for a SimBench-style second turn. A previous answer already produced a PyChrono script; "
        "now update that script for the new specification. Keep working imports, visualization, CLI flags, and diagnostics unless the new request changes them.\n\n"
        "Previous answer code:\n\n"
        f"```python\n{previous_code.rstrip()}\n```\n\n"
        "Updated specification:\n\n"
        f"{new_request}\n\n"
        "Return a complete corrected Python script, not a patch."
    )


def repair_prompt(broken_code: str, repair_goal: str) -> str:
    return (
        "This PyChrono script is close, but it contains a SimBench-style regression. "
        "Review the code, identify the issue, and return a corrected complete runnable Python script. "
        "Preserve the intended simulation, keep visualization useful, and keep the headless diagnostic path working.\n\n"
        "Code to repair:\n\n"
        f"```python\n{broken_code.rstrip()}\n```\n\n"
        "Repair requirements:\n\n"
        f"{repair_goal}"
    )


def standalone_repair_prompt(broken_code: str, repair_goal: str) -> str:
    return (
        "This is a focused PyChrono repair example for SimBench-style scoring. The script below should already represent the requested model, "
        "but a regression was introduced. Fix the code and return the full runnable script.\n\n"
        "Regressed script:\n\n"
        f"```python\n{broken_code.rstrip()}\n```\n\n"
        "What must be fixed:\n\n"
        f"{repair_goal}\n\n"
        "Keep all unrelated correct behavior."
    )


def make_broken_code(code: str) -> tuple[str, str, str]:
    if "ChVisualShapeSpring" in code:
        broken = code.replace("ChVisualShapeSpring", "ChVisualShapeCylinder", 1)
        goal = (
            "The spring visualization was accidentally changed into a non-coil shape. "
            "Restore the spring as a real `ChVisualShapeSpring` coil, keep all body visuals, and verify `--no-vis --duration --step` still prints mechanism diagnostics."
        )
        return broken, goal, "repair_spring_visual"
    if 'parser.add_argument("--no-vis"' in code:
        broken = code.replace('    parser.add_argument("--no-vis", action="store_true")\n', "    # BUG: missing --no-vis flag for automated validation\n", 1)
        goal = (
            "The script lost its headless entrypoint. Restore `--no-vis`, keep `--duration` and `--step`, "
            "and make the no-vis path run the same physical model while printing concise diagnostics."
        )
        return broken, goal, "repair_no_vis"
    if "ChVisualSystemIrrlicht" in code:
        broken = code.replace("vis.AddTypicalLights()", "# BUG: missing useful scene lighting", 1)
        goal = (
            "The visualization path lost normal lighting. Restore useful Irrlicht lighting and camera setup, "
            "without changing the physical model."
        )
        return broken, goal, "repair_visualization"
    broken = code + "\n# BUG: final diagnostics are missing from the headless validation path.\n"
    goal = "Add or restore concise printed diagnostics for the headless validation path while preserving the model."
    return broken, goal, "repair_diagnostics"


def code_reasoning_profile(code: str) -> dict[str, str]:
    api_bits: list[str] = []
    equations: list[str] = []
    diagnostics: list[str] = []
    visuals: list[str] = []

    if "ChLinkTSDA" in code:
        api_bits.append("`ChLinkTSDA` for translational spring-damper forces")
        equations.append("`F = -k(x-L0) - c*xdot`")
        diagnostics.append("spring length, stretch, and force")
        visuals.append("a `ChVisualShapeSpring` coil between the two attachment points")
    if "ChLinkRSDA" in code or "rotational" in code.lower() or "torsional" in code.lower():
        api_bits.append("rotational joint/spring APIs for angular compliance")
        equations.append("`tau = -k(theta-theta0) - c*omega`")
        diagnostics.append("joint angle, angular rate, and torque")
        visuals.append("visible hubs/arms so the angular motion is readable")
    if "ChLinkDistance" in code:
        api_bits.append("`ChLinkDistance` for fixed-length point constraints")
        equations.append("`|p2-p1| = L`")
        diagnostics.append("distance constraint error")
    if "ChLinkLockRevolute" in code:
        api_bits.append("`ChLinkLockRevolute` for hinge degrees of freedom")
        diagnostics.append("hinge angle or endpoint trajectory")
        visuals.append("visible hinge bodies and offset anchors")
    if "ChLinkMotor" in code:
        api_bits.append("`ChLinkMotor` and Chrono function objects for imposed motion")
        equations.append("driver speed or position is prescribed by the motor function")
        diagnostics.append("driver position, speed, or follow error")
    if "fea." in code:
        api_bits.append("`fea.ChMesh` plus beam/cable elements for deformable structure")
        equations.append("element stiffness maps nodal displacement to internal force")
        diagnostics.append("tip displacement or nodal deflection")
        visuals.append("mesh visualization assets for the deformable shape")
    if "vehicle." in code:
        api_bits.append("`vehicle.` APIs for chassis, tires, terrain, and driver")
        equations.append("vehicle state evolves from tire/terrain forces and driver inputs")
        diagnostics.append("vehicle speed, steering, path error, or tire model choice")
    if "robot" in code.lower() or "Turtlebot" in code or "Viper" in code:
        api_bits.append("`robot.` APIs for robot assembly and actuation")
        diagnostics.append("robot pose, wheel speed, or steering command")
    if "sensor" in code.lower() or "ChCameraSensor" in code:
        api_bits.append("`sensor.` APIs and `ChCameraSensor`-style setup for camera/filter pipelines")
        diagnostics.append("sensor frame count and camera pose")
    if "contact" in code.lower() or "SetFriction" in code or "ChContactMaterial" in code:
        api_bits.append("`ChContactMaterial`/collision APIs for real contact response")
        equations.append("normal/friction impulses come from Chrono contact resolution")
        diagnostics.append("contact count, height, velocity, or restitution response")
    if "ChShaft" in code:
        api_bits.append("`ChShaft` and shaft-link APIs for 1D rotational dynamics")
        equations.append("shaft torque changes angular speed through inertia")
        diagnostics.append("shaft angle, angular speed, and torque")
    if "ChLoad" in code:
        api_bits.append("Chrono load containers/functions for applied force or torque")
        diagnostics.append("applied load value and resulting displacement")

    if not api_bits:
        api_bits.append("`ChSystemNSC`/`ChSystemSMC`, `ChBody`, and Chrono links/loads as required by the mechanism")
    if not equations:
        equations.append("state changes are checked through positions, velocities, link reactions, or displacement metrics")
    if not diagnostics:
        diagnostics.append("positions, velocities, link errors, forces, or other model-specific scalars")
    if not visuals:
        if "ChVisualShapeSpring" in code:
            visuals.append("coil spring visuals plus colored rigid bodies")
        elif "ChVisual" in code or "ChBodyEasy" in code:
            visuals.append("visible shapes attached to every physical body")
        else:
            visuals.append("visual shapes for all physical bodies and camera/lights for inspection")

    return {
        "apis": "; ".join(api_bits[:3]),
        "equations": "; ".join(equations[:2]),
        "diagnostics": "; ".join(diagnostics[:3]),
        "visuals": "; ".join(visuals[:2]),
    }


def turn1_steps(domain: str, code: str, request: str) -> list[str]:
    profile = code_reasoning_profile(code)
    domain_text = domain.replace("_", " ")
    return [
        f"Translate the request into a {domain_text} simulation and choose explicit constants for any missing mass, geometry, stiffness, damping, duration, or step size.",
        f"Build the real Chrono model in `build_system` using {profile['apis']}; do not use visual geometry as a substitute for physics.",
        f"Encode the governing relation/check as {profile['equations']} so the script has a clear physics target.",
        f"Attach visualization that explains the mechanism: {profile['visuals']}; springs stay coil-shaped with `ChVisualShapeSpring` when present.",
        "Run visual and headless paths from the same system with `system.DoStepDynamics(step)` and argparse flags `--no-vis`, `--duration`, and `--step`.",
        f"Print headless diagnostics for {profile['diagnostics']} so automated scoring checks the simulation behavior, not just execution.",
    ]


def modify_steps(domain: str, old_code: str, new_code: str, new_request: str) -> list[str]:
    old_profile = code_reasoning_profile(old_code)
    new_profile = code_reasoning_profile(new_code)
    domain_text = domain.replace("_", " ")
    return [
        "Read the previous script as the known-good baseline and preserve its imports, helper structure, CLI flags, and validated stepping loop.",
        f"Compare the new request against the baseline {domain_text} model, then change only the constants, bodies, links, loads, drivers, sensors, or diagnostics that the new requirement implies.",
        f"Keep or upgrade the physical API choices from {old_profile['apis']} to {new_profile['apis']} so the edit remains a real PyChrono model.",
        f"Re-check the physics relation after the edit: {new_profile['equations']}; update computed diagnostics if parameters or geometry changed.",
        f"Keep visualization synchronized with the edited model: {new_profile['visuals']}; no body or spring should become invisible or misleading.",
        f"Return one complete runnable script with headless checks for {new_profile['diagnostics']} rather than a diff or partial patch.",
    ]


def standalone_modify_steps(domain: str, old_code: str, new_code: str, new_request: str) -> list[str]:
    steps = modify_steps(domain, old_code, new_code, new_request)
    steps[0] = "Treat the full previous script in the user message as the standalone baseline and preserve its imports, helpers, CLI flags, and validated stepping loop."
    steps[-1] = f"Return a complete edited script with headless checks for {code_reasoning_profile(new_code)['diagnostics']}; the answer must stand alone without earlier chat turns."
    return steps


def repair_steps(repair_type: str, code: str, repair_goal: str) -> list[str]:
    profile = code_reasoning_profile(code)
    if repair_type == "repair_spring_visual":
        detail = "the regression is visual: replace the wrong non-coil shape with `ChVisualShapeSpring` while preserving the TSDA/RSDA physics"
    elif repair_type == "repair_no_vis":
        detail = "the regression is validation-related: restore argparse `--no-vis` and keep diagnostics runnable without opening Irrlicht"
    elif repair_type == "repair_visualization":
        detail = "the regression is scene readability: restore camera/lights while keeping the physical model unchanged"
    else:
        detail = "the regression is observability: restore diagnostics tied to the model state"
    return [
        f"Identify the repair target from the user note: {detail}.",
        f"Preserve the intended physical model and API structure: {profile['apis']}.",
        f"Check the repaired behavior against {profile['equations']} so the fix does not alter the mechanism.",
        f"Restore useful visualization: {profile['visuals']}; springs must be coils and physical bodies must remain visible.",
        f"Keep `--duration`, `--step`, `--no-vis`, and printed diagnostics for {profile['diagnostics']} so the code is scoreable headlessly.",
        "Return a full corrected Python program in one fenced block, not a patch fragment.",
    ]


def standalone_repair_steps(repair_type: str, code: str, repair_goal: str) -> list[str]:
    steps = repair_steps(repair_type, code, repair_goal)
    steps[0] = "Treat the regressed script in the user message as a standalone repair task and locate the failure described in the prompt."
    steps[-1] = "Return one full corrected Python program in one fenced block so the repaired answer can be trained as a single-turn example."
    return steps


def make_record(
    *,
    record_id: str,
    family: str,
    messages: list[dict[str, str]],
    weak: dict[str, Any],
    precise: dict[str, Any],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    meta = {
        "task_family": family,
        "domain": weak["metadata"]["domain"],
        "source_file": weak["metadata"]["source_file"],
        "api_tags": sorted(set(weak["metadata"].get("api_tags", [])) | set(precise["metadata"].get("api_tags", []))),
        "quality_tier": "simbench_reasoning_v1_3",
        "reasoning_sft": {
            "think_style": "compact_simulation_construction_reasoning",
            "requires_physics_relation": True,
            "requires_api_choice": True,
            "requires_visualization_reasoning": True,
            "requires_headless_verification": True,
        },
        "simbench_targeted": {
            "source_weak_record": weak["id"],
            "source_precise_record": precise["id"],
            "output_complete_python": True,
            "multi_turn_code_edit": family == "simbench_multiturn_code",
            "code_repair": "repair" in family,
        },
    }
    if extra:
        meta["simbench_targeted"].update(extra)
    item = {"id": record_id, "messages": messages, "metadata": meta}
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record_id}")
    return item


def build_records() -> tuple[list[dict[str, Any]], dict[str, str]]:
    rows = load_jsonl(SOURCE)
    grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for record in rows:
        if record["metadata"].get("task_family") != "nl2code":
            continue
        grouped[source_key(record)][record["metadata"]["prompt_strength"]] = record

    records: list[dict[str, Any]] = []
    unique_scripts: dict[str, str] = {}
    index = 1
    for key in sorted(grouped):
        pair = grouped[key]
        if "weak" not in pair or "precise" not in pair:
            raise RuntimeError(f"missing weak/precise pair for {key}")
        weak = pair["weak"]
        precise = pair["precise"]
        domain = str(weak["metadata"]["domain"])
        weak_code = extract_code(weak)
        precise_code = extract_code(precise)
        weak_request = weak["messages"][0]["content"].strip()
        precise_request = precise["messages"][0]["content"].strip()
        broken_code, repair_goal, repair_type = make_broken_code(precise_code)

        unique_scripts[code_hash(weak_code)] = weak_code
        unique_scripts[code_hash(precise_code)] = precise_code

        base_assistant = assistant_code(turn1_steps(domain, weak_code, weak_request), weak_code)
        modify_user = modify_prompt(weak_code, precise_request)
        modify_user_single = standalone_modify_prompt(weak_code, precise_request)
        modify_assistant = assistant_code(modify_steps(domain, weak_code, precise_code, precise_request), precise_code)
        modify_assistant_single = assistant_code(standalone_modify_steps(domain, weak_code, precise_code, precise_request), precise_code)
        repair_user = repair_prompt(broken_code, repair_goal)
        repair_user_single = standalone_repair_prompt(broken_code, repair_goal)
        repair_assistant = assistant_code(repair_steps(repair_type, precise_code, repair_goal), precise_code)
        repair_assistant_single = assistant_code(standalone_repair_steps(repair_type, precise_code, repair_goal), precise_code)

        records.append(
            make_record(
                record_id=f"pychrono_simbench_reasoning_v1_3_{index:06d}_multiturn_{domain}",
                family="simbench_multiturn_code",
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": weak_request},
                    {"role": "assistant", "content": base_assistant},
                    {"role": "user", "content": modify_user},
                    {"role": "assistant", "content": modify_assistant},
                    {"role": "user", "content": repair_user},
                    {"role": "assistant", "content": repair_assistant},
                ],
                weak=weak,
                precise=precise,
                extra={"turns": 3, "repair_type": repair_type},
            )
        )
        index += 1

        records.append(
            make_record(
                record_id=f"pychrono_simbench_reasoning_v1_3_{index:06d}_modify_{domain}",
                family="simbench_code_modify",
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": modify_user_single},
                    {"role": "assistant", "content": modify_assistant_single},
                ],
                weak=weak,
                precise=precise,
                extra={"turns": 1},
            )
        )
        index += 1

        records.append(
            make_record(
                record_id=f"pychrono_simbench_reasoning_v1_3_{index:06d}_repair_{domain}",
                family="simbench_code_repair",
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": repair_user_single},
                    {"role": "assistant", "content": repair_assistant_single},
                ],
                weak=weak,
                precise=precise,
                extra={"turns": 1, "repair_type": repair_type},
            )
        )
        index += 1

    return records, unique_scripts


def write_jsonl(path: Path, records: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")


def summarize(records: list[dict[str, Any]], unique_scripts: dict[str, str]) -> dict[str, Any]:
    family_counts = Counter(record["metadata"]["task_family"] for record in records)
    domains = Counter(record["metadata"]["domain"] for record in records)
    assistant_blocks = 0
    bad_think = []
    bad_code = []
    for record in records:
        for msg in record["messages"]:
            if msg["role"] != "assistant":
                continue
            assistant_blocks += 1
            if len(THINK_RE.findall(msg["content"])) != 1:
                bad_think.append(record["id"])
            matches = PYTHON_RE.findall(msg["content"])
            if len(matches) != 1:
                bad_code.append({"id": record["id"], "code_blocks": len(matches)})
                continue
            try:
                compile(matches[0], record["id"], "exec")
            except SyntaxError as exc:
                bad_code.append({"id": record["id"], "error": str(exc)})
    return {
        "records": len(records),
        "assistant_code_turns": assistant_blocks,
        "families": dict(family_counts),
        "domains": dict(domains),
        "unique_runnable_scripts": len(unique_scripts),
        "missing_or_bad_think": bad_think,
        "bad_python_blocks": bad_code,
        "output": str(OUT_JSONL.relative_to(ROOT)),
    }


def main() -> int:
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    SCRIPTS_DIR.mkdir(parents=True, exist_ok=True)
    records, unique_scripts = build_records()
    write_jsonl(OUT_JSONL, records)
    for script_hash, code in sorted(unique_scripts.items()):
        (SCRIPTS_DIR / f"{script_hash}.py").write_text(code, encoding="utf-8")
    summary = summarize(records, unique_scripts)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    if summary["missing_or_bad_think"] or summary["bad_python_blocks"]:
        raise RuntimeError("generated invalid simbench-targeted SFT")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
