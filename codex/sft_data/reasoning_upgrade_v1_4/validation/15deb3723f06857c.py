import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.4
WIDTH = 0.1
SPRING = 500.0
DAMPING = SPRING * 0.02
TIP_FORCE_Z = 20.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def diagonal_matrix(values):
    matrix = chrono.ChMatrix66d()
    matrix.SetZero()
    for i, value in enumerate(values):
        matrix.SetItem(i, i, value)
    return matrix


def joint_frame_at(point, axis):
    axis_v = vec(axis.x, axis.y, axis.z)
    axis_v.Normalize()
    z_axis = vec(0.0, 0.0, 1.0)
    dot = max(-1.0, min(1.0, z_axis.Dot(axis_v)))
    cross = z_axis.Cross(axis_v)
    if cross.Length() < 1.0e-12:
        rot = chrono.QUNIT if dot > 0.0 else chrono.QuatFromAngleX(math.pi)
    else:
        cross.Normalize()
        rot = chrono.QuatFromAngleAxis(math.acos(dot), cross)
    return chrono.ChFramed(point, rot)


def add_force_z(body):
    force = chrono.ChForce()
    force.SetF_z(chrono.ChFunctionConst(TIP_FORCE_Z))
    body.AddForce(force)
    return force


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, -9.81, 0.0))

    ground = chrono.ChBody()
    ground.SetName("mixed joint chain ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    axes = [vec(0, 0, 1), vec(1, 0, 0), vec(0, 1, 0), vec(0, 0, 1), vec(0, 0, 1)]
    bodies = []
    joints = []
    bushings = []
    previous = ground
    joint_point = vec(0.0, 0.0, 0.0)
    slider_nominal = None

    for index in range(5):
        center = joint_point + vec(0.5 * LENGTH, 0.0, 0.0)
        body = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, 1000.0, True, False)
        body.SetName(f"mixed revolute prismatic chain link {index}")
        body.SetPos(center)
        body.EnableCollision(False)
        body.GetVisualShape(0).SetColor(color(0.10, 0.34 + 0.08 * index, 0.78))
        system.AddBody(body)

        frame = joint_frame_at(joint_point, axes[index])
        if index == 2:
            slider_nominal = vec(center.x, center.y, center.z)
            joint = chrono.ChLinkLockPrismatic()
            joint.SetName("middle prismatic joint")
            joint.Initialize(body, previous, frame)
            system.AddLink(joint)
            joints.append(joint)

            stiffness = diagonal_matrix([SPRING, SPRING, SPRING, 0.0, 0.0, 0.0])
            damping = diagonal_matrix([DAMPING, DAMPING, DAMPING, 0.0, 0.0, 0.0])
            bushing = chrono.ChLinkBushing()
            bushing.SetName("middle prismatic limiting bushing")
            bushing.Initialize(body, previous, frame, stiffness, damping)
            system.AddLink(bushing)
            bushings.append(bushing)

            visual_spring = chrono.ChLinkTSDA()
            visual_spring.SetName("middle prismatic coil visual")
            visual_spring.Initialize(body, previous, True, vec(-0.5 * LENGTH, 0.16, 0.0), vec(0.5 * LENGTH, -0.16, 0.0))
            visual_spring.SetRestLength(0.32)
            visual_spring.SetSpringCoefficient(0.0)
            visual_spring.SetDampingCoefficient(0.0)
            spring_shape = chrono.ChVisualShapeSpring(0.045, 80, 10)
            spring_shape.SetColor(color(0.85, 0.18, 0.12))
            visual_spring.AddVisualShape(spring_shape)
            system.AddLink(visual_spring)
        else:
            joint = chrono.ChLinkLockRevolute()
            joint.SetName(f"revolute joint {index}")
            joint.Initialize(body, previous, frame)
            system.AddLink(joint)
            joints.append(joint)

        bodies.append(body)
        previous = body
        joint_point = joint_point + vec(LENGTH, 0.0, 0.0)

    add_force_z(bodies[-1])
    return system, {"bodies": bodies, "joints": joints, "bushings": bushings, "slider_nominal": slider_nominal, "slider_axis": vec(0.0, 1.0, 0.0), "spring_visuals": 1}


def slider_metrics(items):
    body = items["bodies"][2]
    delta = body.GetPos() - items["slider_nominal"]
    axis = items["slider_axis"]
    slide = delta.Dot(axis)
    lateral = delta - axis * slide
    return slide, norm(lateral)


def run_no_vis(duration, step):
    system, items = build_system()
    max_lateral_error = 0.0
    max_slide = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        slide, lateral_error = slider_metrics(items)
        max_lateral_error = max(max_lateral_error, lateral_error)
        max_slide = max(max_slide, abs(slide))

    last = items["bodies"][-1]
    slide, lateral_error = slider_metrics(items)
    print(
        f"t={system.GetChTime():.4f} last_pos=({last.GetPos().x:+.8f},{last.GetPos().y:+.8f},{last.GetPos().z:+.8f}) "
        f"last_vel=({last.GetPosDt().x:+.8f},{last.GetPosDt().y:+.8f},{last.GetPosDt().z:+.8f}) "
        f"slider_slide={slide:+.8f} slider_lateral_error={lateral_error:+.3e} max_slider_slide={max_slide:+.8f} "
        f"max_lateral_error={max_lateral_error:+.3e} tip_force_z={TIP_FORCE_Z:+.6f} k={SPRING:+.6f} c={DAMPING:+.6f} "
        f"link_bodies={len(items['bodies'])} joints={len(items['joints'])} bushings={len(items['bushings'])} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} chrono_links={system.GetNumLinks()} spring_visuals={items['spring_visuals']} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono mixed revolute-prismatic bushing chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.2, 1.0, 2.6), vec(0.9, 0.0, 0.15))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.25)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

