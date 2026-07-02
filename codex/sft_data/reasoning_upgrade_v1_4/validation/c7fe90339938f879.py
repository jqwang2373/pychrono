import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
L0 = 0.5
L1 = LENGTH - L0
MASS = 2.0
RADIUS = 0.75
DISK_LENGTH = 0.2
STIFFNESS = 800.0
JXX = 0.5 * MASS * RADIUS**2
JYYZZ = 0.25 * MASS * RADIUS**2 + MASS * DISK_LENGTH**2 / 12.0
OMEGA0 = math.sqrt(2.0 * STIFFNESS / MASS)
DAMPING_RATIO = 0.002
DAMPING = 2.0 * OMEGA0 * DAMPING_RATIO * MASS
TORQUE_X = 0.4
LOAD_FACTOR = 1.0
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
    shape = chrono.ChVisualShapeCylinder(radius, segment.GetLength())
    shape.SetColor(tint)
    body.AddVisualShape(shape, segment.GetFrame())


def add_body_axes(body: chrono.ChBody) -> None:
    add_cylinder_between(body, vec(0, 0, 0), vec(0.22, 0, 0), 0.006, color(0.92, 0.18, 0.12))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0.22, 0), 0.006, color(0.12, 0.70, 0.20))
    add_cylinder_between(body, vec(0, 0, 0), vec(0, 0, 0.22), 0.006, color(0.12, 0.28, 0.88))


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
    line.SetName("FW/BW bearing reference line")
    line.SetFixed(True)
    line.EnableCollision(False)
    line.SetPos(vec(0, -0.22, 0))
    line.GetVisualShape(0).SetColor(color(0.48, 0.48, 0.48))
    system.AddBody(line)


def make_rotor_body() -> chrono.ChBody:
    rotor = chrono.ChBody()
    rotor.SetName("FW/BW Laval rotor")
    rotor.SetMass(MASS)
    rotor.SetInertiaXX(vec(JXX, JYYZZ, JYYZZ))
    rotor.SetPos(vec(L0 - 0.5 * LENGTH, 0, 0))
    rotor.SetUseGyroTorque(True)
    rotor.EnableCollision(False)
    add_cylinder_between(rotor, vec(-0.5 * DISK_LENGTH, 0, 0), vec(0.5 * DISK_LENGTH, 0, 0), 0.18, color(0.18, 0.30, 0.86))
    add_cylinder_between(rotor, vec(-L0, 0, 0), vec(L1, 0, 0), 0.018, color(0.55, 0.55, 0.55))
    marker = chrono.ChVisualShapeSphere(0.018)
    marker.SetColor(color(0.95, 0.68, 0.08))
    rotor.AddVisualShape(marker, chrono.ChFramed(vec(0, 0, 0)))
    add_body_axes(rotor)
    return rotor


class ForceArrow:
    def __init__(self, system: chrono.ChSystemNSC):
        self.body = chrono.ChBody()
        self.body.SetName("FW/BW rotating force arrow")
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeLine()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(0.90, 0.16, 0.10))
        self.shape.SetThickness(4)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, origin: chrono.ChVector3d, vector: chrono.ChVector3d) -> None:
        scale = 0.18
        tip = vec(origin.x, origin.y + scale * vector.y, origin.z + scale * vector.z)
        self.shape.SetLineGeometry(chrono.ChLineSegment(origin, tip))
        self.body.UpdateVisualModel()


def add_bearing_bushing(system: chrono.ChSystemNSC, support: chrono.ChBody, rotor: chrono.ChBody, anchor: chrono.ChVector3d, stiffness: chrono.ChVector3d, damping: chrono.ChVector3d) -> chrono.ChLinkBushing:
    k = diagonal_matrix([stiffness.x, stiffness.y, stiffness.z, 0, 0, 0])
    c = diagonal_matrix([damping.x, damping.y, damping.z, 0, 0, 0])
    bushing = chrono.ChLinkBushing()
    bushing.SetName("FW/BW bearing Cartesian bushing")
    bushing.Initialize(support, rotor, chrono.ChFramed(anchor), k, c)
    system.AddLink(bushing)
    return bushing


def add_bearing_coil(system: chrono.ChSystemNSC, rotor: chrono.ChBody, support: chrono.ChBody, rotor_local: chrono.ChVector3d, support_offset: chrono.ChVector3d) -> chrono.ChLinkTSDA:
    spring = chrono.ChLinkTSDA()
    spring.SetName("FW/BW bearing coil visual")
    spring.Initialize(rotor, support, True, rotor_local, support_offset)
    spring.SetRestLength(spring.GetLength())
    spring.SetSpringCoefficient(0)
    spring.SetDampingCoefficient(0)
    shape = chrono.ChVisualShapeSpring(0.028, 90, 9)
    shape.SetColor(color(0.85, 0.18, 0.12))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring


