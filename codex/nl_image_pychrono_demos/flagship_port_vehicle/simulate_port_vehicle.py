from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import pychrono as chrono
import pychrono.vehicle as veh


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"


def vec_to_list(v: chrono.ChVector3d) -> list[float]:
    return [float(v.x), float(v.y), float(v.z)]


def quat_to_list(q: chrono.ChQuaterniond) -> list[float]:
    return [float(q.e0), float(q.e1), float(q.e2), float(q.e3)]


def make_material(system: chrono.ChSystem, friction: float, restitution: float = 0.02):
    if system.GetContactMethod() == chrono.ChContactMethod_NSC:
        mat = chrono.ChContactMaterialNSC()
    else:
        mat = chrono.ChContactMaterialSMC()
        mat.SetYoungModulus(2e7)
    mat.SetFriction(friction)
    mat.SetRestitution(restitution)
    return mat


def driver_inputs(time: float) -> veh.DriverInputs:
    inputs = veh.DriverInputs()
    if time < 2.4:
        inputs.m_throttle = 0.72
        inputs.m_steering = 0.05
        inputs.m_braking = 0.0
    elif time < 4.4:
        inputs.m_throttle = 0.48
        inputs.m_steering = -0.09
        inputs.m_braking = 0.0
    elif time < 5.8:
        inputs.m_throttle = 0.24
        inputs.m_steering = 0.03
        inputs.m_braking = 0.18
    else:
        inputs.m_throttle = 0.0
        inputs.m_steering = 0.0
        inputs.m_braking = 0.68
    return inputs


def add_cargo_box(
    system: chrono.ChSystem,
    mat,
    name: str,
    pos: tuple[float, float, float],
    size: tuple[float, float, float],
    density: float,
    color: tuple[float, float, float],
) -> chrono.ChBody:
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], density, True, True, mat)
    body.SetName(name)
    body.SetPos(chrono.ChVector3d(*pos))
    body.SetRot(chrono.QuatFromAngleZ(0.08 * len(name)))
    body.GetVisualShape(0).SetColor(chrono.ChColor(*color))
    system.AddBody(body)
    return body


def update_bumper_proxy(proxy: chrono.ChBody, chassis: chrono.ChBody) -> None:
    pos = chassis.GetPos()
    rot = chassis.GetRot()
    front = pos + rot.Rotate(chrono.ChVector3d(2.65, 0.0, -0.12))
    vel = chassis.GetPosDt()
    proxy.SetPos(front)
    proxy.SetRot(rot)
    proxy.SetPosDt(vel)
    proxy.SetRotDt(chassis.GetRotDt())


def min_distance_to_cargo(chassis_pos: chrono.ChVector3d, cargo: list[chrono.ChBody]) -> float:
    best = 1e9
    for body in cargo:
        d = (body.GetPos() - chassis_pos).Length()
        best = min(best, float(d))
    return best


def build_system() -> tuple[veh.HMMWV_Reduced, veh.RigidTerrain, list[chrono.ChBody], chrono.ChBody]:
    chrono.SetChronoDataPath(chrono.GetChronoDataPath())
    veh.SetVehicleDataPath(chrono.GetChronoDataPath() + "vehicle/")

    vehicle = veh.HMMWV_Reduced()
    vehicle.SetContactMethod(chrono.ChContactMethod_NSC)
    vehicle.SetChassisCollisionType(veh.CollisionType_NONE)
    vehicle.SetChassisFixed(False)
    vehicle.SetInitPosition(
        chrono.ChCoordsysd(
            chrono.ChVector3d(-13.5, -1.15, 0.55),
            chrono.QuatFromAngleZ(0.04),
        )
    )
    vehicle.SetEngineType(veh.EngineModelType_SIMPLE)
    vehicle.SetTransmissionType(veh.TransmissionModelType_AUTOMATIC_SIMPLE_MAP)
    vehicle.SetDriveType(veh.DrivelineTypeWV_AWD)
    vehicle.SetTireType(veh.TireModelType_TMEASY)
    vehicle.SetTireStepSize(1e-3)
    vehicle.Initialize()
    vehicle.SetChassisVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetSuspensionVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetSteeringVisualizationType(chrono.VisualizationType_PRIMITIVES)
    vehicle.SetWheelVisualizationType(chrono.VisualizationType_MESH)
    vehicle.SetTireVisualizationType(chrono.VisualizationType_MESH)

    system = vehicle.GetSystem()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, -9.81))

    terrain = veh.RigidTerrain(system)
    terrain_mat = make_material(system, 0.88, 0.01)
    patch = terrain.AddPatch(terrain_mat, chrono.CSYSNORM, 48.0, 26.0)
    patch.SetColor(chrono.ChColor(0.46, 0.48, 0.48))
    patch.SetTexture(veh.GetVehicleDataFile("terrain/textures/tile4.jpg"), 80, 80)
    terrain.Initialize()

    cargo_mat = make_material(system, 0.62, 0.04)
    cargo_specs = [
        ("crate_A", (-1.15, -0.82, 0.42), (0.85, 0.82, 0.82), 260.0, (0.60, 0.18, 0.15)),
        ("crate_B", (-0.25, -0.72, 0.44), (0.86, 0.76, 0.86), 230.0, (0.68, 0.20, 0.17)),
        ("crate_C", (0.80, -0.96, 0.38), (0.70, 0.70, 0.72), 210.0, (0.55, 0.12, 0.12)),
        ("crate_D", (1.82, -0.62, 0.34), (0.64, 0.58, 0.66), 190.0, (0.72, 0.28, 0.17)),
        ("crate_E", (2.65, -0.94, 0.42), (0.88, 0.68, 0.82), 250.0, (0.58, 0.16, 0.13)),
        ("pallet_1", (0.10, 1.25, 0.18), (1.45, 0.92, 0.30), 180.0, (0.62, 0.43, 0.22)),
        ("pallet_2", (1.60, 1.10, 0.18), (1.35, 0.95, 0.30), 180.0, (0.60, 0.40, 0.20)),
    ]
    cargo = [add_cargo_box(system, cargo_mat, *spec) for spec in cargo_specs]

    proxy_mat = make_material(system, 0.45, 0.0)
    bumper = chrono.ChBodyEasyBox(1.25, 3.10, 0.70, 5000.0, False, True, proxy_mat)
    bumper.SetName("vehicle_front_collision_proxy")
    bumper.SetFixed(True)
    system.AddBody(bumper)
    update_bumper_proxy(bumper, vehicle.GetChassis().GetBody())
    return vehicle, terrain, cargo, bumper


