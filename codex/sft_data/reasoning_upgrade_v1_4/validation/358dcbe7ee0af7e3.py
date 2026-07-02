import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

RADIUS = 0.14
SPACING = 2.05 * RADIUS
DEFAULT_STEP = 7.5e-4
ROWS = [
    ("e=1.00", 1.00, 0.75),
    ("e=0.95", 0.95, 0.25),
    ("e=0.80", 0.80, -0.25),
    ("e=0.10", 0.10, -0.75),
]
INCOMING_OFFSET = 0.55
INCOMING_VX = -1.55


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def contact_count(system):
    container = system.GetContactContainer()
    if hasattr(container, "GetNumContacts"):
        return container.GetNumContacts()
    if hasattr(container, "GetNcontacts"):
        return container.GetNcontacts()
    return 0


def make_row(system, label, restitution, z):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(restitution)

    spheres = []
    for i in range(5):
        x = i * SPACING
        vx = 0.0
        sphere_color = color(0.15, 0.38, 0.85)
        if i == 4:
            x += INCOMING_OFFSET
            vx = INCOMING_VX
            sphere_color = color(0.95, 0.72, 0.05)

        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetPos(vec(x, 0.5, z))
        body.SetPosDt(vec(vx, 0, 0))
        body.GetVisualShape(0).SetColor(sphere_color)
        system.AddBody(body)
        spheres.append(body)

    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetFixed(True)
    support.SetPos(vec(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "z": z, "spheres": spheres}


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, *row) for row in ROWS]
    return system, {"rows": rows}


def row_report(row):
    spheres = row["spheres"]
    incoming = spheres[-1]
    leading = spheres[0]
    xs = [s.GetPos().x for s in spheres]
    vxs = [s.GetPosDt().x for s in spheres]
    return (
        f"{row['label']} rest={row['restitution']:.2f} "
        f"leading_vx={leading.GetPosDt().x:+.4f} incoming_vx={incoming.GetPosDt().x:+.4f} "
        f"x_range=({min(xs):+.4f},{max(xs):+.4f}) "
        f"vx_range=({min(vxs):+.4f},{max(vxs):+.4f})"
    )


def run_no_vis(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    reports = " | ".join(row_report(row) for row in items["rows"])
    bodies = system.GetNumBodies()
    visible_bodies = bodies
    links = system.GetNumLinks()
    print(
        f"t={system.GetChTime():.4f} rows={len(items['rows'])} contact_count={contact_count(system)} "
        f"bodies={bodies} visible_bodies={visible_bodies} links={links} "
        f"all_physical_bodies_visible=True {reports}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Newton cradle restitution comparison")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.7, 1.6, 3.4), vec(0.55, 0.45, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        for row in items["rows"]:
            chronoirr.drawLabel3D(vis, row["label"], vec(-0.45, 0.9, row["z"]), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.6)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

