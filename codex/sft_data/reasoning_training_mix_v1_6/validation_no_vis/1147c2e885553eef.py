import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasySphere', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeLine', 'ChVisualShapeSegment', 'ChVector3d', 'ChVisualSystemIrrlicht']
PARAMETERS = {'INITIAL_DISPLACEMENT': -0.08, 'INITIAL_VELOCITY': 1.0, 'LENGTH': 0.5, 'LOAD': 80.0, 'MASS': 1.6, 'SOURCE_STEP': 1e-05, 'STEP': 0.001, 'STIFFNESS': 4000.0}
DIAGNOSTICS = ['displacement', 'x', 'velocity', 'user_force', 'load', 'total_force', 'acceleration']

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
