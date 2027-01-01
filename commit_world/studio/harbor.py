"""Build an orthographic scale model from a contribution calendar in Blender."""

import argparse
import json
import math
import random
import sys
from pathlib import Path

import bpy
import _cycles
from mathutils import Vector

TAU = 2 * math.pi


def rgb(hex_color):
    def channel(i):
        value = int(hex_color[i : i + 2], 16) / 255
        return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4

    return tuple(channel(i) for i in (0, 2, 4))


def finish(name, color, rough=0.64, glow=0):
    mat = bpy.data.materials.new(name)
    if bpy.app.version < (5, 0, 0):
        mat.use_nodes = True
    shader = mat.node_tree.nodes.get("Principled BSDF")
    rgba = (*rgb(color), 1)
    mat.diffuse_color = rgba
    shader.inputs["Base Color"].default_value = rgba
    shader.inputs["Roughness"].default_value = rough
    if glow:
        shader.inputs["Emission Color"].default_value = rgba
        shader.inputs["Emission Strength"].default_value = glow
    return mat


def palette(night):
    return {
        "chalk": finish("Chalk", "fffbeb"),
        "shell": finish("Limestone", "ecdcc1"),
        "sand": finish("Sand", "dcb992"),
        "stone": finish("Quay", "c0b9ae"),
        "roof": finish("Fired clay", "cc532c"),
        "brick": finish("Brick", "ab3c23"),
        "red": finish("Vermilion", "ed4023"),
        "tile": finish("Pantile", "e47748"),
        "timber": finish("Timber", "81513b"),
        "deck": finish("Oak", "c99666"),
        "iron": finish("Cast iron", "24383c", 0.38),
        "bulb": finish("Pier light", "ffb34d", 0.3, 7 if night else 0),
        "glass": finish("Windows", "ff9724" if night else "324751", 0.28, 4.5 if night else 0),
        "beacon": finish("Lantern", "ffad26", 0.18, 9 if night else 0.4),
        "sage": finish("Laurel", "9da54a"),
        "pine": finish("Cypress", "356347"),
        "leaf": finish("Olive", "6b933d"),
        "sea": finish("Water", "1b7182" if night else "28aab0", 0.19),
        "foam": finish("Wavelets", "5d93a3" if night else "dafdf6"),
        "paper": finish("Paper", "18202d" if night else "f8f7f2"),
    }


class Model:
    """Batch all geometry of one model part, keeping material slots per face."""

    def __init__(self):
        self.vertices, self.faces, self.colors = [], [], []
        self.slots = {}

    def shape(self, vertices, faces, color):
        start = len(self.vertices)
        self.vertices.extend(vertices)
        slot = self.slots.setdefault(color, len(self.slots))
        for face in faces:
            self.faces.append(tuple(start + i for i in face))
            self.colors.append(slot)

    def box(self, x, y, z, w, d, h, color):
        # (x, y, z) is the center of the bottom face.
        ring = [(x + u * w / 2, y + v * d / 2) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]]
        self.shape(
            [(a, b, c) for c in (z, z + h) for a, b in ring],
            [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
            color,
        )

    def taper(self, x, y, z, base, top, height, color, sides=12):
        points = [(math.cos(i * TAU / sides), math.sin(i * TAU / sides)) for i in range(sides)]
        verts = [(x + r * u, y + r * v, a) for a, r in [(z, base), (z + height, top)] for u, v in points]
        faces = [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))]
        for i in range(sides):
            j = (i + 1) % sides
            faces.append((i, j, j + sides, i + sides))
        self.shape(verts, faces, color)

    def link(self, name, palette, bevel=0):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.vertices, [], self.faces)
        for color in self.slots:
            mesh.materials.append(palette[color])
        mesh.polygons.foreach_set("material_index", self.colors)
        mesh.update()
        obj = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(obj)
        if bevel:
            edge = obj.modifiers.new("Soft edges", "BEVEL")
            edge.width = bevel
            edge.segments = 2
            edge.harden_normals = True
        return obj


