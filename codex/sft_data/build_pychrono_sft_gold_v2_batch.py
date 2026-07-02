#!/usr/bin/env python3
from __future__ import annotations

import argparse
import importlib.util
import json
import re
from collections import OrderedDict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
BASE_GENERATOR = ROOT / "codex/sft_data/build_pychrono_sft_final.py"
PROVENANCE_RE = re.compile("exudyn", re.IGNORECASE)
API_RE = re.compile(r"\b(?:chrono|chronoirr)\.(Ch[A-Za-z0-9_]+)\b")


def load_base():
    spec = importlib.util.spec_from_file_location("build_pychrono_sft_final", BASE_GENERATOR)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {BASE_GENERATOR}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


BASE = load_base()


def scrub(text: str) -> str:
    text = PROVENANCE_RE.sub("PyChrono", text)
    text = re.sub(r"main/pythonDev/[^\\s`'\"]+", "the original Python demo", text)
    text = re.sub(r"Examples/[^\\s`'\"]+", "the original example", text)
    text = re.sub(r"TestModels/[^\\s`'\"]+", "the original test model", text)
    return text.strip()


def human_title(path: str) -> str:
    stem = Path(path).stem
    stem = PROVENANCE_RE.sub("pychrono", stem)
    words = re.sub(r"(?<!^)([A-Z])", r" \1", stem).replace("_", " ").replace("-", " ")
    return " ".join(words.split()).strip() or "PyChrono demo"


def extract_comments(text: str) -> list[str]:
    comments = []
    for line in text.splitlines()[:80]:
        s = line.strip()
        if not s.startswith("#"):
            continue
        body = scrub(s.lstrip("#").strip())
        if not body:
            continue
        if body.lower().startswith("reproduces"):
            continue
        comments.append(body)
    return comments


def mechanism_summary(source_path: str, text: str, domain: str) -> str:
    comments = extract_comments(text)
    if comments:
        summary = " ".join(comments[:5])
    else:
        summary = f"A {domain.replace('_', ' ')} PyChrono simulation with visible bodies and a short verification path."
    summary = re.sub(r"\bsource\b", "demo", summary, flags=re.IGNORECASE)
    summary = re.sub(r"\s+", " ", summary).strip()
    return summary[:420]


def clean_component_name(name: str) -> str | None:
    name = scrub(name)
    name = re.sub(r"\b[\w.-]+\.py\b", "", name)
    name = re.sub(r"\{[^}]+\}", "", name)
    name = name.replace("visualization", "marker")
    name = name.replace("DistanceConstraint", "distance constraint")
    name = re.sub(r"\s+", " ", name).strip(" -_:")
    if not name:
        return None
    lowered = name.lower()
    if any(word in lowered for word in ["background", "strip", "caption", "label", "legend", "title text"]):
        return None
    return name


def extract_names(text: str) -> list[str]:
    names = re.findall(r"SetName\(f?\"([^\"]+)\"\)", text)
    names += re.findall(r"name\s*=\s*\"([^\"]+)\"", text)
    cleaned = []
    seen = set()
    for name in names:
        name = clean_component_name(name)
        if not name or name in seen:
            continue
        seen.add(name)
        cleaned.append(name)
        if len(cleaned) >= 8:
            break
    return cleaned


def constants_text(constants: dict, max_items: int = 10) -> str:
    items = []
    for key, value in constants.items():
        if len(items) >= max_items:
            break
        if isinstance(value, (int, float, str, bool)):
            items.append(f"{key}={value}")
    return ", ".join(items)


def lower_first(text: str) -> str:
    text = text.strip()
    if not text:
        return text
    return text[:1].lower() + text[1:]


