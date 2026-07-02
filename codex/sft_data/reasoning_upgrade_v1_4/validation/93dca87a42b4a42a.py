import argparse
import contextlib
import copy
import math
import os
import sys

import pychrono.core as chrono

RECORD_VARIANT = "api_graph_sketch"
import pychrono.fea as fea

STEP = 1.0e-3
KX = 100.0
KY = 400.0
DX = 0.6
DY = 0.9
X_OFFSET = 2.0
Y_OFFSET = 5.0
X_FORCE = 50.0
Y_FORCE = 0.0
_KEEPALIVE = []


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def norm(v):
    return math.sqrt(v.x * v.x + v.y * v.y + v.z * v.z)


@contextlib.contextmanager
def suppress_native_output():
    stdout_fd = os.dup(1)
    stderr_fd = os.dup(2)
    with open(os.devnull, "w") as devnull:
        try:
            os.dup2(devnull.fileno(), 1)
            os.dup2(devnull.fileno(), 2)
            yield
        finally:
            os.dup2(stdout_fd, 1)
            os.dup2(stderr_fd, 2)
            os.close(stdout_fd)
            os.close(stderr_fd)


class PlanarSpringDamperLoad(chrono.ChLoadCustom):
    def __init__(self, loadable):
        super().__init__(loadable)

    def Clone(self):
        return copy.deepcopy(self)

    def ComputeQ(self, state_x, state_w):
        if state_x is not None and state_w is not None:
            pos = vec(state_x.GetItem(0), state_x.GetItem(1), state_x.GetItem(2))
            vel = vec(state_w.GetItem(0), state_w.GetItem(1), state_w.GetItem(2))
        else:
            node = fea.CastToChNodeFEAxyz(fea.CastToChNodeFEAbase(chrono.CastToChNodeBase(self.loadable)))
            pos = node.GetPos()
            vel = node.GetPosDt()

        self.load_Q.SetItem(0, X_FORCE - KX * (pos.x - X_OFFSET) - DX * vel.x)
        self.load_Q.SetItem(1, Y_FORCE - KY * (pos.y - Y_OFFSET) - DY * vel.y)
        self.load_Q.SetItem(2, 0.0)

    def IsStiff(self):
        return True


def analytical_force(pos, vel):
    return vec(
        X_FORCE - KX * (pos.x - X_OFFSET) - DX * vel.x,
        Y_FORCE - KY * (pos.y - Y_OFFSET) - DY * vel.y,
        0.0,
    )


def build_system():
    system = chrono.ChSystemSMC()

    mesh = fea.ChMesh()
    system.Add(mesh)

    node_a = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(0, 0, 0)))
    node_b = fea.ChNodeFEAxyzrot(chrono.ChFramed(vec(2, 0, 0)))
    node_a.SetMass(0.0)
    node_b.SetMass(0.0)
    mesh.AddNode(node_a)
    mesh.AddNode(node_b)

    section = fea.ChBeamSectionEulerAdvanced()
    section.SetAsRectangularSection(0.1, 0.2)
    section.SetYoungModulus(0.01e9)
    section.SetShearModulus(0.01e9 * 0.3)
    section.SetRayleighDamping(0.2)
    section.SetDensity(1500.0)

    beam = fea.ChElementBeamEuler()
    beam.SetNodes(node_a, node_b)
    beam.SetSection(section)
    mesh.AddElement(beam)

    ground = chrono.ChBody()
    ground.SetFixed(True)
    system.Add(ground)

    clamp = chrono.ChLinkMateGeneric()
    clamp.Initialize(node_a, ground, False, node_a.Frame(), node_a.Frame())
    clamp.SetConstrainedCoords(True, True, True, True, True, True)
    system.Add(clamp)

    load_container = chrono.ChLoadContainer()
    system.Add(load_container)

    load_node = fea.ChNodeFEAxyz(vec(2, 10, 3))
    mesh.AddNode(load_node)
    custom_load = PlanarSpringDamperLoad(load_node)
    load_container.Add(custom_load)

    beam_vis = chrono.ChVisualShapeFEA()
    beam_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_ELEM_BEAM_MZ)
    beam_vis.SetColormapRange(-400.0, 200.0)
    beam_vis.SetSmoothFaces(True)
    mesh.AddVisualShapeFEA(beam_vis)

    node_vis = chrono.ChVisualShapeFEA()
    node_vis.SetFEMglyphType(chrono.ChVisualShapeFEA.GlyphType_NODE_CSYS)
    node_vis.SetFEMdataType(chrono.ChVisualShapeFEA.DataType_NONE)
    node_vis.SetSymbolsThickness(0.006)
    node_vis.SetSymbolsScale(0.01)
    node_vis.SetZbufferHide(False)
    mesh.AddVisualShapeFEA(node_vis)

    solver = chrono.ChSolverMINRES()
    system.SetSolver(solver)
    solver.SetMaxIterations(200)
    solver.SetTolerance(1.0e-13)
    solver.EnableDiagonalPreconditioner(True)
    system.GetSolver().AsIterative().SetTolerance(1.0e-13)

    timestepper = chrono.ChTimestepperEulerImplicitLinearized(system)
    system.SetTimestepper(timestepper)

    return system, {
        "mesh": mesh,
        "node_a": node_a,
        "node_b": node_b,
        "load_node": load_node,
        "load_container": load_container,
        "custom_load": custom_load,
        "beam": beam,
        "clamp": clamp,
    }


def run_no_vis(duration, step, clean_exit=False):
    with suppress_native_output():
        system, items = build_system()
        max_load_speed = 0.0
        max_force_norm = 0.0

        while system.GetChTime() < duration - 1.0e-14:
            system.DoStepDynamics(min(step, duration - system.GetChTime()))
            pos = items["load_node"].GetPos()
            vel = items["load_node"].GetPosDt()
            force = analytical_force(pos, vel)
            max_load_speed = max(max_load_speed, norm(vel))
            max_force_norm = max(max_force_norm, norm(force))

        pos = items["load_node"].GetPos()
        vel = items["load_node"].GetPosDt()
        force = analytical_force(pos, vel)
        beam_tip = items["node_b"].GetPos()
        output = (
            f"t={system.GetChTime():.4f} nodes={items['mesh'].GetNumNodes()} elements={items['mesh'].GetNumElements()} loads=1 "
            f"beam_tip=({beam_tip.x:+.6f},{beam_tip.y:+.6f},{beam_tip.z:+.6f}) "
            f"load_node=({pos.x:+.6f},{pos.y:+.6f},{pos.z:+.6f}) "
            f"load_vel=({vel.x:+.6f},{vel.y:+.6f},{vel.z:+.6f}) "
            f"custom_force=({force.x:+.6f},{force.y:+.6f},{force.z:+.6f}) force_norm={norm(force):+.6f} "
            f"max_force_norm={max_force_norm:+.6f} max_load_speed={max_load_speed:+.6f} "
            f"law=Fx-{KX:g}(x-{X_OFFSET:g})-{DX:g}vx,Fy-{KY:g}(y-{Y_OFFSET:g})-{DY:g}vy stiff=1"
        )
    _KEEPALIVE.append((system, items))
    print(
        output,
        flush=True,
    )
    if clean_exit:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(0)


def run_visual(duration, step):
    import pychrono.irrlicht as chronoirr

    system, _items = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono FEA dynamic custom load")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(0.5, 0.0, -3.0), vec(0.5, 0.0, 0.0))
    vis.AddTypicalLights()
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
        run_no_vis(args.duration, args.step, clean_exit=True)
    else:
        run_visual(args.duration, args.step)


if __name__ == "__main__":
    main()
