# NL/Image-to-PyChrono Fancy Scene Batch 01

This batch contains 30 scene-first PyChrono demos for NL/image-to-simulation generation.
The emphasis is on complete visual environments: kitchens, warehouses, docks, labs, restaurants,
ship decks, city intersections, data centers, museums, and other promptable places.

Each scene includes:
- a natural-language prompt;
- an SVG sketch prompt standing in for image input;
- a standalone PyChrono script with `--no-vis`;
- dynamic objects and a diagnostic summary.

Run one:

```bash
conda run -n chrono python demos/01_kitchen_island_chain_reaction.py --no-vis --duration 0.20
conda run -n chrono python demos/01_kitchen_island_chain_reaction.py
```

Validate:

```bash
conda run -n chrono python validate_batch.py --duration 0.08
```

| ID | Scene | Tags |
|---|---|---|
| `01_kitchen_island_chain_reaction` | Fancy scene: kitchen island chain reaction | kitchen, domestic scene, collision |
| `02_warehouse_forklift_pallet_storm` | Fancy scene: warehouse forklift pallet storm | warehouse, forklift, pallet dynamics |
| `03_container_port_crane_swing` | Fancy scene: container port crane swing | dock, container port, crane payload |
| `04_construction_site_rebar_drop` | Fancy scene: construction site rebar drop | construction, beam impact, site scene |
| `05_airport_baggage_sorter` | Fancy scene: airport baggage sorter | airport, baggage, conveyor |
| `06_restaurant_service_robot` | Fancy scene: restaurant service robot tray spill | restaurant, service robot, tray dynamics |
| `07_ship_deck_cargo_shift` | Fancy scene: ship deck cargo shift | ship deck, cargo shift, tilted floor |
| `08_hospital_supply_room` | Fancy scene: hospital supply room cart impact | hospital, supply cart, indoor scene |
| `09_supermarket_checkout_spill` | Fancy scene: supermarket checkout spill | supermarket, checkout, groceries |
| `10_subway_platform_luggage` | Fancy scene: subway platform luggage bump | subway, platform, luggage |
| `11_lab_bench_instrument_spill` | Fancy scene: robotics lab bench instrument spill | lab, robotics, instrumentation |
| `12_greenhouse_pot_cascade` | Fancy scene: greenhouse pot cascade | greenhouse, plants, cascade |
| `13_city_intersection_delivery` | Fancy scene: city intersection delivery bots | city, delivery robots, intersection |
| `14_garage_tool_wall` | Fancy scene: garage tool wall accident | garage, tools, rolling tire |
| `15_museum_exhibit_kinetic` | Fancy scene: museum kinetic exhibit | museum, kinetic exhibit, gallery |
| `16_data_center_cable_tray` | Fancy scene: data center cable tray | data center, cables, maintenance cart |
| `17_farm_barn_hay_bales` | Fancy scene: barn hay-bale push | farm, barn, hay bales |
| `18_rail_yard_coupling` | Fancy scene: rail yard coupling | rail yard, coupling, impact |
| `19_aquarium_service_scene` | Fancy scene: aquarium service robot | aquarium, service robot, transparent tank |
| `20_power_substation_inspection` | Fancy scene: power substation inspection | substation, inspection robot, industrial scene |
| `21_movie_set_stunt_props` | Fancy scene: movie set stunt props | movie set, stunt, props |
| `22_fire_station_gear_rack` | Fancy scene: fire station gear rack | fire station, gear rack, rolling cylinders |
| `23_library_book_cart` | Fancy scene: library book cart cascade | library, book cart, falling books |
| `24_bakery_mixer_counter` | Fancy scene: bakery mixer counter | bakery, mixer, countertop |
| `25_parking_garage_barrier` | Fancy scene: parking garage barrier bump | parking garage, barrier, rolling tire |
| `26_school_science_fair` | Fancy scene: school science fair chain reaction | school, science fair, chain reaction |
| `27_desert_base_rover` | Fancy scene: desert base rover cargo drop | desert base, rover, rocks |
| `28_winter_curling_hall` | Fancy scene: winter curling hall | sports venue, curling, low friction |
| `29_marine_research_lab` | Fancy scene: marine research lab rolling tanks | marine lab, sample tanks, cart impact |
| `30_space_station_cargo_bay` | Fancy scene: space station cargo bay | space station, low gravity, tethered cargo |
