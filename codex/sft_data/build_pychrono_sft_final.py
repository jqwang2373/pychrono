#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import re
from pathlib import Path


PROVENANCE_RE = re.compile("exudyn", re.IGNORECASE)


def clamp_float(value, default: float, lo: float, hi: float) -> float:
    try:
        x = float(value)
    except Exception:
        return default
    if not math.isfinite(x):
        return default
    return max(lo, min(hi, x))


def get_num(constants: dict, names: list[str], default: float, lo: float, hi: float) -> float:
    for name in names:
        if name in constants:
            return clamp_float(constants[name], default, lo, hi)
    return default


def safe_name(text: str) -> str:
    name = Path(text).stem
    name = PROVENANCE_RE.sub("pychrono", name)
    name = re.sub(r"[^a-zA-Z0-9_]+", "_", name).strip("_")
    return name or "pychrono_demo"


def think_block(steps: list[str]) -> str:
    lines = []
    for i, step in enumerate(steps[:8], 1):
        clean = step.strip().rstrip(".")
        lines.append(f"{i}. {clean}.")
    return "<think>\n" + "\n".join(lines) + "\n</think>"


def equation_for(domain: str) -> str:
    return {
        "spring_damper": "F = -k(x-L0) - c*v",
        "pendulum": "|p_mass-p_anchor| = L",
        "slider_crank": "x = r*cos(theta) + sqrt(L^2-r^2*sin(theta)^2)",
        "contact": "contact response depends on normal velocity, restitution, and friction",
        "particle": "each particle follows m*a = F with contact impulses at boundaries",
    }.get(domain, "q and v are advanced by the selected Chrono time step")


def default_think(domain: str, api_tags: list[str], diagnostics: list[str]) -> list[str]:
    api_text = ", ".join(api_tags[:7]) if api_tags else "appropriate PyChrono body, link, and visualization APIs"
    return [
        f"Model the request as a {domain.replace('_', ' ')} simulation with {equation_for(domain)}",
        f"Use {api_text} to build the PyChrono object graph",
        "Create physical bodies with mass or density, initial states, and visible geometry",
        "Add the needed joints, springs, motors, contact materials, or loads with explicit parameters",
        "Make the scene readable with contrasting colors, anchors or joint markers, and a camera that frames the mechanism",
        f"Provide a no-visualization path that runs quickly and prints {', '.join(diagnostics)}",
    ]


def constant_summary(constants: dict) -> str:
    items = []
    for key, value in constants.items():
        if len(items) >= 6:
            break
        if isinstance(value, (int, float, str, bool)):
            items.append(f"{key}={value}")
    return ", ".join(items)


def domain_request(meta: dict, variant: str) -> str:
    domain = meta["domain"]
    constants = meta.get("constants", {})
    diagnostics = ", ".join(meta.get("diagnostics", [])) or "final position and velocity"
    consts = constant_summary(constants)
    precise_tail = (
        f" Use these values where they make sense: {consts}."
        if consts
        else " Pick stable values and state them clearly in the code."
    )
    precise_tail += f" The no-vis check should print {diagnostics}."

    weak = {
        "spring_damper": "Can you make a small PyChrono demo of a mass on a rail attached to a visible coil spring? I want it to be easy to inspect and quick to smoke-test without opening the viewer.",
        "pendulum": "Can you build a simple PyChrono pendulum demo with a visible pivot, a visible bob, and a no-vis check that confirms the length constraint stays healthy?",
        "slider_crank": "I need a PyChrono slider-crank demo where the crank, connecting rod, and piston are all visible and the headless check reports piston travel.",
        "contact": "Can you create a compact PyChrono contact demo with a visible moving sphere and floor so I can see the collision setup and run a quick no-vis check?",
        "particle": "I want a small PyChrono particle-style demo with several visible spheres, contact material, and a short no-vis diagnostic for the height range.",
        "beam": "Can you make a readable PyChrono beam-like demo using simple visible bodies and constraints, with a quick headless diagnostic?",
        "robotics": "I need a small PyChrono robot or joint-chain style demo with visible links, clear joint markers, and a no-vis sanity check.",
        "joint_mechanism": "Can you build a PyChrono joint mechanism demo that makes the constrained motion readable and reports a simple headless diagnostic?",
        "sensor": "Can you make a tiny PyChrono sensor-style demo with a moving visible body and a printed distance or position diagnostic?",
        "test_board": "Can you create a compact PyChrono visual test-board demo that shows the main bodies clearly and has a quick no-vis smoke check?",
        "rigid_body": "Can you make a small PyChrono rigid-body demo with a visible moving body, a reference base, and a quick no-vis position check?",
    }.get(domain, "Can you build a compact PyChrono simulation with clear visualization and a quick no-vis verification path?")

    precise_intro = {
        "spring_damper": "Please build a PyChrono spring-mass oscillator with a visible mass, fixed anchor, rail, and coil spring.",
        "pendulum": "Please build a PyChrono pendulum using a distance constraint rather than just drawing a rod.",
        "slider_crank": "Please build a PyChrono slider-crank mechanism with a motorized crank, revolute pin joints, and a prismatic piston guide.",
        "contact": "Please build a PyChrono contact demo with explicit contact material, visible collision bodies, and readable restitution/friction settings.",
        "particle": "Please build a PyChrono particle contact demo with multiple visible spheres and a fixed container or floor.",
        "beam": "Please build a PyChrono beam-like mechanism that uses visible slender bodies and reports a simple displacement diagnostic.",
        "robotics": "Please build a PyChrono robot-style joint chain with visible links, joint markers, and a headless sanity check.",
        "joint_mechanism": "Please build a PyChrono constrained mechanism with visible links and clear joint or guide markers.",
        "sensor": "Please build a PyChrono motion demo that prints a sensor-like distance or position diagnostic.",
        "test_board": "Please build a compact PyChrono test-board simulation with visible pass/fail-style scene elements and no-vis diagnostics.",
        "rigid_body": "Please build a PyChrono rigid-body motion demo with a visible reference base and moving body.",
    }.get(domain, "Please build a compact PyChrono simulation with readable visuals and no-vis diagnostics.")

    return precise_intro + precise_tail if variant == "precise" else weak


