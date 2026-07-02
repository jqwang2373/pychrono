#!/usr/bin/env python3
from __future__ import annotations

import io
import json
import keyword
import re
import shutil
import tokenize
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "codex/sft_data/gold_rewrite"
SOURCE = DATA_DIR / "pychrono_sft_gold_rewrite_v1_1_all.jsonl"
OUT_DIR = ROOT / "codex/sft_data/simbench_v1_1"
DEMO_DIR = OUT_DIR / "demo_data"
CONVERSION_DIR = OUT_DIR / "output_conversion"
SUMMARY = OUT_DIR / "simbench_v1_1_summary.json"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"

SYSTEM_PROMPT = "You are a PyChrono expert tasked with generating a simulation script based on the following instructions."


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def extract_code(record: dict[str, Any]) -> str:
    content = record["messages"][1]["content"]
    matches = PYTHON_RE.findall(content)
    if len(matches) != 1:
        raise RuntimeError(f"expected one python block in {record['id']}, found {len(matches)}")
    code = matches[0].strip() + "\n"
    compile(code, record["id"], "exec")
    return code


def fenced(code: str) -> str:
    return "```python\n" + code.rstrip() + "\n```"


def slugify(text: str) -> str:
    text = re.sub(r"\W+", "_", text.lower()).strip("_")
    if not text or keyword.iskeyword(text) or text[0].isdigit():
        text = f"scenario_{text}"
    return text


def source_slug(record: dict[str, Any], used: set[str]) -> str:
    meta = record["metadata"]
    source_stem = Path(meta.get("source_file", "scenario")).stem
    base = slugify(f"{meta.get('domain', 'scenario')}_{source_stem}")
    candidate = base
    index = 2
    while candidate in used:
        candidate = f"{base}_{index}"
        index += 1
    used.add(candidate)
    return candidate


def first_instruction(request: str) -> str:
    return (
        "You are a PyChrono expert tasked with generating a simulation script based on the following instructions. "
        "Make sure to:\n"
        "        1. Initialize the PyChrono environment and core components.\n"
        "        2. Add the required physical systems and objects as specified.\n"
        "        3. Set necessary default parameters such as positions, forces, and interactions.\n"
        "        4. Include visualization for physical bodies and springs where applicable.\n"
        "        5. Keep the script runnable in both visualization and headless verification modes when requested.\n\n"
        f"        Instructions:\n        {request}\n        "
    )


def modification_instruction(previous_code: str, request: str) -> str:
    return (
        "You are a PyChrono expert tasked with generating a simulation script based on the following instructions "
        "and a given PyChrono script, which may contain errors. Your task has two parts: identify the potential "
        "errors in the script and correct them if they exist, and modify the script to meet the requirements.\n\n"
        "Here is the PyChrono code you need to modify:\n"
        f"{previous_code.rstrip()}\n\n"
        "Please modify the given code based on the following instructions:\n"
        f"\"\"\"\n{request}\n\"\"\"\n\n"
        "To complete the task, follow these steps:\n\n"
        "Review the given PyChrono script and identify syntax errors, logical errors, incorrect method names, "
        "missing visualization, missing diagnostics, and parameter issues.\n"
        "Correct the identified errors so the script runs correctly.\n"
        "Modify the script based on the provided instructions while preserving the existing working features.\n\n"
        "Provide the corrected and modified script below:"
    )


def final_hardening_instruction(previous_code: str, domain: str) -> str:
    return (
        "You are a PyChrono expert tasked with generating a simulation script based on the following instructions "
        "and a given PyChrono script, which may contain errors. Your task has two parts: identify the potential "
        "errors in the script and correct them if they exist, and modify the script to meet the requirements.\n\n"
        "Here is the PyChrono code you need to modify:\n"
        f"{previous_code.rstrip()}\n\n"
        "Please modify the given code based on the following instructions:\n"
        "\"\"\"\n"
        f"Finalize this {domain.replace('_', ' ')} PyChrono simulation for SimBench-style evaluation. "
        "Preserve the physical model and all requested parameters, keep every physical body visible, render springs "
        "with coil spring visuals rather than rods, keep the Irrlicht/sensor visualization path when present, and "
        "make sure the headless path supports `--no-vis --duration --step` and prints concise diagnostics tied to "
        "the mechanism.\n"
        "\"\"\"\n\n"
        "To complete the task, follow these steps:\n\n"
        "Review the given PyChrono script for API compatibility and missing visual or diagnostic elements.\n"
        "Correct any issues without changing the intended simulation.\n"
        "Return one complete runnable Python script.\n\n"
        "Provide the corrected and modified script below:"
    )


def strip_comments(code: str) -> str:
    tokens = tokenize.generate_tokens(io.StringIO(code).readline)
    kept = []
    for token in tokens:
        if token.type == tokenize.COMMENT:
            continue
        kept.append(token)
    return tokenize.untokenize(kept).strip() + "\n"


