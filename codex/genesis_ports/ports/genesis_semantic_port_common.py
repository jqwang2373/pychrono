from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import pychrono.core as chrono


PORTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = PORTS_DIR.parents[2]
INVENTORY_PATH = REPO_ROOT / "codex" / "genesis_ports" / "catalog" / "genesis_examples_inventory.json"
GENESIS_ASSET_ROOT = REPO_ROOT / "external" / "genesis-world" / "genesis" / "assets"
CROSS_SIM_PORTS = REPO_ROOT / "codex" / "cross_sim_ports" / "ports"
DEFAULT_STEP = 1.0e-3
DEFAULT_DURATION = 0.20

if str(CROSS_SIM_PORTS) not in sys.path:
    sys.path.insert(0, str(CROSS_SIM_PORTS))


@dataclass
class PortScene:
    system: chrono.ChSystemNSC
    record: dict
    mode: str
    update: object | None = None
    printer: object | None = None
    camera_eye: chrono.ChVector3d | None = None
    camera_target: chrono.ChVector3d | None = None


def vec(x, y=None, z=None):
    if y is None:
        if hasattr(x, "x") and hasattr(x, "y") and hasattr(x, "z"):
            return chrono.ChVector3d(float(x.x), float(x.y), float(x.z))
        return chrono.ChVector3d(float(x[0]), float(x[1]), float(x[2]))
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def material(friction=0.55):
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(float(friction))
    return mat


def set_visual(body, tint, opacity=1.0):
    shape = body.GetVisualShape(0)
    if shape:
        shape.SetColor(tint)
        shape.SetOpacity(float(opacity))


def empty_accumulators(body):
    if hasattr(body, "EmptyAccumulators"):
        body.EmptyAccumulators()
    else:
        body.EmptyAccumulator(force_accumulator_index(body))


def force_accumulator_index(body):
    idx = getattr(body, "_genesis_force_accumulator", None)
    if idx is None:
        idx = body.AddAccumulator()
        setattr(body, "_genesis_force_accumulator", idx)
    return idx


def accumulate_force(body, force, point, local=False):
    try:
        body.AccumulateForce(force, point, local)
    except TypeError:
        body.AccumulateForce(force_accumulator_index(body), force, point, local)


def accumulate_torque(body, torque, local=False):
    try:
        body.AccumulateTorque(torque, local)
    except TypeError:
        body.AccumulateTorque(force_accumulator_index(body), torque, local)


def add_floor(system, size=4.0, z=-0.025, name="Genesis semantic floor"):
    floor = chrono.ChBodyEasyBox(size, size, 0.05, 1000, True, True, material(0.65))
    floor.SetName(name)
    floor.SetFixed(True)
    floor.SetPos(vec(0, 0, z))
    set_visual(floor, color(0.70, 0.72, 0.69), 0.45)
    system.AddBody(floor)
    return floor


class MutableSegment:
    def __init__(self, system, name, tint, thickness=4):
        self.body = chrono.ChBody()
        self.body.SetName(name)
        self.body.SetFixed(True)
        self.body.EnableCollision(False)
        self.shape = chrono.ChVisualShapeSegment()
        self.shape.SetMutable(True)
        self.shape.SetColor(tint)
        self.shape.SetThickness(thickness)
        self.body.AddVisualShape(self.shape)
        system.AddBody(self.body)

    def update(self, start, end):
        self.shape.SetLineGeometry(chrono.ChLineSegment(vec(start), vec(end)))
        self.body.UpdateVisualModel()


def add_box(system, name, size, pos, tint, collide=True, density=900.0, fixed=False):
    body = chrono.ChBodyEasyBox(size[0], size[1], size[2], density, True, collide, material())
    body.SetName(name)
    body.SetPos(vec(pos))
    body.SetFixed(bool(fixed))
    set_visual(body, tint)
    system.AddBody(body)
    return body


