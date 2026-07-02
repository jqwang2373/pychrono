import argparse
import math
import sys
from pathlib import Path

import pychrono.core as chrono

sys.path.append(str(Path(__file__).resolve().parent))
from cross_visual_common import (  # noqa: E402
    MutableSegment,
    add_checker_ground,
    color,
    make_box,
    make_cylinder,
    make_segment,
    make_sphere,
    run_irrlicht,
    set_rod_between,
    smoothstep,
    vec,
)


STEP = 1.0e-3
END_TIME = 2.2
POLE_LENGTH = 0.92
PIVOT_HEIGHT = 0.46
TRACK_HALF = 1.35


def swing_progress(time):
    return smoothstep((time - 0.18) / 1.35)


def cart_position(time):
    return 0.50 * math.sin(2.35 * time) * (1.0 - 0.28 * swing_progress(time))


def pole_angle(time):
    swing = swing_progress(time)
    trim = 0.12 * math.sin(8.5 * time) * swing
    return math.pi * (1.0 - swing) + trim


def pole_rate(time):
    eps = 1.0e-4
    return (pole_angle(time + eps) - pole_angle(max(0.0, time - eps))) / (2.0 * eps)


def state_at(time):
    cart_x = cart_position(time)
    theta = pole_angle(time)
    pivot = vec(cart_x, 0.0, PIVOT_HEIGHT)
    tip = vec(
        cart_x + POLE_LENGTH * math.sin(theta),
        0.0,
        PIVOT_HEIGHT + POLE_LENGTH * math.cos(theta),
    )
    control_force = 18.0 * math.cos(2.35 * time) * (1.0 - 0.20 * swing_progress(time))
    energy_proxy = 0.5 * pole_rate(time) ** 2 + 9.81 * POLE_LENGTH * (1.0 - math.cos(theta))
    return {
        "cart_x": cart_x,
        "theta": theta,
        "pivot": pivot,
        "tip": tip,
        "control_force": control_force,
        "energy_proxy": energy_proxy,
    }


def build_system():
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    add_checker_ground(system, "MuJoCo-style cartpole ground", -1.65, 1.65, -0.55, 0.55, 0.0, 0.25)
    make_box(system, "left rail", (2.90, 0.035, 0.035), vec(0, -0.16, 0.22), color(0.18, 0.18, 0.19))
    make_box(system, "right rail", (2.90, 0.035, 0.035), vec(0, 0.16, 0.22), color(0.18, 0.18, 0.19))
    make_segment(
        system,
        "upright target line",
        vec(0.0, 0.0, PIVOT_HEIGHT),
        vec(0.0, 0.0, PIVOT_HEIGHT + POLE_LENGTH),
        color(0.08, 0.56, 0.22),
        4,
    )

    cart = make_box(system, "cart body", (0.38, 0.30, 0.18), vec(0, 0, 0.31), color(0.12, 0.32, 0.78))
    wheel_l = make_cylinder(system, "left cart wheel", chrono.ChAxis_Y, 0.055, 0.06, vec(0, -0.19, 0.20), color(0.05, 0.05, 0.055))
    wheel_r = make_cylinder(system, "right cart wheel", chrono.ChAxis_Y, 0.055, 0.06, vec(0, 0.19, 0.20), color(0.05, 0.05, 0.055))
    pole = make_box(system, "inverted pendulum pole", (0.045, 0.045, POLE_LENGTH), vec(0, 0, 0), color(0.92, 0.42, 0.12))
    pivot = make_sphere(system, "cart hinge marker", 0.055, vec(0, 0, PIVOT_HEIGHT), color(0.95, 0.72, 0.08))
    tip = make_sphere(system, "pendulum tip mass", 0.070, vec(0, 0, 0), color(0.82, 0.08, 0.07))
    force = MutableSegment(system, "cart control force arrow", color(0.03, 0.03, 0.035), 5)
    trace = MutableSegment(system, "cart travel trace", color(0.02, 0.02, 0.024), 3)

    items = {
        "cart": cart,
        "wheel_l": wheel_l,
        "wheel_r": wheel_r,
        "pole": pole,
        "pivot": pivot,
        "tip": tip,
        "force": force,
        "trace": trace,
    }
    system._cross_items = items
    update_visuals(system)
    return system, items


def update_visuals(system):
    items = getattr(system, "_cross_items", None)
    if items is None:
        return
    state = state_at(system.GetChTime())
    cart_x = state["cart_x"]
    theta = state["theta"]
    pivot = state["pivot"]
    tip = state["tip"]

    items["cart"].SetPos(vec(cart_x, 0.0, 0.31))
    wheel_rot = -cart_x / 0.055
    for y, key in ((-0.19, "wheel_l"), (0.19, "wheel_r")):
        items[key].SetPos(vec(cart_x, y, 0.20))
        items[key].SetRot(chrono.QuatFromAngleY(wheel_rot))
        items[key].UpdateVisualModel()

    set_rod_between(items["pole"], pivot, tip)
    items["pivot"].SetPos(pivot)
    items["tip"].SetPos(tip)

    force_len = 0.012 * state["control_force"]
    items["force"].update(vec(cart_x, 0.25, 0.40), vec(cart_x + force_len, 0.25, 0.40))
    items["trace"].update(vec(-TRACK_HALF, 0.0, 0.245), vec(cart_x, 0.0, 0.245))
    for key in ("cart", "pivot", "tip"):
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
    tip = state["tip"]
    print(
        f"t={system.GetChTime():6.3f}  cart_x={state['cart_x']:+.4f}  "
        f"theta={state['theta']:+.4f}  tip=({tip.x:+.4f},{tip.y:+.4f},{tip.z:+.4f})  "
        f"force={state['control_force']:+.3f}  energy_proxy={state['energy_proxy']:.5f}"
    )


def run_visual(duration, step):
    system, _ = build_system()
    run_irrlicht(
        system,
        "Cross-sim port: MuJoCo-style cartpole swing-up",
        update_visuals,
        duration,
        step,
        vec(2.0, -3.35, 1.35),
        vec(0.0, 0.0, 0.45),
        print_state,
        log_interval=0.45,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=END_TIME)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    print("Cross-sim semantic port: MuJoCo-style cartpole swing-up -> PyChrono")
    if args.no_vis:
        system, _ = simulate(args.duration, args.step)
        print_state(system)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
