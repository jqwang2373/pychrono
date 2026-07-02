#!/usr/bin/env python3
from __future__ import annotations

import argparse

import pychrono.core as chrono

RECORD_VARIANT = "precise"


RADIUS = 0.14
SPACING = 2.05 * RADIUS
STEP = 0.00075
ROWS = [("e100", 1.00, 0.75), ("e095", 0.95, 0.25), ("e080", 0.80, -0.25), ("e010", 0.10, -0.75)]


def color(r: float, g: float, b: float) -> chrono.ChColor:
    return chrono.ChColor(r, g, b)


def make_row(system: chrono.ChSystemNSC, label: str, restitution: float, z: float) -> dict:
    material = chrono.ChContactMaterialNSC()
    material.SetFriction(0.0)
    material.SetRestitution(restitution)
    spheres = []
    for index in range(5):
        x = index * SPACING
        vx = 0.0
        tint = color(0.15, 0.38, 0.85)
        if index == 4:
            x += 0.55
            vx = -1.55
            tint = color(0.95, 0.72, 0.05)
        body = chrono.ChBodyEasySphere(RADIUS, 7800.0, True, True, material)
        body.SetName(f"{label} cradle sphere {index}")
        body.SetPos(chrono.ChVector3d(x, 0.5, z))
        body.SetPosDt(chrono.ChVector3d(vx, 0, 0))
        body.GetVisualShape(0).SetColor(tint)
        system.AddBody(body)
        spheres.append(body)
    support = chrono.ChBodyEasyBox(1.65, 0.04, 0.04, 1000.0, True, False)
    support.SetName(f"{label} visual support")
    support.SetFixed(True)
    support.SetPos(chrono.ChVector3d(0.3, 0.77, z))
    support.GetVisualShape(0).SetColor(color(0.4, 0.4, 0.4))
    system.AddBody(support)
    return {"label": label, "restitution": restitution, "spheres": spheres}


def build_system() -> tuple[chrono.ChSystemNSC, list[dict]]:
    system = chrono.ChSystemNSC()
    system.SetGravitationalAcceleration(chrono.ChVector3d(0, 0, 0))
    system.SetCollisionSystemType(chrono.ChCollisionSystem.Type_BULLET)
    system.SetSolverType(chrono.ChSolver.Type_PSOR)
    system.GetSolver().AsIterative().SetMaxIterations(80)
    rows = [make_row(system, *row) for row in ROWS]
    return system, rows


def compute_metrics(system: chrono.ChSystemNSC, rows: list[dict], max_contacts: int) -> tuple[dict[str, float], int]:
    contacts = system.GetNumContacts()
    max_contacts = max(max_contacts, contacts)
    metrics: dict[str, float] = {"time": system.GetChTime(), "contacts": float(contacts), "max_contacts": float(max_contacts), "bodies": float(system.GetNumBodies()), "links": float(system.GetNumLinks())}
    total_energy = 0.0
    for row in rows:
        first = row["spheres"][0]
        incoming = row["spheres"][-1]
        first_vx = first.GetPosDt().x
        incoming_vx = incoming.GetPosDt().x
        row_energy = sum(0.5 * sphere.GetMass() * sphere.GetPosDt().Length() ** 2 for sphere in row["spheres"])
        total_energy += row_energy
        key = row["label"]
        metrics[f"{key}_first_vx"] = first_vx
        metrics[f"{key}_incoming_vx"] = incoming_vx
        metrics[f"{key}_energy"] = row_energy
        metrics[f"{key}_restitution"] = row["restitution"]
    metrics["total_energy"] = total_energy
    return metrics, max_contacts


def simulate(duration: float, step: float) -> tuple[chrono.ChSystemNSC, list[dict], dict[str, float]]:
    system, rows = build_system()
    max_contacts = 0
    metrics: dict[str, float] = {}
    while system.GetChTime() < duration:
        system.DoStepDynamics(step)
        metrics, max_contacts = compute_metrics(system, rows, max_contacts)
    return system, rows, metrics


def print_metrics(metrics: dict[str, float]) -> None:
    parts = [f"t={metrics['time']:.4f}", f"contacts={int(metrics['contacts'])}", f"max_contacts={int(metrics['max_contacts'])}", f"total_energy={metrics['total_energy']:+.8f}"]
    for label, _rest, _z in ROWS:
        parts.append(
            f"{label}:first_vx={metrics[f'{label}_first_vx']:+.6f},incoming_vx={metrics[f'{label}_incoming_vx']:+.6f},energy={metrics[f'{label}_energy']:+.6f},e={metrics[f'{label}_restitution']:.2f}"
        )
    parts.append(f"bodies={int(metrics['bodies'])}")
    parts.append(f"links={int(metrics['links'])}")
    print(" ".join(parts))


def run_visual(duration: float, step: float) -> None:
    import pychrono.irrlicht as chronoirr

    system, rows = build_system()
    vis = chronoirr.ChVisualSystemIrrlicht()
    vis.AttachSystem(system)
    vis.SetWindowSize(1180, 760)
    vis.SetWindowTitle("PyChrono Newton cradle restitution rows")
    vis.Initialize()
    vis.AddSkyBox()
    vis.AddCamera(chrono.ChVector3d(0.7, 1.6, 3.4))
    vis.AddTypicalLights()
    max_contacts = 0
    next_log = 0.0
    while vis.Run() and system.GetChTime() < duration:
        vis.BeginScene()
        vis.Render()
        vis.EndScene()
        system.DoStepDynamics(step)
        metrics, max_contacts = compute_metrics(system, rows, max_contacts)
        if system.GetChTime() >= next_log:
            print_metrics(metrics)
            next_log += 0.35


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.8)
    parser.add_argument("--step", type=float, default=STEP)
    parser.add_argument("--no-vis", action="store_true")
    args = parser.parse_args()
    if args.no_vis:
        _, _, metrics = simulate(args.duration, args.step)
        print_metrics(metrics)
    else:
        run_visual(args.duration, args.step)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
