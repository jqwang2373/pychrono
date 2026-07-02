#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

from api_nl_writer_common import CODE_RE, JSON_RE, PROVENANCE_TOKEN, api_usage_sketch, json_block, python_block, think


ROOT = Path(__file__).resolve().parents[3]
DATA_DIR = ROOT / "codex/sft_data/gold_rewrite"
INPUT_ALL = DATA_DIR / "pychrono_sft_gold_rewrite_v1_all.jsonl"
OUT_ALL = DATA_DIR / "pychrono_sft_gold_rewrite_v1_1_all.jsonl"
OUT_CODE = DATA_DIR / "pychrono_sft_gold_rewrite_v1_1.jsonl"
SUMMARY = DATA_DIR / "pychrono_sft_gold_rewrite_v1_1_summary.json"

THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
OLD_API2NL = "Turn this PyChrono API object graph into"
OLD_NL2API = "I do not need the full runnable script yet. Map this PyChrono simulation request"

TEXT_REPLACEMENTS = {
    "Choose stable defaults from the local PyChrono demo.": "Choose stable PyChrono defaults for omitted parameters.",
    "Choose stable defaults from the validated PyChrono defaults.": "Choose stable PyChrono defaults for omitted parameters.",
    "Use stable constants from the validated local PyChrono demo.": "Use validated PyChrono constants for omitted parameters.",
    "Use stable constants from the validated PyChrono defaults.": "Use validated PyChrono constants for omitted parameters.",
    "validated local PyChrono demo": "validated PyChrono defaults",
    "validated local PyChrono": "validated PyChrono",
    "local PyChrono demo": "validated PyChrono defaults",
}


API2NL_USER_TEMPLATES = {
    "weak": [
        "For a PyChrono {domain} example, rewrite the API graph below as a concise user request. Keep it natural, focused on the mechanism, and avoid schema language.\n\n{graph}",
        "Read this PyChrono object graph and write the short request an engineer might send before asking for code. Mention the visible behavior and the headless check, not every field.\n\n{graph}",
        "Convert this PyChrono API plan into a plain-English request for a simulation demo. The output should sound like a real user, not a benchmark label.\n\n{graph}",
        "Given this PyChrono model graph, draft a high-level prompt someone could type to ask for the same example. Keep the request compact and practical.\n\n{graph}",
        "Turn the graph into a natural PyChrono simulation request. Keep only the important mechanism, visualization, and verification intent.\n\n{graph}",
    ],
    "precise": [
        "For a PyChrono {domain} example, rewrite the API graph below as a parameter-specific user request. Preserve the important constants, diagnostics, and API choices.\n\n{graph}",
        "Read this PyChrono object graph and write a detailed engineering request for the same simulation. Keep the numeric setup and no-vis checks explicit.\n\n{graph}",
        "Convert this PyChrono API plan into a precise prompt a user could send when they already know the key parameters. Include the APIs only where they clarify intent.\n\n{graph}",
        "Given this PyChrono model graph, draft a concrete request that asks for the same bodies, links, visuals, diagnostics, and timing controls.\n\n{graph}",
        "Rewrite the graph as a natural but exact PyChrono simulation request. Preserve the constants and verification outputs without sounding like JSON documentation.\n\n{graph}",
    ],
}

