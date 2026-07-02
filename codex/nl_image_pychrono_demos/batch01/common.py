from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

import pychrono.core as chrono


STEP = 1e-3


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def col(rgb: list[float] | tuple[float, float, float]) -> chrono.ChColor:
    return chrono.ChColor(float(rgb[0]), float(rgb[1]), float(rgb[2]))


def contact_material(friction: float = 0.45, restitution: float = 0.10) -> chrono.ChContactMaterialNSC:
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(float(friction))
    mat.SetRestitution(float(restitution))
    return mat


def set_color(body: chrono.ChBody, rgb: list[float] | tuple[float, float, float], alpha: float | None = None) -> None:
    try:
        shape = body.GetVisualShape(0)
    except Exception:
        return
    shape.SetColor(col(rgb))
    if alpha is not None:
        mat = chrono.ChVisualMaterial()
        mat.SetDiffuseColor(col(rgb))
        mat.SetOpacity(float(alpha))
        shape.SetMaterial(0, mat)


def quat_from_spec(spec: dict[str, Any] | None) -> chrono.ChQuaterniond:
    if not spec:
        return chrono.ChQuaterniond(1, 0, 0, 0)
    axis = spec.get("axis", [0, 0, 1])
    angle = float(spec.get("angle", 0.0))
    return chrono.QuatFromAngleAxis(angle, vec(axis[0], axis[1], axis[2]))


def add_body(system: chrono.ChSystemNSC, item: dict[str, Any], default_mat: chrono.ChContactMaterialNSC) -> chrono.ChBody:
    typ = item["type"]
    density = float(item.get("density", 600.0))
    collide = bool(item.get("collision", True))
    mat = default_mat
    if "friction" in item or "restitution" in item:
        mat = contact_material(item.get("friction", 0.45), item.get("restitution", 0.10))

    if typ == "box":
        sx, sy, sz = item["size"]
        body = chrono.ChBodyEasyBox(float(sx), float(sy), float(sz), density, True, collide, mat)
    elif typ == "sphere":
        body = chrono.ChBodyEasySphere(float(item["radius"]), density, True, collide, mat)
    elif typ == "cylinder":
        axis_name = item.get("axis", "Y").upper()
        axis = {"X": chrono.ChAxis_X, "Y": chrono.ChAxis_Y, "Z": chrono.ChAxis_Z}[axis_name]
        body = chrono.ChBodyEasyCylinder(axis, float(item["radius"]), float(item["height"]), density, True, collide, mat)
    else:
        raise ValueError(f"unknown primitive type {typ!r}")

    body.SetName(str(item.get("name", typ)))
    p = item.get("pos", [0, 0, 0])
    body.SetPos(vec(p[0], p[1], p[2]))
    body.SetRot(quat_from_spec(item.get("rot")))
    if item.get("fixed", False):
        body.SetFixed(True)
    if "mass" in item:
        body.SetMass(float(item["mass"]))
    if "inertia" in item:
        ix, iy, iz = item["inertia"]
        body.SetInertiaXX(vec(ix, iy, iz))
    if "linvel" in item:
        vx, vy, vz = item["linvel"]
        body.SetPosDt(vec(vx, vy, vz))
    if "angvel" in item:
        wx, wy, wz = item["angvel"]
        body.SetAngVelParent(vec(wx, wy, wz))
    set_color(body, item.get("color", [0.55, 0.60, 0.65]), item.get("alpha"))
    system.AddBody(body)
    return body


