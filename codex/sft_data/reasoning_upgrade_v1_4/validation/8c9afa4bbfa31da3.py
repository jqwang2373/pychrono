import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 1.0e-3
BASE_FRICTION = 0.6
LOW_FRICTION = 0.3
HIGH_FRICTION = 0.8


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def speed(body):
    v = body.GetPosDt()
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class ContactMaterialSwitcher(chrono.AddContactCallback):
    def __init__(self):
        super().__init__()
        self.low_count = 0
        self.high_count = 0

    def Reset(self):
        self.low_count = 0
        self.high_count = 0

    def OnAddContact(self, contactinfo, material):
        mat = chrono.CastToChContactMaterialCompositeNSC(material)
        if contactinfo.vpA.z > 0:
            friction = LOW_FRICTION
            self.low_count += 1
        else:
            friction = HIGH_FRICTION
            self.high_count += 1
        mat.static_friction = friction
        mat.sliding_friction = friction


class CountingReporter(chrono.ReportContactCallback):
    def __init__(self, watched):
        super().__init__()
        self.watched = watched
        self.count = 0
        self.force_norm_sum = 0.0

    def Reset(self):
        self.count = 0
        self.force_norm_sum = 0.0

    def OnReportContact(self, pA, pB, plane_coord, distance, eff_radius, cforce, ctorque, modA, modB, constraint_offset):
        body_a = chrono.CastToChBody(modA)
        body_b = chrono.CastToChBody(modB)
        if body_a == self.watched or body_b == self.watched:
            self.count += 1
            self.force_norm_sum += math.sqrt(cforce.x * cforce.x + cforce.y * cforce.y + cforce.z * cforce.z)
        return True


def make_box(name, pos, tint, material):
    body = chrono.ChBodyEasyBox(0.8, 0.4, 0.2, 1000.0, True, True, material)
    body.SetName(name)
    body.SetMass(10.0)
    body.SetInertiaXX(vec(1, 1, 1))
    body.SetPos(pos)
    body.SetPosDt(vec(5, 0, 0))
    body.GetVisualShape(0).SetColor(tint)
    return body


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -10, 0))
    system.GetSolver().AsIterative().SetMaxIterations(100)
    system.GetSolver().AsIterative().SetTolerance(0)
    system.SetMaxPenetrationRecoverySpeed(1.0e8)

    material = chrono.ChContactMaterialNSC()
    material.SetFriction(BASE_FRICTION)

    floor = chrono.ChBodyEasyBox(8, 0.2, 8, 1000.0, True, True, material)
    floor.SetName("two-zone NSC contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.1, 0))
    floor.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.Add(floor)

    high_box = make_box("box on high-friction z-negative lane", vec(-1, 0.205, -1), color(0.12, 0.15, 0.55), material)
    low_box = make_box("box on low-friction z-positive lane", vec(-1, 0.205, 1), color(0.58, 0.12, 0.12), material)
    system.AddBody(high_box)
    system.AddBody(low_box)

    switcher = ContactMaterialSwitcher()
    system.GetContactContainer().RegisterAddContactCallback(switcher)
    reporter_high = CountingReporter(high_box)
    reporter_low = CountingReporter(low_box)
    return system, {"floor": floor, "high_box": high_box, "low_box": low_box, "switcher": switcher, "reporter_high": reporter_high, "reporter_low": reporter_low}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    last_low_count = 0
    last_high_count = 0
    while system.GetChTime() < duration - 1e-14:
        items["switcher"].Reset()
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        last_low_count = items["switcher"].low_count
        last_high_count = items["switcher"].high_count

    items["reporter_high"].Reset()
    items["reporter_low"].Reset()
    system.GetContactContainer().ReportAllContacts(items["reporter_high"])
    system.GetContactContainer().ReportAllContacts(items["reporter_low"])
    print(
        f"t={system.GetChTime():.4f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"callback_counts=(low_zpos {last_low_count}, high_zneg {last_high_count}) "
        f"speeds=(high {speed(items['high_box']):+.6f}, low {speed(items['low_box']):+.6f}) "
        f"x_positions=(high {items['high_box'].GetPos().x:+.6f}, low {items['low_box'].GetPos().x:+.6f}) "
        f"reported_contacts=(high {items['reporter_high'].count}, low {items['reporter_low'].count}) "
        f"reported_force_norms=(high {items['reporter_high'].force_norm_sum:+.6f}, low {items['reporter_low'].force_norm_sum:+.6f}) "
        f"friction_zones=(z>0 {LOW_FRICTION:.1f}, z<=0 {HIGH_FRICTION:.1f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono NSC contact callback friction zones")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(3.8, 3.0, -5.5), vec(0, 0, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        items["switcher"].Reset()
        vis.BeginScene()
        vis.Render()
        chronoirr.drawGrid(vis, 0.5, 0.5, 14, 14, chrono.ChCoordsysd(vec(0, 0.02, 0), chrono.QuatFromAngleX(chrono.CH_PI_2)))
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
