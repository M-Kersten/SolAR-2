"""The ice in the rings of Saturn: every lump within 100 m is a shape of its own, so it can turn, and the painting of the sky is made without
them. The list of lumps is the one of build_ice.py (which painted them), and saturn_lumps.npz has it together with their nine shapes, in
three amounts of detail, and how large each of them is in the painting.

    python3 saturn_ice.py WORK parts       writes WORK/saturn_ice_parts.npz, for build_ice_parts.py in Blender
    paint_space saturn 8192 WORK/          the planet and the stars without ice
    clang++ -O3 -std=c++17 equi.cpp -o WORK/equi
    python3 saturn_ice.py WORK pieces      with Saturn_Near_old.jpg in WORK, the one that Blender painted. Writes WORK/Saturn_Near.jpg, with the pieces of the large lump
    python3 saturn_ice.py WORK back        with the old Saturn_Far.jpg in WORK. Writes WORK/Saturn_Back.jpg, the picture for the sky"""
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None; W, H = 8192, 4096
FAR, LEAST = 100, 8  # metres; pixels of the painting, about 2 x 2 pixels in the headset
SMALL = 40  # Lumps with fewer pixels than this get no shape
work = sys.argv[1]
data = np.load(Path(__file__).parent / 'saturn_lumps.npz')
# Away, radius, x, y, z (z from the floor), shape 0-8, turn x 3, size x 3, 1 when it was always a shape
L = data['lumps'].astype(float)
# The largest lump stood so close on the left, with its dark side to the player, that it looked like a grey sheet. Smaller ones stand there now:
# yaw, pitch (degrees), away, radius (metres), shape, turned x 3
SPLIT, PIECES = 62, ((-110, -33, 11.6, 1.75, 2, 1.0, .4, 2.2), (-90.5, -38, 10.2, 1.25, 6, .3, 1.9, .8), (-102, -50, 9.2, .85, 4, 2.0, .7, 4.1))
def piece(yaw, pitch, away, radius, shape, *turned):
    a, b = np.radians((yaw, pitch)); return [away, radius, away * np.cos(b) * np.sin(a), away * np.cos(b) * np.cos(a), away * np.sin(b) + 1.45, shape, *turned, radius * 1.08, radius * .95, radius * 1.02, 1]
OLD = L[L[:, -1] > 0]; there = np.arange(len(L)) != SPLIT; seen = np.r_[data['seen'][there], [9999] * len(PIECES)]; L = np.vstack([L[there], [piece(*q) for q in PIECES]])
near = L[:, -1] > 0; painted = ~near & (L[:, 0] < FAR) & (seen > LEAST)  # These are not in the picture of the sky
new = painted & (seen > SMALL)  # And of these the smallest are left out: nobody misses them
S = {(k, detail): (data[f'v{k}_{detail}'].astype(float), data[f't{k}_{detail}'].astype(int)) for k in range(9) for detail in (0, 1)}


def turn(r):
    a,b,c=r; X=np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Y=np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]]); Z=np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]); return Z@Y@X

def save(f,v,t):
    v=np.asarray(v,np.float32); t=np.asarray(t,np.int32)
    with open(f,'wb') as b: b.write(struct.pack('<2i',len(v),len(t))); b.write(v.tobytes()); b.write(t.tobytes())
def blur(a,w,r):
    """Weighted Gauss blur, r = sigma in pixels, round the picture sideways"""
    if r<=0: return a
    n=int(np.ceil(r*3)); k=np.exp(-.5*(np.arange(-n,n+1)/r)**2); k/=k.sum()
    def conv(x):
        y=np.zeros_like(x)
        for i,c in enumerate(k): y+=c*np.roll(x,i-n,1)
        p=np.pad(y,((n,n),(0,0)),'edge'); z=np.zeros_like(y)
        for i,c in enumerate(k): z+=c*p[i:i+len(y)]
        return z
    return conv(a*w)/np.maximum(conv(w),1e-6)
def ico(sub):
    p=(1+5**.5)/2; v=np.array([(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)],float); v/=np.linalg.norm(v,axis=1)[:,None]
    t=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(sub):
        v=list(v); m={}; n=[]
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in m: q=v[a]+v[b]; v.append(q/np.linalg.norm(q)); m[k]=len(v)-1
            return m[k]
        for a,b,c in t: x,y,z=mid(a,b),mid(b,c),mid(c,a); n+=[(a,x,z),(b,y,x),(c,z,y),(x,y,z)]
        t=n; v=np.array(v)
    return np.array(v),np.array(t)
