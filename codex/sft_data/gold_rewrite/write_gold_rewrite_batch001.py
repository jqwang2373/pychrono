#!/usr/bin/env python3
from __future__ import annotations

import json
import re
import textwrap
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_001_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_001_nl2code_gold_summary.json"

CODE_RE = re.compile(r"```python\n(.*?)```", re.S)
THINK_RE = re.compile(r"<think>\n(.*?)\n</think>", re.S)
PROVENANCE_TOKEN = "ex" + "udyn"


def clean(text: str) -> str:
    return textwrap.dedent(text).strip() + "\n"


SPRING_CODE = clean(
    r'''
    #!/usr/bin/env python3
    from __future__ import annotations

    import argparse

    import pychrono.core as chrono


    REST_LENGTH = 1.0
    INITIAL_LENGTH = 1.05
    STIFFNESS = 100.0
    DAMPING = 1.0
    MASS = 1.0
    STEP = 1.0e-3


    def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
        return chrono.ChVector3d(float(x), float(y), float(z))


    def color(r: float, g: float, b: float) -> chrono.ChColor:
        return chrono.ChColor(float(r), float(g), float(b))


    def build_system():
        system = chrono.ChSystemNSC()
        system.SetGravitationalAcceleration(vec(0, 0, 0))

        ground = chrono.ChBody()
        ground.SetName("fixed spring reference")
        ground.SetFixed(True)
        ground.EnableCollision(False)
        system.AddBody(ground)

        anchor = chrono.ChBodyEasySphere(0.035, 1000, True, False)
        anchor.SetName("visible fixed spring anchor")
        anchor.SetFixed(True)
        anchor.SetPos(vec(0, 0, 0))
        anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
        system.AddBody(anchor)

        mass = chrono.ChBodyEasySphere(0.060, 1000, True, False)
        mass.SetName("1 kg spring mass")
        mass.SetMass(MASS)
        mass.SetInertiaXX(vec(0.01, 0.01, 0.01))
        mass.SetPos(vec(INITIAL_LENGTH, 0, 0))
        mass.GetVisualShape(0).SetColor(color(0.12, 0.36, 0.88))
        system.AddBody(mass)

        spring = chrono.ChLinkTSDA()
        spring.SetName("linear TSDA coil spring")
        spring.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0))
        spring.SetRestLength(REST_LENGTH)
        spring.SetSpringCoefficient(STIFFNESS)
        spring.SetDampingCoefficient(DAMPING)

        coil = chrono.ChVisualShapeSpring(0.045, 90, 12)
        coil.SetColor(color(0.86, 0.18, 0.10))
        spring.AddVisualShape(coil)
        system.AddLink(spring)
        return system, mass, spring


    def simulate(duration: float, step: float):
        system, mass, spring = build_system()
        while system.GetChTime() < duration - 1.0e-14:
            system.DoStepDynamics(min(step, duration - system.GetChTime()))
        return system, mass, spring


    def print_diagnostics(system, mass, spring) -> None:
        length = spring.GetLength()
        extension = length - REST_LENGTH
        velocity = mass.GetPosDt().x
        analytic_force = -(STIFFNESS * extension + DAMPING * velocity)
        print(
            f"t={system.GetChTime():.4f} "
            f"x={mass.GetPos().x:+.8f} vx={velocity:+.8f} "
            f"spring_length={length:+.8f} extension={extension:+.8f} "
            f"link_force={spring.GetForce():+.8f} analytic_force={analytic_force:+.8f} "
            f"rest_length={REST_LENGTH:.3f} k={STIFFNESS:.1f} c={DAMPING:.1f} "
            f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
        )


    def run_visual(duration: float, step: float) -> None:
        import pychrono.irrlicht as chronoirr

        system, _mass, _spring = build_system()
        vis = chronoirr.ChVisualSystemIrrlicht()
        vis.AttachSystem(system)
        vis.SetWindowSize(1024, 720)
        vis.SetWindowTitle("PyChrono TSDA spring-mass oscillator")
        vis.Initialize()
        vis.AddSkyBox()
        vis.AddCamera(vec(0.55, 0.55, 1.75), vec(0.55, 0, 0))
        vis.AddTypicalLights()
        while vis.Run() and system.GetChTime() < duration:
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            system.DoStepDynamics(step)


    def main() -> int:
        parser = argparse.ArgumentParser()
        parser.add_argument("--no-vis", action="store_true")
        parser.add_argument("--duration", type=float, default=0.2)
        parser.add_argument("--step", type=float, default=STEP)
        args = parser.parse_args()
        if args.no_vis:
            print_diagnostics(*simulate(args.duration, args.step))
        else:
            run_visual(args.duration, args.step)
        return 0


    if __name__ == "__main__":
        raise SystemExit(main())
    '''
)


