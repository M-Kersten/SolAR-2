# SolAR UI style: Grand tour

Version 3, 23 December 2026. Designed on screen. The trip to Mars is built in the game; the user has not judged it on the headset yet. The user has approved the kiosk, the settings box and the passport. This guide does not track how far the building is. Values marked "try" are starting points. New in version 3: the kiosk stands in the player's own room, settings is a wooden box, and all controls are keys.

SolAR is a small travel agency in space and the robot is your tour guide. Nothing is a floating menu: every panel hangs on something, stands on something or is held by someone. Only the words that somebody says float. Buttons are the thick keys of old machines.

- Pictures of every screen: https://claude.ai/artifact/A4LZYj1MQ4wr3ExMUMoRyA (private)
- All values: [theme-tokens.uss](theme-tokens.uss)
- In 3D, with models: [the trip to Mars](mars-trip/README.md) (built), [the travel kiosk and settings](kiosk/README.md) (approved, not built yet) and [the passport](passport/README.md) (approved, not built yet)
- The first page of the passport is [the story](../Story/README.md) (built), and on a planet the second one is [the map](map/README.md) (built)
- The pictures of the kiosk, settings and tickets in the first link are older. The 3D versions replace them.

## Six rules

1. **Everything has a place.** A panel is always attached to an object. When it appears it turns to face the player once, then stays still.
2. **Pointing always works.** Point at something and hold still for one second: that is a press. See [Pointing and holding still](#pointing-and-holding-still). Pinching, the trigger and pressing with a finger are extras.
3. **Dark posters, light paper.** Large surfaces are dark, because a large light panel is glaring in black space. Sand-coloured paper is for smaller things you hold or press.
4. **You can see what is pressable.** Only these things can be pressed: a key in a brass frame (thick, small or rocker), a bell, a board with an arrow point, and the corner of a page with an arrow on it. A closed passport, on the wrist or in the stand at the kiosk, can be pressed as a whole. Nothing else may have those shapes. One exception: at the kiosk the player can point at the posters, books and other things, and Wubbo tells about them. They don't look pressable, because nothing happens to the trip, and he asks the player to try it.
5. **Text is large and easy to read.** It is printed, painted or cut into the object, so it bends and wears with it, but never so much that you have to look twice.
6. **Nothing is new.** Every object has been used: see Materials.

## The screens

| Screen | Object | Attached to | How it looks |
|---|---|---|---|
| Main menu | Travel kiosk | The floor of the player's own room | Striped awning, name board, lamps, and the robot on the counter. Explore (coral) and Settings (cream) are keys on the front of the counter. On the first visit a card "Ring the bell" hangs over them. |
| Settings | Wooden box with an enamel plate, on two leather straps | The rail under the kiosk's roof, or a rod that the robot holds on a trip | One line per setting. On or off is a rocker key. Sound is a row of five keys, of which one stays down. "Start over" and "Done" are cream keys below. |
| Wrist or pause menu | Passport | Opens above the wrist, then stays fixed in the room | A leather case. Left: wide paper pages with the journey and the stamps, on four rings, folded in the middle. Right: a name plate and four keys. Closed and small above the wrist. |
| What somebody says | Words without a panel, with a soft dark patch behind them | Low in the view of the player, always in the same place | At most two lines in Poppins, with the name of who speaks above them in their own colour. An arrow points at them when they are out of view. The same for Wubbo and for everybody the player meets. |
| What Wubbo asks | His hand | Wubbo | He holds it out, with a drawn circle around it. Taking it is a yes. No keys. |
| Placing the sun | Wubbo's hand | Wubbo | When you let go of the sun, he asks "Is that a good place?" and holds out his hand. Move the sun again, and he waits. |
| Planet name | Small luggage tag | The planet | Name only. |
| Planet card | Printed poster on a wooden rod, with two buttons below | Beside the planet | A landscape in grainy ink, then the name and up to three facts. The poster uses the planet's own two colours. |
| Lesson about a trip | Wide screen on a wooden rod, with three buttons below | The robot's hand | Dark, like the posters. Left: one large picture on paper. Right: a heading and about 65 words. See [Learn more](../Lessons/README.md) |
| What comes after the ending | The same screen, with two buttons | The robot's hand | One page: a picture, three steps, and a worn-out button for what is not there yet. See [The way home](../Trips/Home/README.md#the-page-after-it) |
| Planet surface | Signpost | The ground | An arrow board "Back to space", and below it a plain plate with the planet's name. |
| Tutorial | Folded aeroplane safety card | The robot's hand | One drawing and one or two words per fold. A fold opens when you have done the one before it. |

Settings names and planet facts in the pictures are sample text.

## Pointing and holding still

Pinching is hard for young players. So nothing in the game needs a pinch, except the key that starts the journey over.

| What | How it works |
|---|---|
| Point | With one finger, the beam comes out of your fingertip and goes where the finger goes. With an open hand it goes where the whole hand goes |
| Hold still | Point at something for one second. A circle is drawn around it, and when it is round, that counts as a press. Move away, and it stops |
| Finger | Close by, a key goes down when your finger pushes it |
| Pinch or trigger | Still works, and a pinch counts sooner than before |
| The sun | Hold still on it, or put your hand in it, and it comes along. Keep it still for 1.4 seconds, and it stays there |

**The circles look drawn by hand, like the ones on the map in the passport.** They don't give light. One line that is not quite even, a little open where it ends, in cream or in coral. They are drawn when they appear, they never blink, and the ones around places stay soft.

| Circle | When |
|---|---|
| Around a place that you can go to | Always, thin and cream. A place where you have been has a softer one, with a tick. When a new place is in the same direction, that one makes room |
| Around what you hold still on | It is drawn while you wait |
| Around Wubbo's hand | When he asks something. The rest of him counts too. He floats up and down, so you don't have to follow his hand |
| Around "Learn more" in the passport | Only the first time, while Wubbo asks to press it. Drawn with a teal pen, because the stamp itself is red and round |
| Around something in a game | It shows how far you are |

A circle always means that you can point here. So nothing else gets one: while you place the sun, a pool of its own light on the floor or table shows the spot below it, and no longer a grey target.

On land a circle marks a spot, because around a whole mountain it would be huge. Around a loose thing, like the balloon on Venus, it goes all the way around: switch on "Is Loose" in `LandmarkView`.

In front of something bright, a faint cream line would disappear. So its dark edge stays clearer than the line itself.

`DrawnRingView` draws all of them, with `DrawnRing.shader`.

**A finger that points wins from the hand.** The toolkit turned the beam off for a pointing finger, because it expected a finger to touch things. `PointingHandView`, on both hands in the rig, keeps it on and turns it to the finger. The other fingers don't have to make a tight fist. When the finger bends for a pinch, the beam stays where it was for a moment. The white dot between thumb and finger is away while a finger points.

**No beams where you strike a pose.** While Juno takes a photo, the beams from the hands are away (`ShowBeams` in `PlayerRig`). They come back for the passport, and that can open at any moment. The white dot between two pinching fingers goes away together with the beams.

**A hand that does something asks nothing.** A snowball with a beam out of it looks strange, and by accident that beam also points at Wubbo or at another place. So as long as the hands of the player are busy, the beams are away, the circles too, and holding still is no press. For a place on the side that is `KeepsHandsBusy` in its `SightView`, see [Saturn](../Trips/Saturn/places.md#in-the-game). Where the player points at something, like the rings that sound as a harp, the beams stay.

## Colour

| Token | Value | Used for |
|---|---|---|
| `--color-surface` | `#12454a` | Posters and signs |
| `--color-surface-raised` | `#1c5a5e` | A layer on top of a surface, and the kiosk counter |
| `--color-surface-deep` | `#0d3539` | Inside of the kiosk, passport cover |
| `--color-text`, `--color-outline` | `#f6ddb0` | Text and frames on dark surfaces |
| `--color-text-muted` | `#dcc79c` | Captions on dark surfaces |
| `--color-paper`, `--color-paper-hover` | `#ebd3a6`, `#f6ddb0` | Cream keys, tickets, tags, cards |
| `--color-paper-fold` | `#dcc292` | The shaded side of folded paper |
| `--color-on-paper`, `--color-on-paper-muted` | `#14282a`, `#434f47` | Text and icons on paper |
| `--color-accent`, `--color-accent-hover` | `#f08a5d`, `#ffb086` | The one main key on a screen |
| `--color-on-accent` | `#14282a` | Text and icon on the main key |
| `--color-stamp`, `--color-danger` | `#9c2418` | Red ink on paper, and a warning if one is ever needed |
| `--color-positive` | `#8fd6a0` | "Done" text or icon on dark surfaces |
| `--color-disabled`, `--color-on-disabled` | `#9d9a88`, `#2a3432` | A key that is not available, and its text |
| `--color-planet`, `--color-planet-sky` | `#8f2d1b`, `#f6b45f` | Mars. Each planet gets its own pair. |

- **Raised is not paper.** `--color-surface-raised` stays dark, so `--color-text` works on both surfaces. On paper, always use `--color-on-paper`.
- **Coral is a fill, never small text.** It reaches only 4.3 to 1 on the dark surface; text needs 4.5.
- **Danger is a fill or ink on paper.** On a dark surface it needs a sand frame and a word, because red on teal is hard to see.
- **Coral means forward, cream means aside or back.** So there is at most one coral key on a screen, and settings has none.
- **Two colours per planet.** The darker one carries sand text, so it needs at least 4.5 to 1 against `#f6ddb0`. Frames, letters and keys never change, so players always know what to press.

Measured contrast: sand on surface 8.0, on raised 5.9, on Mars 6.2; ink on paper 10.5, on coral 6.2; stamp on paper 5.4; muted text at least 4.7; a key that is not available 4.5.

The colours above are the paint, ink and paper itself. Light, shade and wear change them a little on every object, and that is the idea. Check contrast again on the finished object.

## Materials

The travel agency has been open for sixty years. Things are well made, well used and looked after.

| Material | Used for | How you see that it is real |
|---|---|---|
| Varnished wood | Rods, boxes, sticks, counter | Grain along the length, dark corners, lighter edges |
| Weathered wood | Signpost | Grey, cracked, dusty near the ground |
| Painted wood | Arrow board, knobs, kiosk | Brush strokes, faded patches, chips on the edges that show the wood |
| Brass | Frames, screws, hooks, clips | Brown in the corners, bright where hands touch it |
| Enamel on iron | Name plate | Shines, with chips and rust at the edge |
| LED cloth | Wubbo's screen | Matte, bows a little, and you can see the separate lamps up close |
| Cast plastic (Bakelite) | Keys | Cloudy colour, fine scratches, dirt around the foot |
| Paper and card | Posters, tickets, tags | Fibres, folds where the ink has gone, stained edges, grainy print |
| Twine | Tags | Two twisted strands and a knot |
| Leather | Straps, suitcases, passport | Darker creases, worn edges, brass buckles |
| Striped canvas | Awning of the kiosk | Sags a little between its ribs, faded, stained near the edge |

- **Wear has a reason.** Paint chips on edges, dirt stays in corners, ink goes on folds. Random scratches everywhere look fake.
- **Things are joined.** Screws, nails, hooks, clips and knots show how one part holds the other. Nothing touches without a reason.
- **Nothing is perfectly straight.** Paper bows, plates hang a degree off, corners are round.
- **Things have weight.** What hangs swings when you press it, and settles within a second.
- **Light belongs to the place.** The model sun lights the objects near it, and on Mars they throw long shadows.
- Keep the middle of a text area clean. Wear goes around the words, not through them.

## Type

| Font | Used for | Licence |
|---|---|---|
| **Righteous** Regular | Names and titles, in capitals | SIL Open Font License 1.1, Copyright (c) 2011 by Brian J. Bonislawsky DBA Astigmatic (AOETI) |
| **Poppins** Medium (500) and Bold (700) | Everything you read; Bold for keys, tickets and numbers | SIL Open Font License 1.1, Copyright 2020 The Poppins Project Authors |

Righteous was inspired by art deco posters and its round shapes match the robot. It is wide and decorative, so it is only for titles of one or two words. Poppins is plain and round, with large lowercase letters that stay readable from a distance.

| Token | Size | Used for |
|---|---|---|
| `--text-title` | 72 px | Planet names on posters |
| `--text-title-small` | 48 px | "PASSPORT", and any title that does not fit at 72 px. "SETTINGS" on the box is 40 px. |
| `--text-body` | 24 px | Buttons, signs, tags, settings |
| `--text-caption` | 18 px | Fact labels. Nothing is smaller than this. |

- Poppins' lowercase letters are 55% of the font size, which is large. A font with smaller lowercase letters needs a larger size to look the same, so check the sizes again if the font ever changes.
- At 72 px the longest planet name, "MERCURY", is 334 px wide. A poster of 480 px has room for about 428 px.
- Type titles in capitals in the text itself. Unity's style reference does not list `text-transform`.
- No italics, and at most three lines on a sign.

**Files to add** from https://github.com/google/fonts (approved on 23 December 2026):

| File | Folder | Size |
|---|---|---|
| `Righteous-Regular.ttf` | `ofl/righteous` | 42 KB |
| `Poppins-Medium.ttf` | `ofl/poppins` | 155 KB |
| `Poppins-Bold.ttf` | `ofl/poppins` | 152 KB |

- All three are normal, non-variable files.
- Keep the `OFL.txt` from each folder next to its font. The licence asks for that.
- Make SDF font assets from them, so the letters stay sharp at any distance.

## Size and distance

| | Kiosk, settings box, posters, signs | Passport |
|---|---|---|
| Distance | 1 m or further | About 45 cm |
| How you use it | Point and press | Touch with the other hand, or point |
| Pixels Per Unit (Panel Settings) | 1000, so 1 px is 1 mm | 2000, so 1 px is 0.5 mm |

- Unity's default is 100, which makes 1 px a whole centimetre. The two values need two Panel Settings assets.
- Never place a panel between 50 and 80 cm. Meta advises against it: too far to touch, too close to point at.
- An object further away than 1 m grows with the distance: at 2 m it is twice as large. Text then always looks the same size. The kiosk does not grow: it stands on the real floor at 1.2 m.
- Every target is at least `--size-control` (72 px) high and wide. The visible key may be a little smaller.
- Inside a panel: `--space-1` between a label and its value, `--space-2` between lines, `--space-3` as the inner edge, `--space-4` between groups.
- Space between controls: at least `--space-2`, so 12 mm or more. The exceptions are the sound keys and the keys of the passport, where the targets touch. Try those with bare hands on the headset.

Starting sizes in px (try): settings box 540 x 448, poster 480 x 520, sign up to 440 wide, luggage tag 440 x 150, arrow board 380 x 84, safety card three folds of 240 x 300, passport case 552 x 372 when open (276 x 186 mm).

## Shapes and icons

- **Key:** 213 x 70 mm and 21 mm thick, in a brass frame with a 2 mm gap. Icon on the left, word on the right.
- **Small key:** 70 x 59 mm, five in one brass frame, for one choice out of a few.
- **Passport key:** 114 x 29 mm and 10 mm thick, in a brass frame. Icon on the left, word of at most 80 mm on the right.
- **Rocker key:** 166 x 59 mm with two halves, "Off" on the left and "On" on the right.
- **Ticket:** card of 1 mm with bitten corners, a double line and thin wavy lines. Only something you get, never something you tear or press.
- **Poster:** a paper border of 12 mm around the print, hanging from a wooden rod with round coral ends, with a wooden bar below.
- **Tag:** cut corners on the left, with a hole and a string.
- Do not draw shadows on a panel. Shadows and depth come from the real light on the real objects.
- **Icons:** filled or thick-line shapes with round ends, `--size-icon`, in the text colour. Always with a word beside them.

| Icon | Meaning |
|---|---|
| Triangle to the right | Explore, Keep exploring |
| Two sliders | Settings |
| Arrow down onto a line | Land |
| Arrow curving back | Go back |
| Star | Back to the galaxy |
| Tick | Done |
| Arrow in a circle | Start over |

## States

| | Normal | Pointed at | Pressed | Selected | Not available |
|---|---|---|---|---|---|
| **Key** | Stands 21 mm out of the box | A lamp behind it goes on, and it comes up 2 mm | Sinks 12 mm in 70 ms, the box swings | Stays down, with the lamp on | Worn grey key, lamp stays off, hardly moves. Says "Coming soon" on a planet that has no landscape yet. |
| **Small key** | Stands out of the frame | Its lamp goes on, and it comes up 2 mm | Sinks 10.5 mm, and the last one pops up | Stays 7 mm down. The lamps of 1 up to this key are on; "Off" has no lamp. | – |
| **Rocker key** | One half is low | Light around both halves | Tips over in 80 ms | "On" is low and its lamp is on | – |
| **Bell** | Glows softly until the first ring, like breathing | Glows brighter | The button sinks, the bell rocks and rings | – | – |
| **Passport key** | Stands 2.4 mm out of the case | Its lamp goes on, and it comes up 1 mm | Sinks 4.8 mm, the case rocks | – | A brass plate closes the hole |
| **Corner of a page** | Arrow on the paper | Corner curls up | The loose end comes up at once, the page turns in 600 ms | – | No arrow |
| **Arrow board** | Points back | Swings 2 degrees on its nail | Swings further, then the trip starts | – | – |

- A press acts **at once**, within about a tenth of a second. What follows (a ticket that slides out, a box that swings) plays along and never makes the player wait.
- No state depends on colour alone: there is always a movement, a shape or a word too.

## Motion

| Token | Time | Used for |
|---|---|---|
| `--motion-fast` | 140 ms | Pointed at, a lamp going on |
| `--motion-normal` | 260 ms | Passport opening, sign and tag appearing |
| `--motion-slow` | 420 ms | Ticket sliding out, poster falling open, settings box falling down or going up, safety card unfolding |

- Things that arrive slow down at the end (`ease-out`). Things that fall or hit speed up (`ease-in`): the key going down and the settings box.
- Paper is light and quick; it does not bounce.
- **A press needs an answer that you see within a tenth of a second,** also when the movement itself is slow. A page comes up at its loose end first.
- **A key is a spring.** It comes back a tenth too far and is still after 300 ms. Its lamp is on after 50 ms, and cools down slower and redder.
- **Large things come out of the robot's backpack** and go back into it: the poster, the settings box and the stamp. Nothing appears in the air.
- **A thing that lies or stands somewhere has a soft dark spot under it.** Without it, it seems to float.
- **What hangs is a pendulum.** All of them use `Swing`: a push or a movement of what they hang on makes them go, and they are still within about a second. Do not make a new one with fixed angles.

| What hangs | Length | Fades by |
|---|---|---|
| Box with keys, under the kiosk or a poster | 93 mm | 6 per second |
| Lamp of the kiosk. The only one that swings on for longer | 90 mm | 2.6 per second |
| Card "RING THE BELL" | 60 mm | 6 per second |
| Tag on a planet | 118 mm times the size of the planet's tag | 3.6 per second |
| Paper of a poster | 350 mm | 5 per second |
| Settings box | 337 mm | 5 per second |

- Nothing flies towards the player's face, and panels never follow the head.
- **A thing that is out of sight makes no sound.** The poster of a planet makes room for the passport and the settings box: it stays rolled up, and falls open once when the player closes them.
- **After a trip, count from `FaderModel.OnReveal`,** and not from the moment that the state changes. In slow frames it stays black for up to 1.5 seconds longer.
- **The words that somebody says are the only exception,** since 25 December 2026. They stay where they are while the player looks around a little (9 degrees to the side, 6 up or down), and then come along slowly. See [One question, eight stops](../Story/README.md#talking-words-low-in-view).

## Sound and touch

Paper, wood, brass and leather. No beeps.

| Moment | Sound | Controller |
|---|---|---|
| Point at a key | Tiny click of a lamp | – |
| Press a key | Heavy, dull click, and a lighter one when it comes back | Short, firm buzz |
| Ticket slides out | Four short pulls of a ticket machine | – |
| Small key | Click down, and a lighter click from the key that pops up | Light buzz |
| Rocker key | One dull click | Short, firm buzz |
| Bell | One bright ring | Short buzz |
| Settings box down or up | Creak of leather, ends with a knock | – |
| Arrow board | Wooden knock | Short buzz |
| Poster rolls down | Paper unrolling, ends with a tap | – |
| Passport opens or closes | Leather, a click of the lock and a soft knock | – |
| Page turns | Paper | – |
| Stamp | Deep thud on wood | Short buzz |
| Grab the sun | Its own soft, warm sound, different from every button | Buzz while touching |

- The sound comes from the object itself, so you can hear where it is.
- Music, wind and the sounds of the journey are in `Docs/Sound/README.md`. They were made with ElevenLabs.
- Bare hands feel no buzz, so every press must have both a visible change and a sound.
- Use two or three variations of the key sounds, because they are heard often.

## For whoever builds it

- A button has a fixed target, a little larger than what you see. Only the visible key or paper moves. If the target moves too, its edge slips away from the pointer and it flickers.
- Bake materials into pictures (colour, surface, normal) and share them between all props. The scripts in `Assets/Art/Props/Source~` do this.
- The front of a prop is -Z in Unity, the same as a UI panel, when it is imported with "Bake Axis Conversion".
- Draw words with UI Toolkit into a texture and lay it on the object, so they get the same light and wear.
- Let the poster slide out from behind the rod with `translate` inside a holder that hides the overflow. Changing its height would recalculate the layout every frame.
- Colours and sizes come from the tokens. Unity cannot calculate with them, so a new size needs its own token.
- Unity's pages do not show `var()` in `transition-duration`. If it does not work, write the time out in the rule.

## Still to make or decide

- **To build:** the kiosk and the settings box in [kiosk](kiosk/README.md).
- **3D objects:** the safety card can be flat paper. The large tag for placing the sun is not needed any more, because Wubbo asks that.
- **Pictures:** the star icon, and landscapes for the planets other than Mars.
- **Sounds:** the bell, small key, rocker key and settings box. The game has the others for the trip to Mars.
- **To approve:** any bought or downloaded sounds or models.
- **To try on the headset:** text sizes, the 45 cm for the passport, sand paper in a dark room, the frame time with real materials, and signs against the sun and a bright wall.
- **Later, with the content:** colours for the other planets.