def reach(shape,d):
    """How far the shape (a star round 0) reaches in the directions d"""
    v,t=shape; A=v[t[:,0]];e1=v[t[:,1]]-A;e2=v[t[:,2]]-A;N=np.cross(e1,e2);out=np.zeros(len(d))
    for i,q in enumerate(d):
        w=N@q; w=np.where(np.abs(w)<1e-12,1e-12,w); r=(N*A).sum(1)/w; p=q*r[:,None]-A; a11=(e1*e1).sum(1);a12=(e1*e2).sum(1);a22=(e2*e2).sum(1);b1=(p*e1).sum(1);b2=(p*e2).sum(1);D=a11*a22-a12**2;s=(a22*b1-a12*b2)/D;u=(a11*b2-a12*b1)/D; ok=(s>-1e-3)&(u>-1e-3)&(s+u<1.001)&(r>0); out[i]=r[ok].max() if ok.any() else np.nan
    return np.where(np.isnan(out),np.nanmean(out),out)
LOW={}
# The corners lie on the lump, so the flat sides lie inside it and would cut off its painted edge: make the simple shapes that much larger
LARGER={'80':1.04,'20':1.13}
for k in range(9):
    for name,sub in(('80',1),('20',0)):
        v,t=ico(sub); LOW[k,name]=(v*reach(S[k,1],v)[:,None]*LARGER[name],t)
def build(rows,level):
    """rows of the list -> one mesh in painter axes (x right, y up from the eyes, z = -ahead), and which lump each triangle is"""
    V,T,I=[],[],[]; n=0
    for j,l in enumerate(rows):
        k=int(l[5]); lv=level(l); v,t=S[k,1] if lv==240 else S[k,0] if lv==90 else LOW[k,'80'] if lv==80 else LOW[k,'20']
        p=(turn(l[6:9])@(v*l[9:12]).T).T+l[2:5]; V.append(np.stack([p[:,0],p[:,2]-1.45,-p[:,1]],1)); T.append(t+n); I.append(np.full(len(t),j)); n+=len(v)
    return np.concatenate(V),np.concatenate(T),np.concatenate(I)

