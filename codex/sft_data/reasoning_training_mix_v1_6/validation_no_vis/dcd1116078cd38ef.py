import argparse
import pychrono as chrono

API_TAGS = ['HMMWV_Full', 'SCMTerrain', 'SetSoilParameters', 'SetPlotType', 'ChDriver', 'TireModelType_RIGID', 'DriverInputs']
PARAMETERS = {'GRID': [16.0, 8.0, 0.05], 'INIT': [-5, -2, 0.6], 'SOIL': {'K': 200000000.0, 'Kc': 0, 'Kphi': 2000000.0, 'R': 30000.0, 'cohesion': 0, 'friction_angle': 30, 'n': 1.1, 'shear': 0.01}, 'STEP': 0.002}
DIAGNOSTICS = ['model', 'terrain', 'pos', 'speed', 'max_speed', 'min_z', 'sinkage_proxy', 'throttle']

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
