import argparse
import pychrono as chrono

API_TAGS = ['ChSystemNSC', 'ChBody', 'ChBodyEasyBox']
PARAMETERS = {'files': ['ObjectMassPoint.py', 'ObjectMassPoint2D.py', 'ObjectMass1D.py', 'ObjectRotationalMass1D.py', 'ObjectRigidBody2D.py', 'ObjectGenericODE2.py', 'ObjectGenericODE1.py', 'ObjectKinematicTree.py', 'ObjectANCFCable.py', 'ObjectANCFCable2D.py', 'ObjectANCFThinPlate.py', 'ObjectConnectorSpringDamper.py', 'ObjectConnectorCartesianSpringDamper.py', 'ObjectConnectorRigidBodySpringDamper.py', 'ObjectConnectorLinearSpringDamper.py', 'ObjectConnectorTorsionalSpringDamper.py', 'ObjectConnectorCoordinateSpringDamper.py', 'ObjectConnectorGravity.py', 'ObjectConnectorDistance.py', 'ObjectConnectorCoordinate.py', 'ObjectJointRevoluteZ.py', 'MarkerSuperElementPosition.py', 'LoadMassProportional.py']}
DIAGNOSTICS = ['mode', 'count', 'first', 'last', 'bodies', 'links']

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
