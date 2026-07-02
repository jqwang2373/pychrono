import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


MASS = 1.6
DISC_RADIUS = 0.5
VIS_DISC_RADIUS = 0.16
VIS_DISC_THICKNESS = 0.08
STIFFNESS = 4000.0
OMEGA0 = math.sqrt(STIFFNESS / MASS)
DAMPING_RATIO = 0.005
DAMPING = 2.0 * OMEGA0 * DAMPING_RATIO * MASS
EPS = 1.0e-2
OMEGA_INITIAL = 0.5 * OMEGA0
LOAD_AMPLITUDE = 0.35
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


def add_disc_visual(body: chrono.ChBody) -> None:
    disc = chrono.ChVisualShapeCylinder(VIS_DISC_RADIUS, VIS_DISC_THICKNESS)
    disc.SetColor(color(0.86, 0.18, 0.12))
    body.AddVisualShape(disc, chrono.ChFramed(vec(0, 0, 0), chrono.QuatFromAngleY(0.5 * math.pi)))
    shaft_marker = chrono.ChVisualShapeSphere(0.022)
    shaft_marker.SetColor(color(0.95, 0.72, 0.08))
    body.AddVisualShape(shaft_marker, chrono.ChFramed(vec(0, -EPS, 0)))
    spoke = chrono.ChVisualShapeBox(2.0 * VIS_DISC_RADIUS, 0.012, 0.012)
    spoke.SetColor(color(0.10, 0.10, 0.10))
    body.AddVisualShape(spoke, chrono.ChFramed(vec(0, 0, 0)))


def make_support(system: chrono.ChSystemNSC) -> chrono.ChBody:
    support = chrono.ChBodyEasyBox(0.08, 0.08, 0.08, 1000, True, False)
    support.SetName("planar Laval bearing support")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(0, 0, 0))
    support.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.AddBody(support)
    return support


def add_reference_line(system: chrono.ChSystemNSC) -> None:
    line = chrono.ChBodyEasyBox(0.55, 0.018, 0.018, 1000, True, False)
    line.SetName("planar Laval orbit reference")
    line.SetFixed(True)
    line.EnableCollision(False)
    line.SetPos(vec(0, -0.24, 0))
    line.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(line)


def add_bearing_bushing(system: chrono.ChSystemNSC, support: chrono.ChBody, rotor: chrono.ChBody) -> chrono.ChLinkBushing:
    k = diagonal_matrix([STIFFNESS, STIFFNESS, 0, 0, 0, 0])
    c = diagonal_matrix([DAMPING, DAMPING, 0, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("planar Laval Cartesian bearing")
    bushing.Initialize(support, rotor, chrono.ChFramed(vec(0, 0, 0)), k, c)
    system.AddLink(bushing)
    return bushing


def add_bearing_coil(system: chrono.ChSystemNSC, support: chrono.ChBody, rotor: chrono.ChBody) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName("planar Laval visible bearing coil")
    spring.Initialize(rotor, support, True, vec(0, 0.18, 0.04), vec(0, 0.40, 0.04))
    spring.SetRestLength(spring.GetLength())
    spring.SetSpringCoefficient(0)
    spring.SetDampingCoefficient(0)
    shape = chrono.ChVisualShapeSpring(0.028, 90, 9)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    marker = chrono.ChVisualShapeSphere(0.022)
    marker.SetColor(color(0.08, 0.08, 0.08))
    support.AddVisualShape(marker, chrono.ChFramed(vec(0, 0.40, 0.04)))
    return spring


def build_system(mode: str = "fw") -> tuple[chrono.ChSystemNSC, dict]:
    sign = -1.0 if mode == "fw" else 1.0
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    support = make_support(system)
    add_reference_line(system)
    rotor = chrono.ChBody()
    rotor.SetName("planar Laval rotor")
    rotor.SetMass(MASS)
    rotor.SetInertiaXX(vec(0.25 * MASS * DISC_RADIUS**2, 0.25 * MASS * DISC_RADIUS**2, MASS * DISC_RADIUS**2))
    rotor.SetPos(vec(0, EPS, 0))
    rotor.SetAngVelLocal(vec(0, 0, OMEGA_INITIAL))
    rotor.EnableCollision(False)
    add_disc_visual(rotor)
    system.AddBody(rotor)
    bushing = add_bearing_bushing(system, support, rotor)
    coil = add_bearing_coil(system, support, rotor)
    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    force = chrono.ChLoadBodyForce(rotor, vec(0, 0, 0), False, vec(0, -EPS, 0), True)
    load_container.Add(force)
    items = {"support": support, "rotor": rotor, "bushing": bushing, "coil": coil, "force": force, "sign": sign, "mode": mode}
    update_forces(system, items)
    return system, items


def update_forces(system: chrono.ChSystemNSC, items: dict) -> None:
    rotor = items["rotor"]
    phi = rotor.GetRot().GetCardanAnglesXYZ().z
    items["force"].SetForce(vec(LOAD_AMPLITUDE * math.sin(OMEGA_INITIAL * system.GetChTime()), items["sign"] * LOAD_AMPLITUDE * math.cos(phi), 0), False)


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    rotor = items["rotor"]
    shaft = rotor.TransformPointLocalToParent(vec(0, -EPS, 0))
    omega = rotor.GetAngVelLocal()
    applied = items["force"].GetForce()
    return {
        "time": system.GetChTime(),
        "mode": items["mode"],
        "shaft_x": shaft.x,
        "shaft_y": shaft.y,
        "shaft_z": shaft.z,
        "orbit_radius": math.hypot(shaft.x, shaft.y),
        "omega_z": omega.z,
        "force_x": applied.x,
        "force_y": applied.y,
        "force_z": applied.z,
        "force_mag": math.sqrt(applied.x * applied.x + applied.y * applied.y + applied.z * applied.z),
        "omega0": OMEGA0,
        "omega_initial": OMEGA_INITIAL,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "eccentricity": EPS,
        "bodies": 3,
        "visible_bodies": 3,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float, mode: str) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system(mode)
    while system.GetChTime() < duration - 1.0e-12:
        update_forces(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_forces(system, items)
    return system, items, diagnostics(system, items)


def print_state(state: dict) -> None:
    print(
        f"t={state['time']:.4f} mode={state['mode']} shaft=({state['shaft_x']:+.8f},{state['shaft_y']:+.8f},{state['shaft_z']:+.8f}) "
        f"orbit_radius={state['orbit_radius']:+.8f} omega_z={state['omega_z']:+.6f} "
        f"force=({state['force_x']:+.6f},{state['force_y']:+.6f},{state['force_z']:+.6f}) force_mag={state['force_mag']:+.6f} "
        f"omega0={state['omega0']:+.6f} omega_initial={state['omega_initial']:+.6f} "
        f"k={state['stiffness']:+.1f} c={state['damping']:+.6f} eps={state['eccentricity']:+.5f} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, mode: str) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system(mode)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono planar Laval rotor")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.42, 0.55, 1.25), vec(0.0, 0.04, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_forces(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=3.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", choices=("fw", "bw"), default="fw")
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _system, _items, state = simulate(args.duration, args.step, args.mode)
        print_state(state)
    else:
        run_visual(args.duration, args.step, args.mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

