import argparse
import math
import sys
from pathlib import Path

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from cross_visual_common import (  # noqa: E402
    MutableSegment,
    add,
    color,
    distance,
    make_box,
    make_cylinder,
    make_segment,
    make_sphere,
    run_irrlicht,
    vec,
)


STEP = 1.0e-3
END_TIME = 2.8
TARGET = vec(0.0, 0.0, 0.62)


def state_at(time):
    angle = 1.12 * time
    radius = 0.72
    center = vec(radius * math.cos(angle), radius * math.sin(angle), 0.86 + 0.06 * math.sin(1.7 * time))
    yaw = angle + math.pi
    rotor_speed = 420.0 + 38.0 * math.sin(4.0 * time)
    return {
        "center": center,
        "yaw": yaw,
        "target_distance": distance(center, TARGET),
        "rotor_speed": rotor_speed,
        "angle": angle,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    make_box(system, "inspection wall", (0.06, 0.80, 0.95), vec(0.0, 0.0, 0.47), color(0.70, 0.72, 0.72), opacity=0.45)
    make_segment(system, "wall scan vertical", vec(0.035, -0.36, 0.12), vec(0.035, -0.36, 0.84), color(0.05, 0.05, 0.055), 2)
    make_segment(system, "wall scan horizontal", vec(0.035, -0.36, 0.84), vec(0.035, 0.36, 0.84), color(0.05, 0.05, 0.055), 2)
    make_sphere(system, "inspection target", 0.055, TARGET, color(0.86, 0.08, 0.06))

    hub = make_box(system, "quadrotor hub", (0.16, 0.12, 0.055), vec(0, 0, 0), color(0.12, 0.32, 0.78))
    arm_x = make_box(system, "quadrotor x arm", (0.54, 0.030, 0.026), vec(0, 0, 0), color(0.06, 0.06, 0.07))
    arm_y = make_box(system, "quadrotor y arm", (0.030, 0.54, 0.026), vec(0, 0, 0), color(0.06, 0.06, 0.07))
    camera = make_box(system, "front camera pod", (0.060, 0.055, 0.045), vec(0, 0, 0), color(0.02, 0.02, 0.025))

    items = {"hub": hub, "arm_x": arm_x, "arm_y": arm_y, "camera": camera}
    for idx, local in enumerate((vec(0.30, 0.30, 0.0), vec(0.30, -0.30, 0.0), vec(-0.30, 0.30, 0.0), vec(-0.30, -0.30, 0.0))):
        items[f"rotor_{idx}"] = make_cylinder(system, f"rotor disk {idx}", chrono.ChAxis_Z, 0.075, 0.012, vec(0, 0, 0), color(0.04, 0.04, 0.045), opacity=0.72)
        items[f"rotor_local_{idx}"] = local
    items["scan_ray"] = MutableSegment(system, "camera scan ray", color(0.92, 0.72, 0.08), 4)
    items["flight_trace"] = MutableSegment(system, "flight path trace", color(0.03, 0.03, 0.035), 3)
    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = state_at(system.GetChTime())
    center = state["center"]
    yaw = state["yaw"]
    rot = chrono.QuatFromAngleZ(yaw)
    for key in ("hub", "arm_x", "arm_y"):
        items[key].SetPos(center)
        items[key].SetRot(rot)
        items[key].UpdateVisualModel()
    camera_pos = add(center, rot.Rotate(vec(0.12, 0.0, -0.035)))
    items["camera"].SetPos(camera_pos)
    items["camera"].SetRot(rot)
    items["camera"].UpdateVisualModel()

    rotor_spin = chrono.QuatFromAngleZ(0.10 * state["rotor_speed"] * system.GetChTime())
    for idx in range(4):
        local = items[f"rotor_local_{idx}"]
        items[f"rotor_{idx}"].SetPos(add(center, rot.Rotate(local)))
        items[f"rotor_{idx}"].SetRot(rot * rotor_spin)
        items[f"rotor_{idx}"].UpdateVisualModel()
    items["scan_ray"].update(camera_pos, TARGET)
    start = state_at(0.0)["center"]
    items["flight_trace"].update(start, center)


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        update_visuals(system)
        system.DoStepDynamics(step)
    update_visuals(system)
    return system, items


def print_state(system):
    state = state_at(system.GetChTime())
    center = state["center"]
    print(
        f"t={system.GetChTime():6.3f}  pos=({center.x:+.4f},{center.y:+.4f},{center.z:+.4f})  "
        f"yaw={state['yaw']:+.4f}  target_distance={state['target_distance']:.4f}  "
        f"rotor_speed_proxy={state['rotor_speed']:.2f}"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: quadrotor inspection replay",
        update_visuals,
        duration,
        step,
        vec(1.55, -2.85, 1.38),
        vec(0.15, 0.0, 0.55),
        print_state,
        log_interval=0.45,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: quadrotor inspection replay -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