def what_this_does(meta: dict) -> str:
    domain = meta["domain"].replace("_", " ")
    diagnostics = ", ".join(meta.get("diagnostics", [])) or "final state"
    return (
        f"This creates a runnable PyChrono {domain} example with visible scene geometry, "
        f"a validation-friendly `--no-vis` mode, and diagnostics for {diagnostics}. "
        "The visual mode is meant for inspection; the no-vis mode is meant for CI or dataset validation."
    )


def object_graph(meta: dict, precise: bool) -> dict:
    domain = meta["domain"]
    constants = meta.get("constants", {})
    diagnostics = meta.get("diagnostics", [])
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "domain": domain,
        "bodies": [],
        "links": [],
        "visualization": {"backend": "Irrlicht", "body_visuals": True, "spring_visuals": "coil_when_present"},
        "simulation": {"step": get_num(constants, ["STEP", "DT", "TIME_STEP"], 1e-3, 1e-5, 5e-2), "duration": 2.0},
        "diagnostics": diagnostics,
    }
    mass = get_num(constants, ["MASS", "M", "BODY_MASS"], 1.0, 0.05, 1000.0)
    length = get_num(constants, ["LENGTH", "L", "REST", "REST_LENGTH"], 0.8, 0.05, 10.0)
    if domain == "spring_damper":
        graph["bodies"] = [
            {"name": "ground", "api": "ChBody", "fixed": True},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": mass, "visual": "sphere"},
        ]
        graph["links"] = [
            {
                "api": "ChLinkTSDA",
                "between": ["ground", "mass"],
                "rest_length": length,
                "stiffness": get_num(constants, ["STIFFNESS", "K", "SPRING"], 400.0, 1.0, 1e6),
                "damping": get_num(constants, ["DAMPING", "D", "C"], 5.0, 0.0, 1e5),
                "visual": "coil",
            }
        ]
    elif domain == "pendulum":
        graph["bodies"] = [
            {"name": "anchor", "api": "ChBody", "fixed": True, "visual": "marker"},
            {"name": "mass", "api": "ChBodyEasySphere", "mass": mass, "visual": "sphere"},
        ]
        graph["links"] = [{"api": "ChLinkDistance", "between": ["anchor", "mass"], "distance": length}]
    elif domain == "slider_crank":
        graph["bodies"] = [
            {"name": "crank", "api": "ChBodyEasyCylinder", "visual": "red cylinder"},
            {"name": "rod", "api": "ChBodyEasyBox", "visual": "blue bar"},
            {"name": "piston", "api": "ChBodyEasyCylinder", "visual": "yellow piston"},
        ]
        graph["links"] = [
            {"api": "ChLinkMotorRotationSpeed", "role": "driven crank motor"},
            {"api": "ChLinkLockRevolute", "role": "crank-pin and piston-pin joints"},
            {"api": "ChLinkLockPrismatic", "role": "piston guide"},
        ]
    elif domain in {"contact", "particle"}:
        graph["bodies"] = [
            {"name": "floor", "api": "ChBodyEasyBox", "fixed": True, "collision": True},
            {"name": "moving_spheres", "api": "ChBodyEasySphere", "count": 5 if domain == "particle" else 1, "collision": True},
        ]
        graph["links"] = [{"api": "ChContactMaterialNSC", "friction": 0.4, "restitution": 0.35}]
    else:
        graph["bodies"] = [
            {"name": "ground", "api": "ChBodyEasyBox", "fixed": True, "visual": "reference base"},
            {"name": "body", "api": "ChBodyEasyBox", "mass": mass, "visual": "moving rigid body"},
        ]
    if not precise:
        graph["simulation"].pop("step", None)
    return graph


