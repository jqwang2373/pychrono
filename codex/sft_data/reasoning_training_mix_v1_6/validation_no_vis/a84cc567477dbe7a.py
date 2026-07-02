import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasySphere', 'ChVisualShapeSphere', 'QuatFromAngleZ']
PARAMETERS = {'BORE_DIAMETER': 0.05, 'CAGE_SPEED_RATIO': 0.42, 'N_BALLS': 14, 'OMEGA_SHAFT': 12.566370614359172, 'OUTSIDE_DIAMETER': 0.08, 'RADIUS_BALL': 0.004365, 'RADIUS_CAGE': 0.0325, 'SHAFT_RADIUS': 0.025, 'STEP': 0.001, 'WIDTH': 0.016}
DIAGNOSTICS = ['shaft_angle', 'cage_angle', 'shaft_wz', 'ball_spin', 'sample_ball', 'sample_speed', 'max_sample_speed', 'force_z']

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
