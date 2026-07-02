import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyBox', 'ChVisualShapeCylinder', 'ChVisualShapeBox', 'ChVisualShapeSphere']
PARAMETERS = {'CONROD_LENGTH': 0.1, 'CRANK_ARM_LENGTH': 0.04, 'OMEGA_DRIVE': 6.2831853072, 'PISTON_MASS': 0.5, 'PISTON_RADIUS': 0.02, 'STEP': 0.002}
DIAGNOSTICS = ['crank_angle', 'piston_x', 'sum_x', 'mean_x', 'span', 'max_abs_sum_x', 'max_span', 'conrod_angles']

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
