from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path

import pychrono.core as chrono


def vec(x, y, z):
    return chrono.ChVector3d(float(x), float(y), float(z))


def add(a, b):
    return vec(a.x + b.x, a.y + b.y, a.z + b.z)


def scale_vec(v, s):
    return vec(v.x * s, v.y * s, v.z * s)


def dot(a, b):
    return a.x * b.x + a.y * b.y + a.z * b.z


def cross(a, b):
    return vec(a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x)


def normalize(v, fallback=None):
    length = math.sqrt(dot(v, v))
    if length < 1.0e-12:
        return fallback if fallback is not None else vec(1, 0, 0)
    return vec(v.x / length, v.y / length, v.z / length)


def color(values):
    rgba = list(values) + [1.0] * (4 - len(values))
    return chrono.ChColor(rgba[0], rgba[1], rgba[2])


def parse_floats(value, default=()):
    if value is None or value.strip() == "":
        return list(default)
    return [float(x) for x in value.split()]


def rgba_alpha(values):
    if len(values) >= 4:
        return values[3]
    return 1.0


def quat_identity():
    return chrono.ChQuaterniond(1, 0, 0, 0)


def quat_from_euler(values, angle_unit):
    roll, pitch, yaw = (list(values) + [0.0, 0.0, 0.0])[:3]
    if angle_unit == "degree":
        roll = math.radians(roll)
        pitch = math.radians(pitch)
        yaw = math.radians(yaw)
    q = chrono.ChQuaterniond()
    q.SetFromCardanAnglesXYZ(vec(roll, pitch, yaw))
    return q


def quat_from_matrix_columns(x_axis, y_axis, z_axis):
    m00, m01, m02 = x_axis.x, y_axis.x, z_axis.x
    m10, m11, m12 = x_axis.y, y_axis.y, z_axis.y
    m20, m21, m22 = x_axis.z, y_axis.z, z_axis.z
    trace = m00 + m11 + m22
    if trace > 0:
        s = math.sqrt(trace + 1.0) * 2.0
        q = chrono.ChQuaterniond(0.25 * s, (m21 - m12) / s, (m02 - m20) / s, (m10 - m01) / s)
    elif m00 > m11 and m00 > m22:
        s = math.sqrt(1.0 + m00 - m11 - m22) * 2.0
        q = chrono.ChQuaterniond((m21 - m12) / s, 0.25 * s, (m01 + m10) / s, (m02 + m20) / s)
    elif m11 > m22:
        s = math.sqrt(1.0 + m11 - m00 - m22) * 2.0
        q = chrono.ChQuaterniond((m02 - m20) / s, (m01 + m10) / s, 0.25 * s, (m12 + m21) / s)
    else:
        s = math.sqrt(1.0 + m22 - m00 - m11) * 2.0
        q = chrono.ChQuaterniond((m10 - m01) / s, (m02 + m20) / s, (m12 + m21) / s, 0.25 * s)
    q.Normalize()
    return q


def quat_from_xyaxes(values):
    vals = (list(values) + [1, 0, 0, 0, 1, 0])[:6]
    x_axis = normalize(vec(vals[0], vals[1], vals[2]), vec(1, 0, 0))
    y_hint = normalize(vec(vals[3], vals[4], vals[5]), vec(0, 1, 0))
    z_axis = normalize(cross(x_axis, y_hint), vec(0, 0, 1))
    y_axis = normalize(cross(z_axis, x_axis), vec(0, 1, 0))
    return quat_from_matrix_columns(x_axis, y_axis, z_axis)


def quat_from_axisangle(values, angle_unit):
    vals = (list(values) + [0, 0, 1, 0])[:4]
    axis = normalize(vec(vals[0], vals[1], vals[2]), vec(0, 0, 1))
    angle = vals[3]
    if angle_unit == "degree":
        angle = math.radians(angle)
    return chrono.QuatFromAngleAxis(angle, axis)


def quat_from_attrs(element, angle_unit):
    if "quat" in element.attrib:
        q = parse_floats(element.attrib["quat"], (1, 0, 0, 0))
        quat = chrono.ChQuaterniond(q[0], q[1], q[2], q[3])
        quat.Normalize()
        return quat
    if "xyaxes" in element.attrib:
        return quat_from_xyaxes(parse_floats(element.attrib["xyaxes"]))
    if "zaxis" in element.attrib:
        return quat_from_z_to(vec(*((parse_floats(element.attrib["zaxis"], (0, 0, 1)) + [0, 0, 1])[:3])))
    if "axisangle" in element.attrib:
        return quat_from_axisangle(parse_floats(element.attrib["axisangle"]), angle_unit)
    if "euler" in element.attrib:
        return quat_from_euler(parse_floats(element.attrib["euler"]), angle_unit)
    return quat_identity()


