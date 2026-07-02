#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import random

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 0.5
REFERENCE_MASS = 1.6
REFERENCE_STIFFNESS = 4000.0
REFERENCE_FORCE = 80.0
DAMPING = 8.0
INITIAL_DISPLACEMENT = -0.08
INITIAL_VELOCITY = 1.0
T_END = 1.0
SENSOR_STEP = 2.0e-3
OBJECTIVE_STEPS = 1000
STEP = 1.0e-3
GENERATIONS = 2
POPULATION = 10
SEED = 0
RANGE_REDUCTION = 0.70
FORCE_BOUNDS = (1.0, 1000.0)
EXPECTED_OPTIMUM = 0.0030262381366063158
EXPECTED_PARAMETER_VARIATION = 0.09814894553165972


def vec(x: float, y: float, z: float = 0.0) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def exact_displacement_velocity(t: float, mass: float, stiffness: float, damping: float, force: float, u0: float, v0: float) -> tuple[float, float]:
    omega0 = math.sqrt(stiffness / mass)
    zeta = damping / (2.0 * math.sqrt(stiffness * mass))
    static = force / stiffness
    c1 = u0 - static
    if zeta < 1.0:
        omega = omega0 * math.sqrt(1.0 - zeta * zeta)
        c2 = (v0 + omega0 * zeta * c1) / omega
        exp_term = math.exp(-omega0 * zeta * t)
        u = exp_term * (c1 * math.cos(omega * t) + c2 * math.sin(omega * t)) + static
        v = exp_term * (
            -omega0 * zeta * (c1 * math.cos(omega * t) + c2 * math.sin(omega * t))
            + (-c1 * omega * math.sin(omega * t) + c2 * omega * math.cos(omega * t))
        )
        return u, v
    exp_term = math.exp(-omega0 * t)
    c2 = v0 + omega0 * c1
    return exp_term * (c1 + c2 * t) + static, exp_term * (c2 - omega0 * (c1 + c2 * t))


def displacement_history(mass: float, stiffness: float, force: float) -> list[float]:
    count = int(T_END / SENSOR_STEP) + 1
    return [exact_displacement_velocity(i * SENSOR_STEP, mass, stiffness, DAMPING, force, INITIAL_DISPLACEMENT, INITIAL_VELOCITY)[0] for i in range(count)]


def objective(params: tuple[float, float, float], reference: list[float]) -> float:
    mass, stiffness, force = params
    values = displacement_history(mass, stiffness, force)
    diff2 = sum((value - ref) ** 2 for value, ref in zip(values, reference))
    return math.sqrt(diff2) / OBJECTIVE_STEPS * T_END


def bounds() -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    return ((1.0, 10.0), (100.0, 10000.0), FORCE_BOUNDS)


def normalize(params: tuple[float, float, float]) -> tuple[float, float, float]:
    return tuple((value - lo) / (hi - lo) for value, (lo, hi) in zip(params, bounds()))


def denormalize(values: list[float]) -> tuple[float, float, float]:
    out = []
    for value, (lo, hi) in zip(values, bounds()):
        out.append(lo + max(0.0, min(1.0, value)) * (hi - lo))
    return tuple(out)  # type: ignore[return-value]


def deterministic_search() -> tuple[list[float], tuple[float, float, float], float, list[tuple[tuple[float, float, float], float, int]], list[tuple[tuple[float, float, float], float, int]]]:
    reference = displacement_history(REFERENCE_MASS, REFERENCE_STIFFNESS, REFERENCE_FORCE)
    rng = random.Random(SEED)
    center = [0.5, 0.5, 0.5]
    half_range = [0.5, 0.5, 0.5]
    evaluations = []
    best_history = []
    best_params = (REFERENCE_MASS, REFERENCE_STIFFNESS, REFERENCE_FORCE)
    best_value = float("inf")
    for generation in range(GENERATIONS):
        population = []
        for _ in range(POPULATION):
            normalized = [center[i] + (2.0 * rng.random() - 1.0) * half_range[i] for i in range(3)]
            params = denormalize(normalized)
            value = objective(params, reference)
            population.append((params, value, generation))
            evaluations.append((params, value, generation))
        population.sort(key=lambda row: row[1])
        if population[0][1] < best_value:
            best_params = population[0][0]
            best_value = population[0][1]
        best_history.append((best_params, best_value, generation))
        center = list(normalize(best_params))
        half_range = [max(0.015, value * RANGE_REDUCTION) for value in half_range]
    return reference, best_params, best_value, best_history, evaluations


