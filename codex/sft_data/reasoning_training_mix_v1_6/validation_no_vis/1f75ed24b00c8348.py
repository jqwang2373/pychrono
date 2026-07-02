import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeSegment']
PARAMETERS = {'A': 0.025, 'DISC_BIG': 0.15, 'DISC_SMALL': 0.05, 'L0': 0.2, 'L1': 0.5, 'L2': 0.1, 'STEP': 0.0001}
DIAGNOSTICS = ['phi_crank', 'phi_flywheel', 'solution_delta', 'omega_crank', 'gear_angles', 'piston_strokes', 'stroke_span', 'avg_stroke']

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
