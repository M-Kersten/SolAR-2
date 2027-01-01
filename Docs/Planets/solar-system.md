# The solar system in the room

The Sun, the eight planets, their orbits and the asteroid belt, as the player sees them in their own room. For the birth of the planets, see [the kiosk](../UI/kiosk/README.md#the-planets-are-born). For the places on the planets, see [the painted places](README.md).

## What is what

| Thing | How it is made | Shader |
|---|---|---|
| Sun | A ball with two pictures of bubbles that slowly turn into each other. Sun spots are in the picture. | `SolAR/Sun Ball` |
| Flames | A flat ring that turns to each eye by itself, so it fits around the ball from every side. The flames hide part of the room. Light alone is hard to see in front of a white wall. | `SolAR/Sun Fire` |
| Planets | One ball for all eight, with a map. The shader makes the soft edge of the night, the air and the clouds. | `SolAR/Planet Ball` |
| Rings of Saturn and Uranus | A flat ring. The planet throws its shadow on the ring, and the ring on the planet. | `SolAR/Planet Ring` |
| Orbits | A thin line. It is brightest just behind the planet and gets weaker from there, so it shows which way the planet goes. | `SolAR/Orbit Line` |
| Asteroid belt | 560 stones in one mesh, between Mars and Jupiter. The largest have 80 sides, because a child can walk up to them. | `SolAR/Asteroid Belt` |

- **The planets turn, but they stay in their place.** A child has to be able to point at them.
- **The night side is never black** on planets with air. Mercury has no air, so its night side is almost black.
- **A planet comes forward** when somebody points at it, by 9% of its distance to the eyes. Its orbit gets brighter too.
- **After a trip the light comes back from the inside out:** first the Sun, then the planets and their orbits, then the room.
- **Highlights use the point between the eyes,** not each eye. Otherwise the left and the right eye see something else, and that is tiring.

## The sky far behind it

Added on 28 December 2026, because Merijn missed the stars: "in the solar system view i'd still like to see some nebula's or stars faint in the distance".

![Just after the birth of the planets, in a dim room, back from a trip, and on the way to Mars](images/far-sky.jpg)

| Thing | How it is made | Shader |
|---|---|---|
| Stars | 2,271 small squares in one mesh. The 171 bright ones stand where they really are. The faint ones are made up, most of them in the Milky Way. | `SolAR/Far Stars` |
| The Milky Way and the nebulae | One painted picture around the player, in the skybox that also darkens the room. | `SolAR/Room Light` |

- **They come out when the planets are in their place,** the brightest first and the gas last, in 5 seconds. Not before: the dust has to get all attention.
- **They show better where the room is darker.** So there are few around the Sun and more to the sides. When the player leaves for a planet or comes back, the room gets dark and the whole Milky Way comes out.
- **Stars add light and never change the alpha.** Otherwise each of them would have a dark or a light square around it. Thick gas does hide a bit of the room, because light alone hardly shows in front of a white wall.
- **There is less of it in the floor.** The floor has to feel solid.
- **It stands level with the planets.** The orbits lie flat in the game, so up is the north of the solar system. The Milky Way goes over the Sun at a slant, as it really does. The same side of the sky is always behind the Sun when the planets are ready.
- **Stars don't twinkle here.** Only air makes them do that.

Change how bright it is with `Brightness` in `FarStars.mat`, and with `Brightness Of The Gas` and `How Much Of The Room It Hides` in `Room_Light.mat`. When it comes out is in `FarSkyView`, and how it follows the dark is `FarLight` in `RoomLight.hlsl`.

Make the picture and the places of the stars again with `python3 source/far_sky.py OUT`. [MakeFarSky.cs](source/MakeFarSky.cs) turns them into assets.

## The light of the Sun

`SolarSystemView` writes the place and the strength of the Sun into `_ModelSun` in every frame. `ModelSunlight` in `PropLighting.hlsl` calculates the light from it: the strength divided by the square of the distance, 2.5 at most. All props use it, and so does the robot, with `_YoungSun`.

A poster or a ticket in front of the Sun lets some light through. **Keep that low.** With .42 the ink on the poster of Mercury became so pale that the small words were hard to read. Now it is .26.

## The maps

Make them again with `python3 source/solar_system_maps.py`, or only some of them with `python3 source/solar_system_maps.py venus sun`. The script reads pictures that are already in the project and writes to `Assets/Art/SolarSystem/Textures`.

- Mercury, Earth, Mars and Jupiter are real maps.
- Venus, Saturn, Uranus and Neptune are painted, because there is no good map of their clouds.
- The script reads the maps of Earth from the example pictures of Space Graphics Toolkit. Without that plugin the script can't make Earth again. The game itself does not need it for the planets.

## Measured

On a Mac, not on the headset. "Before" is the Sun and the planets of Space Graphics Toolkit. The times are what the solar system adds to an empty view.

| | Before | Now |
|---|---|---|
| Sun at 1.5 m | 1.56 ms | 0.56 ms |
| Sun at 1.0 m | 2.65 ms | 0.56 ms |
| Sun at 0.6 m | 6.52 ms | 0.66 ms |
| Triangles, everything in space | about 124,000 | 73,774 |
| Draws, everything in space | 21, plus the eight balls of the plugin | 31 |

The pictures use 6.6 MB on the headset.

The times come from one measurement. A second one was useless, because the Mac was too busy. The speed while placing the Sun is not measured for the new Sun. The 124,000 is 60,020 counted triangles plus eight balls of 8,000 that the counter does not see.

The sky far behind it, measured in turns with the sky before it: 1.94 ms and 1.75 ms for the whole view, so 0.19 ms more. The stars are one draw of 4,542 triangles. The picture uses about 0.9 MB on the headset.

The old Sun was slow because its flames were many see-through layers on top of each other. The new one has one layer.

## Real, and not real

- The planets keep their order, their colours and the tilt of their axis.
- Distances and sizes don't fit in a room. The same goes for the asteroid belt: real stones are so far apart that nobody would see the next one.
- Earth's Moon is not there.
- The nebulae are real and in the right place, but they are painted about ten times as large, and a lot more colourful. Real ones are too faint for our eyes.
