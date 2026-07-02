import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine']
PARAMETERS = {'APPLIED_TORQUE': 2.5, 'CMS_N_MODES': 8, 'MASS_RAYLEIGH': 0.0001, 'MASS_SCALE': 0.34522292993630577, 'STIFFNESS_RAYLEIGH': 1e-05, 'STIFFNESS_SCALE': 0.3333333333333333, 'T_END': 0.075}
DIAGNOSTICS = ['CMS', 'tEnd', 'applied_torque', 'stiffness_scale', 'mass_scale', 'rayleigh', 'crank_pin', 'slider_x']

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
