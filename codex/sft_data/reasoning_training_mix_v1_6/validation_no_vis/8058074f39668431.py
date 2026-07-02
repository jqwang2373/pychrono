import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasySphere', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'CONTACT_DAMPING': 40.0, 'CONTACT_STIFFNESS': 1000.0, 'ELEMENTS': 8, 'FRICTION_COEFFICIENT': 2.0, 'LENGTH': 2.0, 'ROLL_INERTIA': 0.001, 'ROLL_MASS': 1.0, 'ROLL_RADIUS': 0.3, 'SUPPORT_DAMPING': 5.0, 'SUPPORT_STIFFNESS': 100.0, 'TORQUE_Z': -0.1}
DIAGNOSTICS = ['elements', 'nodes', 'segments_per_element', 'total_contact_segments', 'visible_contact_samples', 'tip', 'reference', 'reference_error']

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
