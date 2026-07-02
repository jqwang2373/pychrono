import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkLockSpherical', 'ChVisualShapeBox', 'ChVisualShapeSphere']
PARAMETERS = {'GRAVITY': 9.81, 'INITIAL_OMEGA': [0, 150, -4.61538], 'LENGTH': 1.0, 'MASS': 15.0, 'RADIUS': 0.5, 'STEP': 0.0001}
DIAGNOSTICS = ['com', 'omega', 'spin_norm', 'max_spin_norm', 'pivot_gap', 'max_pivot_gap', 'tilt_from_z', 'rotational_energy']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
    objects["body"] = body
    return system, objects

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=1.0e-3)
    args = parser.parse_args()
    print(
        f"api_sketch_only=True no_vis={args.no_vis} duration={args.duration} "
        f"step={args.step} diagnostics={','.join(DIAGNOSTICS[:4])}"
    )

if __name__ == "__main__":
    main()
