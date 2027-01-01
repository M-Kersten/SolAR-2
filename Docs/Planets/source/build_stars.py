"""The stars above the meadow on Earth, as small squares that turn around the Pole Star, and where the evening sky is.
   /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_stars.py -- OUT [launch]
With launch: the stars above the rocket of Sputnik, in the minute that it left.
Writes OUT/Stars.fbx. Each star is a square on a ball of 1 m around the eyes. First UV map: the place in the square. Second: how bright it
is, and how warm its colour is. x = right, y = ahead, z = up. Ahead is AHEAD degrees from north."""
import math
import sys

import numpy as np

AHEAD = 310.  # Northwest
LATITUDE, LONGITUDE = 45.9, 8.5  # In the foothills of the Alps
UTC = 17 + 40 / 60  # 18:40 on the clock of the farm
JULIAN = 2436123.5 + UTC / 24  # 12 October 1957
if "launch" in sys.argv:  # The steppe near Tyuratam, 4 October 1957. Ahead is where the rocket went
    AHEAD, LATITUDE, LONGITUDE = 37., 45.92, 63.342
    UTC = 19 + 28 / 60 + 34 / 3600
    JULIAN = 2436115.5 + UTC / 24

# Right ascension in hours, declination in degrees, magnitude, colour (B-V)
BRIGHT = """
2.53 89.26 1.98 .6|14.85 74.16 2.08 1.47|15.35 71.83 3.05 .05|16.77 82.04 4.2 .9|17.54 86.59 4.35 .0|15.73 77.79 4.3 .0|16.29 75.76 4.95 .4
11.06 61.75 1.79 1.07|11.03 56.38 2.37 .0|11.90 53.69 2.44 .0|12.26 57.03 3.31 .1|12.90 55.96 1.77 .0|13.40 54.93 2.27 .0|13.79 49.31 1.86 -.1
14.26 19.18 -.05 1.23|14.75 27.07 2.4 1.0|14.53 38.31 3.0 .2|15.03 40.39 3.5 .95|15.26 33.31 3.5 .95|13.91 18.40 2.7 .6|15.58 26.71 2.23 .0
18.62 38.78 .03 .0|18.83 33.36 3.5 .0|18.98 32.69 3.25 .0|18.75 37.60 4.3 .2|18.91 36.90 4.3 1.6|20.69 45.28 1.25 .1|20.37 40.26 2.2 .65|19.75 45.13 2.87 .0|20.77 33.97 2.48 1.0|19.51 27.96 3.05 1.1|21.22 30.23 3.2 1.0
19.85 8.87 .77 .22|19.77 10.61 2.72 1.5|19.92 6.41 3.7 .85|19.09 13.86 2.99 .0|19.42 3.11 3.36 .3|20.19 -.82 3.2 -.1
.68 56.54 2.24 1.17|.15 59.15 2.28 .34|.95 60.72 2.47 -.1|1.43 60.24 2.68 .13|1.91 63.67 3.35 -.1|21.31 62.59 2.45 .22|21.48 70.56 3.2 -.2|23.66 77.63 3.2 1.0|22.18 58.20 3.4 1.5|22.83 66.20 3.5 1.05
17.94 51.49 2.24 1.52|17.51 52.30 2.79 .95|17.15 65.71 3.17 -.1|19.21 67.66 3.07 1.0|16.40 61.51 2.73 .9|15.42 58.97 3.29 1.2|14.07 64.38 3.67 -.05|12.56 69.79 3.85 -.1|11.52 69.33 3.8 1.6
17.24 14.39 3.1 1.4|16.50 21.49 2.77 .95|16.69 31.60 2.81 .65|17.00 30.93 3.92 .0|17.25 36.81 3.16 1.4|16.71 38.92 3.5 .9|17.66 46.01 3.8 -.2|17.25 24.84 3.1 .1|17.94 37.25 3.86 1.35
17.58 12.56 2.08 .15|17.72 4.57 2.77 1.17|17.17 -15.72 2.43 .06|16.24 -3.69 2.74 1.6|16.62 -10.57 2.56 .0|15.74 6.43 2.65 1.17|16.31 -4.69 3.24 .97
.14 29.09 2.06 -.1|23.06 15.21 2.49 -.04|23.08 28.08 2.42 1.67|.22 15.18 2.83 -.2|21.74 9.88 2.39 1.5|22.72 30.22 2.94 .86|1.16 35.62 2.05 1.57|2.06 42.33 2.1 1.37|3.41 49.86 1.8 .5|3.14 40.96 2.12 -.05|3.08 53.51 2.93 .7|3.96 40.01 2.89 -.2|3.72 47.79 3.0 -.1
5.28 46.00 .08 .8|5.99 44.95 1.9 .03|2.12 23.46 2.0 1.15|1.91 20.81 2.64 .13|12.69 -1.45 2.74 .36|13.04 10.96 2.83 .94|12.93 38.32 2.9 -.1|13.03 17.53 4.3 .45
"""


