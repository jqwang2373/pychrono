import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'CMS': 8, 'L_A': 0.15, 'L_B': 0.3, 'Rayleigh': [0.0001, 1e-05], 'appliedTorque': 2.5, 'massScale': 0.345223, 'slider_x_source': -0.412867, 'stiffnessScale': 0.333333, 'tEnd': 0.075}
DIAGNOSTICS = ['mode', 'CMS', 'tEnd', 'appliedTorque', 'stiffnessScale', 'massScale', 'Rayleigh', 'crank_pin']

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