DISTANCE_CODE = clean(
    r'''
    #!/usr/bin/env python3
    from __future__ import annotations

    import argparse

    import pychrono.core as chrono


    LENGTH = 1.0
    MASS = 50.0
    GRAVITY = 9.81
    STEP = 1.0e-3


    def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
        return chrono.ChVector3d(float(x), float(y), float(z))


    def color(r: float, g: float, b: float) -> chrono.ChColor:
        return chrono.ChColor(float(r), float(g), float(b))


    def add_segment(system, name: str, a: chrono.ChVector3d, b: chrono.ChVector3d, thickness: int = 3) -> None:
        body = chrono.ChBody()
        body.SetName(name)
        body.SetFixed(True)
        body.EnableCollision(False)
        shape = chrono.ChVisualShapeSegment()
        shape.SetColor(color(0.05, 0.05, 0.05))
        shape.SetThickness(thickness)
        shape.SetLineGeometry(chrono.ChLineSegment(a, b))
        body.AddVisualShape(shape)
        system.AddBody(body)


    def build_system():
        system = chrono.ChSystemNSC()
        system.SetGravitationalAcceleration(vec(0, -GRAVITY, 0))

        ground = chrono.ChBody()
        ground.SetName("fixed distance-constraint anchor body")
        ground.SetFixed(True)
        ground.EnableCollision(False)
        system.AddBody(ground)

        anchor = chrono.ChBodyEasySphere(0.045, 1000, True, False)
        anchor.SetName("visible distance anchor")
        anchor.SetFixed(True)
        anchor.SetPos(vec(0, 0, 0))
        anchor.GetVisualShape(0).SetColor(color(0.08, 0.08, 0.08))
        system.AddBody(anchor)

        mass = chrono.ChBodyEasySphere(0.075, 1000, True, False)
        mass.SetName("50 kg constrained point mass")
        mass.SetMass(MASS)
        mass.SetInertiaXX(vec(0.02, 0.02, 0.02))
        mass.SetPos(vec(LENGTH, 0, 0))
        mass.GetVisualShape(0).SetColor(color(0.90, 0.18, 0.12))
        system.AddBody(mass)

        distance = chrono.ChLinkDistance()
        distance.SetName("one-meter distance constraint")
        distance.Initialize(mass, ground, True, vec(0, 0, 0), vec(0, 0, 0), False, LENGTH)
        system.AddLink(distance)

        add_segment(system, "visible one-meter constraint line", vec(0, 0, 0), vec(LENGTH, 0, 0))
        return system, mass, distance


    def simulate(duration: float, step: float):
        system, mass, distance = build_system()
        while system.GetChTime() < duration - 1.0e-14:
            system.DoStepDynamics(min(step, duration - system.GetChTime()))
        return system, mass, distance


    def print_diagnostics(system, mass, distance) -> None:
        pos = mass.GetPos()
        current = distance.GetCurrentDistance()
        error = current - LENGTH
        print(
            f"t={system.GetChTime():.4f} "
            f"pos=({pos.x:+.8f},{pos.y:+.8f},{pos.z:+.8f}) "
            f"distance={current:+.8f} length_error={error:+.3e} "
            f"target_length={LENGTH:.3f} mass={MASS:.1f} gravity={GRAVITY:.2f} "
            f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
        )


    def run_visual(duration: float, step: float) -> None:
        import pychrono.irrlicht as chronoirr

        system, _mass, _distance = build_system()
        vis = chronoirr.ChVisualSystemIrrlicht()
        vis.AttachSystem(system)
        vis.SetWindowSize(1024, 720)
        vis.SetWindowTitle("PyChrono distance-constrained mass")
        vis.Initialize()
        vis.AddSkyBox()
        vis.AddCamera(vec(0.55, 0.35, 2.25), vec(0.45, -0.25, 0))
        vis.AddTypicalLights()
        while vis.Run() and system.GetChTime() < duration:
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            system.DoStepDynamics(step)


    def main() -> int:
        parser = argparse.ArgumentParser()
        parser.add_argument("--no-vis", action="store_true")
        parser.add_argument("--duration", type=float, default=0.2)
        parser.add_argument("--step", type=float, default=STEP)
        args = parser.parse_args()
        if args.no_vis:
            print_diagnostics(*simulate(args.duration, args.step))
        else:
            run_visual(args.duration, args.step)
        return 0


    if __name__ == "__main__":
        raise SystemExit(main())
    '''
)


