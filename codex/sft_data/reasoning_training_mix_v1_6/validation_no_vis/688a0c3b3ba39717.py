import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChLinePoly', 'ChVector3d', 'ChVisualSystemIrrlicht']
PARAMETERS = {'DAMPING': 0.1, 'GRAVITY_Y': -9.81, 'MASS': '1/(NX*NY*NZ)', 'NX': 25, 'NY': 4, 'NZ': 4, 'RANDOM_SEED': 20231128, 'STEP_SIZE': 0.0005, 'STIFFNESS': 200.0}
DIAGNOSTICS = ['nodes', 'fixed_nodes', 'mass_nodes', 'visible_coils', 'connectors', 'active', 'delta_range', 'max_force']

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
