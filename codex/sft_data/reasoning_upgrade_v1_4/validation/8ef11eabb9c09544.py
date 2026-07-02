import argparse
import math

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"

STEP = 2.0e-3
MESH_FILE = "models/bulldozer/shoe_view.obj"
AUX_COM_OFFSET = chrono.ChVector3d(0.12, 0, 0)


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def build_mesh():
    mesh = chrono.ChTriangleMeshConnected()
    mesh.LoadWavefrontMesh(chrono.GetChronoDataFile(MESH_FILE))
    mesh.Transform(vec(0.01, 0, 0), chrono.ChMatrix33d(1))
    return mesh


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(0.001)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.001)

    mat = chrono.ChContactMaterialNSC()
    mat.SetFriction(0.45)

    floor = chrono.ChBodyEasyBox(3, 0.2, 3, 1000.0, True, True, mat)
    floor.SetName("fixed collision floor")
    floor.SetFixed(True)
    floor.SetPos(vec(0, -0.15, 0))
    floor.GetVisualShape(0).SetColor(color(0.20, 0.25, 0.65))
    system.Add(floor)

    easy_mesh = chrono.ChBodyEasyMesh(chrono.GetChronoDataFile(MESH_FILE), 7000.0, True, True, True, mat)
    easy_mesh.SetName("automatic mesh body")
    easy_mesh.SetPos(vec(0.55, 0.55, 0))
    easy_mesh.GetVisualShape(0).SetColor(color(0.18, 0.58, 0.25))
    system.Add(easy_mesh)

    aux_mesh = chrono.ChBodyAuxRef()
    aux_mesh.SetName("manual aux-ref mesh body")
    aux_mesh.SetMass(16.0)
    aux_mesh.SetInertiaXX(vec(0.270, 0.400, 0.427))
    aux_mesh.SetInertiaXY(vec(0.057, 0.037, -0.062))
    aux_mesh.SetFrameCOMToRef(chrono.ChFramed(AUX_COM_OFFSET, chrono.QUNIT))
    aux_mesh.SetFrameRefToAbs(chrono.ChFramed(vec(-0.25, 0.55, 0), chrono.QUNIT))

    visual_mesh = build_mesh()
    visual_shape = chrono.ChVisualShapeTriangleMesh()
    visual_shape.SetMesh(visual_mesh)
    visual_shape.SetColor(color(0.68, 0.22, 0.18))
    aux_mesh.AddVisualShape(visual_shape)

    collision_mesh = build_mesh()
    collision_shape = chrono.ChCollisionShapeTriangleMesh(mat, collision_mesh, False, False)
    aux_mesh.AddCollisionShape(collision_shape)
    aux_mesh.EnableCollision(True)
    system.Add(aux_mesh)

    return system, {"floor": floor, "easy_mesh": easy_mesh, "aux_mesh": aux_mesh}


def run_no_vis(duration, step):
    system, items = build_system()
    max_contacts = 0
    min_easy_y = items["easy_mesh"].GetPos().y
    min_aux_y = items["aux_mesh"].GetPos().y
    while system.GetChTime() < duration - 1e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        max_contacts = max(max_contacts, system.GetNumContacts())
        min_easy_y = min(min_easy_y, items["easy_mesh"].GetPos().y)
        min_aux_y = min(min_aux_y, items["aux_mesh"].GetPos().y)

    easy = items["easy_mesh"]
    aux = items["aux_mesh"]
    print(
        f"t={system.GetChTime():.4f} easy_pos=({easy.GetPos().x:+.6f},{easy.GetPos().y:+.6f},{easy.GetPos().z:+.6f}) "
        f"aux_pos=({aux.GetPos().x:+.6f},{aux.GetPos().y:+.6f},{aux.GetPos().z:+.6f}) "
        f"aux_ref_com_offset=({AUX_COM_OFFSET.x:+.6f},{AUX_COM_OFFSET.y:+.6f},{AUX_COM_OFFSET.z:+.6f}) "
        f"masses=(easy {easy.GetMass():+.6f}, aux {aux.GetMass():+.6f}) "
        f"speeds=(easy {norm(easy.GetPosDt()):+.6f}, aux {norm(aux.GetPosDt()):+.6f}) "
        f"contacts={system.GetNumContacts()} max_contacts={max_contacts} min_y=(easy {min_easy_y:+.6f}, aux {min_aux_y:+.6f}) mesh='{MESH_FILE}'"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono triangle mesh rigid bodies")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 1.0, 2.2), vec(0.1, 0.2, 0))
    vis.AddTypicalLights()

    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        chronoirr.drawLabel3D(vis, "green: ChBodyEasyMesh, red: manual AuxRef mesh", vec(-0.85, 0.9, 0), color(0.05, 0.05, 0.05))
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.4)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
