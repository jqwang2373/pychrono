import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeSegment']
PARAMETERS = {'D_BODY': 0.2, 'D_CONTROL': 5.0, 'L_FEMORAL': 0.4, 'L_LEG': 0.4, 'P_CONTROL': 100.0, 'R_FOOT': 0.1, 'Tproxy': [0.0, 3.164], 'foot_y_0p2': 0.0, 'phi_body_0p2': 0.05728, 'phi_leg_0p2': 0.0}
DIAGNOSTICS = ['mode', 'R_FOOT', 'L_LEG', 'L_FEMORAL', 'phi_leg_0p2', 'phi_body_0p2', 'Tproxy', 'tip']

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
