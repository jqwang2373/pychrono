import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 5.0e-3
WEIGHT_MASS = 50.0
TRANSLATIONAL_STIFFNESS = 50000.0
TRANSLATIONAL_DAMPING = 1000.0
ROTATIONAL_STIFFNESS = 3000.0
ROTATIONAL_DAMPING = 20.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def make_diagonal_bushing_matrices():
    stiffness = chrono.ChMatrix66d()
    damping = chrono.ChMatrix66d()
    for i in range(3):
        stiffness.SetItem(i, i, TRANSLATIONAL_STIFFNESS)
        damping.SetItem(i, i, TRANSLATIONAL_DAMPING)
    for i in range(3, 6):
        stiffness.SetItem(i, i, ROTATIONAL_STIFFNESS)
        damping.SetItem(i, i, ROTATIONAL_DAMPING)
    return stiffness, damping


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    cube = chrono.ChBodyEasyBox(0.5, 0.5, 0.5, 100.0, True, False)
    cube.SetName("fixed cube bushing support")
    cube.SetFixed(True)
    cube.SetPos(vec(0, 0, 0))
    cube.GetVisualShape(0).SetColor(color(0.02, 0.02, 0.02))
    system.Add(cube)

    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.2, 1.0, 200.0, True, False)
    cylinder.SetName("cylinder carried by bushing")
    cylinder.SetFixed(False)
    cylinder.SetPos(vec(0, 0, 0))
    cylinder.GetVisualShape(0).SetColor(color(0.25, 0.35, 0.85))
    system.Add(cylinder)

    weight = chrono.ChBodyEasyBox(0.2, 0.2, 0.2, 1000.0, True, False)
    weight.SetName("green hanging weight")
    weight.SetFixed(False)
    weight.SetPos(vec(0, -1.0, 0.5))
    weight.SetMass(WEIGHT_MASS)
    weight.GetVisualShape(0).SetColor(color(0.10, 0.90, 0.10))
    system.Add(weight)

    link = chrono.ChLinkDistance()
    link.SetName("distance link from weight to cylinder tip")
    link.Initialize(weight, cylinder, True, vec(0, 0, 0), vec(0, 0, 0.5))
    system.AddLink(link)

    line_visual = chrono.ChVisualShapeLine()
    line_visual.SetColor(color(0.10, 0.90, 0.10))
    line_visual.SetLineGeometry(chrono.ChLineSegment(link.GetEndPoint1Abs(), link.GetEndPoint2Abs()))
    cube.AddVisualShape(line_visual)

    stiffness, damping = make_diagonal_bushing_matrices()
    bushing = chrono.ChLinkBushing()
    bushing.SetName("six dof elastic bushing")
    bushing_frame = chrono.ChFramed(vec(0, 0.5, 0), chrono.QUNIT)
    bushing.Initialize(cube, cylinder, bushing_frame, stiffness, damping)
    system.AddLink(bushing)

    return system, {
        "cube": cube,
        "cylinder": cylinder,
        "weight": weight,
        "distance_link": link,
        "line_visual": line_visual,
        "bushing": bushing,
    }


def update_line_visual(items):
    items["line_visual"].SetLineGeometry(
        chrono.ChLineSegment(items["distance_link"].GetEndPoint1Abs(), items["distance_link"].GetEndPoint2Abs())
    )


def run_no_vis(duration, step):
    system, items = build_system()
    max_deflection = 0.0
    max_link_error = 0.0
    while system.GetChTime() < duration - 1e-14:
        current_distance = items["distance_link"].GetCurrentDistance()
        imposed_distance = items["distance_link"].GetImposedDistance()
        max_link_error = max(max_link_error, abs(current_distance - imposed_distance))
        max_deflection = max(max_deflection, norm(items["cylinder"].GetPos()))
        update_line_visual(items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))

    current_distance = items["distance_link"].GetCurrentDistance()
    imposed_distance = items["distance_link"].GetImposedDistance()
    link_error = current_distance - imposed_distance
    max_link_error = max(max_link_error, abs(link_error))
    cylinder_pos = items["cylinder"].GetPos()
    weight_pos = items["weight"].GetPos()
    max_deflection = max(max_deflection, norm(cylinder_pos))
    reaction = items["bushing"].GetForce()
    expected_static_y = WEIGHT_MASS * 9.81 / TRANSLATIONAL_STIFFNESS
    print(
        f"t={system.GetChTime():.4f} cylinder_pos=({cylinder_pos.x:+.6f},{cylinder_pos.y:+.6f},{cylinder_pos.z:+.6f}) "
        f"weight_y={weight_pos.y:+.6f} link_distance={current_distance:+.6f} link_error={link_error:+.3e} "
        f"max_link_error={max_link_error:+.3e} bushing_force=({reaction.x:+.6f},{reaction.y:+.6f},{reaction.z:+.6f}) "
        f"max_deflection={max_deflection:+.6f} expected_static_y={expected_static_y:+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono bushing joint with hanging load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.8, 0.8, 2.0), vec(0, -0.2, 0.2))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        update_line_visual(items)
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "6x6 bushing", vec(-0.35, 0.55, 0), color(0.05, 0.05, 0.05))
        chronoirr.drawLabel3D(vis, "hanging load", items["weight"].GetPos() + vec(0.1, 0.1, 0), color(0.05, 0.25, 0.05))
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