NL2API_USER_TEMPLATES = {
    "weak": [
        "Before writing the full script for this PyChrono {domain} request, map it into an API object graph and a compact `build_model()` usage sketch:\n\n{request}",
        "For this PyChrono {domain} case, outline the objects, links, visuals, diagnostics, and a short API sketch. I am not asking for the complete program yet.\n\n{request}",
        "Translate this {domain} simulation idea into a PyChrono API graph plus a minimal Python sketch that shows how the main objects would be created:\n\n{request}",
        "I want the implementation plan first for this PyChrono {domain} demo. Give me the API object graph and a compact code sketch:\n\n{request}",
        "Sketch the PyChrono model structure for this {domain} request: bodies, links or loads, visualization, diagnostics, and the core API calls.\n\n{request}",
        "Map this high-level {domain} simulation request to the PyChrono API pieces I would need, and include a short Python usage sketch:\n\n{request}",
    ],
    "precise": [
        "Before producing the complete {domain} program, turn this parameterized PyChrono request into an API object graph and compact `build_model()` sketch:\n\n{request}",
        "Please map this detailed {domain} simulation spec to PyChrono APIs first. Include the object graph and a short Python sketch of the construction calls:\n\n{request}",
        "Translate the exact {domain} setup below into a PyChrono API plan with JSON structure and a compact code sketch. Do not write the full runnable script yet.\n\n{request}",
        "I need the API-level design for this PyChrono {domain} model: object graph, visualization choices, diagnostics, and a small Python construction sketch.\n\n{request}",
        "Convert this precise {domain} request into the PyChrono objects and calls needed to build it. Return a JSON graph and a concise usage sketch:\n\n{request}",
        "Plan the PyChrono implementation for this {domain} spec before code generation. Show the graph and the key API calls in a compact sketch:\n\n{request}",
    ],
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open(encoding="utf-8") as handle:
        return [json.loads(line) for line in handle if line.strip()]


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in rows:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item.get('id')}")
            handle.write(text + "\n")


def clean_text(text: str) -> str:
    for old, new in TEXT_REPLACEMENTS.items():
        text = text.replace(old, new)
    return text


def clean_value(value: Any) -> Any:
    if isinstance(value, str):
        return clean_text(value)
    if isinstance(value, list):
        return [clean_value(item) for item in value]
    if isinstance(value, dict):
        return {key: clean_value(item) for key, item in value.items()}
    return value


def normalize_graph(graph: dict[str, Any]) -> dict[str, Any]:
    graph = copy.deepcopy(graph)
    bodies = graph.get("bodies")
    if not isinstance(bodies, list):
        return graph
    normalized_bodies = []
    visual_cues = list(graph.get("visual_cues", [])) if isinstance(graph.get("visual_cues"), list) else []
    for body in bodies:
        if not isinstance(body, dict):
            normalized_bodies.append(body)
            continue
        body = dict(body)
        api = str(body.get("api", ""))
        if api == "ChVisualShapeSphere" and not body.get("attached_to"):
            body["api"] = "ChBodyEasySphere"
            normalized_bodies.append(body)
        elif api == "ChBodyEasySphere[]":
            body["api"] = "ChBodyEasySphere"
            body["collection"] = True
            normalized_bodies.append(body)
        elif api.startswith("ChVisualShape") or "/" in api:
            visual_cues.append(body)
        else:
            normalized_bodies.append(body)
    graph["bodies"] = normalized_bodies
    if visual_cues:
        graph["visual_cues"] = visual_cues
    return graph


def text_after_think(content: str) -> str:
    return THINK_RE.sub("", content, count=1).strip()


def request_from_nl2api_user(user: str) -> str:
    parts = user.split("\n\n", 1)
    return parts[1].strip() if len(parts) == 2 else user.strip()


def domain_label(item: dict[str, Any]) -> str:
    label = str(item["metadata"].get("domain", "simulation")).replace("_", " ")
    replacements = {
        "tsda": "TSDA",
        "rsda": "RSDA",
        "hmmwv": "HMMWV",
        "fea": "FEA",
        "ancf": "ANCF",
        "euler": "Euler",
        " 1d": " 1D",
        " 2d": " 2D",
        " z ": " Z ",
    }
    for old, new in replacements.items():
        label = label.replace(old, new)
    label = label.replace("spring mass", "spring-mass")
    label = label.replace("path follower", "path-following")
    return label


def record_number(item: dict[str, Any]) -> int:
    match = re.search(r"_(\d{6})_", item["id"])
    return int(match.group(1)) if match else 0


def replace_id(record_id: str) -> str:
    return record_id.replace("pychrono_gold_rewrite_v1_", "pychrono_gold_rewrite_v1_1_", 1)


def replace_quality_tier(value: str) -> str:
    return value.replace("gold_rewrite_v1", "gold_rewrite_v1_1", 1)


