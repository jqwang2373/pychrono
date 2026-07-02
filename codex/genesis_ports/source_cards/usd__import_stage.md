# Genesis Source Card: usd__import_stage

- Source: `external/genesis-world/examples/usd/import_stage.py`
- Category: `usd`
- Source hash: `27e342a29f08`
- Portability: `review`
- Conversion action: `manual_source_card_first`
- Verification gate: `static_catalog_gate`

## Source Semantics

examples/usd/import_stage.py builds a Genesis usd example using Plane, USD. Asset references: no external asset refs. Portability is `review` via `manual_source_card_first`.

## Genesis API Surface

- Morphs: `Plane, USD`
- Materials: `none`
- Options: `ViewerOptions`
- Sensors: `none`
- Surfaces: `none`
- Renderers: `none`
- Flags: `mesh_or_stage_asset`

## Asset References

- None.

## PyChrono Strategy

Write a source card, then decide between exact PyChrono dynamics, semantic surrogate, or metadata-only record.

## Known Limitations

- Needs manual review because the API pattern is not covered by the current rule set.
