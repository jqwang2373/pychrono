# Meaningful PyChrono Demos

These demos are small, visual scenes that connect simulation mechanics to an
engineering or physics idea.

Run from the repository root:

```bash
conda run -n chrono python codex/meaningful_demos/seismic_isolation.py
conda run -n chrono python codex/meaningful_demos/momentum_transfer.py
conda run -n chrono python codex/meaningful_demos/tuned_mass_damper.py
```

`seismic_isolation.py` compares a stiff structure and an isolated structure on
the same shaking base input.

`momentum_transfer.py` shows a Newton-cradle-style collision row and prints the
sphere velocities.

`tuned_mass_damper.py` compares a simple tower and a tower with a tuned top mass
that absorbs vibration energy.
