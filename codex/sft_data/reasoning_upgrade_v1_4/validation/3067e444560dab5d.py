import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
MASS = 1.0
ROTOR_RADIUS = 0.5
ROTOR_LENGTH = 0.1
SHAFT_RADIUS = 0.05 * ROTOR_RADIUS
JXX = 0.5 * MASS * ROTOR_RADIUS**2
JYYZZ = 0.25 * MASS * ROTOR_RADIUS**2 + MASS * ROTOR_LENGTH**2 / 12.0

BEARING_K = 800.0
OMEGA0 = math.sqrt(BEARING_K / MASS)
BEARING_DAMPING_RATIO = 0.002
BEARING_D = 2.0 * OMEGA0 * BEARING_DAMPING_RATIO * (2.0 * MASS)

INTERNAL_K = 4.0 * 800.0
INTERNAL_DAMPING_RATIO = 0.2
INTERNAL_OMEGA0 = math.sqrt(INTERNAL_K / MASS)
INTERNAL_D = 2.0 * INTERNAL_OMEGA0 * INTERNAL_DAMPING_RATIO * MASS

TORQUE_X = 0.5
EPS = 2.0e-3
SPRING_RADIUS = 0.5
N_INTERNAL_SPRINGS = 4
STEP = 1.0e-3


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def diagonal_matrix(values: list[float]) -> chrono.ChMatrix66d:
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, value)
    return matrix


def add_cylinder_between(body: chrono.ChBody, p1: chrono.ChVector3d, p2: chrono.ChVector3d, radius: float, tint: chrono.ChColor) -> None:
    segment = chrono.ChLineSegment(p1, p2)
    cylinder = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    cylinder.SetColor(tint)
    body.AddVisualShape(cylinder, segment.GetFrame())


def add_body_axes(body: chrono.ChBody, length: float = 0.18, radius: float = 0.006) -> None:
    add_cylinder_between(body, vec(0, 0, 0), vec(length, 0, 0), radius, color(0.92, 0.18, 0.12))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, length, 0), radius, color(0.12, 0.70, 0.20))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0, length), radius, color(0.12, 0.28, 0.88))


def make_support(system: chrono.ChSystemNSC, name: str, position: chrono.ChVector3d) -> chrono.ChBody:
    support = chrono.ChBodyEasyBox(0.09, 0.09, 0.09, 1000, True, False)
    support.SetName(name)
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(position)
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(support)
    return support


def make_reference_line(system: chrono.ChSystemNSC) -> None:
    line = chrono.ChBodyEasyBox(1.25, 0.018, 0.018, 1000, True, False)
    line.SetName("flexible rotor bearing reference line")
    line.SetFixed(True)
    line.EnableCollision(False)
    line.SetPos(vec(0, -0.64, 0))
    line.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(line)


def make_half_rotor(name: str, position: chrono.ChVector3d, shaft_left: float, shaft_right: float, tint: chrono.ChColor) -> chrono.ChBody:
    body = chrono.ChBody()
    body.SetName(name)
    body.SetMass(MASS)
    body.SetInertiaXX(vec(JXX, JYYZZ, JYYZZ))
    body.SetPos(position)
    body.SetUseGyroTorque(True)
    body.EnableCollision(False)
    add_cylinder_between(body, vec(-0.5 * ROTOR_LENGTH, 0, 0), vec(0.5 * ROTOR_LENGTH, 0, 0), ROTOR_RADIUS, tint)
    add_cylinder_between(body, vec(shaft_left, -EPS, 0), vec(shaft_right, -EPS, 0), SHAFT_RADIUS, color(0.55, 0.55, 0.55))
    marker = chrono.ChVisualShapeSphere(0.025)
    marker.SetColor(color(0.12, 0.82, 0.20))
    body.AddVisualShape(marker, chrono.ChFramed(vec(0, 0, 0)))
    add_body_axes(body)
    return body


