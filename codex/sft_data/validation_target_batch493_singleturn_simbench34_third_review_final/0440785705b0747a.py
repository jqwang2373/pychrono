import argparse
import pychrono.core as chrono

RADIUS = 0.14
SPACING = 2.05 * RADIUS
DEFAULT_STEP = 7.5e-4
INCOMING_OFFSET = 0.55
INCOMING_VX = -1.55
ROWS = [
    ("e=1.00", 1.00, 0.75),
    ("e=0.95", 0.95, 0.25),
    ("e=0.80", 0.80, -0.25),
    ("e=0.10", 0.10, -0.75),
]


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


def make_contact_material(restitution):
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(float(restitution))
    return material


def make_row(system, label, restitution, z):
    material = make_contact_material(restitution)
    spheres = []
    for index in range(5):
        x = index * SPACING
        vx = 0.0
        sphere_color = color(0.15, 0.38, 0.85)
        if index == 4:
            x += INCOMING_OFFSET
            vx = INCOMING_VX
            sphere_color = color(0.95, 0.72, 0.05)

        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetName(f"sphere_{label}_{index}")
        body.SetPos(vec(x, 0.5, z))
        body.SetPosDt(vec(vx, 0.0, 0.0))
        body.GetVisualShape(0).SetColor(sphere_color)
        system.AddBody(body)
        spheres.append(body)

    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetName(f"support_{label}")
    support.SetFixed(True)
    support.SetPos(vec(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "z": z, "spheres": spheres, "support": support}


def build_model():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, label, restitution, z) for label, restitution, z in ROWS]
    return system, {"rows": rows}


def row_report(row):
    spheres = row["spheres"]
    leading = spheres[0]
    incoming = spheres[-1]
    xs = [sphere.GetPos().x for sphere in spheres]
    vxs = [sphere.GetPosDt().x for sphere in spheres]
    return (
        f"{row['label']} rest={row['restitution']:.2f} "
        f"leading_vx={leading.GetPosDt().x:+.4f} incoming_vx={incoming.GetPosDt().x:+.4f} "
        f"x_range=({min(xs):+.4f},{max(xs):+.4f}) "
        f"vx_range=({min(vxs):+.4f},{max(vxs):+.4f})"
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    args = parser.parse_args()

    system, objects = build_model()
    while system.GetChTime() < args.duration - 1.0e-14:
        system.DoStepDynamics(min(args.step, args.duration - system.GetChTime()))

    reports = " | ".join(row_report(row) for row in objects["rows"])
    print(f"api_graph_check=True no_vis={args.no_vis} rows={len(objects['rows'])} contact_count={contact_count(system)} {reports}")


if __name__ == "__main__":
    main()
