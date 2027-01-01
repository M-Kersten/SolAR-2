# The travel kiosk and the settings box

**Approved by the user on 23 December 2026, to be built in the game.** Version 1. It has been tried on a computer screen, not in Unity and not on the headset. The points under "Still open" are not decided.

The kiosk replaces the main menu and the settings box replaces the settings panel. Both use the machine keys that the user chose for the trip to Mars.

- Try it: https://claude.ai/artifact/HmdxcMU2aCnFgpaYJrc5kF (private). It uses the models from this folder and the real robot, in metres. The room is only a stand-in.
- Pictures: [kiosk](images/view-kiosk.jpg), [settings](images/view-settings.jpg), [from the side](images/view-side.jpg), [in a dark room](images/view-dark.jpg), [on a trip](images/view-trip.jpg)
- Colours, letters and rules: [style-guide.md](../style-guide.md)

## The idea

- **The kiosk stands in the player's own room**, on the real floor, as in the plan for the travel agency. It does not float in front of the galaxy.
- **Settings is an attic hatch.** One wooden box lies flat under the roof with its keys hanging down. It swings down on two leather straps. On a trip the robot holds the same box on the rod of the posters.
- **One kind of control for one kind of choice.** All of them are keys that you press. There is no slider and no checkbox.

| Choice | Control | How you see the answer |
|---|---|---|
| Do something | Thick key, 213 x 70 mm | It sinks and comes back |
| One of a few | Row of five keys, 70 x 59 mm each, like an old radio | The pressed key stays down and the last one pops up. The lamps of 1 up to the chosen number are on. |
| On or off | Rocker key, 166 x 59 mm | It tips over. One half is low and the lamp behind "On" lights up. |

**Coral means forward, cream means aside or back.** So Explore is coral, and the settings box has no coral key at all.

## What happens

