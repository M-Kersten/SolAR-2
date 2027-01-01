# Sound and music

The music, the wind and all sounds of the game. Made with ElevenLabs on 25 December 2026. The scripts in `source/` ask for the sounds and make them ready for the game.

Claude chose the best tries by measuring them, not by listening: speed, key, loudness, whether a loop fits, and how much a small speaker can play. Merijn heard the first version of the kiosk music and then said "Make the rest". **Nobody has judged the other pieces and sounds yet, and nothing has been heard on the headset.**

- [listen/music.mp3](listen/music.mp3): 20 seconds of each piece, in the order of the journey
- [listen/effects.mp3](listen/effects.mp3): the sounds of the journey and the winds, in the order of their tables below
- [listen/things.mp3](listen/things.mp3): the sounds of things, places and games, in the order of [their table](#things-places-and-games)

## Music

| Where | File | What we asked for | Loop |
|---|---|---|---|
| Kiosk | `Kiosk` | A light bossa nova: vibraphone, guitar, double bass, accordion | 92 s |
| Solar system in the room, and [the night at the end](../Trips/Home/README.md) | `Space` | A slow waltz, because everything goes around: harp, celesta, strings | 73 s |
| The [birth of the planets](../UI/kiosk/README.md#the-planets-are-born) | `Birth` | An orchestra as in an adventure film of the 1950s, that grows until all planets are in their place | No, 29 s |
| Earth | `Earth` | Guitar and wooden flute, a summer evening in a meadow | 63 s |
| Mars | `Mars` | A lonely guitar, and somebody who whistles | 77 s |
| Venus | `Venus` | Slow and heavy: bass clarinet, gongs, low strings | 37 s |
| Mercury | `Mercury` | Quick and light: a running marimba | 46 s |
| Jupiter | `Jupiter` | Horns, kettledrums and low strings | 66 s |
| Saturn | `Saturn` | An easy-going surf guitar with a wide echo, light drums and a soft organ: gliding over a sea of ice | 71 s |
| [Surfing on the rings](../Trips/Saturn/places.md#the-ride) | `Saturn_Surf` | Fast surf rock for a giant wave: a galloping guitar, tom-toms, cymbals and an organ on top | No, 64 s |
| Uranus | `Uranus` | Five beats in a bar, because this planet lies on its side | 77 s |
| Neptune | `Neptune` | A cello and slow waves, far from home | 51 s |

**Saturn got other music on 31 December 2026.** It had a waltz for a music box with a harp, and Merijn said that it felt like a bedtime story. All pieces had "gentle and curious" in their question, and that made this one sleepy. The new question says "wide awake and playful" (`LIVELY` in `eleven_music.py`). Of the two tries with it the first was chosen: the second had a beat that came and went.

The music gets softer while somebody talks. During "Listen" on Earth it stops, because there you search for a beep. During the launch it is still quiet, and it comes back when the Sun rises behind Sputnik. During the river game on Mars and the suitcase game on Venus it is half as loud. At [Neptune](../Trips/Neptune/places.md) it holds its breath when it gets scary, and comes back when everything turns out well.

## Effects

| Moment | File |
|---|---|
| Every journey, when the view turns black. Also the light that flies out of the lamp of the kiosk | `Trip_Leave` |
| Landing on a planet | `Trip_Land` |
| The planets appear around you | `Space_Open` |
| Take hold of the sun, and hold it. The first one also when the sun rises | `Sun_Grab`, `Sun_Hold` |
| Point at a planet | `Planet_Point` |
| Wubbo appears | `Wubbo_Appear` |
| A new stamp in the passport. Low and high at the same time, it is also the sound of the falling stars at the very end | `New_Stamp` |

**Every planet has its own note.** Close to the Sun it is high, far away it is low, because far planets go around slower. Kepler already thought of the planets as music like this. It is one sound, an F, that Unity plays faster or slower. All notes fit the music in space, which is in F too.

## Things, places and games

Until 25 December 2026 a script calculated these 55 sounds. Merijn asked to replace them all with sounds of ElevenLabs. Every new sound has the name, the loudness and the highest peak of the old one, so nothing else in the game had to change.

| Where | Files |
|---|---|
| Kiosk, poster and settings box, in `Assets/Art/Props/Sounds` | `Lamp`, `Key`, `Ticket`, `Unroll`, `Roll_Up`, `Wood`, `Tag`, `Bell`, `Jump`, `Land`, `Card`, `Sound_Key`, `Rocker`, `Box_Down`, `Box_Up` |
| Passport, in the same folder | `Passport_Open`, `Passport_Close`, `Page_Corner`, `Page`, `Stamp` |
| Places, in `Assets/Art/Places/Sounds` | `Deck_Down`, `Meadow_Night`, `Thunder_Near`, `Thunder_Far` |
| Extra places on Earth, in `Assets/Art/Minigames/EarthSights/Sounds` | `Dish_Mars`, `Dish_Voyager`, `Dish_Motor`, `Lapland_Wind`, `Lights_Hum`, `Sea_Under`, `Sea_Swim` |
| "Listen" on Earth, in `Assets/Art/Minigames/Listen/Sounds` | `Listen_Beep`, `Listen_Found`, `Listen_Noise`, `Listen_Switch`, `Listen_Whirl`, `Visitor` |
| The river on Mars, in `Assets/Art/Minigames/River/Sounds` | `River_Laser`, `River_Puff`, `River_Drill`, `River_Boil`, `River_Ice`, `River_Water`, `River_Rush`, `River_Right`, `River_Wrong`, `River_Roll`, `River_Morse`, `Curiosity_Beep_1` to `3` |
| What Sputnik says, in `Assets/Art/Voices/Sputnik` | `Sputnik_Hello`, `Sputnik_Hop`, `Sputnik_Sad`, `Sputnik_Question` |

**The [launch of Sputnik](../Trips/Earth/launch.md)** has 14 sounds in `Assets/Art/Minigames/Launch/Sounds`. Most of them are made of recordings that the game already had. The fire of the rocket (`Launch_Ignition`, `Launch_Roar` and `Launch_Rumble`) has recordings of its own since 27 December 2026. `launch_sounds.py` in [Docs/Trips/Earth/source](../Trips/Earth/source) cuts and mixes them. You hear the rocket later than you see it, and deeper when it flies away (`RocketSoundView`).

**One long tone for everything that beeps.** ElevenLabs can't keep a rhythm, and the game counts on some: the beep of Sputnik is exactly .3 seconds on and .3 off, and the Morse code has to say J P L. So we asked for one long radio tone, and `radio_tone.py` cuts the beeps, the Morse code and the four sentences of Sputnik out of it. The two notes of `Dish_Voyager` come from it too.

Venus, the places in the distance on Mars, the mirror on Mercury, the camera of Juno, the rain at Saturn, the photos at Uranus, the golden record at Neptune and the sky at the end borrow some of these sounds, often slower or faster. They changed too. So does the [birth of the planets](../UI/kiosk/README.md#the-planets-are-born): its hum, its boom, the roar of the dust and the notes of the planets were already there.

**The six places around [Jupiter](../Trips/Jupiter/places.md)** borrow all their sounds since 29 December 2026. The plume of Io is the roar of the rocket, the winch is the motor of the big dish, the ice of Europa is the river on Mars that freezes, and the lights of the pole hum like those of Lapland. The wind of Jupiter is silent on its moons, in the sea and above the pole (`PlanetWindView`).

**The five places around [Saturn](../Trips/Saturn/places.md)** borrow all their sounds too, since the same day. The harp is one note, `Planet_Point`, played higher and lower, so that it fits the music of Saturn. The ice under your surfboard is the river on Mars, and the board comes down on it with the sound of a fish that swims. The fountains of Enceladus are the steam under Sputnik's rocket, and so is the ice that sprays up from your board. The wings of Wubbo are a flap of cloth from the launch, and the rain on Titan is the river on Mars again, slower.

**The five places around [Uranus](../Trips/Uranus/places.md)** do the same, also since 29 December 2026. The wheel of the long day ticks like the knob of the old radio, and Voyager passes with the sound that it makes in the big dish on Earth. The big bump is a clap of thunder at half speed, and the world that comes over your head is the rumble of the rocket. Every small diamond is the bell, played much higher. On Miranda the deck lets go with the sound of the rocket that leaves its tower, and the tea is the water from the game on Mars. Your pencil on the paper is the small wheel that rolls over paper in that same game.

**The thunderstorm and the five places around [Neptune](../Trips/Neptune/places.md)** borrow all their sounds too, since 30 December 2026. The thunder is that of Jupiter, and the clouds around the deck rumble with the engine of the rocket. The gale is the fire of that same rocket, played slower, and it swells with every gust. On Triton the ice of the river on Mars cracks, and the rattle of the rocket on its tower runs away with the crack. A groaning moon is the creaking deck at half speed. In the dark the deck creaks like the one at Saturn, and the ring hums like the lights of Lapland. Every piece of it has the note of a planet. The gale and the breaking moon would get better with a recording of their own.

**The ship's horn at [Neptune](../Trips/Neptune/README.md)** has a recording of its own since 27 December 2026, cut into `Horn_Hum` and `Horn_Call`, in `Assets/Art/Minigames/Shout/Sounds`. In the game it plays higher or lower with the handle.

**Every planet that is born holds its note** until all of them are in their place. That tone is the hum of the sun, a bit lower for a planet that is further away. It comes from the planet itself, so in the headset you hear it go around you.

## Wind

There is only wind where there is air. In space you hear the deck you stand on, and on Mercury only the music. The wind of Neptune gives way when somebody talks, because it whistles as high as a voice (`Gives Way` of `PlanetWindView`). For the other planets that is off.

| Place | File | Why it sounds like this |
|---|---|---|
| Mars | `Mars_Wind` | Soft and dull: the air is very thin and swallows high tones |
| Venus | `Venus_Wind` | Low and slow: the air is very thick |
| Jupiter | `Jupiter_Wind` | Strong gusts |
| Neptune | `Neptune_Wind` | High, and it whistles: the fastest wind of all planets |
| Earth from space, Saturn, Uranus | `Deck_Creaks` | Old boards and rope. No wind |

## How loud

On 28 December 2026 Merijn found the surroundings too loud: the bells of the meadow, the water on Mars and the storms of Jupiter. Those three planets went down a lot, the other places a little. The recordings stayed the same. Only the volume in Unity changed.

| Where | Volume before | Volume now | Set in |
|---|---|---|---|
| Earth: cow bells in the meadow, at the dish, before the launch | .5, .35, .22 | .2, .15, .12 | `Night` in the prefab of the place |
| Earth: wind and hum of the northern lights | .45, .28 | .28, .2 | `Wind`, `Hum` |
| Earth: under water, and fish that swim | .5, .5 | .3, .35 | `Water`, `Swim` |
| Mars: the river | .5 | .2 | `WaterVolume` in `CraterView` |
| Mars: the water that rushes in | .75 | .4 | `RushSound` |
| Mars: wind | .8 | .4 | `Ambience` |
| Mars: wind of the parachute | .95 | .55 | `Parachute/Wind` |
| Mars: dust devil, far away and around you | .35, 1 | .2, .6 | `Devil/Wind`, `LoudestWind` in `WhirlwindView` |
| Jupiter: wind | .8 | .35 | `Ambience` |
| Jupiter: thunder | .75 to 1 | .4 to .5 | `Thunderstorm` in `Jupiter_Night` |
| Venus: wind, wind and creaks in the clouds, lava lake | .6, .5, .5, .32 | .42, .35, .38, .23 | `Ambience`, `Clouds`, `Simmer` |
| Neptune: wind | .8 | .56 | `Ambience` |
| Earth from space, Saturn, Uranus: the deck | 1 | .75 | `Ambience` |
| Uranus: the light in the diamond (30 December, Wubbo talks right through it) | .3 | .2 | `LightSound` in `Uranus_Diamonds` |
| Wind while a deck sails | .5 | Earth .3, Jupiter .25, the others .35 | `Loudest Wind` of `SailingDeckView` |

## In Unity

| Part | What it does |
|---|---|
| `Views/Sound/Music` in the scene, `MusicView` | Plays the right piece and fades between two. `Volume` is how loud all music is, now .4 |
| `Music` in the settings of a planet | Its piece |
| `MusicVolume` in the settings of a minigame | What is left of the music during that game |
| `PlayMusic` of `MinigameController` | Another piece for a special moment, until the player leaves the planet |
| `HushMusic` of `MinigameController` | No music for a while, until everybody who asked for that says that it may come back. At Neptune, and on the surfboard at Saturn, which has music of its own |
| `Views/Sound/Travel`, `TravelSoundView` | The journey and the new stamp |
| `Views/Sound/Planets`, `PlanetSoundView` | The note of each planet |
| `SunSound` in `SolarSystem.prefab`, `SunSoundView` | The hum of the sun |
| `Ambience` in the prefab of a place | Its wind, or the deck |

Music is read from the disk while it plays, so it takes hardly any memory. The sound keys in the settings box change everything together. There is no separate key for the music.

## Another try

A new try costs credits, about 650 for a piece of music and 11 for a sound of two seconds. It needs `ELEVENLABS_API_KEY` with permission for music and sound effects. The words for each sound are at the top of the two scripts. When the first tries were not good, the words there are the ones of the last tries. Run them in `source/`:

```bash
python3 eleven_music.py raw Mars-2
```

```bash
python3 eleven_effects.py raw Wubbo_Giggle-2
```

`Mars-2` is a second try of `Mars`. A file that is there already is never replaced. Then make it ready for the game, which is free and needs numpy and soundfile (`pip install numpy soundfile`):

```bash
python3 make_loops.py raw . Mars-2
```

For a thing, a place or a game, put the try that you want in `raw/` without its number, and run this. It is free, needs ffmpeg too, and writes over the file in `Assets` by itself. How each sound is cut is in the table at the top of the script:

```bash
python3 make_effects.py Bell
```

- The result of `make_loops.py` goes over the old file in `Assets/Art/Sound/Music`, `Assets/Art/Sound/Effects` or `Assets/Art/Places/Sounds`, **with the same name**. Then Unity keeps all links.
- The music for the birth of the planets is not a loop, and has a script of its own: `birth_music.py`. It asks for every part with its exact length, and `birth_music.py measure` tells if the loud beats are where the planets are born. Try 1 of 2 was chosen: in the other one the sun started to shine without a beat, and it was not in F.
- `raw/` has the files as ElevenLabs sent them. `raw/not-used/` has the tries that were not chosen.
- A piece from ElevenLabs is not a loop. `make_loops.py` looks for moments with the same chords, whole bars apart, and jumps there. When it prints "LISTEN TO THE LOOP", the jump may be audible.
- It takes deep bass out of the music and the effects, because the small speakers of a headset can't play that.
- At most two requests at the same time, together with the recording of voices.