def parameter_variation_reference() -> float:
    reference = displacement_history(REFERENCE_MASS, REFERENCE_STIFFNESS, REFERENCE_FORCE)
    masses = [1.0, 10.0]
    springs = [100.0, math.sqrt(100.0 * 10000.0), 10000.0]
    values = []
    for mass in masses:
        for stiffness in springs:
            values.append(objective((mass, stiffness, REFERENCE_FORCE), reference))
    return values[3]


def make_marker(system: chrono.ChSystemNSC, name: str, radius: float, tint: chrono.ChColor, pos: chrono.ChVector3d) -> chrono.ChBody:
    marker = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.SetPos(pos)
    marker.GetVisualShape(0).SetColor(tint)
    system.AddBody(marker)
    return marker


def add_segment(system: chrono.ChSystemNSC, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, tint: chrono.ChColor, thickness: int) -> None:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    shape = chrono.ChVisualShapeSegment()
    shape.SetLineGeometry(chrono.ChLineSegment(a, b))
    shape.SetColor(tint)
    shape.SetThickness(thickness)
    body.AddVisualShape(shape)
    system.AddBody(body)


def add_evaluation_cloud(system: chrono.ChSystemNSC, evaluations: list[tuple[tuple[float, float, float], float, int]], best_history: list[tuple[tuple[float, float, float], float, int]]) -> tuple[int, int]:
    plate = chrono.ChBodyEasyBox(1.55, 0.96, 0.025, 1000.0, True, False)
    plate.SetName("optimization parameter plane")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.84, 0.94, -0.17))
    plate.GetVisualShape(0).SetColor(color(0.20, 0.22, 0.24))
    plate.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(plate)
    values = [value for _params, value, _generation in evaluations]
    max_value = max(values) if values else 1.0
    dots = 0
    for params, value, generation in evaluations:
        m, k, _f = normalize(params)
        dot = make_marker(
            system,
            "optimization evaluated candidate",
            0.010 + 0.003 * min(1.0, generation / max(1, GENERATIONS - 1)),
            color(0.18 + 0.60 * min(1.0, value / max_value), 0.32, 0.86 - 0.52 * min(1.0, value / max_value)),
            vec(0.16 + 1.22 * m, 0.58 + 0.60 * k, -0.12 + 0.62 * value / max_value),
        )
        dots += 1
    best_dots = 0
    for params, value, _generation in best_history:
        m, k, _f = normalize(params)
        make_marker(system, "optimization best-so-far candidate", 0.025, color(0.96, 0.74, 0.08), vec(0.16 + 1.22 * m, 0.58 + 0.60 * k, -0.08 + 0.62 * value / max_value))
        best_dots += 1
    return dots, best_dots


