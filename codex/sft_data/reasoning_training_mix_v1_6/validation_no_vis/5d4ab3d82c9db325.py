import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChLinkLockRevolute', 'ChLinkRSDA', 'ChVisualShapeRotSpring', 'ChVisualShapeCylinder', 'ChVisualShapeSphere']
PARAMETERS = {'DAMPING_COEF': 2.0, 'OMEGA0': 5.0, 'REST_ANGLE': 0.5235987755982988, 'SPRING_COEF': 40.0, 'STEP': 0.001}
DIAGNOSTICS = ['pos', 'lin_vel', 'omega_parent', 'omega_local', 'angle', 'angle_rate', 'torque', 'max_abs_torque']

def build_model():
    system = chrono.ChSystemNSC()
    objects = {"system": system}
    ground = chrono.ChBody()
    ground.SetName("fixed_reference")
    ground.SetFixed(True)
    system.Add(ground)
    objects["ground"] = ground
    body = chrono.ChBody()
    body.SetName("body_from_graph")
    system.Add(body)
    objects["body"] = body
    torsion = chrono.ChLinkRSDA()
    torsion.SetName("rsda_rotational_spring_from_graph")
    objects["rotational_spring"] = torsion
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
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