def behavior_phrase(summary: str) -> str:
    text = summary.strip()
    text = re.sub(r"^(the|this) demo is\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^(the|this) demo\s+", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\s+", " ", text).strip()
    return lower_first(text).rstrip(".")


def source_features(skel: dict, repo_root: Path) -> dict:
    meta = skel["metadata"]
    local = meta.get("local_source_file")
    path = repo_root / local if local else None
    text = path.read_text(encoding="utf-8", errors="replace") if path and path.exists() else skel["draft"].get("code_excerpt", "")
    api_tags = sorted(set(API_RE.findall(text)) | set(meta.get("api_tags", [])))
    names = extract_names(text)
    return {
        "local_source_file": local,
        "title": human_title(meta["source_file"]),
        "summary": mechanism_summary(local or meta["source_file"], text, meta["domain"]),
        "api_tags": api_tags,
        "component_names": names,
        "has_build_system": "def build_system" in text,
        "has_no_vis": "--no-vis" in text or "no_vis" in text,
        "has_update_visuals": "update_visuals" in text,
    }


def visual_rule(domain: str) -> str:
    if domain == "spring_damper":
        return "Give every ChLinkTSDA spring-damper a coil visual so the spring does not read as a rigid rod"
    if domain in {"joint_mechanism", "slider_crank", "robotics"}:
        return "Make joint axes, pin locations, sliders, or closure constraints inspectable with markers or guide geometry"
    if domain in {"contact", "particle"}:
        return "Keep contact material, friction, restitution, and collision-enabled shapes visible and explicit"
    if domain == "pendulum":
        return "Show the pivot, bob, and length cue while keeping the ChLinkDistance as the real constraint"
    return "Use visible bodies, reference markers, and a camera that frames the mechanism"


def task_think(meta: dict, feat: dict, family: str, variant: str) -> list[str]:
    domain = meta["domain"]
    apis = feat["api_tags"][:9]
    constants = constants_text(meta.get("constants", {}), 7)
    diagnostics = ", ".join(meta.get("diagnostics", [])) or "final state"
    components = ", ".join(feat["component_names"][:4]) if feat["component_names"] else "the main bodies and constraints"
    api_text = ", ".join(apis) if apis else "the required body, link, and visualization APIs"
    behavior = behavior_phrase(feat["summary"])
    parameter_step = (
        f"Keep the named parameters visible: {constants}"
        if constants and variant == "precise"
        else "Choose stable defaults and state the assumptions clearly"
    )
    if family == "api2nl":
        return [
            f"Identify the mechanism: {feat['summary']}",
            f"Extract the visible actors and constraints: {components}",
            f"Use {BASE.equation_for(domain)} as the physics cue that the user request should preserve",
            f"Translate API details such as {api_text} into plain engineering language",
            parameter_step,
            f"Ask for readable visualization and a no-vis diagnostic for {diagnostics}",
        ]
    if family == "nl2api":
        return [
            f"Translate the request into a PyChrono object graph for {behavior}",
            "Start with ChSystemNSC, gravity, solver/time-step settings, and named bodies",
            f"Map {components} to body entries, link entries, motors, springs, or contact material as needed",
            f"Attach core APIs: {api_text}",
            f"{visual_rule(domain)}",
            f"Add validation outputs for {diagnostics} before any code is written",
        ]
    if family == "nl2code":
        return [
            f"Build one reusable build_system() for {behavior}",
            f"Use {BASE.equation_for(domain)} as the numerical smoke-check relation",
            f"Create {components} as physical Chrono objects with visible geometry, mass, and initial state",
            f"Add the mechanism APIs: {api_text}",
            f"{visual_rule(domain)}",
            f"Run visual and --no-vis paths from the same model and print {diagnostics}",
            parameter_step,
        ]
    return [
        f"Keep the intended mechanism: {feat['summary']}",
        f"Check the physics relation {BASE.equation_for(domain)} rather than replacing the demo with a generic scene",
        f"Preserve API choices such as {api_text}",
        f"Repair the presentation issue: {visual_rule(domain)}",
        f"Add or keep --no-vis, --duration, and --step for automatic validation",
        f"Verify the repaired record by compiling the code and printing {diagnostics}",
    ]


def api_graph(meta: dict, feat: dict, precise: bool) -> dict:
    graph = BASE.object_graph(meta, precise)
    graph["mechanism"] = {
        "title": feat["title"],
        "summary": feat["summary"],
        "components": feat["component_names"],
        "source_apis": feat["api_tags"][:16],
    }
    graph["validation"] = {
        "needs_no_vis": True,
        "diagnostics": meta.get("diagnostics", []),
        "same_model_for_visual_and_headless": True,
    }
    return graph


def request_for(meta: dict, feat: dict, variant: str, family: str = "nl2code") -> str:
    title = feat["title"]
    summary = feat["summary"]
    behavior = behavior_phrase(summary)
    diagnostics = ", ".join(meta.get("diagnostics", [])) or "final state"
    constants = constants_text(meta.get("constants", {}), 8)
    parameter_tail = f" Use these parameters where they apply: {constants}." if constants else " Choose stable parameters and make them explicit."
    if family == "nl2api":
        if variant == "precise":
            return (
                f"Before writing code, give me a PyChrono API/object graph for {title}. It should model {behavior}"
                f"{parameter_tail} Include body visuals, spring or joint visual cues, and the headless diagnostics: {diagnostics}."
            )
        return (
            f"I am sketching a PyChrono demo for {title}. Can you outline the bodies, links, visualization pieces, "
            f"and no-vis checks I should use for this behavior: {behavior}"
        )
    if family == "nl2code":
        if variant == "precise":
            return (
                f"Write the complete PyChrono program for {title}. The mechanism should capture this behavior: {behavior}"
                f"{parameter_tail} Make the visual scene readable and add a `--no-vis` run that reports {diagnostics}."
            )
        starters = [
            f"I want a runnable PyChrono demo for {title}: {behavior}",
            f"Can you make a small but readable PyChrono script for {title}? It should show {behavior}",
            f"I need a quick PyChrono simulation of {title}. The important behavior is: {behavior}",
        ]
        idx = (len(title) + len(summary)) % len(starters)
        return starters[idx] + " Please include the viewer setup and a headless smoke check."
    if variant == "precise":
        return (
            f"Can you build a PyChrono simulation for {title}? The mechanism should capture this behavior: {behavior} "
            f"{parameter_tail} Add clear visualization for the bodies, markers or guides for the constraints, and a `--no-vis` run that reports {diagnostics}."
        )
    starters = [
        f"I want a PyChrono demo for {title}: {behavior}",
        f"Can you make a small but readable PyChrono version of {title}? It should show {behavior}",
        f"I need a quick PyChrono simulation of {title}. The important behavior is: {behavior}",
    ]
    idx = (len(title) + len(summary)) % len(starters)
    return starters[idx] + f" Please keep it easy to inspect and include a headless smoke check."


def inject_demo_note(code: str, feat: dict) -> str:
    note = (
        f"# Demo focus: {feat['title']}.\n"
        f"# Mechanism note: {feat['summary'][:240]}\n"
    )
    lines = code.splitlines()
    insert_at = 0
    while insert_at < len(lines) and (lines[insert_at].startswith("import ") or lines[insert_at].startswith("from ")):
        insert_at += 1
    lines.insert(insert_at, note.rstrip())
    return "\n".join(lines) + "\n"


def inject_variant_trace(code: str, meta: dict, feat: dict, variant: str) -> str:
    constants = constants_text(meta.get("constants", {}), 8)
    note = (
        f'REQUEST_STYLE = {json.dumps(variant)}\n'
        f'DEMO_TITLE = {json.dumps(feat["title"])}\n'
        f'PARAMETER_TRACE = {json.dumps(constants if constants else "stable defaults chosen in code")}\n'
    )
    if variant == "precise":
        note += "# Precise prompt mode: constants are kept explicit and echoed in the no-vis diagnostic.\n"
    else:
        note += "# Weak prompt mode: defaults are documented so the generated assumptions are inspectable.\n"
    lines = code.splitlines()
    insert_at = 0
    while insert_at < len(lines) and (
        lines[insert_at].startswith("import ")
        or lines[insert_at].startswith("from ")
        or lines[insert_at].startswith("# Demo focus:")
        or lines[insert_at].startswith("# Mechanism note:")
        or not lines[insert_at].strip()
    ):
        insert_at += 1
    lines.insert(insert_at, note.rstrip())
    traced = "\n".join(lines) + "\n"
    return traced.replace(
        'print(f"t={system.GetChTime():.4f}',
        'print(f"prompt_style={REQUEST_STYLE} t={system.GetChTime():.4f}',
        1,
    )


def clean_meta(meta: dict, feat: dict) -> dict:
    result = BASE.clean_meta(meta)
    result["quality_tier"] = "gold_v2"
    result["mechanism_title"] = feat["title"]
    result["mechanism_summary"] = feat["summary"]
    result["component_names"] = feat["component_names"]
    return result


def make_record(skel: dict, user: str, assistant: str, meta: dict) -> dict:
    record = {
        "id": skel["id"].replace("skeleton", "gold_v2"),
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": meta,
    }
    text = json.dumps(record, ensure_ascii=False)
    if PROVENANCE_RE.search(text):
        raise ValueError(f"provenance leak in {record['id']}")
    return record


def convert_record(skel: dict, repo_root: Path) -> dict:
    feat = source_features(skel, repo_root)
    meta = clean_meta(skel["metadata"], feat)
    family = skel["task_family"]
    variant = skel.get("variant", "weak")
    precise = variant == "precise"
    think = BASE.think_block(task_think(meta, feat, family, "precise" if precise else "weak"))
    req = request_for(meta, feat, "precise" if precise else "weak", family)

    if family == "api2nl":
        graph = api_graph(meta, feat, precise)
        user = (
            "Read this PyChrono mechanism sketch and write a natural user request for it. "
            f"Make it {'specific with parameters' if precise else 'short and realistic'}.\n\n"
            f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```"
        )
        return make_record(skel, user, f"{think}\n\n{req}", meta)

    if family == "nl2api":
        graph = api_graph(meta, feat, precise)
        assistant = (
            f"{think}\n\n"
            f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```\n\n"
            "This API graph preserves the mechanism-specific bodies, parameters, visualization cues, and validation outputs before writing code."
        )
        return make_record(skel, req, assistant, meta)

    if family == "nl2code":
        code = inject_variant_trace(inject_demo_note(BASE.code_for(meta, variant), feat), meta, feat, variant)
        assistant = (
            f"{think}\n\n"
            f"```python\n{code}```\n\n"
            "What this does:\n"
            f"It implements the {feat['title']} mechanism as a runnable PyChrono demo. The scene includes visible bodies and mechanism cues, while `--no-vis` runs the same model and prints {', '.join(meta.get('diagnostics', []))}.\n\n"
            "Run it:\n"
            "`python demo.py --no-vis --duration 0.2`"
        )
        return make_record(skel, req, assistant, meta)

    issue = repair_issue(meta, feat)
    user = (
        f"This PyChrono demo for {feat['title']} is meant to show {behavior_phrase(feat['summary'])} "
        f"but the training example needs a targeted quality repair: {issue} Please describe the fix."
    )
    assistant = (
        f"{think}\n\n"
        "Targeted repair:\n"
        f"- {issue}\n"
        "- Preserve the physical API choices from the source mechanism instead of replacing it with a generic demo.\n"
        "- Make every important body or constraint inspectable with a visible shape, marker, guide, or coil.\n"
        "- Add `--no-vis`, `--duration`, and `--step` so the generated code can be compiled and smoke-tested.\n"
        f"- Print mechanism-specific diagnostics: {', '.join(meta.get('diagnostics', []))}.\n"
        "- Keep comments focused on the physical relation, the PyChrono API choice, and the validation check."
    )
    return make_record(skel, user, assistant, meta)


def repair_issue(meta: dict, feat: dict) -> str:
    domain = meta["domain"]
    if domain == "spring_damper":
        return "verify each spring-damper has a coil visual and reports length/force instead of appearing as a plain segment."
    if domain == "pendulum":
        return "make the pivot, bob, and length constraint visible, then report constraint length error in headless mode."
    if domain == "slider_crank":
        return "mark the crank center, pin joints, connecting rod, piston guide, motor angle, and piston travel."
    if domain in {"joint_mechanism", "robotics"}:
        return "show joint axes and closure constraints clearly enough to understand the mechanism motion."
    if domain in {"contact", "particle"}:
        return "make contact materials and collision bodies explicit, then report contact or height diagnostics."
    return "make the moving body, reference frame, camera, and no-vis diagnostic specific to this mechanism."


def selected_sources(skeleton_path: Path, batch_size: int, batch_index: int) -> set[str]:
    ordered = []
    seen = set()
    for line in skeleton_path.open(encoding="utf-8"):
        skel = json.loads(line)
        src = skel["metadata"].get("local_source_file") or skel["metadata"]["source_file"]
        if src not in seen:
            seen.add(src)
            ordered.append(src)
    start = batch_index * batch_size
    return set(ordered[start : start + batch_size])


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skeleton", required=True)
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--out", required=True)
    parser.add_argument("--batch-index", type=int, default=0)
    parser.add_argument("--batch-size", type=int, default=24)
    args = parser.parse_args()

    skeleton = Path(args.skeleton)
    repo_root = Path(args.repo_root).resolve()
    keep_sources = selected_sources(skeleton, args.batch_size, args.batch_index)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    manifest_path = out.with_suffix(".sources.json")

    count = 0
    source_count = OrderedDict()
    with skeleton.open(encoding="utf-8") as inp, out.open("w", encoding="utf-8") as f:
        for line in inp:
            skel = json.loads(line)
            src = skel["metadata"].get("local_source_file") or skel["metadata"]["source_file"]
            if src not in keep_sources:
                continue
            record = convert_record(skel, repo_root)
            f.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            count += 1
            source_count[src] = source_count.get(src, 0) + 1

    manifest_path.write_text(
        json.dumps({"batch_index": args.batch_index, "batch_size": args.batch_size, "sources": list(source_count)}, indent=2)
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {count} gold v2 records from {len(source_count)} sources to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
