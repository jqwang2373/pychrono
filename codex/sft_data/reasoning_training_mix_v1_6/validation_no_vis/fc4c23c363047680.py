import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLinkBushing', 'ChMatrix66d', 'ChLinkTSDA', 'ChVisualShapeSpring']
PARAMETERS = {'DAMPING_Y': 50.0, 'INERTIA': 1.0, 'INITIAL_OMEGA_X': 25.1327412287, 'INITIAL_VY': 10.0, 'MASS': 1.0, 'STEP': 0.0001, 'STIFFNESS': 5000.0}
DIAGNOSTICS = ['pos', 'velocity', 'omega_local', 'marker_sum', 'max_marker_sum', 'displacement_to_anchor', 'max_y', 'max_speed']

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
