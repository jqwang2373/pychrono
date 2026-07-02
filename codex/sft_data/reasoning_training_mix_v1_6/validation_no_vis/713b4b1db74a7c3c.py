import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeSegment']
PARAMETERS = {'GRAVITY': 9.81, 'INITIAL_OMEGA_BODY': [0.0, 150.0, -4.61538], 'LENGTH': 1.0, 'MASS': 15.0, 'RADIUS': 0.5, 'REFERENCE_OMEGA_Y': 149.847393954076, 'omega_world_source': [86.371693255, 92.431658123, -80.794450912]}
DIAGNOSTICS = ['mode', 'MASS', 'GRAVITY', 'INITIAL_OMEGA_BODY', 'REFERENCE_OMEGA_Y', 'omega_world_source', 'bodies', 'links']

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
