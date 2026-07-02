import argparse
import math

import pychrono as chrono


RECORD_VARIANT = "nl2api_precise"

AMPLITUDE = 4.0
FREQUENCY = 1.0
OMEGA = 2.0 * math.pi * FREQUENCY
STEP = 1.0e-3
SLIDER_MASS = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def forcing(time):
    return AMPLITUDE * math.sin(OMEGA * time)


def analytic_displacement(time):
    return (AMPLITUDE / OMEGA) * (time - math.sin(OMEGA * time) / OMEGA)


def analytic_velocity(time):
    return (AMPLITUDE / OMEGA) * (1.0 - math.cos(OMEGA * time))


def make_slider(system, name, z, tint):
    slider = chrono.ChBody()
    slider.SetName(name)
    slider.SetFixed(False)
    slider.EnableCollision(False)
    slider.SetMass(SLIDER_MASS)
    slider.SetInertiaXX(vec(0.1, 0.1, 0.1))
    slider.SetPos(vec(-4, 0, z))
    cyl = chrono.ChVisualShapeCylinder(0.2, 0.4)
    cyl.SetColor(tint)
    slider.AddVisualShape(cyl, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(slider)
    return slider


def add_rail_visuals(ground):
    for z in (-1.0, 1.0):
        rail = chrono.ChVisualShapeBox(8.0, 0.1, 0.1)
        rail.SetColor(color(0.58, 0.58, 0.58))
        ground.AddVisualShape(rail, chrono.ChFramed(vec(0, 0, z)))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("prismatic force comparison ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    add_rail_visuals(ground)
    system.AddBody(ground)

    slider_link_force = make_slider(system, "slider actuated by prismatic link force", -1.0, color(0.62, 0.02, 0.02))
    slider_body_force = make_slider(system, "slider actuated by direct body force", 1.0, color(0.02, 0.08, 0.64))

    prismatic1 = chrono.ChLinkLockPrismatic()
    prismatic1.SetName("force-enabled prismatic joint")
    prismatic1.Initialize(slider_link_force, ground, chrono.ChFramed(vec(0, 0, -1), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    prismatic1.ForceZ().SetActive(True)
    prismatic1.ForceZ().SetActuatorForceTorque(1)
    prismatic1.ForceZ().SetActuatorModulation(chrono.ChFunctionSine(AMPLITUDE, FREQUENCY))
    system.AddLink(prismatic1)

    prismatic2 = chrono.ChLinkLockPrismatic()
    prismatic2.SetName("body-force reference prismatic joint")
    prismatic2.Initialize(slider_body_force, ground, chrono.ChFramed(vec(0, 0, 1), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddLink(prismatic2)

    body_force = chrono.ChForce()
    body_force.SetF_x(chrono.ChFunctionSine(AMPLITUDE, FREQUENCY))
    slider_body_force.AddForce(body_force)

    return system, ground, slider_link_force, slider_body_force, prismatic1, prismatic2


def simulate(duration, step):
    system, ground, slider1, slider2, prismatic1, prismatic2 = build_system()
    start_x = slider1.GetPos().x
    max_gap = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        gap = abs((slider1.GetPos().x - start_x) - (slider2.GetPos().x - start_x))
        max_gap = max(max_gap, gap)
        max_speed = max(max_speed, slider1.GetPosDt().Length(), slider2.GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    gap = abs((slider1.GetPos().x - start_x) - (slider2.GetPos().x - start_x))
    max_gap = max(max_gap, gap)
    max_speed = max(max_speed, slider1.GetPosDt().Length(), slider2.GetPosDt().Length())
    return system, ground, slider1, slider2, prismatic1, prismatic2, start_x, max_gap, max_speed


def print_state(system, ground, slider1, slider2, prismatic1, prismatic2, start_x, max_gap, max_speed):
    time = system.GetChTime()
    x1 = slider1.GetPos().x
    x2 = slider2.GetPos().x
    v1 = slider1.GetPosDt().x
    v2 = slider2.GetPosDt().x
    expected_x = start_x + analytic_displacement(time)
    expected_v = analytic_velocity(time)
    print(
        f"t={time:.4f} force={forcing(time):+.8f} slider_link=({x1:+.8f},{v1:+.8f}) "
        f"slider_body=({x2:+.8f},{v2:+.8f}) expected=({expected_x:+.8f},{expected_v:+.8f}) "
        f"errors=({x1 - expected_x:+.3e},{x2 - expected_x:+.3e}) pair_gap={abs(x1 - x2):.3e} "
        f"max_gap={max_gap:.3e} max_speed={max_speed:+.8f} amplitude={AMPLITUDE:.3f} freq={FREQUENCY:.3f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, slider1, slider2, prismatic1, prismatic2 = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono prismatic force pair")
    vis.Initialize()
    vis.AddCamera(vec(-1, 1.5, -6), vec(-1, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

