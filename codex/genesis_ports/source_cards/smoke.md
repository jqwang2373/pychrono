# Genesis Source Card: smoke

- Source: `external/genesis-world/examples/smoke.py`
- Category: `root`
- Source hash: `88fa7af1aea2`
- Portability: `review`
- Conversion action: `manual_source_card_first`
- Verification gate: `static_catalog_gate`

## Source Semantics

examples/smoke.py builds a Genesis root example using Genesis scene. Asset references: no external asset refs. Portability is `review` via `manual_source_card_first`.

## Genesis API Surface

- Morphs: `none`
- Materials: `none`
- Options: `SFOptions, SimOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `gpu_or_multi_env`

## Asset References

- None.

## PyChrono Strategy

Write a source card, then decide between exact PyChrono dynamics, semantic surrogate, or metadata-only record.

## Known Limitations

- Needs manual review because the API pattern is not covered by the current rule set.
