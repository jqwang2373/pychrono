import argparse

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"

LENGTH = 1.0
MASS = 50.0
ANCHOR_RADIUS = 0.045
MASS_RADIUS = 0.07
GUIDE_BEADS = 3
STEP = 0.001
GRAVITY = chrono.ChVector3d(0.0, -9.81, 0.0)


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def make_sphere(name, radius, density, position, tint, fixed=False):
    body = chrono.ChBodyEasySphere(radius, density, True, False)
    body.SetName(name)
    body.SetFixed(fixed)
    body.SetPos(position)
    body.GetVisualShape(0).SetColor(tint)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(GRAVITY)

    anchor = make_sphere(
        "fixed distance anchor",
        ANCHOR_RADIUS,
        1000.0,
        chrono.ChVector3d(0.0, 0.0, 0.0),
        color(0.08, 0.08, 0.08),
        fixed=True,
    )
    system.AddBody(anchor)

    mass = make_sphere(
        "constrained 50 kg mass",
        MASS_RADIUS,
        1000.0,
        chrono.ChVector3d(LENGTH, 0.0, 0.0),
        color(0.95, 0.20, 0.12),
    )
    mass.SetMass(MASS)
    mass.SetInertiaXX(chrono.ChVector3d(0.02, 0.02, 0.02))
    system.AddBody(mass)

    distance = chrono.ChLinkDistance()
    distance.Initialize(
        mass,
        anchor,
        True,
        chrono.ChVector3d(0.0, 0.0, 0.0),
        chrono.ChVector3d(0.0, 0.0, 0.0),
        False,
        LENGTH,
    )
    system.AddLink(distance)

    guide_beads = []
    for index in range(GUIDE_BEADS):
        bead = make_sphere(
            f"distance guide bead {index + 1}",
            0.018,
            1000.0,
            chrono.ChVector3d(0.0, 0.0, 0.0),
            color(0.10, 0.10, 0.10),
            fixed=True,
        )
        system.AddBody(bead)
        guide_beads.append(bead)

    items = {"anchor": anchor, "mass": mass, "distance": distance, "guide_beads": guide_beads}
    update_distance_guides(items)
    return system, items


def update_distance_guides(items):
    anchor_pos = items["anchor"].GetPos()
    mass_pos = items["mass"].GetPos()
    for index, bead in enumerate(items["guide_beads"], 1):
        alpha = index / (len(items["guide_beads"]) + 1)
        bead.SetPos(
            chrono.ChVector3d(
                anchor_pos.x + alpha * (mass_pos.x - anchor_pos.x),
                anchor_pos.y + alpha * (mass_pos.y - anchor_pos.y),
                anchor_pos.z + alpha * (mass_pos.z - anchor_pos.z),
            )
        )


def current_radius(items):
    return (items["mass"].GetPos() - items["anchor"].GetPos()).Length()


def simulate(duration, step):
    system, items = build_system()
    initial = items["distance"].GetCurrentDistance()
    stats = {"min_distance": initial, "max_distance": initial}
    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        update_distance_guides(items)
        current = items["distance"].GetCurrentDistance()
        stats["min_distance"] = min(stats["min_distance"], current)
        stats["max_distance"] = max(stats["max_distance"], current)
    return system, items, stats


def print_state(system, items, stats):
    mass = items["mass"]
    pos = mass.GetPos()
    vel = mass.GetPosDt()
    distance = items["distance"].GetCurrentDistance()
    radius = current_radius(items)
    print(
        f"t={system.GetChTime():.4f} pos=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) "
        f"distance={distance:+.8f} length_error={distance - LENGTH:+.3e} "
        f"radius={radius:+.8f} radius_error={radius - LENGTH:+.3e} "
        f"distance_range=({stats['min_distance']:+.8f},{stats['max_distance']:+.8f}) "
        f"target_length={LENGTH:.3f} mass={MASS:.1f} anchor_fixed=True "
        f"guide_beads={len(items['guide_beads'])} bodies={system.GetNumBodies()} "
        f"visible_bodies={2 + len(items['guide_beads'])} links={system.GetNumLinks()} "
        f"constraint=ChLinkDistance spring=False all_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono distance-constrained mass")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.45, 0.35, 2.45), chrono.ChVector3d(0.45, -0.25, 0.0))
    vis.AddTypicalLights()

    initial = items["distance"].GetCurrentDistance()
    stats = {"min_distance": initial, "max_distance": initial}
    while vis.Run() and system.GetChTime() < duration:
        update_distance_guides(items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        current = items["distance"].GetCurrentDistance()
        stats["min_distance"] = min(stats["min_distance"], current)
        stats["max_distance"] = max(stats["max_distance"], current)
    update_distance_guides(items)
    print_state(system, items, stats)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