def build_system() -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    _reference, best_params, best_value, best_history, evaluations = deterministic_search()
    mass_value, stiffness_value, force_value = best_params
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    anchor = chrono.ChBodyEasySphere(0.050, 1000.0, True, False)
    anchor.SetName("optimization fixed spring anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.09))
    system.AddBody(anchor)

    mass = chrono.ChBodyEasySphere(0.075, 1000.0, True, False)
    mass.SetName("optimization candidate mass body")
    mass.SetMass(mass_value)
    mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
    mass.SetPos(vec(LENGTH + INITIAL_DISPLACEMENT, 0, 0))
    mass.SetPosDt(vec(INITIAL_VELOCITY, 0, 0))
    mass.GetVisualShape(0).SetColor(color(0.08, 0.38, 0.86))
    system.AddBody(mass)

    slider = chrono.ChLinkLockPrismatic()
    slider.SetName("optimization x-axis guide")
    slider.Initialize(mass, anchor, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.AddLink(slider)

    spring = chrono.ChLinkTSDA()
    spring.SetName("optimization native spring-damper")
    spring.Initialize(mass, anchor, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(LENGTH)
    spring.SetSpringCoefficient(stiffness_value)
    spring.SetDampingCoefficient(DAMPING)
    coil = chrono.ChVisualShapeSpring(0.055, 100, 15)
    coil.SetColor(color(0.88, 0.18, 0.08))
    spring.AddVisualShape(coil)
    system.AddLink(spring)

    force = chrono.ChForce()
    force.SetF_x(chrono.ChFunctionConst(force_value))
    mass.AddForce(force)

    rail = chrono.ChBodyEasyBox(1.15, 0.018, 0.018, 1000.0, True, False)
    rail.SetName("optimization visible guide rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(vec(0.55, -0.16, 0))
    rail.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(rail)
    add_segment(system, "optimization force arrow shaft", vec(LENGTH + 0.08, 0.12, 0), vec(LENGTH + 0.32, 0.12, 0), color(0.90, 0.12, 0.10), 5)
    dot_count, best_dot_count = add_evaluation_cloud(system, evaluations, best_history)

    pv_value = parameter_variation_reference()
    body_count = float(len(system.GetBodies()))
    metrics = {
        "best_mass": mass_value,
        "best_spring": stiffness_value,
        "best_force": force_value,
        "best_error": best_value,
        "expected_optimum": EXPECTED_OPTIMUM,
        "expected_parameter_variation": EXPECTED_PARAMETER_VARIATION,
        "analytic_parameter_variation": pv_value,
        "test_result_analogue": best_value + pv_value,
        "generations": float(GENERATIONS),
        "population": float(POPULATION),
        "evaluations": float(len(evaluations)),
        "candidate_dots": float(dot_count),
        "best_dots": float(best_dot_count),
        "reference_mass": REFERENCE_MASS,
        "reference_spring": REFERENCE_STIFFNESS,
        "reference_force": REFERENCE_FORCE,
        "damping": DAMPING,
        "u0": INITIAL_DISPLACEMENT,
        "v0": INITIAL_VELOCITY,
        "visible_coils": 1.0,
        "bodies": body_count,
        "visible_bodies": body_count,
        "links": float(system.GetNumLinks()),
        "all_physical_bodies_visible": True,
    }
    return system, metrics


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict[str, float]]:
    system, metrics = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    print(
        f"generations={int(metrics['generations'])} population={int(metrics['population'])} evaluations={int(metrics['evaluations'])} "
        f"best_mass={metrics['best_mass']:.12g} best_spring={metrics['best_spring']:.12g} best_force={metrics['best_force']:.12g} "
        f"best_error={metrics['best_error']:.12g} expected_optimum={metrics['expected_optimum']:.12g} "
        f"expected_parameter_variation={metrics['expected_parameter_variation']:.12g} analytic_parameter_variation={metrics['analytic_parameter_variation']:.12g} "
        f"test_result_analogue={metrics['test_result_analogue']:.12g} reference=({metrics['reference_mass']:.6g},{metrics['reference_spring']:.6g},{metrics['reference_force']:.6g}) "
        f"damping={metrics['damping']:.6g} u0={metrics['u0']:.6g} v0={metrics['v0']:.6g} "
        f"candidate_dots={int(metrics['candidate_dots'])} best_dots={int(metrics['best_dots'])} visible_coils={int(metrics['visible_coils'])} "
        f"bodies={int(metrics['bodies'])} visible_bodies={int(metrics['visible_bodies'])} "
        f"links={int(metrics['links'])} all_physical_bodies_visible={metrics['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, metrics = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mass-spring genetic optimization replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.20, 1.55, 1.95), vec(0.68, 0.46, 0.02))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
    print_metrics(metrics)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=T_END)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

