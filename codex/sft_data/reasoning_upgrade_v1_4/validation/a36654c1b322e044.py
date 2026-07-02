import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


TRANSLATIONAL_STIFFNESS = 50000.0
TRANSLATIONAL_DAMPING = 1000.0
ROTATIONAL_STIFFNESS = 3000.0
ROTATIONAL_DAMPING = 20.0
WEIGHT_MASS = 50.0
STEP = 5.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


class MutableLine:
    def __init__(self, system, name, tint):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(4)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, p1, p2):
        self.shape.SetLineGeometry(chrono.ChLineSegment(p1, p2))
        self.body.UpdateVisualModel()


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    cube = chrono.ChBodyEasyBox(0.5, 0.5, 0.5, 100.0, True, False)
    cube.SetName("fixed cube bushing support")
    cube.SetFixed(True)
    cube.SetPos(vec(0, 0, 0))
    cube.GetVisualShape(0).SetColor(color(0.02, 0.02, 0.02))
    system.Add(cube)

    cylinder = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, 0.2, 1.0, 200.0, True, False)
    cylinder.SetName("bushing supported cylinder")
    cylinder.SetFixed(False)
    cylinder.SetPos(vec(0, 0, 0))
    cylinder.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.86))
    system.Add(cylinder)

    weight = chrono.ChBodyEasyBox(0.2, 0.2, 0.2, 1000.0, True, False)
    weight.SetName("hanging weight")
    weight.SetFixed(False)
    weight.SetPos(vec(0, -1, 0.5))
    weight.SetMass(WEIGHT_MASS)
    weight.GetVisualShape(0).SetColor(color(0.1, 0.9, 0.1))
    system.Add(weight)

    distance = chrono.ChLinkDistance()
    distance.SetName("weight-to-cylinder distance link")
    distance.Initialize(weight, cylinder, True, vec(0, 0, 0), vec(0, 0, 0.5))
    system.Add(distance)

    k_factor = chrono.ChMatrix66d()
    r_factor = chrono.ChMatrix66d()
    for i in range(3):
        k_factor.SetItem(i, i, TRANSLATIONAL_STIFFNESS)
        r_factor.SetItem(i, i, TRANSLATIONAL_DAMPING)
    for i in range(3, 6):
        k_factor.SetItem(i, i, ROTATIONAL_STIFFNESS)
        r_factor.SetItem(i, i, ROTATIONAL_DAMPING)

    bushing = chrono.ChLinkBushing()
    bushing.SetName("cube-cylinder 6D bushing")
    bushing.Initialize(cube, cylinder, chrono.ChFramed(vec(0, 0.5, 0), chrono.QUNIT), k_factor, r_factor)
    system.Add(bushing)

    line = MutableLine(system, "mutable distance-link visual", color(0.1, 0.9, 0.1))
    update_visuals(distance, line)
    return system, cube, cylinder, weight, distance, bushing, line


def update_visuals(distance, line):
    line.update(distance.GetEndPoint1Abs(), distance.GetEndPoint2Abs())


def simulate(duration, step):
    system, cube, cylinder, weight, distance, bushing, line = build_system()
    max_distance_error = 0.0
    max_cylinder_disp = 0.0
    max_weight_speed = 0.0
    rest_distance = distance.GetCurrentDistance()
    while system.GetChTime() < duration - 1.0e-12:
        update_visuals(distance, line)
        max_distance_error = max(max_distance_error, abs(distance.GetCurrentDistance() - rest_distance))
        max_cylinder_disp = max(max_cylinder_disp, cylinder.GetPos().Length())
        max_weight_speed = max(max_weight_speed, weight.GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(distance, line)
    max_distance_error = max(max_distance_error, abs(distance.GetCurrentDistance() - rest_distance))
    max_cylinder_disp = max(max_cylinder_disp, cylinder.GetPos().Length())
    max_weight_speed = max(max_weight_speed, weight.GetPosDt().Length())
    return system, cube, cylinder, weight, distance, bushing, line, rest_distance, max_distance_error, max_cylinder_disp, max_weight_speed


def print_state(system, cube, cylinder, weight, distance, bushing, line, rest_distance, max_distance_error, max_cylinder_disp, max_weight_speed):
    cpos = cylinder.GetPos()
    wpos = weight.GetPos()
    print(
        f"t={system.GetChTime():.4f} cylinder=({cpos.x:+.8f},{cpos.y:+.8f},{cpos.z:+.8f}) "
        f"weight=({wpos.x:+.8f},{wpos.y:+.8f},{wpos.z:+.8f}) current_distance={distance.GetCurrentDistance():.8f} "
        f"rest_distance={rest_distance:.8f} max_distance_error={max_distance_error:.3e} max_cylinder_disp={max_cylinder_disp:.8f} "
        f"max_weight_speed={max_weight_speed:.8f} kt={TRANSLATIONAL_STIFFNESS:.1f} ct={TRANSLATIONAL_DAMPING:.1f} "
        f"kr={ROTATIONAL_STIFFNESS:.1f} cr={ROTATIONAL_DAMPING:.1f} weight_mass={WEIGHT_MASS:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, cube, cylinder, weight, distance, bushing, line = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono bushing with hanging weight")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.5, 0.5, 1.5), vec(0, -0.4, 0.3))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(distance, line)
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

