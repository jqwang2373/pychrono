# Gold Rewrite Batch 004 Review

Status: validated API/NL pilot batch.

Purpose:

- Add non-code API grounding records alongside the runnable `nl2code` gold subset.
- For 5 representative demos, create 4 records each:
  - `api2nl` short high-level request
  - `api2nl` parameter-specific request
  - `nl2api` from high-level request to object graph
  - `nl2api` from parameter-specific request to object graph
- Keep prompts natural and keep PyChrono APIs grounded in structured object graphs.

Records:

- Count: 20
- Task families:
  - `api2nl`: 10
  - `nl2api`: 10
- Prompt strengths:
  - `weak`: 10
  - `precise`: 10
- Quality tier: `gold_rewrite_v1_batch_004`

Covered demos:

1. `linear_tsda_spring_mass`
   - Source: `pychrono_demos/ports/mini_spring_damper.py`
   - APIs: `ChSystemNSC`, `ChBodyEasySphere`, `ChLinkTSDA`, `ChVisualShapeSpring`
   - Key grounding: coil-rendered TSDA and headless spring-force diagnostics

2. `distance_constraint_pendulum`
   - Source: `pychrono_demos/ports/distance_constraint_pendulum.py`
   - APIs: `ChSystemNSC`, `ChBodyEasySphere`, `ChLinkDistance`
   - Key grounding: fixed-length constraint, visible bob, length-error diagnostics

3. `kinematic_linkage`
   - Source: `pychrono_demos/mbs/slider_crank/slider_crank.py`
   - APIs: `ChLinkMotorRotationSpeed`, `ChLinkLockRevolute`, `ChLinkLockPrismatic`
   - Key grounding: crank, rod, piston, and kinematic piston-position check

4. `fea_ancf_cable`
   - Source: `pychrono_demos/fea/misc/cables.py`
   - APIs: `ChSystemSMC`, `ChMesh`, `ChNodeFEAxyzD`, `ChElementCableANCF`, `ChVisualShapeFEA`
   - Key grounding: ANCF cable nodes/elements, tip force, rigid tip attachment

5. `vehicle_hmmwv_tire_model_choice`
   - Source: `pychrono_demos/vehicle/misc/tire.py`
   - APIs: `HMMWV_Full`, `SetTireType`, `RigidTerrain`, `DriverInputs`
   - Key grounding: tire model selection and headless vehicle/terrain diagnostics

Quality screen:

- Duplicate user prompts: 0
- Duplicate assistant answers: 0
- Missing think blocks: 0
- `nl2api` JSON object graph parse errors: 0
- Provenance scan: clean

Validation:

- `write_gold_rewrite_batch004_api_nl.py` generated and parsed 20 JSONL records.
- Every `nl2api` assistant answer has a valid fenced JSON object graph.
- This batch intentionally has no runnable Python code blocks; runnable-code validation remains attached to the `nl2code` batches.

Artifacts:

- `batch_004_api_nl_gold.jsonl`
- `batch_004_api_nl_gold_summary.json`
- `write_gold_rewrite_batch004_api_nl.py`
