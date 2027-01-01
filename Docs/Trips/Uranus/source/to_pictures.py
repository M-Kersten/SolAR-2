"""Makes the pictures of the game from what the painters wrote in out/: python3 to_pictures.py
Paint_uranus and moon have to run first. The new pictures come in out/ too. In the game, Uranus_Dark.jpg and Uranus_Rings.png
are in Assets/Art/Places/Textures, both posters in Assets/Art/Props/Textures, and Miranda.png in Assets/Art/Minigames/DarkPhoto/Textures."""
import os

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")


def there(name):
    return os.path.join(OUT, name)


def with_alpha(name, wide, high):
    return Image.fromarray(np.fromfile(there(name), np.uint8).reshape(high, wide, 4), "RGBA")


Image.open(there("behind.ppm")).save(there("Uranus_Dark.jpg"), quality=93)
with_alpha("rings.rgba", 2048, 512).save(there("Uranus_Rings.png"))
Image.open(there("poster.ppm")).save(there("Poster_Uranus.png"))
Image.open(there("empty.ppm")).save(there("Poster_Uranus_Empty.png"))
moon = np.fromfile(there("moon.rgba"), np.uint8)
size = round((len(moon) / 4) ** .5)
with_alpha("moon.rgba", size, size).save(there("Miranda.png"))
print("done")
