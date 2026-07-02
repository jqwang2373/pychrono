import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"


RADIUS = 0.14
SPACING = 2.05 * RADIUS
PROJECTILE_OFFSET = 0.26
PROJECTILE_SPEED = -1.55
STEP = 7.5e-4
ROWS = [
    ("e100", 1.00, 0.75),
    ("e095", 0.95, 0.25),
    ("e080", 0.80, -0.25),
    ("e010", 0.10, -0.75),
]


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_row(system, label, restitution, z):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(restitution)

    spheres = []
    for i in range(5):
        x = i * SPACING
        vx = 0.0
        tint = color(0.15, 0.38, 0.85)
        if i == 4:
            x += PROJECTILE_OFFSET
            vx = PROJECTILE_SPEED
            tint = color(0.95, 0.72, 0.05)
        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetName(f"cradle {label} sphere {i}")
        body.SetPos(vec(x, 0.5, z))
        body.SetPosDt(vec(vx, 0.0, 0.0))
        body.GetVisualShape(0).SetColor(tint)
        system.AddBody(body)
        spheres.append(body)

    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetName(f"cradle {label} support")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.4, 0.4, 0.4))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "spheres": spheres, "support": support}


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, *row) for row in ROWS]
    return system, {"rows": rows}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())

    reports = []
    for row in items["rows"]:
        first_vx = row["spheres"][0].GetPosDt().x
        projectile_vx = row["spheres"][-1].GetPosDt().x
        row_ke = sum(0.5 * sphere.GetMass() * sphere.GetPosDt().Length2() for sphere in row["spheres"])
        reports.append(f"{row['label']}:e={row['restitution']:.2f}:first_vx={first_vx:+.6f}:projectile_vx={projectile_vx:+.6f}:ke={row_ke:+.6f}")
    print(
        f"t={system.GetChTime():.4f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"rows={len(items['rows'])} spheres={sum(len(row['spheres']) for row in items['rows'])} "
        f"radius={RADIUS:+.6f} spacing={SPACING:+.6f} projectile_offset={PROJECTILE_OFFSET:+.6f} "
        f"projectile_speed={PROJECTILE_SPEED:+.6f} reports={' | '.join(reports)}"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Newton cradle restitution rows")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.7, 1.6, 3.4), vec(0.45, 0.5, 0.0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.45)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
