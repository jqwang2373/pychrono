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


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


class SMCContactMaterialSwitcher(chrono.AddContactCallback):
    def __init__(self):
        super().__init__()
        self.low_count = 0
        self.high_count = 0

    def Reset(self):
        self.low_count = 0
        self.high_count = 0

    def OnAddContact(self, contactinfo, material):
        mat = chrono.CastToChContactMaterialCompositeSMC(material)
        if contactinfo.vpA.z > 0:
            mat.mu_eff = LOW_FRICTION
            self.low_count += 1
        else:
            mat.mu_eff = HIGH_FRICTION
            self.high_count += 1


class ForceReporter(chrono.ReportContactCallback):
    def __init__(self, box1, box2):
        super().__init__()
        self.box1 = box1
        self.box2 = box2
        self.count1 = 0
        self.count2 = 0
        self.force1 = 0.0
        self.force2 = 0.0

    def Reset(self):
        self.count1 = 0
        self.count2 = 0
        self.force1 = 0.0
        self.force2 = 0.0

    def OnReportContact(self, pA, pB, plane_coord, distance, eff_radius, cforce, ctorque, modA, modB, constraint_offset):
        body_a = chrono.CastToChBody(modA)
        body_b = chrono.CastToChBody(modB)
        force = norm(plane_coord * cforce)
        if body_a == self.box1 or body_b == self.box1:
            self.count1 += 1
            self.force1 += force
        if body_a == self.box2 or body_b == self.box2:
            self.count2 += 1
            self.force2 += force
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
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -10, 0))
    system.GetSolver().AsIterative().SetMaxIterations(100)
    system.GetSolver().AsIterative().SetTolerance(0)

    material = chrono.ChContactMaterialSMC()
    material.SetFriction(BASE_FRICTION)

    floor = chrono.ChBodyEasyBox(8, 0.2, 8, 1000.0, True, True, material)
    floor.SetName("two-zone SMC contact floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.1, 0))
    floor.GetVisualShape(0).SetColor(color(0.42, 0.42, 0.42))
    system.Add(floor)

    high_box = make_box("SMC box on high-friction z-negative lane", vec(-1, 0.205, -1), color(0.10, 0.15, 0.55), material)
    low_box = make_box("SMC box on low-friction z-positive lane", vec(-1, 0.205, 1), color(0.55, 0.15, 0.12), material)
    system.AddBody(high_box)
    system.AddBody(low_box)

    switcher = SMCContactMaterialSwitcher()
    system.GetContactContainer().RegisterAddContactCallback(switcher)
    reporter = ForceReporter(high_box, low_box)
    return system, {"floor": floor, "high_box": high_box, "low_box": low_box, "switcher": switcher, "reporter": reporter}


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

    items["reporter"].Reset()
    system.GetContactContainer().ReportAllContacts(items["reporter"])
    print(
        f"t={system.GetChTime():.4f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"callback_counts=(low_zpos {last_low_count}, high_zneg {last_high_count}) "
        f"box_forces=(high {norm(items['high_box'].GetContactForce()):+.6f}, low {norm(items['low_box'].GetContactForce()):+.6f}) "
        f"box_speeds=(high {norm(items['high_box'].GetPosDt()):+.6f}, low {norm(items['low_box'].GetPosDt()):+.6f}) "
        f"reported_contacts=(high {items['reporter'].count1}, low {items['reporter'].count2}) "
        f"reported_force_sums=(high {items['reporter'].force1:+.6f}, low {items['reporter'].force2:+.6f}) "
        f"mu_eff_zones=(z>0 {LOW_FRICTION:.1f}, z<=0 {HIGH_FRICTION:.1f})"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono SMC contact callback friction zones")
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
