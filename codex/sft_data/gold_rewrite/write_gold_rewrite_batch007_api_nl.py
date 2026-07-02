#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path

from api_nl_writer_common import write_batch


ROOT = Path(__file__).resolve().parents[3]
OUT_DIR = ROOT / "codex/sft_data/gold_rewrite"
OUT_PATH = OUT_DIR / "batch_007_api_nl_gold.jsonl"
SUMMARY_PATH = OUT_DIR / "batch_007_api_nl_gold_summary.json"
BATCH_TIER = "gold_rewrite_v1_batch_007"


DEMOS = [
    {
        "slug": "tiny_force_mass",
        "source_file": "pychrono_demos/ports/mass_point_force.py",
        "domain": "tiny_constant_force_mass_point",
        "api_tags": ["ChSystemNSC", "ChBodyEasySphere", "ChForce", "ChFunctionConst", "ChBodyEasyBox"],
        "constants": {"mass": 10.0, "x0": -0.8, "force_x": 0.001, "dt": 0.001},
        "diagnostics": ["x", "vx", "exact_x", "exact_vx", "x_error", "vx_error", "max_x_error", "max_vx_error", "force_x", "mass", "acceleration"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "mass", "api": "ChBodyEasySphere", "mass": 10.0, "initial_position": [-0.8, 0, 0], "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "scale_rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "thin reference rail for tiny displacement"},
            ],
            "loads": [{"api": "ChForce", "target": "mass", "direction": "x", "magnitude": 0.001, "function": {"api": "ChFunctionConst"}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["x", "vx", "exact_x=x0+0.5*(F/m)*t^2", "exact_vx=(F/m)*t", "x_error", "vx_error", "max_errors", "force_x", "mass", "acceleration"],
        },
        "weak_request": "Can you make a tiny-force PyChrono mass-point demo and print a no-vis check against the exact constant-acceleration solution?",
        "precise_request": "Build a zero-gravity PyChrono mass-point demo with a visible 10 kg sphere starting at x=-0.8 m and a constant 0.001 N x-force applied with `ChForce`/`ChFunctionConst`. Add a fixed scale rail visual, support `--no-vis --duration --step`, and print x, vx, exact x/vx from a=F/m, x/vx errors, max errors, force, mass, acceleration, body count, and link count.",
    },
    {
        "slug": "planar_joint_tsda",
        "source_file": "pychrono_demos/mbs/misc/planar.py",
        "domain": "planar_joint_with_tsda_spring",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPlanar", "ChLinkTSDA", "ChVisualShapeSpring", "ChVisualSystemIrrlicht"],
        "constants": {"initial_pos": [-1.25, -0.75, 0.1], "rest_length": 1.9, "spring_k": 100.0, "damping_c": 5.0, "dt": 0.005},
        "diagnostics": ["body_pos", "body_speed", "planar_constraints", "planar_violation", "max_abs_z", "spring_length", "spring_velocity", "spring_force", "spring_visual"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "sliding_box", "api": "ChBodyEasyBox", "initial_position": [-1.25, -0.75, 0.1], "visual": {"shape": "box", "color": "blue"}},
                {"name": "planar_plate", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "xy plate cue"},
                {"name": "anchor_marker", "api": "ChBodyEasySphere", "fixed": True, "visual": "spring anchor marker"},
            ],
            "links": [
                {"api": "ChLinkLockPlanar", "between": ["ground", "sliding_box"], "plane": "xy"},
                {"api": "ChLinkTSDA", "between": ["ground", "sliding_box"], "rest_length": 1.9, "k": 100.0, "c": 5.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "simulation": {"dt": 0.005, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["body_position", "body_speed", "planar_violation", "max_abs_z", "spring_length", "spring_velocity", "spring_force", "spring_visual"],
        },
        "weak_request": "Can you make a PyChrono demo where a box is constrained to a plane and pulled by a visible coil spring?",
        "precise_request": "Create a PyChrono planar-joint demo with a visible box starting at [-1.25, -0.75, 0.1], constrained by `ChLinkLockPlanar` to the xy plane, and attached to a fixed anchor by `ChLinkTSDA` with rest length 1.9 m, k=100 N/m, and c=5 Ns/m. Render the spring with `ChVisualShapeSpring`, support `--no-vis --duration --step`, and print body position/speed, planar violation, max abs z, spring length/velocity/force, and whether the spring visual is present.",
    },
    {
        "slug": "stiff_spring_pendulum",
        "source_file": "pychrono_demos/ports/stiff_spring_pendulum.py",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": {"mass": 2.5, "rest_length": 0.8, "spring": 4000.0, "damping": 200.0, "gravity": 9.81, "dt": 0.001},
        "diagnostics": ["length", "stretch", "spring_force", "body_position", "speed"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "anchor_marker", "api": "ChBodyEasyBox", "fixed": True, "visual": "fixed support marker"},
                {"name": "bob", "api": "ChBodyEasySphere", "mass": 2.5, "visual": {"shape": "sphere", "color": "red"}},
            ],
            "links": [{"api": "ChLinkTSDA", "between": ["ground", "bob"], "rest_length": 0.8, "k": 4000.0, "c": 200.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["spring_length", "stretch", "spring_force", "bob_position", "speed"],
        },
        "weak_request": "Write a runnable PyChrono spring pendulum with a visible coil spring, a fixed anchor, and a bob under gravity. Include a viewer and a no-vis spring diagnostic.",
        "precise_request": "Build a PyChrono spring pendulum under gravity 9.81 m/s^2 with a visible 2.5 kg bob attached to a fixed anchor by `ChLinkTSDA`. Use rest length 0.8 m, spring coefficient 4000 N/m, damping 200 Ns/m, and render the compliant element with `ChVisualShapeSpring` as a coil. Support `--no-vis --duration --step` and print spring length, stretch, spring force, bob position, and speed.",
    },
    {
        "slug": "constrained_spring_x_load",
        "source_file": "pychrono_demos/ports/constrained_spring_with_x_load.py",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasySphere", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"mass": 1.0, "length": 1.0, "stiffness": 1000.0, "damping": 80.0, "force": 10.0, "dt": 0.001},
        "diagnostics": ["displacement", "static_ref", "spring_length", "spring_force", "transverse", "vx"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "ground", "api": "ChBody", "fixed": True},
                {"name": "slider_mass", "api": "ChBodyEasySphere", "mass": 1.0, "visual": {"shape": "sphere", "color": "blue"}},
                {"name": "guide_rail", "api": "ChBodyEasyBox", "fixed": True, "collision": False, "visual": "prismatic guide"},
            ],
            "links": [
                {"api": "ChLinkLockPrismatic", "between": ["ground", "slider_mass"], "axis": "x"},
                {"api": "ChLinkTSDA", "between": ["ground", "slider_mass"], "rest_length": 1.0, "k": 1000.0, "c": 80.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "loads": [{"api": "ChForce", "target": "slider_mass", "direction": "x", "magnitude": 10.0, "function": {"api": "ChFunctionConst"}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["displacement", "static_ref=F/k", "spring_length", "spring_force", "transverse_lock_error", "vx"],
        },
        "weak_request": "Can you make a PyChrono demo of a mass on a prismatic guide, pulled by a constant x-force and attached to ground by a visible coil spring-damper?",
        "precise_request": "Create a zero-gravity PyChrono spring-slider: a visible 1 kg mass constrained by `ChLinkLockPrismatic` along x, pulled by a constant 10 N x-force, and connected to ground by `ChLinkTSDA` with rest length 1.0 m, k=1000 N/m, and c=80 Ns/m. Render the spring as a `ChVisualShapeSpring` coil, support `--no-vis --duration --step`, and print displacement, static_ref=F/k, spring length, spring force, transverse lock error, and vx.",
    },
    {
        "slug": "newton_cradle_restitution_rows",
        "source_file": "pychrono_demos/ports/newtons_cradle_restitution.py",
        "domain": "newton_cradle_restitution_rows",
        "api_tags": ["ChSystemNSC", "ChContactMaterialNSC", "ChBodyEasySphere", "ChBodyEasyBox", "SetCollisionSystemType", "SetRestitution"],
        "constants": {"radius": 0.14, "spacing": 0.287, "projectile_offset": 0.26, "projectile_speed": -1.55, "restitution": [1.0, 0.95, 0.8, 0.1], "dt": 0.00075},
        "diagnostics": ["contacts", "max_contacts", "rows", "spheres", "first_vx", "projectile_vx", "row_ke", "restitution_values"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0], "collision_system": "configured for contact rows"},
            "rows": [{"api": "ChContactMaterialNSC", "restitution": value, "sphere_radius": 0.14, "spacing": 0.287, "projectile_speed": -1.55} for value in [1.0, 0.95, 0.8, 0.1]],
            "bodies": [{"api": "ChBodyEasySphere", "role": "row spheres and projectile", "collision": True}, {"api": "ChBodyEasyBox", "role": "row base/reference visuals", "fixed": True}],
            "simulation": {"dt": 0.00075, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["contact_count", "max_contacts", "row_count", "sphere_count", "first_vx", "projectile_vx", "row_kinetic_energy", "restitution_values"],
        },
        "weak_request": "Can you make a PyChrono Newton-cradle comparison with several restitution values and a no-vis contact/velocity report?",
        "precise_request": "Build a PyChrono Newton-cradle comparison with four side-by-side sphere rows using restitution values 1.0, 0.95, 0.8, and 0.1. Use sphere radius 0.14 m, spacing 0.287 m, projectile offset 0.26 m, projectile speed -1.55 m/s, visible contact spheres, and NSC contact materials. Support `--no-vis --duration --step` and print contacts, max contacts, row count, sphere count, first-sphere velocity, projectile velocity, row kinetic energy, and restitution values.",
    },
    {
        "slug": "tsda_builtin_vs_functor",
        "source_file": "pychrono_demos/mbs/misc/tsda_builtin_vs_force_functor.py",
        "domain": "spring_damper",
        "api_tags": ["ChSystemNSC", "ChBody", "ChVisualShapeBox", "ChVisualShapeSphere", "ChLinkTSDA", "ChVisualShapeSpring", "ForceFunctor"],
        "constants": {"mass": 1.0, "rest_length": 1.5, "spring_coef": 50.0, "damping_coef": 1.0, "dt": 0.001},
        "diagnostics": ["lengths", "velocities", "forces", "force_delta", "body_y", "body_vy"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "built_in_mass", "api": "ChBody", "mass": 1.0, "visual": [{"api": "ChVisualShapeSphere"}, {"api": "ChVisualShapeBox", "role": "label/marker"}]},
                {"name": "functor_mass", "api": "ChBody", "mass": 1.0, "visual": [{"api": "ChVisualShapeSphere"}, {"api": "ChVisualShapeBox", "role": "label/marker"}]},
            ],
            "links": [
                {"name": "built_in_tsda", "api": "ChLinkTSDA", "rest_length": 1.5, "k": 50.0, "c": 1.0, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
                {"name": "functor_tsda", "api": "ChLinkTSDA", "force": {"api": "ForceFunctor", "law": "F=-k*(L-L0)-c*Ldot"}, "visual": {"api": "ChVisualShapeSpring", "style": "coil"}},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["lengths", "velocities", "forces", "force_delta", "body_y", "body_vy"],
        },
        "weak_request": "Can you make a PyChrono demo comparing a normal linear TSDA spring-damper against the same law implemented with a custom ForceFunctor?",
        "precise_request": "Create a PyChrono side-by-side comparison with two 1 kg visible masses connected to ground by `ChLinkTSDA`. The first TSDA uses built-in rest length 1.5 m, k=50 N/m, c=1 Ns/m; the second uses a Python `ForceFunctor` implementing the same `F=-k*(L-L0)-c*Ldot` law. Render both links with `ChVisualShapeSpring` coils, support `--no-vis --duration --step`, and print lengths, velocities, forces, force delta, body y positions, and y velocities.",
    },
    {
        "slug": "seismic_isolation",
        "source_file": "pychrono_demos/meaningful/seismic_isolation.py",
        "domain": "vibration_isolation",
        "api_tags": ["ChSystemNSC", "ChBody", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": {"structure_mass": 10.0, "amp": 0.35, "freq": 1.15, "stiff_k": 700.0, "stiff_c": 7.0, "isolated_k": 75.0, "isolated_c": 18.0, "anchor_length": 0.75, "dt": 0.001},
        "diagnostics": ["base", "stiff_drift", "isolated_drift", "peak_drift", "spring_lengths", "spring_forces"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "base_input": {"formula": "x=A*sin(2*pi*f*t)", "amp": 0.35, "freq": 1.15},
            "structures": [
                {"name": "stiff_structure", "api": "ChBodyEasyBox", "mass": 10.0, "support": {"api": "ChLinkTSDA", "k": 700.0, "c": 7.0, "visual": "coil"}},
                {"name": "isolated_structure", "api": "ChBodyEasyBox", "mass": 10.0, "support": {"api": "ChLinkTSDA", "k": 75.0, "c": 18.0, "visual": "coil"}},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["base_motion", "stiff_drift", "isolated_drift", "peak_drift", "spring_lengths", "spring_forces"],
        },
        "weak_request": "Can you make a PyChrono seismic-isolation comparison with one stiff structure and one softer isolated structure on the same shaking base input?",
        "precise_request": "Build a PyChrono seismic-isolation comparison with two visible 10 kg structures on the same sinusoidal base input x=0.35*sin(2*pi*1.15*t). Use one stiff support TSDA with k=700 N/m and c=7 Ns/m, and one isolated support TSDA with k=75 N/m and c=18 Ns/m. Render support springs as `ChVisualShapeSpring` coils, support `--no-vis --duration --step`, and print base motion, stiff/isolated drift, peak drift, spring lengths, and spring forces.",
    },
    {
        "slug": "tuned_mass_damper",
        "source_file": "pychrono_demos/meaningful/tuned_mass_damper.py",
        "domain": "vibration_control",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkTSDA", "ChVisualShapeSpring", "ChVector3d", "ChVisualSystemIrrlicht"],
        "constants": {"tower_mass": 20.0, "absorber_mass": 2.0, "tower_k": 85.0, "tower_c": 0.9, "tmd_k": 8.5, "tmd_c": 1.6, "initial_offset": 0.65, "rest_to_anchor": 0.9, "dt": 0.001},
        "diagnostics": ["plain_x", "tmd_tower_x", "absorber_x", "peak", "anchor_forces", "tmd_force"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
            "bodies": [
                {"name": "plain_tower", "api": "ChBodyEasyBox", "mass": 20.0, "visual": "tower without absorber"},
                {"name": "tmd_tower", "api": "ChBodyEasyBox", "mass": 20.0, "visual": "tower with absorber"},
                {"name": "absorber", "api": "ChBodyEasyBox", "mass": 2.0, "visual": {"shape": "small top mass", "color": "yellow"}},
            ],
            "links": [
                {"api": "ChLinkTSDA", "role": "plain tower support", "k": 85.0, "c": 0.9, "visual": {"api": "ChVisualShapeSpring"}},
                {"api": "ChLinkTSDA", "role": "tmd tower support", "k": 85.0, "c": 0.9, "visual": {"api": "ChVisualShapeSpring"}},
                {"api": "ChLinkTSDA", "role": "absorber spring-damper", "k": 8.5, "c": 1.6, "visual": {"api": "ChVisualShapeSpring"}},
            ],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["plain_x", "tmd_tower_x", "absorber_x", "peak_response", "anchor_forces", "tmd_force"],
        },
        "weak_request": "Can you build a PyChrono tuned-mass-damper demo with two towers, where one tower has a small yellow absorber mass on top?",
        "precise_request": "Create a PyChrono tuned-mass-damper comparison with a plain 20 kg tower and a second 20 kg tower carrying a visible yellow 2 kg absorber. Use tower support TSDA values k=85 N/m and c=0.9 Ns/m, absorber TSDA values k=8.5 N/m and c=1.6 Ns/m, initial offset 0.65 m, and rest-to-anchor distance 0.9 m. Render springs as coils, support `--no-vis --duration --step`, and print plain tower x, TMD tower x, absorber x, peak response, anchor forces, and TMD force.",
    },
    {
        "slug": "prismatic_force_vs_body_force",
        "source_file": "pychrono_demos/mbs/misc/prismatic_force.py",
        "domain": "actuated_prismatic_joint",
        "api_tags": ["ChSystemNSC", "ChBody", "ChLinkLockPrismatic", "ChLinkForce", "ChForce", "ChFunctionSine", "ChVisualShapeCylinder", "ChVisualShapeBox", "ChVisualSystemIrrlicht"],
        "constants": {"mass": 1.0, "start_x": -4.0, "force_amplitude": 4.0, "freq": 1.0, "rail_z": [-1.0, 1.0], "dt": 0.001},
        "diagnostics": ["force", "link_x", "body_x", "x_delta", "link_vx", "body_vx", "vx_delta", "analytic_x", "analytic_vx", "analytic_error"],
        "graph": {
            "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
            "bodies": [
                {"name": "joint_force_slider", "api": "ChBody", "mass": 1.0, "initial_x": -4.0, "visual": "slider on upper rail"},
                {"name": "body_force_slider", "api": "ChBody", "mass": 1.0, "initial_x": -4.0, "visual": "slider on lower rail"},
                {"name": "rails", "api": "ChVisualShapeCylinder/ChVisualShapeBox", "z_positions": [-1.0, 1.0]},
            ],
            "links": [{"api": "ChLinkLockPrismatic", "between": ["ground", "joint_force_slider"], "axis": "x"}, {"api": "ChLinkLockPrismatic", "between": ["ground", "body_force_slider"], "axis": "x"}, {"api": "ChLinkForce", "target": "joint_force_slider", "function": {"api": "ChFunctionSine", "amplitude": 4.0, "frequency": 1.0}}],
            "loads": [{"api": "ChForce", "target": "body_force_slider", "function": {"api": "ChFunctionSine", "amplitude": 4.0, "frequency": 1.0}}],
            "simulation": {"dt": 0.001, "default_duration": 0.2, "args": ["--no-vis", "--duration", "--step"]},
            "diagnostics": ["force", "link_x", "body_x", "x_delta", "link_vx", "body_vx", "vx_delta", "analytic_x", "analytic_vx", "analytic_error"],
        },
        "weak_request": "Can you make a PyChrono demo that compares pushing a prismatic slider with a joint force versus pushing a second slider with an equivalent body force?",
        "precise_request": "Build a zero-gravity PyChrono comparison with two 1 kg sliders starting at x=-4 m, each constrained by `ChLinkLockPrismatic` along x on separate visible rails. Drive one slider with `ChLinkForce` and the other with equivalent `ChForce`, both using `ChFunctionSine` amplitude 4 N and frequency 1 Hz. Support `--no-vis --duration --step` and print force, both x/vx values, x/vx deltas, analytic x/vx, and analytic error.",
    },
]


def main() -> int:
    summary = write_batch(
        out_path=OUT_PATH,
        summary_path=SUMMARY_PATH,
        demos=DEMOS,
        start_index=144,
        batch_tier=BATCH_TIER,
    )
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
