"""Verzi, unità in metri, X est e Z sud. Origine sul sagrato.
Eseguire con trimesh, pillow e le dipendenze del generatore.
python dem.py 44.157304 8.235048 900 14 cache/verzi.npz
python verzi.py cache/verzi.npz
"""

import sys
from pathlib import Path
from collections import defaultdict
from math import sin, cos, pi, hypot
import random
import numpy as np
from PIL import Image, ImageDraw
import trimesh

web = Path(__file__).resolve().parents[1] / "web"
rng = random.Random(1700)
scene = trimesh.Scene()
grid = np.load(sys.argv[1])["h"]
# Alveo semplificato da OpenStreetMap, © contributori OSM (ODbL).
river = [
    (-317, -192),
    (-272, -146),
    (-242, -118),
    (-221, -82),
    (-192, -50),
    (-166, -24),
    (-157, -4),
    (-159, 17),
    (-168, 51),
    (-193, 96),
    (-197, 140),
    (-191, 156),
    (-154, 198),
    (-129, 211),
    (-66, 289),
    (-20, 328),
]
paths = [
    [
        (-120, -130),
        (-63, -49),
        (-35, -16),
        (0, 0),
        (15, 12),
        (37, -20),
        (72, -44),
        (100, -49),
    ],
    [(-104, -98), (-60, -25), (-45, 34), (-25, 86), (-1, 133), (40, 198)],
    [(-45, 34), (15, 12), (30, 28), (45, 39), (130, 90)],
    [(-25, 86), (-85, 126), (-134, 162), (-168, 188), (-231, 230)],
]


def height(x, z):
    u, v = (x + 900) * 255 / 1800, (z + 900) * 255 / 1800
    i, j = np.floor(u).astype(int), np.floor(v).astype(int)
    a, b = u - i, v - j
    raw = (1 - b) * ((1 - a) * grid[j, i] + a * grid[j, i + 1]) + b * (
        (1 - a) * grid[j + 1, i] + a * grid[j + 1, i + 1]
    )
    # Spianata della chiesa, raccordata al rilievo circostante
    blend = np.clip((np.hypot((x + 1) * 0.76, z - 4) - 34) / 45, 0, 1)
    return (raw - 190) * blend * blend * (3 - 2 * blend)


def mesh(name, verts, faces, uv, color, texture=None):
    mat = trimesh.visual.material.PBRMaterial(
        name=name,
        baseColorFactor=[round(255 * (v / 255) ** 2.2) for v in bytes.fromhex(color)]
        + [255],
        baseColorTexture=texture,
        roughnessFactor=0.94,
        metallicFactor=0,
        doubleSided=True,
    )
    visual = trimesh.visual.TextureVisuals(uv=uv, material=mat)
    obj = trimesh.Trimesh(verts, faces, visual=visual, process=False)
    scene.add_geometry(obj, node_name=name, geom_name=name)


# Carta dei suoli, con fasce coltivate e viabilità ipotetica
size = 2048


def pixel(x, z):
    return (round(size * (x + 900) / 1800), round(size * (z + 900) / 1800))


ground = Image.new("RGB", (size, size), "#596342")
draw = ImageDraw.Draw(ground)
for i in range(1100):
    x, z = rng.randrange(size), rng.randrange(size)
    draw.ellipse((x, z, x + 95, z + 59), rng.choice(["#53613e", "#626d43", "#636941"]))
for i in range(110):
    x, z = rng.uniform(-125, 180), rng.uniform(-90, 230)
    draw.polygon(
        [
            pixel(x, z),
            pixel(x + 42, z - 13),
            pixel(x + 48, z + 3),
            pixel(x + 6, z + 16),
        ],
        rng.choice(["#9b9554", "#89874d", "#a79560", "#717842"]),
    )
for path in paths:
    draw.line([pixel(*p) for p in path], "#c4ab80", 4)
draw.line([pixel(*p) for p in river], "#968972", 12)
noise = np.random.default_rng(42).normal(1, 0.078, (size, size, 1))
ground = Image.fromarray(np.clip(np.asarray(ground) * noise, 0, 255).astype("uint8"))
ground.format = "JPEG"
axis = np.unique(
    np.r_[np.arange(-890, 891, 12), np.arange(-320, 335, 4), np.arange(-110, 110, 2)]
)
x, z = np.meshgrid(axis, axis)
n = len(axis)
idx = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
faces = np.vstack(
    [
        np.column_stack([idx, idx + n, idx + 1]),
        np.column_stack([idx + 1, idx + n, idx + n + 1]),
    ]
)
mesh(
    "Valle",
    np.stack([x, height(x, z), z], -1).reshape(-1, 3),
    faces,
    np.stack([(x + 900) / 1800, (900 - z) / 1800], -1).reshape(-1, 2),
    "ffffff",
    ground,
)

