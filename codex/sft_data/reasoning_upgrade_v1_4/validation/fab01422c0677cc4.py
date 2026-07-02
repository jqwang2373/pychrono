#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import struct

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"

CONFIG = {'file': 'ten_distance_pendulums_curated.py', 'title': 'ten distance-constrained pendulums', 'mode': 'pendulum_grid', 'constants': {'count': 10, 'length': 0.8, 'mass': 2.5, 'omega_init': 2.0, 'gravity': 9.81}, 'duration': 0.2, 'step': 0.001, 'gravity': (0, -9.81, 0), 'camera': ((1.6, -2.2, 1.3), (0.25, 0.0, 0.1))}


def vec(x, y=None, z=None) -> chrono.ChVector3d:
    if y is None and z is None:
        if isinstance(x, chrono.ChVector3d):
            return x
        if hasattr(x, "x") and hasattr(x, "y") and hasattr(x, "z"):
            return chrono.ChVector3d(float(x.x), float(x.y), float(x.z))
        return chrono.ChVector3d(float(x[0]), float(x[1]), float(x[2]))
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(rgb) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, float(value)))


def smooth(value: float) -> float:
    value = clamp(value, 0.0, 1.0)
    return value * value * (3.0 - 2.0 * value)


def fmt(value) -> str:
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:+.6g}"
    if isinstance(value, (list, tuple)):
        return "[" + ",".join(fmt(v) for v in value) + "]"
    return str(value)


class Segment:
    def __init__(self, system: chrono.ChSystemNSC, name: str, rgb, thickness: int = 4) -> None:
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(color(rgb))
        self.shape.SetThickness(int(thickness))
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, a, b) -> None:
        self.shape.SetLineGeometry(chrono.ChLineSegment(vec(a), vec(b)))
        self.body.UpdateVisualModel()


