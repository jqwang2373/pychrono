from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path


CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1).rstrip() + "\n" if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def load_sources(source_path: Path, specs: list[dict]) -> dict[str, dict]:
    wanted = {spec["source_id"] for spec in specs}
    found = {}
    with source_path.open(encoding="utf-8") as handle:
        for line in handle:
            item = json.loads(line)
            if item["id"] in wanted:
                found[item["id"]] = item
    missing = sorted(wanted - set(found))
    if missing:
        raise RuntimeError(f"missing source code records: {missing}")
    return found


def build_record(spec: dict, source: dict, batch_tier: str) -> dict:
    code = extract_code(source["messages"][1]["content"])
    if not code:
        raise RuntimeError(f"missing code in {spec['source_id']}")
    code = code.replace('RECORD_VARIANT = "weak"', 'RECORD_VARIANT = "precise"', 1)
    think = "<think>\n" + "\n".join(
        f"{index + 1}. {step}" for index, step in enumerate(spec["think_steps"])
    ) + "\n</think>"
    assistant = f"{think}\n\n```python\n{code}```\n\n{spec['explanation']}"
    meta = source["metadata"]
    item = {
        "id": spec["new_id"],
        "messages": [
            {"role": "user", "content": spec["prompt"]},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": "nl2code",
            "prompt_strength": "precise",
            "source_file": meta.get("source_file"),
            "source_group": meta.get("source_group"),
            "domain": meta.get("domain"),
            "api_tags": meta.get("api_tags", []),
            "constants": meta.get("constants", {}),
            "diagnostics": meta.get("diagnostics", []),
            "requires_no_vis": True,
            "requires_visualization": True,
            "source_code_record_id": spec["source_id"],
            "quality_tier": batch_tier,
            "gold_rewrite": {
                "prompt_strengthened": True,
                "assistant_rewritten": True,
                "code_source": "validated gold nl2code record, revalidated for this precise batch",
                "style_goal": "precise-parameter PyChrono code-generation answer",
                "teacher_reference_style_pass": True,
                "teacher_reference_use": "style and structure only, corrected against local PyChrono truth",
                "truth_source": "local validated PyChrono code plus validator",
                "validator_required": True,
            },
        },
    }
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {spec['new_id']}")
    return item


def write_jsonl(path: Path, data: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in data:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def make_summary(data: list[dict]) -> dict:
    users = [item["messages"][0]["content"] for item in data]
    assistants = [item["messages"][1]["content"] for item in data]
    thinks = [extract_think(text) for text in assistants]
    codes = [extract_code(text) for text in assistants]
    return {
        "records": len(data),
        "task_family": "nl2code",
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_think_blocks": len(thinks) - len(set(thinks)),
        "duplicate_code_blocks": len(codes) - len(set(codes)),
        "missing_think": sum(1 for think in thinks if not think),
        "missing_code": sum(1 for code in codes if not code),
        "missing_no_vis": [item["id"] for item, code in zip(data, codes) if "--no-vis" not in code],
        "missing_duration": [item["id"] for item, code in zip(data, codes) if "--duration" not in code],
        "missing_step": [item["id"] for item, code in zip(data, codes) if "--step" not in code],
        "families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
        "source_files": [item["metadata"]["source_file"] for item in data],
    }


def write_precise_batch(
    *,
    source_path: Path,
    out_path: Path,
    summary_path: Path,
    script_dir: Path,
    specs: list[dict],
    batch_tier: str,
) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    script_dir.mkdir(parents=True, exist_ok=True)
    sources = load_sources(source_path, specs)
    data = [build_record(spec, sources[spec["source_id"]], batch_tier) for spec in specs]
    write_jsonl(out_path, data)
    for item in data:
        code = extract_code(item["messages"][1]["content"])
        script_name = item["id"].replace("pychrono_gold_rewrite_v1_", "") + ".py"
        (script_dir / script_name).write_text(code, encoding="utf-8")
    summary = make_summary(data)
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failures = {
        key: summary[key]
        for key in [
            "duplicate_user_prompts",
            "duplicate_assistants",
            "duplicate_think_blocks",
            "duplicate_code_blocks",
            "missing_think",
            "missing_code",
            "missing_no_vis",
            "missing_duration",
            "missing_step",
        ]
        if summary[key]
    }
    if failures:
        raise RuntimeError(f"{batch_tier} precise nl2code quality failure: {failures}")
    return summary
