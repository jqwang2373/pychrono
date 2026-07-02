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
    color,
    make_box,
    make_sphere,
    run_irrlicht,
    set_rod_between,
    vec,
)


STEP = 1.0e-3
END_TIME = 2.4
THIGH_LENGTH = 0.43
SHIN_LENGTH = 0.42


def state_at(time):
    phase = 2.0 * math.pi * time / 0.82
    forward = 0.22 * time + 0.035 * math.sin(phase)
    torso_height = 1.05 + 0.045 * math.sin(phase + 0.65)
    torso_pitch = 0.08 * math.sin(phase + 0.30)
    hip_angle = -0.22 + 0.42 * math.sin(phase + 0.15)
    knee_angle = 0.55 + 0.35 * math.sin(phase + 1.35)

    hip = vec(forward, 0.0, torso_height - 0.19)
    knee = add(hip, vec(THIGH_LENGTH * math.sin(hip_angle), 0.0, -THIGH_LENGTH * math.cos(hip_angle)))
    ankle_angle = hip_angle - knee_angle
    ankle = add(knee, vec(SHIN_LENGTH * math.sin(ankle_angle), 0.0, -SHIN_LENGTH * math.cos(ankle_angle)))
    foot_center = add(ankle, vec(0.11, 0.0, -0.035))
    contact_proxy = max(0.0, 0.085 - foot_center.z)
    return {
        "phase": phase,
        "forward": forward,
        "forward_speed": 0.22 + 0.035 * (2.0 * math.pi / 0.82) * math.cos(phase),
        "torso_height": torso_height,
        "torso_pitch": torso_pitch,
        "hip_angle": hip_angle,
        "knee_angle": knee_angle,
        "hip": hip,
        "knee": knee,
        "ankle": ankle,
        "foot_center": foot_center,
        "contact_proxy": contact_proxy,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    add_checker_ground(system, "MuJoCo-style hopper ground", -0.45, 1.25, -0.55, 0.55, 0.0, 0.20)
    torso = make_box(system, "hopper torso", (0.20, 0.18, 0.34), vec(0, 0, 1.0), color(0.16, 0.54, 0.30))
    thigh = make_box(system, "hopper thigh link", (0.050, 0.050, THIGH_LENGTH), vec(0, 0, 0), color(0.13, 0.30, 0.78))
    shin = make_box(system, "hopper shin link", (0.045, 0.045, SHIN_LENGTH), vec(0, 0, 0), color(0.78, 0.78, 0.76))
    foot = make_box(system, "hopper foot", (0.25, 0.11, 0.045), vec(0, 0, 0), color(0.88, 0.18, 0.12))
    for body in (torso, thigh, shin):
        add_axis_marker(body, 0.11)

    hip_marker = make_sphere(system, "hip joint marker", 0.040, vec(0, 0, 0), color(0.95, 0.70, 0.08))
    knee_marker = make_sphere(system, "knee joint marker", 0.036, vec(0, 0, 0), color(0.95, 0.45, 0.08))
    ankle_marker = make_sphere(system, "ankle joint marker", 0.032, vec(0, 0, 0), color(0.80, 0.09, 0.08))
    contact_marker = make_sphere(system, "foot contact proxy marker", 0.025, vec(0, 0, 0), color(0.02, 0.02, 0.024))
    force_arrow = MutableSegment(system, "ground reaction proxy", color(0.03, 0.03, 0.035), 5)
    body_trace = MutableSegment(system, "torso forward trace", color(0.04, 0.04, 0.045), 3)

    items = {
        "torso": torso,
        "thigh": thigh,
        "shin": shin,
        "foot": foot,
        "hip": hip_marker,
        "knee": knee_marker,
        "ankle": ankle_marker,
        "contact": contact_marker,
        "force_arrow": force_arrow,
        "body_trace": body_trace,
    }
    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = state_at(system.GetChTime())
    hip = state["hip"]
    knee = state["knee"]
    ankle = state["ankle"]
    foot_center = state["foot_center"]
    torso_center = vec(state["forward"], 0.0, state["torso_height"])

    items["torso"].SetPos(torso_center)
    items["torso"].SetRot(chrono.QuatFromAngleY(state["torso_pitch"]))
    set_rod_between(items["thigh"], hip, knee)
    set_rod_between(items["shin"], knee, ankle)
    items["foot"].SetPos(vec(foot_center.x, foot_center.y, max(0.045, foot_center.z)))
    items["foot"].SetRot(chrono.QuatFromAngleY(0.16 * math.sin(state["phase"] - 0.6)))

    items["hip"].SetPos(hip)
    items["knee"].SetPos(knee)
    items["ankle"].SetPos(ankle)
    contact = vec(foot_center.x, 0.0, 0.020)
    items["contact"].SetPos(contact)
    items["force_arrow"].update(contact, vec(contact.x, contact.y, contact.z + 1.6 * state["contact_proxy"]))
    items["body_trace"].update(vec(0.0, 0.0, 0.020), vec(state["forward"], 0.0, 0.020))

    for key in ("torso", "foot", "hip", "knee", "ankle", "contact"):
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
    print(
        f"t={system.GetChTime():6.3f}  body_z={state['torso_height']:+.4f}  "
        f"vx={state['forward_speed']:+.4f}  hip={state['hip_angle']:+.4f}  "
        f"knee={state['knee_angle']:+.4f}  contact_proxy={state['contact_proxy']:.5f}"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: MuJoCo-style hopper balance",
        update_visuals,
        duration,
        step,
        vec(1.90, -3.25, 1.45),
        vec(0.35, 0.0, 0.56),
        print_state,
        log_interval=0.45,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: MuJoCo-style hopper balance -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
