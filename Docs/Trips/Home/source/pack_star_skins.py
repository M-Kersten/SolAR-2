"""One small skin for everybody in the night sky, out of their three large ones.

Up there somebody is about 450 pixels tall for the player, so 1024 is plenty. The shader StarFigure needs four numbers:
  R, G  the relief, like in the normal map     B  what glows, like an eye     A  how light the paint is, without the dark corners
Usage: python3 pack_star_skins.py ASSETS_FOLDER OUT_FOLDER
"""
import sys, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageFilter
Image.MAX_IMAGE_PIXELS = None
A, OUT = sys.argv[1], sys.argv[2]
SIZE = 1024
SKINS = {n: tuple(f'Art/Planets/{n}/Textures/{n}_{m}.png' for m in ('BaseColor', 'Mask', 'Normal'))
         for n in ('Curiosity', 'Venera13', 'Mariner10', 'Juno', 'Cassini', 'Voyager2')}
SKINS['Wubbo'] = tuple(f'Art/Mascot/Textures/Mascot_{m}.png' for m in ('BaseColor', 'Mask', 'Normal'))
SKINS['Suit'] = tuple(f'Art/Minigames/HoldStill/Textures/Suit_{m}.png' for m in ('Color', 'Surface', 'Normal'))

def load(path, channels):
    return np.asarray(Image.open(os.path.join(A, path)).convert('RGBA'), np.float32)[..., :channels] / 255

def smaller(x, times):
    h, w = x.shape[0] // times, x.shape[1] // times
    return x.reshape(h, times, w, times, -1).mean((1, 3))

def fill(values, weight):
    """Between the pieces of a skin there is nothing. From far away that would become a dark seam, so the edges go on there."""
    if values.shape[0] <= 2:
        total = max(weight.sum(), 1e-6)
        return np.broadcast_to((values * weight).sum((0, 1)) / total, values.shape).copy()
    w = smaller(weight, 2)
    v = smaller(values * weight, 2) / np.maximum(w, 1e-6)
    coarse = fill(v, np.minimum(w * 4, 1)).repeat(2, 0).repeat(2, 1)
    return values * weight + coarse * (1 - weight)

def pack(name):
    color, mask, normal = SKINS[name]
    mask = load(mask, 4)
    used = (mask[..., :2].max(-1, keepdims=True) > 0).astype(np.float32)
    color = load(color, 3)
    linear = np.where(color <= .04045, color / 12.92, ((color + .055) / 1.055) ** 2.4)
    paint = np.sqrt(linear @ np.array([.2126, .7152, .0722], np.float32))[..., None]
    glow = mask[..., 2:3] if name != 'Suit' else np.zeros_like(paint)
    normal = load(normal, 3)
    if normal.shape[0] != mask.shape[0]:
        normal = np.asarray(Image.fromarray((normal * 255).astype(np.uint8)).resize(mask.shape[1::-1], Image.LANCZOS), np.float32) / 255
    if name == 'Suit':
        # From far away the cloth of the suit would only be noise between the lines
        normal = .5 + (normal - .5) * .35
        light = Image.fromarray((paint[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
        paint = np.asarray(light, np.float32)[..., None] / 255 * .5 + .5
    all_ = np.concatenate([normal[..., :2], glow, (.25 + .75 * paint) * mask[..., :1]], -1)
    times = mask.shape[0] // SIZE
    weight = smaller(used, times)
    values = smaller(all_ * used, times) / np.maximum(weight, 1e-6)
    values = fill(values, (weight > 0).astype(np.float32))
    path = os.path.join(OUT, f'Star_{name}.png')
    Image.fromarray((np.clip(values, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(path)
    return f'{name}: {mask.shape[0]} to {SIZE}, {weight.mean():.0%} in use, light {values[..., 3].mean():.2f}, glow up to {values[..., 2].max():.2f}'

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with ProcessPoolExecutor(4) as all_of_them:
        for line in all_of_them.map(pack, SKINS):
            print(line)
    glove = np.zeros((8, 8, 4), np.uint8); glove[...] = (128, 128, 0, 215)
    Image.fromarray(glove, 'RGBA').save(os.path.join(OUT, 'Star_Glove.png'))
