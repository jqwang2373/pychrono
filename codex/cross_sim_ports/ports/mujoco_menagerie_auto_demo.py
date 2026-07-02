from __future__ import annotations

import argparse
import math
from pathlib import Path

import pychrono.core as chrono

from mjcf_asset_importer import build_system_from_mjcf, vec


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_STEP = 1.0e-3
DEFAULT_DURATION = 0.20


def _body_positions(system):
    positions = []
    for body in system.GetBodies():
        name = body.GetName()
        if name.startswith("auto stage"):
            continue
        pos = body.GetPos()
        positions.append((pos.x, pos.y, pos.z))
    return positions or [(0.0, 0.0, 0.0)]


def compute_bounds(system):
    positions = _body_positions(system)
    xs = [p[0] for p in positions]
    ys = [p[1] for p in positions]
    zs = [p[2] for p in positions]
    return (min(xs), max(xs), min(ys), max(ys), min(zs), max(zs))


def add_stage(system):
    xmin, xmax, ymin, ymax, zmin, zmax = compute_bounds(system)
    span_x = max(xmax - xmin, 0.45)
    span_y = max(ymax - ymin, 0.45)
    span_z = max(zmax - zmin, 0.25)
    span = max(span_x, span_y, span_z)
    floor_size = max(0.55, 1.10 * span)
    floor = chrono.ChBodyEasyBox(floor_size, floor_size, 0.018, 1000, True, False)
    floor.SetName("auto stage floor")
    floor.SetFixed(True)
    floor.EnableCollision(False)
    floor.SetPos(vec(0.5 * (xmin + xmax), 0.5 * (ymin + ymax), zmin - 0.012))
    floor.GetVisualShape(0).SetColor(chrono.ChColor(0.72, 0.73, 0.70))
    floor.GetVisualShape(0).SetOpacity(0.18)
    system.AddBody(floor)
    return floor


def camera_pose(system):
    xmin, xmax, ymin, ymax, zmin, zmax = compute_bounds(system)
    center = vec(0.5 * (xmin + xmax), 0.5 * (ymin + ymax), 0.5 * (zmin + zmax))
    span = max(xmax - xmin, ymax - ymin, zmax - zmin, 0.45)
    eye = vec(center.x + 0.95 * span, center.y - 1.35 * span, center.z + 0.75 * span)
    return eye, center


def build_demo_system(xml_path: str | Path):
    system, stats = build_system_from_mjcf(xml_path, visual_only=True)
    add_stage(system)
    system.Setup()
    return system, stats


def _add(a, b):
    return vec(a.x + b.x, a.y + b.y, a.z + b.z)


def _scale(v, s):
    return vec(v.x * s, v.y * s, v.z * s)


def _joint_motion(record, index, t):
    phase = t * 2.4 + 0.37 * index
    if record.joint_type == "hinge":
        amplitude = 0.24
        if record.joint_range:
            amplitude = min(0.24, 0.18 * max(0.0, record.joint_range[1] - record.joint_range[0]))
        return vec(0, 0, 0), chrono.QuatFromAngleAxis(amplitude * math.sin(phase), record.joint_axis)
    if record.joint_type == "slide":
        amplitude = 0.018
        if record.joint_range:
            amplitude = min(0.035, 0.18 * max(0.0, record.joint_range[1] - record.joint_range[0]))
        return _scale(record.joint_axis, amplitude * math.sin(phase)), chrono.ChQuaterniond(1, 0, 0, 0)
    return vec(0, 0, 0), chrono.ChQuaterniond(1, 0, 0, 0)


