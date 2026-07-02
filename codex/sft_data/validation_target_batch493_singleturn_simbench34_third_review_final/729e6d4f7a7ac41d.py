import argparse
import math
from pathlib import Path

import pychrono.core as chrono
import pychrono.fea as fea

STEP = 5.0e-4
SPHERE_SWEPT_THICKNESS = 0.002
NODE_CLOUD_RADIUS = 0.025


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


def chrono_file_or_repo(relative):
    starts = [Path.cwd(), Path(__file__).resolve().parent, Path(chrono.GetChronoDataPath())]
    for start in starts:
        for candidate in (start, *start.parents):
            path = candidate / relative
            if path.exists():
                return str(path)
    return chrono.GetChronoDataFile(relative)


def make_contact_material():
    material = chrono.ChContactMaterialSMC()
    material.SetYoungModulus(1.0e5)
    material.SetFriction(0.3)
    material.SetRestitution(0.2)
    material.SetAdhesion(0.0)
    return material


def build_tet_mesh(mesh, material):
    node_file = chrono_file_or_repo("fea/beam.node")
    ele_file = chrono_file_or_repo("fea/beam.ele")
    loaded = 0
    for i in range(2):
        y_offset = 0.1 + i * 0.12
        pos = vec(-0.3, y_offset - 0.4, -0.3)
        rotation = chrono.ChMatrix33d(chrono.QuatFromAngleAxis(math.pi / 2.0, chrono.VECT_X))
        try:
            fea.ChMeshFileLoader.FromTetGenFile(mesh, node_file, ele_file, material, pos, rotation)
            loaded += 1
        except Exception as exc:
            if loaded == 0:
                raise RuntimeError("TetGen beam.node/beam.ele did not load; cannot validate FEA boundary contact") from exc
            break
    return loaded


