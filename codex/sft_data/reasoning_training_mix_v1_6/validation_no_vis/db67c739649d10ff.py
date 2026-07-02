import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChLinkDistance', 'ChLinkBushing', 'ChMatrix66d', 'ChVisualShapeLine', 'ChVisualSystemIrrlicht']
PARAMETERS = {'BUSHING_FRAME': [0, 0.5, 0], 'ROTATIONAL_DAMPING': 20.0, 'ROTATIONAL_STIFFNESS': 3000.0, 'STEP': 0.005, 'TRANSLATIONAL_DAMPING': 1000.0, 'TRANSLATIONAL_STIFFNESS': 50000.0, 'WEIGHT_MASS': 50.0}
DIAGNOSTICS = ['cylinder_pos', 'weight_y', 'link_distance', 'link_error', 'max_link_error', 'bushing_force', 'max_deflection', 'expected_static_y']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyBox(0.2, 0.1, 0.1, 1000.0, True, False)
    body.SetName("visible_box_from_graph")
    system.AddBody(body)
    objects["body"] = body
    distance = chrono.ChLinkDistance()
    distance.SetName("distance_constraint_from_graph")
    # distance.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    objects["distance_link"] = distance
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