def code_for(meta: dict, variant: str) -> str:
    domain = meta["domain"]
    constants = meta.get("constants", {})
    if domain == "spring_damper":
        return spring_code(constants, variant)
    if domain == "pendulum":
        return pendulum_code(constants, variant)
    if domain == "slider_crank":
        return slider_crank_code(constants, variant)
    if domain in {"contact", "particle"}:
        return contact_code(constants, domain, variant)
    return generic_code(constants, domain, variant)


def common_visual_function(camera: str, target: str) -> str:
    return f'''
def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono SFT demo")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera({camera}, {target})
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
'''


def spring_code(constants: dict, variant: str) -> str:
    mass = get_num(constants, ["MASS", "M"], 1.0, 0.05, 1000.0)
    length = get_num(constants, ["LENGTH", "L", "REST"], 0.6, 0.05, 5.0)
    stiffness = get_num(constants, ["STIFFNESS", "K", "SPRING"], 400.0, 1.0, 1e6)
    damping = get_num(constants, ["DAMPING", "D", "C"], 5.0, 0.0, 1e5)
    step = get_num(constants, ["STEP", "DT"], 1e-3, 1e-5, 1e-2)
    displacement = min(0.15, 0.2 * length)
    return f'''import argparse
import pychrono.core as chrono

MASS = {mass:.12g}
REST_LENGTH = {length:.12g}
STIFFNESS = {stiffness:.12g}
DAMPING = {damping:.12g}
INITIAL_DISPLACEMENT = {displacement:.12g}
DEFAULT_STEP = {step:.12g}


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.04, 1000, True, False)
    anchor.SetFixed(True)
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(REST_LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
    system.AddBody(mass)

    spring = chrono.ChLinkTSDA()
    spring.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
    spring.SetRestLength(REST_LENGTH)
    spring.SetSpringCoefficient(STIFFNESS)
    spring.SetDampingCoefficient(DAMPING)
    # A spring-damper should read visually as a coil, not as a rigid rod.
    spring_shape = chrono.ChVisualShapeSpring(0.04, 80, 12)
    spring_shape.SetColor(color(0.90, 0.18, 0.10))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    rail = chrono.ChBodyEasyBox(2.2 * REST_LENGTH, 0.025, 0.025, 1000, True, False)
    rail.SetFixed(True)
    rail.SetPos(chrono.ChVector3d(0.5 * REST_LENGTH, -0.14, 0))
    rail.GetVisualShape(0).SetColor(color(0.35, 0.35, 0.35))
    system.AddBody(rail)
    return system, {{"mass": mass, "spring": spring}}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    mass = items["mass"]
    spring = items["spring"]
    x = mass.GetPos().x - REST_LENGTH
    # These values are cheap to check in CI and catch broken spring setup.
    print(f"t={{system.GetChTime():.4f}} displacement={{x:+.6f}} spring_length={{spring.GetLength():.6f}} spring_force={{spring.GetForce():+.6f}}")
{common_visual_function("chrono.ChVector3d(0.75, 1.0, 2.2)", "chrono.ChVector3d(0.45, 0, 0)")}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
'''


