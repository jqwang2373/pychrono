import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChLinePoly', 'ChVector3d', 'ChVisualSystemIrrlicht']
PARAMETERS = {'G': 6.6743e-11, 'MASS_SATELLITE': 1000.0, 'MASS_STAR': 1e+20, 'ORBIT_RADII': [200000.0, 400000.0, 800000.0, 1000000.0], 'STEP': 100.0, 'VIS_SCALE': 1e-06}
DIAGNOSTICS = ['satellite_count', 'outer_position', 'outer_exact', 'exact_error', 'energy_range']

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