def apply_kinematic_motion(system, t):
    body_records = getattr(system, "_mjcf_body_records", [])
    geom_records = getattr(system, "_mjcf_geom_records", [])
    if not body_records or not geom_records:
        return

    world = {}
    by_path = {record.path: record for record in body_records}
    pending = list(body_records)
    index_by_path = {record.path: idx for idx, record in enumerate(body_records)}
    while pending:
        progressed = False
        for record in pending[:]:
            if record.parent_path and record.parent_path not in world:
                if record.parent_path in by_path:
                    continue
            parent_pos, parent_rot = world.get(record.parent_path, (vec(0, 0, 0), chrono.ChQuaterniond(1, 0, 0, 0)))
            joint_dp, joint_dr = _joint_motion(record, index_by_path[record.path], t)
            local_pos = _add(record.local_pos, joint_dp)
            local_rot = record.local_rot * joint_dr
            body_pos = _add(parent_pos, parent_rot.Rotate(local_pos))
            body_rot = parent_rot * local_rot
            world[record.path] = (body_pos, body_rot)
            pending.remove(record)
            progressed = True
        if not progressed:
            break

    for geom in geom_records:
        if geom.body_path not in world:
            continue
        body_pos, body_rot = world[geom.body_path]
        geom.body.SetPos(_add(body_pos, body_rot.Rotate(geom.local_pos)))
        geom.body.SetRot(body_rot * geom.local_rot)


def print_state(name, xml_path, system, stats):
    print(
        f"model={name}  source_xml={Path(xml_path).as_posix()}  source=MuJoCo-Menagerie  "
        f"mesh_assets={stats.mesh_assets}  materials={stats.materials}  mjcf_bodies={stats.bodies}  "
        f"geoms={stats.geoms}  mesh_geoms={stats.mesh_geoms}  primitive_geoms={stats.primitive_geoms}  "
        f"skipped_collision_geoms={stats.skipped_geoms}  chrono_bodies={stats.chrono_bodies}  "
        f"missing_assets={stats.missing_assets}  unsupported_geoms={stats.unsupported_geoms}  "
        f"system_bodies={system.GetNumBodies()}  t={system.GetChTime():.3f}"
    )


def simulate(xml_path, name, duration, step, motion):
    system, stats = build_demo_system(xml_path)
    while system.GetChTime() < duration:
        if motion == "kinematic":
            apply_kinematic_motion(system, system.GetChTime())
        system.DoStepDynamics(step)
    print_state(name, xml_path, system, stats)
    return system, stats


def run_visual(xml_path, name, duration, step, motion):
    import pychrono.irrlicht as chronoirr

    system, stats = build_demo_system(xml_path)
    eye, target = camera_pose(system)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    try:
        vis.SetCameraVertical(chrono.CameraVerticalDir_Z)
    except AttributeError:
        pass
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(f"PyChrono Menagerie port: {name}")
    try:
        vis.SetBackgroundColor(chrono.ChColor(0.94, 0.96, 0.98))
    except TypeError:
        pass
    vis.Initialize()
    vis.AddCamera(eye, target)
    vis.AddTypicalLights()

    printed = False
    while vis.Run() and system.GetChTime() < duration:
        if motion == "kinematic":
            apply_kinematic_motion(system, system.GetChTime())
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if not printed:
            print_state(name, xml_path, system, stats)
            printed = True
        system.DoStepDynamics(step)


def main(default_xml: Path | None = None, default_name: str | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--xml", default=str(default_xml) if default_xml else None, required=default_xml is None)
    parser.add_argument("--name", default=default_name)
    parser.add_argument("--duration", type=float, default=DEFAULT_DURATION)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    parser.add_argument("--motion", choices=["none", "kinematic"], default="none")
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()

    xml_path = Path(args.xml)
    if not xml_path.is_absolute():
        xml_path = REPO_ROOT / xml_path
    name = args.name or xml_path.parent.name
    print(f"Cross-sim visual asset port: MuJoCo Menagerie {name} MJCF -> PyChrono")
    if args.no_vis:
        simulate(xml_path, name, args.duration, args.step, args.motion)
    else:
        run_visual(xml_path, name, args.duration, args.step, args.motion)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
