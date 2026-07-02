import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


LENGTH = 1.0
WIDTH = 0.1
DENSITY = 5000.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))

    ground = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    ground.SetName("fixed revolute support marker")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    ground.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.Add(ground)

    link0 = chrono.ChBodyEasyBox(LENGTH, WIDTH, WIDTH, DENSITY, True, False)
    link0.SetName("first marker-style link")
    link0.SetPos(vec(0.5 * LENGTH, 0, 0))
    link0.GetVisualShape(0).SetColor(color(0.92, 0.12, 0.08))
    system.Add(link0)

    link1 = chrono.ChBodyEasyBox(WIDTH, WIDTH, LENGTH, DENSITY, True, False)
    link1.SetName("second marker-style link")
    link1.SetPos(vec(LENGTH, 0, 0.5 * LENGTH))
    link1.GetVisualShape(0).SetColor(color(0.55, 0.85, 0.35))
    system.Add(link1)

    ground_joint = chrono.ChLinkLockRevolute()
    ground_joint.SetName("ground revolute marker joint")
    ground_joint.Initialize(link0, ground, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
    system.Add(ground_joint)

    elbow_joint = chrono.ChLinkLockRevolute()
    elbow_joint.SetName("elbow revolute marker joint")
    elbow_joint.Initialize(link1, link0, chrono.ChFramed(vec(LENGTH, 0, 0), chrono.Q_ROTATE_Z_TO_X))
    system.Add(elbow_joint)

    elbow_marker = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    elbow_marker.SetName("fixed initial elbow marker")
    elbow_marker.SetFixed(True)
    elbow_marker.SetPos(vec(LENGTH, 0, 0))
    elbow_marker.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
    system.Add(elbow_marker)
    return system, ground, link0, link1, ground_joint, elbow_joint, elbow_marker


def joint_gaps(link0, link1):
    ground_gap = link0.TransformPointLocalToParent(vec(-0.5 * LENGTH, 0, 0)).Length()
    elbow_a = link0.TransformPointLocalToParent(vec(0.5 * LENGTH, 0, 0))
    elbow_b = link1.TransformPointLocalToParent(vec(0, 0, -0.5 * LENGTH))
    return ground_gap, (elbow_a - elbow_b).Length(), elbow_a, elbow_b


def simulate(duration, step):
    system, ground, link0, link1, ground_joint, elbow_joint, elbow_marker = build_system()
    max_tip_speed = 0.0
    max_joint_gap = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        ground_gap, elbow_gap, _, _ = joint_gaps(link0, link1)
        max_joint_gap = max(max_joint_gap, ground_gap, elbow_gap)
        max_tip_speed = max(max_tip_speed, link0.GetPosDt().Length(), link1.GetPosDt().Length())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    ground_gap, elbow_gap, _, _ = joint_gaps(link0, link1)
    max_joint_gap = max(max_joint_gap, ground_gap, elbow_gap)
    max_tip_speed = max(max_tip_speed, link0.GetPosDt().Length(), link1.GetPosDt().Length())
    return system, ground, link0, link1, ground_joint, elbow_joint, elbow_marker, max_tip_speed, max_joint_gap


def print_state(system, ground, link0, link1, ground_joint, elbow_joint, elbow_marker, max_tip_speed, max_joint_gap):
    tip = link1.TransformPointLocalToParent(vec(0, 0, 0.5 * LENGTH))
    ground_gap, elbow_gap, elbow_a, elbow_b = joint_gaps(link0, link1)
    print(
        f"t={system.GetChTime():.4f} link0=({link0.GetPos().x:+.8f},{link0.GetPos().y:+.8f},{link0.GetPos().z:+.8f}) "
        f"link1=({link1.GetPos().x:+.8f},{link1.GetPos().y:+.8f},{link1.GetPos().z:+.8f}) "
        f"tip=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) elbow=({elbow_a.x:+.8f},{elbow_a.y:+.8f},{elbow_a.z:+.8f}) "
        f"joint_gaps=({ground_gap:.3e},{elbow_gap:.3e}) max_joint_gap={max_joint_gap:.3e} "
        f"speeds=({link0.GetPosDt().Length():+.8f},{link1.GetPosDt().Length():+.8f}) max_speed={max_tip_speed:+.8f} "
        f"length={LENGTH:.1f} width={WIDTH:.2f} density={DENSITY:.1f} "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, link0, link1, ground_joint, elbow_joint, elbow_marker = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono marker-style two-link chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.2, 0.8, 2.5), vec(0.75, -0.2, 0.25))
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

