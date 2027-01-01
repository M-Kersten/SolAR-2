"""Pictures for the layers of cloud at Jupiter, from what paint_space.cpp writes:   python3 prep_layers.py IN/ OUT/
The colour runs on past the edge of the clouds, and how thick they are is a picture of its own. With the heads beside the deck comes the light
of the lightning, or the sunlight at the edge of Io's shadow. The cover of the second row comes from cloud_layers.py."""
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from prep_clouds import read, run_on  # They read from the first folder on the command line

out = sys.argv[2]
for name, light in (('jupiter_front', None), ('jupiter_night_front', 'flash'), ('jupiter_shadow_front', 'sunlight'), ('jupiter_deep_front', 'flash'), ('jupiter_row', None)):
    if not os.path.exists(f'{sys.argv[1]}{name}.pam'):
        continue
    picture = read(name + '.pam'); run_on(picture[..., :3], picture[..., 3]).save(f'{out}{name}.jpg', quality=92)
    cover = Image.fromarray(picture[..., 3]).resize((2048, 1024), Image.BOX); cover.save(f'{out}{name}_cover.png', optimize=True)
    if light:
        run_on(read(f'{name}_{light}.pam'), np.asarray(cover)).save(f'{out}{name}_{light}.png')