def write_json(path: Path, data: Any) -> None:
    path.write_text(json.dumps(data, indent=4, ensure_ascii=False) + "\n", encoding="utf-8")


def output_record(instruction: str, output: str) -> dict[str, str]:
    return {"instruction": instruction, "input": "", "output": output}


def conversion_record(
    *,
    first_inst: str,
    first_out: str,
    second_inst: str,
    second_out: str,
    third_inst: str,
    third_out: str,
) -> list[dict[str, Any]]:
    return [
        {
            "instruction": third_inst,
            "input": "",
            "output": third_out,
            "system": SYSTEM_PROMPT,
            "history": [[first_inst, first_out], [second_inst, second_out]],
        }
    ]


def build() -> dict[str, Any]:
    rows = load_jsonl(SOURCE)
    grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = defaultdict(dict)
    for record in rows:
        meta = record["metadata"]
        if meta.get("task_family") != "nl2code":
            continue
        key = (meta.get("source_file", ""), meta.get("domain", ""))
        grouped[key][meta["prompt_strength"]] = record

    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    CONVERSION_DIR.mkdir(parents=True, exist_ok=True)

    used_slugs: set[str] = set()
    scenarios = []
    for key in sorted(grouped):
        pair = grouped[key]
        if "weak" not in pair or "precise" not in pair:
            raise RuntimeError(f"missing weak/precise nl2code pair for {key}")
        weak = pair["weak"]
        precise = pair["precise"]
        slug = source_slug(weak, used_slugs)
        scenario_dir = DEMO_DIR / slug
        scenario_dir.mkdir(parents=True, exist_ok=True)

        weak_request = weak["messages"][0]["content"].strip()
        precise_request = precise["messages"][0]["content"].strip()
        weak_code = extract_code(weak)
        precise_code = extract_code(precise)
        domain = str(weak["metadata"].get("domain", slug))

        input1 = weak_request
        input2 = precise_request
        input3 = (
            f"Finalize this {domain.replace('_', ' ')} PyChrono simulation for SimBench-style evaluation. "
            "Preserve the physical model, keep visualization for bodies and springs, and ensure `--no-vis --duration --step` "
            "prints useful diagnostics."
        )

        inst1 = first_instruction(input1)
        inst2 = modification_instruction(weak_code, input2)
        inst3 = final_hardening_instruction(precise_code, domain)
        out1 = fenced(weak_code)
        out2 = fenced(precise_code)
        out3 = fenced(precise_code)

        files = {
            "input1.txt": input1 + "\n",
            "input2.txt": input2 + "\n",
            "input3.txt": input3 + "\n",
            "truth1.py": weak_code,
            "truth2.py": precise_code,
            "truth3.py": precise_code,
            "pyinput2.py": weak_code,
            "pyinput3.py": precise_code,
            "cleaned_truth1.py": strip_comments(weak_code),
            "cleaned_truth2.py": strip_comments(precise_code),
            "cleaned_truth3.py": strip_comments(precise_code),
        }
        for name, text in files.items():
            (scenario_dir / name).write_text(text, encoding="utf-8")
        write_json(scenario_dir / "output1.json", output_record(inst1, out1))
        write_json(scenario_dir / "output2.json", output_record(inst2, out2))
        write_json(scenario_dir / "output3.json", output_record(inst3, out3))
        write_json(
            CONVERSION_DIR / f"pychrono_gold_rewrite_v1_1_{slug}_conversation.json",
            conversion_record(
                first_inst=inst1,
                first_out=out1,
                second_inst=inst2,
                second_out=out2,
                third_inst=inst3,
                third_out=out3,
            ),
        )
        scenarios.append(
            {
                "slug": slug,
                "domain": domain,
                "source_file": weak["metadata"].get("source_file"),
                "weak_record": weak["id"],
                "precise_record": precise["id"],
            }
        )

    all_text = json.dumps(scenarios, ensure_ascii=False) + "\n".join(
        path.read_text(encoding="utf-8") for path in sorted(OUT_DIR.rglob("*.json"))
    )
    if PROVENANCE_TOKEN in all_text.lower():
        raise RuntimeError("provenance token leak in SimBench export")

    summary = {
        "source": str(SOURCE.relative_to(ROOT)),
        "export": str(OUT_DIR.relative_to(ROOT)),
        "scenarios": len(scenarios),
        "turns_per_scenario": 3,
        "records_equivalent": len(scenarios) * 3,
        "demo_data_files": len(list(DEMO_DIR.rglob("*"))),
        "conversation_files": len(list(CONVERSION_DIR.glob("*_conversation.json"))),
        "domains": dict(Counter(item["domain"] for item in scenarios)),
        "scenarios_list": scenarios,
    }
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    summary = build()
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
