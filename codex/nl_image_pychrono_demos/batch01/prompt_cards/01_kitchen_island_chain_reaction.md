# Fancy scene: kitchen island chain reaction

## Natural-language input
From a kitchen photo/sketch, build a PyChrono scene where a rolling lemon hits a mug, knocks utensils across a kitchen island, and spills small ingredients.

## Image/sketch input
![input sketch](../input_sketches/01_kitchen_island_chain_reaction.svg)

Image input: kitchen island, cabinets, mugs, lemons, utensils, arrows showing the lemon rolling into the mug.

## PyChrono output
- Source: `../demos/01_kitchen_island_chain_reaction.py`
- Headless gate: `conda run -n chrono python demos/01_kitchen_island_chain_reaction.py --no-vis --duration 0.20`
- Scene tags: kitchen, domestic scene, collision
