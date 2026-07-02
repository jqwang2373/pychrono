from __future__ import annotations

import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DEMO_DIR = ROOT / "demos"
CARD_DIR = ROOT / "prompt_cards"
SKETCH_DIR = ROOT / "input_sketches"


C = {
    "ink": [0.06, 0.07, 0.08],
    "floor": [0.22, 0.25, 0.28],
    "wall": [0.70, 0.74, 0.78],
    "steel": [0.50, 0.54, 0.58],
    "blue": [0.06, 0.32, 0.72],
    "teal": [0.02, 0.52, 0.48],
    "orange": [0.88, 0.42, 0.08],
    "amber": [0.94, 0.68, 0.12],
    "red": [0.78, 0.13, 0.13],
    "green": [0.12, 0.55, 0.28],
    "purple": [0.38, 0.22, 0.72],
    "white": [0.88, 0.90, 0.92],
    "wood": [0.52, 0.31, 0.14],
    "glass": [0.55, 0.74, 0.86],
}


def box(name, pos, size, color, fixed=False, collision=True, density=700, **extra):
    item = {
        "name": name,
        "type": "box",
        "pos": pos,
        "size": size,
        "color": color,
        "fixed": fixed,
        "collision": collision,
        "density": density,
    }
    item.update(extra)
    return item


def sphere(name, pos, radius, color, fixed=False, collision=True, density=900, **extra):
    item = {
        "name": name,
        "type": "sphere",
        "pos": pos,
        "radius": radius,
        "color": color,
        "fixed": fixed,
        "collision": collision,
        "density": density,
    }
    item.update(extra)
    return item


def cyl(name, pos, radius, height, color, axis="Y", fixed=False, collision=True, density=900, **extra):
    item = {
        "name": name,
        "type": "cylinder",
        "pos": pos,
        "radius": radius,
        "height": height,
        "axis": axis,
        "color": color,
        "fixed": fixed,
        "collision": collision,
        "density": density,
    }
    item.update(extra)
    return item


def ramp(name, pos, size, angle, color, fixed=True):
    return box(name, pos, size, color, fixed=fixed, rot={"axis": [0, 0, 1], "angle": angle})


def scene(idx, slug, title, nl_prompt, image_prompt, tags, camera=None, duration=1.4, gravity=None):
    return {
        "id": f"{idx:02d}_{slug}",
        "title": title,
        "nl_prompt": nl_prompt,
        "image_prompt": image_prompt,
        "tags": tags,
        "camera": camera or [6.4, 4.4, 7.2],
        "duration": duration,
        "step": 1e-3,
        "gravity": gravity or [0, -9.81, 0],
        "friction": 0.62,
        "restitution": 0.12,
        "ground": box("ground", [0, -0.14, 0], [15.0, 0.25, 11.0], C["floor"], fixed=True, friction=0.8),
        "bodies": [],
        "springs": [],
        "revolutes": [],
        "motors": [],
        "track": [],
    }


def add_room(sc, width=10.0, depth=7.0, wall_color=None):
    wall_color = wall_color or C["wall"]
    sc["bodies"].append(box("back_wall", [0, 1.45, depth / 2], [width, 3.1, 0.16], wall_color, fixed=True, collision=False))
    sc["bodies"].append(box("left_wall", [-width / 2, 1.45, 0], [0.16, 3.1, depth], wall_color, fixed=True, collision=False))
    sc["bodies"].append(box("right_wall", [width / 2, 1.45, 0], [0.16, 3.1, depth], wall_color, fixed=True, collision=False))


