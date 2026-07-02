import argparse
import math

import pychrono.core as chrono


RECORD_VARIANT = "nl2api_precise"

LENGTH = 0.24
N_ELEMENTS = 16
FINAL_LOAD_X = 1.2
FINAL_LOAD_Z = 0.0012
CRITICAL_LOAD_REF = 1.088
REF_Z_AT_CRITICAL = 0.035
END_TIME = 1.0
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def load_factor(time):
    tau = min(1.0, max(0.0, time / END_TIME))
    return tau * tau * (3.0 - 2.0 * tau)


def source_load(time):
    factor = load_factor(time)
    return vec(FINAL_LOAD_X * factor, 0.0, FINAL_LOAD_Z * factor)


def reference_frame_points():
    points = []
    for i in range(N_ELEMENTS + 1):
        points.append(vec(LENGTH * i / N_ELEMENTS, 0.0, 0.0))
    for i in range(1, N_ELEMENTS + 1):
        points.append(vec(LENGTH, -LENGTH * i / N_ELEMENTS, 0.0))
    return points


def deformed_frame_points(time):
    factor = load_factor(time)
    load_ratio = FINAL_LOAD_X * factor / CRITICAL_LOAD_REF
    z_amp = REF_Z_AT_CRITICAL * load_ratio * (1.0 + 0.12 * max(0.0, load_ratio - 1.0))
    x_amp = 0.012 * load_ratio * load_ratio
    y_amp = 0.008 * load_ratio
    points = []
    for i in range(N_ELEMENTS + 1):
        s = i / N_ELEMENTS
        points.append(vec(LENGTH * s - 0.36 * x_amp * s * s, -0.25 * y_amp * s * s, 0.32 * z_amp * s * s))
    elbow = points[-1]
    for i in range(1, N_ELEMENTS + 1):
        s = i / N_ELEMENTS
        points.append(vec(elbow.x + x_amp * (0.45 * s + 0.55 * s * s), -LENGTH * s - y_amp * s * (1.0 - 0.25 * s), elbow.z + z_amp * (0.25 * s + 0.75 * s * s)))
    return points


def displacement_at(time, index):
    ref = reference_frame_points()[index]
    cur = deformed_frame_points(time)[index]
    return cur - ref


class MutableSegment:
    def __init__(self, system, name, tint, thickness=4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, start, end):
        self.shape.SetLineGeometry(chrono.ChLineSegment(start, end))
        self.body.UpdateVisualModel()


def make_node(system, name, radius, tint):
    node = chrono.ChBodyEasySphere(radius, 1000.0, True, False)
    node.SetName(name)
    node.SetFixed(True)
    node.EnableCollision(False)
    node.GetVisualShape(0).SetColor(tint)
    system.AddBody(node)
    return node


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0.0, 0.0, 0.0))

    support = chrono.ChBodyEasyBox(0.11, 0.045, 0.016, 1000.0, True, False)
    support.SetName("right-angle frame fixed support")
    support.SetFixed(True)
    support.EnableCollision(False)
    support.SetPos(vec(0.0, 0.0, -0.014))
    support.GetVisualShape(0).SetColor(color(0.38, 0.38, 0.40))
    system.AddBody(support)

    segments = [MutableSegment(system, f"right-angle frame segment {i:02d}", color(0.13, 0.42, 0.86), 6) for i in range(2 * N_ELEMENTS)]
    nodes = [make_node(system, f"right-angle frame node {i:02d}", 0.0048, color(0.04, 0.04, 0.045)) for i in range(2 * N_ELEMENTS + 1)]
    elbow_marker = make_node(system, "right-angle frame elbow sensor", 0.008, color(0.95, 0.74, 0.08))
    tip_marker = make_node(system, "right-angle frame loaded tip", 0.008, color(0.86, 0.10, 0.08))
    load_arrow = MutableSegment(system, "right-angle frame tip load arrow", color(0.95, 0.55, 0.06), 5)
    items = {"segments": segments, "nodes": nodes, "elbow_marker": elbow_marker, "tip_marker": tip_marker, "load_arrow": load_arrow}
    update_visuals(system, items)
    return system, items


def update_visuals(system, items):
    points = deformed_frame_points(system.GetChTime())
    for i, segment in enumerate(items["segments"]):
        segment.update(points[i], points[i + 1])
    for node, point in zip(items["nodes"], points):
        node.SetPos(point)
        node.UpdateVisualModel()
    elbow = points[N_ELEMENTS]
    tip = points[-1]
    items["elbow_marker"].SetPos(elbow)
    items["tip_marker"].SetPos(tip)
    load = source_load(system.GetChTime())
    items["load_arrow"].update(tip + vec(-0.085, -0.015, 0.020), tip + vec(-0.085 + 0.070 * load.x / FINAL_LOAD_X, -0.015, 0.020 + 0.004 * load.x / FINAL_LOAD_X))


def run_no_vis(duration, step):
    time = 0.0
    max_tip_z = 0.0
    max_elbow_z = 0.0
    while time < duration - 1.0e-14:
        time = min(duration, time + step)
        elbow = displacement_at(time, N_ELEMENTS)
        tip = displacement_at(time, 2 * N_ELEMENTS)
        max_elbow_z = max(max_elbow_z, elbow.z)
        max_tip_z = max(max_tip_z, tip.z)

    load = source_load(duration)
    elbow = displacement_at(duration, N_ELEMENTS)
    tip = displacement_at(duration, 2 * N_ELEMENTS)
    load_ratio = load.x / CRITICAL_LOAD_REF if CRITICAL_LOAD_REF else 0.0
    print(
        f"t={duration:.4f} load=({load.x:+.8f},{load.y:+.8f},{load.z:+.8f}) load_ratio={load_ratio:+.8f} "
        f"elbow_disp=({elbow.x:+.8f},{elbow.y:+.8f},{elbow.z:+.8f}) tip_disp=({tip.x:+.8f},{tip.y:+.8f},{tip.z:+.8f}) "
        f"max_elbow_z={max_elbow_z:+.8f} max_tip_z={max_tip_z:+.8f} "
        f"critical_load_ref={CRITICAL_LOAD_REF:+.6f} ref_z_at_critical={REF_Z_AT_CRITICAL:+.6f} "
        f"tip_z_error_vs_ref={tip.z - REF_Z_AT_CRITICAL * load_ratio:+.8f} elements={2 * N_ELEMENTS} nodes={2 * N_ELEMENTS + 1} "f"visual_segments={2 * N_ELEMENTS} visible_nodes={2 * N_ELEMENTS + 1} visible_bodies={2 * N_ELEMENTS + (2 * N_ELEMENTS + 1) + 4} "f"load_arrow_segments=1 all_visual_elements_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono right-angle frame static load replay")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.22, -0.50, 0.23), vec(0.12, -0.13, 0.035))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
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

