import argparse
import pychrono as chrono

API_TAGS = ['HMMWV_Full', 'SCMTerrain', 'SetSoilParameters', 'AddMovingPatch', 'SetPlotType', 'DriverInputs', 'ChWheeledVehicleVisualSystemIrrlicht']
PARAMETERS = {'GRID': [20, 20, 0.02], 'INIT': [-8, 0, 0.6], 'SOIL': [2000000.0, 0, 1.1, 0, 30, 0.01, 200000000.0, 30000.0], 'STEP': 0.001}
DIAGNOSTICS = ['mass', 'pos', 'speed', 'max_speed', 'min_z', 'throttle', 'steering', 'scm_grid']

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
