from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO_ROOT / 'codex/cross_sim_ports/ports'))
from mujoco_menagerie_auto_demo import main


if __name__ == '__main__':
    raise SystemExit(main(REPO_ROOT / 'external/mujoco_menagerie/rainbow_robotics_rby1/rby1m_1.2_no_gripper.xml', 'rainbow_robotics_rby1/rby1m_1.2_no_gripper'))
