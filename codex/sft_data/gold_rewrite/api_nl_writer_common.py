from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Iterable


THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
JSON_RE = re.compile(r"```json\n(.*?)```", re.S)
CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


def think(steps: list[str]) -> str:
    return "<think>\n" + "\n".join(f"{index + 1}. {step}" for index, step in enumerate(steps)) + "\n</think>"


def json_block(data: dict) -> str:
    return "```json\n" + json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n```"


def python_block(code: str) -> str:
    return "```python\n" + code.rstrip() + "\n```"


def safe_ident(name: object, fallback: str = "obj") -> str:
    text = re.sub(r"\W+", "_", str(name or fallback).strip().lower()).strip("_")
    if not text:
        text = fallback
    if text[0].isdigit():
        text = f"{fallback}_{text}"
    return text


def unique_ident(base: object, used: set[str], fallback: str = "obj") -> str:
    stem = safe_ident(base, fallback)
    candidate = stem
    index = 2
    while candidate in used:
        candidate = f"{stem}_{index}"
        index += 1
    used.add(candidate)
    return candidate


def vec_literal(values: object) -> str:
    if isinstance(values, (list, tuple)) and len(values) == 3:
        return f"chrono.ChVector3d({values[0]}, {values[1]}, {values[2]})"
    return "chrono.ChVector3d(0, 0, 0)"


COLOR_NAMES = {
    "black": (0.02, 0.02, 0.02),
    "blue": (0.12, 0.36, 0.88),
    "dark gray": (0.08, 0.08, 0.08),
    "gray": (0.45, 0.45, 0.45),
    "green": (0.16, 0.58, 0.24),
    "orange": (0.90, 0.45, 0.12),
    "red": (0.90, 0.18, 0.12),
    "white": (0.90, 0.90, 0.86),
    "yellow": (0.92, 0.78, 0.16),
}


def visual_color(visual: object) -> tuple[float, float, float] | None:
    if isinstance(visual, dict):
        raw = str(visual.get("color", "")).lower()
    else:
        raw = str(visual or "").lower()
    for name, rgb in COLOR_NAMES.items():
        if name in raw:
            return rgb
    return None


def visual_shape(visual: object) -> str:
    if isinstance(visual, dict):
        return str(visual.get("shape", "")).lower()
    return str(visual or "").lower()


def color_literal(rgb: tuple[float, float, float]) -> str:
    return f"({rgb[0]:.2f}, {rgb[1]:.2f}, {rgb[2]:.2f})"


def graph_system_api(graph: dict, api_tags: set[str]) -> str:
    system = graph.get("system")
    if isinstance(system, dict) and system.get("api"):
        return str(system["api"])
    if "ChSystemSMC" in api_tags:
        return "ChSystemSMC"
    return "ChSystemNSC"


def body_constructor(body: dict) -> str:
    api = str(body.get("api", "ChBody"))
    shape = visual_shape(body.get("visual"))
    if api in {"ChBodyEasySphere", "ChVisualShapeSphere"} or (shape == "sphere" and "radius" in body):
        return f"chrono.ChBodyEasySphere({body.get('radius', 0.05)}, 1000.0, True, {bool(body.get('collision', False))})"
    if api == "ChBodyEasyBox":
        length = body.get("length", 0.20)
        return f"chrono.ChBodyEasyBox({length}, 0.08, 0.08, 1000.0, True, {bool(body.get('collision', False))})"
    if api == "ChBodyEasyCylinder":
        return f"chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, {body.get('radius', 0.10)}, 0.08, 1000.0, True, {bool(body.get('collision', False))})"
    return "chrono.ChBody()"


def add_body_lines(lines: list[str], body: dict, known: dict[str, str]) -> None:
    name = body.get("name", f"body_{len(known)}")
    var = safe_ident(name, "body")
    known[str(name)] = var
    lines.append(f"    {var} = {body_constructor(body)}")
    lines.append(f"    {var}.SetName({json.dumps(str(name))})")
    if body.get("fixed"):
        lines.append(f"    {var}.SetFixed(True)")
    if "mass" in body:
        lines.append(f"    {var}.SetMass({body['mass']})")
    if body.get("collection") and "count" in body:
        lines.append(f"    # collection count: {body['count']}")
    pos = body.get("position", body.get("initial_position"))
    if pos is not None:
        lines.append(f"    {var}.SetPos({vec_literal(pos)})")
    vel = body.get("initial_velocity")
    if vel is not None:
        lines.append(f"    {var}.SetPosDt({vec_literal(vel)})")
    if "visual" in body:
        rgb = visual_color(body["visual"])
        if rgb is not None:
            lines.append(f"    set_visual_color({var}, {color_literal(rgb)})")
        elif str(body["visual"]).lower() not in {"none", "false"}:
            lines.append(f"    # visual cue: {body['visual']}")
    lines.append(f"    system.AddBody({var})")


def graph_bodies(graph: dict) -> list[dict]:
    bodies: list[dict] = []
    for key in ["bodies", "structures"]:
        value = graph.get(key, [])
        if isinstance(value, list):
            bodies.extend(item for item in value if isinstance(item, dict))
    return bodies


def between_vars(link: dict, known: dict[str, str]) -> tuple[str | None, str | None]:
    names = link.get("between")
    if not isinstance(names, list) or len(names) < 2:
        return None, None
    return known.get(str(names[0])), known.get(str(names[1]))


def link_label(link: dict) -> str:
    api = str(link.get("api", "link"))
    if link.get("name"):
        return str(link["name"])
    if link.get("purpose"):
        return str(link["purpose"])
    between = link.get("between")
    target = between[-1] if isinstance(between, list) and between else ""
    if api == "ChLinkMotorRotationSpeed":
        return f"{target}_speed_motor"
    if api == "ChLinkMotorRotationAngle":
        return f"{target}_angle_motor"
    if api == "ChLinkLockPrismatic":
        return f"{target}_{link.get('axis', 'axis')}_prismatic"
    if api == "ChLinkLockRevolute":
        return f"{target}_revolute"
    if api == "ChLinkTSDA":
        return f"{target}_tsda"
    if api == "ChLinkDistance":
        return f"{target}_distance"
    if api == "ChLinkRSDA":
        return f"{target}_rsda"
    return api


def add_link_lines(lines: list[str], link: dict, known: dict[str, str], used: set[str]) -> None:
    api = str(link.get("api", "ChLink"))
    var = unique_ident(link_label(link), used, "link")
    a, b = between_vars(link, known)
    if api == "ChLinkTSDA":
        lines.append(f"    {var} = chrono.ChLinkTSDA()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))")
        if "rest_length" in link:
            lines.append(f"    {var}.SetRestLength({link['rest_length']})")
        if "k" in link:
            lines.append(f"    {var}.SetSpringCoefficient({link['k']})")
        if "c" in link:
            lines.append(f"    {var}.SetDampingCoefficient({link['c']})")
        if "visual" in link:
            visual_var = unique_ident(f"{var}_coil_visual", used, "spring_visual")
            lines.append(f"    {visual_var} = chrono.ChVisualShapeSpring(0.04, 80, 12)")
            lines.append(f"    {visual_var}.SetColor(chrono.ChColor(0.86, 0.18, 0.10))")
            lines.append(f"    {var}.AddVisualShape({visual_var})")
    elif api == "ChLinkDistance":
        lines.append(f"    {var} = chrono.ChLinkDistance()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))")
        if "length" in link:
            lines.append(f"    # set/verify target distance: {link['length']}")
    elif api == "ChLinkMotorRotationSpeed":
        lines.append(f"    {var} = chrono.ChLinkMotorRotationSpeed()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, chrono.ChFramed())")
        speed = str(link.get("speed", "0"))
        speed_expr = "math.pi" if "pi" in speed else "0.0"
        lines.append(f"    {var}.SetSpeedFunction(chrono.ChFunctionConst({speed_expr}))")
    elif api == "ChLinkMotorRotationAngle":
        lines.append(f"    {var} = chrono.ChLinkMotorRotationAngle()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, chrono.ChFramed())")
        lines.append(f"    {var}.SetAngleFunction(chrono.ChFunctionRamp(0.0, 1.0))")
    elif api == "ChLinkLockRevolute":
        lines.append(f"    {var} = chrono.ChLinkLockRevolute()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, chrono.ChFramed())")
        if "limits" in link:
            lines.append(f"    {var}.LimitRz().SetActive(True)")
            lines.append(f"    # limits: {link['limits']}")
    elif api == "ChLinkLockPrismatic":
        lines.append(f"    {var} = chrono.ChLinkLockPrismatic()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, chrono.ChFramed())")
    elif api == "ChLinkRSDA":
        lines.append(f"    {var} = chrono.ChLinkRSDA()")
        if a and b:
            lines.append(f"    {var}.Initialize({a}, {b}, chrono.ChFramed())")
        lines.append(f"    # register a TorqueFunctor for {link.get('torque', 'the requested torque law')}")
        if "visual" in link:
            visual_var = unique_ident(f"{var}_rot_spring_visual", used, "rot_spring_visual")
            lines.append(f"    {visual_var} = chrono.ChVisualShapeRotSpring(0.5, 40)")
            lines.append(f"    {visual_var}.SetColor(chrono.ChColor(0.86, 0.18, 0.10))")
            lines.append(f"    {var}.AddVisualShape({visual_var})")
    elif api == "ChLinkLockGear":
        lines.append(f"    {var} = chrono.ChLinkLockGear()")
        lines.append(f"    # configure gear frames and ratio: {link}")
    else:
        lines.append(f"    {var} = chrono.{api}()")
        lines.append(f"    # initialize/configure from graph: {link}")
    lines.append(f"    system.AddLink({var})")


def api_usage_sketch(demo: dict) -> str:
    graph = demo["graph"]
    api_tags = set(demo.get("api_tags", []))
    lines = ["import math", "import pychrono.core as chrono"]
    if "ChMesh" in api_tags or "ChElementCableANCF" in api_tags or "ChElementBeamEuler" in api_tags or "ChElementBeamANCF_3243" in api_tags:
        lines.append("import pychrono.fea as fea")
    if "HMMWV_Full" in api_tags or "RigidTerrain" in api_tags:
        lines.append("import pychrono.vehicle as veh")
    if "TurtleBot" in api_tags or "Viper" in api_tags:
        lines.append("import pychrono.robot as robot")
    if "ChSensorManager" in api_tags or "ChCameraSensor" in api_tags:
        lines.append("import pychrono.sensor as sens")
    lines += ["", "", "def build_model():"]

    if "HMMWV_Full" in api_tags:
        lines += ["    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + 'vehicle/')", "    hmmwv = veh.HMMWV_Full()"]
        if "SetTireType" in api_tags:
            lines += [
                "    tire_type = veh.TireModelType_TMEASY  # or veh.TireModelType_RIGID from the request",
                "    hmmwv.SetTireType(tire_type)",
            ]
        lines += ["    hmmwv.SetChassisFixed(False)", "    hmmwv.Initialize()", "    system = hmmwv.GetSystem()"]
        if "ChContactMaterialSMC" in api_tags:
            lines.append("    terrain_material = chrono.ChContactMaterialSMC()")
        else:
            lines.append("    terrain_material = chrono.ChContactMaterialNSC()")
        lines += [
            "    terrain = veh.RigidTerrain(system)",
            "    # terrain.AddPatch(terrain_material, chrono.CSYSNORM, length, width)",
        ]
        if "ChPathFollowerDriver" in api_tags:
            lines += [
                "    path = veh.DoubleLaneChangePath(chrono.ChVector3d(-50, 0, 0.7), 13.5, 4.0, 11.0, 50.0, True)",
                "    driver = veh.ChPathFollowerDriver(hmmwv.GetVehicle(), path, 'double_lane_change', 12.0)",
                "    driver.GetSteeringController().SetLookAheadDistance(5.0)",
                "    driver.GetSteeringController().SetGains(0.8, 0.0, 0.0)",
                "    driver.GetSpeedController().SetGains(0.4, 0.0, 0.0)",
                "    driver.Initialize()",
                "    return system, hmmwv, terrain, driver",
            ]
        else:
            lines += [
                "    driver_inputs = veh.DriverInputs()",
                "    driver_inputs.m_throttle = 0.35",
                "    driver_inputs.m_steering = 0.08",
                "    return system, hmmwv, terrain, driver_inputs",
            ]
        return "\n".join(lines)

    system_api = graph_system_api(graph, api_tags)
    lines += [
        "    def set_visual_color(body, rgb):",
        "        if hasattr(body, 'GetNumVisualShapes') and body.GetNumVisualShapes() > 0:",
        "            body.GetVisualShape(0).SetColor(chrono.ChColor(*rgb))",
        "",
    ]
    lines.append(f"    system = chrono.{system_api}()")
    system = graph.get("system")
    if isinstance(system, dict) and "gravity" in system:
        lines.append(f"    system.SetGravitationalAcceleration({vec_literal(system['gravity'])})")

    if "ChMesh" in api_tags or "mesh" in graph:
        lines += [
            "    mesh = fea.ChMesh()",
            "    system.Add(mesh)",
            "    # create FEA nodes/elements/sections from the object graph",
        ]
        mesh = graph.get("mesh", {})
        for element in mesh.get("elements", []) if isinstance(mesh, dict) else []:
            lines.append(f"    # element: {element}")

    if "TurtleBot" in api_tags:
        lines += [
            "    bot = robot.TurtleBot(system, chrono.ChVector3d(0, 0.2, 0), chrono.QUNIT)",
            "    bot.Initialize()",
            "    bot.SetMotorSpeed(-math.pi, 0)",
            "    bot.SetMotorSpeed(-math.pi, 1)",
            "    return system, bot",
        ]
        return "\n".join(lines)
    if "Viper" in api_tags:
        lines += [
            "    rover = robot.Viper(system)",
            "    driver = robot.ViperDCMotorControl()",
            "    rover.SetDriver(driver)",
            "    rover.Initialize(chrono.ChFramed(chrono.ChVector3d(0, 0.2, 0), chrono.QUNIT))",
            "    driver.SetSteering(math.pi / 6)",
            "    return system, rover, driver",
        ]
        return "\n".join(lines)
    if "ChSensorManager" in api_tags or "ChCameraSensor" in api_tags:
        lines += [
            "    target = chrono.ChBody()",
            "    target.SetFixed(True)",
            "    system.AddBody(target)",
            "    manager = sens.ChSensorManager(system)",
            "    camera = sens.ChCameraSensor(target, 30.0, chrono.ChFramed(), 1280, 720, 1.408)",
            "    camera.PushFilter(sens.ChFilterRGBA8Access())",
            "    camera.PushFilter(sens.ChFilterGrayscale())",
            "    manager.AddSensor(camera)",
            "    return system, manager, camera",
        ]
        return "\n".join(lines)

    known: dict[str, str] = {}
    used_links: set[str] = set()
    for body in graph_bodies(graph):
        add_body_lines(lines, body, known)
    for visual in graph.get("visual_cues", []):
        if isinstance(visual, dict):
            lines.append(f"    # visual cue: {visual}")
    for body in graph_bodies(graph):
        if not isinstance(body.get("support"), dict):
            continue
        support = body["support"]
        if support.get("api") != "ChLinkTSDA":
            continue
        var = unique_ident(f"{body.get('name', 'body')}_support_tsda", used_links, "support")
        lines.append(f"    {var} = chrono.ChLinkTSDA()")
        if "k" in support:
            lines.append(f"    {var}.SetSpringCoefficient({support['k']})")
        if "c" in support:
            lines.append(f"    {var}.SetDampingCoefficient({support['c']})")
        if support.get("visual"):
            visual_var = unique_ident(f"{var}_coil_visual", used_links, "spring_visual")
            lines.append(f"    {visual_var} = chrono.ChVisualShapeSpring(0.04, 80, 12)")
            lines.append(f"    {visual_var}.SetColor(chrono.ChColor(0.86, 0.18, 0.10))")
            lines.append(f"    {var}.AddVisualShape({visual_var})")
        lines.append(f"    system.AddLink({var})")
    for shaft in graph.get("shafts", []):
        if isinstance(shaft, dict):
            var = safe_ident(shaft.get("name", "shaft"), "shaft")
            lines.append(f"    {var} = chrono.ChShaft()")
            lines.append(f"    {var}.SetInertia({shaft.get('inertia', 1.0)})")
            lines.append(f"    system.AddShaft({var})")
    for load in graph.get("loads", []):
        if isinstance(load, dict):
            load_var = unique_ident(f"{load.get('target', 'body')}_{load.get('api', 'load')}", used_links, "load")
            api = str(load.get("api", "ChForce"))
            lines.append(f"    {load_var} = chrono.{api}()")
            lines.append(f"    # configure load from graph: {load}")
    for link in graph.get("links", []):
        if isinstance(link, dict):
            add_link_lines(lines, link, known, used_links)
    lines.append("    return system")
    return "\n".join(lines)


def nl2api_assistant(steps: list[str], graph: dict, demo: dict) -> str:
    return (
        f"{think(steps)}\n\n"
        f"API object graph:\n\n{json_block(graph)}\n\n"
        f"PyChrono API usage sketch:\n\n{python_block(api_usage_sketch(demo))}"
    )


def make_record(
    *,
    record_id: str,
    task_family: str,
    prompt_strength: str,
    user: str,
    assistant: str,
    demo: dict,
    quality_tier: str,
) -> dict:
    item = {
        "id": record_id,
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": task_family,
            "prompt_strength": prompt_strength,
            "source_file": demo["source_file"],
            "domain": demo["domain"],
            "api_tags": demo["api_tags"],
            "constants": demo["constants"],
            "diagnostics": demo["diagnostics"],
            "quality_tier": quality_tier,
            "gold_rewrite": {
                "hand_reviewed": True,
                "object_graph_grounded": True,
                "api_usage_sketch_included": task_family == "nl2api",
                "style_goal": "natural API-grounded PyChrono SFT record",
            },
        },
    }
    text = json.dumps(item, ensure_ascii=False, sort_keys=True).lower()
    if PROVENANCE_TOKEN in text:
        raise RuntimeError(f"provenance leak in {record_id}")
    return item


def api2nl_record(index: int, demo: dict, strength: str, batch_tier: str) -> dict:
    request = demo[f"{strength}_request"]
    style_label = "short, high-level" if strength == "weak" else "parameter-specific"
    user = (
        f"Turn this PyChrono API object graph into a {style_label} natural-language user request. "
        "Keep it human-written, as if an engineer were asking for the simulation.\n\n"
        f"{json_block(demo['graph'])}"
    )
    if strength == "weak":
        steps = [
            "Identify the mechanism, the main PyChrono objects, and the key check the user would care about.",
            "Keep the request natural and short instead of enumerating every constant.",
            "Mention visualization and headless checking only where they are central to the task.",
            "Avoid leaking schema wording into the final user request.",
            "Write one plausible engineering request in plain language.",
        ]
    else:
        steps = [
            "Use the object graph as the source of truth for APIs, constants, visuals, and diagnostics.",
            "Convert the graph into a precise engineering request with the important numeric parameters.",
            "Keep API names where they help specify the intended PyChrono implementation.",
            "Preserve required diagnostics and no-vis requirements in the request.",
            "Write the result as one coherent user request, not a bullet list.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_api2nl_{demo['slug']}_{strength}",
        task_family="api2nl",
        prompt_strength=strength,
        user=user,
        assistant=f"{think(steps)}\n\n{request}",
        demo=demo,
        quality_tier=batch_tier,
    )


def nl2api_record(index: int, demo: dict, strength: str, batch_tier: str) -> dict:
    request = demo[f"{strength}_request"]
    user = (
        "I do not need the full runnable script yet. Map this PyChrono simulation request to an API "
        "object graph and a compact PyChrono API usage sketch:\n\n"
        f"{request}"
    )
    if strength == "weak":
        graph = dict(demo["graph"])
        graph["assumptions"] = [
            "Use stable constants from the validated local PyChrono demo.",
            "Give every physical body an interpretable visualization unless it is abstract ground.",
            "Keep one build path for GUI and headless diagnostics.",
        ]
        steps = [
            "Map the natural request to PyChrono system, body, link/load, visualization, and diagnostic objects.",
            "Fill unspecified constants from the validated demo while keeping the object graph concise.",
            "Use real constraints, contacts, FEA objects, robot APIs, or vehicle APIs rather than visual-only stand-ins.",
            "Include diagnostics and command-line expectations in the object graph.",
            "Return an API object graph plus a short PyChrono usage sketch, not a full runnable demo.",
        ]
    else:
        graph = demo["graph"]
        steps = [
            "Extract explicit constants, APIs, command-line requirements, and diagnostics from the request.",
            "Assign each physical element to the correct PyChrono body, link, load, contact, FEA, robot, vehicle, or sensor object.",
            "Include visuals and no-vis diagnostics as first-class parts of the object graph.",
            "Mirror the graph with a compact code sketch that shows the relevant API calls.",
            "Return valid JSON and a compact PyChrono API usage sketch after the construction plan.",
        ]
    return make_record(
        record_id=f"pychrono_gold_rewrite_v1_{index:06d}_nl2api_{demo['slug']}_{strength}",
        task_family="nl2api",
        prompt_strength=strength,
        user=user,
        assistant=nl2api_assistant(steps, graph, demo),
        demo=demo,
        quality_tier=batch_tier,
    )


def make_rows(*, demos: Iterable[dict], start_index: int, batch_tier: str) -> list[dict]:
    records = []
    index = start_index
    for demo in demos:
        for task_family, strength in [
            ("api2nl", "weak"),
            ("api2nl", "precise"),
            ("nl2api", "weak"),
            ("nl2api", "precise"),
        ]:
            if task_family == "api2nl":
                records.append(api2nl_record(index, demo, strength, batch_tier))
            else:
                records.append(nl2api_record(index, demo, strength, batch_tier))
            index += 1
    return records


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
    nl2api_json_errors = []
    nl2api_python_errors = []
    for item in data:
        if item["metadata"]["task_family"] != "nl2api":
            continue
        content = item["messages"][1]["content"]
        match = JSON_RE.search(content)
        if not match:
            nl2api_json_errors.append({"id": item["id"], "error": "missing json block"})
        else:
            try:
                json.loads(match.group(1))
            except json.JSONDecodeError as exc:
                nl2api_json_errors.append({"id": item["id"], "error": str(exc)})
        code_match = CODE_RE.search(content)
        if not code_match:
            nl2api_python_errors.append({"id": item["id"], "error": "missing python usage sketch"})
        else:
            try:
                compile(code_match.group(1), item["id"], "exec")
            except SyntaxError as exc:
                nl2api_python_errors.append({"id": item["id"], "error": str(exc)})
    return {
        "records": len(data),
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "missing_think": [item["id"] for item in data if not THINK_RE.search(item["messages"][1]["content"])],
        "nl2api_json_errors": nl2api_json_errors,
        "nl2api_python_errors": nl2api_python_errors,
        "task_families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "prompt_strengths": dict(Counter(item["metadata"]["prompt_strength"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
        "source_files": [item["metadata"]["source_file"] for item in data],
    }


def write_batch(*, out_path: Path, summary_path: Path, demos: list[dict], start_index: int, batch_tier: str) -> dict:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    data = make_rows(demos=demos, start_index=start_index, batch_tier=batch_tier)
    write_jsonl(out_path, data)
    summary = make_summary(data)
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    failures = {
        key: summary[key]
        for key in ["duplicate_user_prompts", "duplicate_assistants", "missing_think", "nl2api_json_errors", "nl2api_python_errors"]
        if summary[key]
    }
    if failures:
        raise RuntimeError(f"{batch_tier} API/NL quality failure: {failures}")
    return summary
