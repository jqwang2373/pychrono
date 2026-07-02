import math
from pathlib import Path

import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


out = Path("/tmp/chrono_single_pendulum_capture.png")

sys = chrono.ChSystemNSC()
sys.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

ground = chrono.ChBody()
sys.Add(ground)
ground.SetFixed(True)
ground.EnableCollision(False)

pivot_shape = chrono.ChVisualShapeCylinder(0.2, 0.4)
ground.AddVisualShape(pivot_shape, chrono.ChFramed(chrono.ChVector3d(0, 0, 1)))

pend = chrono.ChBody()
sys.AddBody(pend)
pend.SetFixed(False)
pend.EnableCollision(False)
pend.SetMass(1)
pend.SetInertiaXX(chrono.ChVector3d(0.2, 1, 1))

rod_shape = chrono.ChVisualShapeCylinder(0.2, 2)
rod_shape.SetColor(chrono.ChColor(0.6, 0, 0))
pend.AddVisualShape(
    rod_shape,
    chrono.ChFramed(chrono.VNULL, chrono.QuatFromAngleY(chrono.CH_PI_2)),
)

pend.SetPos(chrono.ChVector3d(1, 0, 1))

rev = chrono.ChLinkLockRevolute()
rev.Initialize(
    ground,
    pend,
    chrono.ChFramed(
        chrono.ChVector3d(0, 0, 1),
        chrono.ChQuaterniond(1, 0, 0, 0),
    ),
)
sys.AddLink(rev)

vis = chronoirr.ChVisualSystemIrrlicht()
vis.AttachSystem(sys)
vis.SetWindowSize(1024, 768)
vis.SetWindowTitle("Codex capture: single pendulum")
vis.Initialize()
vis.SetImageOutputDirectory("/tmp")
vis.AddSkyBox()
vis.AddCamera(chrono.ChVector3d(0, 3, 6))
vis.AddTypicalLights()

captured = False
for frame in range(180):
    if not vis.Run():
        break

    vis.BeginScene()
    vis.Render()
    vis.EndScene()
    if frame == 120:
        vis.WriteImageToFile(str(out))
        captured = True

    sys.DoStepDynamics(1e-3)

pos = pend.GetPos()
vel = pend.GetPosDt()
print(f"captured={captured} path={out} exists={out.exists()}")
print(f"time={sys.GetChTime():.6f}")
print(f"pos=({pos.x:.6f}, {pos.y:.6f}, {pos.z:.6f})")
print(f"vel=({vel.x:.6f}, {vel.y:.6f}, {vel.z:.6f})")
