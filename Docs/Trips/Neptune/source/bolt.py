# bolt.py OUT.png   A bolt of lightning that goes from the top left to the bottom right through the clouds. Red = the line, green = the light around it
import sys, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
random.seed(11); N = 1024; BIG = 2
def walk(a, b, rough, steps):
    """Halves the line again and again, and pushes the middle aside"""
    points = [a, b]
    for _ in range(steps):
        new = [points[0]]
        for p, q in zip(points, points[1:]):
            length = math.dist(p, q); mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2; nx, ny = -(q[1] - p[1]) / (length + 1e-6), (q[0] - p[0]) / (length + 1e-6); push = random.gauss(0, 1) * length * rough
            new += [(mx + nx * push, my + ny * push), q]
        points = new
    return points
line = Image.new("L", (N * BIG, N * BIG)); draw = ImageDraw.Draw(line)
def bolt(a, b, width, light, depth):
    path = walk(a, b, .15, 7)
    for i, (p, q) in enumerate(zip(path, path[1:])):
        fade = 1 - .75 * (i / len(path)) ** 1.5 if depth else 1 - .25 * i / len(path)
        w = max(1, width * fade * BIG); c = int(255 * light * fade); draw.line([p[0] * BIG, p[1] * BIG, q[0] * BIG, q[1] * BIG], fill=c, width=int(round(w)))
    if depth >= 3: return
    for _ in range((6, 3, 2)[depth]):
        i = random.randint(len(path) // 10, len(path) * 8 // 10); p = path[i]; ahead = path[min(len(path) - 1, i + 12)]; angle = math.atan2(ahead[1] - p[1], ahead[0] - p[0]) + random.choice((-1, 1)) * random.uniform(.35, .95); reach = N * random.uniform(.10, .26) * (.62 ** depth)
        bolt(p, (p[0] + math.cos(angle) * reach, p[1] + math.sin(angle) * reach), width * .55, light * .62, depth + 1)
bolt((N * .14, N * .20), (N * .86, N * .72), 5.2, 1, 0)
thin = line.resize((N // 2, N // 2), Image.LANCZOS); a = np.asarray(thin, float) / 255
def blur(r): return np.asarray(line.resize((N // 2, N // 2), Image.LANCZOS).filter(ImageFilter.GaussianBlur(r)), float) / 255
glow = blur(3) * 1.6 + blur(10) * 3.2 + blur(28) * 6; glow = glow / glow.max()
# Nothing at the edge
y, x = np.mgrid[0:N // 2, 0:N // 2] / (N / 2 - 1) * 2 - 1; edge = np.clip((1 - np.maximum(abs(x), abs(y))) / .12, 0, 1)
out = np.zeros((N // 2, N // 2, 3)); out[..., 0] = np.clip(a * 1.25 + blur(1.2) * .5, 0, 1) * edge; out[..., 1] = glow * edge
Image.fromarray((out * 255 + .5).astype(np.uint8)).save(sys.argv[1]); print("bolt", out[..., 0].max(), out[..., 1].max())
