import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment', 'ChVisualShapeBox']
PARAMETERS = {'CENTER_RADIUS': 1.925, 'CONTACT_DAMPING': 1000.0, 'CONTACT_STIFFNESS': 1000000.0, 'LENGTH': 2.0, 'PIN_RADIUS': 0.075, 'STEP': 0.0001}
DIAGNOSTICS = ['phi', 'phi_dt', 'pin', 'speed', 'contact', 'radial_gap', 'max_speed', 'max_abs_phi']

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
