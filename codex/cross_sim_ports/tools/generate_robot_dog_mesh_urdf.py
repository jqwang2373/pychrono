from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
URDF_DIR = ROOT / "assets/urdf"
MESH_DIR = URDF_DIR / "meshes"
URDF_PATH = URDF_DIR / "robot_dog_mesh.urdf"


def box_vertices(sx, sy, sz):
    x = 0.5 * sx
    y = 0.5 * sy
    z = 0.5 * sz
    return [
        (-x, -y, -z),
        (x, -y, -z),
        (x, y, -z),
        (-x, y, -z),
        (-x, -y, z),
        (x, -y, z),
        (x, y, z),
        (-x, y, z),
    ]


FACES = [
    (1, 2, 3),
    (1, 3, 4),
    (5, 8, 7),
    (5, 7, 6),
    (1, 5, 6),
    (1, 6, 2),
    (2, 6, 7),
    (2, 7, 3),
    (3, 7, 8),
    (3, 8, 4),
    (4, 8, 5),
    (4, 5, 1),
]


def tapered_vertices(length, top_x, top_y, bottom_x, bottom_y):
    z_top = 0.0
    z_bottom = -length
    return [
        (-0.5 * top_x, -0.5 * top_y, z_top),
        (0.5 * top_x, -0.5 * top_y, z_top),
        (0.5 * top_x, 0.5 * top_y, z_top),
        (-0.5 * top_x, 0.5 * top_y, z_top),
        (-0.5 * bottom_x, -0.5 * bottom_y, z_bottom),
        (0.5 * bottom_x, -0.5 * bottom_y, z_bottom),
        (0.5 * bottom_x, 0.5 * bottom_y, z_bottom),
        (-0.5 * bottom_x, 0.5 * bottom_y, z_bottom),
    ]


def body_vertices():
    return [
        (-0.30, -0.095, -0.070),
        (0.30, -0.095, -0.070),
        (0.30, 0.095, -0.070),
        (-0.30, 0.095, -0.070),
        (-0.25, -0.080, 0.075),
        (0.24, -0.080, 0.075),
        (0.24, 0.080, 0.075),
        (-0.25, 0.080, 0.075),
        (0.35, -0.065, 0.020),
        (0.35, 0.065, 0.020),
        (-0.34, -0.060, 0.000),
        (-0.34, 0.060, 0.000),
    ]


BODY_FACES = [
    (1, 2, 3),
    (1, 3, 4),
    (5, 8, 7),
    (5, 7, 6),
    (1, 5, 6),
    (1, 6, 2),
    (2, 6, 9),
    (2, 9, 10),
    (2, 10, 3),
    (3, 10, 7),
    (3, 7, 8),
    (3, 8, 4),
    (4, 8, 12),
    (4, 12, 11),
    (4, 11, 1),
    (1, 11, 5),
    (5, 11, 12),
    (5, 12, 8),
    (6, 7, 10),
    (6, 10, 9),
]


def write_obj(path, vertices, faces):
    lines = ["# Generated low-poly URDF visual mesh"]
    for x, y, z in vertices:
        lines.append(f"v {x:.6f} {y:.6f} {z:.6f}")
    for face in faces:
        lines.append("f " + " ".join(str(i) for i in face))
    path.write_text("\n".join(lines) + "\n", encoding="ascii")


def link_inertial(mass, ixx, iyy, izz):
    return f"""
    <inertial>
      <origin xyz="0 0 0"/>
      <mass value="{mass:.4f}"/>
      <inertia ixx="{ixx:.6f}" ixy="0" ixz="0" iyy="{iyy:.6f}" iyz="0" izz="{izz:.6f}"/>
    </inertial>"""


def material_block():
    return """
  <material name="body_teal"><color rgba="0.12 0.52 0.58 1"/></material>
  <material name="head_graphite"><color rgba="0.06 0.06 0.07 1"/></material>
  <material name="joint_gold"><color rgba="0.95 0.64 0.08 1"/></material>
  <material name="upper_blue"><color rgba="0.10 0.28 0.78 1"/></material>
  <material name="lower_silver"><color rgba="0.78 0.79 0.76 1"/></material>
  <material name="foot_rubber"><color rgba="0.03 0.03 0.035 1"/></material>
  <material name="sensor_green"><color rgba="0.06 0.55 0.24 1"/></material>"""


def mesh_visual(filename, material, origin="0 0 0", rpy="0 0 0"):
    return f"""
    <visual>
      <origin xyz="{origin}" rpy="{rpy}"/>
      <geometry><mesh filename="meshes/{filename}"/></geometry>
      <material name="{material}"/>
    </visual>"""


def box_collision(size, origin="0 0 0", rpy="0 0 0"):
    return f"""
    <collision>
      <origin xyz="{origin}" rpy="{rpy}"/>
      <geometry><box size="{size}"/></geometry>
    </collision>"""


def sphere_collision(radius, origin="0 0 0"):
    return f"""
    <collision>
      <origin xyz="{origin}"/>
      <geometry><sphere radius="{radius}"/></geometry>
    </collision>"""


