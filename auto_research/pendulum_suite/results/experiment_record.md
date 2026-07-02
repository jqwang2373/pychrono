# Auto Research Based on Chrono Agentic: Pendulum Suite

## Protocol

question -> formalize predicate -> analytic baseline if available -> PyChrono experiment -> search/optimization -> verification -> result record -> next hypothesis

## Case A: calibrated inverse thresholds

| target | threshold | reference | error |
|---|---:|---:|---:|
| horizontal | 4.429616 | 4.429447 | +0.000169 |
| top_neighborhood | 6.262755 | 6.262618 | +0.000137 |
| clear_top | 6.264341 | 6.264184 | +0.000157 |

## Case B: damping identification

True damping: `0.120000` N s/m.
Identified damping: `0.120000` N s/m.
First peak target/fit: `1.334211` / `1.334211`.
Peak ratio target/fit: `0.864557` / `0.864557`.

## Case C: torque pulse swing-up

Pulse duration: `0.350` s.
Minimum torque: `18.738556` N m.
Below/above max theta: `3.133136` / `9.428553` rad.

## Convergence records

- Case A bisection trace: `case_a_convergence.csv`.
- Case B ternary-search trace: `case_b_convergence.csv`.
- Case C bisection trace: `case_c_convergence.csv`.
- Full normalized dialogue/action trajectory: `agent_process_trace.md`.
- Final Case A bracket widths: `{'case_a_horizontal': 0.0001554523912279393, 'case_a_top_neighborhood': 0.00010036305390315192, 'case_a_clear_top': 0.00010323056972882938}`.
- Final Case B interval width: `1.764370e-09`.
- Final Case C bracket width: `1.907349e-04`.

## Timestep sensitivity

| dt | horizontal error | top error | clear error |
|---:|---:|---:|---:|
| 1.0e-02 | +2.656208e-03 | +7.865218e-03 | +7.899050e-03 |
| 5.0e-03 | +7.907796e-04 | +1.943798e-03 | +2.014908e-03 |
| 1.0e-03 | +1.689700e-04 | +1.372631e-04 | +1.567575e-04 |
| 5.0e-04 | +1.351760e-05 | +3.690001e-05 | +5.352696e-05 |

## Failure and repair note

The first formulation conflated reaching the top separatrix with clearing the top. The repaired protocol separates a top-neighborhood predicate from a finite-time clear-top predicate with an angle margin.

## Configuration

```json
{
  "length": 1.0,
  "mass": 1.0,
  "gravity": 9.81,
  "radius": 0.045,
  "duration": 8.0,
  "step": 0.001,
  "top_y_tol": 0.001,
  "clear_angle_margin": 0.02,
  "bisection_tol": 0.0002,
  "bisection_iters": 28,
  "damping_true": 0.12,
  "damping_initial_speed": 4.0,
  "torque_pulse_duration": 0.35
}
```
