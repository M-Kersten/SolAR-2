"""Writes the list of everything that there is for the renderer."""
import json, struct
import numpy as np
def prop(k, v): return dict(k=k, t=v) if isinstance(v, str) else dict(k=k, v=[float(x) for x in (v if isinstance(v, (list, tuple, np.ndarray)) else [v])])
def write_world(path, meshes, mats, objs, scenes):
    seen = {}; 
    for m in mats: seen[m["name"]] = dict(m, props=[prop(k, v) for k, v in m.get("props", {}).items()])
    json.dump(dict(meshes=meshes, mats=list(seen.values()), objs=[dict(mesh=a, mat=b, node=c) for a, b, c in objs], scenes=scenes), open(path, "w"))
def write_hdr(path, a):
    """a: rows from below to above, colours in linear light"""
    a = np.asarray(a, "<f4"); h, w = a.shape[:2]; b = np.ones((h, w, 4), "<f4"); b[..., :3] = a[..., :3]
    with open(path, "wb") as f: f.write(struct.pack("<ii", w, h) + b.tobytes())
def env(w=256, h=128):
    """Directions for a picture of everything around: x to the right, y up, z away."""
    az, el = np.meshgrid((np.arange(w) + .5) / w * 2 * np.pi - np.pi, (np.arange(h) + .5) / h * np.pi - np.pi / 2); return np.stack([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)], -1)
def patch(d, to, half, soft, up=(0, 1, 0)):
    """A soft lamp in direction `to`, with its half width and height as tangents."""
    to = np.array(to, float); to /= np.linalg.norm(to); x = np.cross(up, to); x /= np.linalg.norm(x); y = np.cross(to, x); k = d @ to; f = lambda a, h: 1 / (1 + np.exp((np.abs(a) - h) / soft))
    k2 = np.maximum(k, 1e-3); return np.where(k > 0, f(d @ x / k2, half[0]) * f(d @ y / k2, half[1]), 0)