def add_tsda(system: chrono.ChSystemNSC, bodies: dict[str, chrono.ChBody], link: dict[str, Any]) -> None:
    a = bodies[link["body_a"]]
    b = bodies[link["body_b"]]
    spring = chrono.ChLinkTSDA()
    pa = link.get("point_a", [0, 0, 0])
    pb = link.get("point_b", [0, 0, 0])
    spring.Initialize(a, b, True, vec(pa[0], pa[1], pa[2]), vec(pb[0], pb[1], pb[2]))
    spring.SetRestLength(float(link.get("rest_length", 1.0)))
    spring.SetSpringCoefficient(float(link.get("k", 50.0)))
    spring.SetDampingCoefficient(float(link.get("c", 1.0)))
    system.AddLink(spring)
    visual = chrono.ChVisualShapeSpring(float(link.get("radius", 0.025)), int(link.get("turns", 80)), int(link.get("resolution", 12)))
    visual.SetColor(col(link.get("color", [0.10, 0.45, 0.75])))
    spring.AddVisualShape(visual)


def add_revolute(system: chrono.ChSystemNSC, bodies: dict[str, chrono.ChBody], link: dict[str, Any]) -> None:
    body = bodies[link["body"]]
    ground = bodies[link.get("ground", "ground")]
    p = link["pivot"]
    joint = chrono.ChLinkLockRevolute()
    joint.Initialize(body, ground, chrono.ChFramed(vec(p[0], p[1], p[2]), quat_from_spec(link.get("rot"))))
    system.AddLink(joint)


def add_speed_motor(system: chrono.ChSystemNSC, bodies: dict[str, chrono.ChBody], link: dict[str, Any]) -> None:
    body = bodies[link["body"]]
    ground = bodies[link.get("ground", "ground")]
    p = link["pivot"]
    motor = chrono.ChLinkMotorRotationSpeed()
    motor.Initialize(body, ground, chrono.ChFramed(vec(p[0], p[1], p[2]), quat_from_spec(link.get("rot"))))
    motor.SetSpeedFunction(chrono.ChFunctionConst(float(link.get("speed", 1.0))))
    system.AddLink(motor)


def configure_system(scene: dict[str, Any]) -> chrono.ChSystemNSC:
    system = chrono.ChSystemNSC()
    g = scene.get("gravity", [0, -9.81, 0])
    system.SetGravitationalAcceleration(vec(g[0], g[1], g[2]))
    if hasattr(chrono.ChCollisionSystem, "Type_BULLET"):
        system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    if hasattr(system.GetSolver(), "AsIterative"):
        system.GetSolver().AsIterative().SetMaxIterations(int(scene.get("solver_iterations", 60)))
    return system


def build_scene(scene: dict[str, Any]) -> tuple[chrono.ChSystemNSC, dict[str, chrono.ChBody]]:
    system = configure_system(scene)
    default_mat = contact_material(scene.get("friction", 0.50), scene.get("restitution", 0.12))
    bodies: dict[str, chrono.ChBody] = {}

    ground_spec = scene.get(
        "ground",
        {"name": "ground", "type": "box", "size": [14, 0.25, 10], "pos": [0, -0.15, 0], "fixed": True, "color": [0.28, 0.31, 0.34]},
    )
    bodies["ground"] = add_body(system, ground_spec, default_mat)

    for item in scene.get("bodies", []):
        body = add_body(system, item, default_mat)
        bodies[str(item.get("name", item["type"]))] = body

    for link in scene.get("springs", []):
        add_tsda(system, bodies, link)
    for link in scene.get("revolutes", []):
        add_revolute(system, bodies, link)
    for link in scene.get("motors", []):
        add_speed_motor(system, bodies, link)

    return system, bodies


def finite_body_state(body: chrono.ChBody) -> bool:
    p = body.GetPos()
    return all(math.isfinite(v) for v in (p.x, p.y, p.z))


def summarize(scene: dict[str, Any], system: chrono.ChSystemNSC, bodies: dict[str, chrono.ChBody]) -> str:
    tracked = scene.get("track", [])
    parts = [
        f"demo={scene['id']}",
        f"t={system.GetChTime():.3f}",
        f"bodies={system.GetNumBodies()}",
        f"links={system.GetNumLinks()}",
    ]
    if hasattr(system.GetContactContainer(), "GetNumContacts"):
        parts.append(f"contacts={system.GetContactContainer().GetNumContacts()}")
    for name in tracked[:6]:
        if name in bodies:
            p = bodies[name].GetPos()
            parts.append(f"{name}=({p.x:+.3f},{p.y:+.3f},{p.z:+.3f})")
    return "  ".join(parts)


