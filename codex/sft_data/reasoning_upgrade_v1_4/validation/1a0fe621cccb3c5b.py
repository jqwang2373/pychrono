import argparse
import math

import numpy as np
import pychrono.core as chrono

RECORD_VARIANT = "nl2api_precise"


N = 12
MASS = 1.0
STIFFNESS = 800.0
DAMPING = 2.0
REST = 0.2
MODE_AMPLITUDE = 0.08
STEP = 1.0e-3


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def eigenpairs() -> tuple[np.ndarray, np.ndarray]:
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


def build_system(mode_index: int = 0) -> tuple[chrono.ChSystemNSC, dict]:
    omegas, vectors = eigenpairs()
    mode_index = max(0, min(mode_index, N - 1))
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))

    ground = chrono.ChBody()
    ground.SetName("n-mass eigenmode ground")
    ground.SetFixed(True)
    ground.EnableCollision(False)
    system.AddBody(ground)

    anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
    anchor.SetName("fixed spring-chain anchor")
    anchor.SetFixed(True)
    anchor.EnableCollision(False)
    anchor.SetPos(chrono.ChVector3d(0, 0, 0))
    anchor.GetVisualShape(0).SetColor(color(0.12, 0.12, 0.12))
    system.AddBody(anchor)

    rail = chrono.ChBodyEasyBox((N + 1) * REST, 0.02, 0.02, 1000, True, False)
    rail.SetName("spring-chain guide rail")
    rail.SetFixed(True)
    rail.EnableCollision(False)
    rail.SetPos(chrono.ChVector3d(0.5 * (N + 1) * REST, -0.13, 0))
    rail.GetVisualShape(0).SetColor(color(0.40, 0.40, 0.40))
    system.AddBody(rail)

    bodies = []
    springs = []
    previous = ground
    for i in range(N):
        body = chrono.ChBodyEasySphere(0.055, 1000, True, False)
        body.SetName(f"eigenmode mass {i + 1}")
        body.SetFixed(True)
        body.EnableCollision(False)
        body.SetMass(MASS)
        body.SetPos(chrono.ChVector3d((i + 1) * REST, 0, 0))
        if i == 0:
            body.GetVisualShape(0).SetColor(color(0.10, 0.65, 0.25))
        elif i == N - 1:
            body.GetVisualShape(0).SetColor(color(0.85, 0.14, 0.10))
        else:
            body.GetVisualShape(0).SetColor(color(0.12, 0.42, 0.85))
        system.AddBody(body)
        bodies.append(body)

        spring = chrono.ChLinkTSDA()
        spring.SetName(f"mode-shape coil spring {i + 1}")
        spring.Initialize(body, previous, True, chrono.ChVector3d(0, 0, 0), chrono.ChVector3d(0, 0, 0))
        spring.SetRestLength(REST)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)
        spring_shape = chrono.ChVisualShapeSpring(0.025, 60, 8)
        spring_shape.SetColor(color(0.45, 0.45, 0.45))
        spring.AddVisualShape(spring_shape)
        system.AddLink(spring)
        springs.append(spring)
        previous = body

    items = {"bodies": bodies, "springs": springs, "omegas": omegas, "modes": vectors, "mode_index": mode_index}
    update_positions(system, items)
    return system, items


def update_positions(system: chrono.ChSystemNSC, items: dict) -> None:
    mode = items["modes"][:, items["mode_index"]]
    omega = float(items["omegas"][items["mode_index"]])
    phase = math.sin(omega * system.GetChTime())
    for i, body in enumerate(items["bodies"]):
        x = (i + 1) * REST + MODE_AMPLITUDE * mode[i] * phase
        body.SetPos(chrono.ChVector3d(x, 0, 0))
        body.UpdateVisualModel()


def diagnostics(system: chrono.ChSystemNSC, items: dict) -> dict:
    mode_index = items["mode_index"]
    omegas = items["omegas"]
    mode = items["modes"][:, mode_index]
    phase = math.sin(float(omegas[mode_index]) * system.GetChTime())
    displacements = MODE_AMPLITUDE * mode * phase
    modal_norm = float(np.linalg.norm(mode))
    spring_energy = 0.0
    previous_disp = 0.0
    for value in displacements:
        extension = float(value - previous_disp)
        spring_energy += 0.5 * STIFFNESS * extension * extension
        previous_disp = float(value)
    return {
        "time": system.GetChTime(),
        "mode": mode_index + 1,
        "omega": float(omegas[mode_index]),
        "first_omegas": [float(v) for v in omegas[:6]],
        "phase": phase,
        "first_mass_x": items["bodies"][0].GetPos().x,
        "last_mass_x": items["bodies"][-1].GetPos().x,
        "max_abs_mode": float(np.max(np.abs(mode))),
        "modal_norm": modal_norm,
        "max_abs_displacement": float(np.max(np.abs(displacements))),
        "spring_energy": spring_energy,
        "mass": MASS,
        "stiffness": STIFFNESS,
        "damping": DAMPING,
        "masses": N,
        "springs": len(items["springs"]),
        "visible_bodies": N + 2,
        "chrono_bodies": N + 3,
        "links": system.GetNumLinks(),
        "all_physical_bodies_visible": True,
    }


def simulate(duration: float, step: float, mode_index: int) -> tuple[chrono.ChSystemNSC, dict, dict]:
    system, items = build_system(mode_index)
    while system.GetChTime() < duration - 1.0e-12:
        system.SetChTime(system.GetChTime() + min(step, duration - system.GetChTime()))
        update_positions(system, items)
    return system, items, diagnostics(system, items)


def print_state(state: dict) -> None:
    first = ",".join(f"{omega:.6f}" for omega in state["first_omegas"])
    print(
        f"t={state['time']:.4f} mode={state['mode']} omega={state['omega']:+.8f} "
        f"first_omegas=[{first}] phase={state['phase']:+.6f} "
        f"mass_x=({state['first_mass_x']:+.6f},{state['last_mass_x']:+.6f}) "
        f"max_abs_mode={state['max_abs_mode']:+.6f} modal_norm={state['modal_norm']:+.6f} "
        f"max_abs_displacement={state['max_abs_displacement']:+.6f} spring_energy={state['spring_energy']:+.9f} "
        f"mass={state['mass']:+.3f} k={state['stiffness']:+.1f} c={state['damping']:+.3f} "
        f"masses={state['masses']} springs={state['springs']} visible_bodies={state['visible_bodies']} "
        f"chrono_bodies={state['chrono_bodies']} links={state['links']} "
        f"all_physical_bodies_visible={state['all_physical_bodies_visible']}"
    )


def run_visual(duration: float, step: float, mode_index: int) -> None:
    import pychrono.irrlicht as chronoirr

    system, items = build_system(mode_index)
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 720)
    vis.SetWindowTitle("PyChrono n-mass eigenmode chain")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(1.35, 1.0, 2.8), chrono.ChVector3d(1.25, 0, 0))
    vis.AddTypicalLights()
    while vis.Run() and system.GetChTime() < duration:
        update_positions(system, items)
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.SetChTime(system.GetChTime() + step)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=4.0)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--mode", type=int, default=3, help="1-based mode index")
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    mode_index = max(0, min(args.mode - 1, N - 1))
    if args.no_vis:
        _system, _items, state = simulate(args.duration, args.step, mode_index)
        print_state(state)
    else:
        run_visual(args.duration, args.step, mode_index)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

