"""The ground close to the player, as it is and not as a sheet with a picture of cracks: a net of triangles that follows its relief.
   clang++ -O3 -std=c++17 net.cpp -o WORK/net
   python3 build_ground.py WORK [STOP...]
WORK has stones and rocks from the other scripts. It writes WORK/near_STOP.npz for every stop, WORK/drifts.npz, and WORK/heights.npy.
build_unity.py makes the shapes of them. A picture from straight above fits on everything that only goes up or down, so these shapes
need no new picture. Three things are in it:
- The relief of gale.py, but deeper: seen from one and a half metres high, the true one is half a pixel for two eyes.
- Sand that the wind blew against everything that stands there, with a tail behind it. It is not in the picture, so every point of
  the ground says how much sand lies on it, and how much more light falls there than on the ground in the picture.
- Where the painted pebbles lie. They were thrown with dice that always fall the same way (pebbles() in build_gale.py)."""
import math
import os
import subprocess
import sys

import numpy as np

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import gale  # noqa: E402

WORK = sys.argv[1]
STEP = .01            # Metres between the points of the grid that the net is made from
EYES = 1.36           # Above the ground
LEAST = .0025         # The net is nowhere closer to the ground than this, in metres
# How much deeper the relief is, and how far the net may be off, in degrees as the player sees it
NETS = {"base": (1.6, .3), "stream": (1.6, .2), "downstream": (1.6, .2), "lake": (1.6, .35), "parachute": (1.6, .35), "iron": (1.6, .2), "devil": (2.5, .25), "lookout": (1.7, .3)}
WIND = math.radians(33.5)  # Where the ripples of sand go to
SUN = np.array([math.sin(math.radians(gale.SUN[0])) * math.cos(math.radians(gale.SUN[1])), math.cos(math.radians(gale.SUN[0])) * math.cos(math.radians(gale.SUN[1])), math.sin(math.radians(gale.SUN[1]))])
FROM_SKY = .21        # The part of the light on flat ground that comes from the sky
PEBBLE = .6           # Degrees. What looks smaller stays only painted
COVERED = .035        # Metres of sand that hide the picture under it


def blur(z, reach):
    """The mean of a square around every point, twice."""
    for _ in range(2):
        for axis in (0, 1):
            wide = [(reach + 1, reach) if a == axis else (0, 0) for a in (0, 1)]
            total = np.cumsum(np.pad(z, wide, mode="edge"), axis)
            z = (np.take(total, range(2 * reach + 1, total.shape[axis]), axis) - np.take(total, range(0, total.shape[axis] - 2 * reach - 1), axis)) / (2 * reach + 1)
    return z


