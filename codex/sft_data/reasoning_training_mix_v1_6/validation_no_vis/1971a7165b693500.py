import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkBushing', 'ChLinkTSDA', 'ChVisualShapeSpring', 'ChMatrix66d']
PARAMETERS = {'BETA0': 0.5235987756, 'JOINT_D': 1000.0, 'JOINT_K': 20000.0, 'LENGTH_ROD': 1.0, 'LENGTH_SHAFT': 1.0, 'OMEGA_Z0': 1.0053096491, 'SLIDER_Z0': 0.5, 'SPRING_C': 200.0, 'SPRING_K': 4000.0, 'SPRING_L0': 0.5, 'STEP': 0.0005}
DIAGNOSTICS = ['slider_z', 'slider_range', 'shaft_phase', 'ball_r', 'max_ball_radius', 'spring_lengths', 'spring_forces', 'max_spring_force']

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