def house(model, levels, rng):
    b = model.box
    w, d = rng.uniform(0.63, 0.79), rng.uniform(0.57, 0.75)
    wall = rng.choice(["chalk", "chalk", "chalk", "shell", "sand"])
    roof = rng.choice(["brick", "roof", "roof", "tile"])
    height = 0.2 + 0.49 * levels
    b(0, 0, 0.17, w, d, height - 0.17, wall)
    b(0, 0, 0.17, w + 0.03, d + 0.03, 0.08, "stone")
    # A gable visible at each end of the ridge, under two overhanging roof planes.
    peak = height + 0.27
    model.shape(
        [(x, y, z) for y in (-d / 2, d / 2) for x, z in [(-w / 2, height), (w / 2, height), (0, peak)]],
        [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)],
        wall,
    )
    for side in [-1, 1]:
        verts = [
            (x, y, z + t)
            for t in (0, 0.074)
            for y in (-d / 2 - 0.057, d / 2 + 0.057)
            for x, z in [(0, peak), (side * (w / 2 + 0.052), height - 0.036)]
        ]
        faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (1, 3, 7, 5), (0, 4, 6, 2)]
        model.shape(verts, faces if side == 1 else [f[::-1] for f in faces], roof)
    b(0, 0, peak + 0.05, 0.075, d + 0.13, 0.065, roof)
    if rng.random() < 0.65:
        b(w * 0.3, d * 0.23, height + 0.09, 0.105, 0.12, 0.36, wall)
        b(w * 0.3, d * 0.23, height + 0.44, 0.15, 0.16, 0.045, "brick")
    shutters = rng.choice(["pine", "iron", "timber"])
    for j in range(levels):
        z = 0.29 + 0.49 * j
        if j:
            b(0, 0, z - 0.12, w + 0.025, d + 0.025, 0.045, wall)
        for i in [-1, 1]:
            if not j and i == -1:
                b(-w * 0.23, -d / 2, 0.18, 0.18, 0.045, 0.365, shutters)
            else:
                b(i * w * 0.23, -d / 2, z, 0.135, 0.04, 0.238, "glass")
                b(i * w * 0.23, -d / 2 - 0.03, z - 0.02, 0.21, 0.065, 0.038, "chalk")
                if levels < 4:
                    b(i * w * 0.23 - 0.098, -d / 2, z, 0.054, 0.049, 0.236, shutters)
                    b(i * w * 0.23 + 0.098, -d / 2, z, 0.054, 0.049, 0.236, shutters)
            b(w / 2, i * d * 0.225, z, 0.035, 0.133, 0.23, rng.choice(["glass", "iron"]))
            b(-w / 2, i * d * 0.225, z, 0.035, 0.133, 0.23, "iron")


def lighthouse(model):
    t = model.taper
    t(0, 0, 0.16, 0.45, 0.425, 0.24, "stone", 24)
    for i in range(7):
        t(
            0,
            0,
            0.4 + i * 0.51,
            0.38 - i * 0.02,
            0.36 - i * 0.02,
            0.51,
            "red" if i in (1, 3, 5) else "chalk",
            32,
        )
    for i in (0, 2, 4, 6):
        model.box(0, -0.37 + i * 0.02, 0.48 + i * 0.51, 0.094, 0.03, 0.22, "iron")
    t(0, 0, 3.97, 0.25, 0.415, 0.15, "chalk", 24)
    t(0, 0, 4.12, 0.43, 0.43, 0.09, "iron", 24)
    t(0, 0, 4.21, 0.225, 0.225, 0.42, "beacon")
    for i in range(10):
        a = i * TAU / 10
        for r, h in ((0.23, 0.45), (0.41, 0.225)):
            t(r * math.cos(a), r * math.sin(a), 4.21, 0.014, 0.014, h, "iron", 6)
    for z in (4.33, 4.44):
        ring = [
            (r * math.cos(i * TAU / 24), r * math.sin(i * TAU / 24), h)
            for r, h in ((0.42, z), (0.42, z + 0.023))
            for i in range(24)
        ]
        model.shape(ring, [(i, (i + 1) % 24, 24 + (i + 1) % 24, 24 + i) for i in range(24)], "iron")
    t(0, 0, 4.64, 0.338, 0.08, 0.24, "red", 24)
    t(0, 0, 4.88, 0.03, 0.025, 0.69, "iron")
    model.shape([(0, 0, 5.56), (0.75, -0.06, 5.41), (0, 0, 5.24)], [(0, 1, 2)], "red")


