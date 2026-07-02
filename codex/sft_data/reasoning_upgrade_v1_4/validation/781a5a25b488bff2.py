import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

N_TEETH = 16
N_LINKS_FREE = 7
N_LINKS = 2 * N_LINKS_FREE + N_TEETH
R_ROLLER = 0.005
L_LINK = 0.030
W_LINK = 0.012
T_PLATE = 0.002
H_PLATE = 0.012
PHI_TOOTH = 2.0 * math.pi / N_TEETH
R_SPROCKET_PITCH = L_LINK / (2.0 * math.sin(0.5 * PHI_TOOTH))
R_SPROCKET_INNER = R_SPROCKET_PITCH - R_ROLLER
W_SPROCKET = 0.95 * W_LINK
CENTER_TOP = (0.0, 0.0)
CENTER_BOTTOM = (0.0, -N_LINKS_FREE * L_LINK)
SUPPORT_STIFFNESS = 1000.0
SUPPORT_DAMPING = 100.0
SUPPORT_PRELOAD = 10.0
TORSIONAL_DAMPING = 0.01
STEP = 1.0e-4


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def distance(a, b):
    return math.sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2 + (b[2] - a[2]) ** 2)


def append_line(points, a, b, steps):
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        points.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])))


def append_arc(points, center, radius, a0, a1, steps, z):
    for i in range(steps + 1):
        if points and i == 0:
            continue
        u = i / steps
        angle = a0 + u * (a1 - a0)
        points.append((center[0] + radius * math.cos(angle), center[1] + radius * math.sin(angle), z))


