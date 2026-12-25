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
| Solar system in the room | `Space` | A slow waltz, because everything goes around: harp, celesta, strings | 73 s |
| Earth | `Earth` | Guitar and wooden flute, a summer evening in a meadow | 63 s |
| Mars | `Mars` | A lonely guitar, and somebody who whistles | 77 s |
| Venus | `Venus` | Slow and heavy: bass clarinet, gongs, low strings | 37 s |
| Mercury | `Mercury` | Quick and light: a running marimba | 46 s |
| Jupiter | `Jupiter` | Horns, kettledrums and low strings | 66 s |
| Saturn | `Saturn` | A waltz for a music box, with a harp in circles like the rings | 53 s |
| Uranus | `Uranus` | Five beats in a bar, because this planet lies on its side | 77 s |
| Neptune | `Neptune` | A cello and slow waves, far from home | 51 s |

The music gets softer while somebody talks. During "Listen" on Earth it stops, because there you search for a beep. During the river game on Mars and the suitcase game on Venus it is half as loud.

## Effects

| Moment | File |
|---|---|
| Every journey, when the view turns black. Also the light that flies out of the lamp of the kiosk | `Trip_Leave` |
| Landing on a planet | `Trip_Land` |
| The planets appear around you | `Space_Open` |
| Take hold of the sun, and hold it. The first one also when the sun rises | `Sun_Grab`, `Sun_Hold` |
| Point at a planet | `Planet_Point` |
| Wubbo appears, and giggles when you tap him and he can't answer | `Wubbo_Appear`, `Wubbo_Giggle` |
| A new stamp in the passport | `New_Stamp` |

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

**One long tone for everything that beeps.** ElevenLabs can't keep a rhythm, and the game counts on some: the beep of Sputnik is exactly .3 seconds on and .3 off, and the Morse code has to say J P L. So we asked for one long radio tone, and `radio_tone.py` cuts the beeps, the Morse code and the four sentences of Sputnik out of it. The two notes of `Dish_Voyager` come from it too.

Venus and the places in the distance on Mars borrow some of these sounds, often slower or faster. They changed too.

## Wind

There is only wind where there is air. In space you hear the deck you stand on, and on Mercury only the music.

| Place | File | Why it sounds like this |
|---|---|---|
| Mars | `Mars_Wind` | Soft and dull: the air is very thin and swallows high tones |
| Venus | `Venus_Wind` | Low and slow: the air is very thick |
| Jupiter | `Jupiter_Wind` | Strong gusts |
| Neptune | `Neptune_Wind` | High, and it whistles: the fastest wind of all planets |
| Earth from space, Saturn, Uranus | `Deck_Creaks` | Old boards and rope. No wind |

## In Unity

| Part | What it does |
|---|---|
| `Views/Sound/Music` in the scene, `MusicView` | Plays the right piece and fades between two. `Volume` is how loud all music is, now .4 |
| `Music` in the settings of a planet | Its piece |
| `MusicVolume` in the settings of a minigame | What is left of the music during that game |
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
- `raw/` has the files as ElevenLabs sent them. `raw/not-used/` has the tries that were not chosen.
- A piece from ElevenLabs is not a loop. `make_loops.py` looks for moments with the same chords, whole bars apart, and jumps there. When it prints "LISTEN TO THE LOOP", the jump may be audible.
- It takes deep bass out of the music and the effects, because the small speakers of a headset can't play that.
- At most two requests at the same time, together with the recording of voices.
