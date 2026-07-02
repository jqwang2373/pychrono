import argparse
import math

import pychrono as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.vehicle as veh


STEP = 0.002
TIRE_RADIUS = 0.8
TIRE_CENTER = chrono.ChVector3d(0, 0, 0.8)


class SplitSoilParams(veh.SoilParametersCallback):
    def __init__(self):
        super().__init__()

    def Set(self, loc, Kphi, Kc, n, coh, mu_angle, shear, K, R):
        if loc.y > 0:
            values = (0.2e6, 0.0, 1.1, 0.0, 30.0, 0.01, 4.0e7, 3.0e4)
        else:
            values = (5301e3, 102e3, 0.793, 1.3e3, 31.1, 1.2e-2, 4.0e8, 3.0e4)
        for pointer, value in zip((Kphi, Kc, n, coh, mu_angle, shear, K, R), values):
            veh.doublep_assign(pointer, value)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_system(variable_soil):
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.Add(ground)

    wheel = chrono.ChBody()
    wheel.SetMass(500.0)
    wheel.SetInertiaXX(vec(20, 20, 20))
    wheel.SetPos(TIRE_CENTER + vec(0, 0, 0.25))
    system.Add(wheel)

    mesh = chrono.ChTriangleMeshConnected()
    mesh.LoadWavefrontMesh(chrono.GetChronoDataFile("models/tractor_wheel/tractor_wheel.obj"))
    visual = chrono.ChVisualShapeTriangleMesh()
    visual.SetMesh(mesh)
    visual.SetColor(chrono.ChColor(0.3, 0.3, 0.3))
    wheel.AddVisualShape(visual)

    material = chrono.ChContactMaterialSMC()
    wheel_shape = chrono.ChCollisionShapeTriangleMesh(material, mesh, False, False, 0.01)
    wheel.AddCollisionShape(wheel_shape)
    wheel.EnableCollision(True)

    motor = chrono.ChLinkMotorRotationAngle()
    motor.SetSpindleConstraint(chrono.ChLinkMotorRotation.SpindleConstraint_OLDHAM)
    motor.SetAngleFunction(chrono.ChFunctionRamp(0, math.pi / 4.0))
    motor.Initialize(wheel, ground, chrono.ChFramed(TIRE_CENTER, chrono.QuatFromAngleY(math.pi / 2.0)))
    system.Add(motor)

    terrain = veh.SCMTerrain(system)
    terrain.Initialize(2.0, 6.0, 0.04)
    soil_callback = None
    if variable_soil:
        soil_callback = SplitSoilParams()
        terrain.RegisterSoilParametersCallback(soil_callback)
    else:
        terrain.SetSoilParameters(0.2e6, 0, 1.1, 0, 30, 0.01, 4.0e7, 3.0e4)
    terrain.SetPlotType(veh.SCMTerrain.PLOT_PRESSURE, 0, 30000.2)
    return system, {"wheel": wheel, "motor": motor, "terrain": terrain, "soil_callback": soil_callback}


def command_angle(time):
    return (math.pi / 4.0) * time


def run_no_vis(duration, step, variable_soil):
    system, items = build_system(variable_soil)
    start = items["wheel"].GetPos()
    min_y = start.z
    max_speed = 0.0
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        min_y = min(min_y, items["wheel"].GetPos().z)
        max_speed = max(max_speed, norm(items["wheel"].GetPosDt()))
    pos = items["wheel"].GetPos()
    sinkage = TIRE_CENTER.z - pos.z
    print(
        f"t={system.GetChTime():.4f} variable_soil={variable_soil} wheel=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
        f"disp={norm(pos-start):+.6e} sinkage_proxy={sinkage:+.6e} min_z={min_y:+.6f} max_speed={max_speed:+.6f} "
        f"motor_angle={items['motor'].GetMotorAngle():+.6f} command_angle={command_angle(system.GetChTime()):+.6f} "
        f"motor_angle_dt={items['motor'].GetMotorAngleDt():+.6f} motor_torque={items['motor'].GetMotorTorque():+.6f} ramp_rate={math.pi/4.0:+.6f} "
        f"terrain=SCMTerrain size=(2.0,6.0) spacing=0.04 plot=pressure wheel_mesh=tractor_wheel.obj"
    )


def run_visual(duration, step, variable_soil):
    import pychrono.irrlicht as chronoirr

    system, items = build_system(variable_soil)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono SCM single wheel")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(2.0, 1.4, 0.0), vec(0, TIRE_RADIUS, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--constant-soil", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step, not args.constant_soil)
    else:
        run_visual(args.duration, args.step, not args.constant_soil)


if __name__ == "__main__":
    main()
