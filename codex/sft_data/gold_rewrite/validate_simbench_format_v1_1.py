#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_EXPORT = ROOT / "codex/sft_data/simbench_v1_1"
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)

REQUIRED_DEMO_FILES = {
    "input1.txt",
    "input2.txt",
    "input3.txt",
    "truth1.py",
    "truth2.py",
    "truth3.py",
    "pyinput2.py",
    "pyinput3.py",
    "cleaned_truth1.py",
    "cleaned_truth2.py",
    "cleaned_truth3.py",
    "output1.json",
    "output2.json",
    "output3.json",
}


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def compile_code(code: str, name: str) -> str | None:
    try:
        compile(code, name, "exec")
    except SyntaxError as exc:
        return str(exc)
    return None


def extract_output_code(path: Path) -> tuple[str | None, str | None]:
    try:
        item = load_json(path)
    except Exception as exc:
        return None, f"bad json: {exc}"
    if set(item) != {"instruction", "input", "output"}:
        return None, f"bad keys: {sorted(item)}"
    matches = PYTHON_RE.findall(item["output"])
    if len(matches) != 1:
        return None, f"expected one python block, found {len(matches)}"
    return matches[0].strip() + "\n", None


def run_no_vis(python_exe: str, path: Path, duration: float, timeout: float) -> str | None:
    script = path.resolve()
    result = subprocess.run(
        [python_exe, str(script), "--no-vis", "--duration", str(duration)],
        cwd=str(script.parent),
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        return (result.stderr or result.stdout).strip()[:2000]
    return None


def validate(export: Path, *, python_exe: str | None, run: bool, duration: float, timeout: float) -> dict[str, Any]:
    demo_dir = export / "demo_data"
    conversion_dir = export / "output_conversion"
    issues: list[dict[str, Any]] = []
    scenarios = [path for path in sorted(demo_dir.iterdir()) if path.is_dir()] if demo_dir.exists() else []
    conversation_files = sorted(conversion_dir.glob("*_conversation.json")) if conversion_dir.exists() else []

    compile_ok = 0
    output_compile_ok = 0
    run_ok = 0
    run_attempted = 0

    for scenario in scenarios:
        names = {path.name for path in scenario.iterdir() if path.is_file()}
        missing = sorted(REQUIRED_DEMO_FILES - names)
        if missing:
            issues.append({"scenario": scenario.name, "severity": "fail", "code": "missing_files", "files": missing})
            continue
        for turn in [1, 2, 3]:
            truth_path = scenario / f"truth{turn}.py"
            code = truth_path.read_text(encoding="utf-8")
            error = compile_code(code, str(truth_path))
            if error:
                issues.append({"scenario": scenario.name, "turn": turn, "severity": "fail", "code": "truth_syntax", "error": error})
            else:
                compile_ok += 1
            output_code, output_error = extract_output_code(scenario / f"output{turn}.json")
            if output_error:
                issues.append({"scenario": scenario.name, "turn": turn, "severity": "fail", "code": "output_json", "error": output_error})
            else:
                output_syntax = compile_code(output_code or "", f"{scenario.name}:output{turn}")
                if output_syntax:
                    issues.append({"scenario": scenario.name, "turn": turn, "severity": "fail", "code": "output_syntax", "error": output_syntax})
                else:
                    output_compile_ok += 1
            if run and python_exe:
                run_attempted += 1
                try:
                    run_error = run_no_vis(python_exe, truth_path, duration, timeout)
                except subprocess.TimeoutExpired:
                    run_error = f"timeout after {timeout}s"
                if run_error:
                    issues.append({"scenario": scenario.name, "turn": turn, "severity": "fail", "code": "run_failed", "error": run_error})
                else:
                    run_ok += 1

    for path in conversation_files:
        try:
            data = load_json(path)
        except Exception as exc:
            issues.append({"file": path.name, "severity": "fail", "code": "conversation_json", "error": str(exc)})
            continue
        if not isinstance(data, list) or len(data) != 1:
            issues.append({"file": path.name, "severity": "fail", "code": "conversation_shape", "error": "expected one-item list"})
            continue
        item = data[0]
        expected = {"instruction", "input", "output", "system", "history"}
        if set(item) != expected:
            issues.append({"file": path.name, "severity": "fail", "code": "conversation_keys", "keys": sorted(item)})
        if not isinstance(item.get("history"), list) or len(item["history"]) != 2:
            issues.append({"file": path.name, "severity": "fail", "code": "conversation_history", "error": "expected two history turns"})
        matches = PYTHON_RE.findall(str(item.get("output", "")))
        if len(matches) != 1:
            issues.append({"file": path.name, "severity": "fail", "code": "conversation_output_code", "error": f"found {len(matches)} python blocks"})

    summary = {
        "export": str(export.relative_to(ROOT)) if export.is_relative_to(ROOT) else str(export),
        "scenarios": len(scenarios),
        "conversation_files": len(conversation_files),
        "expected_turns": len(scenarios) * 3,
        "truth_compile_ok": compile_ok,
        "output_compile_ok": output_compile_ok,
        "run_attempted": run_attempted,
        "run_ok": run_ok,
        "failed": len(issues),
        "issues": issues,
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", type=Path, default=DEFAULT_EXPORT)
    parser.add_argument("--python", default=sys.executable)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()
    summary = validate(args.export, python_exe=args.python, run=args.run, duration=args.duration, timeout=args.timeout)
    report_path = args.export / "simbench_v1_1_validation_summary.json"
    report_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 1 if summary["failed"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
