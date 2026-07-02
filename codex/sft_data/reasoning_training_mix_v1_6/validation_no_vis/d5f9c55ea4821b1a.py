import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine']
PARAMETERS = {'B': 0.01, 'E': 207000000000.0, 'H': 0.01, 'L': 2.0, 'N_ELEMENTS': 32, 'omega_analytical': [83.179637, 229.287872, 449.495907], 'omega_difference': -2.749737784e-05, 'omega_numerical': [83.179664, 229.288446, 449.500218], 'rho': 7800.0}
DIAGNOSTICS = ['mode', 'L', 'E', 'rho', 'N_ELEMENTS', 'omega_numerical', 'omega_analytical', 'omega_difference']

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
