import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChVisualShapeSegment']
PARAMETERS = {'GRAVITY': 9.81, 'MASS': 15.0, 'SPRING_D': 0.0, 'SPRING_K': 10000.0, 'source_comment_omegay': 3.493435692626, 'spring_force_norm_source': 88.322792, 'spring_length_source': 0.008832279}
DIAGNOSTICS = ['mode', 'MASS', 'GRAVITY', 'SPRING_K', 'spring_length_source', 'spring_force_norm_source', 'source_comment_omegay', 'bodies']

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