def api2nl_steps(item: dict[str, Any]) -> list[str]:
    if item["metadata"].get("prompt_strength") == "weak":
        return [
            "Read the graph for the core mechanism, visible objects, and the check a user would care about.",
            "Drop schema details and keep only the practical simulation intent.",
            "Mention visualization and no-vis diagnostics only when they are part of the user goal.",
            "Keep API names out unless a real PyChrono user would naturally ask for them.",
            "Write one concise request in plain engineering language.",
        ]
    return [
        "Use the graph as the source of truth for constants, APIs, visuals, diagnostics, and timing flags.",
        "Turn bodies, links, loads, terrain, sensors, or vehicle pieces into a concrete request.",
        "Preserve numeric parameters and verification outputs that affect the simulation behavior.",
        "Use API names only where they make the implementation unambiguous.",
        "Write one coherent request instead of a schema summary or bullet list.",
    ]


def nl2api_steps(item: dict[str, Any]) -> list[str]:
    if item["metadata"].get("prompt_strength") == "weak":
        return [
            "Identify the physical model, coordinate frame, bodies, links or loads, and requested diagnostics.",
            "Choose conservative PyChrono defaults only where the request leaves parameters open.",
            "Map the mechanism to real Chrono APIs instead of visual-only placeholders.",
            "Make body visuals and any spring coil visuals explicit in the graph and sketch.",
            "Return valid JSON plus a compact `build_model()` API sketch, not a full runnable script.",
        ]
    return [
        "Extract the explicit constants, flags, diagnostics, and API-level constraints from the request.",
        "Assign each object to the matching PyChrono system, body, link, load, FEA, robot, vehicle, or sensor API.",
        "Represent visualization and no-vis diagnostics as first-class parts of the object graph.",
        "Mirror the graph with a compact Python sketch showing the construction call pattern.",
        "Keep the answer API-level while making the sketch concrete enough to guide full code generation.",
    ]


def api2nl_user(item: dict[str, Any], graph: dict[str, Any]) -> str:
    strength = item["metadata"]["prompt_strength"]
    templates = API2NL_USER_TEMPLATES[strength]
    template = templates[record_number(item) % len(templates)]
    return template.format(domain=domain_label(item), graph=json_block(graph))


def nl2api_user(item: dict[str, Any], request: str) -> str:
    strength = item["metadata"]["prompt_strength"]
    templates = NL2API_USER_TEMPLATES[strength]
    template = templates[record_number(item) % len(templates)]
    return template.format(domain=domain_label(item), request=clean_text(request))


def parse_graph_from_text(content: str, record_id: str) -> dict[str, Any]:
    match = JSON_RE.search(content)
    if not match:
        raise RuntimeError(f"missing JSON graph in {record_id}")
    graph = json.loads(match.group(1))
    if not isinstance(graph, dict):
        raise RuntimeError(f"JSON graph is not an object in {record_id}")
    return normalize_graph(clean_value(graph))


def nl2api_assistant(item: dict[str, Any], graph: dict[str, Any]) -> str:
    demo = {"graph": graph, "api_tags": item["metadata"].get("api_tags", [])}
    sketch = api_usage_sketch(demo)
    return (
        f"{think(nl2api_steps(item))}\n\n"
        f"API object graph:\n\n{json_block(graph)}\n\n"
        f"PyChrono API usage sketch:\n\n{python_block(sketch)}"
    )


def transform_metadata(item: dict[str, Any]) -> None:
    meta = item["metadata"]
    if isinstance(meta.get("quality_tier"), str):
        meta["quality_tier"] = replace_quality_tier(meta["quality_tier"])
    gold = dict(meta.get("gold_rewrite", {}))
    gold.update(
        {
            "version": "v1.1",
            "style_goal": "v1.1 natural, API-grounded PyChrono SFT record",
            "prompt_templates_diversified": meta.get("task_family") in {"api2nl", "nl2api"},
            "nl2api_sketch_visuals_upgraded": meta.get("task_family") == "nl2api",
        }
    )
    meta["gold_rewrite"] = gold