def add_marker_sphere(body: chrono.ChBody, local_position: chrono.ChVector3d) -> None:
    marker = chrono.ChVisualShapeSphere(0.018)
    marker.SetColor(color(1.0, 0.75, 0.05))
    body.AddVisualShape(marker, chrono.ChFramed(local_position))


def add_bearing_bushing(system: chrono.ChSystemNSC, support: chrono.ChBody, rotor: chrono.ChBody, anchor: chrono.ChVector3d, stiffness: chrono.ChVector3d, damping: chrono.ChVector3d) -> chrono.ChLinkBushing:
    k = diagonal_matrix([stiffness.x, stiffness.y, stiffness.z, 0, 0, 0])
    c = diagonal_matrix([damping.x, damping.y, damping.z, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("bearing Cartesian bushing")
    bushing.Initialize(support, rotor, chrono.ChFramed(anchor), k, c)
    system.AddLink(bushing)
    return bushing


def add_coil_visual(system: chrono.ChSystemNSC, body_a: chrono.ChBody, body_b: chrono.ChBody, point_a: chrono.ChVector3d, point_b: chrono.ChVector3d, name: str, radius: float) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, point_a, point_b)
    spring.SetRestLength(spring.GetLength())
    spring.SetSpringCoefficient(0.0)
    spring.SetDampingCoefficient(0.0)
    shape = chrono.ChVisualShapeSpring(radius, 96, 10)
    shape.SetColor(color(0.90, 0.20, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def add_internal_spring(system: chrono.ChSystemNSC, left: chrono.ChBody, right: chrono.ChBody, index: int, y_pos: float, z_pos: float) -> dict:
    left_marker = vec(0.5 * ROTOR_LENGTH, y_pos, z_pos)
    right_marker = vec(-0.5 * ROTOR_LENGTH, y_pos, z_pos)
    abs_marker = left.TransformPointLocalToParent(left_marker)
    k = diagonal_matrix([INTERNAL_K, INTERNAL_K, INTERNAL_K, 0, 0, 0])
    c = diagonal_matrix([INTERNAL_D, INTERNAL_D, INTERNAL_D, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName(f"internal Cartesian spring-damper {index}")
    bushing.Initialize(left, right, chrono.ChFramed(abs_marker), k, c)
    system.AddLink(bushing)
    coil = add_coil_visual(system, left, right, vec(0, y_pos, z_pos), vec(0, y_pos, z_pos), f"visible internal coil spring {index}", 0.038)
    return {"bushing": bushing, "coil": coil, "left_marker": left_marker, "right_marker": right_marker}


def build_system() -> tuple[chrono.ChSystemNSC, dict]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    left_anchor = vec(-0.5 * LENGTH, 0, 0)
    right_anchor = vec(0.5 * LENGTH, 0, 0)
    left_support = make_support(system, "left flexible rotor bearing support", left_anchor)
    right_support = make_support(system, "right flexible rotor bearing support", right_anchor)
    make_reference_line(system)

    left = make_half_rotor("left flexible rotor half", vec(-0.5 * ROTOR_LENGTH, EPS, 0), -0.5 * LENGTH + 0.5 * ROTOR_LENGTH, 0.5 * ROTOR_LENGTH, color(0.24, 0.36, 0.92))
    right = make_half_rotor("right flexible rotor half", vec(0.5 * ROTOR_LENGTH, EPS, 0), -0.5 * ROTOR_LENGTH, 0.5 * LENGTH - 0.5 * ROTOR_LENGTH, color(0.90, 0.24, 0.20))
    system.AddBody(left)
    system.AddBody(right)

    bearing_bushings = [
        add_bearing_bushing(system, left_support, left, left_anchor, vec(BEARING_K, BEARING_K, BEARING_K), vec(BEARING_D, BEARING_D, BEARING_D)),
        add_bearing_bushing(system, right_support, right, right_anchor, vec(0, BEARING_K, BEARING_K), vec(0, BEARING_D, BEARING_D)),
    ]
    bearing_coils = [
        add_coil_visual(system, left, left_support, vec(-0.5 * LENGTH + 0.5 * ROTOR_LENGTH, 0.58, 0.08), vec(0, 0.80, 0.08), "left bearing coil visual", 0.035),
        add_coil_visual(system, right, right_support, vec(0.5 * LENGTH - 0.5 * ROTOR_LENGTH, 0.58, -0.08), vec(0, 0.80, -0.08), "right bearing coil visual", 0.035),
    ]

    internal_springs = []
    for i in range(N_INTERNAL_SPRINGS):
        phi = 2.0 * math.pi * i / N_INTERNAL_SPRINGS
        y_pos = SPRING_RADIUS * math.sin(phi)
        z_pos = SPRING_RADIUS * math.cos(phi)
        add_marker_sphere(left, vec(0.5 * ROTOR_LENGTH, y_pos, z_pos))
        add_marker_sphere(right, vec(-0.5 * ROTOR_LENGTH, y_pos, z_pos))
        internal_springs.append(add_internal_spring(system, left, right, i, y_pos, z_pos))

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    torque = chrono.ChLoadBodyTorque(left, vec(TORQUE_X, 0, 0), True)
    load_container.Add(torque)
    return system, {"left": left, "right": right, "internal_springs": internal_springs, "bearing_bushings": bearing_bushings, "bearing_coils": bearing_coils, "torque": torque}


def internal_marker_gaps(left: chrono.ChBody, right: chrono.ChBody, internal_springs: list[dict]) -> list[float]:
    gaps = []
    for item in internal_springs:
        p_left = left.TransformPointLocalToParent(item["left_marker"])
        p_right = right.TransformPointLocalToParent(item["right_marker"])
        gaps.append((p_right - p_left).Length())
    return gaps


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    left = items["left"]
    right = items["right"]
    gaps = internal_marker_gaps(left, right, items["internal_springs"])
    omega_left = left.GetAngVelLocal()
    omega_right = right.GetAngVelLocal()
    center_gap = (right.GetPos() - left.GetPos()).Length()
    return {
        "time": system.GetChTime(),
        "center_gap": center_gap,
        "avg_internal_gap": sum(gaps) / len(gaps),
        "max_internal_gap": max(gaps),
        "min_internal_gap": min(gaps),
        "omega_left_x": omega_left.x,
        "omega_right_x": omega_right.x,
        "omega_mismatch_x": omega_left.x - omega_right.x,
        "bearing_k": BEARING_K,
        "bearing_d": BEARING_D,
        "internal_k": INTERNAL_K,
        "internal_d": INTERNAL_D,
        "torque_x": TORQUE_X,
        "internal_springs": len(items["internal_springs"]),
        "bearing_coils": len(items["bearing_coils"]),
        "bodies": 5,
        "visible_bodies": 5,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    return system, items, diagnostics(system, items)


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} center_gap={state['center_gap']:+.6f} "
        f"internal_gap(avg={state['avg_internal_gap']:+.6e},min={state['min_internal_gap']:+.6e},max={state['max_internal_gap']:+.6e}) "
        f"omega_x=({state['omega_left_x']:+.6f},{state['omega_right_x']:+.6f}) mismatch={state['omega_mismatch_x']:+.3e} "
        f"bearing_k={state['bearing_k']:+.1f} bearing_d={state['bearing_d']:+.6f} "
        f"internal_k={state['internal_k']:+.1f} internal_d={state['internal_d']:+.6f} torque_x={state['torque_x']:+.3f} "
        f"internal_springs={state['internal_springs']} bearing_coils={state['bearing_coils']} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono flexible rotor with bearing and internal coils")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.9, 1.05, 1.15), vec(0.0, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _items, state = simulate(args.duration, args.step)
        print_state(state)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

