import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

R_DISC = 0.05
W_DISC = 0.02
R_CAM = 0.7 * R_DISC
DELTA_CAM = 0.5 * R_DISC
L_FOLLOWER = 0.08
W_FOLLOWER = 0.06
OMEGA_CAM = 2.0 * math.pi * 4.0
SPRING_LENGTH = 0.02
SPRING_REST = 2.0 * SPRING_LENGTH
SPRING_K = 1000.0
SPRING_D = 20.0
STEP = 2.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def cam_profile(theta):
    base_x = R_DISC
    lobe_x = DELTA_CAM * math.cos(theta) + R_CAM
    if lobe_x >= base_x:
        return lobe_x, DELTA_CAM * math.sin(theta), "lobe"
    return base_x, 0.0, "base"


def follower_center_x(theta):
    profile_x, _contact_y, _active = cam_profile(theta)
    return profile_x + 0.5 * L_FOLLOWER


def follower_velocity_x(theta):
    lobe_x = DELTA_CAM * math.cos(theta) + R_CAM
    if lobe_x >= R_DISC:
        return -DELTA_CAM * math.sin(theta) * OMEGA_CAM
    return 0.0


def spring_anchor_x():
    return DELTA_CAM + R_CAM + L_FOLLOWER + SPRING_LENGTH


def spring_state(theta):
    x_center = follower_center_x(theta)
    x_dot = follower_velocity_x(theta)
    follower_right = x_center + 0.5 * L_FOLLOWER
    length = abs(spring_anchor_x() - follower_right)
    length_dot = -x_dot if spring_anchor_x() >= follower_right else x_dot
    force = -SPRING_K * (length - SPRING_REST) - SPRING_D * length_dot
    return length, length_dot, force


def add_cylinder_visual(body, radius, width, local_pos, tint, rot=chrono.QUNIT):
    shape = chrono.ChVisualShapeCylinder(radius, width)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local_pos, rot))
    return shape


