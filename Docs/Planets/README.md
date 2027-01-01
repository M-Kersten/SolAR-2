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

How the planets look in the room of the player, before the trip: [the solar system in the room](solar-system.md).

The Moon is not a planet and is not included. It could use the same method as Mercury.

## The eight places

Directions are yaw and pitch in degrees from straight ahead. Yaw goes to the right.

| Planet | What you see | Sun | What moves | To find |
|---|---|---|---|---|
| Mercury | Grey craters under a black sky, a cliff of about 560 m high on the right. Since 29 December 2026 there are five [other places](../Trips/Mercury/README.md#places-in-the-distance) to travel to | −50, 15, three times as wide as on Earth | The Sun sets: day turns into night, with Venus and Earth as bright dots | Mariner 10 at 21, 21 |
| Venus | Flat cracked rock in orange light, a volcano in the haze. Since 25 December 2026 the player travels to Venera 13, and to five [other places](../Trips/Venus/README.md#places-in-the-distance) | Not visible, light from everywhere | The clouds slide over | Venera 13 at −21, −5 |
| Earth | The Alps, Italy and the Mediterranean, 410 km below | 38, 24 | The space station drifts by, satellites cross the sky | Nobody. Sputnik 1 is in the meadow |
| Mars | Evening in Gale crater: red buttes, Mount Sharp, a blue glow around the Sun | −34, 9 | A dust devil | Curiosity at 28, −3 |
| Jupiter | You are in the clouds: a layer of cloud under the deck, high banks on the left, on the right and behind you. In front the view is open to the Great Red Spot | −91, 10 | Clouds drift past the deck, the storm turns, lightning on the dark side on the right | Pioneer 10 at 41, 9 |
| Saturn | Inside the rings: lumps of ice up to the horizon, the planet behind them | −118, 16 | Lumps of ice drift past | Pioneer 11 at 31, 12 |
| Uranus | A calm pale ball on its side, the rings stand up like a hoop | −114, 19, almost straight above the pole | The planet turns, two moons go around it while Miranda waits just above it, and stones of its rings go past the deck | Voyager 2 at 37, 13 |
| Neptune | Just above the clouds: long white ribbons that float high above the blue, with shadows | −41, 21 | The ribbons and the blue below them go in opposite directions | Voyager 2 at 30, 9 |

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
| `jupiter-flow.png` | Direction of the clouds: red = to the right, green = up, 128 = still. Not sRGB. Around the shadow of Io the clouds of Jupiter stand still, because that shadow is part of the picture. |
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
| `mercury.fbx`, `mercury_crater.fbx` | `GroundLow`, `Near`, `Rim` | The player's eyes | Plain 64,605 + 74,248 + 4,686, crater 65,653 + 73,160 + 4,596 |
| `venus.fbx` | `GroundLow`, `Near` | The player's eyes | 26,720 + 27,240 |
| `mars.fbx` | `GroundLow`, `Near` | The player's eyes | 26,720 + 123,840 |
| `saturn.fbx` (not in Assets any more) | `Near` | The player's eyes | 135,600 |
| `jupiter.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 14,108 + 1,478 |
| `jupiter_night.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 13,826 + 1,414 |
| `jupiter_shadow.fbx` | `CloudsSolid`, `CloudsEdge` | The player's eyes | 14,160 + 1,294 |
| `Neptune_Bank.fbx`, `Neptune_Spot_Bank.fbx`, `Uranus_Bank.fbx` (only in Assets) | `CloudsSolid`, `CloudsEdge` | The player's eyes | 13,000 + 1,500 each |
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
- The deep and the north pole of Jupiter: `./paint_space deep 8192 out/` and `./paint_space pole 8192 out/`, with `deepflashes`, `front_deep`, `front_deepflashes` and `poleglow` for their light and the clouds close by. Io, Europa and its sea come from Blender: see [making the places again](../Trips/Jupiter/places.md#making-the-places-again).
- The shadow of Io: `./paint_space shadow 8192 out/` (6 minutes) and `./paint_space sunlight 4096 out/` (2.5 minutes), then the same two steps with `jupiter_shadow`. `python3 io_face.py io_face.png` draws the moon.
- The lanterns: `-P build_craft.py -- 512 48 out/ lantern`. `cloud-lumps.png`, and the first thunder: `python3 sounds.py out/`. The game has the [thunder of ElevenLabs](../Sound/README.md#things-places-and-games) now.
- `paint_space` also makes `stars`, `earth`, `saturn`, `uranus` and `neptune`. Make `stars` and `saturn` before the landings, because `build_land.py` uses them. Earth also needs a small map of Europe (NASA Blue Marble) as a third argument.
- Uranus and Neptune in the game: see [Two layers of cloud](#two-layers-of-cloud-uranus-and-neptune).
- `build_ice.py` makes the loose lumps of ice: `-P build_ice.py -- 1024 out/`.
- Mercury needs a second run with `night` at the end. Its blocks, ledges and streaks of dust are in `mercury_land.py`, and `ready_mercury.py` makes the jpg files. [What moves there](../Trips/Mercury/README.md#the-land) is worked out by `mercury_roll.py`.
- One picture at full size takes 2 to 3 minutes. Use 2048 to try something.
- The hangouts of the spacecraft: `./paint_space saturn_gap 8192 out/`, `uranus_voyager` and `neptune_voyager`. For Mercury: `./paint_space stars 4096 out/`, then `-P build_land.py -- mercury 8192 32 out/ crater`. It paints in eight strips. A sky of 8192 costs 4 GB of memory, so use the small one.
- The meadow on Earth: `-P build_land.py -- earth 8192 24 out/`, then `python3 meadow_pictures.py out/ ready/`. After that the night in it has to be made again too: `compose.py` in [the way home](../Trips/Home/README.md). For the plants close by, see [below](#plants-close-by). The stars: `-P build_stars.py -- out/`.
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
| `SolAR/Painted Clouds` | The clouds around the deck at Jupiter. Thick clouds are solid, so the headset does not draw what is behind them. Only the edges are see-through. Also for clouds that stand still or sway (`_STILL`), a planet that turns (`_PLANET`), shade that slides over them (`_SHADE`) and the shadow of the deck (`_DECK`): see [Depth at Jupiter and Saturn](#depth-at-jupiter-and-saturn) |
| `SolAR/Painted Ice` | The lumps of ice in the rings of Saturn: each moves around its own middle |
| `DriftingWispsView`, `SolAR/Wisp` | Loose wisps of cloud that drift past under and around the deck, and turn to the player |
| `DriftingLumpsView`, `Floating`, `LightningView` | The loose ice, the slow movement of the spacecraft, and the lightning |
| `HasFog` in the settings of a planet | Off for painted places: the haze is already in the picture |
| `NightfallView`, `_Nightfall` | The evening in the meadow becomes night, only for [the way home](../Trips/Home/README.md). `_Nightfall` goes from 0 to 1. The painted shaders make the land dark and blue then, and leave the windows of the house lit. `Painted Sky` blends to a second picture (`_NIGHT`). On all other places it is 0 |

**For the next planet:**

1. Make a prefab in `Assets/Resources/Places/`. The easiest way is a copy of `Jupiter.prefab`: one layer, on the deck.
2. Fill in `PaintedPlace` and `PlanetWelcomeDialog` **at the same time**. With only the first, `PrintedWords` asks for the text of a welcome dialog that is not there. All words are printed together at the start, so that would break the signs and posters of every planet.
3. **Never point straight at a place, or at one of its pictures, from the settings or the scene.** Then its pictures are always in memory.
4. On a deck, leave `Terrain` empty in `PlanetSurfaceView`. The signpost then stands on the floor, without the heap of sand.
5. Put the light that hits the signs in `_planetShine` of `PaintedPlaceView` when the sun is behind them, as at the Earth.
6. Not built yet: blending to a night picture (Mercury), clouds that slide (Venus), two of the five moons (Uranus). Satellites cross the sky above the meadow on Earth, but not in orbit.

**Painted ground** (Mercury, Venus) was seen from eyes 1.45 m above it. `_painterHeight` tells `PaintedPlaceView` to make the painting smaller or larger until the ground is under the feet of this player. From the middle that looks the same. `SolAR/Painted Ground` lets the shadows of the real objects fall on it.

**Venus in the game has no painted lander**, because Venera 13 stands there as a character. Add `empty` at the end of the command of `build_land.py` for that version.

**Venus has seven places since 25 December 2026,** and every one has its own painting. They all come from one landscape, also a new one of the landing place. So `venus_far`, `venus_near` and `venus.fbx` in this folder are the old version. The [Venus trip](../Trips/Venus/README.md#making-the-places-again) tells how to make the new ones, and how a planet can have more than one painted place.

**Streaming clouds:** the shader moves two copies of the picture along with the wind and blends between them. `Reach` is how far the fastest clouds move in one round, in parts of the picture.

| | Scale of the map | Speed | Reach = scale × speed | Round |
|---|---|---|---|---|
| Jupiter | 0.02817 | 1.0 | 0.028 | 14 s |
| Neptune | 0.04379 | 0.42 | 0.0184 | 9 s |
| Neptune, the dark storm | 0.02332 | 0.42 | 0.0098 | 9 s |

**How close is close enough?** The first Jupiter was painted from 18,700 km. The planet looked like a ball in front of you, and that felt like space, not like a visit. From 3,600 km the planet fills the view, but there was still nothing around the deck. What made it feel like a visit is a layer of cloud close by, with depth. Uranus and Neptune have such clouds now too. From even lower, you no longer see that the storm is round.

**Clouds around the deck (Jupiter):** the painter also writes how far away each cloud is, from 6 to 45 m. `prep_clouds.py` makes a sheet around the player from those distances, so near clouds move in front of far ones when you lean. The clouds drift 3.5 cm per second. They move in metres and not in degrees, so near ones pass faster. Keep them slow: a whole view that moves fast makes people dizzy. Leave the front open, and keep wisps at least 2.6 m from the middle of the deck, or the rail cuts them in two. At the storm they stay 4.4 m away between 25 and 65 degrees to the right, from the time that Juno was there. On the night side it is 82 degrees to the right.

**Light at Jupiter:** the painted sun is low on the left. The light on the deck comes from a bit higher and more from behind the player, or the signs get too dark.

### Sailing to another place (Jupiter, Saturn, Uranus and Neptune)

![Asking, in the clouds, arriving, and the night side](images/jupiter-sailing.jpg)

A painting only looks right from one point, so the deck can't really move through it. Point at something far away, and the robot asks if you want to go there. Say yes, and the deck sails into a bank of clouds. While you see nothing else, the game puts the next painting around you. It takes about 8 seconds: 3 to close, 1.8 in the clouds, 3.4 to open. With "Darken edges while moving" on, which is the default, the edges of the view close and open together with the clouds (`ComfortVignetteView`).

| Stop | What you see | From here to |
|---|---|---|
| `Jupiter_Storm` | The Great Red Spot. The player lands here. | The night side, 80 degrees to the right. The shadow of Io, 53 degrees to the left. Io and Europa, high on the right and on the left. The deep, behind you on the left |
| `Jupiter_Night` | Dark towers of cloud with lightning, and Juno. The last daylight glows on the left. Four lanterns on the rail light up. | The red storm, 74 degrees to the left, and the north pole, 52 degrees to the right |
| `Jupiter_Shadow` | Dusk in the shadow of the moon Io, which hides the Sun. Now and then sunlight rolls over the clouds from the left, and goes back. The lanterns are lit. | The red storm, 88 degrees to the right |
| `Jupiter_Io` | The shore of a lake of lava on the moon Io, with Jupiter in the sky | The red storm and Europa |
| `Jupiter_Europa` | The ice of the moon Europa, with a deep crack | The red storm, Io, and the ocean in the crack |
| `Jupiter_Ocean` | The sea below that ice | Europa, straight up |
| `Jupiter_Deep` | A canyon between the clouds, without an end | The red storm |
| `Jupiter_Pole` | Nine storms, and the red light above them | The night side |

The last five are there since 29 December 2026, and open after the story: see [the places around Jupiter](../Trips/Jupiter/places.md). To Io and Europa the deck goes up through the clouds, and to the ocean and the deep it goes down.

The other three planets had two places each. Since 29 December 2026 Saturn has [five more](../Trips/Saturn/places.md), and so has [Uranus](../Trips/Uranus/places.md). [Neptune](../Trips/Neptune/places.md) followed on 30 December, and there the way to the second place goes through a thunderstorm. The player lands at the first, and the spacecraft is at the second. You see it from the first, 42 degrees to the right (see [Meeting them](../Characters/README.md#meeting-them)).

| Stop | What you see | Painted with |
|---|---|---|
| `Saturn_Rings`, `Saturn_Gap` | On top of the ice of the rings, and in the gap below them: Saturn fills the view, and the rings go over your head | `paint_space saturn`, `saturn_gap` |
| `Saturn_Waves` | A narrow gap in the rings, where a small moon makes waves and you surf on them. From the rings, 60 degrees to the left | `paint_saturn waves`. The ring itself is not a painting: it moves |
| `Saturn_Enceladus`, `Saturn_Titan`, `Saturn_Iapetus` | On three moons: fountains, methane rain, and black and white ice. From the rings, 46 degrees to the left, 48 and 71 to the right | Blender, and `paint_saturn` for the skies |
| `Saturn_Harp` | High above the north pole, with all rings around the planet. From the gap, 19 degrees to the left and high up | `paint_saturn harp` |
| `Uranus_View`, `Uranus_Clouds` | Uranus as a ball with its rings, and so close that it fills the view | `paint_layers`, see below |
| `Uranus_LongDay` | The clouds at the north pole, where a day takes 42 years. From the first place, 11 degrees to the left | `paint_long_day`, five times, with light from five sides |
| `Uranus_Bump` | Uranus as it was billions of years ago, just before it fell over. From the first place, high up | `paint_bump`. The planets are balls that turn |
| `Uranus_Miranda`, `Uranus_OtherHalf` | On the moon Miranda: at its highest cliff, and where the map of it stops. From the first place, through the moon just above the planet | `paint_miranda`, `paint_other`. The cliff is a shape of its own, because it goes up |
| `Uranus_Diamonds` | A dark sea with icebergs of diamond, deep in the planet. From the cloud tops, through the dark spot | `paint_diamonds` |
| `Neptune_Ribbons`, `Neptune_Spot` | Ribbons of white cloud, and the dark storm of 1989 with its bright edge | `paint_layers`, see below |
| `Neptune_Gale` | Between two walls of cloud, where the wind is fastest. The painting streams past. From the first place, through the torn cloud ahead | `paint_neptune`, and a picture of the wind that says how fast every cloud goes |
| `Neptune_Giant` | Inside a thunderstorm at night, lit by flashes and by one lamp. From the dark storm, through the storm itself | `paint_neptune`, with the light of every flash as a picture of its own, and how far away every cloud is |
| `Neptune_Triton`, `Neptune_LastDay` | On the moon Triton: at its south pole, and again in more than three billion years. From the first place through the moon, and from there through the tall tower of ice | `stop_triton`. On the last day the ground is a shape that breaks |
| `Neptune_Dark` | Behind the planet, where the Sun is hidden. From the first place, through the small moon behind the player | Only stars. The planet and its ring are drawn by the game |

**A stop can have another side.** In the game at [Uranus](../Trips/Uranus/README.md) the deck goes behind the planet, where the Sun is hidden and the rings light up. That is not a place to point at: the story asks for it, with `GoAround` and `ComeAround` of `SailingDeckView`. The other side is a second `PaintedStopView` in the same prefab, here `DarkSide` in `Uranus_Clouds`. It is only a sky: the clouds and the planet of the first side are hidden there. The picture of the rings is a separate strip that `RingSky.shader` bends around the planet.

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

### Travelling: leaving, landing and the deck

**Leaving** (`DepartureView`, in `TripProps.prefab`). After the ticket, and after what the robot says, there are 1.8 seconds before the view turns black. `PlanetModel.OnLeaving` starts them. The room and the player stay still the whole time.

| Seconds | What happens |
|---|---|
| 0 | The robot rolls up the poster and puts it in its backpack. It gets dark in 1.3 s (`TripDusk.shader`): only the planet and what is next to it stay light. |
| .3 | The robot flies to a free place next to the planet, over the sun if that is in the way. |
| .6 | Fine dust streams past, up to 2.8 m/s, in a tube around the line to the planet. Never closer than .9 m to that line. With "Darken edges" on: half as much and half as fast. |
| 1.1 | The robot looks back and waves. |
| 1.8 | To black. If the place is not loaded yet, this waits, at most 4 seconds. |

**The fade** (`FaderView`): .35 s to black, then the place is made, then it waits for three frames that are not slow, and only then .9 s into the light. Before, the frame in which a place was made ate the light that came back. `FaderModel.OnReveal` says that the player starts to see something: use that for everything that has to be seen or heard at an arrival.

**The first time** (`FirstDraws`). A headset gets ready for a material when it is drawn for the first time, and that can stop the picture for a moment: just when the dust flies up at a landing. So while the view is black, or full of clouds on a deck, `FirstDraws` draws a triangle without a size with every material that is in the scene, also of what is switched off. At the start of the game that includes the solar system, because the room stays in view when that comes. Also flat particles and things with bones. Not lines, and not particles that have a mesh or extra numbers for every corner, like the smoke of the rocket. In Unity on the Mac nothing new was left for the landings on Mars, Mercury and Venus. How long such a stop takes, and whether this is enough there, has not been measured on a headset.

**Landing** (`LandingDustView`, `LandingDust.shader`). One mesh with 36 puffs and 600 grains, one draw for two to six seconds. Without a deck it starts .4 s after the first light, or the dust would be gone before the player sees it. The shader works out where they are, the script only sets the moment. Without air there are no puffs, and the grains fly in arcs with the real gravity: 1.62 m/s2 on the Moon, 3.7 on Mercury. On the sea floor the sand whirls up slowly for 6 seconds. A place has its own material (`*_LandingDust.mat`), in the colour of its painted ground.

**The lanterns** (`DeckLightView`, `LanternLight.hlsl`). All four are one mesh (`DeckLanterns.asset`) and their glow is a second one, so two draws instead of twelve. They are lit one after the other, .32 s apart, the front ones first. Each shader that wants their light calls `LanternLight(position, normal)`: there are no real lights. `DeckLightView` gives the places of the flames in the world, so a pixel does not have to turn itself to the deck. The same places on the deck are in `LanternLight.hlsl` and in `DeckLightView`: change both. `Prop.shader` does that with `Gets their light`, the painted ground with `Lit by the lanterns of the deck`. The flame is worked out behind the glass for each eye, so it is really inside. The clouds glow around the lanterns too. Not the snow in Lapland: the light of the lanterns is in that painting.

**The clouds** start and stop together with how thick they are, so there is never a jerk. Loose wisps come past with them. `CloudBankView` sets `_CloudAir` (their colour, and how thick they are) for all shaders, so that a branch closer than the clouds takes their colour. The ground gives way 12 mm when the deck comes down. The deck itself never moves.

The two meshes of the lanterns were made from `Lantern.fbx` in the editor. After a change of that model they have to be made again: move each part to its place on the deck (1.0536, .828, 1.0536), and put the kind of part (0 frame, 1 glass, 2 ring) and the number of the lantern in the second UV map.

### Two layers of cloud (Uranus and Neptune)

From this high there is nothing close by, so one painting looks flat. These places are made of layers with air between them:

| | What it is | How it is made |
|---|---|---|
| The planet below | Two layers: the haze, and white clouds high above it with their shadow on the haze. When you lean, the clouds slide over the haze. On Neptune the two go in opposite directions. | `SolAR/Painted Layers`, one closed surface: no see-through |
| The dark storm | A hole: the haze lies deeper there. It turns slowly and stays in its place, with white clouds along its edge. | The same shader, `_Storm` |
| The clouds beside the deck | Like at Jupiter, with the shadow of the deck and of the player on them (`DeckShadeView`) | `SolAR/Painted Clouds` |
| Uranus from a distance | A real ball that turns, with a glow of air, ten thin dark rings and two moons that go around (`OrbitView`). Miranda hangs still just above the planet, because the deck can sail there | `SolAR/Sky Ball`, `Sky Air`, `Dark Rings` |
| Veils | Thin, low in front of the deck, below the words. They pass from left to right. | `DriftingWispsView` |
| Cloth on the lantern posts (Neptune) | Two strips of old cloth on each of the front posts show the wind. They are tied around the post with a knot, and have faded stripes, a sewn hem and a worn end | `SolAR/Streamer` |
| Stones of the rings | They pass the deck on both sides, most of them on the right. Three larger ones pass on the left, 7 to 11 metres away. Never through the words, the robot or Voyager 2. One mesh, moved by the shader. | `SolAR/Ring Stones` |

The planet below has the shape of a ball, but much smaller than the real one. The headset can't draw something 25,000 km away with enough precision, and you would not see it move when you lean. So for the depth the shader puts it behind everything, right in front of the stars.

The sun in the shaders of Uranus (`_Sun`) is the painted one. The light on the deck comes from a slightly different side, or things there get too dark.

Measured on the Mac on 27 December 2026: Uranus_View 151,000 triangles in view, Uranus_Clouds 114,000, Neptune_Ribbons 114,000 and Neptune_Spot 142,000. See-through things cover .16 of the view at most. Two extra pictures of 4096 px and a cover per stop are about 15 MB more in memory. Nothing is measured on a headset.

Make them again from `source/`. `WHAT` is `neptune`, `neptune_spot` or `uranus_clouds` for the layers, `neptune_bank`, `neptune_spot_bank` or `uranus_bank` for the clouds beside the deck, `uranus` for the stars, and `uranus_map`, `miranda`, `ariel` and `umbriel`:

```bash
clang++ -O3 -ffast-math -std=c++17 paint_layers.cpp -o paint_layers && ./paint_layers WHAT 8192 out/
```

Use 4096 for the clouds beside the deck, 2048 for `uranus_map` and 1024 for the moons. Then `python3 pack_layers.py out/ textures/` makes the pictures of the game, and `build_clouds.py -- out/Neptune_Bank_shape.npz Neptune_Bank` in Blender the shape of the clouds. The colour runs on past the edge of a cloud, or the edge gets a dark line.

### The meadow on Earth

![The meadow](../Trips/Earth/images/meadow.jpg)

Point at the land below the deck, and the deck sinks through the clouds. It lands in a meadow at the foot of the Alps, on an evening in October 1957. The game [Listen](../Trips/Earth/README.md) is played there. After that Sputnik takes the player along to [its launch](../Trips/Earth/launch.md), and back.

| Stop | What you see | From here to |
|---|---|---|
| `Earth_Orbit` | As before: the Alps, Italy, and the space station. The player lands here. | The meadow, 12 degrees to the left and 21 down. The four places below |
| `Earth_Meadow` | Dusk. A farm with light in the windows, a haystack, a lake, snow on the mountains, and the stars. The lanterns are lit. | Orbit, 55 degrees to the left and 28 up |
| `Earth_Launch` | Night on the steppe of Kazakhstan: a rocket in the light of floodlights, a deep pit, a train with fuel, and the stars of that night. The lanterns are lit. A second painting in the same file shows the dark side of the Earth from an orbit, and the Sun that comes up. | The story sails on by itself. It is not on the map |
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

### Depth

A painting looks right from one point, also when nothing in it has a shape. Then two eyes and a head that moves see a flat picture. These things give a place depth. All places use them.

**What two eyes see.** A Quest 3 draws 12.1 pixels per degree in our settings. With that, this is how far away a relief can still be seen:

| Relief | With two eyes | When the player leans 30 cm |
|---|---|---|
| 5 cm | 1.5 m | 3.2 m |
| 10 cm | 2 m | 4.5 m |
| 30 cm | 3.5 m | 7.8 m |
| 1 m | 6 m | 14 m |
| 5 m | 12.5 m | 30 m |
| 30 m | 24 m | 65 m |

So large things close to the player give depth. Small bumps far away do not. A thing within 30 metres that stands up needs a shape of its own.

**The ground has its true shape.** `relief.py` measures how far away everything in the painting is, and lays a net of triangles over it: about 20,000 to 40,000 triangles, close together where the ground bends, and cut open behind a tree or a rock. It is a part of `export()` in `build_land.py`, so shapes and picture always belong together. With 0 samples it takes less than a minute, and the picture stays as it is.

- `GroundLow` is that net, over a simple sheet that closes the holes.
- `Near` are the things nearby. They are only in the picture `_near`.
- `Rim` is a narrow strip of sky around everything that stands against the sky (`SolAR/Painted Rim`). The sky has a copy of every tree on it. When you lean, that copy would come out from behind the tree. The rim moves along with the tree and covers it. It hides no stars and nothing real.
- Things that are light and not stone, like a beam of a lamp, have to be left out of the measuring (`AIR` in the file of a stop, or `loose` in `relief.over`).

**The light of the place falls on everybody.** `light_of_places.py` measures in the painting how much light comes from all sides. `PaintedPlaceView` gives it to the shaders of the robot, the guests and the props (`PlaceLight`). `light_of_layers.py` does it for Uranus and Neptune, where layers of cloud hang in front of the sky. After a new painting it has to be measured again.

**Shadows.** One shadow map of 1024 squares, up to 12 metres. Three things to know:

- On a headset URP switches on other keywords for soft shadows than in the editor. Our shaders use `Sunlight.hlsl`, which is the same everywhere.
- A shader that uses the position of the camera in its fragment part starts that part with `UNITY_SETUP_STEREO_EYE_INDEX_POST_VERTEX(input)`. Without it both eyes get the picture of the left one, and no picture from the editor shows that.
- URP makes everything that throws a shadow thinner, or it would get stripes of its own shadow. For a soft light that was 22 cm, so an antenna got the shadow of a tree. In `URP-Balanced.asset` the bias is nearly 0 now. A shader that throws a shadow itself calls `SunOn(position, normal)`, which moves the place that is lit instead.
- The place in the shadow map can be worked out per corner: `ShadowPlace` or `ShadowPlaceOn` in the vertex shader, `SunInPlace` or `SunOn` in the pixel shader. The painted ground, the land and rocks of Gale crater and `Prop.shader` do that. It is cheaper, and the shadow is the same.
- The floor of the deck throws no shadow. Its body, right under it, is wider and throws the same one.

**What is close is drawn first.** The painted ground is in queue 2010, after the deck and the things near you, and on Mars the land around the player comes before the sheets (2010) and the rest of the crater (2020). Then the chip does not have to work out ground that something else hides.

**Things touch the ground.** `ContactShadeView` on a thing makes the painted ground darker under it. The ground thinks it is a ball. At most six count, the closest ones. It also gives the ground one ball around all of them (`_ContactReach`): outside that ball a pixel skips the sum.

**Something hangs in the air.** `Motes` in each place are dust, snow, plankton or flakes of ice, in a box around the player. One draw call. There are none on the Moon and on Mercury, which have no air.

**Plants move.** `_SWAY` of `SolAR/Painted` and `SolAR/Painted Ground` moves the corners of a shape, as far as the alpha of their colour says. The picture stays on the plant.

### Which script makes which place again

All paths start in `Docs/`. `build_land.py`, `build_stops.py`, `build_places.py`, `build_dark.py`, `build_unity.py`, `build_clouds.py`, `build_ice.py` and `build_ice_parts.py` run in Blender, the other Python files with `python3`. The first lines of every script tell what to type. Go from left to right.

| Place | Paint it, and make its shapes | Make the pictures and the light ready |
|---|---|---|
| Earth, orbit | `paint_space.cpp earth`, and `Trips/Earth/source/build_orbit_things.py` for the station, the bag and the pliers | |
| Earth, meadow | `build_land.py earth` (uses `build_meadow.py` and `close_by.py`) | `meadow_pictures.py`, then `dull_cans.py` once on both: `cans bench trees` for `Earth_Meadow_Near.jpg`, `trees` for `Earth_Meadow_Far.jpg`, then `light_close.py` with `15 0 175`. After that the night: `Trips/Home/source/paint_night.cpp` and `compose.py` |
| Earth, dish | `Trips/Earth/source/build_stops.py Dish` | `ready_stops.py`, `light_close.py` with `7 .55 300 -60,9,30,.42,1,.6,.36` |
| Earth, launch | `build_stops.py Launch` | `ready_launch.py`, `light_close.py` with `6 .3 300 -171,24.6,1.2,.34,.66,.78,1` |
| Earth, Moon, sea floor and northern lights | `build_stops.py` with `Moon`, `Sea` or `Lights` | `ready_far.py`, and `water_pictures.py` for the fish. See [these places](../Trips/Earth/far-places.md) |
| Mars | `Trips/Mars/source/`: `build_gale.py` paints, `build_ground.py` makes the ground, `build_unity.py` the shapes. See [the Mars trip](../Trips/Mars/README.md) | `pack_unity.py` |
| Venus, the four places on the plain | `Trips/Venus/source/`: `venus_rocks.py`, then `build_places.py` | `ready_places.py`, `under_stones.py` |
| Venus, volcano and silver top | `build_places.py` | `ready_high.py`. Then `under_stones.py` with `18 70` for the volcano, `wide_rim.py` for the edge of the volcano, and `mend_summit.py` once for the silver top |
| Venus, balloon trip | `paint_clouds.cpp`, `prep_clouds.py`, `build_clouds.py`. See [the Venus trip](../Trips/Venus/README.md#making-the-places-again) | `wind_clouds.py`, `mend_clouds.py` |
| Mercury, both places | `build_land.py mercury`, and again with `crater` (uses `mercury_land.py`) | `ready_mercury.py`, `mercury_roll.py`, and `build_dark.py` and `ready_dark.py` of [the Mercury trip](../Trips/Mercury/README.md) |
| Mercury, the five places in the distance | `Trips/Mercury/source/`: `build_places.py`, first with `land` and then with `paint` (uses `mercury_places.py`) | `ready_places.py`. See [these places](../Trips/Mercury/README.md#the-places-in-the-distance) |
| Jupiter and Saturn | `paint_space.cpp` and the scripts in `source/layers` | See [Depth at Jupiter and Saturn](#depth-at-jupiter-and-saturn) |
| Uranus and Neptune | `paint_layers.cpp`, `build_clouds.py` | `pack_layers.py`. See [Two layers of cloud](#two-layers-of-cloud-uranus-and-neptune) |
| Uranus, the five places in the distance | `Trips/Uranus/source/`: `paint_long_day.cpp`, `paint_bump.cpp`, `paint_diamonds.cpp`, `paint_miranda.cpp` and `paint_other.cpp` | `ready_long_day.py` and `ready_uranus.py`. See [these places](../Trips/Uranus/places.md#making-the-places-again) |
| Neptune, the five places in the distance | `Trips/Neptune/source/`: `paint_neptune.cpp` and `stop_triton.py` | `ready_neptune.py`. See [these places](../Trips/Neptune/places.md#making-the-places-again) |
| The solar system in the room | `solar_system_maps.py` | See [its own page](solar-system.md) |

After every new painting, measure its light: `light_of_places.py`, and after that `light_of_layers.py` for Uranus and Neptune.

**What these scripts don't do:**

- **They don't change the places in Unity.** The pictures and models have to go to `Assets/Art/Places`. The measured light, the plants close by, the stones that roll on Mercury and the depth of the layers were put into the prefabs, meshes and materials with editor scripts. Those are not in the project. So keep the present files, or make that step again.
- **Some last repairs exist only in the prefabs, materials and meshes:** the colour of the dust on Venus, the crack with lava, the ground behind the tall rock at the silver top, the cloth on the lantern posts of Neptune, the large stones on the left of Uranus and behind the player, and how deep the vent at the pancakes lies in the sand. Look at them again after you build one of these places again.
- **Keep `source/layers/saturn_lumps.npz`.** It is the list of all lumps in the painting with their shapes, and `saturn_ice.py` reads it. Without it you can't make the ice of Saturn again. The largest lump on the left looked like a grey sheet, so `saturn_ice.py pieces` paints three smaller ones in its place. For that it also needs the `Saturn_Near.jpg` that Blender painted.
- **One file is not in `source/`.** `mend_summit.py` needs `Summit_distance.npz`, but `build_places.py` makes that one together with the painting of the silver top. Never use one of another painting: that gives a second row of mountains in the haze.

### Plants close by

A painting on simple shapes is fine from two metres, but a blade of grass in front of a hill needs a shape of its own. So the meadow, the dish and the launch have real plants and things around the deck: a birch, tall grass, crocuses, an old oak, lavender, a wooden cable reel. They slide over the painting when the head moves, and they sway.

They have no picture and no light in the game. Every corner has two colours, calculated before: the light of the sky, and the light of the lanterns. The second one flickers along with the lantern that is closest. So a pixel costs almost nothing (`SolAR/Close By`).

| File in `source/` | What it does |
|---|---|
| `close_by.py` | Grass, birch, oak, shrubs, stones, people, mist, leaves that fall and bats |
| `build_meadow.py`, `stop_dish.py`, `stop_launch.py` | Where they stand. The painting only has their shadow |
| `close_alone.py` | Makes them without Blender in half a minute, with a rough picture. Good for trying where things have to stand |
| `light_close.py` | The light on every corner, from the painted sky, the ground and the four lanterns. Plants keep light from each other. It also cuts the plants in six slices, like a cake, so the game does not draw what is behind you |

- `SwayAt` in `Painting.hlsl` moves them. The alpha of a corner says how much. `_Gust` is wind that comes only once, at [the launch](../Trips/Earth/launch.md).
- **Keep the sky free where something appears later.** `hidden_sky` and `clear` leave out twigs in front of Sputnik, of the friends at the end of the game, and of the way up.
- Mist (`SolAR/Mist`) is four low sheets that follow the ground. Smoke from the chimney, leaves that fall and bats move in their shaders, so they cost no script.

Measured in Unity on the Mac, with everything in the place counted, also what is behind the player. "Steps" is how many different distances a turn around shows, in 36 pictures:

| Place | Triangles | Draw calls | Steps in depth | See-through layers |
|---|---|---|---|---|
| Meadow | 246,000 (was 128,000) | 50 (41) | 120 (26) | .14 |
| Dish | 302,000 (148,000) | 38 (37) | 107 (22), before the station was added | .05, before the station was added |
| Launch | 274,000 (166,000) | 48 (62) | 120 (22) | .09 |

The night at the end of the game in the same meadow is 361,519 triangles and 82 draw calls, the most of all places on Earth: see [the way home](../Trips/Home/README.md).

### What it costs on a Quest 3

The triangles and draw calls come from the try-out page. The memory is calculated. Nothing is measured on a headset. The app grew from about 86 MB to 127 MB with Saturn. Jupiter adds 8 MB more, the clouds around its deck about 25 MB before compression, and the night side about 57 MB before compression. The Mars landmarks came in between and are not counted here.

| | |
|---|---|
| One picture, ASTC 6x6 with mipmaps | 20 MB |
| One place | 20 MB (one layer), 40 MB (two layers), 45 MB (Jupiter with its clouds), 57 MB (the night side of Jupiter, or the shadow of Io), 60 MB (Mercury with its night), 28 to 49 MB (the five newest places of Jupiter), 21 to 45 MB (the five newest places of Saturn), 11 to 50 MB (the five newest places of Uranus), 23 to 52 MB (the five newest places of Neptune). For a few seconds during a trip at Jupiter: about 100 MB. |
| Deck textures at 4096 px | 30 MB, or 7 MB at 2048 px |
| Triangles in the try-out | 60,000 to 265,000, shadows included. Saturn has the most. |
| Draw calls in the try-out | 12 to 16, shadows included |
| Sharpness | 23 pixels per degree. The screens show about 25. |

- Only the place that the player visits is in memory. In Unity on the Mac this works for Saturn and Jupiter. Check in the headset that the picture stays steady while a place loads.
- `GroundLow` must face up. If it faces down you do not notice it, because the sky shows the same painting. Then the shadows are gone too. So look once at the bare shapes, without the painting.
- Set the maximum texture size to 8192 for Android. Unity makes it 2048 by default, and that looks blurred.
- For comparison: the present Mars, a real terrain, runs at 72 frames per second on a Quest 3 with about 4.5 ms per frame on the GPU. The session that built the Mars trip measured this.
- The clouds of the trip fill the whole view, and each pixel looks up noise in three layers (it was five).
- Test shadows first. If 72 frames per second is not possible, keep only the shadow of the signpost.

### Depth at Jupiter and Saturn

A painting on one shape looks flat as soon as something should move in front of something else. So these places are built from layers now. Seen from the middle of the deck every layer looks exactly like the painting. Lean to the side, and near things slide over far things.

**Jupiter**, from near to far:

| Layer | How far | Object in the prefab | Picture |
|---|---|---|---|
| Heads of cloud beside the deck. Each sways 22 cm to and fro in 46 seconds, in its own time | 4 to 11 m | `Painting/Front` | `Jupiter_Front`, `Jupiter_Night_Front`, `Jupiter_Shadow_Front` (4096 px) |
| Thin veils that pass, also above the rail on the left and on the right | 3 to 10 m | `Wisps` | The four loose wisps |
| The clouds around the deck, as before | 6 to 45 m | `Painting/Clouds` | As before, but 4096 px in the headset: they are soft, and it saves 15 MB |
| By day a second row of round heads in front of the storm | 24 to 138 m | `Painting/Row` | `Jupiter_Row` (4096 px) |
| In the night and in the shadow of Io the towers, as a shape | 20 m and more | `Painting/Towers` | The sky picture itself, so nothing extra in memory |
| The storm and the sky | Endless | Skybox | As before. The storm turns faster, so you can see it: `Reach` .028, a round of 14 s |

At night Io shines right on most of the heads, and without shade in their folds they are flat patches. So `paint_space.cpp` makes the folds darker (`folds`), as it does by day. Lightning and the light at the edge of Io's shadow are painted once more for the heads, so they light up from the side where the light is. By day shade slides over all clouds (`_SHADE`), as if there are higher ones: patches of about 7.5 m that move 45 cm per second. A sheet can only be in front of another one as a whole, or you see the squares that both are made of. `_InFront` in the material settles that: it changes only the depth, not the place. The order is: veils, heads, clouds around the deck. The deck and the player throw their own shadow on the clouds (`DeckShadeView`), and in the dark the lanterns shine on the heads.

**The rings of Saturn:** all lumps within 100 m are now shapes that move by themselves (`Saturn_Ice.fbx`, shader `SolAR/Painted Ice`). Each keeps the paint that it had, drifts a little to and fro in 38 to 70 seconds, rocks, and has crystals that glint when you move your head. Ice is nearly white, so the shader makes the old paint lighter, lets Saturn shine into the shadows, and puts a little ice dust between you and the far lumps. That light from Saturn follows the paint: less of it comes in a fold, or the relief is gone. On the side of the Sun there is only half of it. Lumps within 20 m have more triangles than those further away, because there you see corners. `Saturn_Back` is the sky without those lumps, with the same light. Real loose lumps of 1 to 8 cm float just outside the rail. The ice below also shines up on the deck: `FromBelow` of the stop is stronger than `FromAbove`.

**The gap:** the planet under the deck is a curved shape (`Saturn_Gap_Planet.fbx`, 51 m away at the nearest point), and its bands turn around the axis of the planet (`_PLANET`). The painting has high white clouds with shadows now. Grains and small lumps of ice drift past, 3 to 15 m away: they rain out of the rings.

Not real: the bands and the storm turn many times too fast. The shadow of the rings on the planet is not in the picture from the gap: from there it is behind the horizon on the left. We tried ten other places for the sun and the deck, and it only came into view when the rings themselves were nearly gone.

**Making it again.** The scripts are in `source/layers`, and every one tells in its first lines how to use it.

1. `paint_space front_clouds 4096 out/`, and the same with `front_night`, `front_shadow` and `row`. For the light: `front_flashes 2048` and `front_sunlight 2048`. In `paint_space.cpp`, `MOUNDS_STORM` is the list of heads: direction in degrees, metres away, height of the top from the eyes, and radius. Keep them under the rail in front, because the words are there, and low on the right at night, because Juno floats there.
2. `python3 prep_layers.py out/ ready/` makes the pictures and the covers.
3. `python3 cloud_layers.py out/ front night shadow row towers` makes the sheets, `saturn_ice.py` and `saturn_sky_light.py` the ice and `saturn_planet.py` the planet.
4. In Blender: `build_clouds.py` for the clouds and the planet, and `build_ice_parts.py` for the ice.

A sheet that stops where the picture is not empty gives a straight cut in a cloud. So `cloud_layers.py` lets the second row end softly, and in the game all of it has the material with the soft edge.

**What it costs,** measured in Unity on the Mac. Not on a headset yet. The layers are how many see-through surfaces lie on top of each other, on average over the view and at most (not counted: less than 5% of the view). The memory is calculated, for the pictures of one place.

| Place | Triangles | Draws | See-through layers | Steps in depth | Pictures |
|---|---|---|---|---|---|
| `Jupiter_Storm` | 102,780 → 148,866 | 27 → 27 | .14 → .45, most 3 | 11 → 14 | +1 MB |
| `Jupiter_Night` | 105,474 → 152,100 | 32 → 28 | .30 → .31, most 2 | 12 → 15 | −7 MB |
| `Jupiter_Shadow` | 83,882 → 124,108 | 31 → 26 | .73 → .25, most 2 | 11 → 14 | −7 MB |
| `Saturn_Rings` | 225,818 → 408,746 | 26 → 35 | .05 → .05 | 23 → 60 | +5 MB |
| `Saturn_Gap` | 93,912 → 105,984 | 35 → 31 | .05 → .06 | 10 → 10 | 0 |

The loose lumps and the veils are drawn in groups without objects, so they are not in these triangles: 75,000 more in the rings (it was 27,000) and 60,000 in the gap, all around the player. The numbers in the table are also for all sides. The ice is cut in parts of 45 degrees, so the headset only draws the parts in view.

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
- The colour of Uranus, and almost that of Neptune: its blue is a bit deeper here, so the white clouds stand out. The dark blue Neptune in old books comes from pictures with much more contrast.
- The blue evening on Mars. The flat rocks and the orange light on Venus.

**Changed so that you can see it:**

- The rings of Uranus are drawn wider.
- All moons are drawn larger: those of Uranus twelve times, Miranda even twenty times, and Triton nine times, because you have to be able to point at them. The others up to about four times.
- The air on Venus is clearer. In reality the haze would hide the volcano more.
- Everything moves faster. Uranus' moon Ariel goes around in 9 minutes instead of 2.5 days, and the wind on Neptune is fast enough to see.
- The two layers of cloud at Uranus and Neptune are only some tens of metres away in the game, so you see them move over each other when you lean. In reality you would have to lean for kilometres.
- The clouds beside the deck at Uranus and Neptune, and the stones that pass at Uranus. The real rings are thin and dark, and the stones in them are mostly further apart.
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
- **Sound:** only Jupiter has some: wind while the deck sails, and thunder on the night side. On its moons, in the sea of Europa and above its pole the wind is silent (`PlanetWindView`). Space is silent, so on the deck you should hear only the wood, the robot and your own radio. Venus and Mars have air, so they can have wind.
- **More stops at Jupiter:** only inside the red storm is left. Since 29 December 2026 there are eight.
- **Colours of Saturn:** in the newest places it is a bit more golden than in the rings and the gap, and it has a blue pole. Judge them side by side in the headset.
- **The Moon:** not a planet, but children will ask for it.
