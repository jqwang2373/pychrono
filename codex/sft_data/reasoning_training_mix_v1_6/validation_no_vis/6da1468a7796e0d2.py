import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChVisualShapeLine']
PARAMETERS = {'G': 6.6743e-11, 'MASS_SATELLITE': 1000.0, 'MASS_STAR': 1e+20, 'ORBIT_RADII': [200000.0, 400000.0, 800000.0, 1000000.0], 'STEP': 1000.0}
DIAGNOSTICS = ['outer', 'outer_speed', 'outer_sum', 'exact_error', 'max_radius_error', 'outer_energy', 'satellites', 'star_mass']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasySphere(0.08, 1000.0, True, False)
    body.SetName("visible_sphere_from_graph")
    system.AddBody(body)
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
