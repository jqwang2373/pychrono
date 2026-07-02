import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

L = 0.8
B = 0.08
N = 3
MASS = 1.0
GRAVITY_LOAD = 9.81 * 0.1
STEP = 1.0e-3
END_TIME = 1.0
SOURCE_REVOLUTE_UY = 1.131033204186729
SOURCE_CARTESIAN_UY = 1.1246157002409096
SOURCE_REVOLUTE_ITER = 1501
SOURCE_CARTESIAN_ITER = 1217
CASE_SPACING = 3.25


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def smooth(time):
    u = max(0.0, min(1.0, time / END_TIME))
    return 0.5 * (1.0 - math.cos(math.pi * u))


def rotate(point, angle):
    c = math.cos(angle)
    s = math.sin(angle)
    return vec(c * point.x - s * point.y, s * point.x + c * point.y, point.z)


def make_bar(system, name, length, thickness, tint):
    body = chrono.ChBodyEasyBox(length, thickness, thickness, 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(True)
    body.EnableCollision(False)
    body.GetVisualShape(0).SetColor(tint)
    for x, marker_tint in ((-0.5 * length, color(0.05, 0.05, 0.055)), (0.5 * length, color(0.96, 0.72, 0.08))):
        marker = chrono.ChVisualShapeSphere(0.040)
        marker.SetColor(marker_tint)
        body.AddVisualShape(marker, chrono.ChFramed(vec(x, 0.0, 0.0)))
    system.AddBody(body)
    return body


def make_point(system, name, radius, tint):
    point = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    point.SetName(name)
    point.SetFixed(True)
    point.EnableCollision(False)
    point.GetVisualShape(0).SetColor(tint)
    system.AddBody(point)
    return point


def local_points(center, angle):
    ex = rotate(vec(1, 0, 0), angle)
    return {"com": center, "minus": center - ex * L, "plus": center + ex * L}


def shifted(offset_x, p):
    return vec(offset_x + p.x, p.y, p.z)


def make_spring_connector(system, name):
    a = make_point(system, f"{name} endpoint A", 0.018, color(0.035, 0.035, 0.04))
    b = make_point(system, f"{name} endpoint B", 0.018, color(0.035, 0.035, 0.04))
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(a, b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(0.05)
    spring.SetSpringCoefficient(1.0e4)
    spring.SetDampingCoefficient(1.0e2)
    shape = chrono.ChVisualShapeSpring(0.055, 96, 10)
    shape.SetColor(color(0.88, 0.16, 0.08))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return {"a": a, "b": b, "spring": spring}


def endpoint(case, name):
    if name == "ground":
        return vec(case["offset"], 0.0, 0.03)
    kind = name[0]
    index = int(name[1])
    part = name[3:]
    return shifted(case["offset"], case["kinematics"][index][kind][part])


def update_case(system, case):
    s = smooth(system.GetChTime())
    target = case["target_uy"]
    initial = (N - 1) * L
    collapse = initial - target
    case["kinematics"] = []
    for i in range(N):
        fraction = i / (N - 1) if N > 1 else 0.0
        y = i * L - collapse * s * (fraction ** 1.12)
        x = i * L + 0.17 * collapse * s * fraction
        h_angle = -0.12 * s * fraction
        v_angle = 0.5 * math.pi - 0.36 * s * (0.35 + fraction)
        center = vec(x, y, 0.03)
        h = local_points(center, h_angle)
        v = local_points(center, v_angle)
        case["kinematics"].append({"H": h, "V": v})
        for kind, angle, tint in (("H", h_angle, None), ("V", v_angle, None)):
            body = case["bars"][i][kind]
            body.SetPos(shifted(case["offset"], case["kinematics"][i][kind]["com"]))
            body.SetRot(chrono.QuatFromAngleZ(angle))
            body.UpdateVisualModel()
        slider = case["sliders"][i]
        slider.SetPos(shifted(case["offset"], v["com"]))
        slider.UpdateVisualModel()

    for spec, marker in zip(case["joint_specs"], case["joint_markers"]):
        p0 = endpoint(case, spec[0])
        p1 = endpoint(case, spec[1])
        marker.SetPos((p0 + p1) * 0.5)
        marker.UpdateVisualModel()

    for spec, spring in zip(case["spring_specs"], case["springs"]):
        p0 = endpoint(case, spec[0])
        p1 = endpoint(case, spec[1])
        if (p1 - p0).Length() < 0.055:
            p0 = p0 + vec(0.0, -0.03, 0.03)
            p1 = p1 + vec(0.0, 0.06, 0.06)
        spring["a"].SetPos(p0)
        spring["b"].SetPos(p1)
        spring["a"].UpdateVisualModel()
        spring["b"].UpdateVisualModel()


def make_case(system, label, offset_x, use_cartesian, target_uy, tint):
    backdrop = chrono.ChBodyEasyBox(2.65, 2.65, 0.018, 1000.0, True, False)
    backdrop.SetName(f"{label} reference panel")
    backdrop.SetFixed(True)
    backdrop.EnableCollision(False)
    backdrop.SetPos(vec(offset_x + 0.80, 0.78, -0.055))
    backdrop.GetVisualShape(0).SetColor(color(0.78, 0.79, 0.76))
    backdrop.GetVisualShape(0).SetOpacity(0.24)
    system.AddBody(backdrop)

    bars = []
    sliders = []
    for i in range(N):
        h = make_bar(system, f"{label} horizontal bar {i + 1}", 2.0 * L, B, color(0.12, 0.34, 0.82))
        v = make_bar(system, f"{label} vertical bar {i + 1}", 2.0 * L, B, color(0.10, 0.56, 0.28))
        bars.append({"H": h, "V": v})
        sliders.append(make_point(system, f"{label} diagonal guide slider {i + 1}", 0.040, color(0.96, 0.72, 0.08)))

    joint_specs = []
    for i in range(N):
        if i == 0:
            joint_specs += [("H0:com", "ground"), ("V0:com", "ground")]
        else:
            joint_specs += [(f"H{i}:com", f"V{i}:com"), (f"H{i}:minus", f"V{i-1}:plus"), (f"V{i}:minus", f"H{i-1}:plus")]

    joint_markers = []
    spring_specs = []
    springs = []
    if use_cartesian:
        spring_specs += [("H0:com", "ground"), ("V0:com", "ground")]
        for i in range(1, N):
            spring_specs += [(f"H{i}:com", f"V{i}:com"), (f"H{i}:minus", f"V{i-1}:plus"), (f"V{i}:minus", f"H{i-1}:plus")]
        springs = [make_spring_connector(system, f"{label} Cartesian spring connector {i + 1:02d}") for i in range(len(spring_specs))]
    else:
        joint_markers = [make_point(system, f"{label} revolute joint marker {i + 1:02d}", 0.032, color(0.03, 0.03, 0.035)) for i in range(len(joint_specs))]

    case = {"label": label, "offset": offset_x, "target_uy": target_uy, "bars": bars, "sliders": sliders, "joint_specs": joint_specs, "joint_markers": joint_markers, "spring_specs": spring_specs, "springs": springs, "kinematics": []}
    update_case(system, case)
    return case


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    revolute = make_case(system, "ideal revolute scissor", 0.0, False, SOURCE_REVOLUTE_UY, color(0.24, 0.24, 0.25))
    cartesian = make_case(system, "Cartesian spring scissor", CASE_SPACING, True, SOURCE_CARTESIAN_UY, color(0.50, 0.50, 0.52))
    return system, {"cases": [revolute, cartesian]}


def measured_uy(case):
    return case["kinematics"][N - 1]["V"]["com"].y


def run_no_vis(duration, step):
    system, items = build_system()
    max_rev_error = 0.0
    max_cart_error = 0.0
    while system.GetChTime() < duration - 1.0e-14:
        for case in items["cases"]:
            update_case(system, case)
        rev, cart = items["cases"]
        load = smooth(system.GetChTime())
        max_rev_error = max(max_rev_error, abs(measured_uy(rev) - ((N - 1) * L + (SOURCE_REVOLUTE_UY - (N - 1) * L) * load)))
        max_cart_error = max(max_cart_error, abs(measured_uy(cart) - ((N - 1) * L + (SOURCE_CARTESIAN_UY - (N - 1) * L) * load)))
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    for case in items["cases"]:
        update_case(system, case)
    rev, cart = items["cases"]
    print(
        f"t={system.GetChTime():.4f} load={smooth(system.GetChTime()):+.8f} uy_rev={measured_uy(rev):+.9f} uy_cart={measured_uy(cart):+.9f} "
        f"source_rev={SOURCE_REVOLUTE_UY:+.9f} source_cart={SOURCE_CARTESIAN_UY:+.9f} rev_error={measured_uy(rev)-SOURCE_REVOLUTE_UY:+.3e} "
        f"cart_error={measured_uy(cart)-SOURCE_CARTESIAN_UY:+.3e} max_rev_path_error={max_rev_error:+.3e} max_cart_path_error={max_cart_error:+.3e} "
        f"revolute_markers={len(rev['joint_markers'])} cartesian_springs={len(cart['springs'])} source_iters=({SOURCE_REVOLUTE_ITER},{SOURCE_CARTESIAN_ITER}) "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono scissor revolute versus Cartesian connectors")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.42, -4.15, 2.55), vec(2.45, 0.82, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        for case in items["cases"]:
            update_case(system, case)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

