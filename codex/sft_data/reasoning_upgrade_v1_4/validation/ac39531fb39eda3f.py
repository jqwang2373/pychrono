import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChVisualShapeLine', 'ChBodyEasySphere', 'ChBodyEasyBox']
PARAMETERS = {'E': 207000000000.0, 'L': 2.0, 'N_EIG': 4, 'N_ELEMENTS': 32, 'max_rel_error': 2.611e-05, 'omega_analytical': [83.179637, 229.287872, 449.495907, 743.039567], 'omega_numerical': [83.179664, 229.288446, 449.500218, 743.058965], 'rho': 7800.0}
DIAGNOSTICS = ['mode', 'L', 'E', 'rho', 'N_ELEMENTS', 'omega_numerical', 'omega_analytical', 'max_rel_error']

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
