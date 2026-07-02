import argparse
import math
import sys
from pathlib import Path

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from cross_visual_common import (  # noqa: E402
    MutableSegment,
    add,
    add_axis_marker,
    add_checker_ground,
    clamp,
    color,
    make_box,
    make_sphere,
    run_irrlicht,
    set_rod_between,
    vec,
)


STEP = 1.0e-3
END_TIME = 2.8
CYCLE = 0.78
L_UPPER = 0.25
L_LOWER = 0.27

LEGS = {
    "front_left": (0.29, 0.145, 0.0),
    "front_right": (0.29, -0.145, 0.5),
    "rear_left": (-0.29, 0.145, 0.5),
    "rear_right": (-0.29, -0.145, 0.0),
}


def solve_leg_ik(hip, foot, bend_sign):
    dx = foot.x - hip.x
    dz = foot.z - hip.z
    d = clamp(math.sqrt(dx * dx + dz * dz), 0.06, L_UPPER + L_LOWER - 1.0e-4)
    ux = dx / d
    uz = dz / d
    a = (L_UPPER * L_UPPER - L_LOWER * L_LOWER + d * d) / (2.0 * d)
    h = math.sqrt(max(L_UPPER * L_UPPER - a * a, 0.0))
    base = vec(hip.x + a * ux, hip.y, hip.z + a * uz)
    return vec(base.x + bend_sign * (-uz) * h, hip.y, base.z + bend_sign * ux * h)


def leg_state(time, body, name):
    hip_x, hip_y, phase_offset = LEGS[name]
    phase = (time / CYCLE + phase_offset) % 1.0
    swing = phase < 0.42
    hip = add(body, vec(hip_x, hip_y, -0.07))
    if swing:
        s = phase / 0.42
        foot_x = hip.x - 0.13 + 0.26 * s
        foot_z = 0.045 + 0.12 * math.sin(math.pi * s)
    else:
        s = (phase - 0.42) / 0.58
        foot_x = hip.x + 0.13 - 0.26 * s
        foot_z = 0.042
    foot = vec(foot_x, hip_y, foot_z)
    knee = solve_leg_ik(hip, foot, 1.0 if hip_x > 0.0 else -1.0)
    return hip, knee, foot, swing, phase


def body_state(time):
    return {
        "center": vec(-0.36 + 0.22 * time, 0.0, 0.56 + 0.018 * math.sin(2.0 * math.pi * time / CYCLE)),
        "pitch": 0.045 * math.sin(2.0 * math.pi * time / CYCLE + 0.35),
        "phase": (time / CYCLE) % 1.0,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_checker_ground(system, "robot dog trot ground", -0.65, 0.65, -0.48, 0.48, 0.0, 0.16)

    torso = make_box(system, "robot dog torso", (0.62, 0.25, 0.18), vec(0, 0, 0.56), color(0.14, 0.55, 0.60))
    head = make_box(system, "robot dog sensor head", (0.16, 0.15, 0.12), vec(0, 0, 0.66), color(0.08, 0.08, 0.09))
    imu = make_box(system, "robot dog top imu", (0.09, 0.07, 0.04), vec(0, 0, 0.76), color(0.03, 0.03, 0.035))
    for body in (torso, head):
        add_axis_marker(body, 0.11)

    items = {"torso": torso, "head": head, "imu": imu}
    for leg_name in LEGS:
        items[f"{leg_name}_hip"] = make_sphere(system, f"{leg_name} hip marker", 0.034, vec(0, 0, 0), color(0.95, 0.66, 0.08))
        items[f"{leg_name}_knee"] = make_sphere(system, f"{leg_name} knee marker", 0.028, vec(0, 0, 0), color(0.92, 0.38, 0.06))
        items[f"{leg_name}_foot"] = make_sphere(system, f"{leg_name} foot contact", 0.038, vec(0, 0, 0), color(0.04, 0.04, 0.05))
        items[f"{leg_name}_upper"] = make_box(system, f"{leg_name} upper leg", (0.036, 0.036, L_UPPER), vec(0, 0, 0), color(0.12, 0.30, 0.80))
        items[f"{leg_name}_lower"] = make_box(system, f"{leg_name} lower leg", (0.032, 0.032, L_LOWER), vec(0, 0, 0), color(0.82, 0.82, 0.78))
        items[f"{leg_name}_trace"] = MutableSegment(system, f"{leg_name} stance trace", color(0.03, 0.03, 0.035), 2)

    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = body_state(system.GetChTime())
    center = state["center"]
    pitch = state["pitch"]
    rot = chrono.QuatFromAngleY(pitch)
    items["torso"].SetPos(center)
    items["torso"].SetRot(rot)
    items["head"].SetPos(add(center, rot.Rotate(vec(0.38, 0, 0.06))))
    items["head"].SetRot(rot)
    items["imu"].SetPos(add(center, rot.Rotate(vec(0.02, 0, 0.13))))
    items["imu"].SetRot(rot)

    for leg_name in LEGS:
        hip, knee, foot, swing, _ = leg_state(system.GetChTime(), center, leg_name)
        items[f"{leg_name}_hip"].SetPos(hip)
        items[f"{leg_name}_knee"].SetPos(knee)
        items[f"{leg_name}_foot"].SetPos(foot)
        set_rod_between(items[f"{leg_name}_upper"], hip, knee)
        set_rod_between(items[f"{leg_name}_lower"], knee, foot)
        items[f"{leg_name}_trace"].update(vec(foot.x, foot.y, 0.012), vec(foot.x, foot.y, max(0.012, foot.z)))
        for suffix in ("hip", "knee", "foot"):
            items[f"{leg_name}_{suffix}"].UpdateVisualModel()

    for key in ("torso", "head", "imu"):
        items[key].UpdateVisualModel()


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        update_visuals(system)
        system.DoStepDynamics(step)
    update_visuals(system)
    return system, items


def print_state(system):
    state = body_state(system.GetChTime())
    contacts = []
    clearance = []
    for leg_name in LEGS:
        _, _, foot, swing, _ = leg_state(system.GetChTime(), state["center"], leg_name)
        if not swing:
            contacts.append(leg_name)
        clearance.append(foot.z)
    print(
        f"t={system.GetChTime():6.3f}  body_x={state['center'].x:+.4f}  "
        f"body_z={state['center'].z:+.4f}  trot_phase={state['phase']:.3f}  "
        f"contacts={len(contacts)}  max_foot_clearance={max(clearance):.4f}"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: robot dog trot replay",
        update_visuals,
        duration,
        step,
        vec(1.35, -2.85, 1.22),
        vec(0.03, 0.0, 0.38),
        print_state,
        log_interval=0.45,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: quadruped robot-dog trot replay -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
