import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasySphere', 'ChVisualShapeLine']
PARAMETERS = {'CONTACT_DAMPING': 200.0, 'CONTACT_STIFFNESS': 100000.0, 'DRY_FRICTION': 1.0, 'EA': 4000.0, 'EI': 0.0013333333333333335, 'MASS_LOAD': 2.0, 'N_ANCF_NODES': 50, 'RADIUS': 0.45}
DIAGNOSTICS = ['nANCFnodes', 'contact_pulleys', 'guide_circles', 'path_length', 'drive_q', 'drive_q_t', 'drive_q_tt', 'mass_load']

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
