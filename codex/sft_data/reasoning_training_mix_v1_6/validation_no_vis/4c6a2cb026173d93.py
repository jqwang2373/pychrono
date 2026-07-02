import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkBushing', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChLoadBodyForce']
PARAMETERS = {'DAMPING_RATIO': 0.005, 'EPS': 0.01, 'LOAD_AMPLITUDE': 0.35, 'MASS': 1.6, 'OMEGA_INITIAL': 25.0, 'STEP': 0.001, 'STIFFNESS': 4000.0}
DIAGNOSTICS = ['shaft', 'orbit_radius', 'omega_z', 'force', 'force_mag', 'omega0', 'omega_initial', 'stiffness']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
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
