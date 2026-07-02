#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from precise_nl2code_writer_common import write_precise_batch


ROOT = Path(__file__).resolve().parents[3]
SOURCE_PATH = ROOT / "codex/sft_data/gold_rewrite/pychrono_sft_gold_rewrite_v1.jsonl"
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
SCRIPT_DIR = OUT_DIR / "scripts"
OUT_PATH = OUT_DIR / "batch_011_nl2code_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_011_nl2code_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_011"


SPECS = [
    {
        "new_id": "pychrono_gold_rewrite_v1_000236_nl2code_precise_constrained_spring_x_load",
        "source_id": "pychrono_gold_rewrite_v1_000021_nl2code_constrained_spring_x_load",
        "prompt": "Create a zero-gravity PyChrono spring-slider: a visible 1 kg mass constrained by `ChLinkLockPrismatic` along x, pulled by a constant 10 N x-force, and connected to ground by `ChLinkTSDA` with rest length 1.0 m, k=1000 N/m, and c=80 Ns/m. Render the spring as a `ChVisualShapeSpring` coil, support `--no-vis --duration --step`, and print displacement, static_ref=F/k, spring length, spring force, transverse lock error, and vx.",
        "think_steps": [
            "Use ChLinkLockPrismatic so the mass has only one translational coordinate along x.",
            "Connect the mass to ground with ChLinkTSDA using L0=1.0 m, k=1000 N/m, and c=80 Ns/m.",
            "Apply a constant 10 N force in x through ChForce and keep gravity disabled.",
            "Attach ChVisualShapeSpring to the TSDA so the spring is a coil, not a rigid rod.",
            "Print displacement, F/k static reference, spring force, transverse lock error, and velocity.",
        ],
        "explanation": "This precise version fixes the guide, load, and spring-damper constants. The headless diagnostics check both the spring force scale and the prismatic transverse lock.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000237_nl2code_precise_momentum_transfer_contacts",
        "source_id": "pychrono_gold_rewrite_v1_000022_nl2code_momentum_transfer_contacts",
        "prompt": "Build a PyChrono NSC contact row with one incoming sphere and six target spheres. Use radius 0.35 m, spacing 2.02*radius, incoming x position -2.4 m, incoming velocity 4.0 m/s, restitution 0.92, friction 0, and a short step around 0.0008 s. Add visible spheres and a reference strip, support `--no-vis --duration --step`, and print sphere count, contact count, x velocity list, x range, incoming vx, last-sphere vx, and momentum delta.",
        "think_steps": [
            "Use ChSystemNSC with contact-enabled spheres and a nearly elastic contact material.",
            "Place one incoming sphere and six target spheres in a row with spacing 2.02*radius.",
            "Give only the incoming sphere vx=4.0 m/s from x=-2.4 m.",
            "Use restitution 0.92 and zero friction so momentum transfer is visible through contacts.",
            "Print contact count, sphere velocities, x range, last-sphere velocity, and momentum delta.",
        ],
        "explanation": "The transfer is driven by contact, not prescribed motion. The no-vis output reports both collision activity and momentum balance indicators.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000238_nl2code_precise_newton_cradle_restitution",
        "source_id": "pychrono_gold_rewrite_v1_000023_nl2code_newton_cradle_restitution_rows",
        "prompt": "Build a PyChrono Newton-cradle comparison with four side-by-side sphere rows using restitution values 1.0, 0.95, 0.8, and 0.1. Use sphere radius 0.14 m, spacing 0.287 m, projectile offset 0.26 m, projectile speed -1.55 m/s, visible contact spheres, and NSC contact materials. Support `--no-vis --duration --step` and print contacts, max contacts, row count, sphere count, first-sphere velocity, projectile velocity, row kinetic energy, and restitution values.",
        "think_steps": [
            "Create four comparable contact rows with the same geometry but different restitution values.",
            "Use ChBodyEasySphere collision bodies and ChContactMaterialNSC per row.",
            "Launch one projectile per row with speed -1.55 m/s and offset 0.26 m.",
            "Keep the sphere radius and spacing fixed so restitution is the main variable.",
            "Print contacts, velocities, row kinetic energy, and restitution values for headless comparison.",
        ],
        "explanation": "This record asks for a comparative contact setup. The output summarizes how each restitution row behaves without requiring the viewer.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000239_nl2code_precise_tsda_builtin_vs_functor",
        "source_id": "pychrono_gold_rewrite_v1_000024_nl2code_tsda_builtin_vs_functor",
        "prompt": "Create a PyChrono side-by-side comparison with two 1 kg visible masses connected to ground by `ChLinkTSDA`. The first TSDA uses built-in rest length 1.5 m, k=50 N/m, c=1 Ns/m; the second uses a Python `ForceFunctor` implementing the same `F=-k*(L-L0)-c*Ldot` law. Render both links with `ChVisualShapeSpring` coils, support `--no-vis --duration --step`, and print lengths, velocities, forces, force delta, body y positions, and y velocities.",
        "think_steps": [
            "Build two matching mass-spring-damper columns in one ChSystemNSC scene.",
            "Configure the first TSDA with built-in rest length, spring coefficient, and damping coefficient.",
            "Configure the second TSDA with a ForceFunctor implementing the same linear law.",
            "Render both TSDA links with ChVisualShapeSpring coils for a fair visual comparison.",
            "Print lengths, velocities, forces, and force_delta to verify the APIs agree.",
        ],
        "explanation": "The training signal is API equivalence: built-in TSDA coefficients and a custom force functor should produce the same force law.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000240_nl2code_precise_seismic_isolation",
        "source_id": "pychrono_gold_rewrite_v1_000025_nl2code_seismic_isolation",
        "prompt": "Build a PyChrono seismic-isolation comparison with two visible 10 kg structures on the same sinusoidal base input x=0.35*sin(2*pi*1.15*t). Use one stiff support TSDA with k=700 N/m and c=7 Ns/m, and one isolated support TSDA with k=75 N/m and c=18 Ns/m. Render support springs as `ChVisualShapeSpring` coils, support `--no-vis --duration --step`, and print base motion, stiff/isolated drift, peak drift, spring lengths, and spring forces.",
        "think_steps": [
            "Drive both structures from the same sinusoidal base input so the comparison is fair.",
            "Use one stiff support spring-damper and one softer isolated support spring-damper.",
            "Represent both supports with ChLinkTSDA and coil visuals.",
            "Track relative drift against the moving base and accumulate peak drift.",
            "Print base motion, both drifts, peak drift, spring lengths, and spring forces.",
        ],
        "explanation": "The precise request fixes the base excitation and both support parameter sets. The diagnostics measure isolation through relative drift rather than screenshots.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000241_nl2code_precise_tuned_mass_damper",
        "source_id": "pychrono_gold_rewrite_v1_000026_nl2code_tuned_mass_damper",
        "prompt": "Create a PyChrono tuned-mass-damper comparison with a plain 20 kg tower and a second 20 kg tower carrying a visible yellow 2 kg absorber. Use tower support TSDA values k=85 N/m and c=0.9 Ns/m, absorber TSDA values k=8.5 N/m and c=1.6 Ns/m, initial offset 0.65 m, and rest-to-anchor distance 0.9 m. Render springs as coils, support `--no-vis --duration --step`, and print plain tower x, TMD tower x, absorber x, peak response, anchor forces, and TMD force.",
        "think_steps": [
            "Build two tower surrogates so the TMD response can be compared to a plain tower.",
            "Add a visible yellow absorber mass to only the second tower.",
            "Use TSDA supports for the towers and a separate TSDA for the absorber connection.",
            "Render the support and absorber springs as coils.",
            "Print tower displacements, absorber displacement, peak response, anchor forces, and TMD force.",
        ],
        "explanation": "This precise prompt makes the absorber mass and spring tuning explicit. The no-vis output checks the quantities that distinguish the damped tower from the plain tower.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000242_nl2code_precise_prismatic_force_vs_body_force",
        "source_id": "pychrono_gold_rewrite_v1_000027_nl2code_prismatic_joint_force_vs_body_force",
        "prompt": "Build a zero-gravity PyChrono comparison with two 1 kg sliders starting at x=-4 m, each constrained by `ChLinkLockPrismatic` along x on separate visible rails. Drive one slider with `ChLinkForce` and the other with equivalent `ChForce`, both using `ChFunctionSine` amplitude 4 N and frequency 1 Hz. Support `--no-vis --duration --step` and print force, both x/vx values, x/vx deltas, analytic x/vx, and analytic error.",
        "think_steps": [
            "Create two identical prismatic sliders on separate visible rails.",
            "Drive one slider through a prismatic joint force and the other through an equivalent body force.",
            "Use the same sinusoidal force function with amplitude 4 N and frequency 1 Hz.",
            "Compare link-driven and body-driven x/vx values against each other and an analytic reference.",
            "Print force, positions, velocities, deltas, analytic state, and analytic error.",
        ],
        "explanation": "This record contrasts two valid load application APIs while keeping the physical input identical. The diagnostics make the equivalence test explicit.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000243_nl2code_precise_slider_crank",
        "source_id": "pychrono_gold_rewrite_v1_000028_nl2code_slider_crank_engine",
        "prompt": "Build a zero-gravity PyChrono slider-crank with crank center [-1, 0.5, 0], crank radius 0.4 m, rod length 1.5 m, a piston constrained by `ChLinkLockPrismatic` along x, and a crank driven by `ChLinkMotorRotationSpeed` at pi rad/s. Use visible bodies for the crank, rod, and piston, support `--no-vis --duration --step`, and print crank angle, piston x/vx, piston travel, expected x from linkage geometry, kinematic error, and motor speed.",
        "think_steps": [
            "Build crank, rod, and piston as visible rigid bodies connected by revolute joints.",
            "Constrain the piston with a prismatic joint along x.",
            "Drive the crank at pi rad/s with ChLinkMotorRotationSpeed.",
            "Use crank radius 0.4 m and rod length 1.5 m to compute the expected piston position.",
            "Print crank angle, piston state, travel, expected x, kinematic error, and motor speed.",
        ],
        "explanation": "The piston is moved by the linkage constraints rather than direct assignment. The no-vis kinematic error checks the slider-crank geometry.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000244_nl2code_precise_universal_joint",
        "source_id": "pychrono_gold_rewrite_v1_000029_nl2code_universal_joint_bent_shafts",
        "prompt": "Build a zero-gravity PyChrono universal-joint coupling with two visible shafts of half length 2.0 m, an output-shaft bend angle pi/6, a `ChLinkMotorRotationAngle` driven by `ChFunctionRamp` at 1 rad/s, cylindrical supports, and a `ChLinkUniversal` between the shafts. Support `--no-vis --duration --step` and print input angle, bend angle, both shaft angular speeds, speed ratio, expected ratio, and ratio error.",
        "think_steps": [
            "Create input and output shaft bodies with visible cylinder and axis marker shapes.",
            "Drive the input shaft angle with a ChFunctionRamp of slope 1 rad/s.",
            "Support the shaft bodies with cylindrical constraints and connect them with ChLinkUniversal.",
            "Use the bend angle pi/6 to define the expected speed-ratio trend.",
            "Print input angle, bend angle, angular speeds, ratio, expected ratio, and error.",
        ],
        "explanation": "This precise prompt fixes the shaft geometry and drive function. The speed-ratio diagnostic is the main headless check for the universal joint.",
    },
    {
        "new_id": "pychrono_gold_rewrite_v1_000245_nl2code_precise_rotational_spring_functor",
        "source_id": "pychrono_gold_rewrite_v1_000030_nl2code_rotational_spring_functor",
        "prompt": "Create a zero-gravity PyChrono rotational spring demo with a visible body swinging about a tilted `ChLinkLockRevolute` located at [1, 0, 0] with joint x-angle pi/6. Add `ChLinkRSDA` with a `TorqueFunctor` using rest angle pi/6, spring k=40 N m/rad, damping c=2 N m s/rad, and initial angular speed 5 rad/s. Use a rotational spring visual, support `--no-vis --duration --step`, and print angle, rest angle, axis speed, torque, expected torque, torque error, peak angle, peak torque, and body position.",
        "think_steps": [
            "Use a tilted revolute joint to define the body's rotation axis.",
            "Attach ChLinkRSDA with a TorqueFunctor for T=-k*(angle-rest)-c*omega.",
            "Set rest angle pi/6, k=40, c=2, and initial angular speed 5 rad/s.",
            "Add ChVisualShapeRotSpring so the rotational spring is visible.",
            "Print torque and expected torque together with angle, speed, peaks, and body position.",
        ],
        "explanation": "The torque law is explicit in the request and checked in no-vis output. The revolute joint defines the axis while the RSDA supplies the spring-damper torque.",
    },
]


def main() -> int:
    summary = write_precise_batch(
        source_path=SOURCE_PATH,
        out_path=OUT_PATH,
        summary_path=SUMMARY_PATH,
        script_dir=SCRIPT_DIR,
        specs=SPECS,
        batch_tier=BATCH_TIER,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
