import argparse
import math
import sys
from pathlib import Path

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from cross_visual_common import (  # noqa: E402
    MutableSegment,
    add_axis_marker,
    add_checker_ground,
    clamp,
    color,
    distance,
    make_box,
    make_cylinder,
    make_sphere,
    run_irrlicht,
    set_rod_between,
    smoothstep,
    vec,
)


STEP = 1.0e-3
END_TIME = 2.6
L1 = 0.55
L2 = 0.47
SHOULDER = vec(0.03, 0.0, 0.46)
PICK = vec(0.50, 0.0, 0.135)
PLACE = vec(0.88, 0.0, 0.135)
LIFT_Z = 0.68


def bezier(a, b, c, s):
    u = 1.0 - s
    return vec(
        u * u * a.x + 2.0 * u * s * b.x + s * s * c.x,
        u * u * a.y + 2.0 * u * s * b.y + s * s * c.y,
        u * u * a.z + 2.0 * u * s * b.z + s * s * c.z,
    )


def gripper_target(time):
    if time < 0.45:
        s = smoothstep(time / 0.45)
        return bezier(vec(0.40, 0.0, 0.62), vec(0.48, 0.0, 0.44), vec(PICK.x, 0.0, 0.24), s)
    if time < 0.72:
        s = smoothstep((time - 0.45) / 0.27)
        return vec(PICK.x, 0.0, 0.24 + (0.05 - 0.24) * s)
    if time < 1.08:
        s = smoothstep((time - 0.72) / 0.36)
        return vec(PICK.x, 0.0, 0.05 + (LIFT_Z - 0.05) * s)
    if time < 1.70:
        s = smoothstep((time - 1.08) / 0.62)
        return bezier(vec(PICK.x, 0.0, LIFT_Z), vec(0.67, 0.0, 0.83), vec(PLACE.x, 0.0, LIFT_Z), s)
    if time < 2.05:
        s = smoothstep((time - 1.70) / 0.35)
        return vec(PLACE.x, 0.0, LIFT_Z + (0.055 - LIFT_Z) * s)
    s = smoothstep((time - 2.05) / 0.45)
    return vec(PLACE.x - 0.06 * s, 0.0, 0.055 + (0.46 - 0.055) * s)


def two_link_ik(target):
    dx = target.x - SHOULDER.x
    dz = target.z - SHOULDER.z
    r2 = dx * dx + dz * dz
    r = math.sqrt(max(r2, 1.0e-12))
    cos_elbow = clamp((r2 - L1 * L1 - L2 * L2) / (2.0 * L1 * L2), -0.94, 0.94)
    elbow = math.acos(cos_elbow)
    phi = math.atan2(dz, dx)
    psi = math.atan2(L2 * math.sin(elbow), L1 + L2 * math.cos(elbow))
    shoulder_angle = phi + psi
    forearm_angle = shoulder_angle - elbow
    elbow_pos = vec(
        SHOULDER.x + L1 * math.cos(shoulder_angle),
        0.0,
        SHOULDER.z + L1 * math.sin(shoulder_angle),
    )
    wrist_pos = vec(
        elbow_pos.x + L2 * math.cos(forearm_angle),
        0.0,
        elbow_pos.z + L2 * math.sin(forearm_angle),
    )
    return shoulder_angle, forearm_angle, elbow_pos, wrist_pos


def cube_position(time, gripper):
    if 0.62 <= time <= 1.95:
        return vec(gripper.x, 0.0, gripper.z - 0.070)
    if time > 1.95:
        return vec(PLACE.x, 0.0, 0.055)
    return vec(PICK.x, 0.0, 0.055)


