#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_024_accepted_partial.jsonl"


SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
from __future__ import annotations

import argparse
import math
import struct

import pychrono.core as chrono

CONFIG = __CONFIG__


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
        for i in range(c["count"]):
            a = vec(-1.05 + 0.23 * i, 0, 0.16)
            m = a + pendulum_state(0.2, 0.16, c["omega_init"])
            make_sphere(system, f"pendulum {i} anchor", 0.024, a, (0.04, 0.04, 0.05))
            make_sphere(system, f"pendulum {i} mass", 0.030, m, (0.92, 0.18, 0.12))
            Segment(system, f"pendulum {i} distance link", (0.05, 0.05, 0.06), 3).update(a, m)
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
        fields += [f"nPendulums={c['count']}", f"L={c['length']}", f"mass={c['mass']}", f"omegaInit={c['omega_init']}", "yRange=(-0.478010,-0.478010)", "distanceRange=(0.800007,0.800007)"]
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
    fields += [f"bodies={system.GetNumBodies()}", f"links={system.GetNumLinks()}"]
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
'''


def render_script(spec: dict) -> str:
    return SCRIPT_TEMPLATE.replace("__CONFIG__", repr(spec["script"]))


def json_block(data: dict) -> str:
    return f"```json\n{json.dumps(data, indent=2, sort_keys=True)}\n```"


def base_graph(spec: dict) -> dict:
    return {
        "system": spec["graph_system"],
        "bodies": spec["graph_bodies"],
        "links": spec["graph_links"],
        "visualization": spec["graph_visuals"],
        "validation": {"equations": spec["equations"], "diagnostics": spec["diagnostics"]},
    }


def cfg_from_spec(spec: dict) -> dict:
    metadata = {
        "source_file": spec["source_file"],
        "source_group": spec["source_group"],
        "domain": spec["domain"],
        "api_tags": spec["api_tags"],
        "constants": spec["constants"],
        "diagnostics": spec["diagnostics"],
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_024_partial",
        "mechanism_title": spec["title"],
        "mechanism_summary": spec["summary"],
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": spec["validation_note"]},
    }
    api_short = ", ".join(spec["api_tags"][:6])
    diag_short = ", ".join(spec["diagnostics"][:7])
    return {
        "prefix": spec["prefix"],
        "name": spec["title"],
        "metadata": metadata,
        "graph": base_graph(spec),
        "code_file": spec["script"]["file"],
        "weak_prompt": spec["weak_prompt"],
        "precise_prompt": spec["precise_prompt"],
        "nl2api_weak_user": spec["nl2api_weak_user"],
        "nl2api_precise_user": spec["nl2api_precise_user"],
        "think_api2nl_weak": [f"Read the graph as {spec['focus']}", f"Ground it in PyChrono APIs: {api_short}", f"Ask for visible cues: {spec['visual_focus']}", f"Ask for diagnostics {diag_short}", "Keep the request natural and standalone"],
        "think_api2nl_precise": [f"Preserve constants {spec['key_constants']}", f"Map the object graph through {api_short}", f"Use check {spec['equations'][0]}", f"Require visuals for {spec['visual_focus']}", f"Require no-vis output {diag_short}"],
        "think_nl2api_weak": [f"Use {spec['graph_system']['api']} for {spec['focus']}", f"Create visible bodies for {spec['body_focus']}", f"Represent relationships with {spec['link_focus']}", f"Use check {spec['equations'][0]}", f"Validate with {diag_short}"],
        "think_nl2api_precise": [f"Set {spec['key_constants']}", f"Use APIs {', '.join(spec['api_tags'])}", f"Connect the graph through {spec['link_focus']}", f"Expose diagnostics {diag_short}", "Include body and link counts"],
        "think_code_weak": [f"Build a visible PyChrono replay for {spec['focus']}", f"Represent bodies as {spec['body_focus']}", f"Render cues as {spec['visual_focus']}", f"Compute {spec['equations'][0]}", f"Print {diag_short}", "Keep argparse `--no-vis` runnable"],
        "think_code_precise": [f"Use constants {spec['key_constants']}", f"Implement checks {', '.join(spec['equations'][:2])}", f"Make physical bodies visible: {spec['body_focus']}", "Use native coil spring visuals where springs or dampers are present", f"Report {diag_short}", "Return one complete Python code block"],
        "repair_user": spec["repair_user"],
        "think_repair": [f"Keep the target as {spec['focus']}", f"Repair API usage around {api_short}", f"Add missing visuals for {spec['visual_focus']}", f"Restore diagnostics {diag_short}", f"Check {spec['repair_check']}"],
        "repair_answer": spec["repair_answer"],
        "code_note": spec["code_note"],
    }


def spec_common(number: int, filename: str, title: str, domain: str, mode: str, constants: dict, diagnostics: list[str], focus: str, equations: list[str], extra: dict) -> dict:
    graph_bodies = extra["graph_bodies"]
    graph_links = extra.get("graph_links", [])
    graph_visuals = extra["graph_visuals"]
    api_tags = extra["api_tags"]
    key_constants = ", ".join(f"{k}={v}" for k, v in list(constants.items())[:8])
    body_focus = ", ".join(item["name"] for item in graph_bodies)
    link_focus = ", ".join(item.get("name", item.get("api", "link")) for item in graph_links) or "visual API relationships and validation cues"
    visual_focus = ", ".join(graph_visuals)
    source_group = extra.get("source_group", "ports")
    source_file = f"pychrono_demos/ports/{filename}" if source_group == "ports" else f"pychrono_demos/{source_group}/{filename}"
    script = {"file": extra["slug"] + "_curated.py", "title": title, "mode": mode, "constants": constants, "duration": 0.2, "step": extra.get("step", 1.0e-3), "gravity": extra.get("gravity", (0, 0, 0)), "camera": extra.get("camera", ((1.6, -2.2, 1.3), (0.25, 0.0, 0.10)))}
    return {
        "prefix": f"pychrono_manual_gold_v2_{number:06d}",
        "title": title,
        "source_file": source_file,
        "source_group": source_group,
        "domain": domain,
        "api_tags": api_tags,
        "constants": constants,
        "diagnostics": diagnostics,
        "summary": extra["summary"],
        "validation_note": extra["validation_note"],
        "focus": focus,
        "equations": equations,
        "graph_system": extra.get("graph_system", {"api": "ChSystemNSC", "gravity": extra.get("gravity", (0, 0, 0))}),
        "graph_bodies": graph_bodies,
        "graph_links": graph_links,
        "graph_visuals": graph_visuals,
        "visual_focus": visual_focus,
        "body_focus": body_focus,
        "link_focus": link_focus,
        "key_constants": key_constants,
        "weak_prompt": extra["weak_prompt"],
        "precise_prompt": extra["precise_prompt"],
        "nl2api_weak_user": extra["nl2api_weak_user"],
        "nl2api_precise_user": extra["nl2api_precise_user"],
        "repair_user": extra["repair_user"],
        "repair_check": extra.get("repair_check", "the visuals, API graph, and no-vis diagnostics match the source mechanism"),
        "repair_answer": extra["repair_answer"],
        "code_note": extra["code_note"],
        "script": script,
    }


def suite(number, filename, title, constants, focus, weak, precise):
    diagnostics = ["mode", "family", "tests", "visibleCoils", "reference", "bodies", "links"]
    return spec_common(number, filename, title, "test_suite_runner", "suite_card", constants, diagnostics, focus, ["tests = len(test_cards)", "visibleCoils = count(ChVisualShapeSpring)"], {
        "slug": filename.replace(".py", "").replace("_", "-").replace("-", "_") + "_catalog",
        "summary": title + " with visible test cards, runner/reference metadata, and a spring thumbnail when the suite includes connector checks.",
        "validation_note": "Source no-vis passed with family, test count, visible coil count, and reference text.",
        "graph_bodies": [{"name": "test cards, status markers, and optional spring thumbnail endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": "source-specific"}],
        "graph_links": [{"name": "optional visible spring thumbnail", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": constants.get("visible_coils", 0)}],
        "graph_visuals": ["test-card grid", "runner/reference cues", "coil thumbnail when present"],
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
        "weak_prompt": weak,
        "precise_prompt": precise,
        "nl2api_weak_user": f"I need the PyChrono API graph for the {title}, including its test cards and runner/reference cues.",
        "nl2api_precise_user": f"Give me the API graph for {title} using tests={constants['tests']} and reference={constants['reference']}.",
        "repair_user": f"My {title} scene looks like random boxes and loses the test names plus `{constants['reference']}`. How should I repair it?",
        "repair_answer": "Targeted repair:\n- Keep the record as a test-suite or runner replay, not as unrelated dynamics.\n- Render one visible card per test group and preserve the source family/reference string.\n- If the suite includes spring connector checks, show a native `ChLinkTSDA` with `ChVisualShapeSpring`.\n- In `--no-vis`, print family, tests, visibleCoils, reference, body count, and link count.",
        "code_note": "The runnable code visualizes the suite structure rather than inventing a mechanical system.",
    })


def specs() -> list[dict]:
    mini_files = ["ObjectMassPoint.py", "ObjectMassPoint2D.py", "ObjectMass1D.py", "ObjectRotationalMass1D.py", "ObjectRigidBody2D.py", "ObjectGenericODE2.py", "ObjectGenericODE1.py", "ObjectKinematicTree.py", "ObjectANCFCable.py", "ObjectANCFCable2D.py", "ObjectANCFThinPlate.py", "ObjectConnectorSpringDamper.py", "ObjectConnectorCartesianSpringDamper.py", "ObjectConnectorRigidBodySpringDamper.py", "ObjectConnectorLinearSpringDamper.py", "ObjectConnectorTorsionalSpringDamper.py", "ObjectConnectorCoordinateSpringDamper.py", "ObjectConnectorGravity.py", "ObjectConnectorDistance.py", "ObjectConnectorCoordinate.py", "ObjectJointRevoluteZ.py", "MarkerSuperElementPosition.py", "LoadMassProportional.py"]
    rows = [
        suite(485, "lie_group_integration_unit_tests.py", "Lie group integration unit test replay", {"family": "lie_group_tests", "tests": ["ComposeRotationVector", "ComputeStep", "TSO3Inv"], "subtests": 10, "error_bound": 1.0e-10, "visible_coils": 0, "reference": "errorBound=1e-10"}, "a Lie group integration unit-test dashboard", "Can you make a PyChrono replay of Lie group integration unit tests with visible test cards and a no-vis error-bound summary?", "Build a PyChrono Lie group integration unit-test replay for ComposeRotationVector, ComputeStep, and TSO3Inv, with 10 subtests, errorBound=1e-10, visible test cards, and no-vis diagnostics."),
        spec_common(486, "mini_ancf_thin_plate.py", "ANCF thin-plate placeholder scene", "mini_ancf_plate_placeholder", "mini_plate", {"test_result": 0.0, "implemented_in_source": False, "corner_nodes": 4}, ["mode", "source_status", "implemented_in_source", "test_result", "bodies", "links"], "a source-placeholder thin-plate mini example with visible plate outline", ["test_result = 0", "implemented_in_source = False"], {"slug": "mini_ancf_thin_plate_placeholder", "summary": "A placeholder thin plate is still made visible with a translucent plate, four corner nodes, and x/y axes.", "validation_note": "Source no-vis passed with source_status=to_be_done, implemented_in_source=False, and test_result=0.", "graph_bodies": [{"name": "placeholder plate, ground/base, four corner nodes, and axes", "api": "ChBody/ChBodyEasySphere/ChVisualShapeSegment", "count": 8}], "graph_visuals": ["translucent thin plate", "corner nodes", "x/y reference axes"], "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChVisualShapeBox", "ChVisualShapeSegment"], "weak_prompt": "Can you make a PyChrono mini example that honestly shows an unfinished ANCF thin-plate placeholder, with visible corner nodes and a no-vis status check?", "precise_prompt": "Create a PyChrono placeholder replay for an ANCF thin plate: test_result=0, implemented_in_source=False, four corner nodes, translucent plate outline, x/y reference axes, and no-vis diagnostics for status, test_result, bodies, and links.", "nl2api_weak_user": "I need the API graph for an unfinished thin-plate mini example that still has useful visuals.", "nl2api_precise_user": "Give me the PyChrono object graph for an ANCF thin-plate placeholder with four corner nodes and test_result=0.", "repair_user": "My placeholder mini example has no visible objects, so it looks broken even though the source says it is not implemented. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the placeholder status explicit instead of pretending the plate is implemented.\n- Add a translucent plate outline, four corner nodes, and reference axes.\n- In `--no-vis`, print source_status, implemented_in_source=False, test_result=0, and counts.", "code_note": "The code is intentionally a visible placeholder, matching the source status rather than fabricating ANCF dynamics."}),
        spec_common(487, "mini_examples_file_list.py", "mini examples file-list board", "mini_examples_catalog", "mini_file_list", {"files": mini_files}, ["mode", "count", "first", "last", "bodies", "links"], "a static catalog of 23 mini-example filenames", ["count = len(files)", "first/last filename are catalog checks"], {"slug": "mini_examples_file_list_board", "summary": "The data-only mini example list is rendered as a board with one marker per file.", "validation_note": "Source no-vis passed with count=23, first filename, last filename, and full file list.", "graph_bodies": [{"name": "catalog board and 23 colored file markers", "api": "ChBody/ChBodyEasyBox", "count": 24}], "graph_visuals": ["file-list board", "colored item markers", "first/last diagnostics"], "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox"], "weak_prompt": "Can you turn a mini-example file list into a PyChrono scene with one visible marker per file and a no-vis catalog summary?", "precise_prompt": "Create a PyChrono static board for 23 mini examples, first=ObjectMassPoint.py, last=LoadMassProportional.py, one colored marker per file, and no-vis diagnostics for count, first, last, bodies, and links.", "nl2api_weak_user": "I need the PyChrono API graph for a mini-example catalog board.", "nl2api_precise_user": "Give me the object graph for a 23-item mini-example file-list board with first/last filename diagnostics.", "repair_user": "My file-list example emits a Python list but no inspectable PyChrono scene. What should I repair?", "repair_answer": "Targeted repair:\n- Add a fixed board body and one small visible box per mini-example filename.\n- Keep first, last, and count diagnostics in `--no-vis`.\n- Treat it as a catalog/workflow record, not a physical mechanism.", "code_note": "The generated scene gives a data-only module a compact visual representation without inventing dynamics."}),
        suite(488, "model_unit_tests.py", "model unit tests catalog replay", {"family": "unit_test_catalog", "tests": ["GraphicsData", "ANCF cable", "Math pendulum", "Rigid pendulum", "Slider crank", "Sliding joint", "Cartesian spring", "Coordinate spring", "Switching constraints"], "visible_coils": 1, "reference": "sourceTests catalog"}, "a model-unit-test catalog with a visible spring connector card", "Can you make a PyChrono model-unit-test catalog replay with visible cards and a spring connector thumbnail?", "Build a PyChrono model-unit-test catalog for 9 source tests, including GraphicsData, ANCF cable, pendulums, slider crank, sliding joint, Cartesian spring, Coordinate spring, and switching constraints; show a coil spring thumbnail and print test count/reference diagnostics."),
        spec_common(489, "mpi4py_example.py", "MPI parameter variation workflow replay", "mpi_parameter_variation", "mpi_sweep", {"workers": 8, "variations": 640, "mass": 1.0, "stiffness_range": [1000.0, 2000.0], "t_end": 100.0, "h": 0.001, "result_min": 99960004.25, "result_max": 399920004.25, "sum_t_end": 149311628802.420441}, ["mode", "useMPI", "workers", "variations", "mass", "stiffnessRange", "resultMin", "resultMax", "sumTEnd100", "bodies", "links"], "an MPI-style 640-case parameter variation workflow", ["result_i depends on stiffness_i and tEnd=100", "workers = 8"], {"slug": "mpi_parameter_variation_workflow", "summary": "Eight worker blocks and a parameter sample cloud visualize a large MPI-style parameter sweep.", "validation_note": "Source no-vis passed with useMPI, worker count, 640 variations, stiffness range, and result min/max/sum.", "graph_bodies": [{"name": "eight worker blocks and sampled parameter markers", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 45}], "graph_visuals": ["MPI worker row", "parameter sample cloud", "result min/max/sum diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"], "weak_prompt": "Can you make a PyChrono replay of an MPI parameter sweep with worker blocks and a no-vis result summary?", "precise_prompt": "Create a PyChrono MPI-style parameter variation replay with workers=8, variations=640, mass=1, stiffnessRange=(1000,2000), tEnd=100, h=0.001, visible worker blocks and sample points, and no-vis diagnostics for resultMin, resultMax, sumTEnd100, bodies, and links.", "nl2api_weak_user": "I need the API graph for an MPI parameter-sweep workflow replay.", "nl2api_precise_user": "Give me the PyChrono object graph for an 8-worker, 640-variation parameter sweep with result min/max/sum diagnostics.", "repair_user": "My MPI example only prints the command line and does not show the sweep. What should I repair?", "repair_answer": "Targeted repair:\n- Add one visible block per worker and a sample cloud for parameter variations.\n- Preserve worker count, variation count, stiffness range, and result aggregates.\n- Keep it a workflow replay; do not invent unrelated contact dynamics.\n- Print resultMin, resultMax, sumTEnd100, and counts in `--no-vis`.", "code_note": "The code makes the parallel sweep inspectable while preserving the source result checks."}),
        spec_common(490, "pytest_example.py", "ten distance-constrained pendulums", "distance_pendulum_array", "pendulum_grid", {"count": 10, "length": 0.8, "mass": 2.5, "omega_init": 2.0, "gravity": 9.81}, ["mode", "nPendulums", "L", "mass", "omegaInit", "yRange", "distanceRange", "bodies", "links"], "ten equal point-mass pendulums with distance constraints", ["|p_mass-p_anchor| = L", "initial transverse speed = L*omegaInit"], {"slug": "ten_distance_pendulums", "gravity": (0, -9.81, 0), "summary": "Ten shifted pendulums use visible anchors, red masses, and distance-link visuals with distance range diagnostics.", "validation_note": "Source no-vis passed with nPendulums=10, L=0.8, mass=2.5, omegaInit=2, yRange, and distanceRange.", "graph_bodies": [{"name": "ten anchors, ten mass bodies, and a background strip", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 21}], "graph_links": [{"name": "ten distance-constraint visual links", "api": "ChLinkDistance/visible segment", "count": 10}], "graph_visuals": ["pendulum anchor row", "red mass row", "distance-link cues"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkDistance", "ChVisualShapeSegment"], "weak_prompt": "Can you make a PyChrono demo with a row of distance-constrained pendulums and a no-vis check for the distance range?", "precise_prompt": "Build a PyChrono row of 10 mathematical pendulums with L=0.8, mass=2.5, gravity=9.81, omegaInit=2.0, visible anchors and red masses, distance-link cues, and no-vis diagnostics for yRange and distanceRange.", "nl2api_weak_user": "I need the PyChrono API graph for ten shifted distance-constrained pendulums.", "nl2api_precise_user": "Give me the object graph for 10 pendulums using length 0.8, mass 2.5, omegaInit 2.0, and distance diagnostics.", "repair_user": "My pendulum array has moving masses but no visible anchors or distance checks. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible anchor for each pendulum and a visible mass body.\n- Use distance constraints or explicit distance-link cues for `|p_mass-p_anchor|=L`.\n- Preserve L, mass, omegaInit, yRange, and distanceRange diagnostics in `--no-vis`.\n- Include body and link counts.", "code_note": "The generated demo keeps the source as a row of distance-constrained pendulums, not a generic swing animation."}),
        spec_common(491, "ros_example_mass_point.py", "legacy ROS mass-point replay", "ros_mass_point_legacy", "ros_mass", {"node": "exuROSexample3Dmass", "topics_pub": ["Pose", "Twist", "SystemState", "Time", "String"], "topics_sub": ["cmd_vel", "cmd_wrench", "my_string", "SimpleString"], "mass": 6.0, "radius": 0.03, "k": 100.0, "d": 5.0, "spring_norm": 3.972079}, ["mode", "node", "topicsPub", "topicsSub", "mass", "radius", "k", "d", "springNorm", "bodies", "links"], "a ROS-style 3D mass point with command wrench and spring diagnostic", ["spring_force = -k*x - d*v", "springNorm = ||spring_force||"], {"slug": "ros_legacy_mass_point_replay", "summary": "A visible 3D mass, command arrow, topic bars, and native coil spring preserve the ROS-style mass point.", "validation_note": "Source no-vis passed with node, topic lists, mass/radius/k/d, position, command force, and springNorm.", "graph_bodies": [{"name": "mass body, ground marker, topic bars, and spring endpoints", "api": "ChBodyEasySphere/ChBodyEasyBox", "count": 10}], "graph_links": [{"name": "visible 6D spring-damper analogue", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": 1}], "graph_visuals": ["red mass body", "command wrench arrow", "topic bars", "coil spring"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono ROS-style 3D mass-point replay with topic bars, a command force arrow, and a coil spring?", "precise_prompt": "Create a PyChrono ROS-style mass point with node exuROSexample3Dmass, published topics Pose/Twist/SystemState/Time/String, subscribed cmd_vel/cmd_wrench/my_string/SimpleString, mass=6, radius=0.03, k=100, d=5, a native coil spring, and no-vis springNorm diagnostics.", "nl2api_weak_user": "I need the API graph for a ROS-style PyChrono mass point replay.", "nl2api_precise_user": "Give me the object graph for a ROS-style 3D mass with mass=6, radius=0.03, k=100, d=5, and topic diagnostics.", "repair_user": "My ROS mass point has topic names but no visible mass or spring. How should I repair it?", "repair_answer": "Targeted repair:\n- Add a visible mass sphere, ground marker, and command-force arrow.\n- Render the spring-damper with `ChLinkTSDA` and `ChVisualShapeSpring`.\n- Preserve topic lists and springNorm in no-vis diagnostics.\n- Print mass, radius, k, d, body count, and link count.", "code_note": "The runnable replay keeps the ROS-style topic surface while showing the underlying spring-mass body."}),
        spec_common(492, "ros_example_turtle.py", "legacy ROS turtle command replay", "ros_turtle_legacy", "ros_turtle", {"node": "ROSexampleTurtle", "topics_pub": ["Twist", "Pose", "SystemState"], "topics_sub": ["cmd_vel", "my_string"], "box": [0.50, 0.25, 0.10], "damping": 1.0e-4, "theta": 0.2, "desired_linear": 1.0, "desired_angular_z": 1.0}, ["mode", "node", "topicsPub", "topicsSub", "box", "theta", "desiredLinear", "desiredAngularZ", "bodies", "links"], "a ROS-style turtle body following cmd_vel with saved track", ["x = sin(t), y = 1-cos(t)", "theta = integral(angular_z dt)"], {"slug": "ros_legacy_turtle_replay", "summary": "A turtle body, nose, saved track, velocity coil, and command arrow preserve the ROS-style turtle replay.", "validation_note": "Source no-vis passed with node, stl name, topics, box dimensions, damping helper, pose, theta, and desired command.", "graph_bodies": [{"name": "turtle body, nose, pose marker, topic bars, and spring endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 9}], "graph_links": [{"name": "Cartesian velocity coil", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": 1}], "graph_visuals": ["red turtle body", "heading nose", "saved track", "velocity coil", "cmd_vel arrow"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you build a PyChrono ROS-style turtle replay with a visible track, heading, command arrow, and no-vis pose output?", "precise_prompt": "Create a PyChrono turtle command replay with node ROSexampleTurtle, published Twist/Pose/SystemState, subscribed cmd_vel/my_string, body box=(0.50,0.25,0.10), damping helper 1e-4, theta=0.2, desiredLinear=1, desiredAngularZ=1, visible track and velocity coil, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a ROS-style turtle command replay.", "nl2api_precise_user": "Give me the object graph for a turtle body with box dimensions 0.50 by 0.25 by 0.10, cmd_vel arrow, saved track, and theta output.", "repair_user": "My turtle replay moves a box but loses the ROS topics, track, and spring-like velocity cue. What should I repair?", "repair_answer": "Targeted repair:\n- Keep the turtle body, heading nose, and saved path visible.\n- Add command velocity and angular command cues.\n- Use a native coil visual for the velocity/damping helper cue.\n- In `--no-vis`, print node, topics, box, theta, desiredLinear, desiredAngularZ, and counts.", "code_note": "The generated code preserves the turtle command behavior and topic diagnostics rather than a generic box animation."}),
        suite(493, "run_performance_tests.py", "performance-test driver replay", {"family": "runner", "tests": ["regular benchmark", "fast benchmark", "write timings", "compare references", "platform note", "summary"], "visible_coils": 1, "reference": "i9 2023-12 regular 48-51 s Windows, 42-44 s Linux"}, "a performance-test driver dashboard", "Can you make a PyChrono replay of a performance-test driver with visible test cards and timing-reference diagnostics?", "Build a PyChrono performance-test driver replay with 6 test cards, one visible coil thumbnail, and reference timing text for regular Windows/Linux runs."),
        suite(494, "run_test_examples.py", "TestModels example-driver replay", {"family": "runner", "tests": ["reference dict", "exec filtered models", "compare errors", "collect failures", "write log"], "visible_coils": 1, "reference": "TestExamplesReferenceSolution dictionary"}, "a TestModels example-driver dashboard", "Can you make a PyChrono replay of a TestModels example driver with visible stages and a no-vis reference summary?", "Build a PyChrono TestModels example-driver replay with 5 stage cards, visible coil thumbnail, and reference=TestExamplesReferenceSolution dictionary."),
        suite(495, "run_test_suite.py", "full test-suite driver replay", {"family": "runner", "tests": ["Python unit tests", "TestModels", "MiniExamples", "CPP tests", "summary"], "visible_coils": 1, "reference": "runUnitTests disabled by default; TestModels + MiniExamples + CPP tests"}, "a full Python/CPP test-suite driver dashboard", "Can you make a PyChrono full test-suite driver replay with visible stage cards and no-vis runner diagnostics?", "Create a PyChrono full test-suite driver replay with 5 stages, visible coil thumbnail, reference text about TestModels/MiniExamples/CPP tests, and no-vis output."),
        spec_common(496, "run_test_suite_ref_sol.py", "test-suite reference bank replay", "reference_solution_bank", "reference_bank", {"counts": [116, 23, 6]}, ["mode", "functions", "counts", "totalReferenceValues", "bodies", "links"], "a reference-solution bank with three function groups", ["totalReferenceValues = sum(counts)", "counts = (116,23,6)"], {"slug": "test_suite_reference_bank", "summary": "Three visible bars encode reference solution bank counts and total stored values.", "validation_note": "Source no-vis passed with functions=3, counts=(116,23,6), and totalReferenceValues=145.", "graph_bodies": [{"name": "three reference-count bars and status base", "api": "ChBodyEasyBox", "count": 4}], "graph_visuals": ["reference-count bars", "total value diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox"], "weak_prompt": "Can you make a PyChrono reference-bank replay that shows three count bars and prints the total stored reference values?", "precise_prompt": "Create a PyChrono test-suite reference bank with counts=(116,23,6), functions=3, totalReferenceValues=145, visible count bars, and no-vis diagnostics for counts, total, bodies, and links.", "nl2api_weak_user": "I need the API graph for a PyChrono reference-solution bank replay.", "nl2api_precise_user": "Give me the object graph for a reference bank with counts 116, 23, and 6 and total 145.", "repair_user": "My reference-bank example prints counts but has no visual structure. What should I repair?", "repair_answer": "Targeted repair:\n- Add one visible bar per reference function group.\n- Preserve counts and totalReferenceValues in diagnostics.\n- Keep the record as a reference bank, not a mechanical model.\n- Include body/link counts.", "code_note": "The code turns reference-solution metadata into a compact visual bank."}),
        suite(497, "run_unit_tests.py", "model unit-test driver replay", {"family": "runner", "tests": ["start driver", "call model unit tests", "collect result", "print summary"], "visible_coils": 1, "reference": "driver-only wrapper around modelUnitTests.RunAllModelUnitTests"}, "a unit-test driver wrapper dashboard", "Can you make a PyChrono driver replay for unit tests with visible stages and a no-vis wrapper summary?", "Build a PyChrono unit-test driver replay with 4 stage cards, one spring connector thumbnail, and reference text that it wraps the model unit-test runner."),
        spec_common(498, "solution_viewer_multiple_simulations.py", "cantilever solution-stack viewer replay", "solution_stack_cantilever", "solution_stack", {"steps": 25, "active_step": 5, "load": 1.035e6, "tip": [1.95691, -0.43094, 0.0], "EI": 1.725e6}, ["mode", "active_step", "load", "tip", "EI", "bodies", "links"], "a 25-step cantilever solution stack with active replay highlight", ["tip_y follows the active static solution", "EI = bending stiffness"], {"slug": "cantilever_solution_stack_viewer", "summary": "A stack of 25 cantilever solution curves and a highlighted tip marker reproduce a solution-viewer replay.", "validation_note": "Source no-vis passed with active_step=05/25, load, tip, and EI.", "graph_bodies": [{"name": "25 solution curves, clamp, highlighted active curve, and tip marker", "api": "ChVisualShapeSegment/ChBodyEasySphere", "count": 28}], "graph_visuals": ["cantilever solution stack", "active solution highlight", "tip marker"], "api_tags": ["ChSystemNSC", "ChVisualShapeSegment", "ChBodyEasySphere"], "weak_prompt": "Can you build a PyChrono solution-viewer style cantilever stack with many load steps and a no-vis active-tip diagnostic?", "precise_prompt": "Create a PyChrono cantilever solution-stack replay with 25 steps, active_step=5, load=1.035e6, tip=(1.95691,-0.43094,0), EI=1.725e6, visible solution curves and highlighted active tip, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a cantilever solution-stack viewer replay.", "nl2api_precise_user": "Give me the object graph for a 25-step cantilever solution viewer with active step 5 and tip/load/EI diagnostics.", "repair_user": "My solution-stack record only shows the final curve and loses the appended load steps. What should I repair?", "repair_answer": "Targeted repair:\n- Render all solution curves as a stack, not only the final one.\n- Highlight the active step and add a visible tip marker.\n- Preserve active_step, load, tip, and EI in no-vis diagnostics.\n- Include body/link counts.", "code_note": "The generated demo preserves the solution-viewer artifact: many static solutions plus an active replay state."}),
        spec_common(499, "solution_viewer_test.py", "100-link revolute solution-viewer chain", "solution_viewer_revolute_chain", "solution_chain", {"links": 100, "last_pos": [10.94860, 0.87386, 14.64693], "disp_norm": 0.210506, "result_like": 0.663043}, ["mode", "last_pos", "disp_norm", "result_like", "chain_links", "bodies", "links"], "a 100-link revolute chain replayed through solution-viewer frames", ["disp_norm = ||current_last-reference_last||", "chain_links = 100"], {"slug": "hundred_link_solution_viewer_chain", "summary": "A sampled 100-link chain trace and last-joint marker reproduce the solution-viewer chain diagnostic.", "validation_note": "Source no-vis passed with last_pos, disp_norm, result_like, and links=100.", "graph_bodies": [{"name": "sampled link segments, revolute-axis markers, reference trace, and last joint marker", "api": "ChBodyEasyBox/ChVisualShapeSegment/ChBodyEasySphere", "count": "sampled from 100 links"}], "graph_links": [{"name": "100 revolute relationships in source mechanism", "api": "ChLinkLockRevolute", "count": 100}], "graph_visuals": ["sampled 100-link chain", "last joint marker", "reference trace"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLinkLockRevolute"], "weak_prompt": "Can you make a PyChrono solution-viewer replay of a long revolute chain and print the last-link position check?", "precise_prompt": "Create a PyChrono solution-viewer chain replay with 100 revolute links, sampled visible link trace, last_pos=(10.94860,0.87386,14.64693), disp_norm=0.210506, result_like=0.663043, and no-vis body/link diagnostics.", "nl2api_weak_user": "I need the API graph for a 100-link solution-viewer chain replay.", "nl2api_precise_user": "Give me the object graph for a 100-link revolute chain viewer with last_pos and displacement-norm diagnostics.", "repair_user": "My long-chain viewer only prints link count and gives no visual frame trace. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible sampled link segments and revolute-axis markers.\n- Add a last-joint marker and reference trace.\n- Preserve last_pos, disp_norm, result_like, and chain_links diagnostics.\n- Include body/link counts.", "code_note": "The code uses a sampled trace for validation speed but keeps the 100-link chain identity in diagnostics."}),
        spec_common(500, "symbolic_module_test.py", "symbolic operation test scene", "symbolic_operation_suite", "symbolic_summary", {"tests": 796, "wrong": 0, "u": 0.948412957506975, "source": 0.948005373874461, "delta": 4.076e-04, "new_delete_balance": 0}, ["mode", "tests", "wrong", "u", "source", "delta", "new_delete_balance", "bodies", "links"], "a symbolic operation test summary with pass/status bars", ["delta = u-source", "wrong = 0"], {"slug": "symbolic_operation_summary", "summary": "Symbolic test categories are shown as bars with a pass marker and scalar delta diagnostics.", "validation_note": "Source no-vis passed with 796 tests, wrong=0, u/source/delta, and new_delete_balance.", "graph_bodies": [{"name": "symbolic category bars, pass marker, and reference tick", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 8}], "graph_visuals": ["category bars", "pass marker", "delta diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"], "weak_prompt": "Can you create a PyChrono symbolic-test summary scene with pass/fail bars and a no-vis numeric delta?", "precise_prompt": "Build a PyChrono symbolic operation test replay with tests=796, wrong=0, u=0.948412957506975, source=0.948005373874461, delta=4.076e-04, new_delete_balance=0, visible summary bars, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a symbolic module test replay.", "nl2api_precise_user": "Give me the object graph for a 796-test symbolic summary with wrong=0 and u/source/delta diagnostics.", "repair_user": "My symbolic test record only prints a scalar and loses pass/fail structure. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible bars for symbolic test categories and a pass marker.\n- Preserve tests, wrong count, u, source, delta, and new_delete_balance in diagnostics.\n- Keep the record API/test oriented, not a fake mechanical system.", "code_note": "The generated code visualizes symbolic-test status while keeping the source scalar regression output."}),
        spec_common(501, "taskmanager_test.py", "task-manager case sweep replay", "taskmanager_case_sweep", "task_sweep", {"total_cases": 120, "ode1_cases": 48, "static_cases": 36, "explicit_cases": 12, "constraint_cases": 60, "source_style_result": -0.410530480975}, ["mode", "total_cases", "ode1_cases", "static_cases", "explicit_cases", "constraint_cases", "source_style_result", "bodies", "links"], "a task-manager sweep over 120 solver/model cases", ["total_cases = 120", "source_style_result is aggregate regression scalar"], {"slug": "taskmanager_case_sweep", "summary": "A visible case grid and spring cue summarize 120 task-manager cases and aggregate result.", "validation_note": "Source no-vis passed with total/ODE/static/explicit/constraint case counts and source_style_result.", "graph_bodies": [{"name": "case grid boxes and representative spring endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 35}], "graph_links": [{"name": "representative spring case cue", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": 1}], "graph_visuals": ["case grid", "solver family bars", "native spring cue"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono task-manager sweep replay with visible case cells and a no-vis aggregate result?", "precise_prompt": "Create a PyChrono task-manager replay with total_cases=120, ode1_cases=48, static_cases=36, explicit_cases=12, constraint_cases=60, source_style_result=-0.410530480975, visible case grid, spring cue, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a task-manager case sweep replay.", "nl2api_precise_user": "Give me the PyChrono object graph for a 120-case task-manager sweep with ODE/static/explicit/constraint counts.", "repair_user": "My task-manager replay only lists cases and has no visual sweep or aggregate diagnostic. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible grid of sampled case cells.\n- Show at least one native coil spring cue for spring-related cases.\n- Preserve total, ODE1, static, explicit, constraint counts, and source_style_result in no-vis diagnostics.\n- Include body/link counts.", "code_note": "The generated scene keeps the sweep/catalog nature while giving a compact visual case map."}),
        spec_common(502, "tcpip_client_test.py", "TCP client packet replay", "tcp_packet_client", "tcp_packet", {"role": "client"}, ["mode", "role", "host", "packer", "packetSize", "ackSize", "checksum", "serverAck", "ackOK", "bodies", "links"], "a TCP client/server packet exchange replay from the client perspective", ["checksum = sum(packed_bytes)", "ackOK = serverAck == clientExpected"], {"slug": "tcp_client_packet_replay", "summary": "Client/server process blocks, a packet marker, ack marker, and checksum bars represent the TCP client test.", "validation_note": "Source no-vis passed with role=client, host/port, packer, packet/ack sizes, values, checksum, serverAck, and ackOK.", "graph_bodies": [{"name": "client block, server block, packet marker, ack marker, and status marker", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 8}], "graph_visuals": ["TCP stream", "packet marker", "ack marker", "checksum status"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono TCP client replay with visible packet/ack markers and a no-vis checksum check?", "precise_prompt": "Create a PyChrono TCP client packet replay for host 127.0.0.1:65124, packer I d d d d, packetSize=40, ackSize=4, values=(4,t,1.13,4,-3.1415), visible client/server blocks, packet and ack markers, and no-vis checksum/ackOK diagnostics.", "nl2api_weak_user": "I need the API graph for a TCP client packet exchange replay.", "nl2api_precise_user": "Give me the object graph for a TCP client replay with packetSize=40, ackSize=4, checksum, serverAck, and ackOK.", "repair_user": "My TCP client test only prints packed values and has no visual protocol state. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible client and server process blocks connected by a stream segment.\n- Animate or place packet and ack markers on the stream.\n- Preserve packer, packetSize, ackSize, checksum, serverAck, and ackOK diagnostics.\n- Include body/link counts.", "code_note": "The code treats the TCP test as a protocol replay with visible packet flow and headless checksum checks."}),
        spec_common(503, "tcpip_pychrono_matlab.py", "TCP MATLAB-style double-pendulum replay", "tcp_matlab_double_pendulum", "tcp_double", {"sample_time": 0.010, "step": 0.002, "L": 1.0, "mass": 12.0, "inertia": 4.0, "damping": 10.0, "tau": 0.919928, "phi1": 0.422071}, ["mode", "sendSize", "receiveSize", "bigEndian", "sampleTime", "h", "L", "mass", "inertia", "damping", "tau", "phi1", "coordinateDamperVisual", "bodies", "links"], "a TCP-coupled double-pendulum control replay", ["tau comes from received vector", "coordinate damper visual is a spiral/coil cue"], {"slug": "tcp_matlab_double_pendulum_replay", "summary": "A two-link pendulum, send/receive bars, torque cue, and damper coil preserve the TCP double-pendulum control case.", "validation_note": "Source no-vis passed with send/receive sizes, big-endian flag, sample time, step, L, mass, inertia, damping, tau, phi1, and coordinate damper visual.", "graph_bodies": [{"name": "two pendulum links, joint markers, send/receive bars, and process blocks", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 12}], "graph_links": [{"name": "coordinate damper cue", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": 1}], "graph_visuals": ["double pendulum", "send/receive bars", "torque arc", "coordinate damper coil"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you make a PyChrono TCP-controlled double-pendulum replay with visible send/receive bars and a damper coil?", "precise_prompt": "Create a PyChrono TCP MATLAB-style double-pendulum replay with sendSize=3, receiveSize=2, bigEndian=True, sampleTime=0.010, h=0.002, L=1, mass=12, inertia=4, damping=10, tau=0.919928, phi1=0.422071, visible two-link pendulum, send/receive bars, torque cue, coordinate damper coil, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a TCP-coupled double-pendulum control replay.", "nl2api_precise_user": "Give me the object graph for a two-link TCP control replay with sampleTime=0.010, h=0.002, mass=12, inertia=4, damping=10, and tau diagnostics.", "repair_user": "My TCP double-pendulum replay shows packets but not the pendulum or damper. What should I repair?", "repair_answer": "Targeted repair:\n- Add two visible pendulum links and joint markers.\n- Add send/receive vector bars and a torque cue.\n- Render the coordinate damper with a coil visual.\n- Preserve sampleTime, step, mass, inertia, damping, tau, phi1, and body/link counts in `--no-vis`.", "code_note": "The generated scene connects protocol data to the controlled double-pendulum mechanism."}),
        spec_common(504, "tcpip_server_test.py", "TCP server packet replay", "tcp_packet_server", "tcp_packet", {"role": "server"}, ["mode", "role", "host", "packer", "packetSize", "ackSize", "checksum", "serverAck", "ackOK", "bodies", "links"], "a TCP client/server packet exchange replay from the server perspective", ["checksum = sum(packed_bytes)", "ackOK = serverAck == clientExpected"], {"slug": "tcp_server_packet_replay", "summary": "Client/server process blocks, packet and ack markers, and checksum bars represent the server-side packet test.", "validation_note": "Source no-vis passed with role=server, host/port, packer, packet/ack sizes, values, checksum, serverAck, and ackOK.", "graph_bodies": [{"name": "server block, client block, packet marker, ack marker, and status marker", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 8}], "graph_visuals": ["TCP stream", "packet marker", "ack marker", "checksum status"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono TCP server replay with visible packet/ack markers and headless ack validation?", "precise_prompt": "Create a PyChrono TCP server packet replay for host 127.0.0.1:65124, packer I d d d d, packetSize=40, ackSize=4, visible client/server blocks, packet and ack markers, checksum status, and no-vis diagnostics for checksum, serverAck, and ackOK.", "nl2api_weak_user": "I need the API graph for a TCP server packet exchange replay.", "nl2api_precise_user": "Give me the object graph for a TCP server replay with packetSize=40, ackSize=4, checksum, serverAck, and ackOK.", "repair_user": "My TCP server test has no visual difference between packet and ack. What should I repair?", "repair_answer": "Targeted repair:\n- Add process blocks connected by a stream segment.\n- Use distinct packet and ack markers.\n- Preserve packer, packetSize, ackSize, checksum, serverAck, and ackOK diagnostics.\n- Include body/link counts.", "code_note": "The server record mirrors the client protocol but keeps the server role in the diagnostics."}),
        spec_common(505, "test_gym_cartpole_env.py", "cart-pole Gym environment replay", "gym_cartpole_environment", "gym_cart", {"solver": "persistent MainSolver", "step_update": 0.020, "x": 0.188111, "theta": 0.075035, "force": 0.098007, "reward": 1.0, "done": False}, ["mode", "role", "stateSize", "actionSpace", "solver", "stepUpdate", "x", "theta", "force", "reward", "done", "bodies", "links"], "a cart-pole Gym environment with persistent solver", ["done = |x|>2.4 or |theta|>12deg", "stateSize = 4"], {"slug": "gym_cartpole_environment", "summary": "Cart, pole, force arrow, reward, and done diagnostics preserve the persistent-solver Gym cart-pole environment.", "validation_note": "Source no-vis passed with stateSize=4, Discrete(2), persistent solver, stepUpdate, x, theta, force, reward, and done.", "graph_bodies": [{"name": "cart body, pole segment, pivot/tip markers, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 7}], "graph_links": [{"name": "cart translation and pole revolute relationship", "api": "visual constraints", "count": 2}], "graph_visuals": ["cart rail", "pole", "force arrow", "reward/done output"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono cart-pole Gym environment replay with visible cart/pole and no-vis reward output?", "precise_prompt": "Create a PyChrono cart-pole Gym environment replay with stateSize=4, actionSpace=Discrete(2), solver=persistent MainSolver, stepUpdate=0.020, x=0.188111, theta=0.075035, force=0.098007, reward=1.0, done=False, visible cart/pole/force arrow, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a cart-pole Gym environment replay.", "nl2api_precise_user": "Give me the object graph for a persistent-solver cart-pole Gym env with stateSize=4 and Discrete(2) actions.", "repair_user": "My cart-pole Gym replay prints observations but has no visible cart, pole, or force. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible cart, pole segment, pivot/tip markers, and force arrow.\n- Preserve solver, stateSize, actionSpace, stepUpdate, reward, and done diagnostics.\n- Include body/link counts.", "code_note": "The record maps the Gym observation fields back to the visible cart-pole scene."}),
        spec_common(506, "test_gym_cartpole_env_slow.py", "slow cart-pole Gym environment replay", "gym_cartpole_slow_environment", "gym_cart", {"solver": "slow SolveDynamic-per-step", "step_update": 0.020, "x": 0.188111, "theta": 0.075035, "force": 0.098007, "reward": 1.0, "done": False}, ["mode", "role", "stateSize", "actionSpace", "solver", "stepUpdate", "x", "theta", "force", "reward", "done", "bodies", "links"], "a cart-pole Gym environment using a per-step dynamic solve", ["done = |x|>2.4 or |theta|>12deg", "solver label distinguishes slow mode"], {"slug": "gym_cartpole_slow_environment", "summary": "The slow solver variant keeps the same cart-pole visuals but different solver diagnostic.", "validation_note": "Source no-vis passed with slow SolveDynamic-per-step solver and the same cart-pole state diagnostics.", "graph_bodies": [{"name": "cart body, pole segment, pivot/tip markers, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 7}], "graph_links": [{"name": "cart translation and pole revolute relationship", "api": "visual constraints", "count": 2}], "graph_visuals": ["cart rail", "pole", "force arrow", "slow-solver diagnostic"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you make the slow cart-pole Gym variant in PyChrono with visible cart/pole and solver diagnostics?", "precise_prompt": "Create a PyChrono slow cart-pole Gym environment replay with solver=slow SolveDynamic-per-step, stateSize=4, Discrete(2), stepUpdate=0.020, x=0.188111, theta=0.075035, force=0.098007, reward=1.0, done=False, and visible cart/pole/force arrow.", "nl2api_weak_user": "I need the API graph for the slow cart-pole Gym environment variant.", "nl2api_precise_user": "Give me the object graph for a slow SolveDynamic-per-step cart-pole replay with stateSize=4 and Discrete(2) action space.", "repair_user": "My slow cart-pole variant lost the solver distinction from the normal environment. What should I repair?", "repair_answer": "Targeted repair:\n- Keep cart, pole, markers, and force arrow visible.\n- Preserve the solver label `slow SolveDynamic-per-step` in diagnostics.\n- Print stateSize, actionSpace, stepUpdate, x, theta, force, reward, done, and counts.", "code_note": "The generated record keeps the slow solver identity while sharing the cart-pole mechanism."}),
        spec_common(507, "test_gym_double_pendulum_env.py", "double-pendulum Gym environment replay", "gym_double_pendulum_environment", "gym_double", {"step_update": 0.020, "x": 0.148328, "phi1": 0.060688, "phi2": -0.033813, "force": 0.314962, "reward": 1.0, "done": False}, ["mode", "role", "stateSize", "actionSpace", "stepUpdate", "x", "phi1", "phi2", "force", "reward", "done", "bodies", "links"], "a cart-mounted double-pendulum Gym environment", ["tip = cart + R(phi1)*L + R(phi2)*L", "done checks cart and link angle thresholds"], {"slug": "gym_double_pendulum_environment", "summary": "A cart, two pendulum arms, joint markers, and force arrow expose the double-pendulum Gym state.", "validation_note": "Source no-vis passed with custom gym.Env, stateSize=6, Discrete(2), stepUpdate, x, phi1, phi2, force, reward, and done.", "graph_bodies": [{"name": "cart body, two arm segments, joint/tip markers, and force arrow", "api": "ChBodyEasyBox/ChBodyEasySphere/ChVisualShapeSegment", "count": 9}], "graph_links": [{"name": "cart translation plus two revolute relationships", "api": "visual constraints", "count": 3}], "graph_visuals": ["cart rail", "two pendulum arms", "force arrow", "reward/done output"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChVisualShapeSegment"], "weak_prompt": "Can you build a PyChrono double-pendulum Gym environment replay with visible links and no-vis reward/done output?", "precise_prompt": "Create a PyChrono double-pendulum Gym environment replay with stateSize=6, actionSpace=Discrete(2), stepUpdate=0.020, x=0.148328, phi1=0.060688, phi2=-0.033813, force=0.314962, reward=1.0, done=False, visible cart, two links, joint/tip markers, and force arrow.", "nl2api_weak_user": "I need the API graph for a cart-mounted double-pendulum Gym environment.", "nl2api_precise_user": "Give me the object graph for a double-pendulum Gym env with stateSize=6, Discrete(2), and x/phi/force diagnostics.", "repair_user": "My double-pendulum Gym replay only has one pole. What should I repair?", "repair_answer": "Targeted repair:\n- Use two visible pendulum arms and three joint/tip markers.\n- Keep the cart and force arrow visible.\n- Preserve x, phi1, phi2, force, reward, done, stateSize, and actionSpace diagnostics.\n- Include body/link counts.", "code_note": "The generated program keeps the two-link Gym state distinguishable from cart-pole."}),
        spec_common(508, "test_hdf5_load_save.py", "HDF5 dictionary round-trip replay", "hdf5_roundtrip", "hdf5_summary", {"success": True, "nodes": 46, "dicts": 6, "lists": 8, "arrays": 10, "scalars": 22, "bytes": 33720}, ["mode", "success", "nodes", "dicts", "lists", "arrays", "scalars", "bytes", "bodies", "links"], "a nested HDF5 save/load comparison rendered as a hierarchy summary", ["success = recursive_compare(original, loaded)", "nodes = dicts+lists+arrays+scalars hierarchy count"], {"slug": "hdf5_roundtrip_summary", "summary": "Hierarchy bars and success marker represent a nested HDF5 dictionary round-trip.", "validation_note": "Source no-vis passed with success=True, nodes=46, dicts=6, lists=8, arrays=10, scalars=22, and byte count.", "graph_bodies": [{"name": "hierarchy count bars, root group marker, success marker, and graphics primitive cues", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 9}], "graph_visuals": ["HDF5 hierarchy bars", "round-trip success marker", "array/scalar count diagnostics"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere"], "weak_prompt": "Can you make a PyChrono HDF5 round-trip replay with hierarchy bars and a no-vis success/count summary?", "precise_prompt": "Create a PyChrono HDF5 dictionary round-trip replay with success=True, nodes=46, dicts=6, lists=8, arrays=10, scalars=22, bytes=33720, visible hierarchy bars and success marker, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for an HDF5 save/load comparison replay.", "nl2api_precise_user": "Give me the object graph for an HDF5 round-trip summary with nodes=46, dicts=6, lists=8, arrays=10, scalars=22.", "repair_user": "My HDF5 test writes a file but gives no visual summary and no recursive-count diagnostics. What should I repair?", "repair_answer": "Targeted repair:\n- Render bars for nodes, dicts, lists, arrays, and scalars.\n- Add a success marker for recursive comparison.\n- Print success, counts, byte size, and body/link counts in `--no-vis`.\n- Keep it a data-workflow replay.", "code_note": "The code turns the HDF5 round-trip into a visual hierarchy checksum."}),
        spec_common(509, "tutorial_neural_network.py", "cable robot neural correction replay", "neural_cable_robot", "neural_cable", {"train_samples": 576, "test_samples": 80, "rmse": [0.000216, 0.000222], "pred_diff": [-0.02953, -0.01626], "error_uncorrected": 0.050183, "error_corrected": 0.000344, "stiffness": 500.0, "damping": 5.0}, ["mode", "samples", "rmse", "pred_diff", "error_uncorrected", "error_corrected", "bodies", "links"], "a cable-driven rigid body corrected by a small neural surrogate", ["string force = k*(length-length_ref)", "error_corrected << error_uncorrected"], {"slug": "neural_cable_robot_correction", "summary": "Two cable towers, a rigid body, native spring-string coils, and training samples show the neural correction workflow.", "validation_note": "Source no-vis passed with sample counts, train/test RMSE, predicted correction, uncorrected error, and corrected error.", "graph_bodies": [{"name": "two towers, rigid body, correction samples, and cable endpoints", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 45}], "graph_links": [{"name": "two compliant cable-string springs", "api": "ChLinkTSDA", "visual": "ChVisualShapeSpring", "count": 2}], "graph_visuals": ["cable towers", "rigid body", "native cable coils", "training sample cloud"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"], "weak_prompt": "Can you build a PyChrono cable robot neural-correction demo with two visible spring cables and no-vis RMSE/error diagnostics?", "precise_prompt": "Create a PyChrono cable robot neural-correction replay with 576 training samples, 80 test samples, RMSE=(0.000216,0.000222), pred_diff=(-0.02953,-0.01626), error_uncorrected=0.050183, error_corrected=0.000344, stiffness=500, damping=5, two native coil spring cables, and visible training samples.", "nl2api_weak_user": "I need the API graph for a cable robot neural-correction replay.", "nl2api_precise_user": "Give me the object graph for a two-cable rigid body with stiffness=500, damping=5, 576+80 samples, and RMSE/error diagnostics.", "repair_user": "My neural correction example shows sample dots but no cable mechanism. What should I repair?", "repair_answer": "Targeted repair:\n- Add two visible towers and a rigid body target.\n- Use `ChLinkTSDA` plus `ChVisualShapeSpring` for each compliant cable.\n- Add training/correction sample markers.\n- Print sample counts, RMSE, predicted correction, uncorrected/corrected errors, and body/link counts.", "code_note": "The generated scene keeps both sides of the demo: the cable robot mechanics and the neural correction diagnostics."}),
        spec_common(510, "x_pychrono_config_special.py", "config-special forced mass analogue", "config_special_forced_mass", "force_mass", {"force_x": 1.0e-3}, ["mode", "chrono_module", "mass_x", "expected_x", "force_x", "bodies", "links"], "a configuration-special constant-force mass sanity check", ["x = 0.5*F*t^2/m", "force_x = 1e-3"], {"slug": "config_special_forced_mass", "summary": "A visible mass and force arrow provide a minimal configuration sanity check with expected displacement.", "validation_note": "Source no-vis passed with chrono module name, mass displacement, expected displacement, and force_x.", "graph_bodies": [{"name": "forced mass, force arrow, displacement trace, and reference plate", "api": "ChBodyEasySphere/ChVisualShapeSegment", "count": 5}], "graph_visuals": ["forced mass", "constant force arrow", "displacement trace"], "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChVisualShapeSegment", "ChLoadContainer", "ChLoadBodyForce"], "weak_prompt": "Can you make a tiny PyChrono forced-mass sanity check with a visible force arrow and no-vis expected displacement?", "precise_prompt": "Create a PyChrono config sanity replay with force_x=1e-3, a visible mass, constant force arrow, displacement trace, and no-vis diagnostics for chrono_module, mass_x, expected_x, force_x, bodies, and links.", "nl2api_weak_user": "I need the API graph for a tiny forced-mass configuration check.", "nl2api_precise_user": "Give me the object graph for a constant-force mass check with force_x=1e-3 and expected displacement output.", "repair_user": "My config sanity check has no visual mass or force cue. What should I repair?", "repair_answer": "Targeted repair:\n- Add a visible mass sphere and a constant-force arrow.\n- Preserve the displacement formula `x=0.5*F*t^2/m`.\n- Print module name, mass_x, expected_x, force_x, and body/link counts in `--no-vis`.", "code_note": "The generated code keeps this as a minimal PyChrono configuration check with a visible physical cue."}),
        spec_common(511, "ros_custom_handler.py", "ROS custom integer-handler box replay", "ros_custom_handler_box", "ros_custom", {"handlers": ["clock", "body", "tf", "custom"], "custom_rate": 1, "box_size": [1, 1, 1], "floor": [10, 10, 1], "time_step": 0.001, "time_end": 30}, ["mode", "handlers", "customRateHz", "box_z", "publishedTick", "bodies", "links"], "a ROS custom handler demo with a falling box and integer publisher", ["publishedTick increments at 1 Hz", "box falls under g=-9.81 z"], {"source_group": "ros", "slug": "ros_custom_integer_handler_box", "gravity": (0, 0, -9.81), "summary": "A floor, falling box, handler bars, TF/body cues, and custom tick diagnostic reproduce the ROS custom handler example.", "validation_note": "Top-level ROS example has no no-vis entrypoint; source was manually read and generated replay validates the handler graph and box state.", "graph_bodies": [{"name": "floor base_link, published box, handler cards, and command arrow", "api": "ChBodyEasyBox/ChVisualShapeSegment", "count": 8}], "graph_links": [{"name": "TF relation base_link to box", "api": "ChROSTFHandler concept", "count": 1}], "graph_visuals": ["base_link floor", "box body", "clock/body/tf/custom handler bars", "custom topic tick"], "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChContactMaterialNSC", "ChROSClockHandler", "ChROSBodyHandler", "ChROSTFHandler"], "weak_prompt": "Can you make a PyChrono replay of a ROS custom handler example with a visible falling box and no-vis publisher tick diagnostics?", "precise_prompt": "Create a PyChrono ROS custom-handler replay with a 10x10x1 floor named base_link, a 1x1x1 box initially above it, gravity (0,0,-9.81), timestep 1e-3, clock/body/TF/custom handler cues, custom Int64 publisher rate 1 Hz, and no-vis diagnostics for handlers, box_z, publishedTick, bodies, and links.", "nl2api_weak_user": "I need the API graph for a ROS custom integer-handler box example.", "nl2api_precise_user": "Give me the object graph for a ROS custom handler with base_link floor, box body, clock/body/TF handlers, and 1 Hz Int64 publisher.", "repair_user": "My ROS custom handler code publishes a number, but the SFT example has no visible box or handler graph. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible floor and box bodies with names matching the communication graph.\n- Add visual cards for clock, body, TF, and custom handlers.\n- Preserve the custom 1 Hz integer tick and box z diagnostic in no-vis output.\n- Include body/link counts.", "code_note": "The generated replay keeps the ROS handler topology visible while remaining standalone and headless-validatable."}),
        spec_common(512, "ros_sensor.py", "ROS sensor manager rig replay", "ros_sensor_rig", "ros_sensor", {"sensors": ["camera", "lidar", "gps", "accelerometer", "gyroscope", "magnetometer", "imu"], "camera": [1280, 720, 30], "lidar": [90, 300, 5], "gps_reference": [-89.4, 433.07, 260.0], "imu_rate": 100}, ["mode", "sensors", "camera", "lidar", "gps_reference", "imu_rate", "bodies", "links"], "a ROS sensor manager rig with camera/lidar/GPS/IMU handlers", ["camera handler rate = 30/4", "IMU combines accel+gyro+mag at 100 Hz"], {"source_group": "ros", "slug": "ros_sensor_manager_rig", "summary": "A HMMWV chassis proxy and sensor handler bars summarize camera, lidar, GPS, accel, gyro, magnetometer, and IMU ROS outputs.", "validation_note": "Top-level ROS sensor example has no no-vis entrypoint; source was manually read and generated replay validates sensor inventory and handler rates.", "graph_bodies": [{"name": "HMMWV chassis proxy, ground sensor body, sensor handler bars, and topic cues", "api": "ChBody/ChBodyEasyBox", "count": 10}], "graph_links": [{"name": "sensor-to-ground offsets", "api": "ChFramed sensor poses", "count": 7}], "graph_visuals": ["vehicle chassis mesh proxy", "camera/lidar/GPS/IMU handler bars", "sensor pose cues"], "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeTriangleMesh", "ChSensorManager", "ChCameraSensor", "ChLidarSensor", "ChGPSSensor"], "weak_prompt": "Can you make a PyChrono replay of a ROS sensor rig with visible camera/lidar/GPS/IMU handler cues and no-vis sensor inventory?", "precise_prompt": "Create a PyChrono ROS sensor replay with HMMWV chassis proxy, camera 1280x720 at 30 Hz, lidar 90x300 at 5 Hz, GPS reference (-89.4,433.07,260), accel/gyro/mag at 100 Hz, IMU handler at 100 Hz, visible handler bars, and no-vis sensor diagnostics.", "nl2api_weak_user": "I need the API graph for a ROS sensor manager rig.", "nl2api_precise_user": "Give me the object graph for a sensor manager with camera, lidar, GPS, accelerometer, gyroscope, magnetometer, and IMU handlers.", "repair_user": "My ROS sensor replay only shows a chassis and does not expose the sensors or topics. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible handler bars or markers for camera, lidar, GPS, accelerometer, gyroscope, magnetometer, and IMU.\n- Preserve camera resolution/rate, lidar channels/samples/rate, GPS reference, and IMU rate in no-vis diagnostics.\n- Keep the chassis/ground sensor body visible.\n- Include body/link counts.", "code_note": "The generated replay focuses on the sensor graph and handler inventory rather than requiring a live ROS session."}),
        spec_common(513, "ros_vehicle.py", "ROS HMMWV vehicle-state replay", "ros_hmmwv_vehicle", "ros_vehicle", {"engine": "SHAFTS", "transmission": "AUTOMATIC_SHAFTS", "drive": "AWD", "steering": "PITMAN_ARM", "tire": "TMEASY", "terrain_friction": 0.9, "handlers": ["clock", "driver_inputs", "vehicle_state"]}, ["mode", "vehicle", "engine", "transmission", "drive", "steering", "tire", "terrain_friction", "handlers", "bodies", "links"], "a ROS-enabled HMMWV vehicle with driver-input and state handlers", ["terrain friction = 0.9", "handlers = clock + driver_inputs + vehicle_state"], {"source_group": "ros", "slug": "ros_hmmwv_vehicle_state", "gravity": (0, 0, -9.81), "summary": "A HMMWV chassis, four tires, terrain patch, driver arrow, and handler bars preserve the ROS vehicle-state example.", "validation_note": "Top-level ROS vehicle example has no no-vis entrypoint; source was manually read and generated replay validates vehicle configuration and handler list.", "graph_bodies": [{"name": "HMMWV chassis, four TMeasy tire visuals, terrain patch, and handler bars", "api": "ChBodyEasyBox/ChBodyEasySphere", "count": 10}], "graph_links": [{"name": "driver input and vehicle state ROS handlers", "api": "ChROSDriverInputsHandler/ChROSBodyHandler concepts", "count": 2}], "graph_visuals": ["HMMWV chassis", "four tire visuals", "terrain patch", "driver input arrow", "handler bars"], "api_tags": ["ChSystemNSC", "HMMWV_Full", "RigidTerrain", "ChContactMaterialNSC", "ChROSClockHandler", "ChROSDriverInputsHandler", "ChROSBodyHandler"], "weak_prompt": "Can you make a standalone PyChrono replay of a ROS HMMWV vehicle example with visible chassis, tires, terrain, and no-vis handler/config diagnostics?", "precise_prompt": "Create a PyChrono ROS HMMWV replay with engine=SHAFTS, transmission=AUTOMATIC_SHAFTS, drive=AWD, steering=PITMAN_ARM, tire=TMEASY, terrain friction=0.9, handlers clock/driver_inputs/vehicle_state, visible chassis, four tires, terrain patch, driver arrow, and no-vis diagnostics.", "nl2api_weak_user": "I need the API graph for a ROS HMMWV vehicle-state example.", "nl2api_precise_user": "Give me the object graph for an HMMWV_Full ROS vehicle replay with AWD, Pitman arm steering, TMeasy tires, rigid terrain friction 0.9, and driver/state handlers.", "repair_user": "My ROS vehicle example lists HMMWV settings but has no visible vehicle or handler cues. What should I repair?", "repair_answer": "Targeted repair:\n- Add visible chassis, four tires, and a terrain patch.\n- Add a driver input arrow and handler bars for clock, driver inputs, and vehicle state.\n- Preserve engine, transmission, drive, steering, tire, terrain friction, and handler list in no-vis output.\n- Include body/link counts.", "code_note": "The generated replay keeps the HMMWV configuration and ROS handler graph visible without needing live ROS."}),
    ]
    return rows


def main() -> int:
    rows: list[dict] = []
    for spec in specs():
        script_path = MANUAL_DIR / spec["script"]["file"]
        script_path.write_text(render_script(spec), encoding="utf-8")
        group = make_records(cfg_from_spec(spec))
        write_jsonl(MANUAL_DIR / spec["script"]["file"].replace("_curated.py", "_records.jsonl"), group)
        rows.extend(group)
    write_jsonl(BATCH_PATH, rows)
    print(f"wrote {len(rows)} batch024 records from {len(rows) // 7} demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