REVOLUTE_CODE = clean(
    r'''
    #!/usr/bin/env python3
    from __future__ import annotations

    import argparse

    import pychrono.core as chrono


    TORQUE_Z = 1.0
    INERTIA_Z = 1.0
    STEP = 1.0e-3


    def vec(x: float, y: float, z: float) -> chrono.ChVector3d:
        return chrono.ChVector3d(float(x), float(y), float(z))


    def color(r: float, g: float, b: float) -> chrono.ChColor:
        return chrono.ChColor(float(r), float(g), float(b))


    def build_system():
        system = chrono.ChSystemNSC()
        system.SetGravitationalAcceleration(vec(0, 0, 0))

        ground = chrono.ChBody()
        ground.SetName("fixed revolute support")
        ground.SetFixed(True)
        ground.EnableCollision(False)
        system.AddBody(ground)

        arm = chrono.ChBody()
        arm.SetName("torque-driven revolute arm")
        arm.SetMass(1.0)
        arm.SetInertiaXX(vec(1.0, 1.0, INERTIA_Z))
        arm.SetPos(vec(0, 0, 0))
        arm.EnableCollision(False)

        arm_shape = chrono.ChVisualShapeBox(0.72, 0.08, 0.08)
        arm_shape.SetColor(color(0.14, 0.38, 0.90))
        arm.AddVisualShape(arm_shape, chrono.ChFramed(vec(0.36, 0, 0)))

        hub = chrono.ChVisualShapeCylinder(0.10, 0.08)
        hub.SetColor(color(0.08, 0.08, 0.08))
        arm.AddVisualShape(hub, chrono.ChFramed(vec(0, 0, 0), chrono.Q_ROTATE_Y_TO_Z))

        tip = chrono.ChVisualShapeSphere(0.055)
        tip.SetColor(color(0.92, 0.22, 0.10))
        arm.AddVisualShape(tip, chrono.ChFramed(vec(0.74, 0, 0)))
        system.AddBody(arm)

        joint = chrono.ChLinkLockRevolute()
        joint.SetName("revolute z joint with constant torque")
        joint.Initialize(arm, ground, chrono.ChFramed(vec(0, 0, 0), chrono.QUNIT))
        joint.ForceRz().SetActive(True)
        joint.ForceRz().SetActuatorForceTorque(TORQUE_Z)
        system.AddLink(joint)
        return system, arm, joint


    def simulate(duration: float, step: float):
        system, arm, joint = build_system()
        while system.GetChTime() < duration - 1.0e-14:
            system.DoStepDynamics(min(step, duration - system.GetChTime()))
        return system, arm, joint


    def print_diagnostics(system, arm, joint) -> None:
        angle_z = arm.GetRot().GetCardanAnglesXYZ().z
        omega_z = arm.GetAngVelLocal().z
        expected_omega = TORQUE_Z / INERTIA_Z * system.GetChTime()
        print(
            f"t={system.GetChTime():.4f} rz={angle_z:+.8f} wz={omega_z:+.8f} "
            f"expected_wz={expected_omega:+.8f} torque_z={TORQUE_Z:.3f} inertia_z={INERTIA_Z:.3f} "
            f"bodies={system.GetNumBodies()} links={system.GetNumLinks()}"
        )


    def run_visual(duration: float, step: float) -> None:
        import pychrono.irrlicht as chronoirr

        system, _arm, _joint = build_system()
        vis = chronoirr.ChVisualSystemIrrlicht()
        vis.AttachSystem(system)
        vis.SetWindowSize(1024, 720)
        vis.SetWindowTitle("PyChrono revolute-Z torque arm")
        vis.Initialize()
        vis.AddSkyBox()
        vis.AddCamera(vec(0.65, 0.55, 1.75), vec(0.25, 0, 0))
        vis.AddTypicalLights()
        while vis.Run() and system.GetChTime() < duration:
            vis.BeginScene()
            vis.Render()
            vis.EndScene()
            system.DoStepDynamics(step)


    def main() -> int:
        parser = argparse.ArgumentParser()
        parser.add_argument("--no-vis", action="store_true")
        parser.add_argument("--duration", type=float, default=0.2)
        parser.add_argument("--step", type=float, default=STEP)
        args = parser.parse_args()
        if args.no_vis:
            print_diagnostics(*simulate(args.duration, args.step))
        else:
            run_visual(args.duration, args.step)
        return 0


    if __name__ == "__main__":
        raise SystemExit(main())
    '''
)