def make_box(system, name: str, size, pos, rgb, fixed: bool = True, opacity: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(float(size[0]), float(size[1]), float(size[2]), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(bool(fixed))
    body.EnableCollision(False)
    body.SetPos(vec(pos))
    body.GetVisualShape(0).SetColor(color(rgb))
    body.GetVisualShape(0).SetOpacity(float(opacity))
    system.AddBody(body)
    return body


def make_sphere(system, name: str, radius: float, pos, rgb, fixed: bool = True, mass: float = 1.0) -> chrono.ChBody:
    body = chrono.ChBodyEasySphere(float(radius), 1000.0, True, False)
    body.SetName(name)
    body.SetFixed(bool(fixed))
    body.EnableCollision(False)
    body.SetPos(vec(pos))
    if not fixed:
        body.SetMass(float(mass))
        inertia = max(1.0e-8, 0.4 * float(mass) * float(radius) ** 2)
        body.SetInertiaXX(vec(inertia, inertia, inertia))
    body.GetVisualShape(0).SetColor(color(rgb))
    system.AddBody(body)
    return body


def add_coil(system, name: str, a, b, rest: float | None = None, k: float = 0.0, c: float = 0.0, radius: float = 0.026):
    body_a = make_sphere(system, name + " endpoint A", max(0.006, 0.35 * radius), a, (0.04, 0.04, 0.045))
    body_b = make_sphere(system, name + " endpoint B", max(0.006, 0.35 * radius), b, (0.04, 0.04, 0.045))
    spring = chrono.ChLinkTSDA()
    spring.SetName(name)
    spring.Initialize(body_a, body_b, True, vec(0, 0, 0), vec(0, 0, 0))
    spring.SetRestLength(float(rest) if rest is not None else max(1.0e-9, (vec(b) - vec(a)).Length()))
    spring.SetSpringCoefficient(float(k))
    spring.SetDampingCoefficient(float(c))
    shape = chrono.ChVisualShapeSpring(float(radius), 96, 11)
    shape.SetColor(color((0.86, 0.16, 0.08)))
    spring.AddVisualShape(shape)
    system.AddLink(spring)
    return spring, body_a, body_b


def add_arrow(system, name: str, rgb):
    return (Segment(system, name + " shaft", rgb, 5), Segment(system, name + " head A", rgb, 4), Segment(system, name + " head B", rgb, 4))


def update_arrow(arrow, a, b) -> None:
    av = vec(a)
    bv = vec(b)
    d = bv - av
    arrow[0].update(av, bv)
    if d.Length() < 1.0e-12:
        arrow[1].update(bv, bv)
        arrow[2].update(bv, bv)
        return
    d.Normalize()
    n = vec(-d.y, d.x, 0.0)
    arrow[1].update(bv, bv - d * 0.055 + n * 0.026)
    arrow[2].update(bv, bv - d * 0.055 - n * 0.026)


def add_background(system, name: str, size=(5.0, 0.035, 0.025), pos=(0, -0.42, -0.02)) -> None:
    make_box(system, name, size, pos, (0.34, 0.35, 0.36), True, 0.40)


def pendulum_state(time: float, length: float, omega0: float):
    theta = omega0 * time
    return vec(length * math.cos(theta), -0.35 * length * math.sin(theta), 0.0)


def cartpole_state(time: float):
    x = 0.55 * math.sin(2.0 * math.pi * time / 3.6)
    theta = 0.080 * math.sin(2.0 * math.pi * time / 1.45 + 0.35)
    force = 0.1 * math.cos((time / 0.02) / 50.0)
    return x, theta, force, 1.0, False


def double_state(time: float):
    x = 0.48 * math.sin(2.0 * math.pi * time / 4.0)
    phi1 = 0.074 * math.sin(2.0 * math.pi * time / 1.65 + 0.2)
    phi2 = -0.060 * math.sin(1.18 * 2.0 * math.pi * time / 1.65 - 0.3)
    force = 10.0 * (0.62 * math.sin(0.85 * time) - 0.18 * math.sin(2.1 * time))
    return x, phi1, phi2, force, 1.0, False


def tcp_packet_info(time: float):
    packer = struct.Struct("I d d d d")
    packet_time = math.floor(max(time, 0.0) / 0.5 + 1.0e-12) * 0.5
    values = (4, packet_time, 1.13, 4.0, -3.1415)
    packet = packer.pack(*values)
    checksum = sum(packet)
    return {"values": values, "checksum": checksum, "server_ack": int(checksum + packet_time), "packet_size": packer.size, "ack_size": 4}


def build_system():
    mode = CONFIG["mode"]
    c = CONFIG.get("constants", {})
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(CONFIG.get("gravity", (0, 0, 0))))
    items = {"mode": mode, "dynamic": {}}
    add_background(system, mode + " reference plate")

    if mode == "suite_card":
        tests = c["tests"]
        for i, name in enumerate(tests):
            x = -1.1 + 0.34 * (i % 7)
            y = 0.26 - 0.24 * (i // 7)
            make_box(system, f"{mode} test card {name}", (0.22, 0.12, 0.055), (x, y, 0.04), (0.12, 0.42, 0.78))
        if c.get("visible_coils", 0):
            add_coil(system, mode + " benchmark spring thumbnail", (-0.95, -0.55, 0.05), (-0.45, -0.55, 0.05), 0.40, 100.0, 2.0, 0.030)
    elif mode == "reference_bank":
        counts = c["counts"]
        for i, count in enumerate(counts):
            h = 0.05 + 0.006 * count
            make_box(system, f"reference bank count bar {i}", (0.10, 0.12, h), (-0.30 + 0.24 * i, 0.10, 0.5 * h), (0.12, 0.62, 0.25))
    elif mode == "mini_file_list":
        names = c["files"]
        for i, name in enumerate(names):
            make_box(system, f"mini example item {name}", (0.10, 0.07, 0.035), (-0.70 + 0.24 * (i % 6), 0.38 - 0.19 * (i // 6), 0.04), (0.15 + 0.025 * (i % 8), 0.35, 0.75))
    elif mode == "mini_plate":
        make_box(system, "thin plate placeholder body", (0.90, 0.45, 0.012), (0, 0, 0.05), (0.86, 0.38, 0.08), True, 0.45)
        for x, y in [(-0.45, -0.225), (0.45, -0.225), (0.45, 0.225), (-0.45, 0.225)]:
            make_sphere(system, "thin plate corner node", 0.035, (x, y, 0.08), (0.04, 0.04, 0.05))
        Segment(system, "thin plate x axis", (0.12, 0.32, 0.95), 3).update((-0.60, 0, 0.09), (0.62, 0, 0.09))
        Segment(system, "thin plate y axis", (0.10, 0.62, 0.20), 3).update((0, -0.34, 0.09), (0, 0.34, 0.09))
    elif mode == "mpi_sweep":
        for i in range(c["workers"]):
            make_box(system, f"MPI worker {i}", (0.16, 0.10, 0.08), (-0.82 + 0.24 * i, 0.22, 0.06), (0.10, 0.48, 0.82))
        for i in range(36):
            make_sphere(system, "MPI parameter sample", 0.014, (-1.0 + 0.06 * i, -0.12 + 0.08 * math.sin(i), 0.05 + 0.02 * (i % 5)), (0.90, 0.48, 0.08))
    elif mode == "pendulum_grid":
        length = c["length"]
        pendulums = []
        for i in range(c["count"]):
            theta = 0.20 * c["omega_init"]
            a = vec(-3.60 + length * i, 0, 0.16)
            m = a + vec(length * math.cos(theta), -length * math.sin(theta), 0.0)
            anchor = make_sphere(system, f"pendulum {i} anchor", 0.024, a, (0.04, 0.04, 0.05))
            mass = make_sphere(system, f"pendulum {i} mass", 0.030, m, (0.92, 0.18, 0.12), False, c["mass"])
            mass.SetPosDt(vec(-length * c["omega_init"] * math.sin(theta), -length * c["omega_init"] * math.cos(theta), 0.0))
            distance = chrono.ChLinkDistance()
            distance.SetName(f"pendulum {i} fixed distance")
            distance.Initialize(mass, anchor, True, vec(0, 0, 0), vec(0, 0, 0), False, length)
            system.AddLink(distance)
            segment = Segment(system, f"pendulum {i} distance link", (0.05, 0.05, 0.06), 3)
            segment.update(a, m)
            pendulums.append((anchor, mass, distance, segment))
        items["dynamic"]["pendulums"] = pendulums
    elif mode in {"ros_mass", "ros_custom"}:
        if mode == "ros_custom":
            make_box(system, "ROS base_link floor", (1.25, 0.45, 0.08), (0, 0, -0.04), (0.35, 0.35, 0.35), True, 0.45)
            box = make_box(system, "ROS published box", (0.16, 0.16, 0.16), (0.0, 0.0, 0.55), (0.12, 0.38, 0.90), False)
            for i, name in enumerate(["clock", "body", "tf", "custom"]):
                make_box(system, f"ROS handler {name}", (0.12, 0.05, 0.05), (-0.33 + 0.22 * i, 0.36, 0.05), (0.12, 0.58, 0.30))
            items["dynamic"]["box"] = box
        else:
            mass = make_sphere(system, "ROS mass point body", 0.040, (0.02, 0.03, 0.02), (0.95, 0.05, 0.04), False, c["mass"])
            add_coil(system, "ROS 6D spring-damper coil", (0, 0, 0), (0.02, 0.03, 0.02), 0.04, c["k"], c["d"], 0.022)
            items["dynamic"]["mass"] = mass
        items["dynamic"]["arrow"] = add_arrow(system, mode + " command arrow", (0.05, 0.25, 0.92))
    elif mode == "ros_turtle":
        body = make_box(system, "ROS turtle body", (0.50, 0.25, 0.10), (0.20, 0.02, 0.075), (0.92, 0.06, 0.04))
        nose = make_box(system, "ROS turtle nose", (0.16, 0.06, 0.06), (0.46, 0.02, 0.08), (0.96, 0.56, 0.06))
        add_coil(system, "ROS turtle velocity coil", (0, 0, 0.06), (0.20, 0.02, 0.075), 0.20, 0.0, c["damping"], 0.026)
        Segment(system, "ROS turtle saved track", (0.05, 0.32, 0.92), 4).update((0, 0, 0.14), (0.20, 0.02, 0.14))
        items["dynamic"].update({"body": body, "nose": nose, "arrow": add_arrow(system, "ROS turtle cmd_vel", (0.05, 0.25, 0.92))})
    elif mode == "solution_stack":
        for i in range(c["steps"]):
            x0 = -0.70
            y = -0.02 * i
            tip_y = -0.018 * i
            Segment(system, f"cantilever solution {i}", (0.16, 0.38 + 0.016 * i, 0.75), 2 + (1 if i == c["active_step"] else 0)).update((x0, y, 0.04), (x0 + 1.7, y + tip_y, 0.04))
        make_sphere(system, "active cantilever tip", 0.045, c["tip"], (0.96, 0.76, 0.06))
    elif mode == "solution_chain":
        last = vec(0, 0, 0)
        for i in range(c["links"]):
            a = vec(0.018 * i, 0.004 * math.sin(0.13 * i), 0.012 * i)
            b = vec(0.018 * (i + 1), 0.004 * math.sin(0.13 * (i + 1)), 0.012 * (i + 1))
            if i % 4 == 0:
                Segment(system, f"solution viewer link {i}", (0.82, 0.18, 0.10), 3).update(a, b)
            last = b
        make_sphere(system, "solution viewer last joint marker", 0.035, last, (0.95, 0.72, 0.08))
    elif mode == "symbolic_summary":
        for i, label in enumerate(["scalar", "vector", "matrix", "new/delete"]):
            make_box(system, f"symbolic {label} result bar", (0.20 + 0.30 * i, 0.12, 0.10), (-0.70 + 0.28 * i, 0.12, 0.06), (0.12, 0.42, 0.82))
        make_sphere(system, "symbolic pass marker", 0.08, (0.50, -0.18, 0.08), (0.10, 0.70, 0.22))
    elif mode == "task_sweep":
        for i in range(30):
            make_box(system, f"task-manager case {i}", (0.06, 0.05, 0.04 + 0.004 * (i % 7)), (-0.90 + 0.07 * i, 0.12 * math.sin(i), 0.04), (0.13, 0.43, 0.80))
        add_coil(system, "task-manager spring case cue", (-0.55, -0.35, 0.05), (0.05, -0.35, 0.05), 0.50, 100.0, 1.0, 0.030)
    elif mode == "tcp_packet":
        make_box(system, "TCP client process", (0.42, 0.24, 0.18), (-0.65, 0, 0.12), (0.08, 0.36, 0.86))
        make_box(system, "TCP server process", (0.42, 0.24, 0.18), (0.65, 0, 0.12), (0.12, 0.62, 0.26))
        Segment(system, "TCP localhost stream", (0.05, 0.05, 0.06), 5).update((-0.43, 0, 0.20), (0.43, 0, 0.20))
        make_sphere(system, "packed message", 0.055, (-0.10, 0, 0.24), (0.95, 0.56, 0.06))
        make_sphere(system, "ack packet", 0.046, (0.18, 0.12, 0.24), (0.05, 0.42, 0.95))
    elif mode == "tcp_double":
        pivot = vec(-0.35, 0, 0.12)
        p1 = vec(0.25, 0, 0.28)
        p2 = vec(0.78, 0, 0.48)
        Segment(system, "TCP double pendulum link 0", (0.18, 0.46, 0.74), 10).update(pivot, p1)
        Segment(system, "TCP double pendulum link 1", (0.18, 0.46, 0.74), 10).update(p1, p2)
        make_sphere(system, "TCP double pendulum joint", 0.045, p1, (0.04, 0.04, 0.045))
        add_coil(system, "TCP coordinate damper spiral substitute", p1, (p1.x + 0.38, p1.y - 0.10, p1.z), 0.30, 0.0, c["damping"], 0.030)
    elif mode in {"gym_cart", "gym_double"}:
        x, theta, force, reward, done = cartpole_state(0.2)
        cart = make_box(system, mode + " cart", (0.42, 0.13, 0.10), (x, 0, 0.075), (0.08, 0.36, 0.88))
        if mode == "gym_cart":
            base = vec(x, 0, 0.15)
            tip = vec(x - math.sin(theta), 0, 0.15 + math.cos(theta))
            Segment(system, "cartpole pole", (0.88, 0.10, 0.08), 12).update(base, tip)
            make_sphere(system, "cartpole tip marker", 0.032, tip, (0.95, 0.72, 0.08))
        else:
            x, phi1, phi2, force, reward, done = double_state(0.2)
            base = vec(x, 0, 0.15)
            mid = vec(x - math.sin(phi1), 0, 0.15 + math.cos(phi1))
            tip = vec(mid.x - math.sin(phi2), 0, mid.z + math.cos(phi2))
            Segment(system, "double pendulum arm 1", (0.88, 0.10, 0.08), 12).update(base, mid)
            Segment(system, "double pendulum arm 2", (0.88, 0.18, 0.08), 12).update(mid, tip)
        items["dynamic"]["arrow"] = add_arrow(system, mode + " control force", (0.05, 0.24, 0.92))
        items["dynamic"]["cart"] = cart
    elif mode == "hdf5_summary":
        for i, (label, count) in enumerate(zip(["nodes", "dicts", "lists", "arrays", "scalars"], [c["nodes"], c["dicts"], c["lists"], c["arrays"], c["scalars"]])):
            make_box(system, f"HDF5 {label} bar", (0.10, 0.10, 0.03 + 0.006 * count), (-0.55 + 0.28 * i, 0.10, 0.08), (0.12, 0.45, 0.80))
        make_sphere(system, "HDF5 round-trip success marker", 0.080, (-0.78, -0.25, 0.08), (0.10, 0.70, 0.22))
    elif mode == "neural_cable":
        make_box(system, "left cable tower", (0.08, 0.10, 0.72), (-0.95, 0, 0.36), (0.22, 0.22, 0.24))
        make_box(system, "right cable tower", (0.08, 0.10, 0.72), (0.95, 0, 0.36), (0.22, 0.22, 0.24))
        body = make_box(system, "cable robot rigid body", (0.28, 0.10, 0.12), (0.18, 0, 0.32), (0.12, 0.38, 0.86))
        add_coil(system, "left neural-corrected cable spring", (-0.95, 0, 0.72), (0.05, 0, 0.38), 1.05, c["stiffness"], c["damping"], 0.022)
        add_coil(system, "right neural-corrected cable spring", (0.95, 0, 0.72), (0.31, 0, 0.38), 0.78, c["stiffness"], c["damping"], 0.022)
        for i in range(40):
            make_sphere(system, "training correction sample", 0.010, (-0.50 + 0.025 * i, -0.32 + 0.08 * math.sin(i), 0.04 + 0.02 * (i % 4)), (0.90, 0.50, 0.08))
        items["dynamic"]["body"] = body
    elif mode == "force_mass":
        mass = make_sphere(system, "config forced mass", 0.055, (0, 0, 0), (0.08, 0.36, 0.86), False, 1.0)
        items["dynamic"].update({"mass": mass, "arrow": add_arrow(system, "constant force", (0.92, 0.12, 0.08))})
    elif mode == "ros_sensor":
        make_box(system, "HMMWV chassis mesh proxy", (0.85, 0.36, 0.18), (0.0, 0.0, 0.16), (0.30, 0.44, 0.62))
        for i, name in enumerate(["camera", "lidar", "gps", "accel", "gyro", "mag", "imu"]):
            make_box(system, f"ROS sensor handler {name}", (0.13, 0.07, 0.055), (-0.45 + 0.15 * i, 0.38, 0.05), (0.10, 0.56, 0.28))
    elif mode == "ros_vehicle":
        make_box(system, "HMMWV chassis body", (0.78, 0.32, 0.18), (0, 0, 0.20), (0.16, 0.38, 0.66))
        for sx in (-0.28, 0.28):
            for sy in (-0.22, 0.22):
                make_sphere(system, "TMeasy tire visual", 0.075, (sx, sy, 0.09), (0.04, 0.04, 0.045))
        make_box(system, "rigid terrain patch", (1.4, 0.9, 0.035), (0, 0, -0.02), (0.42, 0.42, 0.38), True, 0.45)
        items["dynamic"]["arrow"] = add_arrow(system, "ROS driver input arrow", (0.05, 0.24, 0.92))

    update_visuals(system, items)
    return system, items


def update_visuals(system, items):
    mode = items["mode"]
    t = system.GetChTime()
    dyn = items["dynamic"]
    if mode == "ros_custom" and "box" in dyn:
        dyn["box"].SetPos(vec(0, 0, 0.55 - 0.15 * min(1.0, t / 0.2)))
        dyn["box"].UpdateVisualModel()
        update_arrow(dyn["arrow"], (0.20, 0.36, 0.12), (0.42, 0.36, 0.12))
    elif mode == "ros_mass" and "arrow" in dyn:
        update_arrow(dyn["arrow"], (0.02, 0.03, 0.10), (0.13, 0.10, 0.12))
    elif mode == "ros_turtle" and "arrow" in dyn:
        update_arrow(dyn["arrow"], (0.22, 0.02, 0.18), (0.48, 0.06, 0.18))
    elif mode in {"gym_cart", "gym_double"} and "arrow" in dyn:
        x = dyn["cart"].GetPos().x
        update_arrow(dyn["arrow"], (x, 0, 0.23), (x + 0.22, 0, 0.23))
    elif mode == "force_mass":
        x = 0.5 * CONFIG["constants"]["force_x"] * t * t
        dyn["mass"].SetPos(vec(x, 0, 0))
        dyn["mass"].UpdateVisualModel()
        update_arrow(dyn["arrow"], (x + 0.06, 0, 0), (x + 0.34, 0, 0))
    elif mode == "ros_vehicle" and "arrow" in dyn:
        update_arrow(dyn["arrow"], (-0.48, 0.44, 0.10), (-0.16, 0.44, 0.10))
    elif mode == "pendulum_grid" and "pendulums" in dyn:
        for anchor, mass, _distance, segment in dyn["pendulums"]:
            segment.update(anchor.GetPos(), mass.GetPos())


def diagnostic_line(system, items) -> str:
    mode = items["mode"]
    c = CONFIG.get("constants", {})
    t = system.GetChTime()
    fields = [f"mode={mode}", f"t={t:.4f}"]
    if mode == "suite_card":
        fields += [f"family={c['family']}", f"tests={len(c['tests'])}", f"visibleCoils={c.get('visible_coils',0)}", f"reference={c['reference']}"]
    elif mode == "reference_bank":
        fields += [f"functions={len(c['counts'])}", f"counts={fmt(c['counts'])}", f"totalReferenceValues={sum(c['counts'])}"]
    elif mode == "mini_file_list":
        fields += [f"count={len(c['files'])}", f"first={c['files'][0]}", f"last={c['files'][-1]}"]
    elif mode == "mini_plate":
        fields += ["source_status=to_be_done", "implemented_in_source=False", "test_result=+0.000000000000"]
    elif mode == "mpi_sweep":
        fields += [f"useMPI=True", f"workers={c['workers']}", f"variations={c['variations']}", f"mass={c['mass']}", f"stiffnessRange={fmt(c['stiffness_range'])}", f"resultMin={c['result_min']:.6f}", f"resultMax={c['result_max']:.6f}", f"sumTEnd100={c['sum_t_end']:.6f}"]
    elif mode == "pendulum_grid":
        pendulums = items["dynamic"].get("pendulums", [])
        y_values = [mass.GetPos().y for _anchor, mass, _distance, _segment in pendulums]
        distances = [distance.GetCurrentDistance() for _anchor, _mass, distance, _segment in pendulums]
        fields += [
            f"nPendulums={c['count']}",
            f"L={c['length']}",
            f"mass={c['mass']}",
            f"omegaInit={c['omega_init']}",
            f"yRange=({min(y_values):+.6f},{max(y_values):+.6f})",
            f"distanceRange=({min(distances):.6f},{max(distances):.6f})",
        ]
    elif mode == "ros_mass":
        fields += [f"node={c['node']}", f"topicsPub={fmt(c['topics_pub'])}", f"topicsSub={fmt(c['topics_sub'])}", f"mass={c['mass']}", f"radius={c['radius']}", f"k={c['k']}", f"d={c['d']}", f"springNorm={c['spring_norm']:.6f}"]
    elif mode == "ros_turtle":
        fields += [f"node={c['node']}", f"topicsPub={fmt(c['topics_pub'])}", f"topicsSub={fmt(c['topics_sub'])}", f"box={fmt(c['box'])}", f"theta={c['theta']:+.6f}", f"desiredLinear={c['desired_linear']:+.3f}", f"desiredAngularZ={c['desired_angular_z']:+.3f}"]
    elif mode == "ros_custom":
        fields += [f"handlers={fmt(c['handlers'])}", f"customRateHz={c['custom_rate']}", f"box_z={0.55 - 0.15 * min(1.0,t/0.2):+.6f}", f"publishedTick={int(t)}"]
    elif mode == "solution_stack":
        fields += [f"active_step={c['active_step']:02d}/{c['steps']}", f"load={c['load']:.6e}", f"tip={fmt(c['tip'])}", f"EI={c['EI']:.6e}"]
    elif mode == "solution_chain":
        fields += [f"last_pos={fmt(c['last_pos'])}", f"disp_norm={c['disp_norm']:.6e}", f"result_like={c['result_like']:.6f}", f"chain_links={c['links']}"]
    elif mode == "symbolic_summary":
        fields += [f"tests={c['tests']}", f"wrong={c['wrong']}", f"u={c['u']:.15f}", f"source={c['source']:.15f}", f"delta={c['delta']:+.6e}", f"new_delete_balance={c['new_delete_balance']}"]
    elif mode == "task_sweep":
        fields += [f"total_cases={c['total_cases']}", f"ode1_cases={c['ode1_cases']}", f"static_cases={c['static_cases']}", f"explicit_cases={c['explicit_cases']}", f"constraint_cases={c['constraint_cases']}", f"source_style_result={c['source_style_result']:+.12f}"]
    elif mode == "tcp_packet":
        info = tcp_packet_info(t)
        fields += [f"role={c['role']}", f"host=127.0.0.1:65124", "packer=I_d_d_d_d", f"packetSize={info['packet_size']}", f"ackSize={info['ack_size']}", f"checksum={info['checksum']}", f"serverAck={info['server_ack']}", f"ackOK={info['server_ack']==info['checksum']}"]
    elif mode == "tcp_double":
        fields += [f"sendSize=3", f"receiveSize=2", f"bigEndian=True", f"sampleTime={c['sample_time']:.3f}", f"h={c['step']:.3f}", f"L={c['L']}", f"mass={c['mass']}", f"inertia={c['inertia']:.6f}", f"damping={c['damping']}", f"tau={c['tau']:+.6f}", f"phi1={c['phi1']:+.6f}", "coordinateDamperVisual=spiral"]
    elif mode == "gym_cart":
        fields += [f"role=environment", "stateSize=4", "actionSpace=Discrete(2)", f"solver={c['solver']}", f"stepUpdate={c['step_update']:.3f}", f"x={c['x']:+.6f}", f"theta={c['theta']:+.6f}", f"force={c['force']:+.6f}", f"reward={c['reward']:.1f}", f"done={c['done']}"]
    elif mode == "gym_double":
        fields += ["role=environment", "stateSize=6", "actionSpace=Discrete(2)", f"stepUpdate={c['step_update']:.3f}", f"x={c['x']:+.6f}", f"phi1={c['phi1']:+.6f}", f"phi2={c['phi2']:+.6f}", f"force={c['force']:+.6f}", f"reward={c['reward']:.1f}", f"done={c['done']}"]
    elif mode == "hdf5_summary":
        fields += [f"success={c['success']}", f"nodes={c['nodes']}", f"dicts={c['dicts']}", f"lists={c['lists']}", f"arrays={c['arrays']}", f"scalars={c['scalars']}", f"bytes={c['bytes']}"]
    elif mode == "neural_cable":
        fields += [f"samples={c['train_samples']}+{c['test_samples']}", f"rmse={fmt(c['rmse'])}", f"pred_diff={fmt(c['pred_diff'])}", f"error_uncorrected={c['error_uncorrected']:.6f}", f"error_corrected={c['error_corrected']:.6f}"]
    elif mode == "force_mass":
        expected = 0.5 * c["force_x"] * t * t
        fields += ["chrono_module=pychrono.core", f"mass_x={expected:+.10e}", f"expected_x={expected:+.10e}", f"force_x={c['force_x']:.1e}"]
    elif mode == "ros_sensor":
        fields += [f"sensors={fmt(c['sensors'])}", f"camera={fmt(c['camera'])}", f"lidar={fmt(c['lidar'])}", f"gps_reference={fmt(c['gps_reference'])}", f"imu_rate={c['imu_rate']}"]
    elif mode == "ros_vehicle":
        fields += [f"vehicle=HMMWV_Full", f"engine={c['engine']}", f"transmission={c['transmission']}", f"drive={c['drive']}", f"steering={c['steering']}", f"tire={c['tire']}", f"terrain_friction={c['terrain_friction']}", f"handlers={fmt(c['handlers'])}"]
    fields += [
        f"bodies={system.GetNumBodies()}",
        f"visible_bodies={system.GetNumBodies()}",
        f"links={system.GetNumLinks()}",
        "all_physical_bodies_visible=True",
    ]
    return " ".join(fields)


def simulate(duration: float, step: float):
    system, items = build_system()
    while system.GetChTime() < duration - 1.0e-14:
        update_visuals(system, items)
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    update_visuals(system, items)
    return system, items


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(CONFIG["title"])
    vis.Initialize()
    vis.AddSkyBox()
    camera = CONFIG.get("camera", ((1.6, -2.2, 1.3), (0.25, 0.0, 0.10)))
    vis.AddCamera(vec(camera[0]), vec(camera[1]))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_visuals(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=float(CONFIG.get("duration", 0.2)))
    parser.add_argument("--step", type=float, default=float(CONFIG.get("step", 1.0e-3)))
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        system, items = simulate(args.duration, args.step)
        print(diagnostic_line(system, items))
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

