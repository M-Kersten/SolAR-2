# The trip to Mars, with real objects

**Built in the game on 23 December 2026 with machine keys (commit 95dc1e1).** This page is the design behind it. Where the two differ, the game is right. To change a model, picture or sound, use the scripts in `Assets/Art/Props/Source~`; the copies in this folder are the first versions.

Version 2 of the plan. It replaces the flat planet card and the floating "Back to space" button.

Version 1 looked too simple and clean, and tearing a strip off a ticket did not work. So every object now has real wood, brass, enamel, paper and wear.

- Try it: https://claude.ai/artifact/D6za2onQqop579VA6nNuZk (private). It uses the real robot and the models from this folder, in metres. It still shows both kinds of button and a day of 24 h 37 min.
- Colours, letters and rules: [style-guide.md](../style-guide.md)
- The commit reports 72 frames per second on a Quest 3 in an automatic test. The user has not judged it on the headset yet.

## The two kinds of button

The user chose **machine keys**. The rubber stamp stays here for the record and is not in the game.

| | Machine keys (chosen) | Rubber stamp (not used) |
|---|---|---|
| Looks like | Two thick old keys in a wooden box with brass frames, hanging under the poster | Two paper tickets on brass clips, with a wooden stamp in front |
| Pointed at | A lamp behind the key goes on: light in the gap and a soft glow, and the key comes up 2 mm | The stamp appears and hovers 6 cm in front of the ticket, which moves back a little |
| Pressed | The key sinks 12 mm in 70 ms and springs back in 300 ms. The box swings and settles. | The stamp hits the paper in 110 ms, stays for 110 ms and leaves red ink. The ticket swings. |
| After "Land here" | A paper ticket slides out of the slot in four uneven pulls, and nods | The ink stays on the ticket |
| Also works for | Every button in the game, and pressing with a finger | Choices with a yes or no. Less suited to settings and lists. |

The press itself is the answer, and it takes about a tenth of a second. The ticket and the ink are extras that play while the trip starts.

## What happens

| Moment | What the player sees | Time |
|---|---|---|
| Point at Mars | Mars grows and a paper tag drops on its twine, swings and hangs still | 130 ms, still after about 1 s |
| Select Mars | The robot takes the rolled poster out of its backpack and flies to the planet | about 850 ms |
| | The poster falls open. The wooden bar knocks, a ripple goes through the paper, and the buttons swing for a moment | 330 ms |
| Press "Land here" | See above. The robot waves and the picture fades. | fade starts after about 0.8 s |
| Press "Not now" | See above. The poster rolls up, goes into the backpack, and the robot flies back. | about 0.6 s |
| Arrive on Mars | The signpost stands in the ground with a long shadow. The robot holds an enamel sign. | – |
| Press the arrow board | It rattles on its nails, then the trip back starts | 90 ms |

While the poster is open the robot's text "Let's go to Mars!" is only spoken. A second panel would cover the planets.

## Models

All in [models](models), in metres.

| File | Parts | Origin | Triangles |
|---|---|---|---|
| `Poster.fbx` | `PosterRod`, `PosterRoll`, `PosterBar` | Middle of the rod | 4492 |
| `Keys.fbx` | `KeyRail`, `KeyLand`, `KeyBack` | Middle of the box; each key at its own middle | 3896 |
| `Stamp.fbx` | `Stamp`, `Clip` | The rubber; the grip of the clip | 1980 |
| `LuggageTag.fbx` | One, with a piece of twine | The hole | 1648 |
| `RobotSign.fbx` | One | The grip on the stick | 1272 |
| `Signpost.fbx` | `SignpostPole`, `SignpostArrow`, `SignpostPlate`, `SignpostGround` | Middle of the arrow board; the ground piece at its own middle | 3860 |

- The front of every model is -Z in Unity when it is imported with "Bake Axis Conversion". UI panels face the same way, so nothing needs a half turn. The first version of this plan said +Z, which was wrong.
- The box hangs 89.5 mm below the middle of the poster's bar. The keys are 119.5 mm to the left and right of its middle.
- `SignpostGround` is a small heap of sand. Give it the material of the planet's own ground.

## Pictures

| File | What it is |
|---|---|
| `models/Props_Color.png` | Colour of all props, 2048 px |
| `models/Props_Surface.png` | Red = dark corners, green = roughness, blue = metal. Not sRGB. |
| `models/Props_Normal.png` | Grain, dents and chips. Import as normal map. |
| [Poster_Mars.png](images/Poster_Mars.png) | The printed poster, 480 x 520 mm, without words |
| `images/Poster_Wear.png` | Red = lost ink, green = shade, blue = stains. Not sRGB. |
| `images/Poster_Normal.png` | Folds and creases of the poster |
| `images/Paper_Normal.png` | Paper fibres, repeats. For tickets and tags. |