def quat_from_z_to(delta):
    length = math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)
    if length < 1.0e-12:
        return quat_identity()
    direction = vec(delta.x / length, delta.y / length, delta.z / length)
    dot = max(-1.0, min(1.0, direction.z))
    angle = math.acos(dot)
    axis = vec(-direction.y, direction.x, 0.0)
    axis_len = math.sqrt(axis.x * axis.x + axis.y * axis.y + axis.z * axis.z)
    if axis_len < 1.0e-12:
        if direction.z >= 0:
            return quat_identity()
        return chrono.QuatFromAngleX(math.pi)
    axis = vec(axis.x / axis_len, axis.y / axis_len, axis.z / axis_len)
    return chrono.QuatFromAngleAxis(angle, axis)


def global_point(parent_pos, parent_rot, local_pos):
    return add(parent_pos, parent_rot.Rotate(local_pos))


@dataclass
class MeshAsset:
    name: str
    path: Path
    scale: tuple[float, float, float]


@dataclass
class ImportStats:
    model: str
    mesh_assets: int = 0
    materials: int = 0
    geoms: int = 0
    bodies: int = 0
    chrono_bodies: int = 0
    mesh_geoms: int = 0
    primitive_geoms: int = 0
    missing_assets: int = 0
    unsupported_geoms: int = 0
    skipped_geoms: int = 0


@dataclass
class BodyRecord:
    path: str
    parent_path: str | None
    local_pos: chrono.ChVector3d
    local_rot: chrono.ChQuaterniond
    joint_type: str
    joint_axis: chrono.ChVector3d
    joint_range: tuple[float, float] | None


@dataclass
class GeomRecord:
    name: str
    body_path: str | None
    body: chrono.ChBody
    local_pos: chrono.ChVector3d
    local_rot: chrono.ChQuaterniond


