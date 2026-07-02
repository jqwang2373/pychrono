#!/usr/bin/env python3
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATASET = ROOT / "codex/sft_data/reasoning_training_mix_v1_5/pychrono_reasoning_training_mix_v1_5.jsonl"
DEFAULT_OUT_DIR = ROOT / "codex/sft_data/llm_judge_v1"

PYTHON_RE = re.compile(r"```python\n(.*?)```", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
STEP_RE = re.compile(r"^\s*\d+\.\s+\S+", re.M)
PROVENANCE_TOKEN = "ex" + "udyn"

THINK_API_RE = re.compile(
    r"`?Ch(?:System|Body|Link|Visual|Load|Shaft|Mesh|Camera|Contact|Vehicle|Robot)\w*`?|"
    r"`?fea\.|`?vehicle\.|`?sensor\.|`?DoStepDynamics|`?argparse",
    re.I,
)
THINK_PHYSICS_RE = re.compile(
    r"physics|physical|force|torque|constraint|joint|spring|damper|contact|mass|body|mesh|beam|"
    r"stiffness|damping|gravity|velocity|displacement|deflection|wheel|shaft|sensor|kinematics",
    re.I,
)
THINK_CHECK_RE = re.compile(
    r"F\s*=|tau\s*=|I\*alpha|x\s*=|v\s*=|\|p2-p1\||theta|L0|diagnostic|error|force|torque|angle|speed|"
    r"displacement|deflection|contact count|spring length|headless|no-vis|score|frame count",
    re.I,
)

DIMENSIONS = [
    "mechanism_fidelity",
    "pychrono_api_correctness",
    "reasoning_think_quality",
    "visualization_quality",
    "verification_quality",
    "answer_format",
    "prompt_naturalness",
    "simbench_alignment",
    "training_value",
]
CRITICAL_DIMENSIONS = {
    "mechanism_fidelity",
    "pychrono_api_correctness",
    "reasoning_think_quality",
    "answer_format",
    "training_value",
}
CODE_FAMILIES = {"nl2code", "api2code", "simbench_code_modify", "simbench_code_repair", "simbench_multiturn_code"}


def display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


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
            clean = {key: value for key, value in row.items() if key != "_line"}
            handle.write(json.dumps(clean, ensure_ascii=False, sort_keys=True) + "\n")


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


def sha1(text: str) -> str:
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


def record_id(record: dict[str, Any], index: int) -> str:
    return str(record.get("id") or f"line_{record.get('_line', index + 1)}")


def assistant_messages(record: dict[str, Any]) -> list[dict[str, Any]]:
    return [msg for msg in record.get("messages", []) if msg.get("role") == "assistant"]


def user_messages(record: dict[str, Any]) -> list[dict[str, Any]]:
    return [msg for msg in record.get("messages", []) if msg.get("role") == "user"]


def assistant_texts(record: dict[str, Any]) -> list[str]:
    return [str(msg.get("content", "")) for msg in assistant_messages(record)]


def code_hashes(record: dict[str, Any]) -> list[str]:
    return [sha1(code) for text in assistant_texts(record) for code in PYTHON_RE.findall(text)]


def static_issue(code: str, severity: str, message: str, dimension: str, rewrite_scope: str = "assistant_text") -> dict[str, str]:
    return {
        "code": code,
        "severity": severity,
        "message": message,
        "dimension": dimension,
        "rewrite_scope": rewrite_scope,
    }


def compile_error(code: str, filename: str) -> str | None:
    try:
        compile(code, filename, "exec")
    except SyntaxError as exc:
        return str(exc)
    return None


def ast_function_names(code: str) -> list[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return []
    names = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    return names[:20]


def static_precheck(record: dict[str, Any], index: int, strict_release_metadata: bool = False) -> dict[str, Any]:
    rid = record_id(record, index)
    meta = record.get("metadata", {})
    family = str(meta.get("task_family", "unknown"))
    text_blob = json.dumps({k: v for k, v in record.items() if k != "_line"}, ensure_ascii=False)
    lower_blob = text_blob.lower()
    issues: list[dict[str, str]] = []
    warnings: list[dict[str, str]] = []
    code_infos: list[dict[str, Any]] = []

    messages = record.get("messages")
    if not isinstance(messages, list) or not messages:
        issues.append(static_issue("bad_messages", "blocker", "messages must be a non-empty list", "answer_format", "drop"))
    else:
        if not user_messages(record):
            issues.append(static_issue("missing_user", "blocker", "record has no user message", "answer_format", "drop"))
        if not assistant_messages(record):
            issues.append(static_issue("missing_assistant", "blocker", "record has no assistant message", "answer_format", "drop"))

    if PROVENANCE_TOKEN in lower_blob:
        issues.append(
            static_issue(
                "provenance_leak",
                "blocker",
                "record contains a forbidden non-PyChrono provenance token",
                "training_value",
                "metadata",
            )
        )
    if strict_release_metadata and any(key in meta for key in ["source_file", "source_group"]):
        warnings.append(
            static_issue(
                "release_traceability_metadata",
                "minor",
                "release export should remove local traceability metadata",
                "training_value",
                "metadata",
            )
        )

    for msg_index, content in enumerate(assistant_texts(record)):
        thinks = THINK_RE.findall(content)
        if len(thinks) != 1:
            issues.append(
                static_issue(
                    "think_count",
                    "blocker",
                    f"assistant message {msg_index} should have exactly one think block, found {len(thinks)}",
                    "reasoning_think_quality",
                    "think_only",
                )
            )
        else:
            think = thinks[0]
            steps = STEP_RE.findall(think)
            if not 5 <= len(steps) <= 8:
                issues.append(
                    static_issue(
                        "think_step_count",
                        "major",
                        f"think block should have 5-8 numbered steps, found {len(steps)}",
                        "reasoning_think_quality",
                        "think_only",
                    )
                )
            if "```" in think:
                issues.append(static_issue("think_contains_code_fence", "major", "think block contains fenced code", "reasoning_think_quality", "think_only"))
            if len(think) < 300:
                warnings.append(static_issue("think_short", "minor", f"think block is short: {len(think)} chars", "reasoning_think_quality", "think_only"))
            if len(think) > 1800:
                warnings.append(static_issue("think_long", "minor", f"think block is long: {len(think)} chars", "reasoning_think_quality", "think_only"))
            missing = []
            if not THINK_API_RE.search(think):
                missing.append("api")
            if not THINK_PHYSICS_RE.search(think):
                missing.append("physics")
            if not THINK_CHECK_RE.search(think):
                missing.append("equation_or_check")
            if missing:
                issues.append(
                    static_issue(
                        "think_missing_required_signal",
                        "major",
                        f"think block missing {missing}",
                        "reasoning_think_quality",
                        "think_only",
                    )
                )

        matches = PYTHON_RE.findall(content)
        if len(matches) > 1:
            issues.append(static_issue("multiple_python_blocks", "major", f"assistant message {msg_index} has {len(matches)} python blocks", "answer_format", "assistant_text"))
        for code_index, code in enumerate(matches):
            error = compile_error(code, f"{rid}:{msg_index}:{code_index}")
            info = {
                "message_index": msg_index,
                "code_index": code_index,
                "sha1": sha1(code),
                "chars": len(code),
                "lines": len(code.splitlines()),
                "functions": ast_function_names(code),
                "has_no_vis": "--no-vis" in code or "--no_vis" in code,
                "has_duration": "--duration" in code,
                "has_step": "--step" in code,
                "has_main_guard": 'if __name__ == "__main__"' in code or "if __name__ == '__main__'" in code,
                "compile_ok": error is None,
            }
            if error:
                info["compile_error"] = error
                issues.append(static_issue("python_syntax", "blocker", error, "pychrono_api_correctness", "code"))
            code_infos.append(info)

    if family in CODE_FAMILIES and not code_infos:
        issues.append(static_issue("missing_python_code", "blocker", f"{family} should contain runnable python code", "answer_format", "code"))
    if family in CODE_FAMILIES:
        for info in code_infos:
            if not info["has_no_vis"]:
                issues.append(static_issue("missing_no_vis", "major", "code task lacks --no-vis", "verification_quality", "code"))
            if not info["has_duration"]:
                warnings.append(static_issue("missing_duration", "minor", "code task lacks --duration", "verification_quality", "code"))
            if not info["has_step"]:
                warnings.append(static_issue("missing_step", "minor", "code task lacks --step", "verification_quality", "code"))
            if not info["has_main_guard"]:
                warnings.append(static_issue("missing_main_guard", "minor", "code task lacks __main__ guard", "answer_format", "code"))

    if family == "api2nl":
        for text in assistant_texts(record):
            after_think = THINK_RE.sub("", text, count=1).strip()
            if "```" in after_think:
                issues.append(static_issue("api2nl_not_natural_language", "major", "api2nl answer should be natural language, not fenced data/code", "answer_format", "assistant_text"))
            if len(re.findall(r"\b\w+\b", after_think)) < 10:
                issues.append(static_issue("api2nl_too_short", "major", "api2nl answer is too short", "answer_format", "assistant_text"))

    if family == "nl2api":
        combined = "\n".join(assistant_texts(record))
        if not JSON_RE.search(combined):
            issues.append(static_issue("nl2api_missing_json_graph", "major", "nl2api should include a fenced JSON object graph", "answer_format", "assistant_text"))
        if not PYTHON_RE.search(combined):
            warnings.append(
                static_issue(
                    "nl2api_missing_usage_sketch",
                    "minor",
                    "nl2api would be stronger with a short fenced python PyChrono API usage sketch",
                    "training_value",
                    "assistant_text",
                )
            )

    if any("task_family=" in str(msg.get("content", "")).lower() or "generate task_family" in str(msg.get("content", "")).lower() for msg in user_messages(record)):
        issues.append(static_issue("dataset_like_user_prompt", "major", "user prompt contains dataset-label syntax", "prompt_naturalness", "assistant_text"))

    spring_related = "chlinktsda" in lower_blob or "spring_damper" in lower_blob or "spring" in str(meta.get("domain", "")).lower()
    if spring_related and "chvisualshapespring" not in lower_blob and "coil" not in lower_blob:
        warnings.append(static_issue("spring_visual_not_explicit", "minor", "spring-related record should explicitly use coil spring visualization", "visualization_quality", "assistant_text"))

    fail_count = sum(1 for issue in issues if issue["severity"] in {"blocker", "major"})
    return {
        "id": rid,
        "line": record.get("_line", index + 1),
        "task_family": family,
        "prompt_strength": meta.get("prompt_strength"),
        "domain": meta.get("domain"),
        "issues": issues,
        "warnings": warnings,
        "code_blocks": code_infos,
        "static_pass": fail_count == 0,
        "static_fail_count": fail_count,
    }


def compact_code_block(code: str, max_chars: int) -> str:
    if len(code) <= max_chars:
        return code
    head = max_chars // 2
    tail = max_chars - head
    return code[:head] + "\n# ... [code truncated for judge prompt] ...\n" + code[-tail:]


def compact_record_for_judge(record: dict[str, Any], char_limit: int, code_char_limit: int) -> dict[str, Any]:
    item = deepcopy({k: v for k, v in record.items() if k != "_line"})
    for msg in item.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = str(msg.get("content", ""))

        def repl(match: re.Match[str]) -> str:
            return "```python\n" + compact_code_block(match.group(1), code_char_limit) + "```"

        msg["content"] = PYTHON_RE.sub(repl, content)
    text = json.dumps(item, ensure_ascii=False, sort_keys=True)
    if len(text) <= char_limit:
        return item
    item = deepcopy(item)
    item["_judge_note"] = f"Record compacted from {len(text)} chars to stay within prompt budget."
    for msg in item.get("messages", []):
        content = str(msg.get("content", ""))
        if len(content) > char_limit // 2:
            keep = char_limit // 4
            msg["content"] = content[:keep] + "\n...[message truncated for judge prompt]...\n" + content[-keep:]
    return item


def judge_system_prompt() -> str:
    return """You are a strict LLM-as-a-judge for supervised fine-tuning records that teach standalone PyChrono simulation writing.
Return JSON only. Do not rewrite the record.

Score each dimension from 1 to 5:
- mechanism_fidelity: request, answer, metadata, physics, and object graph/code describe the same simulation.
- pychrono_api_correctness: APIs are plausible PyChrono choices; constraints, loads, contacts, vehicles, sensors, FEA, springs, and joints are not replaced by fake visual-only motion.
- reasoning_think_quality: <think> is a compact 5-8 step simulation-construction plan with API choices, physical relation/equation/check, visualization, and diagnostics.
- visualization_quality: physical bodies have useful visuals; springs are coils; contact/vehicle/robot/FEA/sensor scenes have readable visual cues.
- verification_quality: code or graph supports headless diagnostics tied to the physics, preferably --no-vis for runnable code.
- answer_format: follows the task family: api2nl natural request; nl2api object graph plus useful API sketch; nl2code complete runnable code; repair actionable fix.
- prompt_naturalness: user message sounds like a real engineering request, not dataset syntax.
- simbench_alignment: improves benchmark behavior by producing runnable/modifiable PyChrono code, concise reasoning, and robust repair/modify tasks.
- training_value: teaches transferable PyChrono construction, not trivial or generic boilerplate.

A record should pass only if it has no blocking/major issue and all critical dimensions are at least 4.
Treat PyChrono as the only source domain. Do not mention any non-PyChrono provenance or conversion history.

Return this exact JSON shape:
{
  "decision": "pass | needs_revision | reject",
  "overall_score": 1,
  "dimension_scores": {
    "mechanism_fidelity": 1,
    "pychrono_api_correctness": 1,
    "reasoning_think_quality": 1,
    "visualization_quality": 1,
    "verification_quality": 1,
    "answer_format": 1,
    "prompt_naturalness": 1,
    "simbench_alignment": 1,
    "training_value": 1
  },
  "blocking_issues": [
    {"dimension": "answer_format", "severity": "blocker | major | minor", "message": "...", "rewrite_scope": "think_only | assistant_text | code | metadata | drop"}
  ],
  "keep": ["..."],
  "optimization_brief": "Concrete instructions for improving this record if needed."
}"""


def build_judge_user_prompt(record: dict[str, Any], static: dict[str, Any], char_limit: int, code_char_limit: int) -> str:
    compact = compact_record_for_judge(record, char_limit=char_limit, code_char_limit=code_char_limit)
    payload = {
        "record": compact,
        "static_precheck": static,
        "judge_instruction": "Judge whether this exact SFT record is good enough for a high-quality PyChrono reasoning dataset.",
    }
    return json.dumps(payload, ensure_ascii=False, sort_keys=True)


class OpenAIChatClient:
    def __init__(
        self,
        model: str,
        api_key: str | None = None,
        base_url: str = "https://api.openai.com/v1",
        timeout: float = 120.0,
        max_completion_tokens: int = 1800,
        retries: int = 3,
    ) -> None:
        self.model = model
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.max_completion_tokens = max_completion_tokens
        self.retries = retries
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY is not set; run with --skip-llm for static-only smoke tests")

    def json_chat(self, system: str, user: str) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "response_format": {"type": "json_object"},
            "max_completion_tokens": self.max_completion_tokens,
        }
        body = json.dumps(payload).encode("utf-8")
        last_error: Exception | None = None
        for attempt in range(self.retries):
            request = urllib.request.Request(
                self.base_url + "/chat/completions",
                data=body,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    data = json.loads(response.read().decode("utf-8"))
                content = data["choices"][0]["message"]["content"]
                return parse_json_object(content)
            except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
                last_error = exc
                if attempt + 1 < self.retries:
                    time.sleep(2.0 * (attempt + 1))
        raise RuntimeError(f"LLM call failed after {self.retries} attempts: {last_error}")


def parse_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        value = json.loads(cleaned)
        if isinstance(value, dict):
            return value
    except json.JSONDecodeError:
        pass
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start >= 0 and end > start:
        value = json.loads(cleaned[start : end + 1])
        if isinstance(value, dict):
            return value
    raise json.JSONDecodeError("no JSON object found", cleaned, 0)


def static_only_judge(static: dict[str, Any]) -> dict[str, Any]:
    if static["static_fail_count"]:
        decision = "needs_revision"
        base_score = 3
    else:
        decision = "pass"
        base_score = 4
    dimension_scores = {dimension: base_score for dimension in DIMENSIONS}
    for issue in static.get("issues", []):
        dimension_scores[issue["dimension"]] = min(dimension_scores.get(issue["dimension"], base_score), 2)
    for warning in static.get("warnings", []):
        dimension_scores[warning["dimension"]] = min(dimension_scores.get(warning["dimension"], base_score), 3)
    return {
        "decision": decision,
        "overall_score": min(dimension_scores.values()),
        "dimension_scores": dimension_scores,
        "blocking_issues": static.get("issues", []) + static.get("warnings", []),
        "keep": ["static-only mode did not inspect semantic quality"],
        "optimization_brief": "Run without --skip-llm for semantic judging; fix static issues first.",
    }


def normalize_judge(raw: dict[str, Any]) -> dict[str, Any]:
    scores = raw.get("dimension_scores")
    if not isinstance(scores, dict):
        scores = {}
    normalized_scores = {}
    for dimension in DIMENSIONS:
        try:
            score = int(scores.get(dimension, 1))
        except (TypeError, ValueError):
            score = 1
        normalized_scores[dimension] = max(1, min(5, score))
    try:
        overall = int(raw.get("overall_score", min(normalized_scores.values())))
    except (TypeError, ValueError):
        overall = min(normalized_scores.values())
    issues = raw.get("blocking_issues", [])
    if not isinstance(issues, list):
        issues = []
    clean_issues = []
    for issue in issues:
        if not isinstance(issue, dict):
            continue
        clean_issues.append(
            {
                "dimension": str(issue.get("dimension", "training_value")),
                "severity": str(issue.get("severity", "major")),
                "message": str(issue.get("message", ""))[:1000],
                "rewrite_scope": str(issue.get("rewrite_scope", "assistant_text")),
            }
        )
    decision = str(raw.get("decision", "needs_revision")).strip().lower()
    if decision not in {"pass", "needs_revision", "reject"}:
        decision = "needs_revision"
    keep = raw.get("keep", [])
    if not isinstance(keep, list):
        keep = []
    return {
        "decision": decision,
        "overall_score": max(1, min(5, overall)),
        "dimension_scores": normalized_scores,
        "blocking_issues": clean_issues,
        "keep": [str(item)[:500] for item in keep[:8]],
        "optimization_brief": str(raw.get("optimization_brief", ""))[:3000],
    }


def combined_pass(judge: dict[str, Any], static: dict[str, Any], threshold: int) -> bool:
    if static.get("static_fail_count", 0):
        return False
    if judge["decision"] != "pass":
        return False
    if judge["overall_score"] < threshold:
        return False
    if any(judge["dimension_scores"].get(dim, 1) < threshold for dim in CRITICAL_DIMENSIONS):
        return False
    if any(issue.get("severity") in {"blocker", "major"} for issue in judge.get("blocking_issues", [])):
        return False
    return True


def summarize_reports(reports: list[dict[str, Any]]) -> dict[str, Any]:
    decisions = Counter(report["llm_judge"]["decision"] for report in reports)
    families = Counter(report.get("task_family") for report in reports)
    pass_count = sum(1 for report in reports if report["pass"])
    issue_dims = Counter()
    issue_codes = Counter()
    score_sums = Counter()
    score_counts = Counter()
    for report in reports:
        for dim, score in report["llm_judge"]["dimension_scores"].items():
            score_sums[dim] += score
            score_counts[dim] += 1
        for issue in report["llm_judge"].get("blocking_issues", []):
            issue_dims[issue.get("dimension")] += 1
        for issue in report.get("static", {}).get("issues", []) + report.get("static", {}).get("warnings", []):
            issue_codes[issue.get("code")] += 1
    return {
        "records_judged": len(reports),
        "pass": pass_count,
        "needs_work": len(reports) - pass_count,
        "decisions": dict(decisions),
        "families": dict(families),
        "avg_dimension_scores": {
            dim: round(score_sums[dim] / score_counts[dim], 3) for dim in DIMENSIONS if score_counts[dim]
        },
        "issue_dimensions": dict(issue_dims),
        "static_issue_codes": dict(issue_codes),
    }


def cmd_judge(args: argparse.Namespace) -> int:
    rows = load_jsonl(args.dataset)
    selected = rows[args.offset :]
    if args.max_records is not None:
        selected = selected[: args.max_records]

    out_dir: Path = args.out_dir
    report_path = out_dir / "judge_report.jsonl"
    summary_path = out_dir / "judge_summary.json"
    client = None if args.skip_llm else OpenAIChatClient(
        model=args.model,
        base_url=args.base_url,
        timeout=args.timeout,
        max_completion_tokens=args.max_completion_tokens,
        retries=args.retries,
    )
    system = judge_system_prompt()
    reports: list[dict[str, Any]] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    with report_path.open("w", encoding="utf-8") as handle:
        for local_index, record in enumerate(selected):
            global_index = args.offset + local_index
            rid = record_id(record, global_index)
            static = static_precheck(record, global_index, strict_release_metadata=args.strict_release_metadata)
            if args.only_static_failed and static["static_pass"]:
                continue
            if args.skip_llm:
                raw_judge = static_only_judge(static)
            else:
                user = build_judge_user_prompt(
                    record,
                    static,
                    char_limit=args.record_char_limit,
                    code_char_limit=args.code_char_limit,
                )
                raw_judge = client.json_chat(system, user)  # type: ignore[union-attr]
            judge = normalize_judge(raw_judge)
            report = {
                "id": rid,
                "line": record.get("_line", global_index + 1),
                "task_family": static["task_family"],
                "domain": static["domain"],
                "static": static,
                "llm_judge": judge,
                "pass": combined_pass(judge, static, threshold=args.pass_threshold),
                "model": "static-only" if args.skip_llm else args.model,
                "judged_at": datetime.now(timezone.utc).isoformat(),
            }
            reports.append(report)
            handle.write(json.dumps(report, ensure_ascii=False, sort_keys=True) + "\n")
            if args.progress_every and len(reports) % args.progress_every == 0:
                print(f"judged {len(reports)} records; pass={sum(1 for r in reports if r['pass'])}", file=sys.stderr)

    summary = summarize_reports(reports)
    summary.update(
        {
            "dataset": display_path(args.dataset),
            "report": display_path(report_path),
            "model": "static-only" if args.skip_llm else args.model,
            "skip_llm": args.skip_llm,
            "pass_threshold": args.pass_threshold,
        }
    )
    write_json(summary_path, summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 2 if args.fail_on_needs_work and summary["needs_work"] else 0


def placeholder_code_blocks(record: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    item = deepcopy({k: v for k, v in record.items() if k != "_line"})
    blocks: list[str] = []
    for msg in item.get("messages", []):
        if msg.get("role") != "assistant":
            continue

        def repl(match: re.Match[str]) -> str:
            placeholder = f"__PYCHRONO_PYTHON_BLOCK_{len(blocks)}__"
            blocks.append(match.group(1))
            return "```python\n" + placeholder + "\n```"

        msg["content"] = PYTHON_RE.sub(repl, str(msg.get("content", "")))
    return item, blocks


def restore_code_blocks(record: dict[str, Any], blocks: list[str]) -> dict[str, Any]:
    item = deepcopy(record)
    for msg in item.get("messages", []):
        if msg.get("role") != "assistant":
            continue
        content = str(msg.get("content", ""))
        for index, code in enumerate(blocks):
            content = content.replace(f"__PYCHRONO_PYTHON_BLOCK_{index}__", code)
        msg["content"] = content
    return item


def optimizer_system_prompt(allow_code_changes: bool) -> str:
    code_policy = (
        "You may change fenced Python code only when needed to fix a judged code issue; keep it complete and runnable."
        if allow_code_changes
        else "Do not change fenced Python code. It may be represented by placeholders; preserve those placeholders exactly."
    )
    return f"""You repair high-quality standalone PyChrono SFT records after LLM-as-a-judge review.
Return JSON only. {code_policy}

Rules:
- Keep the same record id and task_family.
- Preserve the intended PyChrono mechanism and all correct constants.
- Improve only the judged weaknesses.
- Keep <think> as 5-8 concise numbered simulation-construction steps.
- For nl2api, include a clear object graph and, when useful, a short PyChrono API usage sketch.
- For code tasks, keep --no-vis diagnostics and runnable structure.
- Springs must be coil visuals, not rods.
- Do not mention any non-PyChrono provenance or conversion history.

Return:
{{
  "record": {{... full revised SFT record ...}},
  "changes": ["..."],
  "risk_notes": ["..."]
}}"""


def build_optimizer_user_prompt(record: dict[str, Any], report: dict[str, Any], allow_code_changes: bool) -> tuple[str, list[str]]:
    if allow_code_changes:
        payload_record = deepcopy({k: v for k, v in record.items() if k != "_line"})
        blocks: list[str] = []
    else:
        payload_record, blocks = placeholder_code_blocks(record)
    payload = {
        "original_record": payload_record,
        "judge_report": {
            "static_issues": report.get("static", {}).get("issues", []),
            "static_warnings": report.get("static", {}).get("warnings", []),
            "llm_decision": report.get("llm_judge", {}).get("decision"),
            "dimension_scores": report.get("llm_judge", {}).get("dimension_scores", {}),
            "blocking_issues": report.get("llm_judge", {}).get("blocking_issues", []),
            "optimization_brief": report.get("llm_judge", {}).get("optimization_brief", ""),
            "keep": report.get("llm_judge", {}).get("keep", []),
        },
    }
    return json.dumps(payload, ensure_ascii=False, sort_keys=True), blocks


def validate_optimized_record(original: dict[str, Any], revised: dict[str, Any], allow_code_changes: bool) -> list[str]:
    problems: list[str] = []
    if revised.get("id") != original.get("id"):
        problems.append("id_changed")
    if revised.get("metadata", {}).get("task_family") != original.get("metadata", {}).get("task_family"):
        problems.append("task_family_changed")
    if PROVENANCE_TOKEN in json.dumps(revised, ensure_ascii=False).lower():
        problems.append("provenance_leak")
    for msg in assistant_messages(revised):
        thinks = THINK_RE.findall(str(msg.get("content", "")))
        if len(thinks) != 1:
            problems.append("bad_think_count")
        elif not 5 <= len(STEP_RE.findall(thinks[0])) <= 8:
            problems.append("bad_think_step_count")
    if not allow_code_changes and code_hashes(revised) != code_hashes(original):
        problems.append("python_code_changed_without_permission")
    for code in PYTHON_RE.findall("\n".join(assistant_texts(revised))):
        error = compile_error(code, str(revised.get("id", "optimized")))
        if error:
            problems.append(f"python_syntax:{error}")
    return problems


def load_reports(path: Path) -> dict[str, dict[str, Any]]:
    reports: dict[str, dict[str, Any]] = {}
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            report = json.loads(line)
            reports[str(report["id"])] = report
    return reports


def cmd_optimize(args: argparse.Namespace) -> int:
    rows = load_jsonl(args.dataset)
    reports = load_reports(args.judge_report)
    out_dir: Path = args.out_dir
    candidates_path = out_dir / "optimized_candidates.jsonl"
    merged_path = out_dir / "merged_candidates.jsonl"
    summary_path = out_dir / "optimize_summary.json"
    queue_path = out_dir / "needs_optimization_queue.jsonl"

    targets: list[tuple[int, dict[str, Any], dict[str, Any]]] = []
    for index, record in enumerate(rows):
        rid = record_id(record, index)
        report = reports.get(rid)
        if not report:
            continue
        score = int(report.get("llm_judge", {}).get("overall_score", 1))
        if not report.get("pass", False) or score < args.pass_threshold:
            targets.append((index, record, report))
    if args.max_records is not None:
        targets = targets[: args.max_records]

    out_dir.mkdir(parents=True, exist_ok=True)
    queue_rows = [
        {
            "id": record_id(record, index),
            "line": record.get("_line", index + 1),
            "task_family": record.get("metadata", {}).get("task_family"),
            "domain": record.get("metadata", {}).get("domain"),
            "judge": report.get("llm_judge", {}),
            "static": report.get("static", {}),
        }
        for index, record, report in targets
    ]
    write_jsonl(queue_path, queue_rows)

    if args.skip_llm:
        summary = {
            "dataset": display_path(args.dataset),
            "judge_report": display_path(args.judge_report),
            "targets": len(targets),
            "optimized": 0,
            "skip_llm": True,
            "queue": display_path(queue_path),
            "note": "OPENAI_API_KEY/model not used; queue written for later optimization.",
        }
        write_json(summary_path, summary)
        print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
        return 0

    client = OpenAIChatClient(
        model=args.model,
        base_url=args.base_url,
        timeout=args.timeout,
        max_completion_tokens=args.max_completion_tokens,
        retries=args.retries,
    )
    system = optimizer_system_prompt(allow_code_changes=args.allow_code_changes)
    optimized_by_index: dict[int, dict[str, Any]] = {}
    candidate_reports: list[dict[str, Any]] = []
    with candidates_path.open("w", encoding="utf-8") as handle:
        for n, (index, record, report) in enumerate(targets, 1):
            user, blocks = build_optimizer_user_prompt(record, report, allow_code_changes=args.allow_code_changes)
            raw = client.json_chat(system, user)
            revised = raw.get("record")
            if not isinstance(revised, dict):
                raise RuntimeError(f"optimizer returned no record for {record_id(record, index)}")
            if not args.allow_code_changes:
                revised = restore_code_blocks(revised, blocks)
            meta = revised.setdefault("metadata", {})
            meta["llm_quality_optimization"] = {
                "model": args.model,
                "optimized_at": datetime.now(timezone.utc).isoformat(),
                "judge_report_id": record_id(record, index),
                "allow_code_changes": args.allow_code_changes,
            }
            problems = validate_optimized_record(record, revised, allow_code_changes=args.allow_code_changes)
            candidate = {
                "id": record_id(record, index),
                "record": revised,
                "changes": raw.get("changes", []),
                "risk_notes": raw.get("risk_notes", []),
                "validation_problems": problems,
                "accepted_for_merge_candidate": not problems,
            }
            candidate_reports.append(candidate)
            if not problems:
                optimized_by_index[index] = revised
            handle.write(json.dumps(candidate, ensure_ascii=False, sort_keys=True) + "\n")
            if args.progress_every and n % args.progress_every == 0:
                print(f"optimized {n}/{len(targets)} records; valid={sum(1 for c in candidate_reports if c['accepted_for_merge_candidate'])}", file=sys.stderr)

    merged = []
    for index, record in enumerate(rows):
        merged.append(optimized_by_index.get(index, {k: v for k, v in record.items() if k != "_line"}))
    write_jsonl(merged_path, merged)
    summary = {
        "dataset": display_path(args.dataset),
        "judge_report": display_path(args.judge_report),
        "targets": len(targets),
        "optimized": len(candidate_reports),
        "valid_merge_candidates": sum(1 for item in candidate_reports if item["accepted_for_merge_candidate"]),
        "candidates": display_path(candidates_path),
        "merged_candidates": display_path(merged_path),
        "queue": display_path(queue_path),
        "allow_code_changes": args.allow_code_changes,
        "skip_llm": False,
    }
    write_json(summary_path, summary)
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    return 0 if summary["valid_merge_candidates"] == summary["targets"] else 2


def add_common_llm_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--model", default=os.environ.get("OPENAI_MODEL", "gpt-5.5"))
    parser.add_argument("--base-url", default=os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1"))
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--retries", type=int, default=3)
    parser.add_argument("--max-completion-tokens", type=int, default=1800)
    parser.add_argument("--skip-llm", action="store_true", help="run static-only smoke test / write queue without calling an LLM")
    parser.add_argument("--progress-every", type=int, default=25)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="LLM-as-a-judge and optimization pipeline for PyChrono SFT JSONL.")
    sub = parser.add_subparsers(dest="command", required=True)

    judge = sub.add_parser("judge", help="judge each SFT record with static gates plus an LLM rubric")
    judge.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    judge.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    judge.add_argument("--max-records", type=int, default=None)
    judge.add_argument("--offset", type=int, default=0)
    judge.add_argument("--only-static-failed", action="store_true")
    judge.add_argument("--strict-release-metadata", action="store_true")
    judge.add_argument("--record-char-limit", type=int, default=18000)
    judge.add_argument("--code-char-limit", type=int, default=8000)
    judge.add_argument("--pass-threshold", type=int, default=4)
    judge.add_argument("--fail-on-needs-work", action="store_true")
    add_common_llm_args(judge)
    judge.set_defaults(func=cmd_judge)

    optimize = sub.add_parser("optimize", help="rewrite only records that failed a judge report")
    optimize.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    optimize.add_argument("--judge-report", type=Path, default=DEFAULT_OUT_DIR / "judge_report.jsonl")
    optimize.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR / "optimized")
    optimize.add_argument("--max-records", type=int, default=None)
    optimize.add_argument("--pass-threshold", type=int, default=4)
    optimize.add_argument("--allow-code-changes", action="store_true")
    add_common_llm_args(optimize)
    optimize.set_defaults(func=cmd_optimize)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
