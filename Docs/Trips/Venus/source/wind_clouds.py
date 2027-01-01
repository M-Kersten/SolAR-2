"""The wind in the clouds of Venus: how fast every place in the painting goes, from the true distance of the clouds there.
   ./paint_clouds 1024 IN/ layers && python3 wind_clouds.py IN/ OUT/Venus_Clouds_Wind.png
Everything drifts from left to right, like the loose tufts close by. Clouds that are close go faster than far ones, and that is what shows how
far away they are. In the picture red is to the right and green is up, and 128 is still: as SampleStreamingPainting in Painting.hlsl reads it."""
import sys

import numpy as np
from PIL import Image

HIGH, WIDE = 512, 1024
REACH, ROUND = .009, 14.   # _WindReach and _WindRound of the material
NEAR, FAR = .75, 3.0       # Metres per second of the two layers. The far one goes faster, or it would seem to stand still


def speed(away, metres, least):
    """In radians per second, to the right and up."""
    away = np.maximum(away, least)
    flat = np.maximum(away * np.cos(PITCH), least * .5)
    return metres * np.cos(YAW) / flat, -np.sin(PITCH) * np.cos(PITCH) * metres * np.sin(YAW) / flat


def blur(a, r):
    for _ in range(3):
        around = np.cumsum(np.pad(np.concatenate([a[:, -r:], a, a[:, :r]], 1), ((0, 0), (1, 0))), 1)
        a = (around[:, 2 * r:] - around[:, :-2 * r])[:, :WIDE] / (2 * r)
        tall = np.cumsum(np.pad(np.pad(a, ((r, r), (0, 0)), mode="edge"), ((1, 0), (0, 0))), 0)
        a = (tall[2 * r:] - tall[:-2 * r])[:HIGH] / (2 * r)
    return a


YAW, PITCH = np.meshgrid(((np.arange(WIDE) + .5) / WIDE - .5) * 2 * np.pi, (.5 - (np.arange(HIGH) + .5) / HIGH) * np.pi)
near, far = (np.fromfile(f"{sys.argv[1]}venus_clouds_layer{k}.f32", np.float32).reshape(HIGH, WIDE, 2) for k in (1, 2))
share, other = near[..., 1], (1 - near[..., 1]) * far[..., 1]
there, still = np.maximum(share + other, 1e-3), np.clip((share + other) * 1.6, 0, 1)
a, b = speed(near[..., 0], NEAR, 140), speed(far[..., 0], FAR, 1500)
right, up = (blur((x * share + y * other) / there * still, 5) for x, y in zip(a, b))
most = REACH / ROUND * 2 * np.pi
picture = np.stack([128 + 127 * np.clip(right / most, -1, 1), 128 + 127 * np.clip(up / most * 2, -1, 1), np.full_like(right, 128)], -1)
Image.fromarray(picture.round().clip(0, 255).astype(np.uint8)).resize((512, 256), Image.BOX).save(sys.argv[2])
ahead = (np.abs(YAW) < .9) & (PITCH > -.7) & (PITCH < .35)
print("ahead, in degrees per second: half goes faster than %.2f, a tenth faster than %.2f, and the map can hold %.2f" % (*np.degrees(np.percentile(np.hypot(right, up)[ahead], (50, 90))), np.degrees(most)))
