#!/usr/bin/env python3
from __future__ import annotations

import json

from write_batch009_initial_records import MANUAL_DIR, make_records, write_jsonl


BATCH_PATH = MANUAL_DIR / "batch_010_accepted_partial.jsonl"
NEW_PREFIXES = {
    "pychrono_manual_gold_v2_000201",
    "pychrono_manual_gold_v2_000202",
    "pychrono_manual_gold_v2_000203",
    "pychrono_manual_gold_v2_000204",
}


def load_existing() -> list[dict]:
    if not BATCH_PATH.exists():
        return []
    rows: list[dict] = []
    for line in BATCH_PATH.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return [row for row in rows if not any(row["id"].startswith(prefix) for prefix in NEW_PREFIXES)]


def bushing_config() -> dict:
    diagnostics = ["pos", "velocity", "omega_local", "marker_sum", "max_marker_sum", "displacement_to_anchor", "max_y", "max_speed", "spring_length", "spring_extension", "k_diag", "damping_y", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/connector_rigid_body_spring_damper_test.py",
        "source_group": "ports",
        "domain": "six_dof_rigid_body_bushing_spring_damper",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkBushing", "ChMatrix66d", "ChLinkTSDA", "ChVisualShapeSpring"],
        "constants": {"MASS": 1.0, "INERTIA": 1.0, "STIFFNESS": 5000.0, "DAMPING_Y": 50.0, "INITIAL_VY": 10.0, "INITIAL_OMEGA_X": 25.1327412287, "STEP": 0.0001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "six-DOF rigid body bushing spring-damper",
        "mechanism_summary": "A launched rigid box is restrained to ground by a six-DOF `ChLinkBushing` with diagonal stiffness/damping matrices, while an offset zero-force TSDA coil visual shows the compliant connection.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with body pose/velocity, angular velocity, marker metric, bushing displacement, visual spring length, stiffness/damping, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "anchor rail and target marker"},
            {"name": "launched_body", "api": "ChBodyEasyBox", "mass": 1.0, "inertia": [1, 1, 1], "initial_velocity": [0, 10, 0], "initial_omega_local": [25.1327, 0, 0], "visual": "red box with marker sphere"},
        ],
        "links": [
            {"api": "ChLinkBushing", "stiffness_diag": [5000, 5000, 5000, 5000, 5000, 5000], "damping_diag": [0, 50, 0, 5, 0, 0], "frame": [0, 1, 0]},
            {"api": "ChLinkTSDA", "role": "zero-force coil visual", "visual": "ChVisualShapeSpring"},
        ],
        "validation": {"equations": ["marker_sum=marker.x+marker.y", "displacement_to_anchor=||body_pos-[0,1,0]||", "extension=L-L0"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000201",
        "name": "six-DOF bushing spring-damper",
        "metadata": metadata,
        "graph": graph,
        "code_file": "rigid_bushing_spring_damper_curated.py",
        "weak_prompt": "Can you make a PyChrono demo where a rigid body is launched into a six-DOF spring-damper bushing, with a visible coil showing the compliant connection and a no-vis motion summary?",
        "precise_prompt": "Write a PyChrono zero-gravity rigid-body spring-damper demo with a 1 kg visible box, inertia [1,1,1], initial velocity [0,10,0], local angular velocity [8*pi,0,0], a `ChLinkBushing` at [0,1,0] with stiffness diagonal [5000]*6 and damping diagonal [0,50,0,5,0,0], an offset zero-force `ChLinkTSDA` with `ChVisualShapeSpring`, dt=0.0001, and no-vis diagnostics for body position, velocity, local angular velocity, marker sum, max marker sum, displacement to anchor, max y, max speed, visual spring length and extension, stiffness, y damping, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a rigid body restrained by a six-DOF bushing with a coil spring visual.",
        "nl2api_precise_user": "Give me the object graph for a 1 kg launched box, diagonal `ChLinkBushing`, and offset visual TSDA coil.",
        "think_api2nl_weak": ["Read the graph as a six-DOF compliant rigid-body support", "Mention the launched body and bushing matrices", "Keep the coil as TSDA visualization, not the actual force law", "Ask for pose, marker, speed, and spring-length diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve mass, inertia, initial velocity, angular velocity, stiffness, damping, and dt", "Map six-DOF compliance to ChLinkBushing", "Map the visual connector to ChLinkTSDA plus ChVisualShapeSpring", "Compute displacement_to_anchor and extension", "Require body/link counts"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create fixed ground and a visible moving box", "Add ChLinkBushing with diagonal matrices", "Add an offset zero-force coil TSDA", "Validate pose, speed, marker metric, and extension"],
        "think_nl2api_precise": ["Map stiffness and damping diagonals into ChMatrix66d", "Map initial translational and angular velocities", "Map bushing frame at [0,1,0]", "Map marker_sum and displacement equations", "Expose max_y and max_speed diagnostics"],
        "think_code_weak": ["Build the zero-gravity rigid-body scene", "Create a visible launched box and ground anchor", "Attach a six-DOF ChLinkBushing", "Add a coil-rendered TSDA as the readable spring visual", "Step the dynamics", "Track marker, displacement, speed, and extension", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact mass, inertia, initial state, stiffness, damping, and dt", "Fill ChMatrix66d diagonal stiffness/damping matrices", "Initialize ChLinkBushing at the anchor frame", "Compute marker_sum=x+y and displacement_to_anchor", "Track max_y, max_speed, and max_marker_sum", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My rigid-body spring demo only draws a coil between two points. It does not actually constrain all six rigid-body DOFs or report useful motion diagnostics. What should I repair?",
        "think_repair": ["Keep the launched rigid-body mechanism", "Use ChLinkBushing for real six-DOF compliance", "Use a separate TSDA only for coil visualization", "Track body pose, speed, marker metric, and extension", "Print stiffness and damping settings"],
        "repair_answer": "Targeted repair:\n- Add a real `ChLinkBushing` with diagonal 6x6 stiffness and damping matrices; do not rely on a decorative spring for the six-DOF force law.\n- Keep a separate zero-force `ChLinkTSDA` with `ChVisualShapeSpring` so the compliant connection is visible.\n- Give the body both translational and angular initial velocity.\n- Print body position, velocity, local angular velocity, marker sum, displacement to anchor, spring length/extension, max speed, and body/link counts in `--no-vis`.",
        "code_note": "The bushing supplies the actual six-DOF compliance; the TSDA is present so the visual training example has a real coil rather than a rod.",
    }


def coordinate_spring_config() -> dict:
    diagnostics = ["u", "exact", "error", "max_abs_error", "velocity", "max_speed", "spring_length", "extension", "spring_force", "min_u", "max_u", "mass", "k", "c", "force", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/coordinate_spring_damper.py",
        "source_group": "ports",
        "domain": "coordinate_spring_damper_slider",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockPrismatic", "ChLinkTSDA", "ChVisualShapeSpring", "ChForce", "ChFunctionConst"],
        "constants": {"LENGTH": 0.5, "MASS": 1.6, "STIFFNESS": 4000.0, "DAMPING_RATIO": 0.05, "DAMPING": 8.0, "INITIAL_DISPLACEMENT": -0.08, "INITIAL_VELOCITY": 1.0, "FORCE": 80.0, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "coordinate spring-damper slider with analytic reference",
        "mechanism_summary": "A 1.6 kg visible slider is constrained by a prismatic joint, pulled by an x-force, and connected to ground by a coil-rendered TSDA spring-damper whose displacement is compared to the damped oscillator solution.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with displacement, analytic reference, error, velocity, spring length/force, extrema, constants, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, 0, 0]},
        "bodies": [
            {"name": "slider", "api": "ChBodyEasyBox", "mass": 1.6, "initial_displacement": -0.08, "initial_velocity": 1.0, "visual": "orange cube"},
            {"name": "anchor_and_rail", "api": "ChBodyEasySphere/ChBodyEasyBox", "fixed": True, "visual": "black anchor plus guide rail"},
        ],
        "links": [
            {"api": "ChLinkLockPrismatic", "axis": "X", "role": "locks transverse coordinates"},
            {"api": "ChLinkTSDA", "rest_length": 0.5, "k": 4000, "c": 8.0, "visual": "ChVisualShapeSpring"},
        ],
        "loads": [{"api": "ChForce", "function": "ChFunctionConst(80)", "direction": "x"}],
        "validation": {"equations": ["m*u''+c*u'+k*u=F", "u_exact=e^(-zeta*w0*t)*(c1*cos(w*t)+c2*sin(w*t))+F/k", "spring_force=-k*(L-L0)-c*dL/dt"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000202",
        "name": "coordinate spring-damper slider",
        "metadata": metadata,
        "graph": graph,
        "code_file": "coordinate_spring_slider_curated.py",
        "weak_prompt": "Can you make a PyChrono 1D spring-mass slider with a visible coil spring, a constant force, and a no-vis comparison against the analytic damped oscillator solution?",
        "precise_prompt": "Write a PyChrono zero-gravity coordinate spring-damper slider with rest length 0.5, mass 1.6, stiffness 4000, damping ratio 0.05 so c=8, initial displacement -0.08, initial x velocity 1.0, constant x force 80, a `ChLinkLockPrismatic` x guide, a `ChLinkTSDA` with `ChVisualShapeSpring`, dt=0.001, and no-vis diagnostics for displacement u, analytic displacement, error, max absolute error, velocity, max speed, spring length, extension, spring force, min/max u, mass, k, c, force, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a 1D forced spring-mass oscillator with a coil spring and analytic reference check.",
        "nl2api_precise_user": "Give me the graph for a 1.6 kg prismatic slider with k=4000, c=8, rest length 0.5, constant force 80, and exact-solution diagnostics.",
        "think_api2nl_weak": ["Read the graph as a one-dimensional spring-mass-damper", "Mention prismatic locking of transverse motion", "Keep the spring as a real ChLinkTSDA with coil visual", "Mention constant x force and analytic reference", "Ask for error and spring-force diagnostics"],
        "think_api2nl_precise": ["Preserve mass, rest length, stiffness, damping, initial state, force, and dt", "Map the guide to ChLinkLockPrismatic", "Map spring-damper to ChLinkTSDA and ChVisualShapeSpring", "Map the ODE m*u''+c*u'+k*u=F", "Require exact-solution error and extrema"],
        "think_nl2api_weak": ["Use ChSystemNSC with zero gravity", "Create anchor, rail, and visible slider mass", "Constrain slider with a prismatic joint", "Attach a coil-rendered TSDA spring-damper", "Validate displacement against the analytic oscillator"],
        "think_nl2api_precise": ["Map damping c=2*zeta*sqrt(m*k)", "Map constant force through ChForce and ChFunctionConst", "Map u=x-L0 and spring_force=-k*(L-L0)-c*v", "Map max_abs_error and min/max displacement", "Expose all constants in metadata"],
        "think_code_weak": ["Build the slider scene", "Create fixed anchor/rail and visible mass", "Add prismatic guide and coil TSDA", "Apply constant x force", "Step the oscillator", "Compare u to the analytic damped solution", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact m, k, c, L0, initial displacement, velocity, force, and dt", "Compute zeta and damped natural frequency", "Use ChLinkLockPrismatic for x-only motion", "Use ChVisualShapeSpring on the TSDA", "Track max error, speed, and displacement extrema", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My spring-mass slider uses a visible rod instead of a coil and I cannot tell whether the spring response matches the expected oscillator. What should I repair?",
        "think_repair": ["Keep the 1D slider oscillator", "Use ChLinkLockPrismatic for the guide", "Use ChLinkTSDA plus ChVisualShapeSpring for the spring", "Add the analytic damped-oscillator formula", "Print displacement error and spring force"],
        "repair_answer": "Targeted repair:\n- Replace any rod visualization with a real `ChLinkTSDA` carrying `ChVisualShapeSpring`.\n- Add a `ChLinkLockPrismatic` so the mass moves only along x.\n- Apply the constant x load with `ChForce` and `ChFunctionConst`.\n- Compute the analytic solution of `m*u''+c*u'+k*u=F` and print displacement error, spring length, extension, spring force, extrema, and counts in `--no-vis`.",
        "code_note": "This record teaches a real coordinate spring-damper with a coil visual and an analytic verification signal, not just a moving cube.",
    }


def kinematic_tree_config() -> dict:
    diagnostics = ["q_chrono", "qd", "q_rk4", "rk4_delta", "euler_delta", "mid", "pivot_error", "max_pivot_error", "min_y", "max_abs_qd", "mass", "inertia_pivot_z", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/kinematic_tree_pendulum.py",
        "source_group": "ports",
        "domain": "one_link_kinematic_tree_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkLockRevolute", "ChVisualShapeSphere", "ChVisualShapeCylinder"],
        "constants": {"LENGTH": 0.5, "WIDTH": 0.1, "DENSITY": 1000.0, "GRAVITY": 9.81, "INITIAL_Q": -1.5707963268, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "one-link kinematic-tree pendulum analogue",
        "mechanism_summary": "A one-link pendulum represents a RevoluteZ kinematic-tree link as a visible rigid bar with endpoint markers, a revolute support, and scalar Euler/midpoint/RK4 comparison diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with Chrono angle/rate, RK4 and Euler deltas, midpoint position, pivot error, extrema, mass/inertia, and counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground", "api": "ChBody", "fixed": True, "visual": "pivot, axis cylinder, rail"},
            {"name": "pendulum_link", "api": "ChBodyEasyBox", "length": 0.5, "width": 0.1, "density": 1000, "initial_q": -1.5708, "visual": "blue link with endpoint markers"},
            {"name": "tip_reference", "api": "ChBodyEasySphere", "fixed": True, "visual": "initial tip marker"},
        ],
        "links": [{"api": "ChLinkLockRevolute", "axis": "Z", "role": "RevoluteZ support"}],
        "validation": {"equations": ["I_pivot=I_com+m*(L/2)^2", "qdd=(m*g*L/2/I_pivot)*sin(q)", "rk4_delta=q_chrono-q_rk4"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000203",
        "name": "one-link kinematic-tree pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "kinematic_tree_pendulum_curated.py",
        "weak_prompt": "Can you make a PyChrono one-link pendulum that behaves like a simple kinematic-tree RevoluteZ link and prints a short RK4 comparison in no-vis mode?",
        "precise_prompt": "Write a PyChrono one-link kinematic-tree pendulum analogue with length 0.5, width 0.1, density 1000, gravity [0,-9.81,0], initial generalized angle q=-pi/2, initial qd=0, a visible `ChBodyEasyBox` link with endpoint and pivot markers, a z-axis `ChLinkLockRevolute` at the pivot, scalar Euler/midpoint/RK4 integrations of qdd=(m*g*L/2/I_pivot)*sin(q), dt=0.001, and no-vis diagnostics for Chrono q, qd, RK4 q, RK4 delta, Euler delta, link midpoint, pivot error, max pivot error, min y, max |qd|, mass, pivot inertia, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono graph for a one-link RevoluteZ pendulum with scalar integrator comparison diagnostics.",
        "nl2api_precise_user": "Give me the object graph for a length-0.5 one-link pendulum with initial q=-pi/2 and RK4/Euler comparison metrics.",
        "think_api2nl_weak": ["Read the graph as a one-link kinematic-tree pendulum analogue", "Mention the visible revolute support and endpoint markers", "Mention scalar Euler/midpoint/RK4 comparison", "Ask for pivot error and angle diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve length, width, density, gravity, initial q, and dt", "Map the link to ChBodyEasyBox and support to ChLinkLockRevolute", "Map q to body angle with a pi/2 offset", "Map qdd=(m*g*L/2/I)*sin(q)", "Require RK4/Euler deltas and pivot-error metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity in -y", "Create ground, visible pendulum link, and tip reference marker", "Add a z-axis revolute support", "Run scalar integrators beside Chrono", "Validate angle, pivot closure, and midpoint"],
        "think_nl2api_precise": ["Map mass=density*L*W^2", "Map I_pivot=I_com+m*(L/2)^2", "Map q_chrono from the body z angle", "Map scalar Euler/midpoint/RK4 updates", "Expose max pivot error and max angular speed"],
        "think_code_weak": ["Build the visible pendulum scene", "Create a revolute-supported link with endpoint markers", "Advance Chrono dynamics", "Integrate the scalar pendulum with RK4 and Euler", "Compare q_chrono to q_rk4", "Track pivot closure and extrema", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, density, gravity, q0, qd0, and dt", "Compute mass and pivot inertia", "Use qdd=(m*g*L/2/I)*sin(q)", "Map q to Chrono body angle with a pi/2 offset", "Track pivot error, min_y, and max |qd|", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My one-link pendulum demo only prints the body position. I need it to show the kinematic-tree coordinate and prove the pivot constraint is behaving. What should I repair?",
        "think_repair": ["Keep the one-link RevoluteZ pendulum", "Expose q from the body angle", "Add scalar RK4/Euler comparison", "Compute pivot closure error", "Print q, qd, deltas, midpoint, and inertia"],
        "repair_answer": "Targeted repair:\n- Compute the generalized coordinate `q` from the link's z rotation instead of only printing Cartesian position.\n- Add a scalar reference integration using `qdd=(m*g*L/2/I_pivot)*sin(q)`.\n- Print `q_chrono`, `q_rk4`, `rk4_delta`, `euler_delta`, link midpoint, pivot error, maximum pivot error, mass, and pivot inertia.\n- Keep endpoint/pivot marker visuals so the RevoluteZ support is readable.",
        "code_note": "The example teaches how a kinematic-tree RevoluteZ link maps to an explicit Chrono body and joint, with scalar integration used as the verification signal.",
    }


def controlled_double_pendulum_config() -> dict:
    diagnostics = ["phi0", "relative_angle", "desired", "errors", "max_errors", "tip", "min_tip_y", "max_tip_speed", "omega", "length", "bodies", "links"]
    metadata = {
        "source_file": "pychrono_demos/ports/double_pendulum_2d_control.py",
        "source_group": "ports",
        "domain": "controlled_planar_double_pendulum",
        "api_tags": ["ChSystemNSC", "ChBodyEasyBox", "ChLinkMotorRotationAngle", "ChFunctionSine", "ChVisualShapeSphere"],
        "constants": {"LENGTH": 1.0, "WIDTH": 0.055, "MASS": 1.0, "INERTIA": 1.0, "OMEGA": 0.5, "STEP": 0.001},
        "diagnostics": diagnostics,
        "requires_visualization": True,
        "requires_no_vis": True,
        "quality_tier": "manual_gold_v2_batch_010_partial",
        "mechanism_title": "angle-controlled planar double pendulum",
        "mechanism_summary": "Two visible planar links are driven by angle motors: the first motor imposes an absolute sinusoidal angle and the second imposes an equal-and-opposite relative sinusoidal angle, with tip and tracking diagnostics.",
        "manual_review": {"status": "accepted_after_manual_read", "validated_no_vis": True, "validation_note": "0.2 s no-vis run passed with absolute/relative angles, desired profiles, tracking errors, tip path metrics, and object counts."},
    }
    graph = {
        "system": {"api": "ChSystemNSC", "gravity": [0, -9.81, 0]},
        "bodies": [
            {"name": "ground_and_support", "api": "ChBody/ChBodyEasySphere", "fixed": True, "visual": "support marker and reference plate"},
            {"name": "link1", "api": "ChBodyEasyBox", "length": 1.0, "mass": 1.0, "visual": "blue bar with endpoint markers"},
            {"name": "link2", "api": "ChBodyEasyBox", "length": 1.0, "mass": 1.0, "visual": "red bar with endpoint markers"},
        ],
        "links": [
            {"api": "ChLinkMotorRotationAngle", "name": "absolute motor", "function": "+0.5*pi*sin(0.5*pi*t)"},
            {"api": "ChLinkMotorRotationAngle", "name": "relative motor", "function": "-0.5*pi*sin(0.5*pi*t)"},
        ],
        "validation": {"equations": ["phi0_des=0.5*pi*sin(OMEGA*pi*t)", "rel_des=-0.5*pi*sin(OMEGA*pi*t)", "tip=link2.TransformPointLocalToParent([L/2,0,0])"], "diagnostics": diagnostics},
    }
    return {
        "prefix": "pychrono_manual_gold_v2_000204",
        "name": "controlled double pendulum",
        "metadata": metadata,
        "graph": graph,
        "code_file": "controlled_double_pendulum_curated.py",
        "weak_prompt": "Can you build a PyChrono controlled double pendulum where two angle motors follow sinusoidal targets and the no-vis output checks tracking error and tip motion?",
        "precise_prompt": "Write a PyChrono planar double pendulum with two visible 1.0 m links, width 0.055, mass 1.0, gravity [0,-9.81,0], an absolute `ChLinkMotorRotationAngle` at the support using phi0=0.5*pi*sin(0.5*pi*t), a relative `ChLinkMotorRotationAngle` between links using rel=-0.5*pi*sin(0.5*pi*t), endpoint markers, a support marker and reference plate, dt=0.001, and no-vis diagnostics for phi0, relative angle, desired angles, tracking errors, max errors, tip position, min tip y, max tip speed, omega, length, body count, and link count.",
        "nl2api_weak_user": "I need the PyChrono API graph for a two-link pendulum driven by absolute and relative angle motors.",
        "nl2api_precise_user": "Give me the object graph for two 1 m links with `ChLinkMotorRotationAngle` targets +0.5*pi*sin(0.5*pi*t) and -0.5*pi*sin(0.5*pi*t).",
        "think_api2nl_weak": ["Read the graph as a controlled planar double pendulum", "Mention absolute and relative angle motors", "Mention sinusoidal targets and endpoint visuals", "Ask for tracking-error and tip diagnostics", "Keep no-vis validation explicit"],
        "think_api2nl_precise": ["Preserve length, width, mass, gravity, target functions, and dt", "Map motors to ChLinkMotorRotationAngle", "Map target functions to ChFunctionSine", "Compute phi0 and relative angle from body yaw", "Require max error and tip path metrics"],
        "think_nl2api_weak": ["Use ChSystemNSC with gravity", "Create two visible link bodies and fixed support", "Add absolute and relative angle motors", "Attach sinusoidal angle functions", "Validate motor tracking and tip motion"],
        "think_nl2api_precise": ["Map phi0_des=0.5*pi*sin(OMEGA*pi*t)", "Map rel_des=-0.5*pi*sin(OMEGA*pi*t)", "Map yaw_z extraction for actual angles", "Map tip point from link2 local +L/2", "Expose max_errors and max_tip_speed"],
        "think_code_weak": ["Build the two-link pendulum scene", "Create support, reference plate, and visible endpoint markers", "Add absolute and relative angle motors", "Set sinusoidal angle functions", "Step the system", "Track angle errors and tip path", "Print no-vis diagnostics"],
        "think_code_precise": ["Use exact geometry, mass, target amplitude, omega, gravity, and dt", "Use ChLinkMotorRotationAngle at support and elbow", "Extract phi0 and rel from body yaw angles", "Compute desired angles with sin(OMEGA*pi*t)", "Track max tracking errors and tip speed", "Print all requested diagnostics", "Keep argparse --no-vis runnable"],
        "repair_user": "My double-pendulum controller demo moves the links, but I do not know whether the absolute and relative angle targets are actually being followed. What should I repair?",
        "think_repair": ["Keep the two-link controlled pendulum", "Use ChLinkMotorRotationAngle for both joints", "Expose desired absolute and relative angle equations", "Compute actual yaw and relative yaw", "Print tracking errors and tip metrics"],
        "repair_answer": "Targeted repair:\n- Use one `ChLinkMotorRotationAngle` from link 1 to ground for the absolute angle and one from link 2 to link 1 for the relative angle.\n- Set the target functions to `+0.5*pi*sin(0.5*pi*t)` and `-0.5*pi*sin(0.5*pi*t)`.\n- Extract actual `phi0` and `relative_angle` from body yaw and compare them to the desired profiles.\n- Print instantaneous and maximum tracking errors, tip position, minimum tip height, maximum tip speed, and object counts in `--no-vis`.",
        "code_note": "This record focuses on motorized joint tracking, so the validation reports angle targets, actual angles, and tip motion rather than just link positions.",
    }


def main() -> int:
    configs = [bushing_config(), coordinate_spring_config(), kinematic_tree_config(), controlled_double_pendulum_config()]
    rows = load_existing()
    new_rows: list[dict] = []
    for cfg in configs:
        group = make_records(cfg)
        write_jsonl(MANUAL_DIR / cfg["code_file"].replace("_curated.py", "_records.jsonl"), group)
        new_rows.extend(group)
    write_jsonl(BATCH_PATH, rows + new_rows)
    print(f"preserved {len(rows)} existing records; appended {len(new_rows)} records; total {len(rows) + len(new_rows)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