palette = {
    "Calce": ("fff1d2", "plaster"),
    "Ocra": ("e6ad76", "plaster"),
    "Rosa": ("d7987c", "plaster2"),
    "Avorio": ("fff6e2", "plaster2"),
    "Pietra": ("cbbda4", "stone"),
    "Coppi": ("efb18a", "roof"),
    "Cotto": ("cc9071", "roof"),
    "Legno": ("764a31", "wood"),
    "Vetro": ("292c2a", None),
    "Persiane": ("405848", None),
    "Sagrato": ("d6c6aa", "cobble"),
    "Oro": ("d7a24c", None),
    "Azzurro": ("425675", None),
    "Acqua": ("527e78", None),
    "Olivo": ("79814e", None),
    "Leccio": ("455b34", None),
    "Chioma": ("62713e", None),
    "Cipresso": ("304529", None),
}
parts = defaultdict(lambda: ([], [], []))


def face(mat, points):
    verts, faces, uv = parts[mat]
    k = len(verts)
    verts.extend(points)
    width, height_uv = np.linalg.norm(np.array(points[1]) - points[0]), np.linalg.norm(
        np.array(points[-1]) - points[0]
    )
    tile = 3 if mat in ["Coppi", "Cotto", "Pietra"] else 5
    uv.extend(
        [
            (0, 0),
            (width / tile, 0),
            (width / tile, height_uv / tile),
            (0, height_uv / tile),
        ][: len(points)]
    )
    faces.append((k, k + 1, k + 2))
    if len(points) == 4:
        faces.append((k, k + 2, k + 3))


class Frame:
    def __init__(self, x, z, angle, y=0):
        self.x, self.z, self.y = x, z, y
        self.c, self.s = cos(angle), sin(angle)

    def __call__(self, x, y, z):
        return (
            self.x + x * self.c - z * self.s,
            self.y + y,
            self.z + x * self.s + z * self.c,
        )

    def box(self, m, x, y, z, w, h, d):
        corners = [
            (x - w / 2, z - d / 2),
            (x - w / 2, z + d / 2),
            (x + w / 2, z + d / 2),
            (x + w / 2, z - d / 2),
        ]
        top = [self(a, y + h, b) for a, b in corners]
        base = [self(a, y, b) for a, b in corners]
        face(m, top)
        for i in range(4):
            face(m, [base[i - 1], base[i], top[i], top[i - 1]])

    def roof(self, w, d, h, rise, m, wall):
        for sign in (-1, 1):
            a = sign * w / 2
            face(
                wall,
                [
                    self(a, h, -sign * d / 2),
                    self(a, h, sign * d / 2),
                    self(a, h + rise, 0),
                ][::-1],
            )
            b = sign * (d / 2 + 0.38)
            edge = w / 2 + 0.38
            face(
                m,
                [
                    self(-edge, h - 0.08, b),
                    self(edge, h - 0.08, b),
                    self(edge, h + rise + 0.12, 0),
                    self(-edge, h + rise + 0.12, 0),
                ][::sign],
            )
            self.box("Legno", 0, h - 0.23, b, 2 * edge, 0.16, 0.13)

    def disk(self, m, x, y, z, r):
        for i in range(24):
            a, b = i * pi / 12, (i + 1) * pi / 12
            face(
                m,
                [
                    self(x, y, z),
                    self(x, y + r * cos(a), z + r * sin(a)),
                    self(x, y + r * cos(b), z + r * sin(b)),
                ],
            )


world = Frame(0, 0, 0)
world.box("Sagrato", 2, -0.18, 5, 24, 0.23, 18)
# Navata e campanile orientati sulle sagome 201939403 e 201941062.
church = Frame(-19, -5, 0.38)
box = church.box
box("Calce", 0, -0.6, 0, 23, 10.6, 10)
box("Pietra", 0, 0, 0, 23.2, 0.72, 10.2)
box("Avorio", 0, 9.5, 0, 23.4, 0.48, 10.4)
church.roof(23, 10, 10, 2.4, "Coppi", "Calce")
for s in (-1, 1):
    for t in [-10.8, -5.4, 0, 5.4, 10.8]:
        box("Avorio", t, 0, s * 5, 0.52, 9.6, 0.38)
    for t in [-8, -2.7, 2.7, 8]:
        box("Avorio", t, 6, s * 5, 1.66, 2.6, 0.2)
        box("Vetro", t, 6.17, s * 5, 1.32, 2.28, 0.25)
        box("Legno", t, 6.17, s * 5, 0.09, 2.28, 0.29)
    box("Avorio", 11.52, 0, s * 4.52, 0.46, 9.7, 0.64)
    box("Pietra", 11.65, 0, s * 1.52, 0.46, 4, 0.4)