def parts():
    """Eight meshes of 45 degrees for the lumps that were always there (Near) and for the new ones (Far), the nearest lump first. Every point
    also knows the middle and the size of its lump: the shader turns it around that"""
    out = {}
    # Size against distance: .03 is 42 pixels across in the headset
    # Within 20 m they pass slowly and are looked at for a long time, so there corners are seen sooner
    details = {'Far': lambda l: 240 if l[1] / l[0] > (.055 if l[0] < 20 else .10) else 80 if l[1] / l[0] > (.022 if l[0] < 20 else .032) else 20,
               'Near': lambda l: 240 if l[1] / l[0] > .055 else 90}
    for name, rows in (('Far', L[new]), ('Near', L[near])):
        rows = rows[np.argsort(rows[:, 0])]; side = ((np.degrees(np.arctan2(rows[:, 2], rows[:, 3])) + 22.5) % 360 // 45).astype(int)
        for k in range(8):
            q = rows[side == k]; v, t, lump = build(q, details[name]); v = np.stack([v[:, 0], v[:, 1], -v[:, 2]], 1); t = t[:, [0, 2, 1]]
            own = np.zeros(len(v), int); own[t.ravel()] = np.repeat(lump, 3); middle = np.stack([q[:, 2], q[:, 4] - 1.45, q[:, 3], q[:, 1]], 1)[own]
            out[f'{name}{k}_v'], out[f'{name}{k}_t'], out[f'{name}{k}_c'] = v.astype(np.float32), t.astype(np.int32), middle.astype(np.float32)
    np.savez_compressed(f'{work}/saturn_ice_parts.npz', **out)


def back():
    im = np.asarray(Image.open(f'{work}/Saturn_Far.jpg').convert('RGB')).astype(np.float32) / 255; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4).astype(np.float32); assert im.shape == (H, W, 3), im.shape
    keep = np.flatnonzero(~near); v, t, i = build(L[keep], lambda l: 240 if l[1] / l[0] > .05 else 90); save(f'{work}/lumps.bin', v, t); subprocess.run([f'{work}/equi', f'{work}/lumps.bin', str(W), f'{work}/lumps'], check=True)
    q = np.fromfile(f'{work}/lumps_id.i32', np.int32).reshape(H, W); shaped = painted[keep][i]; hole = np.zeros((H, W), bool); hole[q >= 0] = shaped[q[q >= 0]]; g = hole.copy()
    for dy in (-2, -1, 0, 1, 2):
        for dx in (-2, -1, 0, 1, 2): g |= np.roll(np.roll(hole, dy, 0), dx, 1)
    ok = (~g).astype(np.float32); lev = [(im * ok[..., None], ok)]
    f = lambda a: a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]
    while lev[-1][1].shape[0] > 4: c, w = lev[-1]; lev.append((f(c) / 4, f(w) / 4))
    c, w = lev[-1]; fill = c / np.maximum(w, 1e-6)[..., None]
    for c, w in lev[::-1][1:]:
        up = np.stack([np.asarray(Image.fromarray(fill[..., k].astype(np.float32)).resize((w.shape[1], w.shape[0]), Image.BILINEAR)) for k in range(3)], -1); a = np.clip(w * 4, 0, 1)[..., None]; fill = up * (1 - a) + c / np.maximum(w, 1e-6)[..., None] * a
    # between the lumps you see the planet and the stars, so where there is not much ice the true painting goes in: paint_space saturn 8192 (9 seconds), in the colours that Blender gave it
    clean = np.asarray(Image.open(f'{work}/saturn.ppm')); game = np.asarray(Image.open(f'{work}/Saturn_Far.jpg').convert('RGB')); look = np.zeros((256, 3), np.float32); top = slice(0, 1990)
    for k in range(3):
        c, d = clean[top, :, k].ravel(), game[top, :, k].ravel().astype(np.float64); n = np.bincount(c, minlength=256); m = np.bincount(c, d, 256) / np.maximum(n, 1); known = np.flatnonzero(n > 300); look[:, k] = np.interp(np.arange(256), known, m[known])
    clean = np.stack([look[clean[..., k], k] for k in range(3)], -1) / 255; clean = np.where(clean <= .04045, clean / 12.92, ((clean + .055) / 1.055) ** 2.4).astype(np.float32)
    ice = (q >= 0).astype(np.float32)[::16, ::16]; 
    under = np.zeros_like(ice); under[ice.shape[0] // 2:] = 1; thick = blur(ice, under, 2.2 * 512 / 360); # only below the horizon
    thick = np.asarray(Image.fromarray(thick.astype(np.float32)).resize((W, H), Image.BILINEAR)); w = np.clip((thick - .62) / .30, 0, 1)[..., None]; w = w * w * (3 - 2 * w); w[:H // 2 + 2] = 0
    soft = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H))).astype(np.float32)[..., None] / 255
    fill = np.where(soft > 0, clean * (1 - w) + fill * w, im)
    s = np.where(fill <= .0031308, fill * 12.92, 1.055 * np.maximum(fill, 1e-9) ** (1 / 2.4) - .055); Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{work}/Saturn_Back.jpg', quality=92); print('hole %.0f%% of the picture' % (100 * g.mean()))


def rough(p):
    """Hills and dents of ice at the places p (metres), and how high they are: soft noise in five sizes, with a few soft dents"""
    chance = lambda c: np.modf(np.abs(np.sin(c @ np.array([12.9898, 78.233, 37.719])) * 43758.5453))[0]; out = np.zeros(len(p))
    for size, high in ((1.3, .62), (.62, .30), (.30, .12), (.14, .040), (.06, .014)):
        q = p / size + size * 31.7; c = np.floor(q); f = q - c; f = f * f * (3 - 2 * f)
        for k in range(8):
            o = np.array([k & 1, k >> 1 & 1, k >> 2]); out += high * chance(c + o) * np.prod(np.where(o, f, 1 - f), 1)
    for size, high in ((.95, .13), (.42, .035)):  # One dent in every cube, or none
        c = np.floor(p / size); m = c + .5 + .25 * (np.stack([chance(c + 17 * k) for k in (1, 2, 3)], -1) - .5); r = np.linalg.norm(p / size - m, axis=1) / (.24 + .1 * chance(c + 5))
        out += np.where(chance(c + 9) > .45, -high * np.clip(1 - r * r, 0, 1) ** 2, 0)
    return out