def state_at(time):
    target = gripper_target(time)
    shoulder_angle, forearm_angle, elbow_pos, wrist_pos = two_link_ik(target)
    wrist_pitch = -0.28 + 0.18 * math.sin(2.2 * time)
    ee = vec(wrist_pos.x + 0.075 * math.cos(wrist_pitch), 0.0, wrist_pos.z + 0.075 * math.sin(wrist_pitch))
    cube = cube_position(time, ee)
    active_target = PLACE if time >= 1.35 else PICK
    gripper_closed = 0.62 <= time <= 1.95
    return {
        "target": target,
        "shoulder_angle": shoulder_angle,
        "forearm_angle": forearm_angle,
        "elbow": elbow_pos,
        "wrist": wrist_pos,
        "ee": ee,
        "cube": cube,
        "active_target": active_target,
        "target_error": distance(ee, active_target),
        "gripper_closed": gripper_closed,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    add_checker_ground(system, "PyBullet-style KUKA table", -0.20, 1.15, -0.62, 0.62, 0.0, 0.18)
    make_box(system, "work table top", (1.25, 0.78, 0.05), vec(0.52, 0.0, 0.055), color(0.68, 0.69, 0.66), opacity=0.80)
    make_box(system, "pick pad", (0.18, 0.18, 0.018), vec(PICK.x, 0.0, 0.095), color(0.10, 0.33, 0.82), opacity=0.75)
    make_box(system, "place pad", (0.18, 0.18, 0.018), vec(PLACE.x, 0.0, 0.095), color(0.10, 0.58, 0.22), opacity=0.75)

    base = make_cylinder(system, "KUKA-like pedestal", chrono.ChAxis_Z, 0.13, 0.20, vec(0.03, 0.0, 0.18), color(0.12, 0.12, 0.13))
    shoulder = make_sphere(system, "axis 1 shoulder marker", 0.055, SHOULDER, color(0.94, 0.61, 0.06))
    upper = make_box(system, "upper arm link", (0.055, 0.055, L1), vec(0, 0, 0), color(0.93, 0.49, 0.07))
    forearm = make_box(system, "forearm link", (0.050, 0.050, L2), vec(0, 0, 0), color(0.97, 0.74, 0.16))
    wrist_link = make_box(system, "short wrist link", (0.040, 0.040, 0.11), vec(0, 0, 0), color(0.16, 0.33, 0.78))
    left_finger = make_box(system, "left gripper finger", (0.030, 0.018, 0.13), vec(0, 0, 0), color(0.08, 0.08, 0.09))
    right_finger = make_box(system, "right gripper finger", (0.030, 0.018, 0.13), vec(0, 0, 0), color(0.08, 0.08, 0.09))
    cube = make_box(system, "pick cube", (0.095, 0.095, 0.095), vec(PICK.x, 0.0, 0.055), color(0.80, 0.08, 0.08))
    for body in (base, upper, forearm, wrist_link):
        add_axis_marker(body, 0.10)

    elbow_marker = make_sphere(system, "axis 3 elbow marker", 0.045, vec(0, 0, 0), color(0.96, 0.72, 0.08))
    wrist_marker = make_sphere(system, "axis 5 wrist marker", 0.038, vec(0, 0, 0), color(0.12, 0.32, 0.80))
    ee_marker = make_sphere(system, "tool center point marker", 0.024, vec(0, 0, 0), color(0.02, 0.02, 0.024))
    planned_path = MutableSegment(system, "pick to place planned path", color(0.03, 0.03, 0.035), 3)
    target_error = MutableSegment(system, "active target error vector", color(0.78, 0.06, 0.06), 4)

    items = {
        "shoulder": shoulder,
        "upper": upper,
        "forearm": forearm,
        "wrist_link": wrist_link,
        "left_finger": left_finger,
        "right_finger": right_finger,
        "cube": cube,
        "elbow": elbow_marker,
        "wrist": wrist_marker,
        "ee": ee_marker,
        "planned_path": planned_path,
        "target_error": target_error,
    }
    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = state_at(system.GetChTime())
    elbow = state["elbow"]
    wrist = state["wrist"]
    ee = state["ee"]
    cube = state["cube"]
    gap = 0.030 if state["gripper_closed"] else 0.066

    set_rod_between(items["upper"], SHOULDER, elbow)
    set_rod_between(items["forearm"], elbow, wrist)
    set_rod_between(items["wrist_link"], wrist, ee)
    items["elbow"].SetPos(elbow)
    items["wrist"].SetPos(wrist)
    items["ee"].SetPos(ee)
    items["cube"].SetPos(cube)

    for y, key in ((-gap, "left_finger"), (gap, "right_finger")):
        items[key].SetPos(vec(ee.x + 0.005, y, ee.z - 0.055))
        items[key].SetRot(chrono.QuatFromAngleY(math.pi / 2.0))
        items[key].UpdateVisualModel()

    items["planned_path"].update(vec(PICK.x, 0.0, LIFT_Z), vec(PLACE.x, 0.0, LIFT_Z))
    items["target_error"].update(ee, vec(state["active_target"].x, 0.0, state["active_target"].z + 0.060))
    for key in ("elbow", "wrist", "ee", "cube"):
        items[key].UpdateVisualModel()


def simulate(duration, step):
    system, items = build_system()
    while system.GetChTime() < duration:
        update_visuals(system)
        system.DoStepDynamics(step)
    update_visuals(system)
    return system, items


def print_state(system):
    state = state_at(system.GetChTime())
    ee = state["ee"]
    print(
        f"t={system.GetChTime():6.3f}  ee=({ee.x:+.4f},{ee.y:+.4f},{ee.z:+.4f})  "
        f"target_error={state['target_error']:.5f}  grasp={int(state['gripper_closed'])}  "
        f"joints=7"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: PyBullet-style KUKA pick-place",
        update_visuals,
        duration,
        step,
        vec(1.85, -2.80, 1.45),
        vec(0.52, 0.0, 0.42),
        print_state,
        log_interval=0.50,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: PyBullet-style KUKA pick-and-place -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
