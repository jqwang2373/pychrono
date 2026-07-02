import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChVisualShapeSphere', 'QuatFromAngleZ']
PARAMETERS = {'INITIAL_OMEGA_Z': '0.75*pi', 'INITIAL_THETA': 'pi/4', 'INITIAL_VX': 0.5, 'INITIAL_X': 1.5, 'INITIAL_Y': 1.0, 'MASS': 1.0, 'STEP': 0.001}
DIAGNOSTICS = ['pos', 'vel', 'exact_x', 'x_error', 'theta_unwrapped', 'wrapped_rz', 'omega_z', 'theta_wrapped_error']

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