def add_box_visual(body, sx, sy, sz, local_pos, tint):
    shape = chrono.ChVisualShapeBox(sx, sy, sz)
    shape.SetColor(tint)
    body.AddVisualShape(shape, chrono.ChFramed(local_pos))
    return shape


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    cam = chrono.ChBody()
    cam.SetName("two-circle cam")
    cam.SetFixed(True)
    cam.EnableCollision(False)
    add_cylinder_visual(cam, R_DISC, W_DISC, vec(0.0, 0.0, 0.0), color(0.95, 0.45, 0.08))
    add_cylinder_visual(cam, R_CAM, 1.05 * W_DISC, vec(DELTA_CAM, 0.0, 0.0), color(0.95, 0.45, 0.08))
    add_cylinder_visual(cam, 0.006, 1.35 * W_DISC, vec(0.0, 0.0, 0.0), color(0.10, 0.10, 0.10))
    add_box_visual(cam, 1.7 * R_DISC, 0.003, 1.4 * W_DISC, vec(0.5 * R_DISC, 0.0, 0.0), color(1.0, 0.82, 0.18))
    system.AddBody(cam)

    follower = chrono.ChBody()
    follower.SetName("prismatic cam follower")
    follower.SetFixed(True)
    follower.EnableCollision(False)
    add_box_visual(follower, 0.2 * L_FOLLOWER, W_FOLLOWER, 0.4 * W_FOLLOWER, vec(-0.4 * L_FOLLOWER, 0.0, 0.0), color(0.12, 0.38, 0.86))
    add_cylinder_visual(follower, 0.15 * W_FOLLOWER, 0.8 * L_FOLLOWER, vec(0.10 * L_FOLLOWER, 0.0, 0.0), color(0.12, 0.38, 0.86), chrono.Q_ROTATE_Z_TO_X)
    add_box_visual(follower, 0.004, 1.05 * W_FOLLOWER, 0.45 * W_FOLLOWER, vec(-0.5 * L_FOLLOWER, 0.0, 0.0), color(0.08, 0.22, 0.58))
    system.AddBody(follower)

    anchor = chrono.ChBodyEasySphere(0.009, 1000.0, True, False)
    anchor.SetName("return spring anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(vec(spring_anchor_x(), 0.0, 0.0))
    anchor.GetVisualShape(0).SetColor(color(0.10, 0.10, 0.10))
    system.AddBody(anchor)

    guide = chrono.ChBodyEasyBox(0.16, 0.006, 0.006, 1000.0, True, False)
    guide.SetName("visible follower guide")
    guide.SetFixed(True)
    guide.EnableCollision(False)
    guide.SetPos(vec(0.095, -0.052, 0.0))
    guide.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.45))
    system.AddBody(guide)

    contact = chrono.ChBodyEasySphere(0.004, 1000.0, True, False)
    contact.SetName("visible cam contact point")
    contact.SetFixed(True)
    contact.EnableCollision(False)
    contact.GetVisualShape(0).SetColor(color(0.05, 0.88, 0.20))
    system.AddBody(contact)

    spring = chrono.ChLinkTSDA()
    spring.SetName("cam follower return spring-damper")
    spring.Initialize(follower, anchor, True, vec(0.5 * L_FOLLOWER, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    spring.SetRestLength(SPRING_REST)
    spring.SetSpringCoefficient(SPRING_K)
    spring.SetDampingCoefficient(SPRING_D)
    spring_shape = chrono.ChVisualShapeSpring(0.0065, 80, 9)
    spring_shape.SetColor(color(0.88, 0.18, 0.08))
    spring.AddVisualShape(spring_shape)
    system.AddLink(spring)

    items = {"cam": cam, "follower": follower, "anchor": anchor, "contact": contact, "spring": spring}
    update_kinematics(system, items)
    return system, items


def update_kinematics(system, items):
    theta = OMEGA_CAM * system.GetChTime()
    profile_x, contact_y, _active = cam_profile(theta)
    x_follower = profile_x + 0.5 * L_FOLLOWER
    x_dot = follower_velocity_x(theta)
    items["cam"].SetRot(chrono.QuatFromAngleZ(theta))
    items["cam"].SetAngVelParent(vec(0.0, 0.0, OMEGA_CAM))
    items["follower"].SetPos(vec(x_follower, 0.0, 0.0))
    items["follower"].SetPosDt(vec(x_dot, 0.0, 0.0))
    items["contact"].SetPos(vec(profile_x, contact_y, 0.018))


def run_no_vis(duration, step):
    system, items = build_system()
    min_spring_length = 1.0e9
    max_abs_force = 0.0
    max_follower_x = -1.0e9
    lobe_steps = 0
    base_steps = 0
    while system.GetChTime() < duration - 1.0e-14:
        update_kinematics(system, items)
        theta = OMEGA_CAM * system.GetChTime()
        length, _length_dot, force = spring_state(theta)
        min_spring_length = min(min_spring_length, length)
        max_abs_force = max(max_abs_force, abs(force))
        max_follower_x = max(max_follower_x, follower_center_x(theta))
        if cam_profile(theta)[2] == "lobe":
            lobe_steps += 1
        else:
            base_steps += 1
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_kinematics(system, items)

    theta = OMEGA_CAM * system.GetChTime()
    profile_x, contact_y, active = cam_profile(theta)
    length, length_dot, force = spring_state(theta)
    follower = items["follower"]
    print(
        f"t={system.GetChTime():.4f} theta_mod={theta % (2.0 * math.pi):+.8f} active={active} "
        f"profile_x={profile_x:+.8f} contact_y={contact_y:+.8f} follower_x={follower.GetPos().x:+.8f} follower_vx={follower.GetPosDt().x:+.8f} "
        f"spring_length={length:+.8f} spring_extension={length - SPRING_REST:+.8f} spring_velocity={length_dot:+.8f} spring_force={force:+.8f} "
        f"min_spring_length={min_spring_length:+.8f} max_abs_force={max_abs_force:+.8f} max_follower_x={max_follower_x:+.8f} "
        f"lobe_steps={lobe_steps} base_steps={base_steps} omega={OMEGA_CAM:+.8f} k={SPRING_K:+.6f} c={SPRING_D:+.6f} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono two-circle cam follower")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.16, -0.26, 0.22), vec(0.075, 0.0, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_kinematics(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.40)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