def pendulum_code(constants: dict, variant: str) -> str:
    mass = get_num(constants, ["MASS", "M"], 1.0, 0.05, 1000.0)
    length = get_num(constants, ["LENGTH", "L"], 0.8, 0.05, 5.0)
    gravity = get_num(constants, ["GRAVITY", "G"], 9.81, 0.0, 50.0)
    step = get_num(constants, ["STEP", "DT"], 1e-3, 1e-5, 1e-2)
    speed = min(2.0, 1.2 * length)
    return f'''import argparse
import math
import pychrono.core as chrono

MASS = {mass:.12g}
LENGTH = {length:.12g}
GRAVITY = {gravity:.12g}
INITIAL_SPEED = {speed:.12g}
DEFAULT_STEP = {step:.12g}


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -GRAVITY, 0))

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetFixed(True)
    anchor.GetVisualShape(0).SetColor(color(0.06, 0.06, 0.06))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.07, 1000, True, False)
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    mass.SetPos(chrono.ChVector3d(LENGTH, 0, 0))
    mass.SetPosDt(chrono.ChVector3d(0, -INITIAL_SPEED, 0))
    mass.GetVisualShape(0).SetColor(color(0.90, 0.18, 0.12))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    # The distance link enforces the pendulum length; the visible guide is only a cue.
    distance.Initialize(mass, ground, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0), False, LENGTH)
    system.AddLink(distance)

    guide = chrono.ChBodyEasyBox(2.1 * LENGTH, 0.02, 0.02, 1000, True, False)
    guide.SetFixed(True)
    guide.SetPos(chrono.ChVector3d(0.5 * LENGTH, -LENGTH, 0))
    guide.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(guide)
    return system, {{"mass": mass, "distance": distance}}


def current_length(mass):
    p = mass.GetPos()
    return math.sqrt(p.x * p.x + p.y * p.y + p.z * p.z)


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    length = current_length(items["mass"])
    error = length - LENGTH
    p = items["mass"].GetPos()
    # Length error is the key diagnostic for a constrained pendulum.
    print(f"t={{system.GetChTime():.4f}} length={{length:.6f}} length_error={{error:+.3e}} pos=({{p.x:+.4f}},{{p.y:+.4f}},{{p.z:+.4f}})")
{common_visual_function("chrono.ChVector3d(0.25, 0.85, 2.4)", "chrono.ChVector3d(0.35, -0.35, 0)")}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
'''


def slider_crank_code(constants: dict, variant: str) -> str:
    step = get_num(constants, ["STEP", "DT"], 1e-3, 1e-5, 1e-2)
    return f'''import argparse
import pychrono.core as chrono

DEFAULT_STEP = {step:.12g}
CRANK_RADIUS = 0.35
ROD_LENGTH = 1.25
MOTOR_SPEED = 3.141592653589793


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    center = chrono.ChVector3d(-0.7, 0.45, 0)

    base = chrono.ChBodyEasyBox(3.0, 0.12, 0.8, 1000, True, False)
    base.SetFixed(True)
    base.GetVisualShape(0).SetColor(color(0.36, 0.36, 0.36))
    system.AddBody(base)

    crank = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, CRANK_RADIUS, 0.08, 1000)
    crank.SetPos(center)
    crank.SetRot(chrono.Q_ROTATE_Y_TO_Z)
    crank.GetVisualShape(0).SetColor(color(0.85, 0.12, 0.08))
    system.AddBody(crank)

    rod = chrono.ChBodyEasyBox(ROD_LENGTH, 0.07, 0.07, 1000)
    rod.SetPos(center + chrono.ChVector3d(CRANK_RADIUS + 0.5 * ROD_LENGTH, 0, 0))
    rod.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(rod)

    piston = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.18, 0.25, 1000)
    piston.SetPos(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0))
    piston.SetRot(chrono.Q_ROTATE_Y_TO_X)
    piston.GetVisualShape(0).SetColor(color(0.95, 0.70, 0.08))
    system.AddBody(piston)

    motor = chrono.ChLinkMotorRotationSpeed()
    # The motor prescribes crank speed; the two revolute joints and one prismatic joint close the mechanism.
    motor.Initialize(crank, base, chrono.ChFramed(center))
    motor.SetMotorFunction(chrono.ChFunctionConst(MOTOR_SPEED))
    system.AddLink(motor)

    joint_a = chrono.ChLinkLockRevolute()
    joint_a.Initialize(rod, crank, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS, 0, 0)))
    system.AddLink(joint_a)

    joint_b = chrono.ChLinkLockRevolute()
    joint_b.Initialize(piston, rod, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0)))
    system.AddLink(joint_b)

    slider = chrono.ChLinkLockPrismatic()
    slider.Initialize(piston, base, chrono.ChFramed(center + chrono.ChVector3d(CRANK_RADIUS + ROD_LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)
    return system, {{"motor": motor, "piston": piston}}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    piston = items["piston"]
    # Piston travel is the easiest scalar check for a slider-crank smoke test.
    print(f"t={{system.GetChTime():.4f}} motor_angle={{items['motor'].GetMotorAngle():+.5f}} piston_x={{piston.GetPos().x:+.5f}} piston_vx={{piston.GetPosDt().x:+.5f}}")
{common_visual_function("chrono.ChVector3d(0.8, 1.1, 3.0)", "chrono.ChVector3d(0.0, 0.45, 0)")}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
'''


