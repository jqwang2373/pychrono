from __future__ import annotations

from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))
from common import main


SCENE = {'id': '28_winter_curling_hall', 'title': 'Fancy scene: winter curling hall', 'nl_prompt': 'Build an icy curling hall with sliding stones, bumpers, and target rings made from colored cylinders.', 'image_prompt': 'Image input: curling sheet, stones sliding, target rings, side bumpers.', 'tags': ['sports venue', 'curling', 'low friction'], 'camera': [6.4, 4.4, 7.2], 'duration': 1.4, 'step': 0.001, 'gravity': [0, -9.81, 0], 'friction': 0.62, 'restitution': 0.12, 'ground': {'name': 'ice_sheet', 'type': 'box', 'pos': [0, -0.14, 0], 'size': [13, 0.25, 5.5], 'color': [0.72, 0.86, 0.95], 'fixed': True, 'collision': True, 'density': 700, 'friction': 0.05}, 'bodies': [{'name': 'target_ring_0', 'type': 'cylinder', 'pos': [3.0, 0.03, 0], 'radius': 0.55, 'height': 0.02, 'axis': 'Y', 'color': [0.06, 0.32, 0.72], 'fixed': True, 'collision': False, 'density': 900}, {'name': 'target_ring_1', 'type': 'cylinder', 'pos': [3.0, 0.03, 0], 'radius': 0.35, 'height': 0.02, 'axis': 'Y', 'color': [0.78, 0.13, 0.13], 'fixed': True, 'collision': False, 'density': 900}, {'name': 'target_ring_2', 'type': 'cylinder', 'pos': [3.0, 0.03, 0], 'radius': 0.18, 'height': 0.02, 'axis': 'Y', 'color': [0.88, 0.9, 0.92], 'fixed': True, 'collision': False, 'density': 900}, {'name': 'curling_stone_0', 'type': 'cylinder', 'pos': [-4.0, 0.16, -0.8], 'radius': 0.24, 'height': 0.16, 'axis': 'Y', 'color': [0.78, 0.13, 0.13], 'fixed': False, 'collision': True, 'density': 1300, 'linvel': [2.4, 0, 0.28], 'restitution': 0.38, 'friction': 0.04}, {'name': 'curling_stone_1', 'type': 'cylinder', 'pos': [-4.3, 0.16, 0.55], 'radius': 0.24, 'height': 0.16, 'axis': 'Y', 'color': [0.06, 0.32, 0.72], 'fixed': False, 'collision': True, 'density': 1300, 'linvel': [2.1, 0, -0.18], 'restitution': 0.38, 'friction': 0.04}, {'name': 'curling_stone_2', 'type': 'cylinder', 'pos': [-3.6, 0.16, 0.0], 'radius': 0.24, 'height': 0.16, 'axis': 'Y', 'color': [0.12, 0.55, 0.28], 'fixed': False, 'collision': True, 'density': 1300, 'linvel': [2.2, 0, 0.05], 'restitution': 0.38, 'friction': 0.04}], 'springs': [], 'revolutes': [], 'motors': [], 'track': ['curling_stone_0', 'curling_stone_2']}


if __name__ == "__main__":
    raise SystemExit(main(SCENE))
