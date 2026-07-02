import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'AXIAL_DAMPING': 400.0, 'CONTACT_DAMPING': 100.0, 'CONTACT_SEGMENTS_PER_CABLE': 8, 'CONTACT_STIFFNESS': 100000.0, 'DRY_FRICTION': 0.5, 'EA': 40000.0, 'EI': 0.013333333333333334, 'ELEMENTS': 128, 'ELEMENTS_PER_SECTION': 32, 'PRESTRETCH': -0.002, 'PRESTRETCH_FORCE': -80.0, 'ROLL_DAMPING': 1e-06, 'ROLL_STIFFNESS': 0.01, 'SECTIONS': 4}
DIAGNOSTICS = ['elements', 'nodes', 'sections', 'contact_segments', 'omega0', 'belt_speed', 'roll_center', 'roll_spring_k']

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
