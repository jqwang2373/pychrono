# Flagship Demo Prompt

Generate a PyChrono world-simulator demo from this natural-language request:

> A utility vehicle drives through a busy port dock loading lane, brakes near cargo pallets, and lightly pushes loose freight crates on wet concrete. The scene should show vehicle dynamics, tire interaction, cargo contact, a dock edge, stacked containers, barriers, and a cinematic final image.

The demo separates physics and presentation:

- PyChrono simulates the HMMWV vehicle, terrain contact, rigid cargo bodies, and a vehicle-mounted collision proxy.
- A renderer consumes the exported trajectory and creates the final presentation image.
- Irrlicht screenshots are treated only as debugging evidence, not the final visual target.
