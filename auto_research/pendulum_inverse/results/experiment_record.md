# Pendulum Inverse Auto-Research Record

## Research Question

For a one-meter distance-constrained PyChrono pendulum released from the bottom, what is the minimum initial tangential speed required to reach horizontal, approach the top, or clear the top within a finite simulation window?

## Analytic Baseline

- Horizontal: `sqrt(2 g L)`.
- Top separatrix for a rigid/distance pendulum: `2 sqrt(g L)`.
- The finite-time clear-top predicate uses a small angle margin, so its searched threshold is expected to be slightly above the separatrix.

## Protocol

- L=1.0, m=1.0, g=9.81.
- PyChrono step=0.001, duration=8.0.
- Top neighborhood tolerance=0.001.
- Clear-top angle margin=0.02 rad.
- Bisection tolerance=0.0002.

## Results

| target | predicate | PyChrono v0 | analytic v0 | error | max length error |
|---|---|---:|---:|---:|---:|
| Reach horizontal | `max_y >= 0` | 4.429616 | 4.429447 | +0.000169 | 9.811e-06 |
| Reach top neighborhood | `max_y >= L - 0.001` | 6.262755 | 6.262618 | +0.000137 | 1.961e-05 |
| Clear top in finite time | `max_theta >= pi + 0.02` | 6.264341 | 6.264184 | +0.000157 | 1.962e-05 |

## Interpretation

The horizontal and top-neighborhood thresholds recover the energy baseline closely.  The finite-time clear-top threshold is intentionally higher than the separatrix because the predicate requires crossing past the unstable top by a nonzero angle within the fixed simulation duration.
