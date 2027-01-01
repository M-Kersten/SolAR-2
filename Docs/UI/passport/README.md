# The passport

**Approved by the user on 24 December 2026, to be built in the game.** Version 1. It has been tried on a computer screen, not in Unity and not on the headset. The points under "Still open" are not decided.

> **Changed on 28 December 2026.** The paper side is twice as wide and folds in the middle, the keys are a little smaller, and a photo opens the lesson. The measures of today are in [The wide passport](wide/README.md). What the keys do, how a page turns and how Wubbo stamps is still as it is here.

The passport replaces the pause menu and the three-line button above the wrist. It also keeps the stamps of the travel agency plan. It uses the machine keys that the user chose for the trip to Mars.

- Try it: https://claude.ai/artifact/MFefMaa5NqCqRjuCBmqLYE (private). It uses the models from this folder and the real robot, in metres. The grey hand stands in for the player's own hand.
- Pictures: [on the wrist](images/view-wrist.jpg), [on Mars](images/view-mars.jpg), [turning a page](images/view-page.jpg), [the stamp](images/view-stamp.jpg), [the last page](images/view-space.jpg), [while placing the sun](images/view-home.jpg)
- Colours, letters and rules: [style-guide.md](../style-guide.md)
- Added later: the first page is [the story](../../Story/README.md#the-overview-the-first-page-of-the-passport), and on a planet the second one is a [map](../map/README.md) of the places around you. The last page, "Who came first?", is gone since 25 December 2026: its line "Who is next?" is now the end of the story page.

## The idea

- **A leather travel case with two halves.** On the right are four keys for what you want to do now. On the left is a pad of paper on two brass rings, for where you have been.
- **The menu and the reward are the same object.** Each time a player pauses, they see their stamps.
- **The keys never change places.** Only the second key changes, because it depends on where you are.
- **A page turns like real paper.** It goes over the top edge and hangs behind the case.

## The keys

| Place | On a planet | In space | While placing the sun | What it does |
|---|---|---|---|---|
| Name plate | ON MARS | IN SPACE | AT HOME | – |
| 1, coral | Continue | Continue | Continue | `menu.Close` |
| 2, cream | To space | Move Sun | Brass plate, no key | `playerState.BackToSpace`, `playerState.MoveSolarSystem` |
| 3, cream | Settings | Settings | Settings | `menu.OpenSettings`: the robot brings the settings box |
| 4, cream | To the kiosk | To the kiosk | To the kiosk | `playerState.BackToMainMenu` |

- **Short words.** "Back to space" and "Move the Sun" do not fit on a key at 12 mm. Keep every word under 80 mm.
- **The brass plate** (`PassportBlank`) closes the second hole. A key that does nothing would be confusing.

## What happens

| Moment | What the player sees | Time |
|---|---|---|
| Palm to the face, or a look at the left controller | The closed passport above the wrist, at 42% of its size (58 x 78 mm), with a soft glow. It hangs behind a little when the hand moves. | As the button now |
| Press it | It flies to its place, grows to full size and the cover opens. The cover knocks against its hinge and the pages flutter. | 420 ms, the cover starts after 150 ms |
| Point at a key | Its lamp goes on and it comes up 1 mm | 140 ms |
| Press a key | It sinks 4.8 mm. The case rocks a little. | 70 ms down, 300 ms back |
| Point at a corner of the paper | The corner curls up | 140 ms |
| Press the corner | The loose end comes up at once, the page goes over the top and falls behind the case. The page below comes along for a moment. | 600 ms |
| Continue | The cover closes, and the passport goes back to the wrist | 260 ms, then 380 ms |
| Settings | The passport closes and the robot brings the box. "Done" brings the passport back. | – |

- **The other ways to open it stay the same:** the menu button of the left controller and the pinch with the palm up. The same action closes it.
- **After opening it stays still in the room**, so both hands are free. It does not follow the head or the hand.
- **The page that hangs behind the case** must be hidden while the cover is more than 90 degrees closed. Otherwise it hangs over the emblem. This happened in the try-out.

## The stamps

After a trip the guide stamps the passport. This is the recap from the travel agency plan: each stamp holds the one thing the player learned.

1. Back in space the passport opens by itself on the page of that trip. The page shows a dotted circle: "Your stamp goes here".
2. The guide takes a wooden stamp out of its backpack and flies to the page (800 ms). The shadow of the stamp on the paper shows how close it is.
3. It lifts the stamp a little and presses (95 ms), with a thud, a short buzz and a case that gives way. Then it rolls the stamp over the paper (240 ms), as you do for a good print.
4. It lifts the stamp. The paper sticks to it for a moment and falls back. The wet ink dries and the sentence appears (700 ms).

A second visit to the same planet gives no new stamp.

**A new line in the story** is written while the player looks: the page makes room, and the words come from left to right in wet ink that dries.

**The sentence is about what the player did there.** Four of them were not, and changed on 27 December 2026: Mars, Jupiter, Saturn, and Uranus and Neptune, which had one page together then.

**Learn more.** When there is a lesson about a trip, a photo hangs next to the stamp with a sign below it. Pressing it opens the lesson: see [Learn more](../../Lessons/README.md). Every planet has one since 30 December 2026. The Moon doesn't.

| Page | Stamp | Sentence |
|---|---|---|
| Earth | `stamp-earth`, Sputnik 1, 1957 | The space station circles Earth 16 times a day. |
| Moon | `stamp-moon`, Apollo 11, 1969 | 12 people have walked here. |
| Mars | `stamp-mars`, Mariner 4, 1965 | Round pebbles show that a river flowed on Mars. |
| Venus | `stamp-venus`, Mariner 2, 1962 | Thick air makes Venus the hottest planet. |
| Mercury | `stamp-mercury`, Mariner 10, 1974 | 430 °C by day, −180 °C at night. |
| Jupiter | `stamp-jupiter`, Pioneer 10, 1973 | Juno photographs strip by strip while it turns. |
| Saturn | `stamp-saturn`, Pioneer 11, 1979 | The rings are ice that slowly rains on the planet. |
| Uranus | `stamp-uranus`, Voyager 2, 1986 | It is so dark here that one photo takes a long time. |
| Neptune | `stamp-neptune`, Voyager 2, 1989 | The wind is faster than sound on Earth. |
| Last page | – | "Who came first?", a line from 1957 to 2026 |

- **The facts and years** come from the design document of the travel agency, which links to the sources. The four sentences of 27 December 2026 have theirs with the trips: [Mars](../../Lessons/README.md#sources), [Jupiter](../../Trips/Jupiter/README.md#sources), [Saturn](../../Trips/Saturn/README.md#sources) and [Uranus](../../Trips/Uranus/README.md#sources).
- **Uranus and Neptune have a page each since 30 December 2026.** They were one page with one stamp, `stamp-far`. So the last planet of the trip gave no stamp, and there was no room for its lesson. The game doesn't use the old stamp any more. A passport that was saved before still knows both planets.
- **The stamps have no planet name**, only a spacecraft and a year. Those are the same in every language. The name of the planet is printed on the page.
- **On the last page** a year gets its name when the player has made that trip. Artemis II is always there, and the line ends with "Who is next?".
- **Only show pages for trips that can be made.** At the start that is Mars and the last page. In the try-out Earth and the Moon already have a stamp, as an example.

## Models

All in [models](models), in metres. The front is -Z in Unity when they are imported with "Bake Axis Conversion", the same as the other props.

| File | Parts | Origin | Triangles |
|---|---|---|---|
| `PassportCase.fbx` | `PassportCase` 7392 (right half), `PassportInner` and `PassportOuter` (the paper side), `PassportSign`, `PassportClip`, `PassportFlag`, `PassportCover` 6304 (the narrow left half, for the passports at the kiosk and Wubbo's own), `PassportKeyMain` 284, `PassportKey` 284, `PassportBlank` 876 | The halves: the middle of the hinge. `PassportOuter`: the fold. Keys, plate and the rest: their own middle. | See the log of the script |
| `WorldStamp.fbx` | `WorldStamp` | The middle of the rubber | 1180 |

- **Size:** 276 x 186 mm open, 138 x 186 mm closed, 26 mm thick when closed.
- **The case is closed** when `PassportCover` is turned 180 degrees around Y. It turns towards the player.
- **The paper** is not in the file. Make one flat sheet of 116 x 154 mm with 8 x 44 squares in code.
- **On the kiosk counter** this case can replace the simple booklet, closed and at 68% of its size. Then it is the same object everywhere.

**Pictures:** `Passport_Color.png`, `Passport_Surface.png` (red = dark corners, green = roughness, blue = metal, not sRGB) and `Passport_Normal.png`, all 2048 px. They work with `SolAR/Prop`. Compress them with ASTC 6x6 and use mipmaps.

**Stamps and icons** in [images](images): `stamp-*.png` are white on nothing, 512 px for 57 x 57 mm. Colour them `#9c2418`. New icons are `icon-sun` and `icon-kiosk`. `icon-explore` and `icon-settings` come from the kiosk, and `icon-back` from the trip to Mars.

**Make them again** after a change, from this folder, in less than a minute. The materials come from `../kiosk/prop_kit.py`.

```bash
/Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P build_passport.py -- 2048 32
```

```bash
python3 build_stamps.py
```

## Places

**These are the measures from before 28 December 2026.** In millimetres from the middle of the hinge: X to the right, Y up, Z away from the player.

| Part | X | Y | Z |
|---|---|---|---|
| Name plate, Righteous 12.6 mm | 69 | 75.7 | 5.4 |
| Keys 1 to 4, and the brass plate | 69 | 45, 9, -27, -63 | 0 |
| Words on a key, Poppins Bold 12 mm, left edge | 42 | Base line 4 below the middle of the key | -2.6 |
| Icon on a key, 16 mm | 28.5 | Middle of the key | -2.6 |
| Lamp behind a key, 118 x 32.8 mm | 69 | Middle of the key | 6.6 |
| Paper, 116 x 154 mm, top edge | -69 | 76 | 5.2 |
| Print on the closed cover, 112 x 158 mm, on the back | -69 | 0 | 13.3 |

On the paper, from its top left corner, X to the right and Y down:

| Part | X | Y |
|---|---|---|
| Name of the planet, Righteous 16 mm | 58 | 33 |
| Stamp, 54 mm, turned up to 8 degrees | 58 | 65 |
| Sentence, Poppins Medium 10.6 mm, up to three lines | 58 | 105, 116.6, 128.2 |
| Arrows | 17 and 99 | 143.5 |
| Page number, 9 mm | 58 | 146.8 |

- **In the room:** 45.5 cm in front of the eyes and 16.5 cm below them, leaning back 19 degrees. Meta advises against panels between 50 and 80 cm, so do not put it further away.
- **Targets:** 122 x 36 mm for a key and 44 x 36 mm for a corner. The targets of the keys touch but do not overlap.
- **The stamp's handle** is 54.5 mm in front of the rubber. The guide holds it with its left hand.

## Turning a page

One sheet does everything, with one number `turn` from 0 (on the pad) to 1 (behind the case). Go down the sheet from the rings in small steps, and turn each step by an angle:

- **Around the rings:** 0 to 180 degrees in the first 62% of `turn`.
- **Lag:** the free end stays up to 66 degrees behind, most in the middle of the movement.
- **Over the edge:** from 42% of `turn`, everything more than 19.5 mm from the rings bends up to 180 degrees more, around a curve of 8.5 mm.

Use the same sheet three times: the page on the pad, the page that turns, and the page that hangs behind. The working version is the function `sheet` in the try-out.

## What changes in the code

| Now | Becomes |
|---|---|
| `WristButtonView`: three lines above the palm | The closed passport. Its rules for distance and looking stay the same. |
| `PauseMenuView` and `PauseMenu.uxml` | The open case with four keys |
| `MenuAnchorView`: pause menu at 90 cm, 10 cm down | 45.5 cm, 16.5 cm down. Keep the check for blocked places, with a radius of 16 cm. |
| `MachineKey`: sinks 12.5 mm, made for the thick key | The same key with a depth of 4.8 mm and a lift of 1 mm |
| – | The paper, the stamps, and a list of trips that were made, saved in a file for each passport, see [the kiosk](../kiosk/README.md#the-passports-on-the-counter) |

**Two steps are possible.** First the case with its keys and the pages for Mars. Then the guide with the stamp.

## Sounds

| Moment | Sound |
|---|---|
| Opens | Creak of leather, a click of the lock, a soft knock |
| Closes | The same the other way round |
| Corner curls up | Very soft paper |
| Page turns | Paper |
| Stamp | Deep thud on wood, then a little paper |

The keys use the sounds that the game already has.

## Still open

- **Shared headsets:** since 28 December 2026 there are [three passports at the kiosk](../kiosk/README.md#the-passports-on-the-counter), so brothers and sisters can each have one. For a school class three is not enough, and nothing stops a player from taking somebody else's.
- **Touch or point:** at this distance both should work. There is only 7 mm between two keys, less than the 12 mm that the style guide asks for elsewhere. Check that a finger never presses two keys, and that turning a page does not press a key.
- **To judge on the headset:** the text sizes, the 16.5 cm below the eyes when someone sits, the size on the wrist, and whether the case hides too much of the view.
