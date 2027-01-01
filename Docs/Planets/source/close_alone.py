"""The real plants and things of a place (close_by.py) without Blender, in half a minute.

   python3 close_alone.py meadow|dish|launch OUT [YAW,HEIGHT,ANGLE ...]
Writes OUT/PLACE_close.npz, that light_close.py reads. With views it also draws PLACE_close.jpg, with plain light.
The painting of a place writes the same file, but then you wait an hour. The shadows on the painted ground only change with a new painting."""
import math
import os
import random
import sys
import types

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "../../Trips/Earth/source")]
WHICH, OUT, *VIEWS = sys.argv[1:]


# --- The small part of the tools of Blender that close_by.py uses -------------------------------------------------------
class Vector:
    __slots__=("v",)
    def __init__(s,v=(0,0,0)): s.v=[float(a) for a in v]
    x=property(lambda s:s.v[0],lambda s,a:s.v.__setitem__(0,a)); y=property(lambda s:s.v[1],lambda s,a:s.v.__setitem__(1,a)); z=property(lambda s:s.v[2],lambda s,a:s.v.__setitem__(2,a))
    def __iter__(s): return iter(s.v)
    def __len__(s): return len(s.v)
    def __getitem__(s,i): return s.v[i]
    def __setitem__(s,i,a): s.v[i]=a
    def __add__(s,o): return Vector([a+b for a,b in zip(s.v,Vector(o).v)])
    def __sub__(s,o): return Vector([a-b for a,b in zip(s.v,Vector(o).v)])
    def __mul__(s,k):
        if isinstance(k,(int,float)): return Vector([a*k for a in s.v])
        raise TypeError(type(k))
    __rmul__=__mul__
    def __truediv__(s,k): return Vector([a/k for a in s.v])
    def __neg__(s): return Vector([-a for a in s.v])
    length=property(lambda s:math.sqrt(sum(a*a for a in s.v))); length_squared=property(lambda s:sum(a*a for a in s.v))
    def normalized(s): l=s.length; return Vector([a/l for a in s.v]) if l>1e-12 else Vector(s.v)
    def dot(s,o): return sum(a*b for a,b in zip(s.v,o.v))
    def cross(s,o): a,b=s.v,o.v; return Vector((a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]))
    def orthogonal(s): return s.cross(Vector((0,0,1)) if abs(s.z)<.9*s.length else Vector((1,0,0)))
    def lerp(s,o,t): return s+(o-s)*t
    def copy(s): return Vector(s.v)
class Matrix:
    def __init__(s,m): s.m=np.array(m,float)
    @staticmethod
    def Translation(v): m=np.eye(4); m[:3,3]=list(v); return Matrix(m)
    @staticmethod
    def Rotation(a,n,ax):
        c,q=math.cos(a),math.sin(a); r={"X":[[1,0,0],[0,c,-q],[0,q,c]],"Y":[[c,0,q],[0,1,0],[-q,0,c]],"Z":[[c,-q,0],[q,c,0],[0,0,1]]}[ax]; m=np.eye(n); m[:3,:3]=r; return Matrix(m)
    @staticmethod
    def Scale(k,n,v=None):
        m=np.eye(n)
        if v is None: m[:3,:3]*=k
        else: v=np.array(list(v)); m[:3,:3]+=(k-1)*np.outer(v,v)
        return Matrix(m)
    def __matmul__(s,o):
        if isinstance(o,Matrix): return Matrix(s.m@o.m)
        p=np.array(o.v); return Vector(s.m[:3,:3]@p+(s.m[:3,3] if s.m.shape[0]==4 else 0))
noise=types.ModuleType("mathutils.noise")
def _h(i,j,k): 
    n=(i*374761393+j*668265263+k*2147483647)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/32768-1
def _n(v):
    x,y,z=v; i,j,k=math.floor(x),math.floor(y),math.floor(z); f=[a-b for a,b in zip((x,y,z),(i,j,k))]; f=[t*t*(3-2*t) for t in f]; r=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): r+=_h(i+a,j+b,k+c)*(f[0] if a else 1-f[0])*(f[1] if b else 1-f[1])*(f[2] if c else 1-f[2])
    return r
noise.noise=lambda v:_n(v)
def _f(v,H,l,o):
    r,a=0,1
    for _ in range(o): r+=a*_n(v)*.6; a*=l**-H; v=Vector([q*l for q in v])
    return r
noise.fractal=_f; sys.modules["mathutils.noise"]=noise


class V:
    def __init__(s,co,i): s.co,s.index=co,i
class F:
    def __init__(s,v): s.verts=v
class B:
    def __init__(s): s.verts,s.faces=[],[]
    def free(s): pass
new=B
def _ico(shape,subdivisions,radius):
    n=8*2**(subdivisions-2)
    for i in range(n+1):
        for k in range(2*n):
            a,b=math.pi*i/n,math.pi*k/n; shape.verts.append(V(Vector((math.sin(a)*math.cos(b),math.sin(a)*math.sin(b),math.cos(a))),len(shape.verts)))
    for i in range(n):
        for k in range(2*n): shape.faces.append(F([shape.verts[(i+1)*2*n+k],shape.verts[(i+1)*2*n+(k+1)%(2*n)],shape.verts[i*2*n+(k+1)%(2*n)],shape.verts[i*2*n+k]]))