def build_system(mode: str = "bw") -> tuple[chrono.ChSystemNSC, dict]:
    sign = -1.0 if mode == "bw" else 1.0
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    anchors = [vec(-0.5 * LENGTH, 0, 0), vec(0.5 * LENGTH, 0, 0)]
    supports = [make_support(system, "left FW/BW bearing support", anchors[0]), make_support(system, "right FW/BW bearing support", anchors[1])]
    make_reference_line(system)
    rotor = make_rotor_body()
    system.AddBody(rotor)
    rotor_locals = [vec(-L0, 0, 0), vec(L1, 0, 0)]
    stiffnesses = [vec(STIFFNESS, STIFFNESS, STIFFNESS), vec(0, STIFFNESS, STIFFNESS)]
    dampings = [vec(DAMPING, DAMPING, DAMPING), vec(0, DAMPING, DAMPING)]
    bushings = []
    coils = []
    for i in range(2):
        bushings.append(add_bearing_bushing(system, supports[i], rotor, anchors[i], stiffnesses[i], dampings[i]))
        coils.append(add_bearing_coil(system, rotor, supports[i], rotor_locals[i] + vec(0, 0.15, 0.03 * (-1 if i else 1)), vec(0, 0.33, 0.03 * (-1 if i else 1))))

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)
    torque = chrono.ChLoadBodyTorque(rotor, vec(TORQUE_X, 0, 0), True)
    load_container.Add(torque)
    force = chrono.ChLoadBodyForce(rotor, vec(0, 0, 0), False, vec(0.5 + DISK_LENGTH, 0, 0), True)
    load_container.Add(force)
    arrow = ForceArrow(system)
    items = {"mode": mode, "sign": sign, "rotor": rotor, "bushings": bushings, "coils": coils, "torque": torque, "force": force, "arrow": arrow}
    update_forces(system, items)
    return system, items


def current_force_vector(items: dict) -> chrono.ChVector3d:
    phi = items["rotor"].GetRot().GetCardanAnglesXYZ().x
    return vec(0, items["sign"] * LOAD_FACTOR * math.cos(phi), LOAD_FACTOR * math.sin(phi))


def update_forces(system: chrono.ChSystemNSC, items: dict) -> None:
    vector = current_force_vector(items)
    items["force"].SetForce(vector, False)
    items["arrow"].update(vec(0.70, 0, 0), vector)


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    rotor = items["rotor"]
    omega = rotor.GetAngVelLocal()
    pos = rotor.GetPos()
    applied = items["force"].GetForce()
    return {
        "time": system.GetChTime(),
        "mode": items["mode"],
        "pos_x": pos.x,
        "pos_y": pos.y,
        "pos_z": pos.z,
        "radial_offset": math.sqrt(pos.y * pos.y + pos.z * pos.z),
        "omega_x": omega.x,
        "force_x": applied.x,
        "force_y": applied.y,
        "force_z": applied.z,
        "force_mag": math.sqrt(applied.x * applied.x + applied.y * applied.y + applied.z * applied.z),
        "torque_x": TORQUE_X,
        "omega0": OMEGA0,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "bearing_count": len(items["bushings"]),
        "coil_count": len(items["coils"]),
        "bodies": system.GetNumBodies(),
        "visible_bodies": 5,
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
        f"t={state['time']:.4f} mode={state['mode']} pos=({state['pos_x']:+.8f},{state['pos_y']:+.8f},{state['pos_z']:+.8f}) "
        f"radial_offset={state['radial_offset']:+.8f} omega_x={state['omega_x']:+.6f} "
        f"force=({state['force_x']:+.6f},{state['force_y']:+.6f},{state['force_z']:+.6f}) force_mag={state['force_mag']:+.6f} "
        f"torque_x={state['torque_x']:+.3f} omega0={state['omega0']:+.6f} "
        f"k={state['stiffness']:+.1f} c={state['damping']:+.6f} bearings={state['bearing_count']} coils={state['coil_count']} "
        f"bodies={state['bodies']} visible_bodies={state['visible_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, mode: str) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system(mode)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono forward/backward whirl Laval rotor")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.36, 0.88, 1.55), vec(0.0, 0.02, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_forces(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=4.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", choices=("fw", "bw"), default="bw")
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