def direction(hours, declination, julian=JULIAN):
    """Where a star stands, as right, ahead, up."""
    turned = (280.46061837 + 360.98564736629 * (julian - 2451545.) + LONGITUDE) % 360
    angle, d, lat = np.radians(turned - np.asarray(hours) * 15), np.radians(declination), math.radians(LATITUDE)
    east, north = -np.cos(d) * np.sin(angle), np.sin(d) * math.cos(lat) - np.cos(d) * np.cos(angle) * math.sin(lat)
    up = np.sin(d) * math.sin(lat) + np.cos(d) * np.cos(angle) * math.cos(lat)
    a = math.radians(AHEAD)
    return np.stack([east * math.cos(a) - north * math.sin(a), east * math.sin(a) + north * math.cos(a), up], -1)


def sun(julian=JULIAN):
    n = julian - 2451545.
    mean, far = math.radians(357.528 + .9856003 * n), 280.460 + .9856474 * n
    along, tilt = math.radians(far + 1.915 * math.sin(mean) + .020 * math.sin(2 * mean)), math.radians(23.44)
    return direction(math.degrees(math.atan2(math.cos(tilt) * math.sin(along), math.cos(along))) / 15, math.degrees(math.asin(math.sin(tilt) * math.sin(along))), julian)


def angles(d):
    return math.degrees(math.atan2(d[0], d[1])), math.degrees(math.asin(d[2]))


def stars():
    known = np.array([[float(v) for v in star.split()] for star in BRIGHT.replace("\n", "|").split("|") if star.strip()])
    r = np.random.default_rng(1957)
    count = 1500  # The faint ones are made up. There are more of them the fainter they are
    faint = np.stack([r.uniform(0, 24, count), np.degrees(np.arcsin(r.uniform(-.6, 1, count))), 3.6 + 2.1 * r.random(count) ** .5, r.uniform(-.1, 1.3, count)], -1)
    return np.vstack([known, faint])


def main():
    import bpy
    out = sys.argv[sys.argv.index("--") + 1]
    every = stars()
    where = direction(every[:, 0], every[:, 1])
    bright = np.clip(10 ** (-.4 * (every[:, 2] - 1.) * .62), .05, 1.6)
    size = np.radians(.15 + .17 * np.clip(bright, 0, 1.4))  # From the middle to the edge, with its glow
    right = np.cross(where, [0, 0, 1.])
    right /= np.linalg.norm(right, axis=1)[:, None]
    above = np.cross(right, where)
    corner = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)
    points = where[:, None] + size[:, None, None] * (corner[None, :, :1] * right[:, None] + corner[None, :, 1:] * above[:, None])
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mesh = bpy.data.meshes.new("Stars")
    n = len(every)
    mesh.from_pydata(points.reshape(-1, 3).tolist(), [], np.arange(n * 4).reshape(-1, 4).tolist())
    for name, values in (("Square", np.tile(corner * .5 + .5, (n, 1))), ("Light", np.repeat(np.stack([bright / 2, np.clip(every[:, 3] * .5 + .25, 0, 1)], -1), 4, 0))):
        mesh.uv_layers.new(name=name).data.foreach_set("uv", values.astype(np.float32).ravel())
    # One extra square, straight ahead, for whatever moves between the stars
    dot, half = bpy.data.meshes.new("Dot"), math.radians(.42)
    dot.from_pydata([(x * half, 1, z * half) for x, z in corner.tolist()], [], [(0, 1, 2, 3)])
    dot.uv_layers.new(name="Square").data.foreach_set("uv", (corner * .5 + .5).astype(np.float32).ravel())
    dot.uv_layers.new(name="Light").data.foreach_set("uv", np.tile([.5, .45], (4, 1)).astype(np.float32).ravel())
    for name, shape in (("Stars", mesh), ("Dot", dot)):
        made = bpy.data.objects.new(name, shape)
        bpy.context.scene.collection.objects.link(made)
        made.select_set(True)
    bpy.ops.export_scene.fbx(filepath=out + "/Stars.fbx", use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_UNITS", bake_space_transform=True, axis_forward="-Z", axis_up="Y")
    print("[stars]", n, "pole", angles(direction(0, 90)))


if __name__ == "__main__":
    if "--" in sys.argv:
        main()
    else:
        print("sun at 18:40", angles(sun()), " 96 minutes later", angles(sun(JULIAN + 96 / 1440)))
        for name, h, d in (("Pole Star", 2.53, 89.26), ("Dubhe", 11.06, 61.75), ("Alkaid", 13.79, 49.31), ("Arcturus", 14.26, 19.18), ("Vega", 18.62, 38.78), ("Deneb", 20.69, 45.28), ("Altair", 19.85, 8.87), ("Capella", 5.28, 46.0)):
            print(f"{name:10} yaw {angles(direction(h, d))[0]:6.1f} up {angles(direction(h, d))[1]:5.1f}   later {angles(direction(h, d, JULIAN + 96 / 1440))[0]:6.1f} {angles(direction(h, d, JULIAN + 96 / 1440))[1]:5.1f}")
        # A pass of Sputnik that goes to the northeast, 65 degrees to the equator
        print("heading of the orbit", math.degrees(math.asin(math.cos(math.radians(65)) / math.cos(math.radians(LATITUDE)))))
