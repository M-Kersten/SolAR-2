"""The texture of the rope: one turn around it (X) by 24 cm along it (Y). Three strands, and one of them is coral, so the player sees it run."""
import sys, numpy as np
from PIL import Image
S = sys.argv[1] + "/"
W, H = 128, 1024
def soft(n, sy, sx):  # A blur that goes on at the other side
    fy, fx = np.fft.fftfreq(n.shape[0])[:, None], np.fft.fftfreq(n.shape[1])[None]; n = np.fft.ifft2(np.fft.fft2(n) * np.exp(-2 * np.pi ** 2 * ((fy * sy) ** 2 + (fx * sx) ** 2))).real; return (n - n.mean()) / n.std()
u, v = np.meshgrid((np.arange(W) + .5) / W, (np.arange(H) + .5) / H)
turns = 12   # How many strands you pass along 24 cm. A multiple of three, so that the coral one fits
phase = 3 * u + turns * v; p = phase % 1; who = (np.floor(phase) % 3).astype(int); high = np.sqrt(np.clip(1 - (2 * p - 1) ** 2, 0, 1))
def threads(seed, fine):  # They follow their strand
    n = soft(np.random.default_rng(seed).standard_normal((H, W)), fine * 6, fine); return np.stack([np.roll(n[y], int(round(-(y * turns / H) * W / 3)) % W) for y in range(H)])
t1, t2, worn = threads(5, .7), threads(6, 1.6), soft(np.random.default_rng(7).standard_normal((H, W)), 30, 9)
base = np.where((who == 0)[..., None], np.array([.780, .330, .200]), np.array([.800, .690, .480])); shade = (.34 + .66 * high ** .7) * (1 + .10 * t1 + .07 * t2)
col = np.clip(base * shade[..., None] * (1 + .06 * worn[..., None]) + .05 * np.clip(t1 - .9, 0, 2)[..., None], 0, 1); Image.fromarray((col * 255 + .5).astype(np.uint8)).save(S + "NeptuneRope_Color.png")
h = high + .055 * t1 + .05 * t2; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 1.3; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 1.3 * 3.2
n = np.stack([-dx * 1.6, dy * 1.6, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); Image.fromarray(((n * .5 + .5) * 255 + .5).astype(np.uint8)).save(S + "NeptuneRope_Normal.png")
Image.fromarray((np.stack([np.clip(.35 + .65 * high ** .6, 0, 1), np.clip(.90 + .04 * t2, 0, 1), np.zeros_like(h)], -1) * 255 + .5).astype(np.uint8)).save(S + "NeptuneRope_Surface.png")
