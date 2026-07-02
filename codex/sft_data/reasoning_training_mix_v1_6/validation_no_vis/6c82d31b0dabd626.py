import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBodyEasyBox', 'ChBodyEasySphere', 'ChLinkLockRevolute', 'ChLinkLockSpherical', 'SetDisabled', 'TransformPointLocalToParent']
PARAMETERS = {'LENGTH': 1.0, 'MASS_POINT': 2.0, 'MASS_RELEASE_TIME': 0.1, 'MASS_RIGID': 12.0, 'OMEGA0': 4.0, 'STEP': 0.0005, 'SUPPORT_RELEASE_TIME': 0.3, 'WIDTH': 0.1}
DIAGNOSTICS = ['pendulum', 'mass', 'angle_z', 'omega_z', 'mass_coupled', 'support_active', 'mass_release', 'support_release']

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
