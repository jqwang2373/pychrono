import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChLinkDistance', 'ChVisualShapeSegment']
PARAMETERS = {'count': 10, 'gravity': 9.81, 'length': 0.8, 'mass': 2.5, 'omega_init': 2.0}
DIAGNOSTICS = ['mode', 'nPendulums', 'L', 'mass', 'omegaInit', 'yRange', 'distanceRange', 'bodies']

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
    distance = chrono.ChLinkDistance()
    distance.SetName("distance_constraint_from_graph")
    # distance.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    objects["distance_link"] = distance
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