def tree(model, x, y, h, color):
    model.taper(x, y, 0.15, 0.039, 0.034, h * 0.4, "timber", 7)
    model.taper(x, y, 0.15 + h * 0.23, 0.1, 0.17, h * 0.21, color, 9)
    model.taper(x, y, 0.15 + h * 0.44, 0.17, 0.114, h * 0.35, color, 9)
    model.taper(x, y, 0.15 + h * 0.79, 0.114, 0.022, h * 0.21, color, 9)


def island(model, count, maximum, record, rng):
    b = model.box
    b(0, 0, -0.035, 1, 1, 0.16, "stone")
    b(0, 0, 0.125, 0.985, 0.985, 0.055, "shell")
    if record:
        lighthouse(model)
    elif count == 1:
        tree(model, -0.13, 0.07, rng.uniform(0.91, 1.43), "pine")
        tree(model, 0.17, -0.085, rng.uniform(0.58, 0.93), rng.choice(["leaf", "sage"]))
    else:
        levels = 1 + int(5 * ((count - 2) / max(maximum - 2, 1)) ** 0.58)
        house(model, levels, rng)
        if levels <= 2 and rng.random() < 0.52:
            tree(model, -0.375, 0.31, 1.25, "pine")
    for x in (-0.45, 0.45):
        model.taper(x, -0.46, 0, 0.035, 0.035, 0.28, "timber", 7)


# Reserve the strip in front of Saturday for two-way boat traffic.
FRONT, BACK, DEPTH = -5.45, 3.85, 2.83


def glass(name, colors):
    """Color the two vertical cut faces by depth without expensive volume sampling."""
    mat = finish(name, colors[0], 0.33)
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    coord = nodes.new("ShaderNodeTexCoord")
    split = nodes.new("ShaderNodeSeparateXYZ")
    ramp = nodes.new("ShaderNodeValToRGB")
    stops = ramp.color_ramp.elements
    stops[0].color = (*rgb(colors[0]), 1)
    stops[1].color = (*rgb(colors[-1]), 1)
    for level, color in zip((0.32, 0.83, 0.975), colors[1:-1]):
        stops.new(level).color = (*rgb(color), 1)
    links.new(coord.outputs["Generated"], split.inputs[0])
    links.new(split.outputs["Z"], ramp.inputs[0])
    shader = nodes.get("Principled BSDF")
    links.new(ramp.outputs[0], shader.inputs["Base Color"])
    links.new(ramp.outputs[0], shader.inputs["Emission Color"])
    shader.inputs["Emission Strength"].default_value = 0.35
    return mat


