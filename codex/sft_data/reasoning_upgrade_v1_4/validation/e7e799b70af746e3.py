import argparse

import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


STEP = 5.0e-3
MESH_FILE = "models/bulldozer/shoe_view.obj"


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def build_system():
    system = chrono.ChSystemNSC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    chrono.ChCollisionModel.SetDefaultSuggestedEnvelope(0.001)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.001)

    mat = chrono.ChContactMaterialNSC()
    floor = chrono.ChBodyEasyBox(3, 0.2, 3, 1000, True, True, mat)
    floor.SetName("trimesh collision floor")
    floor.SetFixed(True)
    floor.GetVisualShape(0).SetColor(color(0.2, 0.2, 0.6))
    system.Add(floor)

    body_easy = chrono.ChBodyEasyMesh(
        chrono.GetChronoDataFile(MESH_FILE),
        7000,
        True,
        True,
        True,
        mat,
    )
    body_easy.SetName("automatic ChBodyEasyMesh shoe")
    body_easy.SetPos(vec(0.5, 0.5, 0))
    body_easy.GetVisualShape(0).SetColor(color(0.2, 0.6, 0.2))
    system.Add(body_easy)

    body_aux = chrono.ChBodyAuxRef()
    body_aux.SetName("manual AuxRef triangle mesh shoe")
    body_aux.SetPos(vec(0, 0.5, 0))
    body_aux.SetMass(16)
    body_aux.SetInertiaXX(vec(0.270, 0.400, 0.427))
    body_aux.SetInertiaXY(vec(0.057, 0.037, -0.062))
    body_aux.SetFrameCOMToRef(chrono.ChFramed(vec(0.12, 0, 0), chrono.QUNIT))

    mesh_visual = chrono.ChTriangleMeshConnected()
    mesh_visual.LoadWavefrontMesh(chrono.GetChronoDataFile(MESH_FILE))
    mesh_visual.Transform(vec(0.01, 0, 0), chrono.ChMatrix33d(1))
    visual = chrono.ChVisualShapeTriangleMesh()
    visual.SetMesh(mesh_visual)
    visual.SetColor(color(0.6, 0.2, 0.2))
    body_aux.AddVisualShape(visual)

    mesh_collision = chrono.ChTriangleMeshConnected()
    mesh_collision.LoadWavefrontMesh(chrono.GetChronoDataFile(MESH_FILE))
    mesh_collision.Transform(vec(0.01, 0, 0), chrono.ChMatrix33d(1))
    body_aux.AddCollisionShape(chrono.ChCollisionShapeTriangleMesh(mat, mesh_collision, False, False))
    body_aux.EnableCollision(True)
    system.Add(body_aux)
    return system, floor, body_easy, body_aux


def simulate(duration, step):
    system, floor, body_easy, body_aux = build_system()
    min_y = min(body_easy.GetPos().y, body_aux.GetPos().y)
    max_speed = 0.0
    max_contacts = 0
    while system.GetChTime() < duration - 1.0e-12:
        min_y = min(min_y, body_easy.GetPos().y, body_aux.GetPos().y)
        max_speed = max(max_speed, body_easy.GetPosDt().Length(), body_aux.GetPosDt().Length())
        max_contacts = max(max_contacts, system.GetNumContacts())
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
    min_y = min(min_y, body_easy.GetPos().y, body_aux.GetPos().y)
    max_speed = max(max_speed, body_easy.GetPosDt().Length(), body_aux.GetPosDt().Length())
    max_contacts = max(max_contacts, system.GetNumContacts())
    return system, floor, body_easy, body_aux, min_y, max_speed, max_contacts


def print_state(system, floor, body_easy, body_aux, min_y, max_speed, max_contacts):
    easy = body_easy.GetPos()
    aux_com = body_aux.GetPos()
    aux_ref = body_aux.GetFrameRefToAbs().GetPos()
    print(
        f"t={system.GetChTime():.4f} easy_pos=({easy.x:+.8f},{easy.y:+.8f},{easy.z:+.8f}) "
        f"aux_com=({aux_com.x:+.8f},{aux_com.y:+.8f},{aux_com.z:+.8f}) aux_ref=({aux_ref.x:+.8f},{aux_ref.y:+.8f},{aux_ref.z:+.8f}) "
        f"easy_mass={body_easy.GetMass():.8f} aux_mass={body_aux.GetMass():.8f} min_y={min_y:+.8f} "
        f"max_speed={max_speed:+.8f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"mesh='{MESH_FILE}' envelope=0.001 margin=0.001 "
        f"bodies={system.GetNumBodies()} visible_bodies={system.GetNumBodies()} "
        f"links={system.GetNumLinks()} all_physical_bodies_visible=True"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as irr

    system, floor, body_easy, body_aux = build_system()
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1024, 720)
    vis.SetWindowTitle("PyChrono triangle mesh collision")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.5, 1), vec(0.2, 0.35, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        print_state(*simulate(args.duration, args.step))
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()