def in_rows(land, xs, ys):
    """Heights of a large grid, not all at once."""
    return np.vstack([land(*np.meshgrid(xs, part)) for part in np.array_split(ys, max(1, len(ys) // 100))]).astype(np.float32)


# --- Sand ----------------------------------------------------------------------------------------------------------------
def standing(stop):
    """What the wind blows sand against: x, y, half its width, and how high the sand lies."""
    out = []
    if stop == "base":
        x, y = -2.81, 2.91
        out += [(x + .70, y + .38, .42, .16), (x + .30, y - .60, .17, .10), (x, y, .05, .10), (.02, .92, .25, .12)]
    if stop == "iron":
        out += [(*gale.IRON, .95, .24)]
    if stop in ("stream", "downstream", "lake"):
        x, y = gale.spot(stop, *gale.ROVER)
        a = math.radians(gale.PLACES[stop][2] + 79)  # The way its back goes: its face goes to the stones
        for side, ahead in ((-1.02, 1.02), (-1.08, .04), (-1.02, -.93), (1.02, 1.02), (1.08, .04), (1.02, -.93)):
            out.append((x + side * math.cos(a) + ahead * math.sin(a), y - side * math.sin(a) + ahead * math.cos(a), .16, .10))
    for turn, away, size, *_ in gale.FRONT[stop]:
        out.append((*gale.spot(stop, turn, away), size * .82, .10 + .13 * size))
    r = gale.rocks()
    sx, sy, _ = gale.PLACES[stop]
    here = (np.hypot(r[:, 0] - sx, r[:, 1] - sy) < 6) & (r[:, 3] > .24) & ((r[:, 2] > 12) == (stop == "lookout"))
    return out + [(x, y, s * .8, .04 + .10 * s) for x, y, s in r[here][:, [0, 1, 3]]]


def drift(px, py, x, y, half, high):
    """Sand against one thing: a ring all around it, and behind it a tail where the wind is weak."""
    dx, dy = px - x, py - y
    aside, along = dx * math.cos(WIND) - dy * math.sin(WIND), dx * math.sin(WIND) + dy * math.cos(WIND)
    out = np.maximum(0, np.hypot(aside, along) - half)
    ragged = 1 + .45 * gale.fbm_near(px, py, .45, 3, seed=77)
    # Against the wind it lies high and close, aside it is blown away
    lee = along / np.maximum(np.hypot(aside, along), 1e-3)
    ring = high * (.62 + .38 * np.abs(lee)) * np.clip(1 - out / (high * 3.2) * ragged, 0, 1) ** 1.5
    past = np.clip((along - half * .5) / (half * 3.2), 0, 1)
    tail = high * 1.05 * (1 - past) ** 1.2 * np.clip(1 - np.abs(aside) / (half * 1.1 * (1 - .8 * past) + .04) * ragged, 0, 1) ** .8 * (along > half * .5)
    return np.maximum(ring, tail)


def sand_at(px, py, things):
    more = np.zeros(px.shape, np.float32)
    for x, y, half, high in things:
        reach = half * 4.5 + high * 5 + .2
        near = (np.abs(px - x) < reach) & (np.abs(py - y) < reach)
        rows, columns = np.nonzero(near.any(1))[0], np.nonzero(near.any(0))[0]
        if len(rows) and len(columns):
            part = np.s_[rows[0]:rows[-1] + 1, columns[0]:columns[-1] + 1]
            more[part] = np.maximum(more[part], drift(px[part], py[part], x, y, half, high))
    return more


def light(z, step):
    """The light on a ground, where 1 is flat ground."""
    gy, gx = np.gradient(z, step)
    long = np.sqrt(gx * gx + gy * gy + 1)
    return FROM_SKY + (1 - FROM_SKY) * np.maximum(0, (SUN[2] - gx * SUN[0] - gy * SUN[1]) / long) / SUN[2]


def shade(ground, more, step):
    """How much of the picture is hidden under sand, and the light on that sand divided by what the picture has."""
    cover = np.clip(more / COVERED, 0, 1)
    smooth = blur(ground, max(1, round(.06 / step)))
    return cover, 1 + (np.clip(light(smooth + more, step), .5, 1.8) - 1) * cover


# --- Nets ----------------------------------------------------------------------------------------------------------------
def net(z, off, every, points=None):
    """Points (column, row) and triangles, from net.cpp."""
    files = [f"{WORK}/{name}.tmp" for name in ("height", "off", "net", "points")]
    z.astype("<f4").tofile(files[0])
    off.astype("<f4").tofile(files[1])
    command = [f"{WORK}/net", files[0], files[1], str(len(z)), str(every), files[2]]
    if points is not None:
        np.asarray(points, "<i4").tofile(files[3])
        command.append(files[3])
    print("   ", subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip(), flush=True)
    raw = np.fromfile(files[2], "<i4")
    for file in files:
        if os.path.exists(file):
            os.remove(file)
    many = raw[0]
    return raw[2:2 + 2 * many].reshape(-1, 2), raw[2 + 2 * many:].reshape(-1, 3)


def pick(grid, at):
    """The numbers of a grid between its points."""
    i, j = np.clip(at.astype(int), 0, np.array(grid.shape)[::-1] - 2).T
    u, v = at[:, 0] - i, at[:, 1] - j
    return (grid[j, i] * (1 - u) + grid[j, i + 1] * u) * (1 - v) + (grid[j + 1, i] * (1 - u) + grid[j + 1, i + 1] * u) * v


def pebbles(stop, ground, cover, cx, cy, wide):
    """The painted pebbles that are large enough to be a shape. The same dice as in build_gale.py: x, y, z, size, shape, and how it is turned."""
    rng = np.random.default_rng(int(abs(cx * 7 + cy * 13)) + 3)
    count = 15000
    x, y = cx + rng.random(count) * wide, cy + rng.random(count) * wide
    if stop == "lookout":
        sand = gale.cap_detail(x, y)[1]
        gravel, mud = 0 * sand, 0 * sand
    else:
        gravel, mud, sand = (v[0] for v in gale.height(x[None], y[None])[1:])
    out = []
    for i in range(count):
        bed = gravel[i] > .5
        if not bed and rng.random() > (.03 if mud[i] > .5 else .16):
            continue
        s = min(.045, .007 * (1 - rng.random()) ** -.62)
        shape = int(rng.integers(5, 9)) if bed else int(rng.integers(0, 5))
        rng.integers(5)
        out.append((x[i], y[i], 0, s, shape, rng.normal(0, .3), rng.normal(0, .3), rng.uniform(0, 6.3)))
    out = np.array(out)
    at = (out[:, :2] - [cx, cy]) / STEP
    out[:, 2] = pick(ground, at) + out[:, 3] * .2
    sx, sy, _ = gale.PLACES[stop]
    away = np.sqrt((out[:, 0] - sx) ** 2 + (out[:, 1] - sy) ** 2 + EYES ** 2)
    keep = (np.degrees(2 * out[:, 3] / away) > PEBBLE) & (pick(cover, at) < .5) & np.isfinite(out[:, 2])
    print(f"    {len(out)} pebbles, {keep.sum()} with a shape", flush=True)
    return out[keep]


def save(stop, ground, cover, bright, cx, cy, off, every, wide, lift):
    """lift: how much higher the ground is here than where it was painted. The rocks go along, or what is painted black under them shows."""
    p, f = net(ground, off, every)
    r, c = p[:, 1], p[:, 0]
    np.savez_compressed(f"{WORK}/near_{stop}.npz", p=np.stack([cx + c * STEP, cy + r * STEP, ground[r, c]], -1).astype(np.float32), f=f, sand=np.stack([cover[r, c], bright[r, c]], -1).astype(np.float32),
                        pebbles=pebbles(stop, ground, cover, cx, cy, wide), level=blur(ground, 7)[::5, ::5].astype(np.float32), lift=blur(lift, 4)[::5, ::5].astype(np.float32), corner=(cx, cy, STEP * 5))
    print(f"{stop}: {len(f)} triangles", flush=True)


def near(stop, table):
    """14 x 14 m around a stop on the ground."""
    deeper, angle = NETS[stop]
    cx, cy = gale.corner(stop)
    many = round(gale.PATCH / STEP) + 1
    xs, ys = cx + np.arange(many) * STEP, cy + np.arange(many) * STEP
    z, smooth = in_rows(lambda x, y: gale.height(x, y)[0], xs, ys), in_rows(lambda x, y: gale.height(x, y, False)[0], xs, ys)
    px, py = np.meshgrid(xs, ys)
    small, painted = z - smooth, z
    z = z + (deeper - 1) * (small - blur(small, 20))  # Deeper, but as high as before: things already stand on it
    edge = np.minimum.reduce([px - cx, py - cy, cx + gale.PATCH - px, cy + gale.PATCH - py])
    level = gale.coarse(px, py, table)
    inside = gale.smooth(0, 1.6, edge)
    ground = (level + (z - level) * inside).astype(np.float32)
    more = sand_at(px, py, standing(stop)) * inside
    cover, bright = shade(ground, more, STEP)
    sx, sy, _ = gale.PLACES[stop]
    away = np.sqrt((px - sx) ** 2 + (py - sy) ** 2 + EYES ** 2)
    off = np.maximum(LEAST, np.radians(angle) * away) / (1 + .6 * (more > .004))
    save(stop, (ground + more).astype(np.float32), cover, bright, cx, cy, off, round(1 / STEP), gale.PATCH, ground - painted)


# --- The high rock ---------------------------------------------------------------------------------------------------------
TURNS, ROWS = 1200, 1201  # As many as in the tower of build_gale.py, so its skin fits


FRONT_EDGE = 78       # Degrees to both sides of where the player looks: there the edge broke off in straight pieces


def broken_edge(points):
    """The painted rock has deep gullies in its wall. From above, the ends of the ribs in between look like pointed heaps of sand that hide the
    edge. Where the player looks over it they are gone: the edge lies as far back as the gullies, in straight pieces with a corner in between,
    like the slabs that broke off there. Lower down the wall comes out again as it was, so from the top you see how far down it goes."""
    sx, sy, way = gale.PLACES["lookout"]
    rim = points[180, :, :2]
    dx, dy = rim[:, 0] - sx, rim[:, 1] - sy
    aside, away = (np.degrees(np.arctan2(dx, dy)) - way + 180) % 360 - 180, np.hypot(dx, dy)
    turns = np.linspace(-FRONT_EDGE - 12, FRONT_EDGE + 12, 721)
    # The nearest point of the edge in every direction, and then the nearest around that
    first = np.array([away[np.abs(aside - t) < .4].min(initial=99) for t in turns])
    near = np.array([first[np.abs(turns - t) < 7].min() for t in turns])
    chance, corners = np.random.default_rng(6), [turns[0]]
    while corners[-1] < turns[-1]:
        corners.append(corners[-1] + chance.uniform(6, 21))
    out = np.interp(corners, turns, near) * (1 - chance.uniform(0, .075, len(corners)))
    x, y = out * np.sin(np.radians(corners)), out * np.cos(np.radians(corners))  # Straight from corner to corner
    many = np.linspace(0, len(corners) - 1, 4000)
    lx, ly = np.interp(many, np.arange(len(corners)), x), np.interp(many, np.arange(len(corners)), y)
    edge = np.interp(aside, np.degrees(np.arctan2(lx, ly)), np.hypot(lx, ly))
    edge = edge * (1 + .012 * gale.fbm_near(aside / 3, 0 * aside, 1.3, 3, seed=5))
    share = np.where(np.minimum(edge, away) < away, 1 - edge / np.maximum(away, .1), 0) * gale.smooth(FRONT_EDGE, FRONT_EDGE - 14, np.abs(aside))
    low = points[180, :, 2] - points[180:, :, 2]
    for row in range(180, len(points)):
        back = share * gale.smooth(6.5, .2, low[row - 180])
        points[row, :, 0] -= dx * back
        points[row, :, 1] -= dy * back
    shown = np.abs(aside) < 40
    print(f"lookout: the edge ahead is {np.hypot(points[180, shown, 0] - sx, points[180, shown, 1] - sy).min():.2f} to {np.hypot(points[180, shown, 0] - sx, points[180, shown, 1] - sy).max():.2f} m away, it was {away[shown].min():.2f} to {away[shown].max():.2f}")
    return points


def tower():
    """The wall and the top meet in points of their own, close together where the player sees the edge from nearby."""
    points = broken_edge(gale.butte(*gale.LOOKOUT, TURNS, ROWS))
    sx, sy, way = gale.PLACES["lookout"]
    rim = points[180]
    aside = (np.degrees(np.arctan2(rim[:, 0] - sx, rim[:, 1] - sy)) - way + 180) % 360 - 180
    away = np.hypot(rim[:, 0] - sx, rim[:, 1] - sy)
    close = (np.abs(aside) < 100) & (away < 9.5)
    columns, last = [], -99
    for c in range(TURNS):
        if c - last >= (3 if close[c] else 8):
            columns.append(c)
            last = c
    columns = np.array(columns)
    rows = np.unique(np.concatenate([180 + np.array([0, 6, 14, 24, 36, 52, 72, 98, 130, 170]), np.linspace(400, 816, 9), np.linspace(816, 1200, 7)]).round().astype(int))
    p, n = points[rows][:, columns], len(columns)
    i, j = np.meshgrid(np.arange(len(rows) - 1), np.arange(n), indexing="ij")
    k = (j + 1) % n
    q = np.stack([i * n + j, (i + 1) * n + j, (i + 1) * n + k, i * n + k], -1).reshape(-1, 4)
    v, u = 1 - rows / (ROWS - 1), np.append(columns, TURNS) / TURNS
    uv = np.stack([np.stack([u[j], v[i]], -1), np.stack([u[j], v[i + 1]], -1), np.stack([u[j + 1], v[i + 1]], -1), np.stack([u[j + 1], v[i]], -1)], 2).reshape(-1, 4, 2)
    f = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    skin = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]]).reshape(-1, 2)
    return p, f, skin


def rasterize(points, faces, z, corner, step):
    """Puts the height of every triangle in a grid."""
    a, b, c = (points[faces[:, k]] for k in range(3))
    turn = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    low = np.ceil((np.minimum(np.minimum(a, b), c)[:, :2] - corner) / step).astype(int)
    high = np.floor((np.maximum(np.maximum(a, b), c)[:, :2] - corner) / step).astype(int)
    for t in np.nonzero((high >= low).all(1) & (np.abs(turn) > 1e-9))[0]:
        x0, y0, x1, y1 = max(low[t, 0], 0), max(low[t, 1], 0), min(high[t, 0], z.shape[1] - 1), min(high[t, 1], z.shape[0] - 1)
        if x1 < x0 or y1 < y0:
            continue
        x, y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
        px, py = corner[0] + x * step - a[t, 0], corner[1] + y * step - a[t, 1]
        u = (px * (c[t, 1] - a[t, 1]) - (c[t, 0] - a[t, 0]) * py) / turn[t]
        v = ((b[t, 0] - a[t, 0]) * py - px * (b[t, 1] - a[t, 1])) / turn[t]
        on = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z[y[on], x[on]] = (a[t, 2] + u * (b[t, 2] - a[t, 2]) + v * (c[t, 2] - a[t, 2]))[on]


def lookout():
    """The top: slabs with real steps, that break off at the edge."""
    deeper, angle = NETS["lookout"]
    wall, faces, skin = tower()
    cx, cy = gale.corner("lookout")
    wide = gale.WIDE["lookout"]
    many = round(wide / STEP) + 1
    whole = gale.butte(*gale.LOOKOUT, TURNS, ROWS)[:181:4, ::4]
    r, c = whole.shape[:2]
    i, j = np.meshgrid(np.arange(r - 1), np.arange(c), indexing="ij")
    k = (j + 1) % c
    q = np.stack([i * c + j, (i + 1) * c + j, (i + 1) * c + k, i * c + k], -1).reshape(-1, 4)
    ground = np.full((many, many), np.nan, np.float32)
    rasterize(whole.reshape(-1, 3), np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]), ground, (cx, cy), STEP)
    xs, ys = cx + np.arange(many) * STEP, cy + np.arange(many) * STEP
    px, py = np.meshgrid(xs, ys)
    # How far a place is from the edge, from the points of the edge itself
    rim = wall[0]
    from PIL import Image, ImageDraw
    mask = Image.new("L", (many, many))
    ImageDraw.Draw(mask).polygon([tuple(q) for q in ((rim[:, :2] - [cx, cy]) / STEP)], fill=1)
    inside = np.asarray(mask).astype(np.float32)
    room = np.zeros_like(inside)
    for reach in (4, 8, 16, 32):  # A rough distance: how much of the squares around it is still rock
        room += np.clip(blur(inside, reach) * 2 - 1, 0, 1) / 4
    ground = np.where(np.isfinite(ground), ground, np.nanmin(ground))
    detail = in_rows(lambda x, y: gale.cap_detail(x, y)[0], xs, ys)
    level = blur(ground, 6)
    ground = level + detail + (deeper - 1) * (detail - blur(detail, 20)) * gale.smooth(.05, .35, room)
    more = sand_at(px, py, standing("lookout"))
    cover, bright = shade(ground, more, STEP)
    ground = (ground + more).astype(np.float32)
    # The points of the edge lie on the grid, nearly. Afterwards they get their true place
    at = np.unique(((rim[:, :2] - [cx, cy]) / STEP).round().astype(int), axis=0)
    height = pick(ground, (rim[:, :2] - [cx, cy]) / STEP)
    sx, sy, _ = gale.PLACES["lookout"]
    off = np.maximum(LEAST, np.radians(angle) * np.sqrt((px - sx) ** 2 + (py - sy) ** 2 + EYES ** 2))
    off[blur(inside, 7) < .985] = 1e6
    print("lookout: the net")
    p, f = net(ground, off, 100, at)
    keep = np.asarray(mask)[tuple(p[f].mean(1).round().astype(int)[:, ::-1].T)] > 0
    f = f[keep]
    place = np.stack([cx + p[:, 0] * STEP, cy + p[:, 1] * STEP, ground[p[:, 1], p[:, 0]]], -1)
    fromrim = np.hypot(place[:, None, 0] - rim[None, :, 0], place[:, None, 1] - rim[None, :, 1]) if len(place) * len(rim) < 4e7 else None
    who = np.array([np.argmin(np.hypot(rim[:, 0] - q[0], rim[:, 1] - q[1])) for q in place]) if fromrim is None else fromrim.argmin(1)
    near_ = np.hypot(place[:, 0] - rim[who, 0], place[:, 1] - rim[who, 1]) < STEP * .8
    place[near_, :2] = rim[who[near_], :2]
    place[near_, 2] = height[who[near_]]
    # The top of the wall comes along with it
    old = wall[0, :, 2].copy()
    for row in range(len(wall)):
        wall[row, :, 2] += (height - old) * np.clip((wall[row, :, 2] - old + 5) / 5, 0, 1)
    r, c = p[:, 1], p[:, 0]
    np.savez_compressed(f"{WORK}/near_lookout.npz", p=place.astype(np.float32), f=f, sand=np.stack([cover[r, c], bright[r, c]], -1).astype(np.float32), pebbles=pebbles("lookout", ground, 1 - (1 - cover) * inside, cx, cy, wide),
                        level=np.where(inside > 0, blur(ground, 7), np.nan)[::5, ::5].astype(np.float32), corner=(cx, cy, STEP * 5), wall_p=wall.reshape(-1, 3).astype(np.float32), wall_f=faces, wall_u=skin.astype(np.float32), columns=len(rim))
    print(f"lookout: {len(f)} triangles, wall {len(faces)}", flush=True)