box("Legno", 11.6, 0, 0, 0.26, 4, 2.74)
box("Pietra", 11.65, 3.98, 0, 0.6, 0.35, 3.8)
box("Legno", 11.8, 0, 0, 0.12, 4, 0.09)
for m, x, r in [("Avorio", 11.57, 1.25), ("Vetro", 11.60, 1.04)]:
    church.disk(m, x, 8, 0, r)
for i in range(8):
    a = i * pi / 4
    face(
        "Avorio",
        [
            church(11.63, 8, 0),
            church(11.63, 8 + cos(a), sin(a)),
            church(11.63, 8 + cos(a + 0.11), sin(a + 0.11)),
        ],
    )
# Emblema figurativo della Madonna col Bambino
box("Ocra", 11.56, 4.6, 0, 0.14, 2.05, 1.68)
box("Azzurro", 11.62, 4.7, 0, 0.09, 1.84, 1.48)
for z, y, r in [(0, 6, 0.41), (0.31, 5.52, 0.24)]:
    church.disk("Oro", 11.69, y, z, r)
    church.disk("Calce", 11.71, y - 0.07, z, r * 0.66)
    face(
        "Calce",
        [
            church(11.72, y - r * 0.56, z),
            church(11.72, y - r * 2.9, z - r),
            church(11.72, y - r * 2.9, z + r),
        ],
    )
box("Legno", 11.5, 12.4, 0, 0.14, 1.9, 0.13)
box("Legno", 11.5, 13.65, 0, 0.14, 0.12, 1.1)
tower = Frame(-24, -11, 0.38)
tower.box("Ocra", 0, -1, 0, 4.1, 15, 4.1)
for y in [10.5, 13.6, 17.6]:
    tower.box("Avorio", 0, y, 0, 4.6, 0.42, 4.6)
for a in [-1, 1]:
    for b in [-1, 1]:
        tower.box("Calce", 1.55 * a, 14, 1.55 * b, 1, 3.6, 1)
tower.box("Legno", 0, 16.9, 0, 3.8, 0.26, 0.38)
tower.box("Legno", 0, 16.2, 0, 0.24, 0.8, 0.24)
tower.box("Vetro", 0, 15.2, 0, 1, 1.2, 1)
tower.box("Vetro", 0, 15, 0, 1.38, 0.22, 1.38)
for i in range(4):
    corners = [(-2.4, -2.4), (-2.4, 2.4), (2.4, 2.4), (2.4, -2.4)]
    face(
        "Coppi",
        [tower(a, 18, b) for a, b in [corners[i - 1], corners[i]]]
        + [tower(0, 21.8, 0)],
    )
tower.box("Legno", 0, 21, 0, 0.13, 2, 0.13)
tower.box("Legno", 0, 22.5, 0, 1, 0.13, 0.13)

# Gruppi rurali semplificati sulle impronte attuali, altezze ipotetiche.
houses = [
    (-22, 5, 20, 7, 0.38),
    (-27, 9, 10, 5, 0.38),
    (3, -9, 8, 7, 0.25),
    (14, -6, 13, 8, 0.25),
    (24, 17, 14, 8, -0.25),
    (34, 14, 9, 10, -0.49),
    (42, 8, 11, 7, -0.78),
    (43, 22, 14, 8, 0.62),
    (6, 30, 21, 7, 0.09),
    (79, -30, 18, 8, -0.13),
    (94, -28, 11, 10, 0.2),
    (-9, 147, 12, 7, -0.5),
    (-27, 163, 18, 9, -0.35),
    (10, 154, 10, 9, -0.4),
]
for x, z, w, d, angle in houses:
    f = Frame(x, z, angle, height(x, z))
    h = rng.uniform(6, 9)
    wall = rng.choice(["Calce", "Ocra", "Rosa", "Pietra"])
    f.box(wall, 0, -4, 0, w, h + 4, d)
    f.roof(w, d, h, d * 0.22, rng.choice(["Coppi", "Cotto"]), wall)
    f.box("Pietra", -w * 0.27, h, 0, 0.84, 3, 0.8)
    f.box("Cotto", -w * 0.27, h + 3, 0, 1.14, 0.28, 1.1)
    for sign in [-1, 1]:
        side = sign * d / 2
        f.box("Legno", 0, -0.3, side, 1.64, 2.95, 0.15)
        for t in np.linspace(-w / 2 + 1.6, w / 2 - 1.6, int(w / 3)):
            for y in [1.2, h - 2.6]:
                if y < 2 and abs(t) < 1.6:
                    continue
                f.box("Vetro", t, y, side, 0.88, 1.48, 0.14)
                f.box("Avorio", t, y - 0.1, side, 1.18, 0.13, 0.42)
                for s in [-1, 1]:
                    f.box("Persiane", t + s * 0.67, y, side, 0.42, 1.48, 0.19)
        for t in [-1.6, 1.6]:
            f.box("Vetro", sign * w / 2, h - 2.6, t, 0.13, 1.44, 0.94)