def transform_record(item: dict[str, Any]) -> dict[str, Any]:
    out = copy.deepcopy(item)
    out["id"] = replace_id(out["id"])
    transform_metadata(out)
    family = out["metadata"]["task_family"]
    if family == "api2nl":
        graph = parse_graph_from_text(item["messages"][0]["content"], item["id"])
        request = clean_text(text_after_think(item["messages"][1]["content"]))
        out["messages"][0]["content"] = api2nl_user(out, graph)
        out["messages"][1]["content"] = f"{think(api2nl_steps(out))}\n\n{request}"
    elif family == "nl2api":
        graph = parse_graph_from_text(item["messages"][1]["content"], item["id"])
        request = request_from_nl2api_user(item["messages"][0]["content"])
        out["messages"][0]["content"] = nl2api_user(out, request)
        out["messages"][1]["content"] = nl2api_assistant(out, graph)
    else:
        out["messages"][0]["content"] = clean_text(out["messages"][0]["content"])
        out["messages"][1]["content"] = clean_text(out["messages"][1]["content"])
    return out


def compile_error(code: str, record_id: str) -> str | None:
    try:
        compile(code, record_id, "exec")
    except SyntaxError as exc:
        return str(exc)
    return None


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    users = [item["messages"][0]["content"] for item in rows]
    ids = [item["id"] for item in rows]
    nl2api_python_errors = []
    for item in rows:
        if item["metadata"].get("task_family") != "nl2api":
            continue
        code_match = CODE_RE.search(item["messages"][1]["content"])
        if not code_match:
            nl2api_python_errors.append({"id": item["id"], "error": "missing python block"})
            continue
        error = compile_error(code_match.group(1), item["id"])
        if error:
            nl2api_python_errors.append({"id": item["id"], "error": error})
    api2nl_prefixes = Counter(
        item["messages"][0]["content"].split("\n\n", 1)[0]
        for item in rows
        if item["metadata"].get("task_family") == "api2nl"
    )
    nl2api_prefixes = Counter(
        item["messages"][0]["content"].split("\n\n", 1)[0]
        for item in rows
        if item["metadata"].get("task_family") == "nl2api"
    )
    raw_text = json.dumps(rows, ensure_ascii=False, sort_keys=True)
    return {
        "records": len(rows),
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in rows)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in rows)),
        "domains": len(set(item["metadata"]["domain"] for item in rows)),
        "duplicate_ids": sorted(record_id for record_id, count in Counter(ids).items() if count > 1),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "api2nl_prefix_buckets": len(api2nl_prefixes),
        "api2nl_max_prefix_reuse": max(api2nl_prefixes.values(), default=0),
        "nl2api_prefix_buckets": len(nl2api_prefixes),
        "nl2api_max_prefix_reuse": max(nl2api_prefixes.values(), default=0),
        "old_api2nl_template_hits": sum(OLD_API2NL in user for user in users),
        "old_nl2api_template_hits": sum(OLD_NL2API in user for user in users),
        "local_demo_mentions": raw_text.count("local PyChrono demo"),
        "nl2api_visual_comment_hits": sum(
            "# visual:" in item["messages"][1]["content"]
            for item in rows
            if item["metadata"].get("task_family") == "nl2api"
        ),
        "nl2api_python_errors": nl2api_python_errors,
    }


def main() -> int:
    rows = [transform_record(item) for item in load_jsonl(INPUT_ALL)]
    code_rows = [item for item in rows if item["metadata"].get("task_family") == "nl2code"]
    write_jsonl(OUT_ALL, rows)
    write_jsonl(OUT_CODE, code_rows)
    summary = summarize(rows)
    summary.update({"export": str(OUT_ALL.relative_to(ROOT)), "code_export": str(OUT_CODE.relative_to(ROOT))})
    SUMMARY.write_text(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, ensure_ascii=False, sort_keys=True))
    failures = {
        key: summary[key]
        for key in [
            "duplicate_ids",
            "duplicate_user_prompts",
            "old_api2nl_template_hits",
            "old_nl2api_template_hits",
            "local_demo_mentions",
            "nl2api_visual_comment_hits",
            "nl2api_python_errors",
        ]
        if summary[key]
    }
    if summary["api2nl_max_prefix_reuse"] > 12 or summary["nl2api_max_prefix_reuse"] > 12:
        failures["prompt_prefix_reuse"] = {
            "api2nl_max": summary["api2nl_max_prefix_reuse"],
            "nl2api_max": summary["nl2api_max_prefix_reuse"],
        }
    if failures:
        raise RuntimeError(f"v1.1 quality failure: {failures}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
