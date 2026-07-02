import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChVisualShapeLine', 'ChVisualShapeSegment']
PARAMETERS = {'L': 0.4, 'L_mm': 400.0, 'analyticalTip': 0.000227031, 'gravity': [0.0, -9810.0, 0.0], 'h_mm': 8.0, 'meshTipRef': 0.000203118, 'nModes': 10, 'targetTipY': -0.003688, 'visibleNodes': 153, 'w_mm': 4.0}
DIAGNOSTICS = ['mode', 'L', 'L_mm', 'nModes', 'gravity', 'visibleNodes', 'meshTipRef', 'analyticalTip']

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