def apply_cutaway_visuals(scene: dict[str, Any], bodies: dict[str, chrono.ChBody]) -> None:
    if scene.get("cutaway_visuals", True) is False:
        return
    for name, body in bodies.items():
        lname = name.lower()
        if lname not in {"back_wall", "left_wall", "right_wall"}:
            continue
        try:
            body.GetVisualShape(0).SetVisible(False)
        except Exception:
            pass


def visual_camera(scene: dict[str, Any], bodies: dict[str, chrono.ChBody]) -> tuple[list[float], list[float]]:
    tracked = [bodies[name].GetPos() for name in scene.get("track", []) if name in bodies]
    if tracked and scene.get("auto_camera", True) is not False:
        cx = sum(p.x for p in tracked) / len(tracked)
        cy = sum(p.y for p in tracked) / len(tracked)
        cz = sum(p.z for p in tracked) / len(tracked)
        target = [cx, max(0.55, min(1.35, cy)), cz]
        offset = scene.get("camera_offset", [4.0, 2.5, 4.2])
        cam = [target[0] + offset[0], target[1] + offset[1], target[2] + offset[2]]
        return cam, target
    cam = scene.get("camera", [6, 4, 7])
    target = scene.get("camera_target", [0, 0.7, 0])
    return cam, target


def simulate_headless(scene: dict[str, Any], duration: float, step: float) -> None:
    system, bodies = build_scene(scene)
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
    bad = [name for name, body in bodies.items() if not finite_body_state(body)]
    if bad:
        raise RuntimeError(f"non-finite body state: {bad[:5]}")
    print(summarize(scene, system, bodies))


def run_visual(scene: dict[str, Any], duration: float, step: float, snapshot: str | None = None, snapshot_time: float = 0.08) -> None:
    import pychrono.irrlicht as chronoirr

    system, bodies = build_scene(scene)
    apply_cutaway_visuals(scene, bodies)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1280, 820)
    vis.SetWindowTitle(scene.get("title", scene["id"]))
    vis.Initialize()
    vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    vis.AddSkyBox()
    cam, target = visual_camera(scene, bodies)
    try:
        vis.AddCamera(vec(cam[0], cam[1], cam[2]), vec(target[0], target[1], target[2]))
    except TypeError:
        vis.AddCamera(vec(cam[0], cam[1], cam[2]))
    vis.AddTypicalLights()

    next_log = 0.0
    wrote_snapshot = False
    while vis.Run():
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if snapshot and not wrote_snapshot and system.GetChTime() >= snapshot_time:
            out = Path(snapshot)
            out.parent.mkdir(parents=True, exist_ok=True)
            vis.WriteImageToFile(str(out))
            print(f"snapshot={out}")
            wrote_snapshot = True
            break
        system.DoStepDynamics(step)
        if system.GetChTime() >= next_log:
            print(summarize(scene, system, bodies))
            next_log += float(scene.get("log_interval", 0.5))
        if duration > 0 and system.GetChTime() >= duration:
            break


def main(scene: dict[str, Any]) -> int:
    parser = argparse.ArgumentParser(description=scene.get("title", scene["id"]))
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=float(scene.get("duration", 1.2)))
    parser.add_argument("--step", type=float, default=float(scene.get("step", STEP)))
    parser.add_argument("--snapshot", type=str, default=None)
    parser.add_argument("--snapshot-time", type=float, default=0.08)
    args = parser.parse_args()

    print(scene.get("title", scene["id"]))
    print(scene.get("nl_prompt", ""))
    if args.no_vis:
        simulate_headless(scene, args.duration, args.step)
    else:
        run_visual(scene, args.duration, args.step, args.snapshot, args.snapshot_time)
    return 0