def leg_block(prefix, label, hip_x, hip_y, fore_sign):
    thigh_pitch = -0.22 * fore_sign
    calf_pitch = 0.30 * fore_sign
    knee_x = 0.055 * fore_sign
    foot_x = 0.065 * fore_sign
    return f"""
  <link name="{prefix}_hip_link">
{link_inertial(0.45, 0.0010, 0.0012, 0.0010)}
{mesh_visual("hip_pod.obj", "joint_gold")}
{box_collision("0.105 0.075 0.075")}
  </link>
  <joint name="{prefix}_hip_abduction_joint" type="revolute">
    <parent link="base_link"/>
    <child link="{prefix}_hip_link"/>
    <origin xyz="{hip_x:.3f} {hip_y:.3f} -0.045"/>
    <axis xyz="1 0 0"/>
    <limit lower="-0.65" upper="0.65" effort="35" velocity="8"/>
  </joint>

  <link name="{prefix}_thigh_link">
{link_inertial(0.62, 0.0030, 0.0032, 0.0007)}
{mesh_visual("upper_leg.obj", "upper_blue", origin=f"{0.030 * fore_sign:.3f} 0 -0.015", rpy=f"0 {thigh_pitch:.4f} 0")}
{box_collision("0.070 0.055 0.250", origin=f"{0.030 * fore_sign:.3f} 0 -0.125", rpy=f"0 {thigh_pitch:.4f} 0")}
  </link>
  <joint name="{prefix}_hip_pitch_joint" type="revolute">
    <parent link="{prefix}_hip_link"/>
    <child link="{prefix}_thigh_link"/>
    <origin xyz="0 0 -0.035"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.1" upper="1.1" effort="45" velocity="9"/>
  </joint>

  <link name="{prefix}_calf_link">
{link_inertial(0.48, 0.0024, 0.0027, 0.0005)}
{mesh_visual("lower_leg.obj", "lower_silver", origin=f"{-0.020 * fore_sign:.3f} 0 -0.010", rpy=f"0 {calf_pitch:.4f} 0")}
{box_collision("0.052 0.046 0.260", origin=f"{-0.020 * fore_sign:.3f} 0 -0.130", rpy=f"0 {calf_pitch:.4f} 0")}
  </link>
  <joint name="{prefix}_knee_joint" type="revolute">
    <parent link="{prefix}_thigh_link"/>
    <child link="{prefix}_calf_link"/>
    <origin xyz="{knee_x:.3f} 0 -0.245"/>
    <axis xyz="0 1 0"/>
    <limit lower="-1.9" upper="0.15" effort="45" velocity="9"/>
  </joint>

  <link name="{prefix}_foot_link">
{link_inertial(0.16, 0.00025, 0.00025, 0.00025)}
{mesh_visual("paw.obj", "foot_rubber")}
{sphere_collision("0.044")}
  </link>
  <joint name="{prefix}_foot_fixed_joint" type="fixed">
    <parent link="{prefix}_calf_link"/>
    <child link="{prefix}_foot_link"/>
    <origin xyz="{foot_x:.3f} 0 -0.265"/>
  </joint>"""


def write_urdf():
    legs = [
        ("FL", "front left", 0.230, 0.135, 1.0),
        ("FR", "front right", 0.230, -0.135, 1.0),
        ("RL", "rear left", -0.230, 0.135, -1.0),
        ("RR", "rear right", -0.230, -0.135, -1.0),
    ]
    leg_text = "\n".join(leg_block(prefix, label, x, y, sign) for prefix, label, x, y, sign in legs)
    text = f"""<?xml version="1.0"?>
<robot name="mesh_urdf_robot_dog">
{material_block()}

  <link name="base_link">
{link_inertial(8.2, 0.052, 0.160, 0.180)}
{mesh_visual("body_shell.obj", "body_teal")}
{box_collision("0.62 0.22 0.16")}
  </link>

  <link name="head_link">
{link_inertial(0.75, 0.0016, 0.0018, 0.0015)}
{mesh_visual("head_sensor.obj", "head_graphite")}
{box_collision("0.17 0.14 0.115")}
  </link>
  <joint name="head_fixed_joint" type="fixed">
    <parent link="base_link"/>
    <child link="head_link"/>
    <origin xyz="0.390 0 0.030" rpy="0 -0.120 0"/>
  </joint>

  <link name="imu_link">
{link_inertial(0.08, 0.0001, 0.0001, 0.0001)}
{mesh_visual("imu_block.obj", "sensor_green")}
{box_collision("0.080 0.060 0.035")}
  </link>
  <joint name="imu_fixed_joint" type="fixed">
    <parent link="base_link"/>
    <child link="imu_link"/>
    <origin xyz="0.040 0 0.105"/>
  </joint>
{leg_text}
</robot>
"""
    URDF_PATH.write_text(text, encoding="ascii")


def main():
    MESH_DIR.mkdir(parents=True, exist_ok=True)
    write_obj(MESH_DIR / "body_shell.obj", body_vertices(), BODY_FACES)
    write_obj(MESH_DIR / "head_sensor.obj", box_vertices(0.17, 0.14, 0.115), FACES)
    write_obj(MESH_DIR / "imu_block.obj", box_vertices(0.08, 0.06, 0.035), FACES)
    write_obj(MESH_DIR / "hip_pod.obj", box_vertices(0.105, 0.075, 0.075), FACES)
    write_obj(MESH_DIR / "upper_leg.obj", tapered_vertices(0.25, 0.070, 0.056, 0.052, 0.046), FACES)
    write_obj(MESH_DIR / "lower_leg.obj", tapered_vertices(0.26, 0.052, 0.046, 0.038, 0.038), FACES)
    write_obj(MESH_DIR / "paw.obj", box_vertices(0.110, 0.070, 0.048), FACES)
    write_urdf()
    print(f"wrote {URDF_PATH}")
    print(f"wrote meshes in {MESH_DIR}")


if __name__ == "__main__":
    main()