def add_shelf(sc, prefix, x, z, color=None):
    color = color or C["steel"]
    sc["bodies"].append(box(f"{prefix}_frame", [x, 1.05, z], [0.12, 2.1, 1.25], color, fixed=True))
    for j, y in enumerate([0.38, 0.98, 1.58]):
        sc["bodies"].append(box(f"{prefix}_shelf_{j}", [x, y, z], [1.65, 0.08, 1.15], color, fixed=True))
    for i in range(6):
        sc["bodies"].append(box(f"{prefix}_box_{i}", [x - 0.55 + 0.36 * (i % 3), 0.58 + 0.60 * (i // 3), z + 0.18 * (-1) ** i], [0.28, 0.24, 0.34], [0.55, 0.33 + 0.05 * i, 0.16], density=450))


def add_container_stack(sc, prefix, x0, z0):
    colors = [C["blue"], C["orange"], C["teal"], C["red"], C["green"]]
    for i in range(8):
        x = x0 + (i % 4) * 1.25
        y = 0.33 + (i // 4) * 0.68
        z = z0 + 0.08 * ((i + 1) % 2)
        sc["bodies"].append(box(f"{prefix}_container_{i}", [x, y, z], [1.12, 0.58, 0.55], colors[i % len(colors)], density=1000, friction=0.75))


def add_barrels(sc, prefix, x0, z0, count=8):
    for i in range(count):
        sc["bodies"].append(cyl(f"{prefix}_barrel_{i}", [x0 + 0.35 * (i % 4), 0.26 + 0.03 * (i // 4), z0 + 0.42 * (i // 4)], 0.18, 0.48, [0.10, 0.36 + 0.05 * i, 0.65], axis="Y", restitution=0.35, density=850))


def add_scene_label_props(sc, prefix, z=-2.8):
    for i in range(4):
        sc["bodies"].append(box(f"{prefix}_light_post_{i}", [-4.5 + i * 3.0, 1.25, z], [0.08, 2.5, 0.08], C["ink"], fixed=True, collision=False))
        sc["bodies"].append(sphere(f"{prefix}_lamp_{i}", [-4.5 + i * 3.0, 2.55, z], 0.13, C["amber"], fixed=True, collision=False))


def build_scenes():
    scenes = []

    sc = scene(1, "kitchen_island_chain_reaction", "Fancy scene: kitchen island chain reaction", "From a kitchen photo/sketch, build a PyChrono scene where a rolling lemon hits a mug, knocks utensils across a kitchen island, and spills small ingredients.", "Image input: kitchen island, cabinets, mugs, lemons, utensils, arrows showing the lemon rolling into the mug.", ["kitchen", "domestic scene", "collision"], camera=[5.8, 3.4, 6.2])
    add_room(sc, width=9, depth=6)
    sc["bodies"] += [
        box("kitchen_island", [0, 0.45, 0], [3.8, 0.55, 1.4], C["wood"], fixed=True),
        box("cabinet_bank", [0, 0.75, 2.65], [6.2, 1.2, 0.45], [0.32, 0.36, 0.40], fixed=True),
        box("fridge", [-3.6, 1.1, 2.45], [0.82, 2.2, 0.65], C["white"], fixed=True),
        sphere("rolling_lemon", [-2.2, 0.88, -0.28], 0.16, C["amber"], linvel=[3.0, 0, 0.35], restitution=0.35),
        cyl("coffee_mug", [-0.8, 0.88, 0.08], 0.18, 0.32, C["teal"], axis="Y", density=650),
        box("cutting_board", [0.45, 0.78, -0.25], [0.75, 0.08, 0.55], [0.72, 0.50, 0.26], fixed=True),
    ]
    for i in range(9):
        sc["bodies"].append(cyl(f"utensil_{i}", [-0.25 + 0.15 * i, 0.94, -0.48 + 0.06 * (i % 3)], 0.025, 0.55, C["steel"], axis="X", density=350, restitution=0.25))
    sc["track"] = ["rolling_lemon", "coffee_mug", "utensil_8"]
    scenes.append(sc)

    sc = scene(2, "warehouse_forklift_pallet_storm", "Fancy scene: warehouse forklift pallet storm", "Generate a warehouse aisle with racks, pallets, a forklift-shaped pusher, and cartons sliding after impact.", "Image input: warehouse aisle perspective, pallet stack, forklift entering from left, boxes spilling.", ["warehouse", "forklift", "pallet dynamics"], camera=[7.0, 4.0, 7.8])
    add_room(sc, width=12, depth=7, wall_color=[0.62, 0.66, 0.70])
    add_shelf(sc, "rack_left", -3.6, 1.5)
    add_shelf(sc, "rack_right", 3.6, 1.5)
    sc["bodies"] += [
        box("forklift_body", [-4.2, 0.42, -1.2], [1.0, 0.42, 0.68], C["amber"], linvel=[1.7, 0, 0.25], density=900),
        box("fork_left", [-3.55, 0.18, -1.42], [1.0, 0.08, 0.08], C["ink"], linvel=[1.7, 0, 0.25], density=900),
        box("fork_right", [-3.55, 0.18, -0.98], [1.0, 0.08, 0.08], C["ink"], linvel=[1.7, 0, 0.25], density=900),
        box("pallet", [-1.55, 0.17, -1.1], [1.25, 0.16, 0.9], C["wood"], density=500),
    ]
    for i in range(12):
        sc["bodies"].append(box(f"carton_{i}", [-1.8 + 0.36 * (i % 4), 0.40 + 0.28 * (i // 4), -1.36 + 0.36 * ((i + 1) % 3)], [0.30, 0.24, 0.30], [0.70, 0.46, 0.18], density=420, friction=0.6))
    sc["track"] = ["forklift_body", "pallet", "carton_11"]
    scenes.append(sc)

    sc = scene(3, "container_port_crane_swing", "Fancy scene: container port crane swing", "Build a container dock scene with stacked containers, a crane boom, a swinging cargo payload, and rolling barrels near the quay.", "Image input: port dock, container stacks, crane arm, suspended cargo, barrels rolling.", ["dock", "container port", "crane payload"], camera=[7.4, 4.3, 8.2])
    sc["ground"] = box("dock_slab", [0, -0.14, 0], [16, 0.25, 9], [0.20, 0.22, 0.24], fixed=True, friction=0.82)
    sc["bodies"].append(box("water_plane", [0, -0.10, 3.8], [16, 0.08, 2.2], [0.05, 0.22, 0.42], fixed=True, collision=False, alpha=0.45))
    add_container_stack(sc, "port", -4.2, -1.2)
    sc["bodies"] += [
        box("crane_tower", [2.6, 1.6, -1.9], [0.35, 3.2, 0.35], C["amber"], fixed=True, collision=False),
        box("crane_boom", [1.0, 3.0, -1.9], [3.6, 0.18, 0.22], C["amber"], fixed=True, collision=False),
        sphere("crane_hook", [-0.75, 2.78, -1.9], 0.07, C["ink"], fixed=True, collision=False),
        box("swinging_cargo", [-0.25, 1.35, -1.9], [0.95, 0.55, 0.55], C["red"], linvel=[-0.7, 0, 0.25], density=1200),
    ]
    sc["springs"].append({"body_a": "swinging_cargo", "body_b": "crane_hook", "rest_length": 1.35, "k": 180, "c": 1.8, "radius": 0.014, "color": C["ink"]})
    add_barrels(sc, "dock", 3.4, 0.4, count=8)
    sc["track"] = ["swinging_cargo", "dock_barrel_0", "port_container_7"]
    scenes.append(sc)

    sc = scene(4, "construction_site_rebar_drop", "Fancy scene: construction site rebar drop", "Create a construction site with scaffolding, concrete blocks, rebar cylinders, and a falling beam striking a stack.", "Image input: construction site with scaffold, blocks, falling beam, safety-color objects.", ["construction", "beam impact", "site scene"])
    add_scene_label_props(sc, "site")
    for i in range(5):
        sc["bodies"].append(box(f"scaffold_post_{i}", [-3.2 + i * 0.55, 1.05, 1.0], [0.08, 2.1, 0.08], C["steel"], fixed=True))
        sc["bodies"].append(box(f"scaffold_plank_{i}", [-3.2 + i * 0.55, 1.55, 1.0], [0.45, 0.08, 0.55], C["wood"], fixed=True))
    for i in range(9):
        sc["bodies"].append(box(f"concrete_block_{i}", [0.6 + 0.42 * (i % 3), 0.18 + 0.30 * (i // 3), 0.2], [0.36, 0.26, 0.36], C["wall"], density=1400))
    sc["bodies"].append(box("falling_steel_beam", [-0.8, 2.25, 0.2], [2.4, 0.16, 0.20], C["red"], linvel=[1.2, -1.5, 0], density=1800, rot={"axis": [0, 0, 1], "angle": -0.45}))
    sc["track"] = ["falling_steel_beam", "concrete_block_8"]
    scenes.append(sc)

    sc = scene(5, "airport_baggage_sorter", "Fancy scene: airport baggage sorter", "Generate an airport baggage sorting area with belts, suitcases, a diverter paddle, and rolling luggage collisions.", "Image input: baggage belt, colored suitcases, diverter arm, terminal walls.", ["airport", "baggage", "conveyor"])
    add_room(sc, width=10, depth=6.5)
    sc["bodies"] += [
        box("main_belt", [-0.8, 0.12, 0], [5.2, 0.10, 1.1], C["ink"], fixed=True, friction=0.95),
        box("side_belt", [1.3, 0.13, 1.25], [2.8, 0.10, 0.9], C["ink"], fixed=True, friction=0.95, rot={"axis": [0, 1, 0], "angle": 0.35}),
        box("diverter_paddle", [0.7, 0.45, 0.15], [0.12, 0.58, 1.1], C["orange"], density=1000),
    ]
    sc["motors"].append({"body": "diverter_paddle", "pivot": [0.7, 0.45, 0.15], "speed": 1.4})
    for i in range(10):
        sc["bodies"].append(box(f"suitcase_{i}", [-3.1 + 0.45 * i, 0.33, -0.22 + 0.08 * (i % 4)], [0.34, 0.26, 0.22], [C["blue"], C["red"], C["teal"], C["purple"]][i % 4], linvel=[1.15, 0, 0.03 * (i % 2)], density=550))
    sc["track"] = ["suitcase_0", "suitcase_9", "diverter_paddle"]
    scenes.append(sc)

    sc = scene(6, "restaurant_service_robot", "Fancy scene: restaurant service robot tray spill", "Build a restaurant floor with tables, a service robot cart, and dishes sliding off a tray after a bump.", "Image input: restaurant tables, small service robot, tray with plates and cups, collision arrow.", ["restaurant", "service robot", "tray dynamics"])
    add_room(sc, width=9.5, depth=6.2, wall_color=[0.65, 0.58, 0.50])
    for i, (x, z) in enumerate([(-2.2, 1.2), (1.8, 1.1), (-1.4, -1.4), (2.4, -1.4)]):
        sc["bodies"].append(cyl(f"table_{i}", [x, 0.55, z], 0.55, 0.12, C["wood"], axis="Y", fixed=True))
        sc["bodies"].append(cyl(f"table_post_{i}", [x, 0.28, z], 0.08, 0.56, C["ink"], axis="Y", fixed=True))
    sc["bodies"].append(box("service_cart", [-3.0, 0.42, -0.1], [0.85, 0.45, 0.62], C["teal"], linvel=[1.6, 0, 0], density=700))
    sc["bodies"].append(box("tray", [-2.72, 0.78, -0.1], [0.85, 0.08, 0.62], C["steel"], linvel=[1.6, 0, 0], density=500))
    for i in range(8):
        sc["bodies"].append(cyl(f"dish_{i}", [-2.95 + 0.18 * (i % 4), 0.88 + 0.03 * (i // 4), -0.28 + 0.30 * (i // 4)], 0.10, 0.035, C["white"], axis="Y", linvel=[1.6, 0, 0], restitution=0.28, density=650))
    sc["bodies"].append(box("chair_obstacle", [-1.1, 0.36, -0.1], [0.42, 0.72, 0.42], C["red"], fixed=True))
    sc["track"] = ["service_cart", "dish_7", "chair_obstacle"]
    scenes.append(sc)

    sc = scene(7, "ship_deck_cargo_shift", "Fancy scene: ship deck cargo shift", "Create a ship deck scene with tilted deck, cargo crates, barrels, and a sliding container under wave-like initial velocities.", "Image input: ship deck tilted, containers, barrels, tie-down posts, ocean color.", ["ship deck", "cargo shift", "tilted floor"], camera=[6.0, 4.2, 7.0])
    sc["ground"] = ramp("tilted_ship_deck", [0, -0.12, 0], [13.0, 0.25, 8.5], -0.08, [0.18, 0.23, 0.28])
    sc["bodies"].append(box("side_rail_a", [0, 0.35, -4.1], [12.5, 0.75, 0.16], C["steel"], fixed=True))
    sc["bodies"].append(box("side_rail_b", [0, 0.35, 4.1], [12.5, 0.75, 0.16], C["steel"], fixed=True))
    add_container_stack(sc, "deck", -3.6, -1.0)
    add_barrels(sc, "ship", 2.0, 0.4, count=10)
    sc["bodies"].append(box("loose_container", [-0.2, 0.35, 1.9], [1.25, 0.62, 0.62], C["orange"], linvel=[0.55, 0, -1.1], density=1000))
    sc["track"] = ["loose_container", "ship_barrel_5"]
    scenes.append(sc)

    sc = scene(8, "hospital_supply_room", "Fancy scene: hospital supply room cart impact", "Build a hospital supply room with shelves, rolling cart, medical bins, and scattered cylinders.", "Image input: clean hospital storage room, cart, shelves, blue bins, rolling medical cylinders.", ["hospital", "supply cart", "indoor scene"])
    add_room(sc, width=8.8, depth=6.0, wall_color=[0.80, 0.84, 0.86])
    add_shelf(sc, "medical_shelf", -3.0, 1.5, C["white"])
    sc["bodies"].append(box("rolling_supply_cart", [-2.4, 0.45, -1.2], [0.85, 0.55, 0.65], C["white"], linvel=[1.5, 0, 0.35], density=650))
    for i in range(10):
        sc["bodies"].append(box(f"blue_bin_{i}", [-0.95 + 0.36 * (i % 5), 0.35 + 0.26 * (i // 5), -0.65 + 0.26 * (i % 2)], [0.28, 0.20, 0.28], C["blue"], density=420))
    for i in range(5):
        sc["bodies"].append(cyl(f"medical_cylinder_{i}", [1.6 + 0.24 * i, 0.38, -0.9 + 0.18 * i], 0.08, 0.55, C["green"], axis="Y", restitution=0.25, density=900))
    sc["track"] = ["rolling_supply_cart", "blue_bin_9", "medical_cylinder_4"]
    scenes.append(sc)

    sc = scene(9, "supermarket_checkout_spill", "Fancy scene: supermarket checkout spill", "Create a supermarket checkout with conveyor belt, groceries, and a rolling can cascade.", "Image input: checkout counter, groceries, cans rolling, scanner block.", ["supermarket", "checkout", "groceries"])
    add_room(sc, width=10, depth=6.0)
    sc["bodies"] += [
        box("checkout_counter", [0, 0.42, 0], [4.6, 0.45, 1.1], [0.25, 0.28, 0.31], fixed=True),
        box("belt_surface", [-0.7, 0.68, 0], [2.7, 0.06, 0.9], C["ink"], fixed=True, friction=0.9),
        box("scanner", [1.35, 0.84, 0.35], [0.32, 0.24, 0.32], C["red"], fixed=True),
        sphere("orange_fruit", [-2.0, 0.92, -0.2], 0.14, C["orange"], linvel=[1.8, 0, 0.1], restitution=0.35),
    ]
    for i in range(9):
        sc["bodies"].append(cyl(f"rolling_can_{i}", [-1.2 + 0.23 * i, 0.88 + 0.02 * (i % 2), 0.18], 0.07, 0.18, [0.1, 0.35, 0.8], axis="Z", linvel=[1.1, 0, 0.15], restitution=0.45, density=900))
    sc["track"] = ["orange_fruit", "rolling_can_8"]
    scenes.append(sc)

    sc = scene(10, "subway_platform_luggage", "Fancy scene: subway platform luggage bump", "Build a subway platform with benches, columns, luggage, and a rolling suitcase bumping through cones.", "Image input: subway platform, columns, bench, luggage rolling, yellow safety line.", ["subway", "platform", "luggage"])
    sc["ground"] = box("platform_floor", [0, -0.14, 0], [14, 0.25, 7.0], [0.16, 0.17, 0.18], fixed=True, friction=0.75)
    sc["bodies"].append(box("yellow_safety_line", [0, 0.02, -2.2], [12.5, 0.04, 0.08], C["amber"], fixed=True, collision=False))
    for i, x in enumerate([-4.0, -1.4, 1.4, 4.0]):
        sc["bodies"].append(cyl(f"platform_column_{i}", [x, 1.2, 1.6], 0.18, 2.4, C["steel"], axis="Y", fixed=True))
    sc["bodies"].append(box("bench", [-1.0, 0.42, 1.2], [2.0, 0.20, 0.45], C["wood"], fixed=True))
    sc["bodies"].append(box("rolling_suitcase", [-4.6, 0.42, -0.5], [0.34, 0.64, 0.28], C["purple"], linvel=[2.2, 0, 0.25], density=700))
    for i in range(7):
        sc["bodies"].append(cyl(f"traffic_cone_{i}", [-2.5 + 0.6 * i, 0.23, -0.25 + 0.18 * (i % 2)], 0.12, 0.34, C["orange"], axis="Y", density=500))
    sc["track"] = ["rolling_suitcase", "traffic_cone_6"]
    scenes.append(sc)

    sc = scene(11, "lab_bench_instrument_spill", "Fancy scene: robotics lab bench instrument spill", "Generate a robotics lab bench with instruments, cables represented by springs, and a test mass sliding into sensors.", "Image input: lab bench, instruments, spring-like cables, test mass, sensors.", ["lab", "robotics", "instrumentation"])
    add_room(sc, width=9, depth=6.0, wall_color=[0.76, 0.78, 0.80])
    sc["bodies"] += [
        box("lab_bench", [0, 0.55, 0], [4.8, 0.45, 1.4], C["steel"], fixed=True),
        box("oscilloscope", [1.2, 0.95, 0.35], [0.55, 0.35, 0.42], C["ink"], fixed=True),
        box("robot_controller", [-0.7, 0.92, 0.35], [0.72, 0.30, 0.42], C["blue"], fixed=True),
        sphere("test_mass", [-2.1, 0.92, -0.3], 0.16, C["red"], linvel=[2.4, 0, 0.25], density=1600),
    ]
    for i in range(5):
        anchor = f"cable_anchor_{i}"
        sensor = f"sensor_box_{i}"
        sc["bodies"].append(sphere(anchor, [-0.8 + 0.35 * i, 1.08, 0.35], 0.035, C["white"], fixed=True, collision=False))
        sc["bodies"].append(box(sensor, [-0.5 + 0.32 * i, 0.88, -0.34], [0.18, 0.16, 0.16], C["green"], density=350))
        sc["springs"].append({"body_a": sensor, "body_b": anchor, "rest_length": 0.55, "k": 35, "c": 0.4, "radius": 0.01, "color": C["teal"]})
    sc["track"] = ["test_mass", "sensor_box_4"]
    scenes.append(sc)

    sc = scene(12, "greenhouse_pot_cascade", "Fancy scene: greenhouse pot cascade", "Create a greenhouse aisle with plant pots on benches and a rolling watering can knocking pots.", "Image input: greenhouse benches, potted plants, watering can rolling, glass walls.", ["greenhouse", "plants", "cascade"], camera=[6.4, 3.8, 7.4])
    add_room(sc, width=9.5, depth=6.5, wall_color=C["glass"])
    for side, z in [("left", -1.2), ("right", 1.2)]:
        sc["bodies"].append(box(f"{side}_bench", [0, 0.45, z], [5.8, 0.25, 0.65], C["wood"], fixed=True))
        for i in range(9):
            x = -2.4 + 0.6 * i
            sc["bodies"].append(cyl(f"{side}_pot_{i}", [x, 0.72, z], 0.14, 0.22, [0.48, 0.22, 0.12], axis="Y", density=500, restitution=0.2))
            sc["bodies"].append(sphere(f"{side}_plant_{i}", [x, 0.92, z], 0.12, C["green"], collision=False, fixed=False, density=60))
    sc["bodies"].append(cyl("rolling_watering_can", [-3.7, 0.42, -1.15], 0.20, 0.36, C["blue"], axis="Z", linvel=[2.7, 0, 0.15], density=800))
    sc["track"] = ["rolling_watering_can", "left_pot_8", "right_pot_4"]
    scenes.append(sc)

    sc = scene(13, "city_intersection_delivery", "Fancy scene: city intersection delivery bots", "Build a miniature city intersection with delivery bots, crates, lane markings, and collisions near a crosswalk.", "Image input: top-view city intersection, delivery robots, crosswalk, crates.", ["city", "delivery robots", "intersection"], camera=[7.2, 5.0, 7.8])
    sc["ground"] = box("street", [0, -0.14, 0], [14, 0.25, 10], [0.10, 0.11, 0.12], fixed=True, friction=0.72)
    for i, x in enumerate([-1.5, 0, 1.5]):
        sc["bodies"].append(box(f"crosswalk_x_{i}", [x, 0.02, 0], [0.12, 0.035, 3.0], C["white"], fixed=True, collision=False))
        sc["bodies"].append(box(f"crosswalk_z_{i}", [0, 0.02, x], [3.0, 0.035, 0.12], C["white"], fixed=True, collision=False))
    for i, (x, z, vx, vz) in enumerate([(-4, -1, 2.1, 0.2), (3.5, 1.2, -1.7, -0.2), (-1.2, 3.4, 0.1, -1.9)]):
        sc["bodies"].append(box(f"delivery_bot_{i}", [x, 0.28, z], [0.62, 0.38, 0.48], [C["blue"], C["teal"], C["orange"]][i], linvel=[vx, 0, vz], density=700))
    for i in range(8):
        sc["bodies"].append(box(f"street_crate_{i}", [-1.4 + 0.4 * i, 0.20, -1.6 + 0.18 * (i % 3)], [0.25, 0.22, 0.25], C["wood"], density=430))
    sc["track"] = ["delivery_bot_0", "delivery_bot_1", "street_crate_7"]
    scenes.append(sc)

    sc = scene(14, "garage_tool_wall", "Fancy scene: garage tool wall accident", "Create a garage scene with a rolling tire, tool chest, hanging tools, and boxes knocked from a workbench.", "Image input: garage wall, tool chest, tire rolling, workbench clutter.", ["garage", "tools", "rolling tire"])
    add_room(sc, width=9.5, depth=6.0, wall_color=[0.55, 0.58, 0.60])
    sc["bodies"] += [
        box("workbench", [0, 0.55, 0.9], [4.5, 0.42, 0.9], C["wood"], fixed=True),
        box("tool_chest", [-3.0, 0.55, 0.9], [0.8, 1.1, 0.55], C["red"], fixed=True),
        cyl("rolling_tire", [-3.8, 0.42, -0.8], 0.38, 0.22, C["ink"], axis="Z", linvel=[2.9, 0, 0.4], angvel=[0, 0, -8], density=900, restitution=0.35),
    ]
    for i in range(12):
        sc["bodies"].append(box(f"tool_{i}", [-1.6 + 0.28 * i, 0.92, 0.65 + 0.08 * (i % 2)], [0.20, 0.05, 0.08], C["steel"], density=500, restitution=0.22))
    for i in range(6):
        sc["bodies"].append(box(f"storage_box_{i}", [0.7 + 0.35 * (i % 3), 0.85 + 0.25 * (i // 3), 0.9], [0.30, 0.22, 0.28], C["amber"], density=450))
    sc["track"] = ["rolling_tire", "storage_box_5", "tool_11"]
    scenes.append(sc)

    sc = scene(15, "museum_exhibit_kinetic", "Fancy scene: museum kinetic exhibit", "Generate a museum gallery with pedestals, sculptures, a kinetic pendulum, and rolling visitors' guide blocks.", "Image input: museum pedestals, kinetic sculpture, clean gallery walls.", ["museum", "kinetic exhibit", "gallery"])
    add_room(sc, width=10, depth=6.5, wall_color=[0.82, 0.80, 0.76])
    for i, x in enumerate([-3.0, -1.3, 1.3, 3.0]):
        sc["bodies"].append(box(f"pedestal_{i}", [x, 0.35, 1.0], [0.65, 0.70, 0.65], C["white"], fixed=True))
        sc["bodies"].append(sphere(f"sculpture_{i}", [x, 0.86, 1.0], 0.25, [C["blue"], C["orange"], C["teal"], C["purple"]][i], density=600))
    sc["bodies"].append(box("ceiling_rail", [0, 2.7, -1.0], [3.0, 0.12, 0.12], C["ink"], fixed=True, collision=False))
    sc["bodies"].append(box("kinetic_rod", [0.6, 1.75, -1.0], [0.08, 1.65, 0.08], C["red"], density=600, rot={"axis": [0, 0, 1], "angle": -0.35}))
    sc["revolutes"].append({"body": "kinetic_rod", "pivot": [0, 2.55, -1.0]})
    sc["track"] = ["kinetic_rod", "sculpture_2"]
    scenes.append(sc)

    sc = scene(16, "data_center_cable_tray", "Fancy scene: data center cable tray", "Build a data-center aisle with server racks, rolling maintenance cart, and cable bundles modeled as spring-linked sensor boxes.", "Image input: server racks, cable tray, maintenance cart, blue LEDs.", ["data center", "cables", "maintenance cart"])
    add_room(sc, width=10, depth=6, wall_color=[0.58, 0.62, 0.66])
    for i, x in enumerate([-3.2, -1.8, 1.8, 3.2]):
        sc["bodies"].append(box(f"server_rack_{i}", [x, 1.0, 1.3], [0.72, 2.0, 0.65], C["ink"], fixed=True))
        for j in range(5):
            sc["bodies"].append(box(f"led_{i}_{j}", [x, 0.35 + 0.28 * j, 0.94], [0.42, 0.035, 0.035], C["blue"], fixed=True, collision=False))
    sc["bodies"].append(box("maintenance_cart", [-3.6, 0.45, -0.9], [0.9, 0.45, 0.6], C["teal"], linvel=[1.4, 0, 0.2], density=700))
    for i in range(6):
        a = f"cable_node_{i}"
        sc["bodies"].append(sphere(a, [-1.2 + 0.32 * i, 1.75, -0.8 + 0.08 * (i % 2)], 0.07, C["amber"], density=250, collision=False))
        if i > 0:
            sc["springs"].append({"body_a": a, "body_b": f"cable_node_{i-1}", "rest_length": 0.32, "k": 45, "c": 0.5, "radius": 0.010, "color": C["amber"]})
    sc["track"] = ["maintenance_cart", "cable_node_5"]
    scenes.append(sc)

    sc = scene(17, "farm_barn_hay_bales", "Fancy scene: barn hay-bale push", "Create a barn interior with hay bales, tractor-like pusher, barrels, and rolling feed sacks.", "Image input: barn, hay bales, small tractor, feed sacks rolling.", ["farm", "barn", "hay bales"])
    add_room(sc, width=10, depth=6.5, wall_color=[0.45, 0.29, 0.15])
    for i in range(12):
        sc["bodies"].append(box(f"hay_bale_{i}", [-0.6 + 0.45 * (i % 4), 0.25 + 0.34 * (i // 4), 0.5 + 0.10 * (i % 2)], [0.38, 0.28, 0.50], C["amber"], density=350, friction=0.8))
    sc["bodies"].append(box("tractor_pusher", [-3.4, 0.42, 0.3], [0.95, 0.46, 0.72], C["green"], linvel=[1.8, 0, 0], density=850))
    add_barrels(sc, "barn", 2.0, -1.0, count=6)
    sc["track"] = ["tractor_pusher", "hay_bale_11", "barn_barrel_5"]
    scenes.append(sc)

    sc = scene(18, "rail_yard_coupling", "Fancy scene: rail yard coupling", "Build a rail yard with two rail cars, buffers, crates, and a soft coupling impact.", "Image input: rail tracks, two freight carts, coupling buffers, crates.", ["rail yard", "coupling", "impact"], camera=[7.2, 4.0, 7.5])
    sc["bodies"].append(box("rail_left", [0, 0.02, -0.38], [8.5, 0.08, 0.08], C["steel"], fixed=True))
    sc["bodies"].append(box("rail_right", [0, 0.02, 0.38], [8.5, 0.08, 0.08], C["steel"], fixed=True))
    for i, x in enumerate([-2.2, 1.2]):
        name = f"rail_car_{i}"
        sc["bodies"].append(box(name, [x, 0.42, 0], [1.3, 0.50, 0.95], [C["blue"], C["orange"]][i], linvel=[1.4 if i == 0 else 0, 0, 0], density=900))
        for j, z in enumerate([-0.48, 0.48]):
            sc["bodies"].append(cyl(f"{name}_wheel_{j}", [x - 0.45, 0.16, z], 0.13, 0.12, C["ink"], axis="Z", linvel=[1.4 if i == 0 else 0, 0, 0], density=1000))
            sc["bodies"].append(cyl(f"{name}_wheel_b_{j}", [x + 0.45, 0.16, z], 0.13, 0.12, C["ink"], axis="Z", linvel=[1.4 if i == 0 else 0, 0, 0], density=1000))
    sc["springs"].append({"body_a": "rail_car_0", "body_b": "rail_car_1", "point_a": [0.70, 0, 0], "point_b": [-0.70, 0, 0], "rest_length": 2.0, "k": 85, "c": 3.0, "color": C["red"]})
    sc["track"] = ["rail_car_0", "rail_car_1"]
    scenes.append(sc)

    sc = scene(19, "aquarium_service_scene", "Fancy scene: aquarium service robot", "Create an aquarium maintenance scene with transparent tank walls, floating props, and a small service bot nudging pebbles.", "Image input: aquarium tank, pebbles, service bot, transparent walls.", ["aquarium", "service robot", "transparent tank"])
    sc["gravity"] = [0, -4.0, 0]
    sc["bodies"].append(box("tank_floor", [0, 0.05, 0], [5.5, 0.10, 3.2], [0.08, 0.20, 0.28], fixed=True))
    for i, (x, z, sx, sz) in enumerate([(0, -1.65, 5.5, 0.08), (0, 1.65, 5.5, 0.08), (-2.75, 0, 0.08, 3.2), (2.75, 0, 0.08, 3.2)]):
        sc["bodies"].append(box(f"glass_wall_{i}", [x, 0.85, z], [sx, 1.7, sz], C["glass"], fixed=True, alpha=0.35))
    sc["bodies"].append(box("service_sub", [-1.9, 0.45, 0], [0.65, 0.28, 0.35], C["yellow"] if "yellow" in C else C["amber"], linvel=[1.0, 0, 0.2], density=500))
    for i in range(24):
        sc["bodies"].append(sphere(f"pebble_{i:02d}", [-1.4 + 0.20 * (i % 8), 0.16, -0.9 + 0.24 * (i // 8)], 0.055, [0.42, 0.38, 0.30], density=1000, restitution=0.25))
    sc["track"] = ["service_sub", "pebble_23"]
    scenes.append(sc)

    sc = scene(20, "power_substation_inspection", "Fancy scene: power substation inspection", "Build a substation scene with transformer blocks, insulator cylinders, and a wheeled inspection robot bumping a loose tool case.", "Image input: substation equipment, insulators, inspection robot, tool case.", ["substation", "inspection robot", "industrial scene"])
    add_scene_label_props(sc, "substation")
    for i, x in enumerate([-2.5, -0.8, 0.9, 2.6]):
        sc["bodies"].append(box(f"transformer_{i}", [x, 0.62, 0.9], [0.82, 1.24, 0.72], [0.18, 0.24, 0.32], fixed=True))
        sc["bodies"].append(cyl(f"insulator_{i}", [x, 1.45, 0.9], 0.10, 0.58, C["glass"], axis="Y", fixed=True, collision=False))
    sc["bodies"].append(box("inspection_robot", [-3.6, 0.32, -0.9], [0.72, 0.30, 0.52], C["blue"], linvel=[1.5, 0, 0.2], density=700))
    sc["bodies"].append(box("tool_case", [-1.3, 0.22, -0.75], [0.55, 0.26, 0.36], C["red"], density=650))
    sc["track"] = ["inspection_robot", "tool_case"]
    scenes.append(sc)

    sc = scene(21, "movie_set_stunt_props", "Fancy scene: movie set stunt props", "Create a film set with breakaway prop boxes, a rolling camera dolly, and a swinging stunt weight.", "Image input: film set, camera dolly, props, suspended stunt weight.", ["movie set", "stunt", "props"])
    add_room(sc, width=10, depth=6.2, wall_color=[0.18, 0.18, 0.20])
    sc["bodies"] += [
        box("camera_dolly", [-3.5, 0.30, -1.1], [0.85, 0.25, 0.60], C["ink"], linvel=[1.6, 0, 0.3], density=800),
        box("camera_body", [-3.5, 0.62, -1.1], [0.35, 0.28, 0.25], C["steel"], linvel=[1.6, 0, 0.3], density=500),
        sphere("stunt_anchor", [1.5, 2.4, 0.6], 0.06, C["white"], fixed=True, collision=False),
        box("stunt_weight", [1.0, 1.25, 0.6], [0.35, 0.35, 0.35], C["red"], linvel=[-0.8, 0, 0], density=1200),
    ]
    sc["springs"].append({"body_a": "stunt_weight", "body_b": "stunt_anchor", "rest_length": 1.15, "k": 160, "c": 1.2, "radius": 0.012, "color": C["white"]})
    for i in range(10):
        sc["bodies"].append(box(f"prop_box_{i}", [-0.8 + 0.35 * (i % 5), 0.20 + 0.26 * (i // 5), -0.8 + 0.16 * (i % 2)], [0.28, 0.22, 0.28], C["wood"], density=300))
    sc["track"] = ["camera_dolly", "stunt_weight", "prop_box_9"]
    scenes.append(sc)

    sc = scene(22, "fire_station_gear_rack", "Fancy scene: fire station gear rack", "Build a fire station gear bay with hoses, helmets, rolling cylinder tanks, and a cart impact.", "Image input: fire station bay, red equipment, hose cylinders, cart.", ["fire station", "gear rack", "rolling cylinders"])
    add_room(sc, width=10, depth=6, wall_color=[0.70, 0.66, 0.62])
    sc["bodies"].append(box("red_gear_rack", [0, 1.05, 1.6], [5.2, 2.1, 0.35], C["red"], fixed=True, collision=False))
    for i in range(8):
        sc["bodies"].append(cyl(f"hose_roll_{i}", [-2.2 + 0.62 * i, 0.75, 1.3], 0.20, 0.16, C["ink"], axis="Z", density=650, restitution=0.32))
    sc["bodies"].append(box("equipment_cart", [-3.4, 0.40, -1.0], [0.85, 0.42, 0.62], C["red"], linvel=[1.7, 0, 0.15], density=700))
    sc["bodies"].append(cyl("air_tank", [-1.35, 0.30, -0.9], 0.15, 0.62, C["steel"], axis="Z", density=900, restitution=0.35))
    sc["track"] = ["equipment_cart", "air_tank", "hose_roll_7"]
    scenes.append(sc)

    sc = scene(23, "library_book_cart", "Fancy scene: library book cart cascade", "Create a library aisle with shelves, a rolling book cart, and falling books as thin boxes.", "Image input: library shelves, rolling cart, books falling from stack.", ["library", "book cart", "falling books"])
    add_room(sc, width=9.5, depth=6.5, wall_color=[0.60, 0.55, 0.50])
    add_shelf(sc, "book_shelf_left", -3.2, 1.2, C["wood"])
    add_shelf(sc, "book_shelf_right", 3.2, 1.2, C["wood"])
    sc["bodies"].append(box("book_cart", [-3.8, 0.42, -1.0], [0.80, 0.46, 0.65], C["teal"], linvel=[1.5, 0, 0.15], density=650))
    for i in range(16):
        sc["bodies"].append(box(f"falling_book_{i}", [-1.4 + 0.18 * (i % 8), 0.55 + 0.07 * i, -0.9 + 0.05 * (i % 3)], [0.12, 0.26, 0.035], [0.1 + 0.04 * i, 0.20, 0.65], density=300, restitution=0.24))
    sc["track"] = ["book_cart", "falling_book_15"]
    scenes.append(sc)

    sc = scene(24, "bakery_mixer_counter", "Fancy scene: bakery mixer counter", "Build a bakery counter with bowls, rolling dough balls, trays, and a rotating mixer paddle.", "Image input: bakery table, bowls, dough balls, mixer paddle.", ["bakery", "mixer", "countertop"])
    add_room(sc, width=9, depth=6.0, wall_color=[0.72, 0.66, 0.56])
    sc["bodies"] += [
        box("bakery_counter", [0, 0.55, 0], [4.8, 0.50, 1.45], C["wood"], fixed=True),
        cyl("mixing_bowl", [-0.25, 0.88, 0.08], 0.36, 0.18, C["steel"], axis="Y", fixed=True),
        box("mixer_paddle", [-0.25, 1.02, 0.08], [0.70, 0.06, 0.10], C["red"], density=700),
    ]
    sc["motors"].append({"body": "mixer_paddle", "pivot": [-0.25, 1.02, 0.08], "speed": 2.0})
    for i in range(12):
        sc["bodies"].append(sphere(f"dough_ball_{i}", [-2.0 + 0.32 * i, 0.90 + 0.02 * (i % 3), -0.45 + 0.10 * (i % 4)], 0.11, [0.85, 0.70, 0.46], linvel=[0.65, 0, 0.05 * (i % 2)], density=500, restitution=0.18))
    sc["track"] = ["mixer_paddle", "dough_ball_11"]
    scenes.append(sc)

    sc = scene(25, "parking_garage_barrier", "Fancy scene: parking garage barrier bump", "Create a parking garage lane with barriers, traffic cones, a rolling tire, and a gate arm.", "Image input: parking garage, gate arm, tire rolling, cones.", ["parking garage", "barrier", "rolling tire"])
    add_room(sc, width=11, depth=7, wall_color=[0.48, 0.50, 0.52])
    sc["bodies"].append(box("gate_arm", [0.5, 0.86, 0], [2.4, 0.10, 0.10], C["red"], density=500, rot={"axis": [0, 0, 1], "angle": 0.15}))
    sc["revolutes"].append({"body": "gate_arm", "pivot": [-0.7, 0.86, 0]})
    sc["bodies"].append(cyl("loose_tire", [-4.0, 0.42, -0.7], 0.38, 0.22, C["ink"], axis="Z", linvel=[2.7, 0, 0.35], angvel=[0, 0, -8], density=900, restitution=0.35))
    for i in range(9):
        sc["bodies"].append(cyl(f"traffic_cone_{i}", [-1.5 + 0.45 * i, 0.23, -0.55 + 0.16 * (i % 2)], 0.11, 0.34, C["orange"], axis="Y", density=450))
    sc["track"] = ["loose_tire", "gate_arm", "traffic_cone_8"]
    scenes.append(sc)

    sc = scene(26, "school_science_fair", "Fancy scene: school science fair chain reaction", "Build a science-fair table with ramps, marbles, trophies, and a chain-reaction apparatus.", "Image input: school science fair display, ramp, marbles, poster boards.", ["school", "science fair", "chain reaction"])
    add_room(sc, width=9, depth=6, wall_color=[0.78, 0.80, 0.82])
    sc["bodies"].append(box("display_table", [0, 0.55, 0], [4.5, 0.45, 1.35], C["wood"], fixed=True))
    sc["bodies"].append(ramp("science_ramp", [-1.4, 1.05, -0.25], [2.2, 0.08, 0.35], -0.22, C["blue"]))
    for i in range(7):
        sc["bodies"].append(sphere(f"fair_marble_{i}", [-2.3 + 0.16 * i, 1.35 + 0.03 * i, -0.25], 0.08, [C["red"], C["teal"], C["amber"]][i % 3], linvel=[1.6, 0, 0], restitution=0.42))
    for i in range(5):
        sc["bodies"].append(box(f"poster_board_{i}", [0.6 + 0.55 * i, 1.1, 0.45], [0.08, 0.75, 0.45], C["white"], density=280, restitution=0.15))
    sc["track"] = ["fair_marble_6", "poster_board_4"]
    scenes.append(sc)

    sc = scene(27, "desert_base_rover", "Fancy scene: desert base rover cargo drop", "Create a desert research base with rover, solar panels, sample crates, and rocks.", "Image input: desert base, rover, solar panels, sample crates, rocky terrain.", ["desert base", "rover", "rocks"])
    sc["ground"] = box("sand_floor", [0, -0.14, 0], [15, 0.25, 10], [0.62, 0.47, 0.28], fixed=True, friction=0.85)
    for i, x in enumerate([-3.0, -1.6, 1.6, 3.0]):
        sc["bodies"].append(box(f"solar_panel_{i}", [x, 0.45, 2.0], [1.0, 0.08, 0.58], C["blue"], fixed=True, rot={"axis": [0, 0, 1], "angle": -0.25}))
    sc["bodies"].append(box("desert_rover", [-3.5, 0.45, -0.6], [1.0, 0.36, 0.72], C["white"], linvel=[1.5, 0, 0.2], density=750))
    for i in range(18):
        sc["bodies"].append(sphere(f"desert_rock_{i:02d}", [-1.8 + 0.35 * (i % 9), 0.12, -1.5 + 0.55 * (i // 9)], 0.09 + 0.02 * (i % 3), [0.42, 0.35, 0.26], fixed=True))
    for i in range(5):
        sc["bodies"].append(box(f"sample_crate_{i}", [-0.5 + 0.35 * i, 0.22, -0.4], [0.26, 0.24, 0.26], C["orange"], density=450))
    sc["track"] = ["desert_rover", "sample_crate_4"]
    scenes.append(sc)

    sc = scene(28, "winter_curling_hall", "Fancy scene: winter curling hall", "Build an icy curling hall with sliding stones, bumpers, and target rings made from colored cylinders.", "Image input: curling sheet, stones sliding, target rings, side bumpers.", ["sports venue", "curling", "low friction"])
    sc["ground"] = box("ice_sheet", [0, -0.14, 0], [13, 0.25, 5.5], [0.72, 0.86, 0.95], fixed=True, friction=0.05)
    for i, r in enumerate([0.55, 0.35, 0.18]):
        sc["bodies"].append(cyl(f"target_ring_{i}", [3.0, 0.03, 0], r, 0.02, [C["blue"], C["red"], C["white"]][i], axis="Y", fixed=True, collision=False))
    for i, (x, z, vx, vz) in enumerate([(-4.0, -0.8, 2.4, 0.28), (-4.3, 0.55, 2.1, -0.18), (-3.6, 0.0, 2.2, 0.05)]):
        sc["bodies"].append(cyl(f"curling_stone_{i}", [x, 0.16, z], 0.24, 0.16, [C["red"], C["blue"], C["green"]][i], axis="Y", linvel=[vx, 0, vz], restitution=0.38, friction=0.04, density=1300))
    sc["track"] = ["curling_stone_0", "curling_stone_2"]
    scenes.append(sc)

    sc = scene(29, "marine_research_lab", "Fancy scene: marine research lab rolling tanks", "Create a marine research lab with sample tanks, rolling cylinders, crates, and a cart.", "Image input: lab with water tanks, sample cylinders, cart, blue glass.", ["marine lab", "sample tanks", "cart impact"])
    add_room(sc, width=9.5, depth=6.2, wall_color=C["glass"])
    for i, x in enumerate([-2.8, -1.2, 1.2, 2.8]):
        sc["bodies"].append(box(f"sample_tank_{i}", [x, 0.72, 1.0], [0.9, 0.85, 0.55], C["glass"], fixed=True, alpha=0.45))
        sc["bodies"].append(sphere(f"float_{i}", [x, 1.12, 1.0], 0.10, C["orange"], density=120, collision=False))
    sc["bodies"].append(box("lab_cart", [-3.6, 0.42, -1.0], [0.85, 0.45, 0.62], C["teal"], linvel=[1.5, 0, 0.2], density=700))
    for i in range(8):
        sc["bodies"].append(cyl(f"sample_tube_{i}", [-1.2 + 0.24 * i, 0.35, -0.8 + 0.10 * (i % 3)], 0.055, 0.36, C["blue"], axis="Y", density=500, restitution=0.3))
    sc["track"] = ["lab_cart", "sample_tube_7"]
    scenes.append(sc)

    sc = scene(30, "space_station_cargo_bay", "Fancy scene: space station cargo bay", "Generate a low-gravity space-station cargo bay with floating crates, tether springs, and a maintenance drone.", "Image input: cargo bay, floating crates, tethers, drone, low gravity arrows.", ["space station", "low gravity", "tethered cargo"], camera=[5.0, 3.6, 6.2], gravity=[0, -0.4, 0])
    add_room(sc, width=9, depth=6, wall_color=[0.34, 0.38, 0.44])
    sc["bodies"].append(box("maintenance_drone", [-2.6, 1.25, -0.6], [0.55, 0.25, 0.55], C["white"], linvel=[0.55, 0, 0.20], collision=False, density=300))
    for i in range(8):
        name = f"floating_crate_{i}"
        anchor = f"bay_anchor_{i}"
        x = -1.2 + 0.55 * (i % 4)
        y = 0.85 + 0.35 * (i // 4)
        z = 0.4 + 0.36 * ((i * 2) % 3)
        sc["bodies"].append(box(name, [x, y, z], [0.34, 0.30, 0.34], [C["blue"], C["orange"], C["teal"], C["purple"]][i % 4], linvel=[0.2 - 0.04 * i, 0, -0.1 + 0.03 * i], density=350, collision=False))
        sc["bodies"].append(sphere(anchor, [x, 2.2, z], 0.035, C["white"], fixed=True, collision=False))
        sc["springs"].append({"body_a": name, "body_b": anchor, "rest_length": 1.1, "k": 18, "c": 0.3, "radius": 0.009, "color": C["white"]})
    sc["track"] = ["maintenance_drone", "floating_crate_7"]
    scenes.append(sc)

    return scenes


def write_demo(sc):
    path = DEMO_DIR / f"{sc['id']}.py"
    path.write_text(
        f'''from __future__ import annotations

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common import main


SCENE = {repr(sc)}


if __name__ == "__main__":
    raise SystemExit(main(SCENE))
'''
    )


def write_card(sc):
    (CARD_DIR / f"{sc['id']}.md").write_text(
        f"""# {sc['title']}

## Natural-language input
{sc['nl_prompt']}

## Image/sketch input
![input sketch](../input_sketches/{sc['id']}.svg)

{sc['image_prompt']}

## PyChrono output
- Source: `../demos/{sc['id']}.py`
- Headless gate: `conda run -n chrono python demos/{sc['id']}.py --no-vis --duration 0.20`
- Scene tags: {', '.join(sc['tags'])}
"""
    )


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def write_sketch(sc):
    tags = " / ".join(sc["tags"])
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="420" viewBox="0 0 720 420">',
        '<rect width="720" height="420" fill="#f8fafc"/>',
        '<rect x="26" y="24" width="668" height="372" rx="20" fill="#ffffff" stroke="#cbd5e1" stroke-width="3"/>',
        f'<text x="48" y="62" font-family="Arial" font-size="23" font-weight="700" fill="#111827">{esc(sc["title"])}</text>',
        f'<text x="48" y="91" font-family="Arial" font-size="14" fill="#52616f">{esc(tags)}</text>',
        '<rect x="70" y="130" width="580" height="215" rx="12" fill="#e5e7eb" stroke="#94a3b8" stroke-width="3"/>',
        '<line x1="95" y1="315" x2="625" y2="315" stroke="#334155" stroke-width="5"/>',
    ]
    palette = ["#1f5d7a", "#0f766e", "#b45309", "#7c3aed", "#dc2626", "#2f855a"]
    for i, tag in enumerate(sc["tags"][:5]):
        x = 122 + i * 105
        y = 230 - (i % 3) * 28
        lines.append(f'<rect x="{x-35}" y="{y-22}" width="70" height="44" rx="8" fill="{palette[i]}" opacity="0.90"/>')
        lines.append(f'<text x="{x}" y="{y+5}" text-anchor="middle" font-family="Arial" font-size="11" font-weight="700" fill="white">{esc(tag[:12])}</text>')
        lines.append(f'<path d="M{x+44} {y-6} C {x+72} {y-45}, {x+108} {y+22}, {x+145} {y-10}" fill="none" stroke="{palette[i]}" stroke-width="4" stroke-linecap="round"/>')
    prompt = esc(sc["image_prompt"][:130] + ("..." if len(sc["image_prompt"]) > 130 else ""))
    lines.append(f'<text x="48" y="376" font-family="Arial" font-size="14" fill="#111827">{prompt}</text>')
    lines.append("</svg>")
    (SKETCH_DIR / f"{sc['id']}.svg").write_text("\n".join(lines))


def write_readme(scenes):
    rows = "\n".join(f"| `{s['id']}` | {s['title']} | {', '.join(s['tags'])} |" for s in scenes)
    (ROOT / "README.md").write_text(
        f"""# NL/Image-to-PyChrono Fancy Scene Batch 01

This batch contains {len(scenes)} scene-first PyChrono demos for NL/image-to-simulation generation.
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
{rows}
"""
    )


def write_validator(scenes):
    ids = [s["id"] for s in scenes]
    (ROOT / "validate_batch.py").write_text(
        f'''from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEMOS = {ids!r}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.08)
    args = parser.parse_args()
    failures = []
    for demo in DEMOS:
        path = ROOT / "demos" / f"{{demo}}.py"
        proc = subprocess.run([sys.executable, str(path), "--no-vis", "--duration", str(args.duration)], cwd=ROOT, text=True, capture_output=True)
        if proc.returncode:
            failures.append((demo, proc.stdout[-1000:], proc.stderr[-1000:]))
            print(f"FAIL {{demo}}")
        else:
            print(f"PASS {{demo}} :: {{proc.stdout.strip().splitlines()[-1]}}")
    if failures:
        print("\\nFailures:")
        for demo, out, err in failures:
            print(f"--- {{demo}} ---")
            print(out)
            print(err)
        return 1
    print(f"Validated {{len(DEMOS)}} scene demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''
    )


def main():
    DEMO_DIR.mkdir(parents=True, exist_ok=True)
    CARD_DIR.mkdir(parents=True, exist_ok=True)
    SKETCH_DIR.mkdir(parents=True, exist_ok=True)
    scenes = build_scenes()
    for sc in scenes:
        write_demo(sc)
        write_card(sc)
        write_sketch(sc)
    (ROOT / "manifest.json").write_text(json.dumps(scenes, indent=2))
    write_readme(scenes)
    write_validator(scenes)
    print(f"Wrote {len(scenes)} scene demos to {ROOT}")


if __name__ == "__main__":
    main()
