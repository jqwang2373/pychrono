import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    d = a - b
    return math.sqrt(d.x * d.x + d.y * d.y + d.z * d.z)


def vector_norm(values):
    return math.sqrt(sum(float(values[i]) * float(values[i]) for i in range(values.Size())))


def make_moved_box(system, name, base_pos, tint):
    body = chrono.ChBodyEasyBox(0.35, 0.25, 0.25, 1000.0, True, False)
    body.SetName(name)
    body.SetPos(base_pos)
    body.GetVisualShape(0).SetColor(tint)
    system.Add(body)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    floor = chrono.ChBodyEasyBox(4.5, 0.08, 1.2, 1000.0, True, False)
    floor.SetName("fixed motion reference")
    floor.SetFixed(True)
    floor.SetPos(vec(0.6, -0.25, 0))
    floor.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.Add(floor)

    base_xyz = vec(-1.2, 0.15, 0)
    body_xyz = make_moved_box(system, "xyz sine plus axis rotation", base_xyz, color(0.85, 0.25, 0.20))
    f_xyz = chrono.ChFunctionPositionXYZFunctions()
    f_xyz.SetFunctionY(chrono.ChFunctionSine(0.18, 0.75))
    f_xyz.SetFunctionZ(chrono.ChFunctionSine(0.10, 0.75))
    f_rot_axis = chrono.ChFunctionRotationAxis()
    f_rot_axis.SetFunctionAngle(chrono.ChFunctionSine(0.35, 0.60))
    f_rot_axis.SetAxis(vec(1, 1, 1).GetNormalized())
    impose_xyz = chrono.ChLinkMotionImposed()
    impose_xyz.SetName("xyz function imposed motion")
    impose_xyz.Initialize(body_xyz, floor, chrono.ChFramed(base_xyz))
    impose_xyz.SetPositionFunction(f_xyz)
    impose_xyz.SetRotationFunction(f_rot_axis)
    system.Add(impose_xyz)

    base_line = vec(0.3, 0.15, 0)
    body_line = make_moved_box(system, "closed spline path motion", base_line, color(0.15, 0.55, 0.85))
    spline_points = chrono.vector_ChVector3d([vec(0, 0, 0), vec(0.35, 0.0, 0), vec(0.45, 0.22, 0.06), vec(0.05, 0.30, 0.08), vec(0, 0, 0)])
    spline = chrono.ChLineBSpline(3, spline_points)
    spline.SetClosed(True)
    f_line = chrono.ChFunctionPositionLine()
    f_line.SetLine(spline)
    f_line.SetSpaceFunction(chrono.ChFunctionRamp(0, 0.35))
    impose_line = chrono.ChLinkMotionImposed()
    impose_line.SetName("bspline path imposed motion")
    impose_line.Initialize(body_line, floor, chrono.ChFramed(base_line))
    impose_line.SetPositionFunction(f_line)
    system.Add(impose_line)
    path_visual = chrono.ChVisualShapeLine()
    path_visual.SetLineGeometry(spline)
    impose_line.AddVisualShape(path_visual)
    body_line.SetPos(base_line + f_line.GetPos(0))

    base_setpoint = vec(1.6, 0.15, 0)
    body_setpoint = make_moved_box(system, "streamed setpoint motion", base_setpoint, color(0.25, 0.75, 0.28))
    f_setpoint = chrono.ChFunctionPositionSetpoint()
    f_setpoint.SetSetpoint(setpoint_value(0.0), 0.0)
    impose_setpoint = chrono.ChLinkMotionImposed()
    impose_setpoint.SetName("streamed position setpoint")
    impose_setpoint.Initialize(body_setpoint, floor, chrono.ChFramed(base_setpoint))
    impose_setpoint.SetPositionFunction(f_setpoint)
    system.Add(impose_setpoint)
    body_setpoint.SetPos(base_setpoint + setpoint_value(0.0))

    return system, {
        "floor": floor,
        "xyz": body_xyz,
        "line": body_line,
        "setpoint": body_setpoint,
        "f_xyz": f_xyz,
        "f_line": f_line,
        "f_setpoint": f_setpoint,
        "base_xyz": base_xyz,
        "base_line": base_line,
        "base_setpoint": base_setpoint,
        "impose_xyz": impose_xyz,
        "impose_line": impose_line,
        "impose_setpoint": impose_setpoint,
    }


def setpoint_value(t):
    return vec(0.22 * math.cos(12.0 * t), 0.22 * math.sin(12.0 * t), 0.0)


def run_no_vis(duration, step):
    system, items = build_system()
    max_xyz_constraint = 0.0
    max_line_constraint = 0.0
    max_setpoint_constraint = 0.0
    max_setpoint_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        t = system.GetChTime()
        items["f_setpoint"].SetSetpoint(setpoint_value(t), t)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_xyz_constraint = max(max_xyz_constraint, vector_norm(items["impose_xyz"].GetConstraintViolation()))
        max_line_constraint = max(max_line_constraint, vector_norm(items["impose_line"].GetConstraintViolation()))
        max_setpoint_constraint = max(max_setpoint_constraint, vector_norm(items["impose_setpoint"].GetConstraintViolation()))
        v = items["setpoint"].GetPosDt()
        max_setpoint_speed = max(max_setpoint_speed, math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z))

    t = system.GetChTime()
    xyz_command = items["f_xyz"].GetPos(t)
    line_command = items["f_line"].GetPos(t)
    setpoint_command = setpoint_value(t)
    print(
        f"t={t:.4f} xyz_pos=({items['xyz'].GetPos().x:+.6f},{items['xyz'].GetPos().y:+.6f},{items['xyz'].GetPos().z:+.6f}) "
        f"xyz_command=({xyz_command.x:+.6f},{xyz_command.y:+.6f},{xyz_command.z:+.6f}) "
        f"line_pos=({items['line'].GetPos().x:+.6f},{items['line'].GetPos().y:+.6f},{items['line'].GetPos().z:+.6f}) "
        f"line_command=({line_command.x:+.6f},{line_command.y:+.6f},{line_command.z:+.6f}) "
        f"setpoint_pos=({items['setpoint'].GetPos().x:+.6f},{items['setpoint'].GetPos().y:+.6f},{items['setpoint'].GetPos().z:+.6f}) "
        f"setpoint_command=({setpoint_command.x:+.6f},{setpoint_command.y:+.6f},{setpoint_command.z:+.6f}) "
        f"constraint_norms=(xyz {vector_norm(items['impose_xyz'].GetConstraintViolation()):.3e}, line {vector_norm(items['impose_line'].GetConstraintViolation()):.3e}, setpoint {vector_norm(items['impose_setpoint'].GetConstraintViolation()):.3e}) "
        f"max_constraint_norms=(xyz {max_xyz_constraint:.3e}, line {max_line_constraint:.3e}, setpoint {max_setpoint_constraint:.3e}) "
        f"max_setpoint_speed={max_setpoint_speed:+.6f}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono imposed motion functions")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.6, 2.2, -3.2), vec(0.5, 0.1, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        t = system.GetChTime()
        items["f_setpoint"].SetSetpoint(setpoint_value(t), t)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=1.5)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
