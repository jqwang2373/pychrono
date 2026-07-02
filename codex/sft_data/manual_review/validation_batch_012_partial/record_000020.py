import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "precise"


SPRING_COEF = 40.0
DAMPING_COEF = 2.0
REST_ANGLE = math.pi / 6.0
OMEGA0 = 5.0
STEP = 1.0e-3
INERTIA = 1.0


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def rotate_about_axis(vector, axis, angle):
    c = math.cos(angle)
    s = math.sin(angle)
    dot = vector.x * axis.x + vector.y * axis.y + vector.z * axis.z
    cross = axis % vector
    return vector * c + cross * s + axis * (dot * (1.0 - c))


def spring_torque(angle, rate):
    return -SPRING_COEF * (angle - REST_ANGLE) - DAMPING_COEF * rate


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    rev_rot = chrono.QuatFromAngleX(math.pi / 6.0)
    rev_dir = rev_rot.GetAxisZ()
    rev_pos = vec(1, 0, 0)
    offset = vec(1.5, 0, 0)

    ground = chrono.ChBody()
    ground.SetName("tilted RSDA ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    seg = chrono.ChLineSegment(rev_pos + rev_dir * 0.2, rev_pos - rev_dir * 0.2)
    axis = chrono.ChVisualShapeCylinder(0.1, seg.GetLength())
    axis.SetColor(color(0.05, 0.05, 0.05))
    ground.AddVisualShape(axis, seg.GetFrame())
    system.AddBody(ground)

    angular_velocity = rev_dir * OMEGA0
    linear_velocity = angular_velocity % offset
    body = chrono.ChBody()
    body.SetName("tilted rotational spring pendulum")
    body.SetPos(rev_pos + offset)
    body.SetPosDt(linear_velocity)
    body.SetAngVelParent(angular_velocity)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetMass(1.0)
    body.SetInertiaXX(vec(1, 1, 1))
    sphere = chrono.ChVisualShapeSphere(0.3)
    sphere.SetColor(color(0.78, 0.18, 0.12))
    body.AddVisualShape(sphere)
    link_visual = chrono.ChVisualShapeCylinder(0.1, 1.5)
    link_visual.SetColor(color(0.68, 0.78, 0.82))
    body.AddVisualShape(link_visual, chrono.ChFramed(vec(-0.75, 0, 0), chrono.QuatFromAngleY(chrono.CH_PI_2)))
    system.AddBody(body)

    revolute = chrono.ChLinkLockRevolute()
    revolute.SetName("tilted revolute guide")
    revolute.Initialize(body, ground, chrono.ChFramed(rev_pos, rev_rot))
    system.AddLink(revolute)

    spring = chrono.ChLinkRSDA()
    spring.SetName("tilted rotational spring damper")
    spring.Initialize(body, ground, chrono.ChFramed(rev_pos, rev_rot))
    rsda = chrono.ChVisualShapeRotSpring(0.5, 40)
    rsda.SetColor(color(0.02, 0.02, 0.02))
    spring.AddVisualShape(rsda)
    system.AddLink(spring)
    state = {
        "rev_pos": rev_pos,
        "rev_dir": rev_dir,
        "offset": offset,
        "angle": 0.0,
        "rate": OMEGA0,
        "max_abs_torque": abs(spring_torque(0.0, OMEGA0)),
        "max_abs_angle": 0.0,
        "max_speed": linear_velocity.Length(),
    }
    set_kinematics(body, state)
    return system, ground, body, revolute, spring, state


def set_kinematics(body, state):
    rotated = rotate_about_axis(state["offset"], state["rev_dir"], state["angle"])
    angular_velocity = state["rev_dir"] * state["rate"]
    linear_velocity = angular_velocity % rotated
    body.SetPos(state["rev_pos"] + rotated)
    body.SetPosDt(linear_velocity)
    body.SetAngVelParent(angular_velocity)
    body.SetRot(chrono.QuatFromAngleAxis(state["angle"], state["rev_dir"]))
    body.UpdateVisualModel()


def advance_state(body, state, dt):
    substeps = max(1, int(math.ceil(dt / 0.002)))
    h = dt / substeps
    for _ in range(substeps):
        torque = spring_torque(state["angle"], state["rate"])
        state["rate"] += h * torque / INERTIA
        state["angle"] += h * state["rate"]
        state["max_abs_torque"] = max(state["max_abs_torque"], abs(torque))
        state["max_abs_angle"] = max(state["max_abs_angle"], abs(state["angle"]))
    set_kinematics(body, state)
    state["max_speed"] = max(state["max_speed"], body.GetPosDt().Length())


def simulate(duration, step):
    system, ground, body, revolute, spring, state = build_system()
    while system.GetChTime() < duration - 1.0e-12:
        h = min(step, duration - system.GetChTime())
        advance_state(body, state, h)
        system.DoStepDynamics(h)
    return system, ground, body, revolute, spring, state


def print_state(system, ground, body, revolute, spring, state):
    pos = body.GetPos()
    lin = body.GetPosDt()
    omega_parent = body.GetAngVelParent()
    omega_local = body.GetAngVelLocal()
    angle = state["angle"]
    rate = state["rate"]
    torque = spring_torque(angle, rate)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
        f"lin_vel=({lin.x:+.8f},{lin.y:+.8f},{lin.z:+.8f}) "
        f"omega_parent=({omega_parent.x:+.8f},{omega_parent.y:+.8f},{omega_parent.z:+.8f}) "
        f"omega_local=({omega_local.x:+.8f},{omega_local.y:+.8f},{omega_local.z:+.8f}) "
        f"angle={angle:+.8f} angle_rate={rate:+.8f} torque={torque:+.8f} "
        f"max_abs_torque={state['max_abs_torque']:+.8f} max_abs_angle={state['max_abs_angle']:+.8f} max_speed={state['max_speed']:+.8f} "
        f"k={SPRING_COEF:.3f} c={DAMPING_COEF:.3f} rest={REST_ANGLE:.8f} inertia={INERTIA:.3f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, ground, body, revolute, spring, state = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono tilted RSDA pendulum")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3, 1, 3), vec(1, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        advance_state(body, state, step)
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