def build_system():
    system = chrono.ChSystemSMC()
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetGravitationalAcceleration(vec(0, -9.81, 0))
    chrono.ChCollisionInfo.SetDefaultEffectiveCurvatureRadius(1.0)
    chrono.ChCollisionModel.SetDefaultSuggestedMargin(0.006)

    contact_material = make_contact_material()

    floor = chrono.ChBodyEasyBox(2.0, 0.1, 2.0, 2700.0, True, True, contact_material)
    floor.SetName("rigid floor contact primitive")
    floor.SetFixed(True)
    floor.GetVisualShape(0).SetColor(color(0.45, 0.45, 0.42))
    system.Add(floor)

    cube = chrono.ChBodyEasyBox(0.1, 0.1, 0.1, 2700.0, True, True, contact_material)
    cube.SetName("falling rigid cube")
    cube.SetPos(vec(0.6, 0.5, 0.6))
    cube.GetVisualShape(0).SetColor(color(0.88, 0.38, 0.12))
    system.Add(cube)

    sphere = chrono.ChBodyEasySphere(0.1, 2700.0, True, True, contact_material)
    sphere.SetName("falling rigid sphere")
    sphere.SetPos(vec(0.8, 0.5, 0.6))
    sphere.GetVisualShape(0).SetColor(color(0.18, 0.42, 0.90))
    system.Add(sphere)

    tet_mesh = fea.ChMesh()
    solid_material = fea.ChContinuumElastic()
    solid_material.SetYoungModulus(0.01e9)
    solid_material.SetPoissonRatio(0.3)
    solid_material.SetRayleighDampingBeta(0.003)
    solid_material.SetDensity(1000.0)
    loaded_tet_blocks = build_tet_mesh(tet_mesh, solid_material)

    mesh_surface = fea.ChContactSurfaceMesh(contact_material)
    tet_mesh.AddContactSurface(mesh_surface)
    mesh_surface.AddFacesFromBoundary(tet_mesh, SPHERE_SWEPT_THICKNESS)
    system.Add(tet_mesh)

    cable_mesh = fea.ChMesh()
    cable_section = fea.ChBeamSectionCable()
    cable_section.SetDiameter(0.05)
    cable_section.SetYoungModulus(0.01e9)
    cable_section.SetRayleighDamping(0.05)

    cable_builder = fea.ChBuilderCableANCF()
    cable_builder.BuildBeam(cable_mesh, cable_section, 10, vec(0, 0.1, -0.1), vec(0.5, 0.13, -0.1))

    node_cloud = fea.ChContactSurfaceNodeCloud(contact_material)
    cable_mesh.AddContactSurface(node_cloud)
    node_cloud.AddAllNodes(cable_mesh, NODE_CLOUD_RADIUS)
    system.Add(cable_mesh)

    mesh_speed_vis = chrono.ChVisualShapeFEA()
    mesh_speed_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NODE_SPEED_NORM)
    mesh_speed_vis.SetColormapRange(0.0, 5.5)
    mesh_speed_vis.SetSmoothFaces(True)
    tet_mesh.AddVisualShapeFEA(mesh_speed_vis)

    contact_vis = chrono.ChVisualShapeFEA()
    contact_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_CONTACTSURFACES)
    contact_vis.SetWireframe(True)
    contact_vis.SetDefaultMeshColor(color(1.0, 0.5, 0.0))
    tet_mesh.AddVisualShapeFEA(contact_vis)

    cable_vis = chrono.ChVisualShapeFEA()
    cable_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NODE_SPEED_NORM)
    cable_vis.SetColormapRange(0.0, 5.5)
    cable_vis.SetSmoothFaces(True)
    cable_mesh.AddVisualShapeFEA(cable_vis)

    cable_node_vis = chrono.ChVisualShapeFEA()
    cable_node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_DOT_POS)
    cable_node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    cable_node_vis.SetSymbolsThickness(0.008)
    cable_mesh.AddVisualShapeFEA(cable_node_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(40)
    solver.SetTolerance(1.0e-12)
    solver.EnableDiagonalPreconditioner(True)
    solver.EnableWarmStart(True)
    system.GetSolver().AsIterative().SetTolerance(1.0e-10)

    return system, {
        "floor": floor,
        "cube": cube,
        "sphere": sphere,
        "tet_mesh": tet_mesh,
        "cable_mesh": cable_mesh,
        "loaded_tet_blocks": loaded_tet_blocks,
        "mesh_surface": mesh_surface,
        "node_cloud": node_cloud,
    }


def run_no_vis(duration, step):
    system, items = build_system()
    min_cube_y = items["cube"].GetPos().y
    min_sphere_y = items["sphere"].GetPos().y
    max_contacts = 0
    max_cube_speed = 0.0

    while system.GetChTime() < duration - 1.0e-14:
        system.DoStepDynamics(min(step, duration - system.GetChTime()))
        cube = items["cube"]
        sphere = items["sphere"]
        min_cube_y = min(min_cube_y, cube.GetPos().y)
        min_sphere_y = min(min_sphere_y, sphere.GetPos().y)
        max_cube_speed = max(max_cube_speed, norm(cube.GetPosDt()))
        max_contacts = max(max_contacts, system.GetNumContacts())

    cube_pos = items["cube"].GetPos()
    sphere_pos = items["sphere"].GetPos()
    print(
        f"t={system.GetChTime():.4f} contacts={system.GetNumContacts()} max_contacts={max_contacts} "
        f"cube=({cube_pos.x:+.6f},{cube_pos.y:+.6f},{cube_pos.z:+.6f}) sphere=({sphere_pos.x:+.6f},{sphere_pos.y:+.6f},{sphere_pos.z:+.6f}) "
        f"min_cube_y={min_cube_y:+.6f} min_sphere_y={min_sphere_y:+.6f} max_cube_speed={max_cube_speed:+.6f} "
        f"tet_nodes={items['tet_mesh'].GetNumNodes()} tet_elements={items['tet_mesh'].GetNumElements()} loaded_tet_blocks={items['loaded_tet_blocks']} tet_contact_active={items['loaded_tet_blocks'] > 0} "
        f"cable_nodes={items['cable_mesh'].GetNumNodes()} cable_elements={items['cable_mesh'].GetNumElements()} "
        f"surface=ChContactSurfaceMesh sweep={SPHERE_SWEPT_THICKNESS:g} node_cloud_radius={NODE_CLOUD_RADIUS:g} margin=0.006"
    )


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA contact surfaces")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0, 0.6, -1), vec(0.25, 0.1, -0.1))
    vis.AddTypicalLights()
    vis.EnableContactDrawing(chronoirr.ContactsDrawMode_CONTACT_DISTANCES)
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-vis", action="store_true")
    parser.add_argument("--duration", type=float, default=0.05)
    parser.add_argument("--step", type=float, default=STEP)
    args = parser.parse_args()
    if args.no_vis:
        run_no_vis(args.duration, args.step)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
