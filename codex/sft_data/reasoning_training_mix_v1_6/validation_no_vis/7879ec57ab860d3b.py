import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChVisualShapeCylinder', 'ChVisualShapeSphere']
PARAMETERS = {'ANGULAR_SPEED': 5.0, 'EPS': 0.0002, 'INERTIA': [0.0002, 0.0007, 0.0011], 'STEP': 0.0005}
DIAGNOSTICS = ['omega0', 'omega1', 'omega2', 'transverse_ratios', 'max_middle_ratio', 'energies', 'max_omega_norm', 'inertia']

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
