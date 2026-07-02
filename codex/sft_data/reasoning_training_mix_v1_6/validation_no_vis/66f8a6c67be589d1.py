import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere']
PARAMETERS = {'EXPECTED_OPTIMUM': 3.431258094752888e-05, 'GENERATIONS': 30, 'L1': 0.1, 'L2': 0.3, 'M1': 0.4, 'M2': 0.2, 'M3': 0.1, 'POPULATION': 50, 'S1_OPT': -0.075, 'S2_OPT': -0.15}
DIAGNOSTICS = ['generations', 'population', 'evaluations', 'stiffness', 'best_s1', 'best_s2', 'best_objective', 'opt_s1']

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