def reef(n, palette, night):
    """Two irregular ridges around the exposed sides of the seabed."""
    rng = random.Random(501)
    palette["shoal"] = finish("Shallows", "10435c" if night else "16727d")
    palette["shale"] = finish("Shale", "0e263f" if night else "07465a")
    palette["slate"] = finish("Slate", "0e354e" if night else "15596a")
    m = Model()
    for side, length in (("front", n), ("end", BACK - FRONT)):

        def face(u, depth, z):
            if side == "front":
                return (u - n / 2, FRONT - depth, z - DEPTH)
            return (n / 2 + depth, FRONT + u, z - DEPTH)

        for layer in (0, 1):
            steps = math.ceil(length * (1.3 + layer))
            edge = []
            for i in range(steps + 1):
                u = length * i / steps
                h = 0.28 + 0.26 * math.sin(0.87 * u) ** 2 + rng.uniform(0.03, 0.45) - 0.24 * layer
                edge.extend([face(u, 0.018 + 0.035 * layer, 0.035), face(u, 0.012 + 0.025 * layer, h)])
            for i in range(steps):
                k = i * 2
                m.shape(edge[k : k + 4], [(0, 2, 1)], "shale" if layer else "slate")
                m.shape(
                    edge[k : k + 4], [(1, 2, 3)], rng.choice(["slate", "shale"]) if layer else "shoal"
                )
    m.link("Submerged rock shelves", palette)


def ocean(n, palette, night):
    center = (BACK + FRONT) / 2
    palette["deep"] = glass(
        "Underwater section",
        (
            ("05112b", "0b3656", "176687", "3190ab", "8bc4cf")
            if night
            else ("063549", "0a6578", "1aafae", "53c9c8", "acf3e0")
        ),
    )
    base = Model()
    base.box(0, center, -DEPTH, n, BACK - FRONT, DEPTH - 0.04, "deep")
    base.link("Tidal basin", palette, 0.036)
    reef(n, palette, night)
    rng = random.Random(72)
    m = Model()
    # The small change in slope gives real broken reflections of windows and sails.
    nx, ny = n * 7, round((BACK - FRONT) * 7)
    verts, faces = [], []
    for i in range(nx + 1):
        for j in range(ny + 1):
            edge = i in (0, nx) or j in (0, ny)
            x, y = -n / 2 + i / 7, FRONT + j * (BACK - FRONT) / ny
            z = 0 if edge else rng.uniform(-0.008, 0.008) + 0.011 * math.sin(7 * y + 1.8 * x)
            verts.append((x, y, z))
            if i and j:
                k = i * (ny + 1) + j
                faces.extend([(k - ny - 2, k - 1, k), (k - ny - 2, k, k - ny - 1)])
    m.shape(verts, faces, "sea")
    m.link("Lagoon", palette)


def projection(scene, n):
    """Export the camera basis so all vector animation stays in model coordinates."""
    from bpy_extras.object_utils import world_to_camera_view

    width = scene.render.resolution_x
    height = scene.render.resolution_y

    def pixel(co):
        p = world_to_camera_view(scene, scene.camera, Vector(co))
        return Vector((width * p.x, height * (1 - p.y)))

    origin = pixel((0, 0, 0))
    return dict(
        size=[width, height],
        origin=list(origin),
        front=FRONT,
        depth=DEPTH,
        weeks=n,
        axes=[list(pixel(p) - origin) for p in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]],
    )


def boat(m, length):
    scale = length
    hull = [
        (-0.49, -0.11),
        (-0.10, -0.19),
        (0.29, -0.15),
        (0.56, 0),
        (0.29, 0.15),
        (-0.10, 0.19),
        (-0.49, 0.11),
    ]
    m.shape(
        [(scale * x * r, scale * y * r, scale * z) for r, z in ((0.78, 0), (1, 0.165)) for x, y in hull],
        [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)] + [tuple(range(7, 14))],
        "chalk",
    )
    m.box(-0.05 * scale, 0, 0.165 * scale, 0.63 * scale, 0.233 * scale, 0.028 * scale, "deck")
    m.taper(0.08 * scale, 0, 0.17 * scale, 0.02, 0.012, 1.14 * scale, "timber", 6)
    for sign in (-1, 1):
        m.shape(
            [
                (0.08 * scale, 0, 1.24 * scale),
                ((0.08 + sign * 0.4) * scale, 0.09 * scale, 0.33 * scale),
                ((0.08 + sign * 0.04) * scale, 0, 0.31 * scale),
            ],
            [(0, 1, 2)],
            "chalk",
        )


