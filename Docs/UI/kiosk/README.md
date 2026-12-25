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
| Press the bell | The button sinks 6.5 mm and the bell rocks | 60 ms down, 160 ms back |
| | The guide jumps up from behind the counter, lands on it, waves and says "Hi, I'm Wubbo, your travel guide!" | 260 ms wait, then 620 ms |
| | The card lifts off its hooks and drops out of sight. Now the keys can be pressed. | 620 ms |
| Press "Explore" | The key sinks. A ticket "ONE WAY / SPACE" comes out of the slot in four pulls. Then the lamp of the kiosk becomes the sun, see [below](#the-lamp-becomes-the-sun). | 420 ms for the ticket, the lamps go off after 1.1 s |
| Press "Settings" | The key stays down with its lamp on. The box swings down and settles. | 460 ms, settles in 1.1 s |
| Press "Done", or "Settings" again | The box swings back up under the roof and the key pops up | 430 ms |
| Settings on a trip | The robot brings the box on a rod. "Done" goes back to where the player came from. | – |

- **On later visits** the card is gone and the guide is already on the counter. "Explore" goes straight to placing the sun.
- **While the box is open** the bell cannot be pressed, because the box hangs in front of it. "Explore" still works: the box goes up first.
- **One movement at a time.** A press makes the box swing for half a second. Stop that swing before the box goes up, or the swing wins and the box stays down. This happened in the try-out.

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
- "Move Sun" in the passport, and the planets after "Place it here", still fade through black.

## Every change can be noticed at once

| Setting | Keys | Value in `SettingsModel` | What the player notices |
|---|---|---|---|
| Sound | Off, 1, 2, 3, 4 | `Volume` 0, .25, .5, .75, 1 | The click of the key itself has the new volume |
| Controller vibration | Off, On | `Vibration` | Two short buzzes when it goes on |
| Darken edges while moving | Off, On | `ComfortVignette` | The edges go dark for 0.9 s when it goes on. After that it works while the deck sails, on Jupiter and down to the meadow on Earth. Not when the kiosk leaves: there the player sees their own room, which stands still |

- An older saved volume can lie between two keys. Take the nearest one, but never turn a soft volume into "Off".
- "Off" has no lamp. It is down and all the lamps are out.
- With sound on "Off" the keys are silent, so the movement has to say enough.
- "Tutorial" is the short name for "Play the tutorial again". It brings the player back to the first visit, with the card and the bell.

## Models

All in [models](models), in metres. The front is -Z in Unity when they are imported with "Bake Axis Conversion", the same as the other props.

| File | Parts | Origin | Triangles |
|---|---|---|---|
| `Kiosk.fbx` | `KioskBody` 15648, `KioskAwning` 2944, `KioskLegs` 560, `KioskFeet` 848, `KioskLamp` 688, `KioskBulb` 316, `KioskSignLamps` 1672, `KioskSignBulbs` 552 | Front of the counter top, in the middle. Legs: their top. Feet: the floor. Lamp and bulb: the hook. | 23228 |
| `Bell.fbx` | `Bell` 1060, `BellButton` 236 | On the counter; the button at its own middle | 1296 |
| `RingCard.fbx` | One | Its middle | 804 |
| `Passport.fbx` | One, closed | Its middle | 896 |
| `SettingsBox.fbx` | `SettingsBox` 5300, `SoundKey` 284, `RockerKey` 356 | The rail or rod it hangs on; each key at its own middle | 5940 |

With five sound keys, two rockers and the key box from the trip to Mars, the whole scene is about 38,000 triangles without the robot.

`KeyRail`, `KeyLand` and `KeyBack` come from `Keys.fbx` of the trip to Mars. "Explore" uses the coral key, and "Settings", "Tutorial" and "Done" use the cream one.

**Pictures:** `Kiosk_Color.png`, `Kiosk_Surface.png` (red = dark corners, green = roughness, blue = metal, not sRGB) and `Kiosk_Normal.png`, all 2048 px and one set for everything in this folder. They work with `SolAR/Prop`. Compress them with ASTC 6x6 and use mipmaps.

**Icons** in [images](images): `icon-explore`, `icon-settings`, `icon-done` and `icon-tutorial`, white on nothing, 128 px and SVG.

**Make them again** after a change, from this folder, in about a minute:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_kiosk.py -- 2048 32
```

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
| Passport, lying down, turned 13 degrees | .30 | .0055 | .065 |
| Guide, on the counter | -.27 | .001 | .055 |
| Guide, hidden behind the counter | -.27 | -.30 | .285 |
| Settings box | .16 | .560 | -.130 |
| Lamp hook | -.25 | .634 | .200 |
| Legs | 0 | -.345 | 0 |
| Name on the board, 540 x 110 mm | 0 | .812 | -.0228 |
| Poster in the frame, 170 x 186 mm | -.25 | .500 | .3665 |

- **The box under the roof** is turned 88 degrees around its rail, with its front down.
- **The counter** is 31 cm below the eyes, and the kiosk stands 1.2 m away.
- **The legs stretch.** They are 0.6 m long at scale 1. Set their height so that they reach 2 cm above `PlayerRig.FloorHeight`, and put `KioskFeet` on the floor. Then the kiosk also fits someone who sits or is small. If the legs would be shorter than 25 cm, raise the counter.
- **Room needed:** 1.10 m wide and 0.70 m deep. The lamps reach 1.0 m above the counter, which is about 70 cm above the eyes.

## Places on the settings box

Measured from the rail, X to the right and Y up.

| Part | X | Y |
|---|---|---|
| Title "SETTINGS", 40 px | 0 | -.100 |
| Labels, 24 px, left edge | -.231 | -.166 Sound, -.246 vibration, -.326 edges |
| Sound keys | -.1016, -.0288, .0440, .1168, .1896 | -.166 |
| Rockers | .142 | -.246, -.326 |
| Tutorial, Done | -.1195, .1195 | -.432 |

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
- Virtual shadows do not fall on the real floor. Put a soft dark spot under each foot, about 12 cm wide, or the kiosk seems to float.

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
- **Free floor:** what to do when there is no room of 1.10 x 0.70 m, for example with a table in front of the player.
- **The passport** is only a closed booklet here. Its pages are not designed yet, so it cannot be pressed.
- **The three posters** that roll down with the first question (step 3 of the introduction) can hang on the same rail as the settings box. That is not designed yet.
- **To judge on the headset:** height of the counter, size of the sound keys when pointing from 1.1 m, the lamps near the top of the view, and the frame time next to passthrough. Also how dark the room is with the solar system in it, and if the kiosk goes through the floor at the right height.
