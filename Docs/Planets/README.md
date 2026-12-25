# The planets as places

![The eight places](images/overview.jpg)

A 3D place for each of the eight planets. **All eight are in the game. Nobody has seen the painted ones in a headset yet.**

- Try it: https://claude.ai/artifact/FR5iUKFFVWQ1UjFKaVRHvF (private). It uses the pictures and models from this folder, in metres. The night side of Jupiter is not in it, only in the game.
- Colours, letters and rules: [style-guide.md](../UI/style-guide.md)
- Signpost and machine keys: [the Mars trip](../UI/mars-trip/README.md)

## Three kinds of places

| Kind | Planets | Where the player stands |
|---|---|---|
| Landing | Mercury, Venus, Mars | On the ground |
| Orbit | Earth | On the lookout deck, beside the space station. From there the deck sails to [a meadow](#the-meadow-on-earth) and to four places on the side |
| Fly-by | Jupiter, Saturn, Uranus, Neptune | On the lookout deck, because these planets have no ground |

The lookout deck belongs to the travel agency: old boards, brass posts and a worn wooden rail, 3.1 m across. It is the same deck on every trip, so the player knows where they are.

The Moon is not a planet and is not included. It could use the same method as Mercury.

## The eight places

Directions are yaw and pitch in degrees from straight ahead. Yaw goes to the right.

| Planet | What you see | Sun | What moves | To find |
|---|---|---|---|---|
| Mercury | Grey craters under a black sky, a cliff of about 560 m high on the right | −50, 15, three times as wide as on Earth | The Sun sets: day turns into night, with Venus and Earth as bright dots | Mariner 10 at 21, 21 |
| Venus | Flat cracked rock in orange light, a volcano in the haze. Since 25 December 2026 the player travels to Venera 13, and to five [other places](../Trips/Venus/README.md#places-in-the-distance) | Not visible, light from everywhere | The clouds slide over | Venera 13 at −21, −5 |
| Earth | The Alps, Italy and the Mediterranean, 410 km below | 38, 24 | The space station drifts by, satellites cross the sky | Nobody. Sputnik 1 is in the meadow |
| Mars | Evening in Gale crater: red buttes, Mount Sharp, a blue glow around the Sun | −34, 9 | A dust devil | Curiosity at 28, −3 |
| Jupiter | You are in the clouds: a layer of cloud under the deck, high banks on the left, on the right and behind you. In front the view is open to the Great Red Spot | −91, 10 | Clouds drift past the deck, the storm turns, lightning on the dark side on the right | Pioneer 10 at 41, 9 |
| Saturn | Inside the rings: lumps of ice up to the horizon, the planet behind them | −118, 16 | Lumps of ice drift past | Pioneer 11 at 31, 12 |
| Uranus | A calm pale ball on its side, the rings stand up like a hoop | −114, 19, almost straight above the pole | Five moons go over your head and sink behind the planet | Voyager 2 at 37, 13 |
| Neptune | Just above the clouds: long white ribbons with shadows | −41, 21 | The wind pulls the clouds along | Voyager 2 at 30, 9 |

The last column is the place in the design. In the game a character floats there instead, 40 to 45 degrees to the right: Juno at Jupiter and Cassini at Saturn took the place of the Pioneers.

Each planet has its own two colours. Sand-coloured text `#f6ddb0` on the dark one has a contrast of at least 5.7 to 1.

| | Mercury | Venus | Earth | Mars | Jupiter | Saturn | Uranus | Neptune |
|---|---|---|---|---|---|---|---|---|
| Dark | `#4d463f` | `#7d4310` | `#174a7a` | `#8f2d1b` | `#7a3f22` | `#665020` | `#1d5c63` | `#1f3f86` |
| Light | `#cdbda6` | `#f3b057` | `#8ecbe8` | `#f6b45f` | `#efcf9f` | `#f0dca2` | `#a9dde0` | `#8cc0ee` |

## How a place works

The player stands still, so everything far away can be a painting. One picture of 360 degrees is made from the exact place of the player's eyes. The game lays that picture over simple shapes, from that same point.

- **The painting carries the detail:** light, shadows, small stones, haze. The headset calculates none of it.
- **The shapes carry the depth.** When the player leans, near stones move in front of far ones.
- **Two pictures for a place with things nearby.** `_near` has everything in it. `_far` has the same ground and shadows without the near things. The near shapes use the first, the ground and the sky use the second. So there is real ground behind a stone when you lean, not a smear.
- **Real objects stand on top**, with normal light: the robot, the signpost, the deck, the spacecraft, the ice lumps and the moons.

This holds for leaning and for sitting or standing. It does not hold for walking: after about half a metre the painting starts to stretch. The deck and the signpost keep the player in place without a wall.

## Files

`pictures/`: 8192 x 4096 px, straight ahead in the middle of the picture.

| File | For |
|---|---|
| `mercury_far`, `mercury_near`, `mercury_night` | Day in two layers, and the night |
| `venus_far`, `venus_near`, `mars_far`, `mars_near`, `saturn_far`, `saturn_near` | Two layers |
| `earth`, `jupiter`, `uranus`, `neptune` | One layer. `jupiter` is the planet and the sky. |
| `jupiter_near`, `jupiter_cover.png`, `wisps.png` | The clouds around the deck at Jupiter: their colour, how thick they are (white = thick), and four loose wisps |
| `jupiter-flow.png`, `neptune-flow.png` | Direction of the clouds: red = to the right, green = up, 128 = still. Not sRGB. Around the shadow of Io the clouds of Jupiter stand still, because that shadow is part of the picture. |
| `jupiter_night`, `jupiter_night_near`, `jupiter_night_cover.png` | The night side of Jupiter: the sky, the clouds around the deck, and how thick they are |
| `jupiter_night_strikes.png`, `jupiter_night_near_strikes.png` | The light of four strikes of lightning, one each in red, green, blue and alpha. It is the square root of the light, which leaves more steps for faint light. Not sRGB. |
| `jupiter_shadow`, `jupiter_shadow_near`, `jupiter_shadow_cover.png` | In the shadow of the moon Io, when it is dark |
| `jupiter_shadow_sunlight.png`, `jupiter_shadow_near_sunlight.png` | The sunlight that comes and goes: the square root of the light in RGB, and in alpha when it arrives (1 is first, 0 is last) |
| `io_face.png` | Io with its volcanoes, for the eclipse |
| `cloud-lumps.png` | 64 layers of noise in one picture. Unity reads it as a 3D texture, for the clouds that the deck sails through. |
| `flash.png` | A cloud lit from inside, for the lightning on Jupiter. Made by `paint_flash.py`. |

In the `_near` pictures, the parts without near things are blurred. Nothing shows them, and it saves half the file size.

`models/`: metres.

| File | Parts | Origin | Triangles |
|---|---|---|---|
| `mercury.fbx` | `GroundLow`, `Near` | The player's eyes | 26,720 + 22,350 |
| `venus.fbx` | `GroundLow`, `Near` | The player's eyes | 26,720 + 27,240 |
| `mars.fbx` | `GroundLow`, `Near` | The player's eyes | 26,720 + 123,840 |
| `saturn.fbx` | `Near` | The player's eyes | 135,600 |
| `jupiter.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 14,108 + 1,478 |
| `jupiter_night.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 13,826 + 1,414 |
| `jupiter_shadow.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 14,160 + 1,294 |
| `Lantern.fbx` | `LanternFrame`, `LanternGlass` | Under its foot | 1,660 + 284 |
| `Earth_Meadow.fbx` (only in Assets) | `GroundLow`, `Near` | The player's eyes | See `build_meadow.py` |
| `Stars.fbx` (only in Assets) | `Stars`, `Dot` | The player's eyes, 1 m away | 1,594 stars, 2 each |
| `Deck.fbx` | `DeckFloor`, `DeckBody`, `DeckRail` | Middle of the floor, on top of the boards | 28,196 |
| `Mariner.fbx`, `Pioneer.fbx`, `Voyager.fbx`, `Sputnik.fbx` | One each, real size | Middle | 1,368 to 3,896 |
| `Station25.fbx` | The space station, 25 times too small. Scale it by 25. | Middle | 2,908 |
| `Ice.fbx` | `IceA`, `IceB`, `IceC`: loose lumps for Saturn, radius about 1 m. Scale them down. | Middle | 3 x 640 |

`Deck_*.png`, `Craft_*.png`, `Lantern_*.png` and `Ice_*.png` work like `Props_*.png` of the Mars trip: Surface has red = dark corners, green = roughness, blue = metal, and is not sRGB. The dishes point to -Y in Blender, which becomes the front (-Z) in Unity, like the other props. For this, "Bake Axis Conversion" must be on in the import settings of every model.

**Make them again** after a change, from `source/`:

```bash
clang++ -O3 -std=c++17 paint_space.cpp -o paint_space && ./paint_space jupiter 8192 out/
```

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_land.py -- mars 8192 24 out/
```

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_craft.py -- 4096 8 out/ deck
```

- To try another viewpoint for Jupiter: `LOOK=test HEIGHT=1.05 ./paint_space jupiter 3072 out/` makes three quick pictures. `HEIGHT` is the distance to the middle of the planet, in radii.
- The clouds around the deck at Jupiter: `./paint_space clouds 8192 out/`, `./paint_space wisps 1024 out/`, then `python3 prep_clouds.py out/ ready/ jupiter`, and `build_clouds.py` in Blender with `-- ready/jupiter_shape.npz ready/jupiter`. In `clouds()`, `edge` is the list with how high the clouds rise in each direction.
- The night side: `./paint_space night 8192 out/` (4 minutes) and `./paint_space flashes 4096 out/` (20 seconds), then the same two steps with `jupiter_night`. To change only the lightning, `flashes` is enough.
- The shadow of Io: `./paint_space shadow 8192 out/` (6 minutes) and `./paint_space sunlight 4096 out/` (2.5 minutes), then the same two steps with `jupiter_shadow`. `python3 io_face.py io_face.png` draws the moon.
- The lanterns: `-P build_craft.py -- 512 48 out/ lantern`. `cloud-lumps.png`, and the first thunder: `python3 sounds.py out/`. The game has the [thunder of ElevenLabs](../Sound/README.md#things-places-and-games) now.
- `paint_space` also makes `stars`, `earth`, `saturn`, `uranus` and `neptune`. Make `stars` and `saturn` before the landings, because `build_land.py` uses them. Earth also needs a small map of Europe (NASA Blue Marble) as a third argument.
- `build_ice.py` makes the loose lumps of ice: `-P build_ice.py -- 1024 out/`.
- Mercury needs a second run with `night` at the end.
- One picture at full size takes 2 to 3 minutes. Use 2048 to try something.
- The hangouts of the spacecraft: `./paint_space saturn_gap 8192 out/`, `uranus_voyager` and `neptune_voyager`. For Mercury: `./paint_space stars 4096 out/`, then `-P build_land.py -- mercury 8192 32 out/ crater`. It paints in eight strips. A sky of 8192 costs 4 GB of memory, so use the small one.
- The meadow on Earth: `-P build_land.py -- earth 8192 24 out/`, then `python3 meadow_pictures.py out/ ready/`. The stars: `-P build_stars.py -- out/`.
- With 0 instead of 24, `build_land.py` only makes the shapes. That takes half a minute.
- Mars reads the rover from `Assets/Art/Models/curiousity.blend` and does not change it.

## Building it in Unity

| ![Saturn in Unity](images/saturn-in-unity.jpg) | ![Jupiter in Unity](images/jupiter-in-unity.jpg) |
|---|---|
| Saturn | Jupiter |

All eight planets have a landscape since 24 December 2026. Mars has a real one, the other seven are painted. Each has a character to meet, see [the ones you meet](../Characters/README.md).

| Part | What it does |
|---|---|
| `Assets/Art/Places/` | The pictures, models and materials of the places, the deck, the spacecraft and the ice |
| `Assets/Resources/Places/` | One prefab for each place. Its origin is the middle of the floor. `Painting` holds everything that belongs to the painting. |
| `PaintedPlace` in the settings of a planet | The name of that prefab. The game loads it while the ticket comes out of the machine, and takes it out of memory on the way back. |
| `PaintedPlaceView` | On arrival it turns the place to where the player looks, and moves the painting to the player's eyes. After a recenter it puts the player back on the deck. |
| `SolAR/Painted` | The painting on the shapes. It takes the direction from the origin of the shape, **not from the camera**, or leaning does nothing. |
| `SolAR/Painted Sky` | The far picture as a skybox. It turns along with `_PaintingTurn`. With "They stream" on, the clouds in it move. |
| `SolAR/Painted Clouds` | The clouds around the deck at Jupiter. Thick clouds are solid, so the headset does not draw what is behind them. Only the edges are see-through. |
| `DriftingWispsView`, `SolAR/Wisp` | Loose wisps of cloud that drift past under and around the deck, and turn to the player |
| `DriftingLumpsView`, `Floating`, `LightningView` | The loose ice, the slow movement of the spacecraft, and the lightning |
| `HasFog` in the settings of a planet | Off for painted places: the haze is already in the picture |

**For the next planet:**

1. Make a prefab in `Assets/Resources/Places/`. The easiest way is a copy of `Jupiter.prefab`: one layer, on the deck.
2. Fill in `PaintedPlace` and `PlanetWelcomeDialog` **at the same time**. With only the first, `PrintedWords` asks for the text of a welcome dialog that is not there. All words are printed together at the start, so that would break the signs and posters of every planet.
3. **Never point straight at a place, or at one of its pictures, from the settings or the scene.** Then its pictures are always in memory.
4. On a deck, leave `Terrain` empty in `PlanetSurfaceView`. The signpost then stands on the floor, without the heap of sand.
5. Put the light that hits the signs in `_planetShine` of `PaintedPlaceView` when the sun is behind them, as at the Earth.
6. Not built yet: blending to a night picture (Mercury), clouds that slide (Venus), the five moons (Uranus). Satellites cross the sky above the meadow on Earth, but not in orbit.

**Painted ground** (Mercury, Venus) was seen from eyes 1.45 m above it. `_painterHeight` tells `PaintedPlaceView` to make the painting smaller or larger until the ground is under the feet of this player. From the middle that looks the same. `SolAR/Painted Ground` lets the shadows of the real objects fall on it.

**Venus in the game has no painted lander**, because Venera 13 stands there as a character. Add `empty` at the end of the command of `build_land.py` for that version.

**Venus has seven places since 25 December 2026,** and every one has its own painting. They all come from one landscape, also a new one of the landing place. So `venus_far`, `venus_near` and `venus.fbx` in this folder are the old version. The [Venus trip](../Trips/Venus/README.md#making-the-places-again) tells how to make the new ones, and how a planet can have more than one painted place.

**Streaming clouds:** the shader moves two copies of the picture along with the wind and blends between them. `Reach` is how far the fastest clouds move in one round, in parts of the picture.

| | Scale of the map | Speed | Reach = scale × speed | Round |
|---|---|---|---|---|
| Jupiter | 0.02817 | 0.24 | 0.0068 | 18 s |
| Neptune | 0.04379 | 0.42 | 0.0184 | 9 s |
| Neptune, the dark storm | 0.02332 | 0.42 | 0.0098 | 9 s |

**How close is close enough?** The first Jupiter was painted from 18,700 km. The planet looked like a ball in front of you, and that felt like space, not like a visit. From 3,600 km the planet fills the view, but there was still nothing around the deck. What made it feel like a visit is a layer of cloud close by, with depth. Remember this for Uranus and Neptune. From even lower, you no longer see that the storm is round.

**Clouds around the deck (Jupiter):** the painter also writes how far away each cloud is, from 6 to 45 m. `prep_clouds.py` makes a sheet around the player from those distances, so near clouds move in front of far ones when you lean. The clouds drift 3.5 cm per second. They move in metres and not in degrees, so near ones pass faster. Keep them slow: a whole view that moves fast makes people dizzy. Leave the front open, and keep wisps at least 2.6 m from the middle of the deck, or the rail cuts them in two. At the storm they stay 4.4 m away between 25 and 65 degrees to the right, from the time that Juno was there. On the night side it is 82 degrees to the right.

**Light at Jupiter:** the painted sun is low on the left. The light on the deck comes from a bit higher and more from behind the player, or the signs get too dark.

### Sailing to another place (Jupiter, Saturn, Uranus and Neptune)

![Asking, in the clouds, arriving, and the night side](images/jupiter-sailing.jpg)

A painting only looks right from one point, so the deck can't really move through it. Point at something far away, and the robot asks if you want to go there. Say yes, and the deck sails into a bank of clouds. While you see nothing else, the game puts the next painting around you. It takes about 8 seconds: 3 to close, 1.8 in the clouds, 3.4 to open. With "Darken edges while moving" on, which is the default, the edges of the view close and open together with the clouds (`ComfortVignetteView`).

| Stop | What you see | From here to |
|---|---|---|
| `Jupiter_Storm` | The Great Red Spot. The player lands here. | The night side, 80 degrees to the right, and the shadow of Io, 53 degrees to the left |
| `Jupiter_Night` | Dark towers of cloud with lightning, and Juno. The last daylight glows on the left. Four lanterns on the rail light up. | The red storm, 74 degrees to the left |
| `Jupiter_Shadow` | Dusk in the shadow of the moon Io, which hides the Sun. Now and then sunlight rolls over the clouds from the left, and goes back. The lanterns are lit. | The red storm, 88 degrees to the right |

The other three planets have two places each. The player lands at the first, and the spacecraft is at the second. You see it from the first, 42 degrees to the right (see [Meeting them](../Characters/README.md#meeting-them)).

| Stop | What you see | Painted with |
|---|---|---|
| `Saturn_Rings`, `Saturn_Gap` | On top of the ice of the rings, and in the gap below them: Saturn fills the view, and the rings go over your head | `paint_space saturn`, `saturn_gap` |
| `Uranus_View`, `Uranus_Clouds` | Uranus as a ball with its rings, and so close that it fills the view | `uranus`, `uranus_voyager` |
| `Neptune_Ribbons`, `Neptune_Spot` | Ribbons of white cloud, and the dark storm of 1989 with its bright edge | `neptune`, `neptune_voyager` |

Space has no clouds, and neither has the gap of Saturn. The clouds around the deck are only there to hide the change of the painting. They have the colours of the planet.

- **The deck, the signpost and the player never move or turn.** Only the clouds go past, at 1.6 m per second at most. That should help against dizziness. Judge it in the headset.
- **The directions stay the same.** The storm is always straight ahead and the night is always to the right and the shadow to the left, so sailing back feels like going back.
- **Each stop is a prefab of its own**, with a `PaintedStopView`. `Jupiter.prefab` has the deck, the lanterns, the clouds and the wind. Only the pictures of the present stop stay in memory. For a moment during the trip there are two.
- **The clouds are a ball with a radius of 3.3 m around the deck** (`CloudBankView`, `SolAR/Cloud Bank`). What is on the deck stays visible. Don't make the ball smaller: when a tall player stands at the rail, the sign of the robot reaches up to 3.4 m from the middle. A neighbor outside would stick out of the clouds, so Juno flies away first and comes back late. Unity has two balls: `Sphere.fbx` has a radius of 1, the usual `New-Sphere.fbx` of 0.5. With the wrong size, Juno is cut in two at the edge of the clouds.
- After a recenter the player stays at the present stop. "Back to space" also works in the middle of a trip.

**For the next stop:** make a prefab with `PaintedStopView` in `Assets/Resources/Places/`. Make a landmark in `Assets/Settings/Landmarks/` with the name of that prefab in `PaintedStop`, and add it to `Stops` in the settings of the planet. Then put that landmark in the stops that you can sail from. Keep 30 degrees free between a landmark and the signpost.

**Lightning on the night side** is painted light, added to the painting (`ThunderstormView`, `LightningFlash`). A strike lights the clouds, and also the deck and the signs a little. Thunder follows after 0.35 to 2.2 seconds, from the side of the strike.

**Lightning** flashes twice and then rests for at least a second. Keep it below three flashes in one second: faster flicker can make some people ill.

**Room for the signpost and the robot:** the game puts the signpost 1.04 m away, 16 degrees to the right, and the sign of the robot 1.05 m away, 22 degrees to the left. Both fit in the free circle that `build_land.py` keeps without stones (75 cm around a point 1.1 m ahead), and on the deck.

**Shadows of the real objects** fall on `GroundLow` with a second material that only darkens. Make them as dark as the painted ones: 86% on Mercury, 62% on Mars and 16% on Venus.

**Light for the real objects:** one main light from the direction of the Sun. The shader of the props has its own soft light besides, so the signs at Saturn are easy to read. On Mars and Mercury the Sun is behind the signs, so check them there.

### The meadow on Earth

![The meadow](../Trips/Earth/images/meadow.jpg)

Point at the land below the deck, and the deck sinks through the clouds. It lands in a meadow at the foot of the Alps, on an evening in October 1957. The game [Listen](../Trips/Earth/README.md) is played there.

| Stop | What you see | From here to |
|---|---|---|
| `Earth_Orbit` | As before: the Alps, Italy, and the space station. The player lands here. | The meadow, 12 degrees to the left and 21 down. The four places below |
| `Earth_Meadow` | Dusk. A farm with light in the windows, a haystack, a lake, snow on the mountains, and the stars. The lanterns are lit. | Orbit, 55 degrees to the left and 28 up |
| `Earth_Lights` | Night in Lapland: snow, pines, a house with light in the windows, stars and northern lights. The lanterns are lit. | Orbit, 62 to the left and 40 up |
| `Earth_Sea` | The bottom of the Mediterranean: white sand, seagrass, rocks, old jars, and a school of fish. | Orbit, 38 to the right and 46 up |
| `Earth_Dish` | Dusk on the plains near Madrid, with a dish of 70 metres. The lanterns are lit. | Orbit, 6 to the left and 44 up |
| `Earth_Moon` | The Moon, with a lander, a rover and footprints. | Orbit, 47 to the right and 35 up. There you see the Earth |

The last four are [places in the distance](../Trips/Earth/README.md#places-in-the-distance), for who is curious.

It works like sailing at Jupiter, with these differences:

- **The clouds go up past the deck** on the way down, and down on the way back. `Climb` in the settings of a landmark sets this, from -1 to 1.
- **The deck really comes down on the grass.** While the clouds are closed, the ground hangs 3.2 m lower, below the ball of clouds. Otherwise the grass would stick into it. It is there just before the last clouds are gone, with a thud (`_land` and `_touchdown` in `PaintedStopView`).
- **The ground is 33 cm below the floor of the deck.** `PainterHeight` and `GroundBelowDeck` do what `_painterHeight` does on Mercury: they make the painting fit the height of the player.
- **The stars are not in the painting**, because they turn during the game. `SolAR/Stars` draws them as small squares. `Earth_Meadow_OpenSky.png` says where the sky is open, so a star goes out behind a tree or a cloud. In a painting of 23 pixels per degree they would be blurred too.
- Say 1957 and not "today" there. The space station and the other satellites were not in the sky yet.

### What it costs on a Quest 3

The triangles and draw calls come from the try-out page. The memory is calculated. Nothing is measured on a headset. The app grew from about 86 MB to 127 MB with Saturn. Jupiter adds 8 MB more, the clouds around its deck about 25 MB before compression, and the night side about 57 MB before compression. The Mars landmarks came in between and are not counted here.

| | |
|---|---|
| One picture, ASTC 6x6 with mipmaps | 20 MB |
| One place | 20 MB (one layer), 40 MB (two layers), 45 MB (Jupiter with its clouds), 57 MB (the night side of Jupiter, or the shadow of Io), 60 MB (Mercury with its night). For a few seconds during a trip at Jupiter: about 100 MB. |
| Deck textures at 4096 px | 30 MB, or 7 MB at 2048 px |
| Triangles in the try-out | 60,000 to 265,000, shadows included. Saturn has the most. |
| Draw calls in the try-out | 12 to 16, shadows included |
| Sharpness | 23 pixels per degree. The screens show about 25. |

- Only the place that the player visits is in memory. In Unity on the Mac this works for Saturn and Jupiter. Check in the headset that the picture stays steady while a place loads.
- `GroundLow` must face up. If it faces down you do not notice it, because the sky shows the same painting. Then the shadows are gone too. So look once at the bare shapes, without the painting.
- Set the maximum texture size to 8192 for Android. Unity makes it 2048 by default, and that looks blurred.
- For comparison: the present Mars, a real terrain, runs at 72 frames per second on a Quest 3 with about 4.5 ms per frame on the GPU. The session that built the Mars trip measured this.
- The clouds of the trip fill the whole view, and each pixel looks up noise in five layers. If the headset drops frames there, start with fewer layers.
- Test shadows first. If 72 frames per second is not possible, keep only the shadow of the signpost.

### The shadow of Io

![In the shadow of Io](images/jupiter-io-shadow.jpg)

From the storm the shadow is 53 degrees to the left. `MovingShadowView` changes one number, `_SunlightReach`. It decides how far the sunlight has come over the clouds, where the Sun is behind Io (`Eclipse.shader`), and how light the deck is.

Real: the shadow is about 3,600 km wide, as wide as Io, and inside it there is a full solar eclipse ([NASA](https://science.nasa.gov/photojournal/moon-shadow)). Io looks almost six times as wide as the Sun.

Not real:

- Io and the Sun are drawn about four times too large.
- The shadow takes about 10 minutes to pass, once in 1.8 days. Here the light comes about twice a minute, and goes back instead of the shadow passing on.
- The real edge is about 600 km wide, so the light would come slowly everywhere at once.

The robot moves to the other side when it would otherwise block the hand that points at a landmark (`RobotOnPlanetView`). On Mars there is one direction to land in where it still blocks the right hand. The left hand works there.

## Words

What the robot says on arrival, two short lines each. Since 25 December 2026 these are words low in view and not a sign, and some of them changed: [Stories and voices](../Characters/Stories.md). The guesses were never made.

| Planet | Sign | Guess | Answer |
|---|---|---|---|
| Mercury | The Sun looks huge, and the sky is black! | The day here reaches 430 °C. How cold does the night get? | −180 °C |
| Venus | Hotter than an oven, and it never cools down! | Is it hotter here than on Mercury, which is closer to the Sun? | Yes, 464 °C |
| Earth | Look down there: that is home! | How often does the space station go around Earth in one day? | 16 times |
| Mars | This is Mars, the red planet! | Could you breathe here? | No |
| Jupiter | Only clouds, no ground! | How many Earths fit side by side across Jupiter? | 11 |
| Saturn | The rings are lumps of ice! | Where did the Huygens probe land in 2005? | On the moon Titan |
| Uranus | It fell over! The rings stand up like a hoop. | How many spacecraft have been here? | One |
| Neptune | Hold on to the rail: this is the windiest planet! | How long does one year take here? | 165 Earth years |

The signs of Mars, Saturn and Jupiter are tried in the game: 23 to 29 characters, on two lines. **A sign has two lines of about 14 letters.** Longer texts need a third line and fill the whole board. Of the other five, only the one for Earth is close (30 characters). The rest have 41 to 49, so shorten those first.

The guesses come from the design document, except the one for Neptune. The document has one trip for Uranus and Neptune together, so that one is new.

## Real, and not real

The game is for learning, so the player must be able to trust it. "What is real?" in the try-out tells this to the player too.

**Real:**

- The size of the Sun in each sky, and how big each planet looks from this place.
- The size of the spacecraft and of the space station (109 m).
- The colours of Uranus and Neptune. The dark blue Neptune in old books comes from pictures with extra contrast.
- The blue evening on Mars. The flat rocks and the orange light on Venus.

**Changed so that you can see it:**

- The rings of Uranus are drawn wider.
- All moons are drawn larger: those of Uranus six times, the others up to about four times.
- The air on Venus is clearer. In reality the haze would hide the volcano more.
- Everything moves faster. Uranus' moon Miranda goes around in less than two minutes instead of 1.4 days.
- Dark places are brighter. Neptune gets about 900 times less sunlight than Earth.
- The deck at Jupiter hangs in the clouds and sees the whole storm at the same time. In reality that is not possible: from the height where the storm looks like this, all clouds are far below you. The air above the edge of the planet is drawn thicker too.
- The night side is brighter than in reality, and you see the bolts from close by. The deck gets there in 8 seconds. In reality it is many thousands of kilometres away.
- The spacecraft are much closer than they ever were to the ground, and they come from different years. Pioneer 10 passed Jupiter at about 130,000 km. The distance to the storm is real: Juno came within about 3,500 km of the clouds.

**Made up:** the exact stones, craters and clouds, and the deck.

Sources, checked on 23 December 2026:
[Mercury](https://science.nasa.gov/mercury/facts/) ·
[its cliffs](https://science.nasa.gov/photojournal/the-incredible-shrinking-mercury/) ·
[Venus](https://science.nasa.gov/venus/venus-facts/) ·
[its volcanoes](https://www.jpl.nasa.gov/news/nasas-magellan-data-reveals-volcanic-activity-on-venus/) ·
[all planets in figures](https://nssdc.gsfc.nasa.gov/planetary/factsheet/) ·
[space station](https://www.nasa.gov/international-space-station/space-station-facts-and-figures/) ·
[Sputnik 1](https://www.nasa.gov/image-article/oct-4-1957-sputnik-dawn-of-space-age/) ·
[Mars](https://science.nasa.gov/mars/facts/) ·
[Murray Buttes](https://www.jpl.nasa.gov/news/full-circle-vista-from-nasa-mars-rover-curiosity-shows-murray-buttes/) ·
[Curiosity](https://science.nasa.gov/mission/msl-curiosity/) ·
[Jupiter](https://science.nasa.gov/jupiter/jupiter-facts/) ·
[how low Juno flew](https://www.jpl.nasa.gov/news/nasas-juno-spacecraft-completes-flyby-over-jupiters-great-red-spot/) ·
[Saturn](https://science.nasa.gov/saturn/facts/) ·
[Uranus](https://science.nasa.gov/uranus/facts/) ·
[Neptune](https://science.nasa.gov/neptune/neptune-facts/) ·
[the colour of Neptune](https://www.ox.ac.uk/news/2024-01-05-new-images-reveal-what-neptune-and-uranus-really-look-0)

## State

All eight planets can be visited. Judge Saturn and Jupiter first in the headset: Saturn has the most triangles, and Jupiter has the heaviest sky. If both run at 72 frames per second, the others will too.

Mars is not painted. It has landmarks that the player can travel to, and a painting only looks right from one place.

## Still open

- **Judge on the headset:** the sharpness, how high the deck feels above Jupiter and Neptune, and whether the stones near your feet look right in stereo.
- **Afraid of heights?** The deck has a floor without holes and a rail at 80 cm. If it still feels too high, make the floor wider or the rail higher.
- **Sound:** only Jupiter has some: wind while the deck sails, and thunder on the night side. Space is silent, so on the deck you should hear only the wood, the robot and your own radio. Venus and Mars have air, so they can have wind.
- **More stops at Jupiter:** only inside the red storm is left.
- **The Moon:** not a planet, but children will ask for it.
