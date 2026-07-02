from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEMOS = ['01_kitchen_island_chain_reaction', '02_warehouse_forklift_pallet_storm', '03_container_port_crane_swing', '04_construction_site_rebar_drop', '05_airport_baggage_sorter', '06_restaurant_service_robot', '07_ship_deck_cargo_shift', '08_hospital_supply_room', '09_supermarket_checkout_spill', '10_subway_platform_luggage', '11_lab_bench_instrument_spill', '12_greenhouse_pot_cascade', '13_city_intersection_delivery', '14_garage_tool_wall', '15_museum_exhibit_kinetic', '16_data_center_cable_tray', '17_farm_barn_hay_bales', '18_rail_yard_coupling', '19_aquarium_service_scene', '20_power_substation_inspection', '21_movie_set_stunt_props', '22_fire_station_gear_rack', '23_library_book_cart', '24_bakery_mixer_counter', '25_parking_garage_barrier', '26_school_science_fair', '27_desert_base_rover', '28_winter_curling_hall', '29_marine_research_lab', '30_space_station_cargo_bay']


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--duration", type=float, default=0.08)
    args = parser.parse_args()
    failures = []
    for demo in DEMOS:
        path = ROOT / "demos" / f"{demo}.py"
        proc = subprocess.run([sys.executable, str(path), "--no-vis", "--duration", str(args.duration)], cwd=ROOT, text=True, capture_output=True)
        if proc.returncode:
            failures.append((demo, proc.stdout[-1000:], proc.stderr[-1000:]))
            print(f"FAIL {demo}")
        else:
            print(f"PASS {demo} :: {proc.stdout.strip().splitlines()[-1]}")
    if failures:
        print("\nFailures:")
        for demo, out, err in failures:
            print(f"--- {demo} ---")
            print(out)
            print(err)
        return 1
    print(f"Validated {len(DEMOS)} scene demos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