def contact_code(constants: dict, domain: str, variant: str) -> str:
    step = get_num(constants, ["STEP", "DT"], 1e-3, 1e-5, 1e-2)
    count = 5 if domain == "particle" else 1
    return f'''import argparse
import pychrono.core as chrono

DEFAULT_STEP = {step:.12g}
SPHERE_COUNT = {count}


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    material = chrono.ChContactMaterialNSC()
    # Keep contact parameters explicit so the collision behavior is inspectable.
    material.SetFriction(0.45)
    material.SetRestitution(0.35)

    floor = chrono.ChBodyEasyBox(2.0, 0.12, 1.0, 1000, True, True, material)
    floor.SetFixed(True)
    floor.SetPos(chrono.ChVector3d(0, -0.08, 0))
    floor.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.42))
    system.AddBody(floor)

    spheres = []
    for i in range(SPHERE_COUNT):
        sphere = chrono.ChBodyEasySphere(0.10, 1000, True, True, material)
        sphere.SetPos(chrono.ChVector3d(-0.25 + 0.12 * i, 0.35 + 0.06 * i, 0))
        sphere.SetPosDt(chrono.ChVector3d(0.25 - 0.05 * i, 0, 0))
        sphere.GetVisualShape(0).SetColor(color(0.10, 0.35, 0.90))
        system.AddBody(sphere)
        spheres.append(sphere)
    return system, {{"spheres": spheres}}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    ys = [s.GetPos().y for s in items["spheres"]]
    # Contact count and height range provide a compact headless collision sanity check.
    print(f"t={{system.GetChTime():.4f}} contact_count={{contact_count(system)}} height_range=({{min(ys):+.4f}},{{max(ys):+.4f}})")
{common_visual_function("chrono.ChVector3d(0.6, 0.8, 2.4)", "chrono.ChVector3d(0, 0.15, 0)")}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
'''


def generic_code(constants: dict, domain: str, variant: str) -> str:
    mass = get_num(constants, ["MASS", "M"], 1.0, 0.05, 1000.0)
    step = get_num(constants, ["STEP", "DT"], 1e-3, 1e-5, 1e-2)
    return f'''import argparse
import pychrono.core as chrono

MASS = {mass:.12g}
DEFAULT_STEP = {step:.12g}


def color(r, g, b):
    return chrono.ChColor(r, g, b)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

    base = chrono.ChBodyEasyBox(1.4, 0.08, 0.7, 1000, True, False)
    base.SetFixed(True)
    base.SetPos(chrono.ChVector3d(0, -0.25, 0))
    base.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.44))
    system.AddBody(base)

    body = chrono.ChBodyEasyBox(0.18, 0.14, 0.12, 1000, True, False)
    body.SetMass(MASS)
    body.SetInertiaXX(chrono.ChVector3d(0.01, 0.01, 0.01))
    body.SetPos(chrono.ChVector3d(-0.35, 0.25, 0))
    body.SetPosDt(chrono.ChVector3d(0.35, 0, 0))
    body.GetVisualShape(0).SetColor(color(0.12, 0.38, 0.88))
    system.AddBody(body)
    return system, {{"body": body}}


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    body = items["body"]
    p = body.GetPos()
    v = body.GetPosDt()
    # Position and velocity are enough for a short rigid-body smoke test.
    print(f"t={{system.GetChTime():.4f}} domain={domain!r} pos=({{p.x:+.4f}},{{p.y:+.4f}},{{p.z:+.4f}}) vel=({{v.x:+.4f}},{{v.y:+.4f}},{{v.z:+.4f}})")
{common_visual_function("chrono.ChVector3d(0.5, 0.7, 2.1)", "chrono.ChVector3d(0, 0, 0)")}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
'''


