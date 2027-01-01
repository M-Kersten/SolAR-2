# Moon, sea floor, northern lights and orbit: how they got depth

These four places are paintings around the player. A painting alone looks flat as soon as you move your head. So what stands within a few metres has a real shape, and something always moves, slowly.

## What is there

| Place | Close by, with a real shape | What moves |
|---|---|---|
| **Moon** | A boulder higher than you, broken in two (4 m to the right). A young crater. The ear with its skirt of foil, the mirrors, a white stone with tools, the station and the drill. Further away the car, the lander and the flag. Footprints and wheel tracks are really pressed into the dust | Nothing floats: there is no air. The Earth turns. What the player points at moves too: see [The Moon](README.md#the-moon). The dust is brighter around the shadow of your own head, as astronauts saw it |
| **Sea floor** | A ledge of rock with sponges, sea fans, urchins and seagrass, jars from a Roman ship, starfish | Seagrass, a few groupers, a school of salemas, damselfish above the rocks, rays and a net of sunlight, the surface above you, small bubbles |
| **Northern lights** | Seven spruces with snow. Two of them are higher than the player can reach, and carry thick round cushions of snow. A pair of skis | Tiny ice crystals in the light of the lanterns, snow that glitters when you move your head, smoke from the chimney, green light that wanders over the snow |
| **Orbit** | The tool bag and the pliers of an astronaut | Flakes of frost that catch the sun, the bag that slowly turns, the shine of the sun on the sea |

The tool bag is a true story. In 2008 it floated away from an astronaut outside the space station, and it flew around the Earth for eight months. People saw it from the ground. It is open: a grease gun and a scraper stick out. The bag hangs 2.6 m from the player and the pliers 1.7 m. `build_orbit_things.py` gives each of them one material, because Unity makes a separate part of every material and the game only draws the first.

## Rules that keep it calm and fast

- **No stones and no plants within 75 cm of where the player walks**, and nothing bright low in view, because the words stand there.
- **Fish go around the rocks and never closer than 2.7 m.** `SeaRocks.hlsl` knows where the tall rocks are. Move a rock in `stop_sea.py`, and move it there too.
- **The salemas swim in three rows** (`_Rows` in `Sea_Salema.mat`), each at its own height and distance, so none swims through the one ahead. Over a rock all rows go up together. The groupers swim outside of them, from 4.75 m on.
- **The tail of a fish always beats as often.** Only the size of the stroke follows its speed. Time multiplied by a speed that changes makes the tail race.
- **All fish of one kind are one mesh.** The shader swims them, so the processor has nothing to do.
- **Glitter only within 9 m.** Further away the grains are smaller than a pixel and would flicker.
- **Bumps in the snow are low and soft.** The lanterns shine low over it, and sharp bumps turn their light into yellow streaks.

## How it is made

| Part | What it does |
|---|---|
| `source/far_tools.py` | Boulders, spruces with snow, footprints with depth. The snow on the two large spruces is made of round lumps that are melted into one shape (`pillow`). In the game each branch is a simple hull that fits tightly around that snow (`close_hull`): a wide one takes a piece of sky without northern lights along. The edge of the forest has spruces of about 320,000 triangles (`forest_spruce`), but only in the painting. It also gives every thing close by a shape with few triangles, and writes in the alpha of every corner how much it sways |
| `source/stop_moon.py`, `stop_sea.py`, `stop_lights.py` | What stands where |
| `source/moon_things.py` | The things of the astronauts on the Moon, as fine as one pixel of the painting. `alone="Ear"` gives a thing a shape of its own, so that it can move. `Moon_places.json` says where everything is, for the prefab |
| `emission_sampling` in `stop_lights.py` | The air in front of things is a glow that only the camera sees. Blender must not use it as a lamp: that costs 1 GB of memory, and the light of the lanterns gets blotches |
| `source/ready_far.py` | The pictures for Unity. `Earth_Sea_Light_Near.png` and `Earth_Lights_Light_Near.png` have the moving light for the things close by, and the other one has it for the ground. With one picture for both, the ground kept a hole in the shape of every tree |
| `source/build_sea_lamp.py` | The diving lamp and its holder: see [The sea floor](README.md#the-sea-floor) |
| `source/water_pictures.py` | The skins of the fish and the net of light |
| `source/build_orbit_things.py` | The space station with its light and shadows in the picture, the tool bag and the pliers |
| `Planets/source/paint_space.cpp earth` | The Earth from orbit, with a true relief: the map has no heights, so snow and light on the ridges tell how high they are |
| `SolAR/Wandering Fish`, `SolAR/Water Net`, `SolAR/Chimney Smoke` | Fish around the deck, the net of light on the deck, and smoke |
| `_GLITTER` and `_OPPOSITION` in `SolAR/Painted Ground`, `_RIPPLE` in `SolAR/Painted Sky` | The glitter of snow, the bright dust on the Moon, and the surface of the sea from below |

```sh
cd Docs/Trips/Earth/source
Blender -b --factory-startup -P build_stops.py -- Moon 8192 96 OUT     # Also Sea and Lights. About 25 minutes each
python3 ready_far.py OUT READY Moon Sea Lights
Blender -b --factory-startup -P build_stops.py -- Moon 8192 96 OUT hits  # The craters: Moon_hits.ppm becomes Earth_Moon_Craters.jpg. About 5 minutes
Blender -b --factory-startup -P build_stops.py -- Sea 4096 24 OUT lamp   # The sea floor in the light of the lamp. About 5 minutes
python3 ready_far.py lamp OUT READY                                      # Also takes the red out of the normal pictures of the sea. Only once!
Blender -b --factory-startup -P build_orbit_things.py -- OUT
python3 water_pictures.py READY
```
