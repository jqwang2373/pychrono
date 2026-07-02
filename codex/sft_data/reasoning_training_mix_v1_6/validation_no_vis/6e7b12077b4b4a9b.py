import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChVisualShapeCylinder', 'QuatFromAngleAxis', 'QuatFromAngleY']
PARAMETERS = {'LENGTH': 0.4, 'Q0': '0.3*(1-cos(2*pi*t))', 'Q1': '2*pi*q0', 'Q2': '-(q1+q0)', 'Q3': 'q2/(3*2*pi)', 'STEP': 0.001, 'WIDTH': 0.1}
DIAGNOSTICS = ['q', 'residuals', 'max_abs_residual', 'last', 'path_norm', 'link_count', 'marker_count', 'bodies']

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
