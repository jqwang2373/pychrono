import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChVisualShapeSegment', 'ChVisualShapeLine', 'ChVisualShapeBox']
PARAMETERS = {'CONTACT_STIFFNESS': 10000.0, 'MASS': 1.0, 'RADIUS': 0.05, 'ROTATING_TABLE_OMEGA': 12.566370614359172, 'ROTATING_TABLE_RADIUS': 0.2, 'SPHERE_VX': 0.2, 'STEP': 0.001}
DIAGNOSTICS = ['sphere', 'cable_tip', 'sphere_side', 'sphere_top', 'table', 'cable_mid', 'cable_tip_zone', 'sphere_velocity']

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
