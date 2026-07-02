import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkTSDA', 'ChVisualShapeSpring']
PARAMETERS = {'BEARING_D': 1000.0, 'BEARING_K': 50000.0, 'BELT_ELEMENTS': 50, 'CONTACT_D': 200.0, 'CONTACT_K': 1000000.0, 'CONTROLLER_GAIN': 30.0, 'L0': 0.5, 'MU': 0.9, 'OMEGA_TARGET': 100.0, 'PRELOAD': 10000.0, 'R0': 0.05, 'R1': 0.1}
DIAGNOSTICS = ['belt_elements', 'L0', 'r0', 'r1', 'omega0', 'controller_gain', 'mu', 'contact_k']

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
