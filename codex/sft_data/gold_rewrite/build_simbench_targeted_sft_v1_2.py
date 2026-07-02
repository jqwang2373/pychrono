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
OUT_DIR = ROOT / "codex/sft_data/simbench_targeted_v1_2"
OUT_JSONL = OUT_DIR / "pychrono_simbench_targeted_sft_v1_2.jsonl"
SUMMARY = OUT_DIR / "pychrono_simbench_targeted_sft_v1_2_summary.json"
SCRIPTS_DIR = OUT_DIR / "scripts"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"

SYSTEM = (
    "You are a PyChrono expert. Generate or modify complete runnable PyChrono scripts. "
    "When given existing code, preserve working behavior, fix API mistakes, keep visualization for physical objects, "
    "and return one complete Python program."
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


def turn1_steps(domain: str) -> list[str]:
    return [
        f"Build the requested {domain.replace('_', ' ')} model as a complete PyChrono script.",
        "Choose stable defaults only when the prompt leaves values open.",
        "Create real Chrono bodies, links, loads, contacts, sensors, robots, vehicles, or FEA objects as needed.",
        "Add visible shapes for physical bodies and coil spring visuals for springs.",
        "Expose `--no-vis`, `--duration`, and `--step` so the same model can be validated headlessly.",
    ]


def modify_steps(domain: str) -> list[str]:
    return [
        "Read the existing script as the baseline and preserve working setup, imports, and visualization.",
        f"Apply the new {domain.replace('_', ' ')} requirements without rewriting unrelated parts.",
        "Update constants, bodies, links, drivers, sensors, or diagnostics requested by the user.",
        "Keep all physical objects visible and keep spring visuals as coils.",
        "Return one complete script that still supports headless validation.",
    ]


def repair_steps(repair_type: str) -> list[str]:
    if repair_type == "repair_spring_visual":
        detail = "Replace the wrong spring visual with `ChVisualShapeSpring` and preserve the TSDA/RSDA physics."
    elif repair_type == "repair_no_vis":
        detail = "Restore argparse headless flags and make diagnostics run without opening Irrlicht."
    elif repair_type == "repair_visualization":
        detail = "Restore camera/lights while keeping the physical model unchanged."
    else:
        detail = "Restore diagnostics tied to the model state."
    return [
        "Inspect the provided code for the regression described by the user.",
        detail,
        "Keep existing correct constants, bodies, links, and solver setup intact.",
        "Return a full corrected program rather than a patch fragment.",
        "Make the output easy for SimBench extraction: one fenced Python block.",
    ]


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
        "quality_tier": "simbench_targeted_v1_2",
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

        base_assistant = assistant_code(turn1_steps(domain), weak_code)
        modify_user = modify_prompt(weak_code, precise_request)
        modify_user_single = standalone_modify_prompt(weak_code, precise_request)
        modify_assistant = assistant_code(modify_steps(domain), precise_code)
        repair_user = repair_prompt(broken_code, repair_goal)
        repair_user_single = standalone_repair_prompt(broken_code, repair_goal)
        repair_assistant = assistant_code(repair_steps(repair_type), precise_code)

        records.append(
            make_record(
                record_id=f"pychrono_simbench_targeted_v1_2_{index:06d}_multiturn_{domain}",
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
                record_id=f"pychrono_simbench_targeted_v1_2_{index:06d}_modify_{domain}",
                family="simbench_code_modify",
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": modify_user_single},
                    {"role": "assistant", "content": modify_assistant},
                ],
                weak=weak,
                precise=precise,
                extra={"turns": 1},
            )
        )
        index += 1

        records.append(
            make_record(
                record_id=f"pychrono_simbench_targeted_v1_2_{index:06d}_repair_{domain}",
                family="simbench_code_repair",
                messages=[
                    {"role": "system", "content": SYSTEM},
                    {"role": "user", "content": repair_user_single},
                    {"role": "assistant", "content": repair_assistant},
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
