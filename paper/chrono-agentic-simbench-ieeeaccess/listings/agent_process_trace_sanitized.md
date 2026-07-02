T0. USER QUESTION AND RESEARCH CONTRACT
- Input: formulate a simulator-backed pendulum research example, not a
  single demonstration animation.
- Research acceptance contract: question card, PyChrono model, operational
  predicate, search trace, witness replay, convergence gate, and a bounded
  claim statement.
- Initial risk: a plausible analytic answer could bypass the simulator, and
  a plausible animation could bypass the numerical predicate.
- Decision: use the pendulum because it has an analytic calibration case,
  an identifiable damping case, and an inverse-design torque case.

T1. MODEL SELECTION AND PYCHRONO IMPLEMENTATION
- Build two compatible views of the same constrained pendulum.
- Visual witness view: visible pivot, bob, link, and trajectory in a
  PyChrono/Irrlicht scene for human inspection.
- Headless probe view: point bob, distance constraint, gravity, optional
  tangential load, fixed time horizon, fixed default timestep, and recorded
  diagnostic signals.
- Shared constants: mass 1 kg, length 1 m, gravity 9.81 m/s^2.
- Required diagnostics: maximum height, maximum unwrapped angle, final
  bracket width, distance-constraint residual, and pass/fail predicate.
- Acceptance rule: no result is accepted from a scalar value alone; every
  reported value must be supported by at least one replayed witness or a
  final fail/pass bracket.

T2. PREDICATE REPAIR BEFORE CASE A
- Initial ambiguous phrasing: "reach the top" was not sufficient.
- Repair: split the physical question into three executable predicates.
- Predicate A1, horizontal reach: pass when maximum bob height is at least
  the pivot height.
- Predicate A2, top-neighborhood reach: pass when maximum bob height is
  within 1 mm of the top height.
- Predicate A3, clear-top event: pass only when the unwrapped angle exceeds
  pi plus a 0.02 rad margin during the finite-time run.
- Consequence: the near-top threshold and the finite-time clear-top
  threshold are treated as different claims.

T3. CASE A, INVERSE INITIAL SPEED WITH ANALYTIC CHECKS
- Research question: find the minimum initial tangential speed for the three
  predicates in T2.
- Search method: bracket a false and true value, then apply bisection until
  the velocity bracket is no wider than 2.0e-4 m/s.
- Analytic baseline: horizontal reach should occur near sqrt(2 g L); the
  separatrix top-height threshold should occur near 2 sqrt(g L).
- Horizontal search:
  - A high probe at 5.0939 m/s passed with maximum height 0.3225 m.
  - Lower probes at 2.5469 and 3.8204 m/s failed.
  - Final false witness: 4.429460 m/s with maximum height just below the
    pivot level.
  - Final true witness: 4.429616 m/s with maximum height just above the
    pivot level.
  - Accepted width: 1.55e-4 m/s.
- Top-neighborhood search:
  - Target: maximum height at least L minus 1 mm.
  - Accepted value: 6.262755 m/s, maximum height 0.999039 m.
  - The false side remains below the height tolerance.
- Clear-top search:
  - Target: finite-time angle exceeds pi plus 0.02 rad.
  - Early probes below the top event failed even when the swing was visually
    high.
  - Final false witness: 6.264237 m/s, maximum angle 3.136 rad.
  - Final true witness: 6.264341 m/s, maximum angle 10.185 rad.
  - Interpretation: clear-top crossing is not the same evidence as near-top
    height.
- Convergence check:
  - The analytic height thresholds match the simulator thresholds to the
    reported tolerance at the default timestep.
  - Timestep refinement reduces the top-threshold error from 7.87e-3 m/s to
    3.69e-5 m/s.
- Case A accepted because the predicates were repaired, the bisection
  brackets closed, the analytic checks agreed, and timestep sensitivity was
  recorded.

T4. CASE B, DAMPED-PENDULUM IDENTIFICATION
- Research question: recover the damping coefficient used to generate a
  synthetic damped-pendulum trace.
- Target generation: use damping c = 0.12 N s/m and initial speed 4 m/s.
- Observations: first positive peak angle and the ratio between the second
  and first positive peaks.
- Objective: minimize the squared relative mismatch in both the first peak
  and the peak-decay ratio.
- Search method: ternary search over damping because the self-consistency
  objective is unimodal over the chosen interval.
- Early trajectory:
  - Iteration 1 compared 0.1667 and 0.3333 N s/m and kept the lower side.
  - Iteration 2 compared 0.1111 and 0.2222 N s/m and again kept the lower
    side.
  - Iteration 3 kept the side containing 0.1481 N s/m over 0.0741 N s/m.
- Lock-on trajectory:
  - By iteration 8, the active interval contained 0.120408 N s/m with
    objective 2.41e-7.
  - By iteration 14, the best tested value was 0.120020 N s/m with objective
    6.02e-10.
  - By iteration 26, the tested value 0.12000008 N s/m had objective
    9.29e-15.
- Final accepted result:
  - Damping estimate: 0.1200000003 N s/m.
  - Final interval width: 1.76e-9 N s/m.
  - Final objective: 1.26e-19.
  - Replay peaks match the synthetic first peak and decay ratio.
- Case B accepted because the recovered coefficient is supported by the
  search path, the final interval, and a replay against both target
  observables.

T5. CASE C, TORQUE-PULSE SWING-UP
- Research question: find the minimum torque-pulse amplitude that clears the
  top from rest.
- Model change: disable damping and apply a tangential torque-equivalent load
  only during the first 0.35 s of the run.
- Predicate: the same clear-top event from T2, so a visually high swing is
  still a failure unless the angle margin is crossed.
- Search method: bisection on pulse amplitude using the finite-time
  pass/fail predicate.
- Bracketing:
  - 25.0 N m passed with maximum angle 53.811 rad.
  - 12.5 N m failed with maximum angle 1.458 rad.
  - 18.75 N m passed with maximum angle 15.773 rad.
- Narrowing:
  - Probes at 15.625, 17.1875, 17.96875, 18.359375, 18.5546875,
    18.65234375, 18.701171875, 18.7255859375, and 18.73779296875 N m
    all failed.
  - First near-threshold passing probes occurred just above those failures.
- Final accepted bracket:
  - Last false witness: 18.738365 N m, maximum angle 3.133 rad.
  - First true witness: 18.738556 N m, maximum angle 9.429 rad.
  - Final bracket width: 1.91e-4 N m.
- Case C accepted because the answer has no analytic shortcut and is instead
  supported by a last-fail/first-pass simulator bracket under a declared
  timestep, horizon, and load model.

T6. PAPER-LEVEL PACKAGING AND EVIDENCE SCOPE
- Main text reports the equations, predicates, search rules, case narratives,
  representative probe excerpts, and convergence summaries.
- The appendix preserves this normalized action trace as an audit record of
  visible actions and accepted outputs.
- Hidden model reasoning, hidden instructions, raw tool payloads, and local
  file inventories are excluded from the manuscript.
- Platform claim: the auto-research suite demonstrates a reproducible
  question-to-evidence workflow for simulator-backed research questions;
  domain judgment remains responsible for real-system interpretation and
  scientific relevance.