def simulate(duration: float, step: float, sample_dt: float) -> dict:
    vehicle, terrain, cargo, bumper = build_system()
    initial_cargo = {body.GetName(): vec_to_list(body.GetPos()) for body in cargo}
    samples = []
    max_speed = 0.0
    max_cargo_disp = 0.0
    min_vehicle_cargo = 1e9
    nan_detected = False
    next_sample = 0.0

    while vehicle.GetSystem().GetChTime() < duration:
        time = vehicle.GetSystem().GetChTime()
        inputs = driver_inputs(time)
        chassis = vehicle.GetChassis().GetBody()
        update_bumper_proxy(bumper, chassis)

        terrain.Synchronize(time)
        vehicle.Synchronize(time, inputs, terrain)
        terrain.Advance(step)
        vehicle.Advance(step)

        pos = chassis.GetPos()
        vel = chassis.GetPosDt()
        speed = float(vel.Length())
        max_speed = max(max_speed, speed)
        min_vehicle_cargo = min(min_vehicle_cargo, min_distance_to_cargo(bumper.GetPos(), cargo))

        for body in cargo:
            start = initial_cargo[body.GetName()]
            p = body.GetPos()
            disp = math.dist(start, vec_to_list(p))
            max_cargo_disp = max(max_cargo_disp, disp)
            values = [p.x, p.y, p.z, vel.x, vel.y, vel.z]
            if any(not math.isfinite(float(v)) for v in values):
                nan_detected = True

        if time + 1e-12 >= next_sample:
            tire_force_z = None
            try:
                tf = vehicle.GetVehicle().GetTire(0, veh.LEFT).ReportTireForce(terrain)
                tire_force_z = float(tf.force.z)
            except Exception:
                tire_force_z = None
            samples.append(
                {
                    "t": round(float(time), 6),
                    "driver": {
                        "throttle": float(inputs.m_throttle),
                        "steering": float(inputs.m_steering),
                        "braking": float(inputs.m_braking),
                    },
                    "vehicle": {
                        "pos": vec_to_list(pos),
                        "rot": quat_to_list(chassis.GetRot()),
                        "vel": vec_to_list(vel),
                        "speed": speed,
                        "front_proxy_pos": vec_to_list(bumper.GetPos()),
                        "tire_force_z_fl": tire_force_z,
                    },
                    "cargo": {
                        body.GetName(): {
                            "pos": vec_to_list(body.GetPos()),
                            "rot": quat_to_list(body.GetRot()),
                            "vel": vec_to_list(body.GetPosDt()),
                        }
                        for body in cargo
                    },
                }
            )
            next_sample += sample_dt

    final_pos = vehicle.GetChassis().GetBody().GetPos()
    start_pos = samples[0]["vehicle"]["pos"]
    travel = math.dist(start_pos[:2], [final_pos.x, final_pos.y])
    cargo_moved = 0
    cargo_displacements = {}
    for body in cargo:
        disp = math.dist(initial_cargo[body.GetName()], vec_to_list(body.GetPos()))
        cargo_displacements[body.GetName()] = disp
        if disp >= 0.10:
            cargo_moved += 1

    gates = {
        "vehicle_travel_distance_m": travel,
        "max_vehicle_speed_mps": max_speed,
        "cargo_bodies_moved": cargo_moved,
        "max_cargo_displacement_m": max_cargo_disp,
        "min_vehicle_cargo_distance_m": min_vehicle_cargo,
        "simulation_has_no_nan": not nan_detected,
    }
    passed = (
        gates["vehicle_travel_distance_m"] >= 8.0
        and gates["max_vehicle_speed_mps"] >= 2.0
        and gates["cargo_bodies_moved"] >= 2
        and gates["max_cargo_displacement_m"] >= 0.25
        and gates["min_vehicle_cargo_distance_m"] <= 0.75
        and gates["simulation_has_no_nan"]
    )
    return {
        "metadata": {
            "demo_id": "port_dock_vehicle_dynamics_v1",
            "duration": duration,
            "step": step,
            "sample_dt": sample_dt,
            "world_frame": "Chrono vehicle Z-up: X forward, Y left, Z up",
        },
        "initial_cargo": initial_cargo,
        "samples": samples,
        "validation": {
            "passed": passed,
            "gates": gates,
            "cargo_displacements": cargo_displacements,
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=8.0)
    parser.add_argument("--step", type=float, default=0.003)
    parser.add_argument("--sample-dt", type=float, default=0.05)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    result = simulate(args.duration, args.step, args.sample_dt)
    (OUT / "trajectory.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (OUT / "validation_report.json").write_text(json.dumps(result["validation"], indent=2), encoding="utf-8")
    print(json.dumps(result["validation"], indent=2))
    return 0 if result["validation"]["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
