import argparse
import math

import numpy as np
import pychrono.core as chrono

RECORD_VARIANT = "precise"


N = 12
MASS = 1.0
STIFFNESS = 800.0
DAMPING = 2.0
REST = 0.2
MODE_AMPLITUDE = 0.08
STEP = 1.0e-3


def vec(x, y=0.0, z=0.0):
    return chrono.ChVector3d(float(x), float(y), float(z))


def color(r, g, b):
    return chrono.ChColor(float(r), float(g), float(b))


def eigenpairs():
    stiffness = np.zeros((N, N), dtype=float)
    stiffness[0, 0] += STIFFNESS
    for i in range(N - 1):
        stiffness[i, i] += STIFFNESS
        stiffness[i + 1, i + 1] += STIFFNESS
        stiffness[i, i + 1] -= STIFFNESS
        stiffness[i + 1, i] -= STIFFNESS
    values, vectors = np.linalg.eigh(stiffness / MASS)
    omegas = np.sqrt(np.maximum(values, 0.0))
    for i in range(vectors.shape[1]):
        vectors[:, i] /= np.max(np.abs(vectors[:, i]))
    return omegas, vectors


def build_system(mode_index=0):
    omegas, modes = eigenpairs()
    mode_index = max(0, min(mode_index, N - 1))
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(vec(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("fixed spring anchor")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.Add(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("visible fixed anchor")
    anchor.SetFixed(True)
    anchor.SetPos(vec(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.Add(anchor)

    rail = chrono.ChBodyEasyBox((N + 1) * REST, 0.02, 0.02, 1000, True, False)
    rail.SetName("visual mass-chain rail")
    rail.SetFixed(True)
    rail.SetPos(vec(0.5 * (N + 1) * REST, -0.13, 0))
    rail.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.Add(rail)

    bodies = []
    previous = ground
    for i in range(N):
        body = chrono.ChBodyEasySphere(0.055, 1000, True, False)
        body.SetName(f"mode mass {i + 1}")
        body.SetFixed(True)
        body.SetMass(MASS)
        body.SetPos(vec((i + 1) * REST, 0, 0))
        if i == 0:
            body.GetVisualShape(0).SetColor(color(0.10, 0.65, 0.25))
        elif i == N - 1:
            body.GetVisualShape(0).SetColor(color(0.85, 0.14, 0.10))
        else:
            body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
        system.Add(body)
        bodies.append(body)

        spring = chrono.ChLinkTSDA()
        spring.SetName(f"chain spring {i + 1}")
        spring.Initialize(body, previous, True, vec(0, 0, 0), vec(0, 0, 0))
        spring.SetRestLength(REST)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring.AddVisualShape(chrono.ChVisualShapeSpring(0.025, 60, 8))
        system.Add(spring)
        previous = body

    return system, bodies, omegas, modes[:, mode_index], mode_index


def update_mode_positions(system, bodies, mode_shape, omega):
    phase = math.sin(omega * system.GetChTime())
    for i, body in enumerate(bodies):
        body.SetPos(vec((i + 1) * REST + MODE_AMPLITUDE * mode_shape[i] * phase, 0, 0))
    return phase


def simulate(duration, step, mode_index):
    system, bodies, omegas, mode_shape, mode_index = build_system(mode_index)
    max_modal_disp = 0.0
    max_spring_extension = 0.0
    phase = 0.0
    while system.GetChTime() < duration - 1.0e-12:
        phase = update_mode_positions(system, bodies, mode_shape, float(omegas[mode_index]))
        max_modal_disp = max(max_modal_disp, max(abs(body.GetPos().x - (i + 1) * REST) for i, body in enumerate(bodies)))
        max_spring_extension = max(max_spring_extension, max(abs((bodies[i].GetPos().x - (bodies[i - 1].GetPos().x if i else 0.0)) - REST) for i in range(N)))
        system.SetChTime(system.GetChTime() + min(step, duration - system.GetChTime()))
    phase = update_mode_positions(system, bodies, mode_shape, float(omegas[mode_index]))
    return system, bodies, omegas, mode_shape, mode_index, phase, max_modal_disp, max_spring_extension


def print_state(system, bodies, omegas, mode_shape, mode_index, phase, max_modal_disp, max_spring_extension):
    first_omegas = ",".join(f"{omega:.6f}" for omega in omegas[:6])
    positions = ",".join(f"{body.GetPos().x:+.6f}" for body in bodies[:4])
    mode_sample = ",".join(f"{value:+.4f}" for value in mode_shape[:4])
    print(
        f"t={system.GetChTime():.4f} mode={mode_index + 1} omega={omegas[mode_index]:+.8f} "
        f"first_omegas=[{first_omegas}] mode_sample=[{mode_sample}] x_first4=[{positions}] "
        f"phase={phase:+.8f} max_modal_disp={max_modal_disp:+.8f} max_spring_extension={max_spring_extension:+.8f} "
        f"masses={N} mass={MASS:.1f} k={STIFFNESS:.1f} c={DAMPING:.1f} rest={REST:.3f} bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
    )


def run_visual(duration, step, mode_index):
    import pychrono.irrlicht as irr

    system, bodies, omegas, mode_shape, mode_index = build_system(mode_index)
    vis = irr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 720)
    vis.SetWindowTitle("PyChrono n-mass eigenmode chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(vec(1.35, 1.0, 2.8), vec(1.25, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_mode_positions(system, bodies, mode_shape, float(omegas[mode_index]))
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.SetChTime(system.GetChTime() + step)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.2)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", type=int, default=1)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    mode_index = max(0, min(args.mode - 1, N - 1))
    if args.no_vis:
        print_state(*simulate(args.duration, args.step, mode_index))
    else:
        run_visual(args.duration, args.step, mode_index)


if __name__ == "__main__":
    main()