# --- Further away ----------------------------------------------------------------------------------------------------------
def drifts(table):
    """Sand against the large things that stand further away: each a small sheet of its own, that goes under the ground at its edge."""
    x, y = gale.PARACHUTE
    sx, sy = gale.SHELL[:2]
    out = {}
    for name, things in (("Shell", [(sx, sy, 1.75, .42)]), ("Chute", [(x + dx, y + dy, half, high) for dx, dy, half, high in BOULDERS])):
        q = np.array(things)
        low, high = q[:, :2].min(0) - 5, q[:, :2].max(0) + 9
        step = .06
        many = int(max(high - low) / step) + 1
        px, py = np.meshgrid(low[0] + np.arange(many) * step, low[1] + np.arange(many) * step)
        more = sand_at(px, py, things)
        ground = np.vstack([gale.coarse(a, b, table) for a, b in zip(np.array_split(px, 8), np.array_split(py, 8))])
        cover, bright = shade(ground, more, step)
        z = (ground + more - .03 * (more < .001)).astype(np.float32)
        away = np.sqrt((px - gale.PLACES["parachute"][0]) ** 2 + (py - gale.PLACES["parachute"][1]) ** 2)
        print(name)
        p, f = net(z, np.radians(.12) * np.maximum(away, 3), 9999)
        f = f[(more[p[f][..., 1], p[f][..., 0]] > .001).any(1)]
        r, c = p[:, 1], p[:, 0]
        out |= {f"{name}_p": np.stack([px[r, c], py[r, c], z[r, c]], -1).astype(np.float32), f"{name}_f": f, f"{name}_s": np.stack([cover[r, c], bright[r, c]], -1).astype(np.float32)}
        print(f"  {len(f)} triangles")
    np.savez_compressed(f"{WORK}/drifts.npz", **out)


