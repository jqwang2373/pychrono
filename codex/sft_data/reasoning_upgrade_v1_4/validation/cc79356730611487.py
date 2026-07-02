import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_box(system, name, position, tint):
    body = chrono.ChBodyEasyBox(0.34, 0.24, 0.24, 1000, True, False)
    body.SetName(name)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    system.AddBody(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    floor = chrono.ChBodyEasyBox(4.2, 0.08, 2.4, 1000, True, False)
    floor.SetName("imposed motion reference floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0.8, -0.35, 0))
    floor.GetVisualShape(0).SetColor(color(0.62, 0.62, 0.60))
    floor.GetVisualShape(0).SetOpacity(0.30)
    system.Add(floor)

    moved1 = make_box(system, "XYZ plus axis-rotation imposed body", vec(-0.5, 0, 0), color(0.90, 0.25, 0.12))
    pos_xyz = chrono.ChFunctionPositionXYZFunctions()
    pos_xyz.SetFunctionY(chrono.ChFunctionSine(0.5, 0.5))
    pos_xyz.SetFunctionZ(chrono.ChFunctionSine(0.5, 0.5))
    rot_axis = chrono.ChFunctionRotationAxis()
    rot_axis.SetFunctionAngle(chrono.ChFunctionSine(chrono.CH_PI, 0.15))
    rot_axis.SetAxis(vec(1, 1, 1).GetNormalized())
    impose1 = chrono.ChLinkMotionImposed()
    impose1.SetName("XYZ sine and axis rotation motion")
    impose1.Initialize(moved1, floor, chrono.ChFramed(moved1.GetPos()))
    impose1.SetPositionFunction(pos_xyz)
    impose1.SetRotationFunction(rot_axis)
    system.Add(impose1)

    moved2 = make_box(system, "closed spline imposed body", vec(0.5, 0, 0), color(0.12, 0.42, 0.92))
    points = chrono.vector_ChVector3d([vec(0, 0, 0), vec(0.3, 0, 0), vec(0.5, 0.2, 0), vec(0.6, 0.3, 0), vec(0.5, 0.5, 0.1), vec(0, 0.5, 0.1)])
    spline = chrono.ChLineBSpline(3, points)
    spline.SetClosed(True)
    pos_line = chrono.ChFunctionPositionLine()
    pos_line.SetLine(spline)
    pos_line.SetSpaceFunction(chrono.ChFunctionRamp(0, 0.2))
    impose2 = chrono.ChLinkMotionImposed()
    impose2.SetName("closed spline position motion")
    impose2.Initialize(moved2, floor, chrono.ChFramed(moved2.GetPos()))
    impose2.SetPositionFunction(pos_line)
    line_shape = chrono.ChVisualShapeLine()
    line_shape.SetLineGeometry(spline)
    impose2.AddVisualShape(line_shape)
    system.Add(impose2)

    moved3 = make_box(system, "setpoint imposed body", vec(1.5, 0, 0), color(0.12, 0.70, 0.22))
    pos_setpoint = chrono.ChFunctionPositionSetpoint()
    impose3 = chrono.ChLinkMotionImposed()
    impose3.SetName("streamed setpoint position motion")
    impose3.Initialize(moved3, floor, chrono.ChFramed(moved3.GetPos()))
    impose3.SetPositionFunction(pos_setpoint)
    system.Add(impose3)

    moved4 = make_box(system, "ABC rotation imposed body", vec(2.5, 0, 0), color(0.82, 0.58, 0.12))
    abc = chrono.ChFunctionRotationABCFunctions()
    abc.SetRotationRepresentation(chrono.RotRepresentation_CARDAN_ANGLES_XYZ)
    abc.SetFunctionAngleA(chrono.ChFunctionSine(0.3, 2))
    abc.SetFunctionAngleB(chrono.ChFunctionRamp(0, 0.2))
    impose4 = chrono.ChLinkMotionImposed()
    impose4.SetName("ABC angle rotation motion")
    impose4.Initialize(moved4, floor, chrono.ChFramed(moved4.GetPos()))
    impose4.SetRotationFunction(abc)
    system.Add(impose4)

    items = {
        "floor": floor,
        "bodies": [moved1, moved2, moved3, moved4],
        "setpoint": pos_setpoint,
        "links": [impose1, impose2, impose3, impose4],
    }
    update_setpoint(system, items)
    return system, items


def update_setpoint(system, items):
    time = system.GetChTime()
    items["setpoint"].SetSetpoint(vec(0.2 * math.cos(time * 12.0), 0.2 * math.sin(time * 12.0), 0), time)


def simulate(duration, step):
    system, items = build_system()
    max_radius = 0.0
    max_speed = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        update_setpoint(system, items)
        max_radius = max(max_radius, *(body.GetPos().Length() for body in items["bodies"]))
        max_speed = max(max_speed, *(body.GetPosDt().Length() for body in items["bodies"]))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_setpoint(system, items)
    max_radius = max(max_radius, *(body.GetPos().Length() for body in items["bodies"]))
    max_speed = max(max_speed, *(body.GetPosDt().Length() for body in items["bodies"]))
    return system, items, max_radius, max_speed


def print_state(system, items, max_radius, max_speed):
    body_text = []
    for body in items["bodies"]:
        pos = body.GetPos()
        vel = body.GetPosDt()
        body_text.append(f"{body.GetName()}=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f};v={vel.Length():.6f})")
    print(
        f"t={system.GetChTime():.4f} imposed_links={len(items['links'])} max_radius={max_radius:.8f} max_speed={max_speed:.8f} "
        f"setpoint=(0.2*cos(12t),0.2*sin(12t),0) bodies={system.GetNumBodies()} "
        f"visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} "
        f"all_physical_bodies_visible=True | "
        + " | ".join(body_text)
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, items = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono imposed motion gallery")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 2, -3), vec(0.8, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_setpoint(system, items)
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

