#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import re
import subprocess
import sys
from collections import Counter, OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BATCH_GENERATOR = ROOT / "codex/sft_data/build_pychrono_sft_gold_v2_batch.py"
DEFAULT_VALIDATOR = Path("/home/jingquanw/.codex/skills/pychrono-sft-corpus-builder/scripts/validate_pychrono_sft_code.py")


def load_batch_module():
    spec = importlib.util.spec_from_file_location("build_pychrono_sft_gold_v2_batch", BATCH_GENERATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {BATCH_GENERATOR}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BATCH = load_batch_module()


def read_skeletons(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def ordered_sources(skeletons: list[dict]) -> list[str]:
    ordered = []
    seen = set()
    for skel in skeletons:
        src = skel["metadata"].get("local_source_file") or skel["metadata"]["source_file"]
        if src not in seen:
            seen.add(src)
            ordered.append(src)
    return ordered


def code_block(text: str) -> str:
    fence = "```python\n"
    if fence not in text:
        return ""
    return text.split(fence, 1)[1].split("```", 1)[0]


def think_block(text: str) -> str:
    match = re.search(r"<think>.*?</think>", text, re.S)
    return match.group(0) if match else ""


def audit_records(records: list[dict]) -> dict:
    users = [record["messages"][0]["content"] for record in records]
    assistants = [record["messages"][1]["content"] for record in records]
    thinks = [think_block(text) for text in assistants]
    codes = [code_block(text) for text in assistants]
    families = Counter(record["metadata"].get("task_family") for record in records)
    strengths = Counter(record["metadata"].get("prompt_strength") for record in records)
    sources = {record["metadata"].get("source_file") for record in records}
    provenance_hits = sum(1 for record in records if "exudyn" in json.dumps(record, ensure_ascii=False).lower())
    return {
        "records": len(records),
        "sources": len(sources),
        "families": dict(sorted(families.items())),
        "prompt_strength": dict(sorted(strengths.items())),
        "unique_user_prompts": len(set(users)),
        "unique_assistant_messages": len(set(assistants)),
        "unique_think_blocks": len(set(thinks)),
        "code_records": sum(1 for code in codes if code),
        "unique_code_blocks": len({code for code in codes if code}),
        "provenance_hits": provenance_hits,
    }


def validate_batch(args: argparse.Namespace, batch_path: Path, batch_index: int) -> dict:
    out_dir = args.out_dir / f"validation_batch_{batch_index + 1:03d}"
    command = [
        sys.executable,
        str(args.validator),
        str(batch_path),
        "--out-dir",
        str(out_dir),
        "--python",
        args.python,
        "--run",
        "--duration",
        str(args.duration),
        "--timeout",
        str(args.timeout),
    ]
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    if completed.returncode != 0:
        raise RuntimeError(
            f"validator failed for {batch_path}\nstdout:\n{completed.stdout}\nstderr:\n{completed.stderr}"
        )
    return json.loads(completed.stdout) if completed.stdout.strip() else {"batch": batch_index + 1}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skeleton", required=True)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--out-dir", default="codex/sft_data/gold_v2_batches", type=Path)
    parser.add_argument("--final-out", default="codex/sft_data/pychrono_sft_gold_v2.jsonl", type=Path)
    parser.add_argument("--summary-out", default="codex/sft_data/pychrono_sft_gold_v2_summary.json", type=Path)
    parser.add_argument("--batch-size", type=int, default=24)
    parser.add_argument("--validate", action="store_true")
    parser.add_argument("--validator", default=DEFAULT_VALIDATOR, type=Path)
    parser.add_argument("--python", default="/home/jingquanw/miniforge3/envs/chrono/bin/python")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--timeout", type=float, default=15)
    args = parser.parse_args()

    skeleton_path = Path(args.skeleton)
    repo_root = Path(args.repo_root).resolve()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.final_out.parent.mkdir(parents=True, exist_ok=True)

    skeletons = read_skeletons(skeleton_path)
    sources = ordered_sources(skeletons)
    batch_count = math.ceil(len(sources) / args.batch_size)
    all_records = []
    validation = []
    source_manifest = OrderedDict()

    for batch_index in range(batch_count):
        batch_sources = sources[batch_index * args.batch_size : (batch_index + 1) * args.batch_size]
        keep_sources = set(batch_sources)
        batch_records = []
        source_manifest[f"batch_{batch_index + 1:03d}"] = batch_sources
        for skel in skeletons:
            src = skel["metadata"].get("local_source_file") or skel["metadata"]["source_file"]
            if src in keep_sources:
                batch_records.append(BATCH.convert_record(skel, repo_root))

        batch_path = args.out_dir / f"gold_v2_batch_{batch_index + 1:03d}.jsonl"
        with batch_path.open("w", encoding="utf-8") as handle:
            for record in batch_records:
                handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

        all_records.extend(batch_records)
        batch_audit = audit_records(batch_records)
        result = {"batch": batch_index + 1, "path": str(batch_path), "audit": batch_audit}
        if args.validate:
            result["validation"] = validate_batch(args, batch_path, batch_index)
        validation.append(result)
        status = "validated" if args.validate else "generated"
        print(f"batch {batch_index + 1:03d}/{batch_count:03d}: {status} {len(batch_records)} records")

    with args.final_out.open("w", encoding="utf-8") as handle:
        for record in all_records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")

    summary = {
        "final_out": str(args.final_out),
        "batch_size": args.batch_size,
        "batch_count": batch_count,
        "source_count": len(sources),
        "audit": audit_records(all_records),
        "batches": validation,
    }
    args.summary_out.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    (args.out_dir / "source_manifest.json").write_text(
        json.dumps(source_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary["audit"], indent=2, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