def piers(days, n, palette):
    # Cross one or two empty lots between neighbours, never an occupied tile.
    active = {(i, d) for i, d, c, _ in days if c}
    bridged = set()
    model = Model()
    for i, d in sorted(active):
        for u, v in ((1, 0), (0, 1)):
            for length in (1, 2):
                if (i + (length + 1) * u, d + (length + 1) * v) not in active:
                    continue
                span = {(i + u * k, d + v * k) for k in range(1, length + 1)}
                if span & (bridged | active):
                    continue
                bridged.update(span)
                for k in range(9 * length):
                    offset = 0.5 + (k + 0.5) / 9
                    x, y = i + u * offset - (n - 1) / 2, 3 - d - v * offset
                    model.box(x, y, 0.118, 0.105 if u else 0.31, 0.105 if v else 0.31, 0.04, "deck")
                    if k % 6 == 0:
                        for side in (-0.15, 0.15):
                            model.taper(x + v * side, y + u * side, 0, 0.031, 0.031, 0.245, "timber", 6)
    if bridged:
        model.link("Boardwalks", palette)
    return bridged


def lantern(location, power, radius):
    light = bpy.data.lights.new("Amber", "POINT")
    light.energy = power
    light.color = rgb("ffa34c")
    light.shadow_soft_size = radius
    obj = bpy.data.objects.new("Lamplight", light)
    obj.location = location
    bpy.context.collection.objects.link(obj)


def build(weeks, palette, night):
    n = len(weeks)
    ocean(n, palette, night)
    days = [(i, d, c, stamp) for i, w in enumerate(weeks) for d, c, stamp in w]
    maximum = max(c for _, _, c, _ in days)
    best = next(stamp for _, _, c, stamp in days if c == maximum)
    for i, d, c, stamp in days:
        if not c:
            continue
        m = Model()
        island(m, c, maximum, best == stamp, random.Random(stamp))
        rotated = c > 1 and stamp != best and random.Random(stamp).random() < 0.38
        if not rotated and not any(w == i and r == d + 1 and a for w, r, a, _ in days) and i % 2 == 0:
            m.taper(0.4, -0.455, 0.17, 0.027, 0.021, 0.43, "iron", 8)
            m.taper(0.4, -0.455, 0.6, 0.051, 0.062, 0.097, "bulb", 8)
            m.taper(0.4, -0.455, 0.7, 0.07, 0.011, 0.066, "iron", 8)
            if night:
                lantern((i - (n - 1) / 2 + 0.4, 3 - d - 0.55, 0.69), 3, 0.17)
        if best == stamp and night:
            lantern((i - (n - 1) / 2 + 0.21, 3 - d - 0.31, 4.42), 36, 0.5)
        obj = m.link(f"{stamp} · {c}", palette, 0.013)
        obj.location = (i - (n - 1) / 2, 3 - d, 0)
        if rotated:
            obj.rotation_euler.z = math.pi / 2
    bridges = piers(days, n, palette)
    rng = random.Random(40)
    empty = [
        (i, d) for i, d, c, _ in days if not c and (i, d) not in bridges and 0 < d < 6 and 0 < i < n - 1
    ]
    for k in range(3, n, 8):
        options = [
            (i, d)
            for i, d in empty
            if abs(i - k) <= 2
            and all(not c for w, r, c, _ in days if abs(w - i) <= 1 and abs(r - d) <= 1)
        ]
        if options:
            i, d = rng.choice(options)
            m = Model()
            boat(m, rng.uniform(0.88, 1.26))
            obj = m.link("Sailboat", palette)
            obj.location = (i - (n - 1) / 2, 3 - d, 0.01)
            obj.rotation_euler.z = rng.uniform(-0.6, 0.6)
    ripples = Model()
    for i, d in empty:
        if rng.random() < 0.28:
            ripples.box(i - (n - 1) / 2, 3 - d, 0.02, rng.uniform(0.12, 0.38), 0.036, 0.008, "foam")
    ripples.link("Ripples", palette)
    base = Model()
    base.box(0, -0.8, -DEPTH - 0.13, n + 8, 16, 0.13, "paper")
    floor = base.link("Studio floor", palette)
    floor.is_shadow_catcher = True