def ribbon(path, width, mat):
    previous = None
    for (x, z), (u, v) in zip(path, path[1:]):
        length = hypot(u - x, v - z)
        for t in np.linspace(0, 1, int(length) + 1):
            pair = []
            for s in [-width / 2, width / 2]:
                a = x + (u - x) * t + s * (z - v) / length
                b = z + (v - z) * t + s * (u - x) / length
                pair.append((a, height(a, b) + 0.13, b))
            if previous:
                face(mat, [*previous, *pair[::-1]])
            previous = pair


ribbon(river, 5, "Acqua")
for p in paths:
    ribbon(p, 2.55, "Sagrato")
for z in [48, 57, 66, 75]:
    for x in range(-23, 78, 3):
        b = z - 0.17 * x
        world.box("Pietra", x, height(x, b) - 1, b, 3.1, 1.78, 0.74)

# Chiome irregolari con tronchi, distribuite fuori dal costruito
ico = trimesh.creation.icosphere(subdivisions=0)


def crown(x, y, z, r, h, m):
    verts, faces, uv = parts[m]
    k = len(verts)
    offset = ico.vertices * [r, h, r]
    if hypot(x, z) < 160:
        offset = offset * np.array([rng.uniform(0.74, 1.25) for _ in offset])[:, None]
    verts.extend(offset + [x, y, z])
    faces.extend(ico.faces + k)
    uv.extend([(0, 0)] * len(ico.vertices))


def tree(x, z, r, kind):
    y = height(x, z)
    world.box("Legno", x, y - 0.5, z, 0.13 * r, 2 * r, 0.13 * r)
    if kind == "Cipresso":
        crown(x, y + 2.9 * r, z, 0.67 * r, 2.8 * r, kind)
    else:
        if hypot(x, z) < 155:
            for a in range(11):
                radius = rng.uniform(0.39, 0.8) * r
                crown(
                    x + 0.66 * r * cos(a * 2),
                    y + r * rng.uniform(1.35, 2.25),
                    z + 0.66 * r * sin(a * 2),
                    radius,
                    radius,
                    kind,
                )
        else:
            crown(x, y + r * 1.65, z, r, r, kind)


for _ in range(7600):
    x, z = rng.uniform(-540, 540), rng.uniform(-540, 540)
    if -48 < x < 62 and -20 < z < 43:
        continue
    if any(
        abs(x - a) < w * 0.6 + 4 and abs(z - b) < d * 0.7 + 4
        for a, b, w, d, _ in houses
    ):
        continue
    if ground.getpixel(pixel(x, z))[0] > 120:
        continue
    tree(x, z, rng.uniform(1.8, 4.2), rng.choice(["Leccio", "Chioma", "Olivo"]))
for z in [44, 53, 62, 71]:
    for x in range(-21, 72, 8):
        tree(x, z - 0.17 * x, 1.7, "Olivo")
for x, z in [(-37, -6), (-39, 2), (-31, 20), (14, -16), (19, -14)]:
    tree(x, z, 1.84, "Cipresso")
for name, (verts, faces, uv) in parts.items():
    color, key = palette[name]
    tex = None
    if key:
        tex = Image.open(web / "tex" / f"{key}_diff.webp").convert("RGB")
        tex.thumbnail((512, 512))
        if key.startswith("plaster"):
            tex = Image.blend(tex, Image.new("RGB", tex.size, "#fff9ed"), 0.74)
        if key == "roof":
            tex = tex.point(lambda v: min(255, v * 1.52))
        tex.format = "JPEG"
    mesh(name, verts, faces, uv, color, tex)
scene.export(str(web / "data/verzi.glb"), include_normals=False)
