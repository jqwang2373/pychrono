import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChLinkRSDA', 'ChVisualShapeRotSpring', 'ChLinkTSDA', 'ChVisualShapeSpring']
PARAMETERS = {'PUMA': 6, 'cartesianDragCoil': 'visible', 'controlActive': 1, 'limits': 'enabled', 'q': [0.1821, 2.1043, 0.3074, 1.1636, 1.3193, 1.3442], 'torsionalSpringVisuals': 6}
DIAGNOSTICS = ['mode', 'PUMA', 'controlActive', 'joint_count', 'q_sum', 'limits', 'torsionalSpringVisuals', 'cartesianDragCoil']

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
    spring = chrono.ChLinkTSDA()
    spring.SetName("tsda_spring_damper_from_graph")
    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    # spring.SetSpringCoefficient(PARAMETERS.get("k", PARAMETERS.get("K", 100.0)))
    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))
    objects["spring_damper"] = spring
    torsion = chrono.ChLinkRSDA()
    torsion.SetName("rsda_rotational_spring_from_graph")
    objects["rotational_spring"] = torsion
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
