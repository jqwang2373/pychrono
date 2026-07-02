#!/usr/bin/env python3
from __future__ import annotations

import ast
import argparse
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "codex/sft_data/gold_rewrite"
DATASET = DATA_DIR / "pychrono_sft_gold_rewrite_v1_all.jsonl"
CODE_DATASET = DATA_DIR / "pychrono_sft_gold_rewrite_v1.jsonl"
REPORT = DATA_DIR / "quality_audit_report.jsonl"
SUMMARY = DATA_DIR / "quality_audit_summary.json"
STRICT_V1_1 = False

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
STEP_RE = re.compile(r"^\s*\d+\.\s+\S+", re.M)
PROVENANCE_TOKEN = "ex" + "udyn"
OLD_API2NL_TEMPLATE = "Turn this PyChrono API object graph into"
OLD_NL2API_TEMPLATE = "I do not need the full runnable script yet. Map this PyChrono simulation request"
LOCAL_DEMO_TEXT = "local PyChrono demo"

REQUIRED_META = {
    "task_family",
    "prompt_strength",
    "source_file",
    "domain",
    "api_tags",
    "diagnostics",
    "quality_tier",
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    data: list[dict[str, Any]] = []
    with path.open(encoding="utf-8") as handle:
        for lineno, line in enumerate(handle, 1):
            item = json.loads(line)
            item["_line"] = lineno
            data.append(item)
    return data


def issue(severity: str, code: str, message: str) -> dict[str, str]:
    return {"severity": severity, "code": code, "message": message}


def text_after_think(content: str) -> str:
    return THINK_RE.sub("", content, count=1).strip()


def compile_python(code: str, record_id: str) -> str | None:
    try:
        compile(code, record_id, "exec")
    except SyntaxError as exc:
        return str(exc)
    return None


def assigned_names(code: str) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    names: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    names.append(target.id)
    return names


def graph_contains_api(value: Any, api: str) -> bool:
    if isinstance(value, dict):
        if value.get("api") == api:
            return True
        return any(graph_contains_api(v, api) for v in value.values())
    if isinstance(value, list):
        return any(graph_contains_api(v, api) for v in value)
    return False


def has_spring_requirement(item: dict[str, Any], graph: dict[str, Any] | None = None) -> bool:
    meta = item["metadata"]
    text = json.dumps(item, ensure_ascii=False).lower()
    api_tags = set(meta.get("api_tags", []))
    if "ChLinkTSDA" in api_tags or "spring_damper" in str(meta.get("domain", "")):
        return True
    if graph and graph_contains_api(graph, "ChLinkTSDA"):
        return True
    return "coil spring" in text or "chvisualshapespring" in text


def audit_common(item: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    record_id = item.get("id", "<missing id>")
    raw = json.dumps(item, ensure_ascii=False, sort_keys=True)
    if PROVENANCE_TOKEN in raw.lower():
        issues.append(issue("fail", "provenance_leak", "record contains forbidden provenance token"))

    messages = item.get("messages")
    if not isinstance(messages, list) or len(messages) != 2:
        issues.append(issue("fail", "bad_messages", "messages must contain exactly user and assistant entries"))
        return issues
    if messages[0].get("role") != "user" or messages[1].get("role") != "assistant":
        issues.append(issue("fail", "bad_roles", "messages roles must be user then assistant"))
    user = messages[0].get("content", "")
    assistant = messages[1].get("content", "")
    if not isinstance(user, str) or len(user.strip()) < 20:
        issues.append(issue("fail", "weak_user_content", "user content is missing or too short"))
    if not isinstance(assistant, str) or len(assistant.strip()) < 20:
        issues.append(issue("fail", "weak_assistant_content", "assistant content is missing or too short"))

    meta = item.get("metadata")
    if not isinstance(meta, dict):
        issues.append(issue("fail", "missing_metadata", "metadata must be an object"))
        return issues
    missing = sorted(REQUIRED_META - set(meta))
    if missing:
        issues.append(issue("fail", "missing_metadata_fields", f"metadata missing {missing}"))
    if meta.get("task_family") not in {"api2nl", "nl2api", "nl2code"}:
        issues.append(issue("fail", "bad_task_family", f"unknown task family {meta.get('task_family')}"))
    if meta.get("prompt_strength") not in {"weak", "precise"}:
        issues.append(issue("fail", "bad_prompt_strength", f"bad prompt strength {meta.get('prompt_strength')}"))
    if not isinstance(meta.get("api_tags"), list) or not meta.get("api_tags"):
        issues.append(issue("fail", "missing_api_tags", "api_tags must be a non-empty list"))
    if not isinstance(meta.get("diagnostics"), list) or not meta.get("diagnostics"):
        issues.append(issue("fail", "missing_diagnostics", "diagnostics must be a non-empty list"))

    thinks = THINK_RE.findall(assistant)
    if len(thinks) != 1:
        issues.append(issue("fail", "think_count", f"expected exactly one think block, found {len(thinks)}"))
    else:
        think = thinks[0]
        steps = STEP_RE.findall(think)
        if not 5 <= len(steps) <= 8:
            issues.append(issue("fail", "think_step_count", f"think block should have 5-8 numbered steps, found {len(steps)}"))
        if "```" in think:
            issues.append(issue("fail", "think_contains_fence", "think block must not contain fenced code"))
        if len(think) > 1400:
            issues.append(issue("warn", "think_too_long", f"think block is long: {len(think)} chars"))

    if "task_family=" in user.lower() or "generate task_family" in user.lower():
        issues.append(issue("fail", "dataset_like_prompt", "user prompt contains dataset label syntax"))
    if record_id and not str(record_id).startswith("pychrono_gold_rewrite_v1_"):
        issues.append(issue("warn", "id_prefix", "record id does not use current gold rewrite prefix"))
    return issues


def audit_api2nl(item: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    user = item["messages"][0]["content"]
    assistant = item["messages"][1]["content"]
    if STRICT_V1_1 and OLD_API2NL_TEMPLATE in user:
        issues.append(issue("fail", "v1_1_old_api2nl_template", "api2nl user prompt still uses the v1 wrapper template"))
    if not JSON_RE.search(user):
        issues.append(issue("fail", "api2nl_missing_input_graph", "api2nl user prompt should include an input JSON graph"))
    else:
        try:
            json.loads(JSON_RE.search(user).group(1))  # type: ignore[union-attr]
        except json.JSONDecodeError as exc:
            issues.append(issue("fail", "api2nl_bad_input_graph", str(exc)))
    after = text_after_think(assistant)
    if "```" in after:
        issues.append(issue("fail", "api2nl_not_natural_language", "api2nl assistant should be natural language, not fenced code/data"))
    words = re.findall(r"\b\w+\b", after)
    if len(words) < 10:
        issues.append(issue("fail", "api2nl_too_short", "api2nl natural request is too short"))
    if len(words) > 120:
        issues.append(issue("warn", "api2nl_too_long", "api2nl natural request is unusually long"))
    if item["metadata"].get("prompt_strength") == "precise" and not re.search(r"\d", after):
        issues.append(issue("warn", "api2nl_precise_no_numbers", "precise api2nl answer has no explicit numeric parameter"))
    return issues


def audit_nl2api(item: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    user = item["messages"][0]["content"]
    content = item["messages"][1]["content"]
    json_match = JSON_RE.search(content)
    code_match = PYTHON_RE.search(content)
    graph: dict[str, Any] | None = None
    if STRICT_V1_1 and OLD_NL2API_TEMPLATE in user:
        issues.append(issue("fail", "v1_1_old_nl2api_template", "nl2api user prompt still uses the v1 wrapper template"))
    if STRICT_V1_1 and LOCAL_DEMO_TEXT in (user + content):
        issues.append(issue("fail", "v1_1_local_demo_text", "record still mentions local demo wording"))
    if "API object graph:" not in content:
        issues.append(issue("fail", "nl2api_missing_graph_heading", "nl2api answer should label the API object graph"))
    if "PyChrono API usage sketch:" not in content:
        issues.append(issue("fail", "nl2api_missing_sketch_heading", "nl2api answer should include a PyChrono API usage sketch"))
    if not json_match:
        issues.append(issue("fail", "nl2api_missing_json", "nl2api answer missing fenced json graph"))
    else:
        try:
            parsed = json.loads(json_match.group(1))
            if not isinstance(parsed, dict):
                issues.append(issue("fail", "nl2api_json_not_object", "nl2api JSON block must be an object"))
            else:
                graph = parsed
        except json.JSONDecodeError as exc:
            issues.append(issue("fail", "nl2api_bad_json", str(exc)))
    if graph is not None:
        if "simulation" not in graph:
            issues.append(issue("fail", "nl2api_missing_simulation", "object graph missing simulation section"))
        if "diagnostics" not in graph:
            issues.append(issue("fail", "nl2api_missing_diagnostics", "object graph missing diagnostics section"))
        if not any(key in graph for key in ["system", "vehicle"]):
            issues.append(issue("fail", "nl2api_missing_system_or_vehicle", "object graph missing system/vehicle root"))

    if not code_match:
        issues.append(issue("fail", "nl2api_missing_python", "nl2api answer missing fenced python API usage sketch"))
    else:
        code = code_match.group(1)
        syntax_error = compile_python(code, item["id"])
        if syntax_error:
            issues.append(issue("fail", "nl2api_python_syntax", syntax_error))
        if "pychrono" not in code or "def build_model" not in code:
            issues.append(issue("fail", "nl2api_python_shape", "usage sketch should import pychrono and define build_model"))
        api_tags = [
            tag
            for tag in item["metadata"].get("api_tags", [])
            if isinstance(tag, str) and re.match(r"^[A-Za-z_]\w+$", tag)
        ]
        hits = [tag for tag in api_tags if tag in code]
        if api_tags and len(hits) < min(2, len(api_tags)):
            issues.append(issue("warn", "nl2api_few_api_hits", f"usage sketch mentions few tagged APIs: {hits}"))
        duplicates = [name for name, count in Counter(assigned_names(code)).items() if count > 1 and name not in {"system"}]
        if duplicates:
            issues.append(issue("warn", "nl2api_reused_names", f"usage sketch reuses assignment names {duplicates}"))
        if has_spring_requirement(item, graph) and "ChVisualShapeSpring" not in code and "ChVisualShapeRotSpring" not in code:
            issues.append(issue("fail", "nl2api_missing_spring_visual", "spring-related nl2api sketch missing spring visual API"))
        if STRICT_V1_1 and "# visual:" in code:
            issues.append(issue("fail", "v1_1_visual_comment_leftover", "usage sketch still leaves body visuals as raw comments"))
        if STRICT_V1_1 and "ChVisualShapeSpring" in code and "ChColor" not in code:
            issues.append(issue("fail", "v1_1_uncolored_spring_visual", "spring visual should be a visible colored coil object"))
    return issues


def audit_nl2code(item: dict[str, Any]) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    content = item["messages"][1]["content"]
    matches = PYTHON_RE.findall(content)
    if len(matches) != 1:
        issues.append(issue("fail", "nl2code_python_count", f"expected exactly one fenced python block, found {len(matches)}"))
        return issues
    code = matches[0]
    syntax_error = compile_python(code, item["id"])
    if syntax_error:
        issues.append(issue("fail", "nl2code_python_syntax", syntax_error))
    for flag in ["--no-vis", "--duration", "--step"]:
        if flag not in code:
            issues.append(issue("fail", "nl2code_missing_flag", f"missing {flag}"))
    if "argparse" not in code:
        issues.append(issue("fail", "nl2code_missing_argparse", "code should expose argparse flags"))
    if "__main__" not in code:
        issues.append(issue("fail", "nl2code_missing_main_guard", "code missing __main__ guard"))
    if "print(" not in code:
        issues.append(issue("fail", "nl2code_missing_diagnostics_print", "code missing diagnostics print"))
    if "ChVisualSystemIrrlicht" not in code and "ChWheeledVehicleVisualSystemIrrlicht" not in code and "ChSensorManager" not in code:
        issues.append(issue("warn", "nl2code_no_visual_system", "code may lack interactive visualization path"))
    if has_spring_requirement(item) and "ChLinkTSDA" in code and "ChVisualShapeSpring" not in code:
        issues.append(issue("fail", "nl2code_missing_coil_spring", "TSDA spring code missing ChVisualShapeSpring"))
    if "ChLinkRSDA" in code and "ChVisualShapeRotSpring" not in code:
        issues.append(issue("fail", "nl2code_missing_rot_spring_visual", "RSDA code missing ChVisualShapeRotSpring"))
    if item["metadata"].get("prompt_strength") == "precise" and 'RECORD_VARIANT = "weak"' in code:
        issues.append(issue("fail", "precise_variant_marked_weak", "precise code block still marks RECORD_VARIANT as weak"))
    explanation = content.split("```")[-1].strip()
    if len(explanation) < 40:
        issues.append(issue("warn", "nl2code_short_explanation", "code answer has a very short/no explanation after the code"))
    return issues


def audit_record(item: dict[str, Any]) -> dict[str, Any]:
    issues = audit_common(item)
    family = item.get("metadata", {}).get("task_family")
    if family == "api2nl" and not any(i["code"] in {"bad_messages", "missing_metadata"} for i in issues):
        issues.extend(audit_api2nl(item))
    elif family == "nl2api" and not any(i["code"] in {"bad_messages", "missing_metadata"} for i in issues):
        issues.extend(audit_nl2api(item))
    elif family == "nl2code" and not any(i["code"] in {"bad_messages", "missing_metadata"} for i in issues):
        issues.extend(audit_nl2code(item))
    fail_count = sum(1 for item_issue in issues if item_issue["severity"] == "fail")
    warn_count = sum(1 for item_issue in issues if item_issue["severity"] == "warn")
    return {
        "id": item.get("id"),
        "line": item.get("_line"),
        "task_family": item.get("metadata", {}).get("task_family"),
        "prompt_strength": item.get("metadata", {}).get("prompt_strength"),
        "domain": item.get("metadata", {}).get("domain"),
        "status": "fail" if fail_count else "warn" if warn_count else "pass",
        "fail_count": fail_count,
        "warn_count": warn_count,
        "issues": issues,
    }


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--code-dataset", type=Path, default=CODE_DATASET)
    parser.add_argument("--report", type=Path, default=REPORT)
    parser.add_argument("--summary", type=Path, default=SUMMARY)
    parser.add_argument("--strict-v1-1", action="store_true")
    return parser.parse_args()


def main() -> int:
    global DATASET, CODE_DATASET, REPORT, SUMMARY, STRICT_V1_1
    args = parse_args()
    DATASET = args.dataset
    CODE_DATASET = args.code_dataset
    REPORT = args.report
    SUMMARY = args.summary
    STRICT_V1_1 = args.strict_v1_1

    records = load_jsonl(DATASET)
    code_records = load_jsonl(CODE_DATASET)
    reports = [audit_record(item) for item in records]

    ids = [item["id"] for item in records]
    code_ids = [item["id"] for item in code_records]
    global_issues: list[dict[str, Any]] = []
    duplicate_ids = sorted(record_id for record_id, count in Counter(ids).items() if count > 1)
    if duplicate_ids:
        global_issues.append({"severity": "fail", "code": "duplicate_ids", "records": duplicate_ids})
    duplicate_users = [text for text, count in Counter(item["messages"][0]["content"] for item in records).items() if count > 1]
    if duplicate_users:
        global_issues.append({"severity": "warn", "code": "duplicate_user_prompts", "count": len(duplicate_users)})
    code_non_nl2code = sorted(set(code_ids) - {item["id"] for item in records if item["metadata"].get("task_family") == "nl2code"})
    if code_non_nl2code:
        global_issues.append({"severity": "fail", "code": "code_export_non_nl2code", "records": code_non_nl2code})

    status_counts = Counter(report["status"] for report in reports)
    family_status = defaultdict(Counter)
    issue_counts = Counter()
    for report in reports:
        family_status[report["task_family"]][report["status"]] += 1
        for item_issue in report["issues"]:
            issue_counts[(item_issue["severity"], item_issue["code"])] += 1

    with REPORT.open("w", encoding="utf-8") as handle:
        for report in reports:
            handle.write(json.dumps(report, ensure_ascii=False, sort_keys=True) + "\n")

    summary = {
        "dataset": display_path(DATASET),
        "records": len(records),
        "status_counts": dict(status_counts),
        "family_status": {family: dict(counts) for family, counts in family_status.items()},
        "issue_counts": {f"{severity}:{code}": count for (severity, code), count in sorted(issue_counts.items())},
        "global_issues": global_issues,
        "report": display_path(REPORT),
        "strict_v1_1": STRICT_V1_1,
    }
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 1 if status_counts.get("fail") or any(issue["severity"] == "fail" for issue in global_issues) else 0


if __name__ == "__main__":
    raise SystemExit(main())
