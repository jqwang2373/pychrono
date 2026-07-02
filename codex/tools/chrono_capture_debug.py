from pathlib import Path

import pychrono.core as chrono
import pychrono.irrlicht as chronoirr


OUT = Path("/tmp/chrono_capture_debug")
OUT.mkdir(parents=True, exist_ok=True)

sys = chrono.ChSystemNSC()
sys.SetGravitationalAcceleration(chrono.ChVector3d(0, -9.81, 0))

mat = chrono.ChContactMaterialNSC()
ground = chrono.ChBodyEasyBox(4, 0.2, 3, 1000, True, True, mat)
ground.SetFixed(True)
ground.SetPos(chrono.ChVector3d(0, -0.1, 0))
ground.GetVisualShape(0).SetColor(chrono.ChColor(0.25, 0.28, 0.32))
sys.AddBody(ground)

box = chrono.ChBodyEasyBox(0.8, 0.8, 0.8, 1000, True, True, mat)
box.SetPos(chrono.ChVector3d(0, 0.6, 0))
box.GetVisualShape(0).SetColor(chrono.ChColor(0.8, 0.15, 0.1))
sys.AddBody(box)

sphere = chrono.ChBodyEasySphere(0.25, 1000, True, True, mat)
sphere.SetPos(chrono.ChVector3d(-1.1, 0.35, 0.2))
sphere.GetVisualShape(0).SetColor(chrono.ChColor(0.95, 0.7, 0.1))
sys.AddBody(sphere)

vis = chronoirr.ChVisualSystemIrrlicht()
vis.AttachSystem(sys)
vis.SetWindowSize(900, 650)
vis.SetWindowTitle("Codex capture debug")
vis.Initialize()
vis.SetImageOutput(True)
vis.SetImageOutputDirectory(str(OUT))
vis.AddSkyBox()
vis.AddCamera(chrono.ChVector3d(3, 2.2, 4), chrono.ChVector3d(0, 0.4, 0))
vis.AddTypicalLights()

for frame in range(160):
    if not vis.Run():
        break
    vis.BeginScene()
    vis.Render()
    if frame == 80:
        vis.WriteImageToFile(str(OUT / "before_end_scene.png"))
    vis.EndScene()
    if frame == 81:
        vis.WriteImageToFile(str(OUT / "after_end_scene.png"))
    sys.DoStepDynamics(1e-3)

print(f"debug_dir={OUT}")