| Moment | What the player sees | Time |
|---|---|---|
| First visit | Nobody is there. A paper card hangs over the keys: "RING THE BELL, and your travel guide comes up". The bell glows softly. | – |
| Press the bell | The button sinks 6.5 mm, springs back and the bell rocks | 60 ms down, 300 ms back, rocks for 700 ms |
| | The guide jumps up from behind the counter and lands on it. It bends, the wood gives way, and the keys and the lamp swing along. Then it waves and says "Hi, I'm Wubbo, your travel guide!" | 260 ms wait, then 620 ms |
| | The card drops off its hooks and lands flat on the floor in front of the kiosk, with its words up. Now the keys can be pressed. It stays there until the kiosk leaves. | As long as a real fall: about 450 ms |
| A new passport | Right after "Hi" he asks how old the player is. A board with two keys falls down on two cords, and swings until it is still. The pressed key stays down and glows, he answers, and the board goes up again. See [how Wubbo asks](../../Levels/README.md#how-wubbo-asks). | After 7 s without an answer he goes on. The board stays. |
| Press "Explore" | The key sinks. A ticket "ONE WAY / SPACE" comes out of the slot in four pulls. Then the lamp of the kiosk becomes the sun, see [below](#the-lamp-becomes-the-sun). | 420 ms for the ticket, the lamps go off after 1.1 s |
| Press "Settings" | The key stays down with its lamp on. A latch clicks, the box falls open and swings until it hangs still. | 90 ms, then 360 ms, still after about 1 s |
| Press "Done", or "Settings" again | The box swings back up under the roof and the key pops up | 430 ms |
| Settings on a trip | The robot takes the box on its rod out of its backpack. "Done" puts it back, and goes back to where the player came from. | – |

- **On later visits** the card is gone and the guide is already on the counter. "Explore" goes straight to placing the sun.
- **While the box is open** the bell cannot be pressed, because the box hangs in front of it. "Explore" still works: the box goes up first.
- **One movement at a time.** A press makes the box swing for half a second. Stop that swing before the box goes up, or the swing wins and the box stays down. This happened in the try-out.

## The travel agency around it

![The folding screen, the kiosk, and the map, the fern and the bookcase](images/view-travel-agency.jpg)

Added on 28 December 2026, because the kiosk said too little about what this place is and what the player can expect. The same as a [film of 84 seconds with sound](images/travel-agency.mp4). The room in it is a stand-in. **Tested in the editor, not on the headset yet.**

**The name on the board** is "WUBBO'S TOURS / TO EVERY PLANET, AND BACK", in Dutch "WUBBO'S REIZEN / NAAR ELKE PLANEET, EN TERUG". It was "SolAR / TRAVEL AGENCY". SolAR is still the name on the passport and of the magazine.

**On the first visit** he tells what this place is, in 28 seconds: who he is, a question (since 1 January 2027, see [how Wubbo asks](../../Levels/README.md#how-wubbo-asks)), welcome, eight planets, he knows the way, a stamp at every stop, and look around. "Explore" works all that time. The lines are in [Stories](../../Characters/Stories.md#what-he-says).

**After that the player can point at eight things**, and he looks at it and tells about it. A pinch works, and so does pointing and holding still.

| Thing | What he says |
|---|---|
| The folding screen | My posters! I look at them every single day. / *Mijn posters! Daar kijk ik elke dag naar.* |
| The two suitcases in the kiosk | My suitcase! Still as good as new. Funny, isn't it? / *Mijn koffer! Nog zo goed als nieuw. Gek, hè?* |
| The map on its stand | Our whole trip! Eight stops, and home before dinner. / *Onze hele reis! Acht haltes, en voor het eten thuis.* |
| The brass planets on the bookcase | Mercury is the fastest. And Neptune hardly moves! / *Mercurius is het snelst. En Neptunus beweegt bijna niet!* |
| The top shelf | I've read them all. The one about Saturn ten times! / *Allemaal gelezen. Die over Saturnus wel tien keer!* |
| The second shelf | A holiday on Venus! Nice and warm, it says. / *Op vakantie naar Venus! Lekker warm, staat erin.* |
| The two shelves below | Real moon rock! It says so on the label. / *Echte maansteen! Dat staat op het kaartje.* |
| The plant on the stool | This is Fern. She looks after the shop while we're away. / *Dit is Varen. Die past op de winkel als wij weg zijn.* |

- **Later visits:** he is already there and greets by himself after 1.5 seconds: "There you are again, little astronaut!" Before this he said nothing until the bell rang.
- **The bell again:** he says one line about the bell, and not the whole introduction.
- **Not while he introduces himself, and not behind the settings box.** Then the things can't be pointed at, so a hand that rests on something doesn't cut him off.
- **In the demo** the hint "Point at Explore" now waits for 12 seconds of silence. It came at once, right after "Look around!".

**What the things tell without words:**

- **The posters are Wubbo's idea of space, and they are wrong.** Venus is a warm, wet jungle, and the red spot of Jupiter is tiny. He finds that out on the way, see [Stories](../../Characters/Stories.md).
- **Uranus has no poster**, only a question mark. When the passport has the answer of Uranus, the photo hangs there that the player took with Voyager 2.
- **His suitcase still has its price tag**, and his books are worn. He has never been anywhere, but he only tells that on Mars.
- **The map shows the order of the trip**, from stop 1 to 8. It says itself that it is not to scale.
- **The planetarium** turns at the real speeds, compared to each other. The Earth needs 30 seconds, Mercury 7, and Neptune more than an hour.

## The passports on the counter

![Three passports, of which the first one is taken](images/view-passports.jpg)

Since 28 December 2026 three passports stand in a wooden stand next to the bell. **Each passport is one saved journey**, so the player can stop and go on later, start from the beginning without losing anything, or share the headset.

- **The tag says how far it is:** "New", or "3 of 8" friends who have answered.
- **Press the whole passport to take it.** It stands 24 mm higher than the others, and the game goes on with it. The next session starts with the same one.
- **The coral key says what will happen:** "Explore" for a new passport, "Continue" for a journey that has begun.
- **There is no key for saving.** Every stamp, place and answer is saved at once. A planet that the player leaves before the answer starts again, see [the story](../../Story/README.md#when-the-player-stops-halfway).
- **"Start over"** in the settings box empties only the passport that is taken. It asks "Erase trip?" first when there is an answer in it, and needs a second press within 5 seconds. Holding still is not enough for this key.
- While the settings box is open, the passports can't be pressed.
- **The demo** has no stand and saves nothing. There the single closed passport still lies on the counter.

The files are `passport-1.json` to `passport-3.json` in the folder `Passports` of `Application.persistentDataPath`. On the headset that is `Android/data/<app>/files/Passports`, so they can be copied to a computer. A new version is first written next to the old one, so a flat battery can't break it. A file that can't be read gets the name `.broken` behind it and the passport is new. The code is in `PassportFiles` and `PassportModel`.

Progress from versions before this one goes once into the first passport that is still new.

## Weight and shadows

- **Everything that hangs uses the same pendulum** (`Swing`): the keys, the lamp, the card and the settings box. A longer one swings slower. See the table in the [style guide](../style-guide.md#motion).
- **The guide has weight.** Its jump is a real throw, so it is slow at the top. When it lands, it bends and comes up again.
- **Soft dark spots** lie under the bell, the passport and the guide, behind the box with keys, and on the real floor under the kiosk. They are flat pictures (`SolAR/Soft Spot`), not shadows that are worked out. The spot under the guide gets smaller and lighter while it is in the air.
- **The kiosk leaves in steps.** The bulbs go off one by one and glow on for 0.9 s. The kiosk trembles, tilts a little and sinks. Dust comes off the floor around its feet, and the dark spot closes after it.
- Only the kiosk trembles. The room and the player never do.

## The lamp becomes the sun

Added on 25 December 2026. The way from the kiosk to placing the sun does not fade to black any more. The player keeps seeing their own room.

![The lamps go off, the light flies out, the kiosk goes through the floor, and the sun rises](images/sunrise.jpg)

The same as a [clip of nine seconds](images/kiosk-to-sun.mp4), without sound. The room in it is a stand-in.

| Time | What the player sees |
|---|---|
| 0 s | The lamps over the name go off and the room gets dark. Wubbo jumps behind the counter. |
| 0.6 s | The hanging lamp has become brighter. Its light flies out, and the bulb stays behind, cold. |
| 0.85 s | The kiosk gets loose and goes down through the real floor in 1.5 s. The light circles over it and shines on it. |
| 2.7 s | The light is where the sun has to be. A flash, sparks and a short buzz, and the sun grows out of it in 1 s. |
| 2.7 to 4.7 s | A wave of sunlight goes through the room from front to back. Behind it the room is light again. |

- **The room stays a little dark while the solar system is in it:** 32% around the sun and 52% to the sides and behind the player. In front of a white wall the glow of the sun and the orbits hardly show without that. Change it with `Darkness` and `Darkness Around` in `PassthroughView`, on the camera in the scene.
- **The headset draws the room behind transparent pixels.** Black that is half transparent makes the room darker, and colour without alpha adds light to it. `SolAR/Room Light` does both, as a skybox, so it costs nothing where something else is in front.
- **The real floor can't hide anything.** That is why a patch with `SolAR/Room Floor` lies on it while the kiosk goes down. It draws the same light as the skybox around it, so nobody sees the patch. Change the light only in `RoomLight.hlsl`, which both use.
- **The solar system is made before anything moves**, still too small to see. The picture halts for a moment then.
- **Start over in the middle** and the kiosk is back, with its lamps on. The sun does not come then.
- "Move Sun" in the passport still fades through black.
- What comes after this is in [The planets are born](#the-planets-are-born).

## The planets are born

Added on 26 December 2026. The sun has its place, and now the solar system is born around the player, the way it really went. This moment used to fade through black.

![The sun draws in the light, it starts to shine, the dust becomes a disk, and the planets grow in it](images/birth.jpg)

Since 28 December 2026 it takes twice as long, Wubbo explains what happens, and it has its own music. Merijn asked for that: "the buildup of the solar system may take a bit longer and have a bit more explanation, also make the music more exciting here to match the visuals".

| Time | What the player sees, hears and feels | What Wubbo says | The music |
|---|---|---|---|
| 0 s | The player takes Wubbo's hand: this is a good place. The sun draws in all light. It gets small, the room gets almost dark, and dust comes in from all sides. | "Look! It all started with dust." | Soft strings that swell |
| 4 s | **The sun starts to shine.** It springs open with a deep boom, and a wave of light goes through the dust and through the room. | | The whole orchestra, on the first loud beat |
| 4.5 to 8.6 s | The dust falls together and turns faster and faster, until it is a flat disk. It hangs at an angle, so the player looks down on it. | "It spun faster and faster, until it was flat as a pancake!" | Fast strings and drums |
| 10, 11, 12 and 13 s | Mercury, Venus, Earth and Mars are born. Each one collects the dust in its way, and draws a tail of light. It plays its own note, and holds it while it races around the player. | "Dust sticks to dust. That's how planets are born!" | A planet on every second beat |
| 16, 17, 18 and 19 s | Jupiter, Saturn, Uranus and Neptune are born. | "Near the Sun they stay small. Far away they become giants!" | Heavy brass and big drums |
| 19.5 to 24 s | The disk turns flat, and the player stands in the middle of it. The planets glide to their places. | Nothing: this is to look around | The climax |
| 24 s | All planets sing together, the last dust blows away, and the room is light again. | A moment later: "Wow! In real life that took millions of years!" | The last chord, and then the waltz of space |

- **The second time takes less than 6 seconds,** and Wubbo says nothing then. Only the end of the music is heard.
- **The music and the picture have the same clock.** The music has 120 beats per minute, so a beat every half second, and every planet is born on a beat. All times are in `BirthTimes`. Change them together with [birth_music.py](../../Sound/source/birth_music.py).
- **The music makes room for Wubbo,** but less than elsewhere: 60% of it stays. Change that, and how loud it is, with `Birth Talk Volume` and `Birth Volume` in `MusicView`.
- **Wave a hand through the dust,** and it swirls away from it.
- **The player keeps seeing the shapes of their own room,** also in the dark part. So nobody loses their balance. Change how dark it gets with `Darkness Before Birth` and `Darkness At Birth` in `PassthroughView`.
- **There is one flash, and it swells.** After that nothing blinks.
- **After the birth it stays alive.** The planets turn, and a belt of asteroids lies between Mars and Jupiter. See [the solar system in the room](../../Planets/solar-system.md).
- **The planets are in the right order now.** Mars used to be closer to the sun than Venus and Earth, and Neptune closer than Uranus. From the sun outwards they are at .80, 1.35, 2.0, 2.5, 3.0, 3.4, 3.7 and 3.9 metres. The real distances don't fit in a room: Neptune would be 62 metres away. Change them in `SolarSystem.prefab`.
- **The dust costs little.** All 14,000 specks are one mesh, and the shader knows where each one is at any moment. Nothing is calculated for a speck in the code.
- When everything happens is in `BirthTimes`, what happens then in `PlanetBirthView`, the way of each planet in `PlanetOrbit`, and the dust in `StarDustView` with `StarDust.shader` and `StarGas.shader`.
- The sentences of Wubbo are `Birth Dialogs` and `Born Dialog` in `PlacementModel`. Hear them in [English](../../Characters/Voices/listen/birth.mp3) and in [Dutch](../../Characters/Voices/nl/listen/birth.mp3).

How it really went: [a cloud of dust and gas](https://spaceplace.nasa.gov/solar-system-formation/) of 4.6 billion years ago, that [turned faster while it shrank](https://www.astronomy.com/science/how-did-the-solar-system-form/), and planets that [sweep their orbit clean](https://www.eso.org/public/news/eso1436/). Close to the Sun it was too hot for ice, so there was little to grow from. Far away there was much more. In the game the disk only gets flat when the sun shines, because in the dark nobody would see it. In reality the disk came first.

## Every change can be noticed at once

| Setting | Keys | Value in `SettingsModel` | What the player notices |
|---|---|---|---|
| Sound | Off, 1, 2, 3, 4 | `Volume` 0, .25, .5, .75, 1 | The click of the key itself has the new volume |
| Controller vibration | Off, On | `Vibration` | Two short buzzes when it goes on |
| Darken edges while moving | Off, On | `ComfortVignette` | The edges go dark for 0.9 s when it goes on. After that it works while the deck sails, on Jupiter and down to the meadow on Earth. Not when the kiosk leaves: there the player sees their own room, which stands still |
| How old the player is, for this passport | Up to 12, 13 and older. They hang under the box, on a board of their own | `Audience` in `PassportModel` | Wubbo says what it means. On a trip too, as soon as nobody else is talking |

- An older saved volume can lie between two keys. Take the nearest one, but never turn a soft volume into "Off".
- "Off" has no lamp. It is down and all the lamps are out.
- With sound on "Off" the keys are silent, so the movement has to say enough.
- "Start over" empties the passport that is taken and brings the player back to the first visit, with the card and the bell. See [above](#the-passports-on-the-counter). Until 28 December 2026 this was the key "Tutorial", which kept the stamps.

## Models

All in [models](models), in metres. The front is -Z in Unity when they are imported with "Bake Axis Conversion", the same as the other props.

| File | Parts | Origin | Triangles |
|---|---|---|---|
| `Kiosk.fbx` | `KioskBody` 15648, `KioskAwning` 2944, `KioskLegs` 560, `KioskFeet` 848, `KioskLamp` 688, `KioskBulb` 316, `KioskSignLamps` 1672, `KioskSignBulbs` 552 | Front of the counter top, in the middle. Legs: their top. Feet: the floor. Lamp and bulb: the hook. | 23228 |
| `Bell.fbx` | `Bell` 1060, `BellButton` 236 | On the counter; the button at its own middle | 1296 |
| `RingCard.fbx` | One | Its middle | 804 |
| `Passport.fbx` | One, closed. Three of them stand on the counter, at 72% of their size | Its middle | 896 |
| `PassportStand.asset`, only in Unity | One, made of the shelf in the kiosk | On the counter | 468 |
| `SettingsBox.fbx` | `SettingsBox` 5300, `SoundKey` 284, `RockerKey` 356 | The rail or rod it hangs on; each key at its own middle | 5940 |

| `KioskThings.fbx` | 26 parts: folding screen, map, bookcase with planetarium and ivy, fern, and what is new on the kiosk | Furniture: the floor. What hangs: its hook. What stands on or in the kiosk: the origin of the kiosk | 25390 |

With five sound keys, two rockers and the key box from the trip to Mars, the kiosk is about 38,000 triangles without the robot, and with the things around it about 63,000. On a Mac the new things cost .1 to .4 ms for a picture, 6 to 28% more than the kiosk alone.

`KeyRail`, `KeyLand` and `KeyBack` come from `Keys.fbx` of the trip to Mars. "Explore" uses the coral key, and "Settings", "Start over" and "Done" use the cream one.

**Pictures:** `Kiosk_Color.png`, `Kiosk_Surface.png` (red = dark corners, green = roughness, blue = metal, not sRGB) and `Kiosk_Normal.png`, all 2048 px and one set for everything in this folder. They work with `SolAR/Prop`. Compress them with ASTC 6x6 and use mipmaps.

**Icons** in [images](images): `icon-explore`, `icon-settings`, `icon-done` and `icon-tutorial`, white on nothing, 128 px and SVG.

**Make them again** after a change, from this folder, in about a minute:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_kiosk.py -- 2048 32
```

The things around the kiosk are made in `Assets/Art/Props/Source~`. First the pictures, once for each language, and then the models:

```bash
python3 build_kiosk_prints.py english
```

```bash
python3 build_kiosk_prints.py dutch
```

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_kiosk_things.py -- 2048 32
```

All paper is on one picture, `KioskPrints.png`, with a Dutch one of the same name. `kiosk_sheet.py` says where each print is on it. `TranslatedPrintsView` changes the picture with the language.

`prop_kit.py` holds the materials and tools. It started as a copy of `build_props.py`, with leather, painted boards and striped canvas added.

## Places on the kiosk

Measured from the kiosk's origin in Unity: X to the right, Y up, Z away from the player.

| Part | X | Y | Z |
|---|---|---|---|
| Key box (`KeyRail`) | 0 | -.110 | -.0365 |
| Keys | -.1195 Settings, .1195 Explore | -.110 | -.0365 |
| Card over the keys | 0 | -.100 | -.0615 |
| Bell | 0 | 0 | .055 |
| Bell button, from the bell | 0 | .060 | 0 |
| Stand with the passports, 112 mm apart, leaning back 12 degrees | .262 | 0 | .045 |
| Passport in the demo, lying down, turned 13 degrees | .30 | .0055 | .065 |
| Guide, on the counter | -.27 | .001 | .055 |
| Guide, hidden behind the counter | -.27 | -.30 | .285 |
| Settings box | .16 | .560 | -.130 |
| Lamp hook | -.25 | .634 | .200 |
| Legs | 0 | -.345 | 0 |
| Name on the board, 540 x 110 mm | 0 | .812 | -.0228 |
| Poster in the frame, 170 x 186 mm | -.25 | .500 | .3665 |

Around the kiosk, seen from the player, who stands 1.2 m in front of the counter. Everything turns its front to the player and is a child of `KioskFeet`'s place on the floor, so it goes down together with the kiosk.

| Thing | Direction | Distance |
|---|---|---|
| Folding screen | 52 degrees to the left | 1.58 m |
| Fern | 31 degrees to the right | 1.34 m |
| Map | 41 degrees to the right | 1.60 m |
| Bookcase | 71 degrees to the right | 1.36 m |

- **The box under the roof** is turned 88 degrees around its rail, with its front down.
- **The counter** is 31 cm below the eyes, and the kiosk stands 1.2 m away.
- **The legs stretch.** They are 0.6 m long at scale 1. Set their height so that they reach 2 cm above `PlayerRig.FloorHeight`, and put `KioskFeet` on the floor. Then the kiosk also fits someone who sits or is small. If the legs would be shorter than 25 cm, raise the counter.
- **Room needed:** 1.10 m wide and 0.70 m deep for the kiosk. With everything around it, about 3.4 m wide and 1.7 m deep. The lamps reach 1.0 m above the counter, which is about 70 cm above the eyes.

## Places on the settings box

Measured from the rail, X to the right and Y up.

| Part | X | Y |
|---|---|---|
| Title "SETTINGS", 40 px | 0 | -.100 |
| Labels, 24 px, left edge | -.231 | -.166 Sound, -.246 vibration, -.326 edges |
| Sound keys | -.1016, -.0288, .0440, .1168, .1896 | -.166 |
| Rockers | .142 | -.246, -.326 |
| Start over, Done | -.1195, .1195 | -.432 |

- The words lie on Z -.0029 (labels), -.0192 (sound keys) and -.0212 (large keys). On a rocker they follow its two slopes.
- Targets: 73 x 78 mm for a sound key, 190 x 78 mm for a rocker, 234 x 98 mm for a large key. The targets of the five sound keys touch but do not overlap.
- A sound key goes 10.5 mm in and stays at 7 mm. A rocker tips 9.5 degrees to each side in 80 ms.
- The title is 40 px here, not 72. The board has room for one line above three settings.

## On a trip

- The rod is 23.5 cm above the eyes and 1.12 m away, 15 cm to the right, the same place as the poster. The robot holds the knob, as with the poster.
- Its lamps are off while it is stored and go on when it is down or held.
- `MenuAnchorView` already looks for a free place that is not behind a planet or the robot. Keep that check, with a radius of about 35 cm because the box is wider than the old panel. Do not come closer than 1 m if there is room.

## Light

- `SolAR/Prop` has its own lamp above the player's left shoulder. So in the game everything stays readable in a dark room.
- **The three lamps on the kiosk are the reason why.** The first design had one lamp, behind the settings box, and the box could not be read in a dark room. Two curved lamps over the name board now light the front.
- The bulbs glow by themselves (`#ffcf87`). For the warm light on the back wall, try the glow of the model sun (`_ModelSun`) at the bulb of the hanging lamp. There is no model sun in the room at that moment, so this costs nothing extra.
- Virtual shadows do not fall on the real floor. A soft dark spot under each foot and one under the whole kiosk make it stand. That spot also has to darken the camera picture, so its shader writes alpha.

## What changes in the code

| Now | Becomes |
|---|---|
| `MainMenuView` with a panel | The kiosk, with `MachineKey` for both keys |
| `MenuAnchorView`: main menu at a fixed place in front of the galaxy, larger when further away | The kiosk stands on the floor in front of the player and always has its real size |
| `PassthroughView`: the room only shows while placing the sun | The room also shows at the kiosk, and since 25 December 2026 with the whole solar system in it |
| `SettingsView`: slider and toggles | The settings box |
| `MachineKey`: always comes back | Can also stay down with its lamp on, for "Settings" and the sound keys |
| – | A rocker, and a group in which one key is down |
| `PauseMenuView` opens settings as a panel | The robot brings the box |

`PropButton`, `PropWords` and the lamp material can stay as they are.

## Sounds

| Moment | Sound |
|---|---|
| Bell | One bright ring that fades in 1.5 s |
| Guide lands | Small wooden tap |
| Card goes away | Paper |
| Sound key | Click down, and a lighter click from the key that pops up |
| Rocker | One dull click |
| Box comes down | Creak of leather, then a knock |
| Box goes up | The same, softer |

"Explore" and the large keys use the sounds that the game already has. So does the way to the sun: a key for the lamps, the jump of Wubbo, the settings box for the kiosk that goes down, `Trip_Leave` for the light that flies and `Sun_Grab` for the sun that rises.

## Still open

- **The button "I know how this works"** from the plan: on later visits "Explore" already skips the introduction. The first visit has no skip button. Does someone who has played before on another headset need one?
- **Free floor:** what to do when there is no room of 1.10 x 0.70 m, for example with a table in front of the player. Since 28 December 2026 the furniture beside the kiosk needs more, and in a small room it can stand in a real wall or couch. It could stay away there, or come closer to the kiosk.
- **The passport** is only a closed booklet here. Its pages are not designed yet, so it cannot be pressed.
- **The three posters** that roll down with the first question (step 3 of the introduction) can hang on the same rail as the settings box. That is not designed yet.
- **To judge on the headset:** if the bookcase is not too far to the side, if the small letters on the posters can be read, if the numbers and tags of the passports can be read from 1.2 m, height of the counter, size of the sound keys when pointing from 1.1 m, the lamps near the top of the view, and the frame time next to passthrough. Also how dark the room is with the solar system in it, and if the kiosk goes through the floor at the right height.