All props share one material. Compress the pictures with ASTC 6x6 and use mipmaps.

**Make them again** after a change, from this folder:

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_props.py -- 2048 32
```

`build_layers.py` draws the shapes of the poster in the current folder, and `build_paper.py` prints them in grainy ink. For another planet, change the shapes and the colours.

## The poster

- It is a real sheet of paper: a mesh of about 28 x 40 parts that bows 1 to 2 cm and leaves the roll at the back.
- Let UI Toolkit draw the words into a texture, and lay that on the sheet together with the print and the wear. Then the letters bend, wear and catch light with the paper. A flat panel in front of the sheet would give the trick away.
- Texture size for the words: 1440 x 1560 px (try). If they are not sharp enough on the headset, draw them larger.
- Lost ink becomes paper colour `#eed9b0`. Keep the wear on the small text low: it has to stay readable.
- The lowest 12 mm disappear behind the wooden bar, so no text there.
- `PosterRoll` shrinks to half its thickness while the paper comes out.

## Light

This makes the biggest difference after the materials.

- **The model sun is a lamp.** Everything near it gets an orange edge on that side.
- **One soft main light** from above, left of the player, with shadows. On Mars it stands low and gives long shadows.
- **Brass and enamel need something to reflect.** A small, blurry picture of the surroundings is enough, one for space and one for Mars.
- The robot's shader, `SolAR/Mascot`, does not read normal maps, metal or shadows. The props need their own shader, or URP Lit with one light. Measure the frame time first.
- Real-time shadows cost the most. If 72 frames per second is not possible, bake the shadow of the signpost into the ground and leave out the others.
- In the player's own room, use the same main light and a soft neutral reflection.

## Words on objects

Words are never perfect either. Leave out small bits of the ink or paint, about 15 to 25% on large words and less on small ones.

| Words | How they are made |
|---|---|
| Keys | Cut in and filled with ink, with a thin light edge below the letters |
| Tickets and tags | Printed ink |
| Arrow board | Painted by hand on the coral board |
| Planet name, robot sign | Baked into the enamel, so they shine a little |

## Places

| Object | Place |
|---|---|
| Poster | At 1.1 to 1.2 m, beside the planet, on the side nearest to the middle of the view. In the try-out it is 25 cm to the right and its rod is 23.5 cm above eye level. |
| Robot in space | Between the planet and the poster, with its hand around the knob of the rod |
| Name tag | 11 cm below the edge of the planet, larger when the planet is further away |
| Signpost | 28 cm to the right, 1 m away, arrow board 24 cm below eye level |
| Robot on Mars | 26 cm to the left, 1 m away, with its sign just above eye level |

- The pole goes 1.5 m down from the arrow board. Put `SignpostGround` on the real height of the ground.
- Orbit lines and planets may not cross the poster. Hide the lines that are nearer to the player than the poster.
- Everything turns to the player once, when it appears. After that only small swings that end within a second.

## The robot's hands

- The middle of a hand is 0.27 m along the arm bone (`Arm_L`, `Arm_R`), at the size of the model. The bone itself is 0.5 m long, so its end is not the hand.
- **The object stays still and the hand goes to it.** Do not hang the poster or the sign on the arm bone: the text would move with every animation.
- So while the robot holds something, stop its floating movement and turn the arm in `LateUpdate`, after the animation.

## What changes in the code

| Now | Becomes |
|---|---|
| `PlanetCardView`: card up to 1.1 m away, 18 degrees below the planet | Poster beside the planet |
| `PlanetLabelView`: name label | Tag on twine |
| `SurfacePanelView`: button 1 m ahead and 0.5 m down | Signpost |
| `DialogBoxView`: speech bubble above the robot | Enamel sign in its hand on Mars, nothing in space while the poster is open |
| `PlanetInfo`: name and summary | Also a printed poster and up to three facts |

A key keeps a fixed target that is a little larger than the key itself. Only the visible key moves, or its edge slips away from the pointer and it flickers.

## Still open

- **Landscapes:** only Mars has one. The other seven planets have a poster with a worn grey key that says "Coming soon". They share three pictures (rock, gas, ringed), each in the planet's own two inks.
- **Words:** the facts come from NASA's planetary fact sheet. A day is from sunrise to sunrise, so on Mars it is 24 h 40 min. One turn around its axis takes 24 h 37 min; do not mix the two.
- **Sounds:** made by a script for now. Decide after hearing them on the headset whether real recordings are needed.
- **Judge on the headset:** sharpness of the small text, brightness of the paper, and whether the poster covers too much of the planets.