def orient(obj, target=(0, 0, 0)):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def studio(scene, n, night):
    camera = bpy.data.cameras.new("Orthographic")
    camera.type = "ORTHO"
    camera.ortho_scale = max(27, n * 0.92 + 6.8)
    obj = bpy.data.objects.new("Camera", camera)
    scene.collection.objects.link(obj)
    obj.location = (53, -85, 69)
    orient(obj, (0, 0, 0.8))
    scene.camera = obj
    scene.world = bpy.data.worlds.new("Sky")
    if bpy.app.version < (5, 0, 0):
        scene.world.use_nodes = True
    sky = scene.world.node_tree.nodes["Background"]
    sky.inputs["Color"].default_value = (*rgb("7897cd" if night else "edf5ff"), 1)
    sky.inputs["Strength"].default_value = 0.68
    light = bpy.data.lights.new("Sun", "SUN")
    light.energy = 1.94 if night else 4.3
    light.angle = 0.34
    light.color = rgb("aacfff" if night else "fff0d4")
    sun = bpy.data.objects.new("Key", light)
    scene.collection.objects.link(sun)
    sun.location = (-29, -12, 52)
    orient(sun)


def main():
    args = argparse.ArgumentParser()
    args.add_argument("calendar", type=Path)
    args.add_argument("output", type=Path)
    args.add_argument("--width", type=int, default=1920)
    args.add_argument("--samples", type=int, default=16)
    args.add_argument("--night", action="store_true")
    args.add_argument("--blend", type=Path)
    opt = args.parse_args(sys.argv[sys.argv.index("--") + 1 :])
    weeks = json.loads(opt.calendar.read_text())["weeks"]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if len(weeks) < 1:
        raise ValueError("calendar cannot be empty")
    scene.cycles.device = "CPU"
    scene.cycles.samples = opt.samples
    scene.cycles.use_denoising = bool(getattr(_cycles, "with_openimagedenoise", False))
    if scene.cycles.use_denoising:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 3
    scene.cycles.sample_clamp_indirect = 3
    scene.render.resolution_x = opt.width
    scene.render.resolution_y = round(opt.width * 0.52)
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.render.film_transparent = True
    scene.render.filepath = str(opt.output.resolve())
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast"
    studio(scene, len(weeks), opt.night)
    build(weeks, palette(opt.night), opt.night)
    # Recenter vertically for calendars with a tall building at the far end.
    bpy.context.view_layer.update()
    camera = scene.camera
    up = camera.rotation_euler.to_matrix().col[1]
    heights = [
        up.dot(obj.matrix_world @ Vector(corner))
        for obj in scene.objects
        if obj.type == "MESH" and not obj.is_shadow_catcher
        for corner in obj.bound_box
    ]
    camera.location += up * ((max(heights) + min(heights)) / 2 - up.dot(camera.location))
    ratio = scene.render.resolution_y / scene.render.resolution_x
    camera.data.ortho_scale = max(camera.data.ortho_scale, (max(heights) - min(heights) + 2.5) / ratio)
    bpy.context.view_layer.update()
    opt.output.with_suffix(".camera.json").write_text(json.dumps(projection(scene, len(weeks))))
    if opt.blend:
        scene.render.filepath = "//" + opt.output.name
        bpy.ops.wm.save_as_mainfile(filepath=str(opt.blend.resolve()), compress=True)
        scene.render.filepath = str(opt.output.resolve())
    bpy.ops.render.render(write_still=True)
    # Same render, encoded for the standalone SVG. PNG remains available for stills.
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 94
    bpy.data.images["Render Result"].save_render(str(opt.output.with_suffix(".webp")), scene=scene)


if __name__ == "__main__":
    main()
