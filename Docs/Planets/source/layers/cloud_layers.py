"""Sheets of clouds that stand at their true distance, from the pictures of paint_space.cpp. Seen from the eyes a sheet looks exactly like
the painting, so only who leans, walks or watches it sway sees that there is one cloud in front of the other.

    paint_space front_clouds|front_night|front_shadow 4096 WORK/     the heads of cloud beside the deck, 4 to 11 m away
    paint_space row 4096 WORK/                                       the second row of heads, between the deck and the red storm
    cloud_depth 1024 WORK/                                           how far away the towers are (*_half.f32, *_cover.f32)
    python3 cloud_layers.py WORK front|night|shadow|deep|row|towers  writes WORK/*_shape.npz, for build_clouds.py in Blender

An npz has the points in metres from the eyes (x right, y ahead, z up) and four corners for every cell of CloudsSolid (nothing shines
through) and CloudsEdge (soft edge, drawn with see-through)."""
import sys
import numpy as np
from PIL import Image, ImageFilter

HEIGHT, WIDTH = 512, 1024
PIXEL = WIDTH / 360  # For one degree


def pam(file):
    data = open(file, 'rb').read(); start = data.index(b'ENDHDR\n') + 7
    head = dict(l.split(' ', 1) for l in data[:start].decode().split('\n') if ' ' in l)
    return np.frombuffer(data, np.uint8, offset=start).reshape(int(head['HEIGHT']), int(head['WIDTH']), 4) / 255


def depth(file):
    return np.fromfile(file, np.float32).reshape(HEIGHT, WIDTH).astype(float)


def small(a):
    n = a.shape[0] // HEIGHT; return a.reshape(HEIGHT, n, WIDTH, n).mean((1, 3))


def blur(a, sigma):
    """In pixels, and round the picture sideways"""
    n = int(np.ceil(sigma * 3)); k = np.exp(-.5 * (np.arange(-n, n + 1) / sigma) ** 2); k /= k.sum()
    flat = sum(c * np.roll(a, i - n, 1) for i, c in enumerate(k)); p = np.pad(flat, ((n, n), (0, 0)), 'edge')
    return sum(c * p[i:i + len(a)] for i, c in enumerate(k))


def grow(mask, degrees):
    n = int(round(degrees * PIXEL)); im = np.concatenate([mask[:, -n:], mask, mask[:, :n]], 1).astype(np.uint8) * 255
    return np.asarray(Image.fromarray(im).filter(ImageFilter.MaxFilter(2 * n + 1)))[:, n:-n] > 0


def smooth(log_away, known, sigmas):
    """Close to a cloud its own distance, further out the average of the area"""
    res, weight = np.zeros_like(log_away), np.zeros_like(log_away) + 1e-9
    for s in sigmas:
        less = np.maximum(0, 1 - weight * 4); n = np.maximum(blur(np.ones_like(res), s * PIXEL), 1e-6)
        res += blur(log_away * known, s * PIXEL) / n * less; weight += blur(known, s * PIXEL) / n * less
    return res / weight


def sheet(log_away, step, low, high, there, solid, out):
    """One cell for every `step` degrees, from pitch `low` to `high`"""
    nx, ny = int(round(360 / step)), int(round((high - low) / step)); yaw = np.arange(nx) * step - 180.; pitch = np.linspace(low, high, ny + 1)
    Y, P = np.meshgrid(yaw, pitch); u, v = (Y / 360 + .5) * WIDTH - .5, (.5 - P / 180) * HEIGHT - .5
    i, j = np.floor(u).astype(int), np.clip(np.floor(v).astype(int), 0, HEIGHT - 2); a, b = u - i, np.clip(v - j, 0, 1)
    at = lambda dy, dx: log_away[j + dy, (i + dx) % WIDTH]
    away = np.exp((at(0, 0) * (1 - a) + at(0, 1) * a) * (1 - b) + (at(1, 0) * (1 - a) + at(1, 1) * a) * b); y, p = np.radians(Y), np.radians(P)
    points = np.stack([np.sin(y) * np.cos(p), np.cos(y) * np.cos(p), np.sin(p)], -1) * away[..., None]
    cy, cp = np.meshgrid(yaw + step / 2, (pitch[:-1] + pitch[1:]) / 2)
    ci, cj = ((cy / 360 + .5) * WIDTH).astype(int) % WIDTH, np.clip(((.5 - cp / 180) * HEIGHT).astype(int), 0, HEIGHT - 1)
    c, r = np.meshgrid(np.arange(nx), np.arange(ny)); cells = np.stack([r * nx + c, r * nx + (c + 1) % nx, (r + 1) * nx + (c + 1) % nx, (r + 1) * nx + c], -1)
    here, full = there[cj, ci], solid[cj, ci]
    np.savez_compressed(out, points=points.reshape(-1, 3).astype(np.float32), CloudsSolid=cells[here & full].astype(np.int32),
                        CloudsEdge=cells[here & ~full].astype(np.int32).reshape(-1, 4))
    print(out, 2 * (here & full).sum(), 'solid and', 2 * (here & ~full).sum(), 'edge triangles')


