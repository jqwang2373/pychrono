import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
MASS = 1.0
FREQ = 1.0
FORCE_AMPLITUDE = 4.0
START_X = -4.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_slider(system, name, z, tint):
    slider = chrono.ChBody()
    slider.SetName(name)
    slider.SetMass(MASS)
    slider.SetInertiaXX(vec(0.1, 0.1, 0.1))
    slider.SetPos(vec(START_X, 0, z))
    slider.EnableCollision(False)
    cyl = chrono.ChVisualShapeCylinder(0.22, 0.45)
    cyl.SetColor(tint)
    slider.AddVisualShape(cyl, chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(slider)
    return slider


def make_prismatic(system, slider, ground, z):
    joint = chrono.ChLinkLockPrismatic()
    joint.Initialize(slider, ground, chrono.ChFramed(vec(0, 0, z), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddLink(joint)
    return joint


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed ground with two guide rails")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    for z in (-1.0, 1.0):
        rail = chrono.ChVisualShapeBox(8.0, 0.08, 0.08)
        rail.SetColor(color(0.55, 0.55, 0.55))
        ground.AddVisualShape(rail, chrono.ChFramed(vec(0, -0.06, z)))

    link_slider = make_slider(system, "red slider driven by prismatic ForceZ", -1.0, color(0.75, 0.05, 0.04))
    body_slider = make_slider(system, "blue slider driven by body ChForce", 1.0, color(0.05, 0.18, 0.75))
    link_joint = make_prismatic(system, link_slider, ground, -1.0)
    body_joint = make_prismatic(system, body_slider, ground, 1.0)

    modulation = chrono.ChFunctionSine(FORCE_AMPLITUDE, FREQ)
    link_joint.ForceZ().SetActive(True)
    link_joint.ForceZ().SetActuatorForceTorque(1.0)
    link_joint.ForceZ().SetActuatorModulation(modulation)

    body_force = chrono.ChForce()
    body_force.SetF_x(modulation)
    body_slider.AddForce(body_force)

    return system, {
        "link_slider": link_slider,
        "body_slider": body_slider,
        "link_joint": link_joint,
        "body_joint": body_joint,
        "modulation": modulation,
    }


def analytical_motion(t):
    omega = 2.0 * math.pi * FREQ
    accel_amp = FORCE_AMPLITUDE / MASS
    x = START_X + accel_amp / omega * (t - math.sin(omega * t) / omega)
    v = accel_amp / omega * (1.0 - math.cos(omega * t))
    force = FORCE_AMPLITUDE * math.sin(omega * t)
    return x, v, force


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    t = system.GetChTime()
    x_ref, v_ref, force = analytical_motion(t)
    link_x = items["link_slider"].GetPos().x
    body_x = items["body_slider"].GetPos().x
    link_vx = items["link_slider"].GetPosDt().x
    body_vx = items["body_slider"].GetPosDt().x
    print(
        f"t={t:.4f} force={force:+.6f} "
        f"link_x={link_x:+.6f} body_x={body_x:+.6f} x_delta={link_x - body_x:+.3e} "
        f"link_vx={link_vx:+.6f} body_vx={body_vx:+.6f} vx_delta={link_vx - body_vx:+.3e} "
        f"analytic_x={x_ref:+.6f} analytic_vx={v_ref:+.6f} "
        f"analytic_error=({link_x - x_ref:+.3e},{link_vx - v_ref:+.3e})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono prismatic force comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(-1.5, 2.2, -6.5), vec(-1.5, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawAllLinkframes(vis, 0.55)
        chronoirr.drawLabel3D(vis, "prismatic ForceZ actuator", items["link_slider"].GetPos() + vec(-0.9, 0.35, 0), color(0.75, 0.05, 0.04))
        chronoirr.drawLabel3D(vis, "body ChForce actuator", items["body_slider"].GetPos() + vec(-0.75, 0.35, 0), color(0.05, 0.18, 0.75))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