def boulders():
    """Where the rocks under the parachute stand: from their middle, half their width, and how high the sand lies."""
    data = np.load(f"{WORK}/parachute.npz")
    out = []
    for i in range(3):
        p = data[f"rock{i}_p"]
        low = p[p[:, 2] < p[:, 2].min() + .5]
        middle = (low.min(0) + low.max(0)) / 2
        out.append((middle[0], middle[1], float(np.ptp(low[:, :2], axis=0).min() / 2 * .9), .34))
    return out


def heights(table):
    """For the ground that nobody sees, but that the game asks how high it is: the same ground, without the small cracks."""
    many = 1025
    line = np.arange(many) / (many - 1) * 2 * gale.HALF - gale.HALF
    z = in_rows(lambda x, y: gale.height(x, y, False)[0], gale.MIDDLE[0] + line, gale.MIDDLE[1] + line)
    for stop in gale.PLACES:
        data = np.load(f"{WORK}/near_{stop}.npz")
        cx, cy, step = data["corner"]
        level = data["level"]
        x, y = gale.MIDDLE[0] + line, gale.MIDDLE[1] + line
        i, j = np.nonzero((x >= cx) & (x <= cx + step * (level.shape[1] - 1)))[0], np.nonzero((y >= cy) & (y <= cy + step * (level.shape[0] - 1)))[0]
        gx, gy = np.meshgrid((x[i] - cx) / step, (y[j] - cy) / step)
        here = pick(level, np.stack([gx.ravel(), gy.ravel()], -1)).reshape(gx.shape)
        part = z[np.ix_(j, i)]
        z[np.ix_(j, i)] = np.where(np.isfinite(here), here, part)
    np.save(f"{WORK}/heights.npy", z)
    print(f"heights from {z.min():.2f} to {z.max():.2f}")
    for stop, (x, y, _) in gale.PLACES.items():
        at = np.array([[(x - gale.MIDDLE[0] + gale.HALF) / (2 * gale.HALF) * (many - 1), (y - gale.MIDDLE[1] + gale.HALF) / (2 * gale.HALF) * (many - 1)]])
        print(f"  {stop}: the feet were at {gale.stand(x, y):.3f} and are at {pick(z, at)[0]:.3f}")


if __name__ == "__main__":
    TABLE = gale.big_sheet()[3]
    BOULDERS = boulders()
    for one in sys.argv[2:] or [*gale.PLACES, "drifts", "heights"]:
        {"lookout": lookout, "drifts": lambda: drifts(TABLE), "heights": lambda: heights(TABLE)}.get(one, lambda: near(one, TABLE))()
