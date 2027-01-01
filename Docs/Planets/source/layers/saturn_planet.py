"""Saturn under the deck in the gap, as one curved sheet with the painting on it. The origin is the eyes: from there it looks the same at
every size. A kilometre of clouds is about 1.7 cm here, so the nearest clouds are some 50 m away: both eyes see it as very far, and it still moves
when you lean.   python3 saturn_planet.py WORK   writes WORK/saturn_gap_planet_shape.npz, for build_clouds.py, and prints the numbers for the
material (Saturn_Gap_Planet: _Middle and _Axis), in the axes of Unity"""
import sys
import numpy as np

unit = lambda v: np.array(v, float) / np.linalg.norm(v)
look = lambda y, p: np.array([np.sin(np.radians(y)) * np.cos(np.radians(p)), np.sin(np.radians(p)), -np.cos(np.radians(y)) * np.cos(np.radians(p))])
def cap(centre, radius, out, rings=36, sides=96, north=None, flat=1.0, rim=.9995, least=.02):
    """centre and radius in metres, painter axes (x right, y up, z = -ahead). flat: how long the axis north-south is, compared to the equator"""
    north = np.array([0, 1., 0]) if north is None else north; sq = lambda p: p + np.dot(p, north) * (1 / flat - 1) * north
    o = sq(-centre) / radius; down = unit(centre); ex = unit(np.cross(down, [1., 0, 0] if abs(down[0]) < .9 else [0, 0, 1.])); ey = np.cross(down, ex)
    def hit(d):
        e = sq(d); k = np.linalg.norm(e); e = e / k; b = o @ e; q = b * b - (o @ o - 1); return (o @ o - 1) / (-b + np.sqrt(q)) / k * radius if q >= 0 and b < 0 else None
    way = lambda f, m: down * np.cos(m) + (ex * np.cos(f) + ey * np.sin(f)) * np.sin(m); pts = []
    for i in range(sides):
        f = 2 * np.pi * i / sides; lo, hi = 0, np.radians(89.9)
        for _ in range(50):
            m = (lo + hi) / 2
            if hit(way(f, m)) is None: hi = m
            else: lo = m
        # Rings closer together near the horizon, where a step of one degree is a long way
        s = np.linspace(0, 1, rings + 1); q = (1 - (1 - s) ** 1.8) * rim; q[0] = least; pts.append([way(f, lo * x) * hit(way(f, lo * x)) for x in q])
    pts = np.array(pts).transpose(1, 0, 2).reshape(-1, 3); n = sides; faces = [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(rings) for i in range(n)]
    faces += [(i, n - 1 - i, n - 2 - i, i + 1) for i in range(n // 2 - 1)]; faces = np.array(faces)
    # The front has to look at the eyes: anti-clockwise from there
    for k in (slice(0, rings * n), slice(rings * n, None)):
        a, b, c = pts[faces[k, 0]], pts[faces[k, 1]], pts[faces[k, 2]]; side = np.einsum('ij,ij->i', np.cross(b - a, c - a), -a)
        if (side > 0).mean() < .5: faces[k] = faces[k][:, ::-1]
    a, b, c = pts[faces[:, 0]], pts[faces[:, 1]], pts[faces[:, 2]]; side = np.einsum('ij,ij->i', np.cross(b - a, c - a), -a); r = np.linalg.norm(pts, axis=1)
    np.savez_compressed(out, points=np.stack([pts[:, 0], -pts[:, 2], pts[:, 1]], 1).astype(np.float32), CloudsSolid=faces.astype(np.int32), CloudsEdge=np.zeros((0, 4), np.int32))
    print('%-44s %5d triangles, %5d points, %.1f to %.0f m, front inside %.3f' % (out.split('/')[-1], 2 * len(faces), len(pts), r.min(), r.max(), (side > 0).mean()))

# The same place as in paint_space.cpp (saturnGap)
c = look(0, -54) * 1.045; up = unit(-c); side = unit(np.cross(up, look(0, 0))); A = np.radians(-14); ahead = unit(np.cross(side, up))
north = unit(side * -np.cos(A) + ahead * np.sin(A) + up * .24)
cap(c * 1000, 1000, sys.argv[1] + '/saturn_gap_planet_shape.npz', 40, 112, north, .902)
flip = np.array([1, 1, -1]); middle, axis = c * 1000 * flip, north * flip; way = np.cross(axis, -unit(middle)); axis = -axis if way[2] > 0 else axis
print('_Middle', middle.round(4), '_Axis', axis.round(4))