def record(
    *,
    record_id: str,
    original_id: str,
    prompt: str,
    think_steps: list[str],
    code: str,
    explanation: str,
    source_file: str,
    domain: str,
    api_tags: list[str],
    constants: dict,
    diagnostics: list[str],
    mechanism_title: str,
    mechanism_summary: str,
) -> dict:
    think = "<think>\n" + "\n".join(f"{i + 1}. {step}" for i, step in enumerate(think_steps)) + "\n</think>"
    assistant = f"{think}\n\n```python\n{code}```\n\n{explanation}"
    return {
        "id": record_id,
        "messages": [
            {"role": "user", "content": prompt},
            {"role": "assistant", "content": assistant},
        ],
        "metadata": {
            "task_family": "nl2code",
            "prompt_strength": "weak",
            "source_file": source_file,
            "source_group": "ports",
            "domain": domain,
            "api_tags": api_tags,
            "constants": constants,
            "diagnostics": diagnostics,
            "mechanism_title": mechanism_title,
            "mechanism_summary": mechanism_summary,
            "requires_no_vis": True,
            "requires_visualization": True,
            "original_record_id": original_id,
            "quality_tier": "gold_rewrite_v1_batch_001",
            "gold_rewrite": {
                "prompt_preserved": True,
                "style_goal": "frontier-model-like teaching answer with locally verified PyChrono API",
                "truth_source": "local PyChrono source plus validator",
                "validator_required": True,
            },
        },
    }


def rows() -> list[dict]:
    return [
        record(
            record_id="pychrono_gold_rewrite_v1_000001_nl2code_spring_mass",
            original_id="pychrono_manual_gold_v2_000113_05_nl2code_weak",
            prompt="Can you make a clean PyChrono spring-mass demo with a real coil spring, starting slightly stretched, and print the spring force check headlessly?",
            think_steps=[
                "Model one translational mass in zero gravity with the linear law F = -k(x-L0) - c*v.",
                "Use ChSystemNSC, one fixed ground body, a visible anchor marker, and a visible 1 kg sphere.",
                "Connect the sphere to ground using ChLinkTSDA with L0=1.0, k=100, and c=1.",
                "Attach ChVisualShapeSpring directly to the TSDA so the spring is a coil, not a rod.",
                "Expose --no-vis, --duration, and --step; print length, extension, link force, and analytic force.",
            ],
            code=SPRING_CODE,
            explanation="This version keeps the mechanism small and readable: one visible mass, one fixed anchor, and one physical `ChLinkTSDA` with a native coil visual. The headless output checks the same linear force law used by the link.",
            source_file="pychrono_demos/ports/mini_spring_damper.py",
            domain="linear_tsda_spring_mass",
            api_tags=["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkTSDA", "ChVisualShapeSpring"],
            constants={"REST_LENGTH": 1.0, "INITIAL_LENGTH": 1.05, "STIFFNESS": 100.0, "DAMPING": 1.0, "MASS": 1.0, "STEP": 0.001},
            diagnostics=["x", "vx", "spring_length", "extension", "link_force", "analytic_force", "bodies", "links"],
            mechanism_title="linear TSDA spring-mass oscillator",
            mechanism_summary="A 1 kg visible sphere starts 5 cm beyond a 1 m spring rest length and is connected to ground by a coil-rendered TSDA.",
        ),
        record(
            record_id="pychrono_gold_rewrite_v1_000002_nl2code_distance_constraint",
            original_id="pychrono_manual_gold_v2_000105_05_nl2code_weak",
            prompt="Can you make a PyChrono demo of a heavy point mass held exactly one meter from a fixed anchor, with a quick headless check that the distance constraint is staying tight?",
            think_steps=[
                "Model the mechanism as a 50 kg point mass constrained by |p_mass-p_anchor| = 1 m under gravity.",
                "Use ChSystemNSC with gravity in -y, a fixed anchor body, a visible anchor marker, and a visible red sphere.",
                "Use ChLinkDistance for the physical constraint and add a segment visual only as a cue.",
                "Advance the same system in visual and --no-vis modes with a stable 1 ms step.",
                "Print mass position, current distance, length error, target length, and object counts.",
            ],
            code=DISTANCE_CODE,
            explanation="The segment is only a visual cue; the constraint itself is the `ChLinkDistance`. The no-vis diagnostic reports the current length and length error so the sample checks the actual kinematic relation.",
            source_file="pychrono_demos/ports/mini_distance_constraint.py",
            domain="distance_constraint_mass",
            api_tags=["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChLinkDistance", "ChVisualShapeSegment"],
            constants={"LENGTH": 1.0, "MASS": 50.0, "GRAVITY": 9.81, "STEP": 0.001},
            diagnostics=["pos", "distance", "length_error", "target_length", "mass", "gravity", "bodies", "links"],
            mechanism_title="distance-constrained heavy mass",
            mechanism_summary="A 50 kg visible sphere is held exactly one meter from a fixed anchor by a ChLinkDistance while gravity pulls in -y.",
        ),
        record(
            record_id="pychrono_gold_rewrite_v1_000003_nl2code_revolute_torque",
            original_id="pychrono_manual_gold_v2_000112_05_nl2code_weak",
            prompt="Can you make a PyChrono revolute-Z demo where a visible arm is driven by a constant torque, and print angle/omega checks headlessly?",
            think_steps=[
                "Model a single rigid arm rotating about a fixed z-axis revolute joint in zero gravity.",
                "Use ChBody with explicit inertia and attach box, hub, and tip visuals so the rotation is easy to see.",
                "Constrain the arm with ChLinkLockRevolute at the origin and enable ForceRz as a constant 1 N m torque.",
                "Use tau = Izz*alpha to compute the expected angular speed trend for the headless check.",
                "Print revolute angle, local omega_z, expected omega_z, torque, inertia, and object counts.",
            ],
            code=REVOLUTE_CODE,
            explanation="The visual arm is a real rigid body, not a drawn line. The revolute joint supplies the z-axis constraint, and the active `ForceRz` torque drives the rotation checked in no-vis mode.",
            source_file="pychrono_demos/ports/mini_revolute_z.py",
            domain="revolute_z_torque",
            api_tags=["ChSystemNSC", "ChBody", "ChLinkLockRevolute", "ChVisualShapeBox", "ChVisualShapeCylinder", "ChVisualShapeSphere"],
            constants={"TORQUE_Z": 1.0, "INERTIA_Z": 1.0, "STEP": 0.001},
            diagnostics=["rz", "wz", "expected_wz", "torque_z", "inertia_z", "bodies", "links"],
            mechanism_title="revolute-Z torque arm",
            mechanism_summary="A visible rigid arm is constrained by a z-axis revolute joint and driven by a constant torque about that joint axis.",
        ),
    ]


