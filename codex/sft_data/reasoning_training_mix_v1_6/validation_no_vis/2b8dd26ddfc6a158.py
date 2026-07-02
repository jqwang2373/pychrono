import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChContactMaterialNSC', 'ChBodyEasyBox', 'ChBodyEasyCylinder', 'ChLinkLockRevolute', 'ChLinkDistance', 'ChLoadContainer', 'ChLoadBodyTorque']
PARAMETERS = {'FRAME_LENGTH': 3.0, 'MASS': 30.0, 'RADIUS': 0.5, 'STEP': 0.005, 'TORQUE_Z': 20.0, 'WIDTH': 0.1}
DIAGNOSTICS = ['wheel', 'wheel_vel', 'wheel_omega', 'table_omega', 'contacts', 'max_contacts', 'min_wheel_y', 'tether_error']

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
    distance = chrono.ChLinkDistance()
    distance.SetName("distance_constraint_from_graph")
    # distance.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    objects["distance_link"] = distance
    hinge = chrono.ChLinkLockRevolute()
    hinge.SetName("revolute_joint_from_graph")
    objects["revolute_joint"] = hinge
    material = "choose ChContactMaterialNSC or ChContactMaterialSMC to match the system"
    objects["contact_material_note"] = material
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