def pieces():
    """Paints what the large lump hid, and its pieces, with the light of the painting: the sun low on the left behind, Saturn and all other ice around"""
    im = np.asarray(Image.open(f'{work}/Saturn_Near_old.jpg').convert('RGB')); sun, saturn = np.array([-.853, .269, -.448]), np.array([0, .30, .954]); detail = lambda l: 240 if l[1] / l[0] > .055 else 90; ids = []
    for name, rows in (('old', OLD), ('now', L[near])):
        v, t, i = build(rows, detail); save(f'{work}/{name}.bin', v, t); subprocess.run([f'{work}/equi', f'{work}/{name}.bin', str(W), f'{work}/{name}'], check=True)
        q = np.fromfile(f'{work}/{name}_id.i32', np.int32).reshape(H, W); ids.append(np.where(q >= 0, i[q], -1))
    places = {tuple(r[2:5].round(4)): k for k, r in enumerate(OLD)}; same = np.array([places.get(tuple(r[2:5].round(4)), -2) for r in L[near]])
    todo = (ids[1] >= 0) & (np.where(ids[1] >= 0, same[ids[1]], -1) != ids[0]) & ((ids[0] == [k for k, r in enumerate(OLD) if abs(r[1] - data['lumps'][SPLIT][1]) < 1e-3 and np.allclose(r[2:5], data['lumps'][SPLIT][2:5])][0]) | (same[ids[1]] == -2))
    away = np.fromfile(f'{work}/now_dist.f32', np.float32).reshape(H, W); y, x = np.nonzero(todo); g, b = ((x + .5) / W - .5) * 2 * np.pi, (.5 - (y + .5) / H) * np.pi
    p = np.stack([np.sin(g) * np.cos(b), np.sin(b), -np.cos(g) * np.cos(b)], -1) * away[y, x][:, None]; face = q[y, x]
    A, B, C = (v[t[face, k]] for k in range(3)); flat = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); soft = np.zeros_like(v)
    for k in range(3): np.add.at(soft, t[:, k], flat)
    e, f, d = B - A, C - A, p - A; a11, a12, a22, b1, b2 = ((m * n).sum(1) for m, n in ((e, e), (e, f), (f, f), (d, e), (d, f))); D = a11 * a22 - a12 ** 2; s, u = (a22 * b1 - a12 * b2) / D, (a11 * b2 - a12 * b1) / D
    n = soft[t[face, 0]] * (1 - s - u)[:, None] + soft[t[face, 1]] * s[:, None] + soft[t[face, 2]] * u[:, None]; n /= np.linalg.norm(n, axis=1)[:, None]; n *= -np.sign((flat * (v[t[:, 0]] - np.stack([rows[i, 2], rows[i, 4] - 1.45, -rows[i, 3]], 1))).sum() * -1)  # Outwards
    here, step = rough(p), .012; slope = np.stack([rough(p + step * np.eye(3)[k]) - here for k in range(3)], -1) / step; slope -= n * (slope * n).sum(1)[:, None]
    n = n - slope; n /= np.linalg.norm(n, axis=1)[:, None]; n = n * [1, 1, -1]  # z ahead
    around = .16 + .42 * np.clip(.5 + .5 * n @ saturn, 0, 1) ** 1.5 + .50 * np.clip(.3 + .7 * n[:, 1], 0, 1) + .10 * np.clip(-n[:, 1], 0, 1); light = around * np.clip(1 + 1.3 * (here - here.mean()), .55, 1.4); sunny = np.clip((n @ sun - .12) / .2, 0, 1) * np.clip(n @ sun, 0, 1)
    hid = im[y, x].astype(float) / 255; base = np.median((((hid + .055) / 1.055) ** 2.4)[hid.max(1) > .2], 0); print('grey of the old lump', base)
    lit = .92 * base * (light / np.median(light))[:, None] + sunny[:, None] * np.array([.62, .59, .53]); code = np.where(lit <= .0031308, lit * 12.92, 1.055 * np.maximum(lit, 1e-9) ** (1 / 2.4) - .055)
    out = im.copy(); out[y, x] = np.clip(code * 255 + .5, 0, 255); left = todo.copy(); other = ids[1] >= 0
    for _ in range(7):  # A little past the edges, or the drift of a lump would show what lies beside it
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            to = np.roll(left, by, axis) & ~left & ~other; out[to] = np.roll(out, by, axis)[to]; left |= to
    print('painted %.2f%% of the picture' % (100 * todo.mean())); Image.fromarray(out).save(f'{work}/Saturn_Near.jpg', quality=92, subsampling=0)


if __name__ == '__main__':
    {'parts': parts, 'back': back, 'pieces': pieces}[sys.argv[2]]()