def make_chain_path(z=0.018):
    points = []
    append_line(points, (-R_SPROCKET_PITCH, CENTER_BOTTOM[1], z), (-R_SPROCKET_PITCH, CENTER_TOP[1], z), N_LINKS_FREE)
    append_arc(points, CENTER_TOP, R_SPROCKET_PITCH, math.pi, 0.0, max(12, N_TEETH // 2), z)
    append_line(points, (R_SPROCKET_PITCH, CENTER_TOP[1], z), (R_SPROCKET_PITCH, CENTER_BOTTOM[1], z), N_LINKS_FREE)
    append_arc(points, CENTER_BOTTOM, R_SPROCKET_PITCH, 0.0, -math.pi, max(12, N_TEETH // 2), z)
    if distance(points[-1], points[0]) > 1.0e-12:
        points.append(points[0])
    return points


class PathSampler:
    def __init__(self, points):
        self.points = list(points)
        self.lengths = [0.0]
        for a, b in zip(self.points, self.points[1:]):
            self.lengths.append(self.lengths[-1] + distance(a, b))
        self.total_length = self.lengths[-1]

    def sample(self, s):
        if self.total_length <= 0.0:
            return self.points[0], (1.0, 0.0, 0.0)
        s = s % self.total_length
        for i in range(len(self.lengths) - 1):
            if self.lengths[i] <= s <= self.lengths[i + 1]:
                a = self.points[i]
                b = self.points[i + 1]
                seg = max(1.0e-12, self.lengths[i + 1] - self.lengths[i])
                u = (s - self.lengths[i]) / seg
                point = (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2]))
                tangent_len = max(1.0e-12, distance(a, b))
                tangent = ((b[0] - a[0]) / tangent_len, (b[1] - a[1]) / tangent_len, (b[2] - a[2]) / tangent_len)
                return point, tangent
        return self.points[-1], (1.0, 0.0, 0.0)


def smooth_step(time, t0, t1, y0, y1):
    if time <= t0:
        return y0
    if time >= t1:
        return y1
    u = (time - t0) / (t1 - t0)
    h = u * u * (3.0 - 2.0 * u)
    return y0 + (y1 - y0) * h


def drive_omega(time):
    return smooth_step(time, 0.0, 0.5, 0.0, math.pi)


def drive_angle(time):
    if time <= 0.0:
        return 0.0
    if time < 0.5:
        u = time / 0.5
        return math.pi * 0.5 * (u**3 - 0.5 * u**4)
    return math.pi * 0.25 + math.pi * (time - 0.5)


def make_sprocket(system, name, center, tint):
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, R_SPROCKET_INNER, W_SPROCKET, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.SetPos(vec(center[0], center[1], 0.0))
    body.GetVisualShape(0).SetColor(tint)
    for i in range(N_TEETH):
        angle = 2.0 * math.pi * i / N_TEETH
        tooth = chrono.ChVisualShapeCylinder(0.72 * R_ROLLER, 1.22 * W_SPROCKET)
        tooth.SetColor(color(0.70, 0.70, 0.70))
        body.AddVisualShape(tooth, chrono.ChFramed(vec(R_SPROCKET_PITCH * math.cos(angle), R_SPROCKET_PITCH * math.sin(angle), 0.0)))
    hub = chrono.ChVisualShapeCylinder(1.15 * R_ROLLER, 2.1 * W_SPROCKET)
    hub.SetColor(color(0.35, 0.35, 0.36))
    body.AddVisualShape(hub)
    spoke = chrono.ChVisualShapeBox(1.25 * R_SPROCKET_PITCH, 0.22 * R_SPROCKET_PITCH, 1.05 * W_SPROCKET)
    spoke.SetColor(color(0.86, 0.08, 0.06))
    body.AddVisualShape(spoke, chrono.ChFramed(vec(0.20 * R_SPROCKET_PITCH, 0.0, 0.0)))
    system.AddBody(body)
    return body


def make_chain_link(system, index):
    link = chrono.ChBody()
    link.SetName(f"roller chain link {index + 1:02d}")
    link.SetFixed(True)
    link.EnableCollision(False)
    link.SetMass(1.0)
    link.SetInertiaXX(vec(0.001, 0.001, 0.001))
    plate_tint = color(0.58, 0.58, 0.60) if index % 2 == 0 else color(0.42, 0.42, 0.45)
    for z in (-0.5 * (W_LINK + T_PLATE), 0.5 * (W_LINK + T_PLATE)):
        plate = chrono.ChVisualShapeBox(L_LINK, H_PLATE, T_PLATE)
        plate.SetColor(plate_tint)
        link.AddVisualShape(plate, chrono.ChFramed(vec(0.0, 0.0, z)))
        for x in (-0.5 * L_LINK, 0.5 * L_LINK):
            cap = chrono.ChVisualShapeSphere(1.5 * R_ROLLER)
            cap.SetColor(plate_tint)
            link.AddVisualShape(cap, chrono.ChFramed(vec(x, 0.0, z)))
            roller = chrono.ChVisualShapeCylinder(R_ROLLER, W_LINK)
            roller.SetColor(color(0.72, 0.72, 0.78))
            link.AddVisualShape(roller, chrono.ChFramed(vec(x, 0.0, 0.0)))
    system.AddBody(link)
    return link


def make_marker(system, name):
    marker = chrono.ChBodyEasySphere(0.55 * R_ROLLER, 1000.0, True, False)
    marker.SetName(name)
    marker.SetFixed(True)
    marker.EnableCollision(False)
    marker.GetVisualShape(0).SetColor(color(0.02, 0.02, 0.02))
    system.AddBody(marker)
    return marker


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    plate = chrono.ChBodyEasyBox(0.42, 0.42, 0.006, 1000.0, True, False)
    plate.SetName("chain drive reference plate")
    plate.SetFixed(True)
    plate.EnableCollision(False)
    plate.SetPos(vec(0.0, -0.5 * N_LINKS_FREE * L_LINK, -0.035))
    plate.GetVisualShape(0).SetColor(color(0.78, 0.78, 0.74))
    plate.GetVisualShape(0).SetOpacity(0.30)
    system.AddBody(plate)

    sprocket1 = make_sprocket(system, "driven chain sprocket", CENTER_TOP, color(0.76, 0.76, 0.76))
    sprocket2 = make_sprocket(system, "spring-supported chain sprocket", CENTER_BOTTOM, color(0.62, 0.62, 0.64))
    support = chrono.ChBodyEasySphere(1.25 * R_ROLLER, 1000.0, True, False)
    support.SetName("second sprocket support pivot")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(CENTER_BOTTOM[0], CENTER_BOTTOM[1], 0.016))
    support.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(support)

    spring_anchor = chrono.ChBodyEasySphere(1.05 * R_ROLLER, 1000.0, True, False)
    spring_anchor.SetName("support spring anchor")
    spring_anchor.SetFixed(True)
    spring_anchor.SetPos(vec(R_SPROCKET_PITCH + 0.045, CENTER_BOTTOM[1] + 0.060, 0.0))
    spring_anchor.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(spring_anchor)
    spring_end = chrono.ChBodyEasySphere(1.05 * R_ROLLER, 1000.0, True, False)
    spring_end.SetName("support spring moving bracket")
    spring_end.SetFixed(True)
    spring_end.SetPos(vec(R_SPROCKET_PITCH + 0.045, CENTER_BOTTOM[1], 0.0))
    spring_end.GetVisualShape(0).SetColor(color(0.05, 0.05, 0.05))
    system.AddBody(spring_end)

    support_spring = chrono.ChLinkTSDA()
    support_spring.SetName("vertical support spring-damper")
    support_spring.Initialize(spring_end, spring_anchor, True, vec(0.0, 0.0, 0.0), vec(0.0, 0.0, 0.0))
    support_spring.SetRestLength(max(0.001, support_spring.GetLength() - SUPPORT_PRELOAD / SUPPORT_STIFFNESS))
    support_spring.SetSpringCoefficient(SUPPORT_STIFFNESS)
    support_spring.SetDampingCoefficient(SUPPORT_DAMPING)
    spring_shape = chrono.ChVisualShapeSpring(0.010, 80, 10)
    spring_shape.SetColor(color(0.88, 0.18, 0.08))
    support_spring.AddVisualShape(spring_shape)
    system.AddLink(support_spring)

    torsion = chrono.ChLinkRSDA()
    torsion.SetName("second sprocket torsional damper")
    torsion.Initialize(sprocket2, support, chrono.ChFramed(vec(CENTER_BOTTOM[0], CENTER_BOTTOM[1], 0.0)))
    torsion.SetDampingCoefficient(TORSIONAL_DAMPING)
    torsion_shape = chrono.ChVisualShapeRotSpring(0.035, 42)
    torsion_shape.SetColor(color(0.04, 0.04, 0.04))
    torsion.AddVisualShape(torsion_shape)
    system.AddLink(torsion)

    path = PathSampler(make_chain_path())
    links = [make_chain_link(system, i) for i in range(N_LINKS)]
    markers = [make_marker(system, f"chain joint marker {i + 1:02d}") for i in range(N_LINKS)]
    items = {"sprocket1": sprocket1, "sprocket2": sprocket2, "spring": support_spring, "torsion": torsion, "path": path, "links": links, "markers": markers}
    update_kinematics(system, items)
    return system, items


def update_kinematics(system, items):
    time = system.GetChTime()
    angle = drive_angle(time)
    omega = drive_omega(time)
    offset = R_SPROCKET_PITCH * angle
    spacing = items["path"].total_length / N_LINKS
    for sprocket in (items["sprocket1"], items["sprocket2"]):
        sprocket.SetRot(chrono.QuatFromAngleZ(angle))
        sprocket.SetAngVelParent(vec(0.0, 0.0, omega))
    for i, link in enumerate(items["links"]):
        point, tangent = items["path"].sample(offset + i * spacing)
        yaw = math.atan2(tangent[1], tangent[0])
        link.SetPos(vec(point[0], point[1], point[2]))
        link.SetRot(chrono.QuatFromAngleZ(yaw))
        link.SetPosDt(vec(R_SPROCKET_PITCH * omega * tangent[0], R_SPROCKET_PITCH * omega * tangent[1], 0.0))
        link.SetAngVelParent(vec(0.0, 0.0, omega))
        joint_point, _ = items["path"].sample(offset + (i + 0.5) * spacing)
        items["markers"][i].SetPos(vec(joint_point[0], joint_point[1], joint_point[2] + 0.010))


def run_no_vis(duration, step):
    system, items = build_system()
    max_link_speed = 0.0
    max_pitch_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        update_kinematics(system, items)
        spacing = items["path"].total_length / N_LINKS
        max_pitch_error = max(max_pitch_error, abs(spacing - L_LINK))
        max_link_speed = max(max_link_speed, max(link.GetPosDt().Length() for link in items["links"]))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_kinematics(system, items)
    link0 = items["links"][0]
    spacing = items["path"].total_length / N_LINKS
    spring = items["spring"]
    print(
        f"t={system.GetChTime():.4f} angle={drive_angle(system.GetChTime()):+.8f} omega={drive_omega(system.GetChTime()):+.8f} "
        f"link0=({link0.GetPos().x:+.8f},{link0.GetPos().y:+.8f},{link0.GetPos().z:+.8f}) link0_speed={link0.GetPosDt().Length():+.8f} "
        f"path_length={items['path'].total_length:+.8f} spacing={spacing:+.8f} pitch_error={spacing - L_LINK:+.3e} max_pitch_error={max_pitch_error:+.3e} "
        f"spring_length={spring.GetLength():+.8f} spring_extension={spring.GetLength() - spring.GetRestLength():+.8f} spring_force={spring.GetForce():+.8f} "
        f"support_k={SUPPORT_STIFFNESS:+.6f} support_c={SUPPORT_DAMPING:+.6f} torsion_c={TORSIONAL_DAMPING:+.6f} max_link_speed={max_link_speed:+.8f} "
        f"chain_links={len(items['links'])} joint_markers={len(items['markers'])} teeth={N_TEETH} bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono visual chain drive")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.0, -0.42, 0.42), vec(0.0, -0.105, 0.0))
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
    parser.add_argument("--duration", type=float, default=1.0)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

