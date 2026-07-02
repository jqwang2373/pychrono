from __future__ import annotations

import csv
import os
from pathlib import Path


ROOT = Path(os.environ.get("EXUDYN_ROOT", "/tmp/EXUDYN"))
OUT_DIR = Path("codex/exudyn_ports/catalog")

PYTHON_DEV_ROOT = ROOT / "main/pythonDev"

SOURCE_DIRS = [
    ROOT / "main/pythonDev",
]

SKIP_NAME_HINTS = (
    "testSuite",
    "runTest",
    "unitTest",
    "interfaceTest",
    "performance",
    "perf",
    "pickle",
    "deleteItems",
    "matrixContainer",
    "mainSystem",
)

NOT_DIRECT_HINTS = (
    "NGsolve",
    "netgen",
    "openAI",
    "gym",
    "TCPIP",
    "mpi",
    "multiprocessing",
    "dispy",
    "interactive",
    "mouse",
    "openVR",
)

PARTIAL_HINTS = (
    "ANCF",
    "ALE",
    "FFRF",
    "CMS",
    "FEM",
    "beam",
    "Beam",
    "hydraulic",
    "Hydraulic",
    "sensor",
    "Sensor",
    "optimization",
    "genetic",
    "inverseKinematics",
    "IK",
    "lugre",
    "friction",
    "userFunction",
    "GenericODE",
    "ODE2",
    "LieGroup",
    "kinematicTree",
)

DIRECT_HINTS = (
    "pendulum",
    "cradle",
    "oscillator",
    "spring",
    "Spring",
    "damper",
    "SliderCrank",
    "slider",
    "crank",
    "fourBar",
    "revolute",
    "prismatic",
    "joint",
    "rigidBody",
    "RigidBody",
    "massPoint",
    "MassPoint",
    "contact",
    "Contact",
    "particle",
    "Particle",
    "particles",
    "gyro",
    "rolling",
    "disc",
    "gear",
    "drive",
    "Mechanism",
)

TOKEN_RULES = [
    ("import ngsolve", "not_direct", "NGsolve dependency"),
    ("import rospy", "not_direct", "ROS dependency"),
    ("mpi4py", "not_direct", "MPI dependency"),
    ("exudyn.FEM", "partial", "EXUDYN FEM workflow"),
    ("NGsolve", "not_direct", "NGsolve dependency"),
    ("exudyn.robotics", "partial", "robotics helper API"),
    ("ObjectFFRF", "partial", "flexible floating frame formulation"),
    ("ObjectANC", "partial", "ANCF/ALE flexible element"),
    ("GenericODE", "partial", "generic ODE object"),
    ("ObjectContact", "direct", "contact model can be approximated in PyChrono"),
    ("CreateRigidBody", "direct", "rigid body model"),
    ("CreateMassPoint", "direct", "mass point model"),
    ("CreateRevoluteJoint", "direct", "revolute joint"),
    ("CreatePrismaticJoint", "direct", "prismatic joint"),
    ("CoordinateSpringDamper", "direct", "spring-damper model"),
]


def classify(path: Path) -> tuple[str, str]:
    name = path.name
    lower = name.lower()
    try:
        text = path.read_text(errors="ignore")
    except OSError:
        text = ""

    for hint in SKIP_NAME_HINTS:
        if hint.lower() in lower:
            return "not_direct", "test-suite/performance/plumbing example"

    for hint in NOT_DIRECT_HINTS:
        if hint.lower() in lower:
            return "not_direct", f"external workflow or integration: {hint}"

    if lower.startswith("ros"):
        return "not_direct", "external workflow or integration: ROS"

    for hint in PARTIAL_HINTS:
        if hint.lower() in lower:
            return "partial", f"requires approximation or missing PyChrono parity: {hint}"

    for token, status, reason in TOKEN_RULES:
        if token in text:
            return status, reason

    for hint in DIRECT_HINTS:
        if hint.lower() in lower or hint in text:
            return "direct", f"direct mechanical analogue: {hint}"

    if "exudyn" in text:
        return "review", "needs manual review"
    return "not_direct", "not an EXUDYN model script"


def main() -> None:
    rows = []
    for source_dir in SOURCE_DIRS:
        if not source_dir.exists():
            raise SystemExit(f"Missing source directory: {source_dir}")
        for path in sorted(source_dir.rglob("*.py")):
            status, reason = classify(path)
            rows.append(
                {
                    "folder": str(path.parent.relative_to(PYTHON_DEV_ROOT)),
                    "file": path.name,
                    "status": status,
                    "reason": reason,
                    "source_path": str(path.relative_to(ROOT)),
                }
            )

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUT_DIR / "exudyn_port_inventory.csv"
    with csv_path.open("w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["folder", "file", "status", "reason", "source_path"],
        )
        writer.writeheader()
        writer.writerows(rows)

    counts = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1

    md_path = OUT_DIR / "exudyn_port_inventory.md"
    with md_path.open("w") as f:
        f.write("# EXUDYN Port Inventory\n\n")
        f.write(f"Source root: `{ROOT}`\n\n")
        f.write("## Summary\n\n")
        for key in sorted(counts):
            f.write(f"- `{key}`: {counts[key]}\n")
        f.write("\n## Direct Candidates\n\n")
        for row in rows:
            if row["status"] == "direct":
                f.write(f"- `{row['source_path']}`: {row['reason']}\n")
        f.write("\n## Partial Candidates\n\n")
        for row in rows:
            if row["status"] == "partial":
                f.write(f"- `{row['source_path']}`: {row['reason']}\n")
        f.write("\n## Not Direct / Integration-Specific\n\n")
        for row in rows:
            if row["status"] == "not_direct":
                f.write(f"- `{row['source_path']}`: {row['reason']}\n")
        f.write("\n## Manual Review\n\n")
        for row in rows:
            if row["status"] == "review":
                f.write(f"- `{row['source_path']}`: {row['reason']}\n")

    print(f"wrote {csv_path}")
    print(f"wrote {md_path}")
    print("counts:", counts)


if __name__ == "__main__":
    main()