ops=types.SimpleNamespace(create_icosphere=_ico)


class Nothing:
    """Everything of Blender that is not needed here."""
    def __getattr__(self, name):
        return Nothing()

    def __call__(self, *a, **k):
        return Nothing()

    def __setattr__(self, name, value):
        pass

    def __setitem__(self, name, value):
        pass

    def __getitem__(self, name):
        return Nothing()

    def __iter__(self):
        return iter([])

    def __len__(self):
        return 0

    def __iadd__(self, other):
        return self


tools = types.ModuleType("mathutils")
tools.Vector, tools.Matrix, tools.noise = Vector, Matrix, noise
balls = types.ModuleType("bmesh")
balls.new, balls.ops = B, ops
blender = types.ModuleType("bpy")
blender.types = types.SimpleNamespace(NodeSocket=type("NodeSocket", (), {}))
sys.modules.update({"mathutils": tools, "bmesh": balls, "bpy": blender})

# --- The place ----------------------------------------------------------------------------------------------------------
sys.argv = ["x", "--", "earth" if WHICH == "meadow" else "mars", "8192", "0", OUT]
import build_land as land
import build_meadow
import close_by


def stand(self, name):
    self.name = name
    return self


close_by.Heap.stand = stand
if WHICH == "meadow":
    build_meadow.bpy = Nothing()
    build_meadow.shapes = lambda name, parts, skin: types.SimpleNamespace(polygons=Nothing(), parts=parts)
    build_meadow.spruce = build_meadow.leafy = build_meadow.tuft = lambda *a, **k: []
    land.FINE = False
    build_meadow.build(land)
else:
    stops = types.ModuleType("build_stops")
    stops.land, stops.rgb, stops.smooth, stops.fbm = land, land.rgb, land.smooth, land.fbm
    stops.meadow, stops.BELOW, stops.random, stops.rng = build_meadow, .33, random, np.random.default_rng(1)
    stops.level = lambda x, y: place.ground(np.atleast_2d(np.asarray(x, float)), np.atleast_2d(np.asarray(y, float)))[0][0]
    stops.lathe = stops.paint = stops.put = stops.rounded = stops.skin = stops.tube = None
    sys.modules["build_stops"] = stops
    place = __import__("stop_" + WHICH)
    place.close_things()
NAME = {"meadow": "earth", "dish": "Dish", "launch": "Launch"}[WHICH]
os.makedirs(OUT, exist_ok=True)
close_by.write(os.path.join(OUT, NAME), land.CLOSE, land.EXTRAS)
for heap in land.CLOSE:
    print(heap.name, f"{len(heap.points):,} points, {sum(len(f) - 2 for f in heap.faces):,} triangles")

# --- A rough picture ----------------------------------------------------------------------------------------------------
W, H = 560, 420
rows = []
for view in VIEWS:
    yaw, up, angle = (math.radians(float(v)) for v in view.split(","))
    f = W / math.tan(angle / 2)
    seen, colours = [], []
    for heap in land.CLOSE:
        p = np.array(heap.points) - [0, 0, close_by.EYE]
        x, y = p[:, 0] * math.cos(yaw) - p[:, 1] * math.sin(yaw), p[:, 0] * math.sin(yaw) + p[:, 1] * math.cos(yaw)
        p = np.stack([x, y * math.cos(up) + p[:, 2] * math.sin(up), p[:, 2] * math.cos(up) - y * math.sin(up)], -1)
        t = close_by.triangles(heap.faces)
        t = t[(p[t][:, :, 1] > .1).all(1)]
        side = np.cross(p[t][:, 1] - p[t][:, 0], p[t][:, 2] - p[t][:, 0])
        seen.append(p[t])
        colours.append(np.array(heap.colours)[t].mean(1) * (.55 + .45 * np.abs(side[:, [2]]) / np.maximum(1e-12, np.linalg.norm(side, axis=1, keepdims=True))))
    seen, colours = np.concatenate(seen), np.concatenate(colours)
    flat = np.stack([W + seen[..., 0] / seen[..., 1] * f, H - seen[..., 2] / seen[..., 1] * f], -1)
    inside = ((flat.max(1) > 0) & (flat.min(1) < [2 * W, 2 * H])).all(1)
    picture = Image.new("RGB", (2 * W, 2 * H), (90, 106, 140))
    pen = ImageDraw.Draw(picture)
    pen.rectangle((0, H + f * math.tan(up), 2 * W, 2 * H), fill=(76, 76, 70))
    for i in np.nonzero(inside)[0][np.argsort(-seen[inside][..., 1].mean(1))]:
        pen.polygon([tuple(v) for v in flat[i]], fill=tuple(int(255 * min(1, c * 1.4) ** .45) for c in colours[i]))
    rows.append(np.asarray(picture.resize((W, H), Image.BOX)))
if rows:
    rows += [rows[0] * 0] * (len(rows) % 2)
    Image.fromarray(np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows), 2)])).save(os.path.join(OUT, NAME + "_close.jpg"), quality=85)