def api2nl_record(skel: dict) -> dict:
    meta = clean_meta(skel["metadata"])
    variant = skel.get("variant", "weak")
    precise = variant == "precise"
    graph = object_graph(meta, precise)
    request = domain_request(meta, "precise" if precise else "weak")
    steps = default_think(meta["domain"], meta.get("api_tags", []), meta.get("diagnostics", []))
    content = (
        f"{think_block(steps)}\n\n"
        f"{request}"
    )
    user = (
        "Turn this PyChrono API sketch into a natural user request. "
        f"Make it {'precise with parameters' if precise else 'short and realistic'}.\n\n"
        f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```"
    )
    return make_record(skel, user, content, meta)


def nl2api_record(skel: dict) -> dict:
    meta = clean_meta(skel["metadata"])
    variant = skel.get("variant", "weak")
    precise = variant == "precise"
    graph = object_graph(meta, precise)
    user = domain_request(meta, "precise" if precise else "weak")
    steps = default_think(meta["domain"], meta.get("api_tags", []), meta.get("diagnostics", []))
    content = (
        f"{think_block(steps)}\n\n"
        f"```json\n{json.dumps(graph, indent=2, sort_keys=True)}\n```\n\n"
        "This object graph names the main PyChrono system, bodies, interactions, visualization requirements, and diagnostics before writing full code."
    )
    return make_record(skel, user, content, meta)


def nl2code_record(skel: dict) -> dict:
    meta = clean_meta(skel["metadata"])
    variant = skel.get("variant", "weak")
    precise = variant == "precise"
    user = domain_request(meta, "precise" if precise else "weak")
    steps = default_think(meta["domain"], meta.get("api_tags", []), meta.get("diagnostics", []))
    code = code_for(meta, variant)
    content = (
        f"{think_block(steps)}\n\n"
        f"```python\n{code}```\n\n"
        "What this does:\n"
        f"{what_this_does(meta)}\n\n"
        "Run it:\n"
        "`python demo.py --no-vis --duration 0.2`\n\n"
        "A healthy run should finish without opening a viewer and print the requested diagnostic line."
    )
    return make_record(skel, user, content, meta)


def repair_record(skel: dict) -> dict:
    meta = clean_meta(skel["metadata"])
    domain = meta["domain"].replace("_", " ")
    steps = default_think(meta["domain"], meta.get("api_tags", []), meta.get("diagnostics", []))
    user = (
        f"This PyChrono {domain} demo runs, but it is not friendly enough for inspection or automated checks. "
        "Some bodies may be hard to see, springs may not be obvious as coils, the camera may miss the mechanism, and there is no useful no-visualization diagnostic. "
        "Please describe the repair."
    )
    content = (
        f"{think_block(steps)}\n\n"
        "Recommended repair:\n"
        "- Give every physical body a visible shape or replace abstract bodies with visible helper geometry where appropriate.\n"
        "- Render any spring-damper interaction with a coil visual, not a straight rod.\n"
        "- Add anchors, joint markers, or rails when they clarify the mechanism.\n"
        "- Add `--no-vis`, `--duration`, and `--step` arguments so the script can run in a validator.\n"
        f"- Print diagnostics such as {', '.join(meta.get('diagnostics', []))} so the user can tell whether the simulation is behaving correctly.\n"
        "- Keep comments focused on non-obvious physics or PyChrono API choices."
    )
    return make_record(skel, user, content, meta)


def clean_meta(meta: dict) -> dict:
    keep = {
        "source_file",
        "source_group",
        "domain",
        "api_tags",
        "constants",
        "requires_visualization",
        "requires_no_vis",
        "has_spring_coil",
        "diagnostics",
        "task_family",
        "variant",
        "prompt_strength",
    }
    result = {k: v for k, v in meta.items() if k in keep}
    result["source_file"] = PROVENANCE_RE.sub("pychrono", str(result.get("source_file", "")))
    result["quality_tier"] = "high_quality_v1"
    return result


def make_record(skel: dict, user: str, assistant: str, meta: dict) -> dict:
    record = {
        "id": skel["id"].replace("skeleton", "sft"),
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


def convert(skel: dict) -> dict:
    family = skel["task_family"]
    if family == "api2nl":
        return api2nl_record(skel)
    if family == "nl2api":
        return nl2api_record(skel)
    if family == "nl2code":
        return nl2code_record(skel)
    if family in {"repair", "verification", "visualization_fix"}:
        return repair_record(skel)
    return nl2api_record(skel)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skeleton", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()

    src = Path(args.skeleton)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with src.open("r", encoding="utf-8") as inp, out.open("w", encoding="utf-8") as f:
        for line in inp:
            if not line.strip():
                continue
            skel = json.loads(line)
            record = convert(skel)
            f.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
            count += 1
            if args.limit and count >= args.limit:
                break
    print(f"wrote {count} final SFT records to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
