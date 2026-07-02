import argparse
import math
import sys
from pathlib import Path

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from cross_visual_common import (  # noqa: E402
    MutableSegment,
    add,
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
END_TIME = 2.6
THIGH = 0.39
SHIN = 0.39
UPPER_ARM = 0.24
FOREARM = 0.22
CYCLE = 0.90


def solve_two_link(root, target, l1, l2, bend_sign):
    dx = target.x - root.x
    dz = target.z - root.z
    d = clamp(math.sqrt(dx * dx + dz * dz), 0.06, l1 + l2 - 1.0e-4)
    ux = dx / d
    uz = dz / d
    a = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    base = vec(root.x + a * ux, root.y, root.z + a * uz)
    return vec(base.x + bend_sign * (-uz) * h, root.y, base.z + bend_sign * ux * h)


def body_state(time):
    phase = (time / CYCLE) % 1.0
    return {
        "phase": phase,
        "pelvis": vec(-0.28 + 0.18 * time, 0.0, 0.88 + 0.018 * math.sin(2.0 * math.pi * phase)),
        "torso_pitch": 0.05 * math.sin(2.0 * math.pi * phase + 0.55),
    }


def foot_state(time, side):
    phase = (time / CYCLE + (0.0 if side == "left" else 0.5)) % 1.0
    stride_center = -0.28 + 0.18 * time
    y = 0.075 if side == "left" else -0.075
    if phase < 0.40:
        s = phase / 0.40
        x = stride_center - 0.12 + 0.24 * s
        z = 0.055 + 0.085 * math.sin(math.pi * s)
        swing = True
    else:
        s = (phase - 0.40) / 0.60
        x = stride_center + 0.12 - 0.24 * s
        z = 0.050
        swing = False
    return vec(x, y, z), swing, phase


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))
    add_checker_ground(system, "humanoid balance ground", -0.58, 0.58, -0.44, 0.44, 0.0, 0.16)

    pelvis = make_box(system, "humanoid pelvis", (0.24, 0.18, 0.12), vec(0, 0, 0.86), color(0.12, 0.32, 0.78))
    torso = make_box(system, "humanoid torso", (0.28, 0.18, 0.36), vec(0, 0, 1.10), color(0.16, 0.55, 0.30))
    head = make_sphere(system, "humanoid head", 0.095, vec(0, 0, 1.36), color(0.88, 0.78, 0.62))
    items = {"pelvis": pelvis, "torso": torso, "head": head}

    for side in ("left", "right"):
        y = 0.075 if side == "left" else -0.075
        items[f"{side}_hip"] = make_sphere(system, f"{side} hip", 0.030, vec(0, y, 0), color(0.95, 0.66, 0.08))
        items[f"{side}_knee"] = make_sphere(system, f"{side} knee", 0.028, vec(0, y, 0), color(0.92, 0.38, 0.06))
        items[f"{side}_ankle"] = make_sphere(system, f"{side} ankle", 0.026, vec(0, y, 0), color(0.78, 0.06, 0.05))
        items[f"{side}_foot"] = make_box(system, f"{side} foot", (0.18, 0.07, 0.035), vec(0, y, 0.05), color(0.05, 0.05, 0.055))
        items[f"{side}_thigh"] = make_box(system, f"{side} thigh", (0.040, 0.040, THIGH), vec(0, y, 0), color(0.15, 0.30, 0.78))
        items[f"{side}_shin"] = make_box(system, f"{side} shin", (0.035, 0.035, SHIN), vec(0, y, 0), color(0.82, 0.82, 0.78))
        items[f"{side}_upper_arm"] = make_box(system, f"{side} upper arm", (0.032, 0.032, UPPER_ARM), vec(0, y, 0), color(0.93, 0.52, 0.08))
        items[f"{side}_forearm"] = make_box(system, f"{side} forearm", (0.030, 0.030, FOREARM), vec(0, y, 0), color(0.93, 0.72, 0.18))
        items[f"{side}_hand"] = make_sphere(system, f"{side} hand", 0.028, vec(0, y, 0), color(0.08, 0.08, 0.09))
    items["com_trace"] = MutableSegment(system, "humanoid COM projection", color(0.03, 0.03, 0.035), 3)
    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = body_state(system.GetChTime())
    pelvis_center = state["pelvis"]
    torso_center = add(pelvis_center, vec(0.0, 0.0, 0.27))
    rot = chrono.QuatFromAngleY(state["torso_pitch"])
    items["pelvis"].SetPos(pelvis_center)
    items["torso"].SetPos(torso_center)
    items["torso"].SetRot(rot)
    items["head"].SetPos(add(torso_center, rot.Rotate(vec(0.0, 0.0, 0.29))))

    for side in ("left", "right"):
        y = 0.075 if side == "left" else -0.075
        hip = add(pelvis_center, vec(0.0, y, -0.04))
        foot, swing, phase = foot_state(system.GetChTime(), side)
        ankle = vec(foot.x, y, foot.z + 0.035)
        knee = solve_two_link(hip, ankle, THIGH, SHIN, 1.0)
        shoulder = add(torso_center, rot.Rotate(vec(0.01, y * 1.15, 0.13)))
        arm_phase = math.sin(2.0 * math.pi * (phase + 0.5))
        hand = vec(shoulder.x - 0.12 * arm_phase, y * 1.30, shoulder.z - 0.34)
        elbow = solve_two_link(shoulder, hand, UPPER_ARM, FOREARM, -1.0)

        for key, point in ((f"{side}_hip", hip), (f"{side}_knee", knee), (f"{side}_ankle", ankle), (f"{side}_hand", hand)):
            items[key].SetPos(point)
            items[key].UpdateVisualModel()
        items[f"{side}_foot"].SetPos(foot)
        items[f"{side}_foot"].SetRot(chrono.QuatFromAngleY(0.10 * math.sin(2.0 * math.pi * phase)))
        items[f"{side}_foot"].UpdateVisualModel()
        set_rod_between(items[f"{side}_thigh"], hip, knee)
        set_rod_between(items[f"{side}_shin"], knee, ankle)
        set_rod_between(items[f"{side}_upper_arm"], shoulder, elbow)
        set_rod_between(items[f"{side}_forearm"], elbow, hand)

    items["com_trace"].update(vec(pelvis_center.x, 0.0, 0.012), pelvis_center)
    for key in ("pelvis", "torso", "head"):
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
    left_foot, left_swing, _ = foot_state(system.GetChTime(), "left")
    right_foot, right_swing, _ = foot_state(system.GetChTime(), "right")
    stance = "right" if left_swing else "left"
    if left_swing and right_swing:
        stance = "double"
    print(
        f"t={system.GetChTime():6.3f}  pelvis_x={state['pelvis'].x:+.4f}  "
        f"pelvis_z={state['pelvis'].z:+.4f}  phase={state['phase']:.3f}  "
        f"stance={stance}  foot_z=({left_foot.z:.4f},{right_foot.z:.4f})"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: humanoid balance walk",
        update_visuals,
        duration,
        step,
        vec(1.35, -2.85, 1.45),
        vec(0.0, 0.0, 0.70),
        print_state,
        log_interval=0.45,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: humanoid balance walk -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
