import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLinkBushing', 'ChMatrix66d', 'ChLinkTSDA', 'ChVisualShapeSpring']
PARAMETERS = {'DENSITY': 1000.0, 'HEIGHT': 0.2, 'INITIAL_OMEGA': [8.5, 10.5, 16.0], 'INITIAL_VELOCITY': [0, 1, 2], 'LENGTH': 1.0, 'STEP': 0.002, 'STIFFNESS': [4000.0, 5000.0, 7000.0, 250.0, 500.0, 325.0], 'WIDTH': 0.1}
DIAGNOSTICS = ['p1_norm', 'p2_norm', 'max_p1_norm', 'max_p2_norm', 'pair_gap', 'max_pair_gap', 'omega3', 'omega3_norm']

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
    spring = chrono.ChLinkTSDA()
    spring.SetName("tsda_spring_damper_from_graph")
    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    # spring.SetSpringCoefficient(PARAMETERS.get("k", PARAMETERS.get("K", 100.0)))
    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))
    objects["spring_damper"] = spring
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