def of_near_clouds(shape):
    """How far away the clouds at the deck are, from the npz of prep_clouds.py"""
    v = np.load(shape)['points']; r = np.linalg.norm(v, axis=1); total, count = np.zeros((HEIGHT, WIDTH)), np.zeros((HEIGHT, WIDTH))
    x = ((np.arctan2(v[:, 0], v[:, 1]) / 2 / np.pi + .5) * WIDTH).astype(int) % WIDTH; y = np.clip(((.5 - np.arcsin(v[:, 2] / r) / np.pi) * HEIGHT).astype(int), 0, HEIGHT - 1)
    np.add.at(total, (y, x), np.log(r)); np.add.at(count, (y, x), 1)
    return smooth(total / np.maximum(count, 1), (count > 0).astype(float), (1.7, 4.3, 13))


def front(work, name):
    away, cover = depth(f'{work}/{name}_depth.f32'), small(pam(f'{work}/{name}.pam')[..., 3]); known = ((away > 0) & (cover > .5)).astype(float)
    log_away = smooth(np.log(np.maximum(away, 1)), known, (.6, 1.6, 4, 14))
    sheet(log_away, 1.25, -80, 20, grow(cover > .012, 1.2), ~grow(cover < .992, 1.2), f'{work}/{name}_shape.npz')


def row(work):
    """Brought .27 times as far as it was painted: 24 to 138 m. It stays 1.2 times as far as the clouds at the deck"""
    away, whole = depth(f'{work}/jupiter_row_depth.f32'), pam(f'{work}/jupiter_row.pam'); cover = small(whole[..., 3]); known = ((away > 0) & (cover > .3)).astype(float)
    log_away = smooth(np.log(np.maximum(away, 1)), known, (.45, 1.4, 4, 14)) + np.log(.6 * .444)
    log_away = np.maximum(log_away, of_near_clouds(f'{work}/jupiter_near_shape.npz') + np.log(1.2))
    # Only where the clouds at the deck leave something of it to be seen, and there it ends softly
    seen = grow(small(pam(f'{work}/jupiter_near.pam')[..., 3]) < .985, 5).astype(float); soft = np.clip((blur(seen, 2.6 * PIXEL) - .5) * 2.6, 0, 1); cover = cover * soft
    size = whole.shape[1::-1]; soft = np.asarray(Image.fromarray((soft * 255).astype(np.uint8)).resize(size, Image.BICUBIC)) / 255
    Image.fromarray((whole[..., 3] * soft * 255 + .5).astype(np.uint8)).save(f'{work}/jupiter_row_cover.png')
    sheet(log_away, 1, -60, 30, grow(cover > .006, 1.2), ~grow(cover < .992, 1.4), f'{work}/jupiter_row_shape.npz')


def towers(work):
    """The towers in the night and in the shadow of Io are in the painting of the sky, so they need no picture of their own. Layer 0 is the
    clouds at the deck, layer 1 the towers. What was 30 m away in the painting comes to 20 m, with 1.5 times as much depth"""
    for name, short in (('jupiter_night', 'night'), ('jupiter_shadow', 'shadow')):
        away = depth(f'{work}/{short}1_half.f32'); known = (away > 0).astype(float); logs = np.log(np.maximum(away, 1)); base = np.log(np.percentile(away[away > 0], 2))
        log_away = np.log(20) + (smooth(logs, known, (.45, 1.4, 4, 14)) - base) * 1.5
        log_away = np.maximum(log_away, of_near_clouds(f'{work}/{name}_near_shape.npz') + np.log(1.2))
        seen = blur((depth(f'{work}/{short}0_cover.f32') < .985).astype(float), 2 * PIXEL) > .01; there = (blur(known, .35 * PIXEL) > .9) & seen
        sheet(log_away, 1, -60, 42, there, np.ones_like(there), f'{work}/{name}_towers_shape.npz')


if __name__ == '__main__':
    work = sys.argv[1]
    for what in sys.argv[2:]:
        {'front': lambda: front(work, 'jupiter_front'), 'night': lambda: front(work, 'jupiter_night_front'),
         'shadow': lambda: front(work, 'jupiter_shadow_front'), 'deep': lambda: front(work, 'jupiter_deep_front'), 'row': lambda: row(work), 'towers': lambda: towers(work)}[what]()
