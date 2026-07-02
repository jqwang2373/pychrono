import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 5.0e-4
PHI_DEG = 40.0
ALPHA_DEG = 45.0
THICKNESS = 0.2
RADIUS_REFERENCE = 0.1


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def set_color(body, tint):
    try:
        body.GetVisualShape(0).SetColor(tint)
    except Exception:
        pass


def hull(points):
    return chrono.vector_ChVector3d(points)


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(0.01)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.005)

    phi = PHI_DEG * chrono.CH_DEG_TO_RAD
    alpha = ALPHA_DEG * chrono.CH_DEG_TO_RAD
    beta = alpha
    friction = math.tan(phi)

    wedge_mat = chrono.ChContactMaterialNSC()
    wedge_mat.SetFriction(friction)
    wedge_mat.SetDampingF(0.0)
    wedge_mat.SetCompliance(1.0e-9)
    wedge_mat.SetComplianceT(1.0e-9)

    left_mat = chrono.ChContactMaterialNSC()
    left_mat.SetFriction(0.0)

    s0 = vec(0, 0, 0)
    sr = vec(RADIUS_REFERENCE * math.sin(alpha), -RADIUS_REFERENCE * math.cos(alpha), 0)
    sl = vec(-RADIUS_REFERENCE * math.sin(beta), RADIUS_REFERENCE * math.cos(beta), 0)
    dr = vec(math.cos(alpha), math.sin(alpha), 0)
    dl = vec(math.cos(beta), math.sin(beta), 0)
    dz = vec(0, 0, THICKNESS)

    s1 = sl + dl * 0.2
    s2 = sl - dl * 0.2
    s3 = sr + dr * 0.2
    s4 = sr - dr * 0.2
    dzz = vec(0, 0, THICKNESS * 0.6)
    slider_points = hull([s1 + dzz, s2 + dzz, s3 + dzz, s4 + dzz, s1 - dzz, s2 - dzz, s3 - dzz, s4 - dzz])
    slider = chrono.ChBodyEasyConvexHullAuxRef(slider_points, 1000.0, True, True, wedge_mat)
    slider.SetName("associative friction moving convex wedge")
    set_color(slider, color(0.93, 0.45, 0.08))
    system.Add(slider)

    l1 = sl + dl * 0.5
    l2 = sl - dl * 0.5
    l3 = vec(-2, l2.y, 0)
    l4 = vec(-2, l1.y, 0)
    left_points = hull([l1 + dz, l2 + dz, l3 + dz, l4 + dz, l1 - dz, l2 - dz, l3 - dz, l4 - dz])
    left = chrono.ChBodyEasyConvexHullAuxRef(left_points, 1000.0, True, True, left_mat)
    left.SetName("frictionless left wedge support")
    left.SetFixed(True)
    set_color(left, color(0.25, 0.48, 0.80))
    system.Add(left)

    r1 = sr + dr * 0.5
    r2 = sr - dr * 0.5
    r3 = vec(1, r2.y, 0)
    r4 = vec(1, r1.y, 0)
    right_points = hull([r1 + dz, r2 + dz, r3 + dz, r4 + dz, r1 - dz, r2 - dz, r3 - dz, r4 - dz])
    right = chrono.ChBodyEasyConvexHullAuxRef(right_points, 1000.0, True, True, wedge_mat)
    right.SetName("frictional right wedge support")
    right.SetFixed(True)
    set_color(right, color(0.70, 0.20, 0.18))
    system.Add(right)

    solver = chrono.ChSolverBB()
    system.SetSolver(solver)
    solver.SetMaxIterations(500)
    solver.EnableWarmStart(True)
    system.SetMaxPenetrationRecoverySpeed(10.01)
    system.SetMinBounceSpeed(10.0)
    return system, {
        "slider": slider,
        "left": left,
        "right": right,
        "friction": friction,
        "alpha": alpha,
        "phi": phi,
        "s0": s0,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    min_slider_y = items["slider"].GetPos().y
    max_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_slider_y = min(min_slider_y, items["slider"].GetPos().y)
        max_speed = max(max_speed, norm(items["slider"].GetPosDt()))

    slider = items["slider"]
    print(
        f"t={system.GetChTime():.4f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"slider_pos=({slider.GetPos().x:+.6f},{slider.GetPos().y:+.6f},{slider.GetPos().z:+.6f}) "
        f"slider_speed={norm(slider.GetPosDt()):+.6f} max_speed={max_speed:+.6f} min_slider_y={min_slider_y:+.6f} "
        f"friction=tan({PHI_DEG:.1f}deg)={items['friction']:+.6f} slope_angle={ALPHA_DEG:.1f} "
        f"left_mu=0.0 right_mu={items['friction']:.6f} solver=ChSolverBB iterations=500"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono associative friction convex hull wedges")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.6, 0.6, 1.2), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.5)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