def extract_code(text: str) -> str:
    match = CODE_RE.search(text)
    return match.group(1) if match else ""


def extract_think(text: str) -> str:
    match = THINK_RE.search(text)
    return match.group(0) if match else ""


def write_jsonl(path: Path, data: list[dict]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for item in data:
            text = json.dumps(item, ensure_ascii=False, sort_keys=True)
            if PROVENANCE_TOKEN in text.lower():
                raise RuntimeError(f"provenance leak in {item['id']}")
            handle.write(text + "\n")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    SCRIPT_DIR.mkdir(parents=True, exist_ok=True)
    data = rows()
    write_jsonl(OUT_PATH, data)

    for item in data:
        code = extract_code(item["messages"][1]["content"])
        script_name = item["id"].replace("pychrono_gold_rewrite_v1_", "") + ".py"
        (SCRIPT_DIR / script_name).write_text(code, encoding="utf-8")

    users = [item["messages"][0]["content"] for item in data]
    assistants = [item["messages"][1]["content"] for item in data]
    thinks = [extract_think(text) for text in assistants]
    codes = [extract_code(text) for text in assistants]
    summary = {
        "records": len(data),
        "task_family": "nl2code",
        "duplicate_user_prompts": len(users) - len(set(users)),
        "duplicate_assistants": len(assistants) - len(set(assistants)),
        "duplicate_think_blocks": len(thinks) - len(set(thinks)),
        "duplicate_code_blocks": len(codes) - len(set(codes)),
        "missing_think": sum(1 for think in thinks if not think),
        "missing_code": sum(1 for code in codes if not code),
        "missing_no_vis": [item["id"] for item, code in zip(data, codes) if "--no-vis" not in code],
        "families": dict(Counter(item["metadata"]["task_family"] for item in data)),
        "domains": dict(Counter(item["metadata"]["domain"] for item in data)),
        "source_files": [item["metadata"]["source_file"] for item in data],
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, sort_keys=True))
    if (
        summary["duplicate_user_prompts"]
        or summary["duplicate_assistants"]
        or summary["duplicate_think_blocks"]
        or summary["duplicate_code_blocks"]
        or summary["missing_think"]
        or summary["missing_code"]
        or summary["missing_no_vis"]
    ):
        raise RuntimeError(f"gold rewrite batch001 quality failure: {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
