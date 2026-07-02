import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBody', 'ChVisualShapeBox', 'ChVisualShapeSphere', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChLinkRSDA', 'ChVisualShapeRotSpring']
PARAMETERS = {'L_LINK': 0.03, 'N_LINKS': 30, 'N_TEETH': 16, 'R_ROLLER': 0.005, 'STEP': 0.0001, 'SUPPORT_DAMPING': 100.0, 'SUPPORT_STIFFNESS': 1000.0, 'TORSIONAL_DAMPING': 0.01}
DIAGNOSTICS = ['angle', 'omega', 'link0', 'link0_speed', 'path_length', 'spacing', 'pitch_error', 'max_pitch_error']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Y, 0.08, 0.2, 1000.0, True, False)
    body.SetName("visible_cylinder_from_graph")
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
