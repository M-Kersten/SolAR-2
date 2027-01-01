"""What the game shows of the sunrise on some days: the same sums as in Sunrise.hlsl and MercurySun.cs.
   python3 dawn_try.py IN OUT.jpg YAW,PITCH,WIDE day day ..."""
import math, sys
import numpy as np
from PIL import Image
D, OUT, VIEW, DAYS = sys.argv[1], sys.argv[2], [float(v) for v in sys.argv[3].split(',')], [float(v) for v in sys.argv[4:]]
YEAR, TURN, OVAL = 87.969, 58.646, .2056
def anomaly(day):
    m = 2 * math.pi * day / YEAR; e = m
    for _ in range(12): e -= (e - OVAL * math.sin(e) - m) / (1 - OVAL * math.cos(e))
    return 2 * math.atan2(math.sqrt(1 + OVAL) * math.sin(e / 2), math.sqrt(1 - OVAL) * math.cos(e / 2)), .3871 * (1 - OVAL * math.cos(e))
def sun(day, horizon):
    v, r = anomaly(day); return 360 * day / TURN - math.degrees(v) - .35 + horizon, .2666 / r
def share_of(x):
    x = min(1, max(-1, x)); return .5 + (x * math.sqrt(1 - x * x) + math.asin(x)) / math.pi
Image.MAX_IMAGE_PIXELS = None
SMALL = np.load(f'{D}/Sunrise_near_morning.npz')['when'].shape[::-1]
def load(n):
    picture = Image.open(f'{D}/{n}.ppm'); return np.asarray(picture if picture.size == SMALL else picture.resize(SMALL, Image.BOX)).astype(np.float32) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
day_ = lin(load('Sunrise_near')); night_ = lin(load('Sunrise_near_night')); m = np.load(f'{D}/Sunrise_near_morning.npz')
when, share, solid = (np.repeat(np.repeat(m[k].astype(np.float32), day_.shape[0] // m[k].shape[0], 0), day_.shape[0] // m[k].shape[0], 1) for k in ('when', 'share', 'solid'))
h, w = when.shape; print('when', np.percentile(when[solid > .5], (1, 10, 30, 50, 70, 90, 99)).round(2), 'share', np.percentile(share[solid > .5], (10, 50, 90)).round(2), 'night', np.percentile(night_[solid > .5].mean(-1), (10, 50, 90)).round(4))
YAW = 9.
col = int((YAW / 360 + .5) * w); line = solid[:, col - 3:col + 4].mean(1); top = np.argmax(line > .5); horizon = 90 - (top + .5) / h * 180; print('horizon at the sun', round(horizon, 2))
s = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
yaw, pitch, wide = VIEW; pw, ph = 900, 640
u, v = np.meshgrid((np.arange(pw) + .5) / pw * 2 - 1, 1 - (np.arange(ph) + .5) / ph * 2); f = math.tan(math.radians(wide / 2)); d = np.stack([u * f, v * f * ph / pw, np.ones_like(u)], -1)
cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch)); d = np.stack([d[..., 0], d[..., 1] * cp + d[..., 2] * sp, d[..., 2] * cp - d[..., 1] * sp], -1)
cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = np.stack([d[..., 0] * cy + d[..., 2] * sy, d[..., 1], d[..., 2] * cy - d[..., 0] * sy], -1); d /= np.linalg.norm(d, axis=-1, keepdims=True)
px = ((np.arctan2(d[..., 0], d[..., 2]) / 2 / np.pi + .5) * w).astype(int) % w; py = np.clip(((.5 - np.arcsin(d[..., 1]) / np.pi) * h).astype(int), 0, h - 1)
P, N, W, S, O = day_[py, px], night_[py, px].mean(-1), when[py, px], share[py, px], solid[py, px]
rows = []
for day in DAYS:
    high, radius = sun(day, horizon); seen = share_of((high - horizon) / radius); H = min(1, max(0, high / 8))
    reach = s(-radius, radius, high - W) * (math.sqrt(H) * (.35 + .65 * H) * (1 - S) + S); a = float(s(.78, 1, H)); reach = reach * (1 - a) + a
    dark = 1 - float(s(.0, .55, seen * (.3 + H)))
    c = P * reach[..., None] + N[..., None] * np.array([.66, .80, 1]) / .8 * dark
    sd = np.array([math.sin(math.radians(YAW)) * math.cos(math.radians(high)), math.sin(math.radians(high)), math.cos(math.radians(YAW)) * math.cos(math.radians(high))])
    way = d - sd; away = np.linalg.norm(way, axis=-1) * 57.2958
    light = np.array([1, .965, .90]) * (4 * s(-(radius + .03), -(radius - .06), -away) + (.94 * np.exp(-away / 1.3) + .06 * np.exp(-away / 7)) * seen)[..., None]
    hidden = 1 - seen
    solar = np.maximum(away / radius, 1) - 1; around = np.arctan2(way[..., 1], way[..., 0] * sd[2] - way[..., 2] * sd[0]); rays = .62 + .22 * np.sin(around * 5 + 1.3) + .16 * np.sin(around * 9 - .6)
    corona = .55 * np.exp(-solar * 1.5) + rays * .26 * np.exp(-solar * .42); aside = (d[..., 0] * sd[2] - d[..., 2] * sd[0]) * 57.2958; up = np.maximum(d[..., 1], 0) * 57.2958; dust = .034 * np.exp(-up / 15) * np.exp(-aside ** 2 / (14 + 110 * np.exp(-up / 9)))
    light = light + (np.array([.92, .96, 1]) * corona[..., None] + np.array([1, .90, .76]) * dust[..., None]) * hidden ** 2
    c = c * O[..., None] + light * (1 - O[..., None]); c = np.clip(c, 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055)
    rows.append(Image.fromarray((c * 255).astype(np.uint8))); print(f'day {day:6.2f}: Sun {high:5.2f} deg, radius {radius:.2f}, seen {seen:.2f}, dark {dark:.2f}')
n = 3 if len(rows) > 4 else 2; r = (len(rows) + n - 1) // n; sheet = Image.new('RGB', (pw * n, ph * r))
for i, im in enumerate(rows): sheet.paste(im, (i % n * pw, i // n * ph))
sheet = sheet.resize((sheet.width * 2 // 3, sheet.height * 2 // 3), Image.LANCZOS); sheet.save(OUT, quality=88); print(sheet.size)