def add_sphere(system, name, radius, pos, tint, collide=True, density=900.0, fixed=False):
    body = chrono.ChBodyEasySphere(radius, density, True, collide, material())
    body.SetName(name)
    body.SetPos(vec(pos))
    body.SetFixed(bool(fixed))
    set_visual(body, tint)
    system.AddBody(body)
    return body


def add_cylinder(system, name, radius, height, pos, tint, axis=None, collide=True, density=900.0, fixed=False):
    axis = axis or chrono.ChAxis_Z
    body = chrono.ChBodyEasyCylinder(axis, radius, height, density, True, collide, material())
    body.SetName(name)
    body.SetPos(vec(pos))
    body.SetFixed(bool(fixed))
    set_visual(body, tint)
    system.AddBody(body)
    return body


def new_system(gravity=True):
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, -9.81 if gravity else 0.0))
    return system


def load_inventory() -> dict[str, dict]:
    payload = json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))
    return {record["example_id"]: record for record in payload["records"]}


def resolve_asset(ref: str) -> Path:
    path = Path(ref)
    if path.is_absolute():
        return path
    return GENESIS_ASSET_ROOT / path


def first_file_ref(record: dict, suffix: str) -> Path | None:
    for ref in record.get("file_refs", []):
        if ref.endswith(suffix):
            path = resolve_asset(ref)
            if path.exists():
                return path
    return None


def source_label(record: dict) -> str:
    return (
        f"id={record['example_id']} source={record['relative_path']} "
        f"portability={record['portability']} action={record['conversion_action']}"
    )


def print_common(scene: PortScene, extra: str = ""):
    system = scene.system
    suffix = f" {extra}" if extra else ""
    print(
        f"Genesis semantic PyChrono port {source_label(scene.record)} mode={scene.mode} "
        f"bodies={system.GetNumBodies()} links={system.GetNumLinks()} t={system.GetChTime():.4f}{suffix}"
    )


def build_pyramid_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=3.2)
    box_size = 0.25
    count = 0
    for i in range(5):
        for j in range(5 - i):
            pos = (-0.45 + box_size * (i + 0.5 * j), 0.0, 0.5 * box_size + box_size * j)
            tint = color(0.20 + 0.09 * i, 0.42 + 0.04 * j, 0.80 - 0.05 * i)
            add_box(system, f"Genesis pyramid cube {count}", (box_size, box_size, box_size), pos, tint)
            count += 1
    return PortScene(system, record, "rigid_pyramid", camera_eye=vec(1.1, -2.3, 1.2), camera_target=vec(0, 0, 0.55))


def build_tower_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=3.0)
    for k in range(12):
        angle = 0.5 * math.pi * (k % 2)
        body = add_box(
            system,
            f"Genesis tower brick {k}",
            (0.46, 0.16, 0.12),
            (0.0, 0.0, 0.08 + 0.125 * k),
            color(0.70, 0.36 + 0.02 * (k % 3), 0.22),
        )
        body.SetRot(chrono.QuatFromAngleZ(angle))
    return PortScene(system, record, "rigid_tower", camera_eye=vec(1.2, -2.5, 1.5), camera_target=vec(0, 0, 0.75))


def build_force_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=2.8)
    cube = add_box(system, "Genesis external force cube", (0.22, 0.22, 0.22), (0, 0, 0.9), color(0.12, 0.42, 0.85))

    def update(t):
        empty_accumulators(cube)
        dz = cube.GetPos().z - 0.45
        force = vec(-8.0 * cube.GetPos().x, 0.0, -35.0 * dz)
        accumulate_force(cube, force, cube.GetPos(), False)
        torque_sign = 1.0 if int((t + 0.05) / 0.10) % 2 == 0 else -1.0
        accumulate_torque(cube, vec(0, 0, 0.35 * torque_sign), False)

    def printer(scene):
        pos = cube.GetPos()
        print_common(scene, f"cube_pos=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f}) force_law=-k*(z-0.45)")

    return PortScene(system, record, "external_force_torque", update=update, printer=printer)