class MjcfAssetImporter:
    def __init__(self, xml_path: str | Path, visual_only: bool = False):
        self.xml_path = Path(xml_path).resolve()
        self.visual_only = visual_only
        self.root = self._read_xml_with_includes(self.xml_path)
        self.model_name = self.root.attrib.get("model", self.xml_path.stem)
        compiler = self.root.find("compiler")
        self.meshdir = "" if compiler is None else compiler.attrib.get("meshdir", compiler.attrib.get("assetdir", ""))
        self.angle_unit = compiler.attrib.get("angle", "degree") if compiler is not None else "degree"
        self.mesh_assets: dict[str, MeshAsset] = {}
        self.materials: dict[str, list[float]] = {}
        self.geom_defaults: dict[str, dict[str, str]] = {}
        self.body_records: list[BodyRecord] = []
        self.geom_records: list[GeomRecord] = []
        self.stats = ImportStats(model=self.model_name)
        self._read_defaults()
        self._read_assets()

    def _read_xml_with_includes(self, xml_path: Path, stack: tuple[Path, ...] = ()):
        root = ET.parse(xml_path).getroot()
        self._expand_includes(root, xml_path.parent, stack + (xml_path,))
        return root

    def _expand_includes(self, element, base_dir: Path, stack: tuple[Path, ...]):
        children = list(element)
        for child in children:
            if child.tag == "include":
                include_file = child.attrib.get("file")
                if not include_file:
                    continue
                include_path = (base_dir / include_file).resolve()
                if include_path in stack:
                    raise RuntimeError(f"cyclic MJCF include: {include_path}")
                include_root = self._read_xml_with_includes(include_path, stack)
                replacements = list(include_root) if include_root.tag == "mujoco" else [include_root]
                index = list(element).index(child)
                element.remove(child)
                for offset, replacement in enumerate(replacements):
                    element.insert(index + offset, deepcopy(replacement))
            else:
                self._expand_includes(child, base_dir, stack)

    def _read_defaults(self):
        for default in self.root.findall("default"):
            self._walk_default(default, {})

    def _walk_default(self, default_element, inherited_geom_attrs):
        geom_attrs = dict(inherited_geom_attrs)
        geom_default = default_element.find("geom")
        if geom_default is not None:
            geom_attrs.update(geom_default.attrib)

        class_name = default_element.attrib.get("class")
        if class_name:
            self.geom_defaults[class_name] = dict(geom_attrs)

        for child in default_element.findall("default"):
            self._walk_default(child, geom_attrs)

    def _read_assets(self):
        asset = self.root.find("asset")
        if asset is None:
            return
        for mesh in asset.findall("mesh"):
            filename = mesh.attrib.get("file")
            if not filename:
                continue
            name = mesh.attrib.get("name") or Path(filename).stem
            mesh_path = self.xml_path.parent / self.meshdir / filename
            mesh_scale = tuple((parse_floats(mesh.attrib.get("scale"), (1.0, 1.0, 1.0)) + [1.0, 1.0, 1.0])[:3])
            self.mesh_assets[name] = MeshAsset(name=name, path=mesh_path, scale=mesh_scale)
        for material in asset.findall("material"):
            name = material.attrib.get("name")
            if name:
                self.materials[name] = parse_floats(material.attrib.get("rgba"), (0.72, 0.72, 0.72, 1.0))
        self.stats.mesh_assets = len(self.mesh_assets)
        self.stats.materials = len(self.materials)

    def build_system(self):
        system = chrono.ChSystemNSC()
        system.SetGravitationalAcceleration(vec(0, 0, 0))
        world = self.root.find("worldbody")
        if world is None:
            return system, self.stats
        for child in world:
            if child.tag == "geom":
                self._add_geom(
                    system,
                    child,
                    vec(0, 0, 0),
                    quat_identity(),
                    child.attrib.get("name", "world_geom"),
                    None,
                    None,
                )
            elif child.tag == "body":
                self._walk_body(system, child, vec(0, 0, 0), quat_identity(), None, None)
        system._mjcf_body_records = self.body_records
        system._mjcf_geom_records = self.geom_records
        return system, self.stats

    def _walk_body(self, system, body_element, parent_pos, parent_rot, inherited_childclass, parent_path):
        self.stats.bodies += 1
        local_pos = vec(*((parse_floats(body_element.attrib.get("pos"), (0, 0, 0)) + [0, 0, 0])[:3]))
        local_rot = quat_from_attrs(body_element, self.angle_unit)
        body_pos = global_point(parent_pos, parent_rot, local_pos)
        body_rot = parent_rot * local_rot
        prefix = body_element.attrib.get("name", "body")
        body_path = f"{parent_path}/{prefix}" if parent_path else prefix
        joint_type, joint_axis, joint_range = self._body_joint_summary(body_element)
        self.body_records.append(
            BodyRecord(
                path=body_path,
                parent_path=parent_path,
                local_pos=local_pos,
                local_rot=local_rot,
                joint_type=joint_type,
                joint_axis=joint_axis,
                joint_range=joint_range,
            )
        )
        childclass = body_element.attrib.get("childclass", inherited_childclass)
        for child in body_element:
            if child.tag == "geom":
                name = child.attrib.get("name") or child.attrib.get("mesh") or "geom"
                self._add_geom(system, child, body_pos, body_rot, f"{prefix}/{name}", childclass, body_path)
            elif child.tag == "body":
                self._walk_body(system, child, body_pos, body_rot, childclass, body_path)

    def _body_joint_summary(self, body_element):
        for child in body_element:
            if child.tag == "freejoint":
                return "free", vec(0, 0, 1), None
            if child.tag != "joint":
                continue
            joint_type = child.attrib.get("type", "hinge")
            axis_values = (parse_floats(child.attrib.get("axis"), (0, 0, 1)) + [0, 0, 1])[:3]
            axis = normalize(vec(*axis_values), vec(0, 0, 1))
            range_values = parse_floats(child.attrib.get("range"))
            joint_range = tuple(range_values[:2]) if len(range_values) >= 2 else None
            return joint_type, axis, joint_range
        return "fixed", vec(0, 0, 1), None

    def _merged_geom_attrs(self, geom, inherited_class):
        class_name = geom.attrib.get("class") or inherited_class
        attrs = {}
        if inherited_class and inherited_class in self.geom_defaults:
            attrs.update(self.geom_defaults[inherited_class])
        if class_name and class_name in self.geom_defaults:
            attrs.update(self.geom_defaults[class_name])
        attrs.update(geom.attrib)
        return attrs

    def _geom_color(self, attrs):
        material_name = attrs.get("material")
        if material_name and material_name in self.materials:
            return self.materials[material_name]
        return parse_floats(attrs.get("rgba"), (0.70, 0.70, 0.70, 1.0))

    def _geom_local_pose(self, attrs):
        local_pos = vec(*((parse_floats(attrs.get("pos"), (0, 0, 0)) + [0, 0, 0])[:3]))
        local_rot = quat_from_attrs(SimpleAttrs(attrs), self.angle_unit)
        return local_pos, local_rot

    def _geom_pose(self, attrs, parent_pos, parent_rot):
        local_pos, local_rot = self._geom_local_pose(attrs)
        return global_point(parent_pos, parent_rot, local_pos), parent_rot * local_rot

    def _finalize_body(self, system, body, rgba):
        body.SetFixed(True)
        body.EnableCollision(False)
        if body.GetVisualShape(0):
            body.GetVisualShape(0).SetColor(color(rgba))
            body.GetVisualShape(0).SetOpacity(rgba_alpha(rgba))
        system.AddBody(body)
        self.stats.chrono_bodies += 1
        return body

    def _record_geom(self, name, body_path, body, local_pos, local_rot):
        if body_path is not None:
            self.geom_records.append(GeomRecord(name=name, body_path=body_path, body=body, local_pos=local_pos, local_rot=local_rot))

    def _add_geom(self, system, geom, parent_pos, parent_rot, name, inherited_class, body_path):
        self.stats.geoms += 1
        attrs = self._merged_geom_attrs(geom, inherited_class)
        geom_type = attrs.get("type", "sphere")
        if self.visual_only and attrs.get("group") == "3":
            self.stats.skipped_geoms += 1
            return
        rgba = self._geom_color(attrs)
        size = parse_floats(attrs.get("size"), (0.05,))

        if "fromto" in attrs and geom_type in {"capsule", "cylinder"}:
            self._add_fromto_geom(system, attrs, parent_pos, parent_rot, name, rgba, size, geom_type)
            return

        local_pos, local_rot = self._geom_local_pose(attrs)
        geom_pos = global_point(parent_pos, parent_rot, local_pos)
        geom_rot = parent_rot * local_rot
        if geom_type == "plane":
            sx, sy = (size + [1.0, 1.0])[:2]
            body = chrono.ChBodyEasyBox(2.0 * sx, 2.0 * sy, 0.025, 1000, True, False)
            body.SetName(name)
            body.SetPos(add(geom_pos, vec(0, 0, -0.0125)))
            body.SetRot(geom_rot)
            self.stats.primitive_geoms += 1
            self._finalize_body(system, body, rgba)
            self._record_geom(name, body_path, body, local_pos, local_rot)
        elif geom_type == "box":
            sx, sy, sz = (size + [size[0], size[0], size[0]])[:3]
            body = chrono.ChBodyEasyBox(2.0 * sx, 2.0 * sy, 2.0 * sz, 1000, True, False)
            body.SetName(name)
            body.SetPos(geom_pos)
            body.SetRot(geom_rot)
            self.stats.primitive_geoms += 1
            self._finalize_body(system, body, rgba)
            self._record_geom(name, body_path, body, local_pos, local_rot)
        elif geom_type == "sphere":
            body = chrono.ChBodyEasySphere(size[0], 1000, True, False)
            body.SetName(name)
            body.SetPos(geom_pos)
            body.SetRot(geom_rot)
            self.stats.primitive_geoms += 1
            self._finalize_body(system, body, rgba)
            self._record_geom(name, body_path, body, local_pos, local_rot)
        elif geom_type == "ellipsoid":
            sx, sy, sz = (size + [size[0], size[0], size[0]])[:3]
            body = chrono.ChBodyEasyEllipsoid(vec(sx, sy, sz), 1000, True, False)
            body.SetName(name)
            body.SetPos(geom_pos)
            body.SetRot(geom_rot)
            self.stats.primitive_geoms += 1
            self._finalize_body(system, body, rgba)
            self._record_geom(name, body_path, body, local_pos, local_rot)
        elif geom_type == "cylinder":
            radius = size[0]
            half_length = size[1] if len(size) > 1 else size[0]
            body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, 2.0 * half_length, 1000, True, False)
            body.SetName(name)
            body.SetPos(geom_pos)
            body.SetRot(geom_rot)
            self.stats.primitive_geoms += 1
            self._finalize_body(system, body, rgba)
            self._record_geom(name, body_path, body, local_pos, local_rot)
        elif geom_type == "capsule":
            radius = size[0]
            half_length = size[1] if len(size) > 1 else 0.12
            self._add_capsule_parts(system, name, geom_pos, geom_rot, radius, 2.0 * half_length, rgba)
            self.stats.primitive_geoms += 1
        elif geom_type == "mesh":
            body = self._add_mesh_geom(system, attrs, name, geom_pos, geom_rot, rgba)
            if body is not None:
                self._record_geom(name, body_path, body, local_pos, local_rot)
        else:
            self.stats.unsupported_geoms += 1

    def _add_fromto_geom(self, system, attrs, parent_pos, parent_rot, name, rgba, size, geom_type):
        fromto = parse_floats(attrs["fromto"])
        point_a = global_point(parent_pos, parent_rot, vec(fromto[0], fromto[1], fromto[2]))
        point_b = global_point(parent_pos, parent_rot, vec(fromto[3], fromto[4], fromto[5]))
        delta = vec(point_b.x - point_a.x, point_b.y - point_a.y, point_b.z - point_a.z)
        length = math.sqrt(delta.x * delta.x + delta.y * delta.y + delta.z * delta.z)
        center = scale_vec(add(point_a, point_b), 0.5)
        rotation = quat_from_z_to(delta)
        radius = size[0]
        if geom_type == "capsule":
            self._add_capsule_parts(system, name, center, rotation, radius, length, rgba, point_a, point_b)
        else:
            body = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, length, 1000, True, False)
            body.SetName(name)
            body.SetPos(center)
            body.SetRot(rotation)
            self._finalize_body(system, body, rgba)
        self.stats.primitive_geoms += 1

    def _add_capsule_parts(self, system, name, center, rotation, radius, length, rgba, point_a=None, point_b=None):
        cyl = chrono.ChBodyEasyCylinder(chrono.ChAxis_Z, radius, max(length, 1.0e-6), 1000, True, False)
        cyl.SetName(f"{name}:cylinder")
        cyl.SetPos(center)
        cyl.SetRot(rotation)
        self._finalize_body(system, cyl, rgba)
        if point_a is None or point_b is None:
            point_a = global_point(center, rotation, vec(0, 0, -0.5 * length))
            point_b = global_point(center, rotation, vec(0, 0, 0.5 * length))
        for suffix, point in (("cap_a", point_a), ("cap_b", point_b)):
            cap = chrono.ChBodyEasySphere(radius, 1000, True, False)
            cap.SetName(f"{name}:{suffix}")
            cap.SetPos(point)
            self._finalize_body(system, cap, rgba)

    def _add_mesh_geom(self, system, attrs, name, geom_pos, geom_rot, rgba):
        mesh_name = attrs.get("mesh")
        asset = self.mesh_assets.get(mesh_name or "")
        if asset is None or not asset.path.exists():
            self.stats.missing_assets += 1
            marker = chrono.ChBodyEasyBox(0.08, 0.08, 0.08, 1000, True, False)
            marker.SetName(f"{name}:missing_mesh_{mesh_name}")
            marker.SetPos(geom_pos)
            marker.SetRot(geom_rot)
            self._finalize_body(system, marker, (0.85, 0.06, 0.06, 1.0))
            return marker

        body = chrono.ChBody()
        body.SetName(name)
        body.SetFixed(True)
        body.EnableCollision(False)
        body.SetPos(geom_pos)
        body.SetRot(geom_rot)
        mesh = chrono.ChTriangleMeshConnected()
        suffix = asset.path.suffix.lower()
        if suffix == ".stl":
            if not mesh.LoadSTLMesh(str(asset.path), True):
                raise RuntimeError(f"could not load STL mesh: {asset.path}")
        else:
            if not mesh.LoadWavefrontMesh(str(asset.path)):
                raise RuntimeError(f"could not load Wavefront mesh: {asset.path}")
        shape = chrono.ChVisualShapeTriangleMesh()
        shape.SetMesh(mesh)
        shape.SetScale(vec(*asset.scale))
        shape.SetColor(color(rgba))
        shape.SetOpacity(rgba_alpha(rgba))
        shape.SetBackfaceCull(False)
        body.AddVisualShape(shape)
        system.AddBody(body)
        self.stats.chrono_bodies += 1
        self.stats.mesh_geoms += 1
        return body


def build_system_from_mjcf(xml_path: str | Path, visual_only: bool = False):
    importer = MjcfAssetImporter(xml_path, visual_only=visual_only)
    return importer.build_system()


class SimpleAttrs:
    def __init__(self, attrs):
        self.attrib = attrs
