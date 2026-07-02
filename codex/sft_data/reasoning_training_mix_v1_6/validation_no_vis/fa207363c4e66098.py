import argparse
import pychrono as chrono

API_TAGS = ['ChSystemSMC', 'ChCollisionSystem', 'ChContactMaterialSMC', 'ChCollisionShapeBox', 'ChBodyEasySphere', 'ChBodyEasyBox', 'ChLinkMotorRotationSpeed', 'ChFunctionConst', 'ChVisualSystemIrrlicht']
PARAMETERS = {'ITEM_COUNT': 6, 'MIXER_SPEED': 'pi/2', 'SOLVER_ITERATIONS': 80, 'STEP': 0.001}
DIAGNOSTICS = ['item_count', 'contacts', 'max_contacts', 'mixer_angle', 'mixer_speed', 'mixer_force_norm', 'max_mixer_force', 'min_item_y']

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
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.SetName("motor_driver_from_graph")
    objects["motor"] = motor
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