def build_generic_rigid_scene(record: dict) -> PortScene:
    if "pyramid" in record["example_id"]:
        return build_pyramid_scene(record)
    if "tower" in record["example_id"]:
        return build_tower_scene(record)
    if "apply_external_force_torque" in record["example_id"]:
        return build_force_scene(record)

    system = new_system(True)
    add_floor(system, size=3.2)
    add_box(system, "Genesis rigid reference box", (0.35, 0.25, 0.18), (-0.35, 0, 0.75), color(0.10, 0.42, 0.80))
    add_sphere(system, "Genesis rigid reference sphere", 0.16, (0.28, 0.02, 1.05), color(0.88, 0.22, 0.14))
    add_cylinder(system, "Genesis rigid reference cylinder", 0.12, 0.34, (0.05, 0.26, 0.95), color(0.16, 0.58, 0.32))
    return PortScene(system, record, "generic_rigid_contact", camera_eye=vec(1.2, -2.2, 1.1), camera_target=vec(0, 0, 0.45))


def build_surrogate_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=3.5)
    soft_like = "cloth" in record["example_id"] or "pbd" in record["example_id"]
    fluid_like = "sph" in record["example_id"] or "liquid" in record["example_id"] or "water" in record["example_id"]
    if soft_like:
        for i in range(6):
            for j in range(4):
                add_sphere(
                    system,
                    f"Genesis cloth surrogate node {i}-{j}",
                    0.035,
                    (-0.35 + 0.14 * i, -0.2 + 0.14 * j, 0.85 + 0.02 * math.sin(i)),
                    color(0.12, 0.44, 0.86),
                    collide=True,
                    density=350.0,
                )
    elif fluid_like:
        for i in range(20):
            x = -0.32 + 0.16 * (i % 5)
            y = -0.18 + 0.12 * ((i // 5) % 4)
            z = 0.35 + 0.08 * (i // 10)
            add_sphere(system, f"Genesis fluid surrogate particle {i}", 0.045, (x, y, z), color(0.08, 0.42, 0.86), density=500.0)
        add_box(system, "Genesis fluid container back wall", (1.0, 0.04, 0.48), (0, 0.34, 0.22), color(0.45, 0.48, 0.50), fixed=True)
    else:
        add_box(system, "Genesis deformable surrogate body", (0.42, 0.32, 0.22), (0, 0, 0.75), color(0.72, 0.28, 0.64))
        add_sphere(system, "Genesis coupling rigid probe", 0.12, (0.38, 0.0, 1.0), color(0.92, 0.54, 0.12))

    def printer(scene):
        print_common(scene, "surrogate_semantics=soft/fluid/deformable approximated by bounded rigid particles")

    return PortScene(system, record, "soft_fluid_surrogate", printer=printer)


def build_drone_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=3.0)
    chassis = add_box(system, "Genesis CF2X quadrotor chassis surrogate", (0.18, 0.10, 0.045), (0, 0, 0.28), color(0.18, 0.20, 0.22), False, 420.0)
    chassis.SetMass(0.035)
    rotor_offsets = [vec(0.14, 0.14, 0.03), vec(-0.14, 0.14, 0.03), vec(-0.14, -0.14, 0.03), vec(0.14, -0.14, 0.03)]
    markers = [
        add_cylinder(system, f"Genesis rotor disk {i}", 0.055, 0.01, (0, 0, 0), color(0.08, 0.40, 0.84), collide=False, fixed=True)
        for i in range(4)
    ]
    thrust_lines = [MutableSegment(system, f"Genesis rotor thrust cue {i}", color(0.04, 0.80, 0.95), 5) for i in range(4)]
    mast = add_cylinder(system, "Genesis quadrotor height cue", 0.006, 0.55, (0.0, -0.32, 0.275), color(0.92, 0.55, 0.08), collide=False, fixed=True)
    base = chassis.GetMass() * 9.81 / 4.0

    def update(t):
        empty_accumulators(chassis)
        commands = [1.0 + 0.08 * math.sin(5.0 * t + i * 1.7) for i in range(4)]
        for offset, marker, thrust_line, command in zip(rotor_offsets, markers, thrust_lines, commands):
            world = chassis.GetPos() + chassis.GetRot().Rotate(offset)
            marker.SetPos(world)
            marker.SetRot(chassis.GetRot() * chrono.QuatFromAngleZ(40.0 * t * command))
            marker.UpdateVisualModel()
            thrust_line.update(world, world + vec(0, 0, 0.18 * command))
            accumulate_force(chassis, vec(0, 0, base * command), world, False)
        mast.UpdateVisualModel()

    def printer(scene):
        pos = chassis.GetPos()
        vel = chassis.GetPosDt()
        print_common(scene, f"quadrotor_pos=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f}) vz={vel.z:+.4f} thrust_model=4xRPM_proxy")

    return PortScene(system, record, "drone_force_dynamics", update=update, printer=printer, camera_eye=vec(0.72, -0.92, 0.70), camera_target=vec(0, 0, 0.30))


def build_serial_arm_fallback(record: dict) -> PortScene:
    system = new_system(False)
    add_floor(system, size=2.8)
    base = add_cylinder(system, "Genesis robot base surrogate", 0.14, 0.10, (0, 0, 0.05), color(0.38, 0.38, 0.38), fixed=True)
    links = []
    lengths = [0.32, 0.30, 0.26, 0.22, 0.16, 0.13, 0.10]
    colors = [color(0.88, 0.18, 0.14), color(0.12, 0.44, 0.82), color(0.18, 0.62, 0.28), color(0.88, 0.55, 0.12)]
    z = 0.18
    for i, length in enumerate(lengths):
        body = add_box(system, f"Genesis serial robot link {i}", (0.065, 0.065, length), (0.0, 0.0, z + 0.5 * length), colors[i % len(colors)], collide=False, fixed=True)
        links.append(body)
        z += length * 0.72
    tool = add_sphere(system, "Genesis robot TCP surrogate", 0.045, (0.0, 0.0, z + 0.08), color(0.96, 0.06, 0.04), collide=False, fixed=True)

    def update(t):
        angle_sum = 0.0
        base_z = 0.16
        xy = vec(0, 0, base_z)
        for i, body in enumerate(links):
            angle_sum += 0.22 * math.sin(1.2 * t + 0.5 * i)
            length = lengths[i]
            center = vec(0.10 * math.sin(angle_sum), 0.10 * math.cos(angle_sum), base_z + 0.5 * length)
            body.SetPos(center)
            body.SetRot(chrono.QuatFromAngleY(0.28 * math.sin(1.2 * t + i)))
            body.UpdateVisualModel()
            base_z += length * 0.72
        tool.SetPos(vec(0.16 * math.sin(angle_sum), 0.16 * math.cos(angle_sum), base_z + 0.08))
        tool.UpdateVisualModel()

    def printer(scene):
        pos = tool.GetPos()
        print_common(scene, f"semantic_robot_links={len(links)} tcp=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f})")

    return PortScene(system, record, "serial_robot_semantic_fallback", update=update, printer=printer)


def build_quadruped_scene(record: dict) -> PortScene:
    system = new_system(True)
    add_floor(system, size=3.2)
    trunk = add_box(system, "Genesis quadruped trunk surrogate", (0.52, 0.24, 0.13), (0, 0, 0.46), color(0.16, 0.18, 0.20), collide=False, density=500.0)
    trunk.SetMass(7.0)
    feet = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            hip = add_sphere(system, f"Genesis quadruped hip {sx},{sy}", 0.035, (0.20 * sx, 0.12 * sy, 0.42), color(0.82, 0.16, 0.12), collide=False, fixed=True)
            knee = add_sphere(system, f"Genesis quadruped knee {sx},{sy}", 0.028, (0.24 * sx, 0.16 * sy, 0.26), color(0.12, 0.44, 0.82), collide=False, fixed=True)
            foot = add_sphere(system, f"Genesis quadruped contact foot {sx},{sy}", 0.045, (0.25 * sx, 0.17 * sy, 0.08), color(0.08, 0.08, 0.08), collide=True)
            upper = MutableSegment(system, f"Genesis quadruped upper leg {sx},{sy}", color(0.86, 0.18, 0.12), 6)
            lower = MutableSegment(system, f"Genesis quadruped lower leg {sx},{sy}", color(0.08, 0.36, 0.82), 6)
            feet.append((sx, sy, hip, knee, foot, upper, lower))

    def update(t):
        empty_accumulators(trunk)
        accumulate_force(trunk, vec(0, 0, trunk.GetMass() * 9.81), trunk.GetPos(), False)
        for sx, sy, hip, knee, foot, upper, lower in feet:
            phase = 2.8 * t + (0 if sx * sy > 0 else math.pi)
            hip.SetPos(trunk.GetPos() + vec(0.20 * sx, 0.12 * sy, -0.04))
            knee.SetPos(trunk.GetPos() + vec(0.24 * sx, 0.15 * sy, -0.20 + 0.03 * math.sin(phase)))
            foot.SetPos(trunk.GetPos() + vec(0.25 * sx, 0.17 * sy, -0.38 + 0.05 * max(0.0, math.sin(phase))))
            upper.update(hip.GetPos(), knee.GetPos())
            lower.update(knee.GetPos(), foot.GetPos())
            for marker in (hip, knee, foot):
                marker.UpdateVisualModel()

    def printer(scene):
        pos = trunk.GetPos()
        print_common(scene, f"quadruped_trunk=({pos.x:+.4f},{pos.y:+.4f},{pos.z:+.4f}) feet=4 gait=trotting_proxy")

    return PortScene(system, record, "quadruped_semantic_dynamics", update=update, printer=printer, camera_eye=vec(0.78, -1.10, 0.72), camera_target=vec(0.02, 0.0, 0.30))


def try_build_mjcf_asset_scene(record: dict) -> PortScene | None:
    xml_path = first_file_ref(record, ".xml")
    if xml_path is None:
        return None
    try:
        from mjcf_asset_importer import build_system_from_mjcf
        from mujoco_menagerie_auto_demo import add_stage, apply_kinematic_motion, camera_pose
    except Exception:
        return None
    try:
        system, stats = build_system_from_mjcf(xml_path, visual_only=True)
        add_stage(system)
        system.Setup()
    except Exception as exc:
        record = dict(record)
        record["mjcf_import_error"] = str(exc)
        return build_serial_arm_fallback(record)
    eye, target = camera_pose(system)

    def update(t):
        apply_kinematic_motion(system, t)

    def printer(scene):
        print_common(
            scene,
            f"mjcf={xml_path.relative_to(REPO_ROOT).as_posix()} geoms={stats.geoms} mesh_geoms={stats.mesh_geoms} "
            f"primitive_geoms={stats.primitive_geoms} missing_assets={stats.missing_assets} unsupported={stats.unsupported_geoms}",
        )

    return PortScene(system, record, "mjcf_asset_kinematic_import", update=update, printer=printer, camera_eye=eye, camera_target=target)


def build_robot_scene(record: dict) -> PortScene:
    lower = record["example_id"].lower() + " " + " ".join(record.get("file_refs", [])).lower()
    if "go2" in lower or "anymal" in lower or "quadruped" in lower:
        return build_quadruped_scene(record)
    if record["conversion_action"] == "mjcf_semantic_robot_port":
        scene = try_build_mjcf_asset_scene(record)
        if scene is not None:
            return scene
    return build_serial_arm_fallback(record)


def build_sensor_scene(record: dict) -> PortScene:
    scene = build_robot_scene(record) if ("franka" in record["example_id"].lower() or "go2" in record["example_id"].lower()) else build_generic_rigid_scene(record)

    def printer(sensor_scene):
        system = sensor_scene.system
        signal = 0.0
        if system.GetNumBodies() > 0:
            for body in system.GetBodies():
                p = body.GetPos()
                signal += abs(p.x) + abs(p.y) + abs(p.z)
        print_common(sensor_scene, f"sensor_proxy_signal={signal:.6f} sensor_flags={','.join(record.get('sensors', [])) or 'diagnostic'}")

    scene.mode = "sensor_diagnostic_proxy"
    scene.printer = printer
    return scene


def build_visual_scene(record: dict) -> PortScene:
    scene = build_generic_rigid_scene(record)
    scene.mode = "visual_scene_physics_proxy"
    return scene


def build_metadata_scene(record: dict) -> PortScene:
    system = new_system(False)
    add_floor(system, size=2.2)
    add_box(system, "Genesis metadata-only blocked source marker", (0.45, 0.08, 0.25), (0, 0, 0.18), color(0.72, 0.22, 0.20), collide=False, fixed=True)

    def printer(scene):
        print_common(scene, "metadata_only=true reason=external_policy_training_or_unported_runtime_harness")

    return PortScene(system, record, "metadata_only_record", printer=printer)


def build_scene(record: dict) -> PortScene:
    action = record["conversion_action"]
    if action == "rigid_contact_dynamics_port":
        return build_generic_rigid_scene(record)
    if action in {"mjcf_semantic_robot_port", "urdf_import_or_semantic_port"}:
        return build_robot_scene(record)
    if action == "drone_force_dynamics_port":
        return build_drone_scene(record)
    if action == "semantic_surrogate_port":
        return build_surrogate_scene(record)
    if action == "sensor_diagnostic_port":
        return build_sensor_scene(record)
    if action == "visual_scene_port":
        return build_visual_scene(record)
    if action == "metadata_only":
        return build_metadata_scene(record)
    return build_metadata_scene(record)


def simulate(scene: PortScene, duration: float, step: float):
    while scene.system.GetChTime() < duration:
        if scene.update is not None:
            scene.update(scene.system.GetChTime())
        scene.system.DoStepDynamics(step)
    if scene.printer is not None:
        scene.printer(scene)
    else:
        print_common(scene)


def run_visual(scene: PortScene, duration: float, step: float):
    import pychrono.irrlicht as chronoirr

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(scene.system)
    try:
        vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    except AttributeError:
        pass
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(f"Genesis-to-PyChrono: {scene.record['example_id']}")
    vis.Initialize()
    logo = chrono.GetChronoDataFile("logo_pychrono_alpha.png")
    try:
        vis.AddLogo(logo)
    except Exception:
        pass
    vis.AddSkyBox()
    vis.AddTypicalLights()
    eye = scene.camera_eye or vec(1.4, -2.2, 1.2)
    target = scene.camera_target or vec(0, 0, 0.35)
    vis.AddCamera(eye, target)
    printed = False
    while vis.Run() and scene.system.GetChTime() < duration:
        if scene.update is not None:
            scene.update(scene.system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if not printed:
            if scene.printer is not None:
                scene.printer(scene)
            else:
                print_common(scene)
            printed = True
        scene.system.DoStepDynamics(step)


def main_for_example(example_id: str):
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=DEFAULT_DURATION)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    records = load_inventory()
    if example_id not in records:
        raise SystemExit(f"unknown Genesis example id: {example_id}")
    scene = build_scene(records[example_id])
    if args.no_vis:
        simulate(scene, args.duration, args.step)
    else:
        run_visual(scene, args.duration, args.step)
