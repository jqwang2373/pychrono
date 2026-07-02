import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChBodyEasySphere', 'ChBodyEasyCylinder', 'ChBodyEasyBox', 'ChLinkTSDA', 'ChLinkDistance', 'ChLinkLockPrismatic', 'ChLinkLockRevolute', 'ChLinkRSDA', 'ChLinkBushing', 'ChLinkLockSpherical', 'ChLoadContainer']
PARAMETERS = {'CONTACT_GN': 200.0, 'CONTACT_KN': 10000.0, 'MASS_POINT_MASS': 5.0, 'STEP': 0.002, 'TORSION_C': 20.0, 'TORSION_K': 1000.0}
DIAGNOSTICS = ['mass_pos', 'mass_speed', 'max_mass_speed', 'spring_length', 'spring_force', 'distance_length', 'cylinder_pos', 'block_pos']

def build_model():
    system = chrono.ChSystemSMC()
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
    distance = chrono.ChLinkDistance()
    distance.SetName("distance_constraint_from_graph")
    # distance.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    objects["distance_link"] = distance
    spring = chrono.ChLinkTSDA()
    spring.SetName("tsda_spring_damper_from_graph")
    # spring.Initialize(body, ground, False, body.GetPos(), ground.GetPos())
    # spring.SetSpringCoefficient(PARAMETERS.get("k", PARAMETERS.get("K", 100.0)))
    # spring.AddVisualShape(chrono.ChVisualShapeSpring(0.04, 60, 8))
    objects["spring_damper"] = spring
    torsion = chrono.ChLinkRSDA()
    torsion.SetName("rsda_rotational_spring_from_graph")
    objects["rotational_spring"] = torsion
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
