from __future__ import annotations

import math

import pychrono.core as chrono


STEP = 1.0e-3


def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(float(r), float(g), float(b))


def material(friction: float = 0.9, restitution: float = 0.0) -> chrono.ChContactMaterialNSC:
    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(float(friction))
    mat.SetRestitution(float(restitution))
    mat.SetRollingFriction(0.002)
    mat.SetSpinningFriction(0.002)
    return mat


def set_shape_color(body: chrono.ChBody, tint: chrono.ChColor, opacity: float | None = None) -> None:
    try:
        shape = body.GetVisualShape(0)
    except Exception:
        return
    shape.SetColor(tint)
    if opacity is not None:
        shape.SetOpacity(float(opacity))


def add_ground(system: chrono.ChSystemNSC, name: str = "ground", size: tuple[float, float] = (2.2, 1.6)) -> chrono.ChBody:
    ground = chrono.ChBodyEasyBox(size[0], size[1], 0.04, 1000.0, True, True, material(1.1))
    ground.SetName(name)
    ground.SetFixed(True)
    ground.SetPos(vec(0.0, 0.0, -0.02))
    set_shape_color(ground, color(0.67, 0.68, 0.64), 0.46)
    system.AddBody(ground)
    return ground


def configure_system(gravity: bool = True) -> chrono.ChSystemNSC:
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0.0, 0.0, -9.81 if gravity else 0.0))
    return system


def run_visual(
    system: chrono.ChSystemNSC,
    title: str,
    duration: float,
    step: float,
    camera: chrono.ChVector3d,
    target: chrono.ChVector3d,
    log_fn=None,
    step_fn=None,
    log_interval: float = 0.25,
) -> None:
    import pychrono.irrlicht as chronoirr

    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1120, 760)
    vis.SetWindowTitle(title)
    vis.Initialize()
    try:
        vis.AddLogo(chrono.GetChronoDataFile("logo_pychrono_alpha.png"))
    except Exception:
        pass
    vis.AddSkyBox()
    vis.AddCamera(camera, target)
    vis.AddTypicalLights()

    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        if step_fn is not None:
            step_fn(system)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        if log_fn is not None and system.GetChTime() >= next_log:
            log_fn(system)
            next_log += log_interval
        system.DoStepDynamics(step)


def quat_yaw(rot: chrono.ChQuaterniond) -> float:
    # Robust enough for diagnostics on nearly level mobile-base demos.
    w, x, y, z = rot.e0, rot.e1, rot.e2, rot.e3
    return math.atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def assert_finite_system(system: chrono.ChSystemNSC) -> None:
    for body in system.GetBodies():
        pos = body.GetPos()
        if not all(math.isfinite(v) for v in (pos.x, pos.y, pos.z)):
            raise RuntimeError(f"non-finite body position for {body.GetName()}")
